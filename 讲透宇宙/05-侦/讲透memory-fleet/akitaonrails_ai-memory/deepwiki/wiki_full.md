# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/ai-memory-cli/Cargo.toml](crates/ai-memory-cli/Cargo.toml)
- [crates/ai-memory-cli/src/cli.rs](crates/ai-memory-cli/src/cli.rs)
- [crates/ai-memory-cli/src/commands/install_hooks.rs](crates/ai-memory-cli/src/commands/install_hooks.rs)
- [crates/ai-memory-cli/src/commands/install_mcp.rs](crates/ai-memory-cli/src/commands/install_mcp.rs)
- [crates/ai-memory-cli/src/commands/serve.rs](crates/ai-memory-cli/src/commands/serve.rs)
- [crates/ai-memory-cli/src/commands/setup_agent.rs](crates/ai-memory-cli/src/commands/setup_agent.rs)
- [crates/ai-memory-cli/src/commands/uninstall.rs](crates/ai-memory-cli/src/commands/uninstall.rs)
- [crates/ai-memory-cli/src/config.rs](crates/ai-memory-cli/src/config.rs)
- [crates/ai-memory-cli/templates/config.default.toml](crates/ai-memory-cli/templates/config.default.toml)
- [crates/ai-memory-core/src/routing_snippet.rs](crates/ai-memory-core/src/routing_snippet.rs)
- [crates/ai-memory-mcp/src/server.rs](crates/ai-memory-mcp/src/server.rs)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/config-properties.md](docs/config-properties.md)
- [docs/install.md](docs/install.md)
- [docs/mcp-install.md](docs/mcp-install.md)
- [docs/support-matrix.md](docs/support-matrix.md)
- [docs/usage.md](docs/usage.md)

</details>



`ai-memory` is a single-binary Rust application designed to provide long-term, cross-agent memory for AI coding tools [docs/ARCHITECTURE.md:9-11](). It eliminates context loss when switching between different AI agents (such as moving from Claude Code to OpenAI Codex or OpenCode) or starting fresh sessions [README.md:8-11](). By capturing lifecycle events—prompts, tool calls, and session boundaries—automatically, `ai-memory` maintains a versioned Markdown wiki backed by a derived SQLite index [README.md:39-44]().

For installation instructions, see [Getting Started & Installation](#1.1). For configuration options, see [Configuration Reference](#1.2). For historical background and research notes, see [Design Rationale & Research Notes](#1.3).

Sources: [README.md:8-44](), [docs/ARCHITECTURE.md:9-11]()

---

## Key Concepts

The system bridges raw agent activity and structured knowledge through several key pillars:

| Concept | Description |
|---|---|
| **Zero-Friction Capture** | Lifecycle hook scripts record agent actions automatically without manual `write_note` commands [README.md:54-55](). |
| **Markdown-in-Git Wiki** | The source of truth is a Git-versioned collection of `.md` files, ensuring human readability, portability, and inspectability [README.md:52-54](). |
| **Derived SQLite Index** | A SQLite database indexes the wiki via FTS5 and vector embeddings for fast hybrid retrieval [docs/ARCHITECTURE.md:19-22](). |
| **Agent Handoffs** | Session-end hooks synthesize "where you left off" handoff batons, enabling seamless cross-harness continuation [README.md:56-58](). |
| **Zero-LLM Default** | Core capture, search, handoffs, and basic deduplication require zero API keys and run entirely locally [README.md:52-54](). |

Sources: [README.md:52-67](), [docs/ARCHITECTURE.md:19-22]()

---

## Cargo Workspace Crate Topology

The `ai-memory` codebase is organized as a Cargo workspace with distinct crates separating core types, storage, wiki management, MCP protocol handling, hook ingestion, LLM integrations, and the CLI binary interface [Cargo.toml:3-13]().

---
title: "Cargo Workspace Crate Topology"
---
```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["CLI Thin Client"]
        MCP["MCP Server & Tools"]
        Hooks["Lifecycle Hook Ingestion"]
        Store["SQLite Storage Layer"]
        Wiki["Markdown Wiki Layer"]
        LLM["LLM & Embedder Providers"]
    end

    subgraph "Code Entity Space"
        C_CLI["ai-memory-cli (crates/ai-memory-cli)"]
        C_MCP["ai-memory-mcp (crates/ai-memory-mcp)"]
        C_HOOKS["ai-memory-hooks (crates/ai-memory-hooks)"]
        C_STORE["ai-memory-store (crates/ai-memory-store)"]
        C_WIKI["ai-memory-wiki (crates/ai-memory-wiki)"]
        C_LLM["ai-memory-llm (crates/ai-memory-llm)"]
    end

    CLI --> C_CLI
    MCP --> C_MCP
    Hooks --> C_HOOKS
    Store --> C_STORE
    Wiki --> C_WIKI
    LLM --> C_LLM
```
Sources: [Cargo.toml:3-13](), [CHANGELOG.md:12-21]()

---

## Subsystems & Architecture Data Flow

The architecture employs a single-writer actor model (`WriterHandle`) to ensure synchronization between filesystem mutations (`git2` wiki commits) and derived SQLite indices (`rusqlite`) [docs/ARCHITECTURE.md:27-31]().

---
title: "Subsystems & Architecture Data Flow"
---
```mermaid
graph TD
    subgraph "Natural Language Space"
        Agent["AI Coding Agent"]
        User["Human Operator"]
    end

    subgraph "Code Entity Space"
        Router["Axum Hook Router (crates/ai-memory-hooks/src/router.rs)"]
        Server["MCP Server Handler (crates/ai-memory-mcp/src/server.rs)"]
        Writer["WriterHandle Actor (crates/ai-memory-store/src/writer.rs)"]
        DB["SQLite Storage (memory.sqlite)"]
        WikiStore["Markdown Wiki (crates/ai-memory-wiki)"]
    end

    Agent -- "POST /hook" --> Router
    Agent -- "MCP Tool Calls" --> Server
    User -- "CLI Commands" --> Router
    Router -- "WriteCmd / Observation" --> Writer
    Server -- "Query / Read" --> Writer
    Writer -- "SQL Transactions" --> DB
    Writer -- "Atomic File Writes" --> WikiStore
```
Sources: [Cargo.toml:46-165](), [docs/ARCHITECTURE.md:27-31]()

---

## Child Pages

- **Getting Started & Installation (#1.1)** — Step-by-step guide for new users: installing the binary (Docker, native, AUR, Nix), running the server, creating the `.ai-memory.toml` marker, and verifying with status/search.
- **Configuration Reference (#1.2)** — Reference for `config.toml`, `AI_MEMORY_*` environment variables, `RuntimeEnv`, `DecaySettings`, `MaintenanceSettings`, `DreamSettings`, `AuthSettings`, and the `figment` layered configuration system.
- **Design Rationale & Research Notes (#1.3)** — Summarizes architectural design decisions, roadmap notes, and research documents explaining why the markdown-in-git + SQLite design and memory-tier model were chosen.

Sources: [CHANGELOG.md:1-110](), [Cargo.toml:1-167](), [README.md:1-152](), [docs/install.md:1-50](), [docs/ARCHITECTURE.md:1-117]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [companions/ai-memory-importer/src/agentmemory/e2e.rs](companions/ai-memory-importer/src/agentmemory/e2e.rs)
- [companions/ai-memory-importer/src/agentmemory/export/tests.rs](companions/ai-memory-importer/src/agentmemory/export/tests.rs)
- [companions/ai-memory-importer/src/agentmemory/vault.rs](companions/ai-memory-importer/src/agentmemory/vault.rs)
- [crates/ai-memory-cli/src/cli.rs](crates/ai-memory-cli/src/cli.rs)
- [crates/ai-memory-cli/src/commands/agentmemory_residue.rs](crates/ai-memory-cli/src/commands/agentmemory_residue.rs)
- [crates/ai-memory-cli/src/commands/install_hooks.rs](crates/ai-memory-cli/src/commands/install_hooks.rs)
- [crates/ai-memory-cli/src/commands/install_mcp.rs](crates/ai-memory-cli/src/commands/install_mcp.rs)
- [crates/ai-memory-cli/src/commands/service_host.rs](crates/ai-memory-cli/src/commands/service_host.rs)
- [crates/ai-memory-cli/src/commands/setup.rs](crates/ai-memory-cli/src/commands/setup.rs)
- [crates/ai-memory-cli/src/commands/setup_agent.rs](crates/ai-memory-cli/src/commands/setup_agent.rs)
- [crates/ai-memory-cli/src/commands/uninstall.rs](crates/ai-memory-cli/src/commands/uninstall.rs)
- [crates/ai-memory-cli/src/commands/user_service.rs](crates/ai-memory-cli/src/commands/user_service.rs)
- [crates/ai-memory-cli/tests/suite/auth_default_e2e.rs](crates/ai-memory-cli/tests/suite/auth_default_e2e.rs)
- [crates/ai-memory-cli/tests/suite/service_host_windows.rs](crates/ai-memory-cli/tests/suite/service_host_windows.rs)
- [crates/ai-memory-cli/tests/suite/setup_e2e.rs](crates/ai-memory-cli/tests/suite/setup_e2e.rs)
- [docs/install.md](docs/install.md)
- [docs/mcp-install.md](docs/mcp-install.md)
- [docs/support-matrix.md](docs/support-matrix.md)
- [install.sh](install.sh)
- [packaging/aur/PKGBUILD](packaging/aur/PKGBUILD)
- [packaging/aur/PKGBUILD-bin](packaging/aur/PKGBUILD-bin)
- [packaging/aur/README.md](packaging/aur/README.md)
- [packaging/aur/ai-memory.install](packaging/aur/ai-memory.install)
- [scripts/onboarding-acceptance.sh](scripts/onboarding-acceptance.sh)
- [tests/install_sh.sh](tests/install_sh.sh)

</details>



This page provides a technical guide for installing, configuring, and verifying the `ai-memory` system. It details the underlying implementation of the installer scripts, native binaries, containerized wrappers (`bin/ai-memory` and `bin/ai-memory.ps1`), server lifecycle management, workspace marker resolution, and automated agent integration.

---

## Installation Methods

The `ai-memory` system centers around a single Rust binary [docs/ARCHITECTURE.md:9-10](). Users can deploy via a one-step installer script, containerized wrappers, native package managers, or Nix/AUR distributions [docs/install.md:3-35]().

### 1. One-Step Native Install (`install.sh` + `ai-memory setup`)

On Linux (x86_64, aarch64) and macOS (Apple Silicon, Intel), the release installer downloads the precompiled tarball, verifies its SHA256 checksum sidecar, and sets up local binaries [docs/install.md:58-90]().

```bash
curl -fsSL https://github.com/akitaonrails/ai-memory/releases/latest/download/install.sh | sh
ai-memory setup
```

The `install.sh` script enforces security boundaries: it aborts if the `.sha256` checksum sidecar is missing or mismatched, refuses absolute or `..` paths within archives, extracts with `--no-same-owner`, and places the release library in `~/.local/lib/ai-memory` while linking `~/.local/bin/ai-memory` [docs/install.md:68-82]().

**Sources:** [docs/install.md:58-100](), [crates/ai-memory-cli/src/commands/upgrade.rs:46-62]()

### 2. Docker & Containerized Wrappers

For containerized deployments, thin wrapper scripts mount the host home directory and current working directory into the container image (`docker.io/akitaonrails/ai-memory:latest`) [bin/ai-memory:1-5](), [bin/ai-memory.ps1:1-12]().

**POSIX Wrapper (`bin/ai-memory`):**
```bash
mkdir -p ~/.local/bin
curl -fsSL https://raw.githubusercontent.com/akitaonrails/ai-memory/main/bin/ai-memory -o ~/.local/bin/ai-memory
chmod +x ~/.local/bin/ai-memory
```

The wrapper script automatically detects `docker` or rootless `podman`, manages named volumes (`ai-memory-data`), and forwards environment variables like `AI_MEMORY_SERVER_URL` [bin/ai-memory:28-63]().

**Sources:** [bin/ai-memory:1-63](), [bin/ai-memory.ps1:1-57]()

### 3. Native Package Managers (AUR, Nix, Source)

For native installations without containers:

* **AUR (Arch Linux):** Prebuilt binaries (`ai-memory-bin`) or source compilation (`ai-memory`) [docs/install.md:16-17]() via `makepkg` [scripts/check-native-packaging.sh:112-118]().
* **Nix Flake:** Build via `nix build .#default` [docs/install.md:18-19]() using `flake.nix` [scripts/check-native-packaging.sh:58-66]().
* **Source Build:** Compile the cargo workspace using `cargo build --release -p ai-memory-cli` [docs/install.md:27-27]().

**Sources:** [docs/install.md:15-27](), [scripts/check-native-packaging.sh:58-118]()

---

## Running the Server & Service Initialization

The server can run interactively via the CLI or as a background service managed by systemd or launchd [docs/install.md:102-120]().

### Interactive Execution

```bash
ai-memory serve --transport http --bind 127.0.0.1:49374 --enable-web
```

### Automated Setup Pipeline (`ai-memory setup`)

The `ai-memory setup` subcommand composes initialization, background service configuration, and agent wiring into a single idempotent transaction implemented in `crates/ai-memory-cli/src/commands/setup.rs` [crates/ai-memory-cli/src/commands/setup.rs:1-32]():

1. **Initialization (`init`)**: Creates the data directory layout, mints the root bearer token into `<data_dir>/auth-tokens/default` with owner-only permissions, and configures `[auth] bearer_token_file` [docs/install.md:105-109]().
2. **User Service Registration**: Renders and installs a per-user background service (`~/.config/systemd/user/ai-memory.service` on Linux or `~/Library/LaunchAgents/com.github.akitaonrails.ai-memory.plist` on macOS) executing `serve --transport http --enable-web` [docs/install.md:110-120](), [crates/ai-memory-cli/src/commands/user_service.rs:1-16]().
3. **Agent Wiring**: Scans for installed agent session stores and MCP configurations, writing appropriate registrations and hooks [crates/ai-memory-cli/src/commands/setup.rs:157-170]().
4. **Self-Check**: Probes `/healthz`, executes a `memory_status` MCP call, and runs `doctor` validation [crates/ai-memory-cli/src/commands/setup.rs:15-16]().

Diagram: Setup Execution Flow
```mermaid
graph TD
    subgraph "Natural_Language_Space" ["Natural Language Space"]
        U[""User Runs ai-memory setup""]
    end

    subgraph "Code_Entity_Space" ["Code Entity Space"]
        S[""commands::setup::run""]
        I[""commands::init::run""]
        US[""user_service::ServiceManager""]
        DC[""doctor::run""]
        HC[""http_client::probe_server""]
    end

    U -- "invokes" --> S
    S -- "1. mints auth token" --> I
    S -- "2. registers service" --> US
    S -- "3. detects agents" --> DC
    S -- "4. probes health" --> HC
    US -- "writes unit file" --> SU[""ai-memory.service / .plist""]
    HC -- "hits endpoint" --> HZ[""/healthz & memory_status""]
```
**Sources:** [crates/ai-memory-cli/src/commands/setup.rs:1-46](), [crates/ai-memory-cli/src/commands/user_service.rs:1-87](), [docs/install.md:102-125]()

---

## Configuring the Workspace Marker

`ai-memory` uses a `.ai-memory.toml` marker file to establish workspace and project identity across sessions [docs/ARCHITECTURE.md:60-68]().

### Marker Resolution Logic

When lifecycle hooks execute or sessions begin, the shell helper library (`_lib.sh`) walks up the directory tree to locate `.ai-memory.toml` [docs/ARCHITECTURE.md:60-63](). The marker defines strategies (`Basename`, `RepoRoot`, or custom paths) determining how project scopes are isolated.

Diagram: Marker Resolution and Identity
```mermaid
graph TD
    subgraph "Filesystem_Space" ["Filesystem Space"]
        Dir[""/current/working/directory/""]
        Marker["".ai-memory.toml""]
    end

    subgraph "Code_Entity_Space" ["Code Entity Space"]
        Lib[""_lib.sh (find_marker)""]
        Strat[""ProjectStrategy (Enum)""]
        Env[""HookEnvelope (Struct)""]
        Route[""/hook (Axum Route)""]
    end

    Dir -- "contains" --> Marker
    Lib -- "walks up parent directories" --> Marker
    Marker -- "configures" --> Strat
    Lib -- "populates payload" --> Env
    Env -- "HTTP POST" --> Route
```
**Sources:** [docs/ARCHITECTURE.md:60-68](), [docs/install.md:115-122]()

---

## Verifying the Setup

Operators can verify installation health, storage integrity, and search indices using built-in CLI commands.

### 1. Status Check
Queries server reachability, store statistics, and version details:
```bash
ai-memory status
```
**Sources:** [docs/install.md:15-16](), [crates/ai-memory-cli/src/cli.rs:121-122]()

### 2. Search Verification
Executes a test query against the derived SQLite FTS5 search index:
```bash
ai-memory search "initial setup"
```
**Sources:** [README.md:92-104](), [docs/ARCHITECTURE.md:16-22]()

### 3. Native Upgrade Check
For native installations, `ai-memory upgrade` fetches release archives, checks sidecar SHA256 hashes against `ReqwestFetcher`, atomically replaces the binary via file renaming, and refreshes staged hook scripts [crates/ai-memory-cli/src/commands/upgrade.rs:66-88]().
```bash
ai-memory upgrade
```
**Sources:** [crates/ai-memory-cli/src/commands/upgrade.rs:1-89](), [docs/install.md:78-83]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [crates/ai-memory-cli/src/commands/serve.rs](crates/ai-memory-cli/src/commands/serve.rs)
- [crates/ai-memory-cli/src/config.rs](crates/ai-memory-cli/src/config.rs)
- [crates/ai-memory-cli/src/http_client.rs](crates/ai-memory-cli/src/http_client.rs)
- [crates/ai-memory-cli/templates/config.default.toml](crates/ai-memory-cli/templates/config.default.toml)
- [crates/ai-memory-core/src/routing_snippet.rs](crates/ai-memory-core/src/routing_snippet.rs)
- [crates/ai-memory-mcp/src/server.rs](crates/ai-memory-mcp/src/server.rs)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/config-properties.md](docs/config-properties.md)
- [docs/usage.md](docs/usage.md)

</details>



The purpose of this page is to provide an exhaustive reference for the configuration system of `ai-memory`, detailing `config.toml`, `AI_MEMORY_*` environment variables, `RuntimeEnv`, `DecaySettings`, `MaintenanceSettings`, `DreamSettings`, `AuthSettings`, and the `figment` layered configuration architecture.

Sources: [crates/ai-memory-cli/src/config.rs:1-10](), [crates/ai-memory-cli/templates/config.default.toml:1-8]()

---

## Figment Layered Configuration System

The `ai-memory` configuration is loaded exactly once at startup and merged into an immutable `Config` structure using the [figment](https://github.com/SergioBenitez/Figment) library (`[crates/ai-memory-cli/src/config.rs:21-24]`). This design choice enforces a strict "read-once" invariant, eliminating runtime state desynchronization bugs across subsystems (`[crates/ai-memory-cli/src/config.rs:1-8]`).

The precedence order (from lowest to highest priority):
1. **Hardcoded Defaults**: Defined via Rust implementations (e.g., `Default` traits in `[crates/ai-memory-cli/src/config.rs:135-146]`).
2. **Config File**: The `config.toml` file located in the user's data directory.
3. **Environment Variables**: Variables prefixed with `AI_MEMORY_` (`[crates/ai-memory-cli/templates/config.default.toml:3-4]`).
4. **Command-Line Arguments**: Flags passed directly to the binary via `clap`.

### Configuration Synthesis and Distribution

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL_ENV["EnvironmentVariablesAI_MEMORY_*"]
        NL_FILE["config.tomlConfigurationFile"]
        NL_CLI["CommandLineArguments"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        FIG["figment::Figment"]
        CFG["ConfigStruct crates/ai-memory-cli/src/config.rs"]
        SERVE["ServeCommand crates/ai-memory-cli/src/commands/serve.rs"]
        WRITER["WriterHandleActor ai-memory-store"]
    end

    NL_ENV --> FIG
    NL_FILE --> FIG
    NL_CLI --> FIG
    FIG --> CFG
    CFG --> SERVE
    CFG --> WRITER
```
Sources: [crates/ai-memory-cli/src/config.rs:21-24](), [crates/ai-memory-cli/src/config.rs:135-146](), [crates/ai-memory-cli/templates/config.default.toml:3-4]()

---

## Detailed Reference: config.toml & Top-Level Settings

The `config.toml` file resides inside the data directory (`data_dir`). Note that `data_dir` itself is intentionally omitted from the TOML file to prevent circular configuration loops; it is specified exclusively via `--data-dir` or `AI_MEMORY_DATA_DIR` (`[crates/ai-memory-cli/templates/config.default.toml:6-7]`).

### Top-Level Settings Reference

| Key | Default | Env Equivalent | Purpose |
| :--- | :--- | :--- | :--- |
| `bind` | `"127.0.0.1:49374"` | `AI_MEMORY_BIND` | HTTP bind address used by `ai-memory serve`. |
| `tcp_keepalive_secs` | `60` | `AI_MEMORY_TCP_KEEPALIVE_SECS` | Idle seconds before TCP keepalive probes start on an accepted connection. |
| `server_url` | `"http://127.0.0.1:49374"` | `AI_MEMORY_SERVER_URL` | Base URL thin-client commands use to reach the server. |
| `allowed_hosts` | `["localhost", "127.0.0.1", "::1"]` | `AI_MEMORY_ALLOWED_HOSTS` | Host-header allowlist for the HTTP server (DNS-rebinding defence). |
| `log_level` | `"info"` | `AI_MEMORY_LOG_LEVEL` | Default tracing filter (overridden by `RUST_LOG`). |
| `base_path` | `""` | `AI_MEMORY_BASE_PATH` | URL subpath the server is mounted under behind a reverse proxy. |

Sources: [crates/ai-memory-cli/src/config.rs:28-39](), [crates/ai-memory-cli/templates/config.default.toml:9-53](), [docs/config-properties.md:11-20]()

---

## Environment Variables & Runtime Secrets Architecture

Process-level environment variables and runtime secrets are parsed during `Config::load` and stored securely using `secrecy::SecretString` to prevent accidental logging or exposure (`[crates/ai-memory-cli/src/config.rs:1-26]`).

### Runtime Secrets Data Flow

```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ENV1["ANTHROPIC_API_KEY"]
        ENV2["OPENAI_API_KEY"]
        ENV3["AI_MEMORY_AUTH_TOKEN"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        RE["ConfigStruct crates/ai-memory-cli/src/config.rs"]
        SEC["secrecy::SecretString"]
    end

    ENV1 --> RE
    ENV2 --> RE
    ENV3 --> RE
    RE --> SEC
```
Sources: [crates/ai-memory-cli/src/config.rs:1-26](), [crates/ai-memory-cli/templates/config.default.toml:3-4]()

---

## Retention & Decay Settings (`DecaySettings`)

The `DecaySettings` struct configures the M8 retention-sweep parameters (`[crates/ai-memory-cli/src/config.rs:87-138]`). It governs page salience, decay rate ($\lambda$), access reinforcement ($\sigma$, $\mu$), breadth weighting, and observation pruning.

| Parameter | Default | Code Symbol | Description |
| :--- | :--- | :--- | :--- |
| `lambda` | `0.02` | `decay.lambda` | Base per-day decay rate. |
| `sigma` | `0.6` | `decay.sigma` | Access-reinforcement magnitude. |
| `mu` | `0.04` | `decay.mu` | Decay of access reinforcement. |
| `cold_threshold` | `0.20` | `decay.cold_threshold` | Threshold for wiki-backed eviction. |
| `observation_retention_days` | `0` | `decay.observation_retention_days` | Age past which raw observations are pruned (0 = disabled). |
| `observation_prune_batch` | `5000` | `decay.observation_prune_batch` | Number of observation rows deleted per transaction. |
| `breadth_weight` | `0.0` | `decay.breadth_weight` | Optional weight for the number of distinct authenticated readers. |
| `compact_cold_episodic` | `false` | `decay.compact_cold_episodic` | A2 extractive tier-down for cold episodic pages. |

Sources: [crates/ai-memory-cli/src/config.rs:87-146](), [crates/ai-memory-cli/templates/config.default.toml:96-128]()

---

## Maintenance & Dream Settings (`MaintenanceSettings`)

`MaintenanceSettings` controls background intervals for automated system tasks, including consolidation scheduling, forget-sweeps, and embedding backfills.

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `forget_sweep_interval` | `86400s` (24h) | Frequency of the M8 decay/forget sweep. |
| `auto_improve_interval` | `3600s` (1h) | Frequency of the automated background improvement scheduler. |

Sources: [crates/ai-memory-cli/src/config.rs:1-146](), [crates/ai-memory-cli/templates/config.default.toml:1-130]()

---

## Authentication Settings (`AuthSettings`)

`AuthSettings` governs user authentication, admission webhooks, bearer tokens, and session management configurations.

| Parameter | Description |
| :--- | :--- |
| `auth_token` | Configures the static bearer token for administrative access. |
| `allowlist` | Controls host and network access allowances. |

Sources: [crates/ai-memory-cli/src/config.rs:1-146](), [crates/ai-memory-cli/templates/config.default.toml:1-130]()

---

## Privacy & Sanitization

The sanitization layer ensures sensitive credentials (API keys, private keys, tokens) are automatically scrubbed from hook payloads prior to storage.

| Field | Description |
| :--- | :--- |
| `extra_patterns` | Additional regular expressions for custom redaction rules. |
| `allowlist` | Substrings exempt from sanitization rules. |

Sources: [crates/ai-memory-cli/src/config.rs:1-146](), [crates/ai-memory-cli/templates/config.default.toml:1-130]()

---

# Page: Design Rationale & Research Notes

# Design Rationale & Research Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/benchmarks/README.md](docs/benchmarks/README.md)
- [docs/benchmarks/longmemeval-s-3.3.0-release.md](docs/benchmarks/longmemeval-s-3.3.0-release.md)
- [docs/benchmarks/longmemeval-s-decomposition-2026-10-12.md](docs/benchmarks/longmemeval-s-decomposition-2026-10-12.md)
- [docs/benchmarks/retrieval-ab-r2.md](docs/benchmarks/retrieval-ab-r2.md)
- [docs/comparison.md](docs/comparison.md)
- [docs/competitive-parity.md](docs/competitive-parity.md)
- [docs/design-decisions.md](docs/design-decisions.md)
- [docs/issues-agentmemory.md](docs/issues-agentmemory.md)
- [docs/issues-basic-memory.md](docs/issues-basic-memory.md)
- [docs/issues-cognee.md](docs/issues-cognee.md)
- [docs/issues-mempalace.md](docs/issues-mempalace.md)
- [docs/research-2026-landscape.md](docs/research-2026-landscape.md)
- [docs/research-agentmemory.md](docs/research-agentmemory.md)
- [docs/research-basic-memory.md](docs/research-basic-memory.md)
- [docs/research-cognee.md](docs/research-cognee.md)
- [docs/research-karpathy-llm-wiki.md](docs/research-karpathy-llm-wiki.md)

</details>



## Purpose and Scope

This page summarizes the core design decisions, architectural trade-offs, and competitive research that shaped `ai-memory`. It draws from internal design documents [docs/design-decisions.md:1-97](), competitive parity audits [docs/competitive-parity.md:1-70](), comparative benchmarks [docs/comparison.md:1-85](), prior-art post-mortems (such as lessons from MemPalace [docs/issues-mempalace.md:1-125](), basic-memory [docs/research-basic-memory.md:1-98](), and agentmemory [docs/research-agentmemory.md:1-143]()), and agent-memory landscape surveys [docs/research-2026-landscape.md:1-113](). 

The primary architectural bet of `ai-memory` is a hybrid substrate: **a git-backed markdown wiki as the immutable human-editable source of truth**, combined with a **derived, rebuildable SQLite index for high-performance search and retrieval** [docs/comparison.md:1-22]().

Sources: [docs/design-decisions.md:1-97](), [docs/comparison.md:1-22](), [docs/competitive-parity.md:1-70](), [docs/research-2026-landscape.md:1-113]()

---

## 1. Substrate Rationale: Markdown-in-Git + Derived SQLite Index

Many agent memory systems choose either an opaque vector database (e.g., ChromaDB, Milvus) or a complex triple-store graph architecture (e.g., Neo4j, Cognee). Experience across the field—exemplified by MemPalace's durability failures [docs/issues-mempalace.md:32-66]() and Letta's later pivot toward file-first memory ("Is a Filesystem All You Need?") [docs/research-2026-landscape.md:35-44]—demonstrates that proprietary blobs lead to lock-in, data corruption under concurrent writes, and lack of human inspectability.

`ai-memory` resolves this by decoupling *durable storage* from *retrieval indexing*:
1. **The Wiki Layer (`Wiki`)**: Plain Markdown files with YAML frontmatter, organized hierarchically under `wiki/<workspace_id>/<project_id>/<page-path>`. This format conforms to the Open Knowledge Format (OKF v0.2) specification [docs/comparison.md:30-36](). Humans can read, diff, edit, or `rsync` these files using standard tools like Obsidian or text editors [docs/comparison.md:30-36]().
2. **The SQLite Store (`Store`)**: A single-writer, multi-reader SQLite database operating in WAL mode that stores FTS5 virtual tables, link graphs, access logs, and derived metadata [docs/design-decisions.md:68-88](). If the database index is ever lost or corrupted, it can be entirely rebuilt from the markdown wiki files on disk [docs/design-decisions.md:32-50]().

### Natural Language to Code Entity Mapping: Substrate Architecture

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A[""Human-Editable Markdown Wiki""]
        B[""Derived Search & Indexing""]
        C[""Single-Writer Mutation Pipe""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D[""Wiki struct & Wiki::write_page()""]:::code
        E[""Store struct & crates/ai-memory-store/""]:::code
        F[""WriterHandle & server.rs""]:::code
    end

    A --> D
    B --> E
    C --> F

    classDef code font-family:monospace;
```

Sources: [docs/design-decisions.md:32-88](), [docs/comparison.md:30-36](), [docs/research-2026-landscape.md:35-44](), [docs/issues-mempalace.md:32-66]()

---

## 2. The Memory-Tier Model & Retention Mechanics

To prevent unbounded knowledge growth and context pollution (issues common in verbatim storage systems like MemPalace [docs/issues-mempalace.md:108-122]()), `ai-memory` implements a structured memory-tier hierarchy combined with a mathematical decay and reinforcement formula [docs/design-decisions.md:14-16]().

### Memory Tiers

* **Working**: Short-term scratchpad memory for active session state.
* **Episodic**: Historical records of past actions, session summaries, and observations. Subject to automated decay and forget-sweeps.
* **Semantic**: Consolidated durable facts, concepts, and preferences. Exempt from decay ("semantic compounding") [docs/design-decisions.md:20-24]().
* **Procedural**: Structured rules, recipes, and instructions that guide agent behavior [docs/research-agentmemory.md:46-56]().
* **Pinned / Slots**: Explicitly pinned pages or slots that are permanently exempt from decay sweeps [docs/research-agentmemory.md:57-58]().

### Retention and Decay Formula

The mathematical retention score is computed in `crates/ai-memory-store/src/decay.rs`:

$$\text{retention} = \text{salience} \cdot e^{-\lambda \cdot \text{age\_days}} + \sigma \cdot \ln(1 + \text{access\_count}) \cdot e^{-\mu \cdot \text{days\_since\_access}} \cdot \text{breadth}$$

* Default parameters (`DecayParams`): $\lambda = 0.02$ (approx. 35-day half-life), $\sigma = 0.6$, $\mu = 0.04$ [docs/design-decisions.md:14-16]().
* Access reinforcement is handled asynchronously and throttled via `ops::bump_access_for_pages_for_actor` to prevent write-lock contention on hot read paths.

### Natural Language to Code Entity Mapping: Retention Subsystem

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A[""Episodic Decay & Half-Life Calculation""]
        B[""Access Reinforcement & Throttling""]
        C[""Forget-Sweep & Tombstone Eviction""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D[""crates/ai-memory-store/src/decay.rs""]:::code
        E[""ops::bump_access_for_pages_for_actor()""]:::code
        F[""crates/ai-memory-consolidate/src/sweep.rs""]:::code
    end

    A --> D
    B --> E
    C --> F

    classDef code font-family:monospace;
```

Sources: [docs/design-decisions.md:14-16](), [docs/research-agentmemory.md:46-64]()

---

## 3. Competitive Landscape & Field Validation

The agent memory landscape analysis [docs/research-2026-landscape.md:1-113]() highlights several external validations of the architectural choices made by `ai-memory`:

| Competitor / Standard | Key Architecture | Relationship to `ai-memory` |
|---|---|---|
| **Open Knowledge Format (OKF v0.1/v0.2)** | Plain directory of markdown files with YAML frontmatter, vendor-neutral. | `ai-memory`'s wiki bundle structure conforms directly to OKF conventions [docs/research-2026-landscape.md:20-33](). |
| **Letta (MemGPT)** | Memory OS / Self-editing agents. | Published "Is a Filesystem All You Need?", conceding ground to file-first memory substrates [docs/research-2026-landscape.md:35-44](). |
| **mcp-memory-service** | SQLite(+vec), hook capture, typed edges, local ONNX. | Closest architectural sibling in fact-row design; validated ai-memory's lifecycle approach [docs/comparison.md:68-71](). |
| **MemPalace** | Verbatim chunking into ChromaDB ("wings/rooms/drawers"). | Served as a cautionary tale regarding concurrent-write SQLite/HNSW corruption and unbounded storage bloat without decay [docs/issues-mempalace.md:32-66, 108-122](). |

Sources: [docs/research-2026-landscape.md:20-44](), [docs/comparison.md:68-71](), [docs/issues-mempalace.md:32-122]()

---

## 4. Competitive Parity & Migration Rationale

When evaluating migration from other memory systems, `ai-memory` establishes its moat around specific operational guarantees [docs/competitive-parity.md:22-46]():

1. **Zero-LLM Default**: Capture, full-text search (FTS5), entity matching, link expansion (RRF), and local embeddings function entirely without an external API key [docs/comparison.md:27-31]().
2. **Files as Truth**: Unlike opaque vector stores, git-versioned markdown allows standard text inspection and synchronization [docs/comparison.md:32-36]().
3. **Single Self-Contained Binary**: Bundled SQLite and vendored `libgit2` eliminate external sidecar daemons or database servers [docs/comparison.md:37-44]().
4. **Typed Handoffs & Multi-User Scoping**: Multi-user support with project-level sharing and atomic, owned session batons [docs/comparison.md:37-44]().

Additionally, `ai-memory` publishes verifiable retrieval benchmarks using the in-repo evaluation harness (`evals/`) [docs/benchmarks/README.md:1-11]() on the LongMemEval-S dataset, achieving **0.951** zero-LLM FTS hit@5 and **0.945** local embedding hit@5 with the shipped observation stream [docs/benchmarks/README.md:16-17]().

Sources: [docs/competitive-parity.md:22-46](), [docs/comparison.md:27-44](), [docs/benchmarks/README.md:1-17]()

---

## 5. Prior-Art Failure Mode Prevention

Analysis of prior art (`agentmemory`, `basic-memory`, `cognee`, and `MemPalace`) identified key failure modes that `ai-memory` explicitly avoids through structural invariants:

| Prior-Art Failure Mode | Affected Project | `ai-memory` Mitigation Invariant |
|---|---|---|
| Concurrent writer corruption on SQLite/FTS5/HNSW | MemPalace, Cognee [docs/issues-mempalace.md:32-66] | Single `WriterHandle` actor pattern serializes all database and file transactions [docs/design-decisions.md:60-66](). |
| Manual ceremony required for note creation | basic-memory [docs/research-basic-memory.md:44-46] | Automated lifecycle hook ingestion pipeline (`/hook`) captures activity transparently [docs/design-decisions.md:11-14](). |
| Heavy sidecar dependencies and multi-store sync bugs | agentmemory, Cognee [docs/research-agentmemory.md:29-42] | Single statically-linked Rust binary containing both logic and storage drivers [docs/comparison.md:37-44](). |
| Unbounded storage bloat without decay | MemPalace [docs/issues-mempalace.md:108-122] | Multi-tier retention scoring, forget-sweeps, and tombstone compaction [docs/design-decisions.md:14-16](). |

Sources: [docs/design-decisions.md:11-66](), [docs/comparison.md:37-44](), [docs/issues-mempalace.md:32-122](), [docs/research-basic-memory.md:44-46](), [docs/research-agentmemory.md:29-42]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [crates/ai-memory-cli/src/commands/serve.rs](crates/ai-memory-cli/src/commands/serve.rs)
- [crates/ai-memory-cli/src/config.rs](crates/ai-memory-cli/src/config.rs)
- [crates/ai-memory-cli/templates/config.default.toml](crates/ai-memory-cli/templates/config.default.toml)
- [crates/ai-memory-core/src/routing_snippet.rs](crates/ai-memory-core/src/routing_snippet.rs)
- [crates/ai-memory-hooks/src/router.rs](crates/ai-memory-hooks/src/router.rs)
- [crates/ai-memory-mcp/src/admin.rs](crates/ai-memory-mcp/src/admin.rs)
- [crates/ai-memory-mcp/src/server.rs](crates/ai-memory-mcp/src/server.rs)
- [crates/ai-memory-store/src/lib.rs](crates/ai-memory-store/src/lib.rs)
- [crates/ai-memory-store/src/ops.rs](crates/ai-memory-store/src/ops.rs)
- [crates/ai-memory-store/src/reader.rs](crates/ai-memory-store/src/reader.rs)
- [crates/ai-memory-store/src/writer.rs](crates/ai-memory-store/src/writer.rs)
- [crates/ai-memory-wiki/src/wiki.rs](crates/ai-memory-wiki/src/wiki.rs)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/config-properties.md](docs/config-properties.md)
- [docs/lifecycle-ops.md](docs/lifecycle-ops.md)
- [docs/security-boundaries.md](docs/security-boundaries.md)
- [docs/usage.md](docs/usage.md)

</details>



The `ai-memory` system is a single-binary Rust application designed to provide long-term, shared memory for AI coding agents [docs/ARCHITECTURE.md:7-15](). It functions as a centralized hub that ingests agent lifecycle events, processes them into a structured Markdown wiki, and exposes that knowledge back to agents via the Model Context Protocol (MCP) [docs/ARCHITECTURE.md:7-15]().

The architecture prioritizes a **Markdown-first** approach where the filesystem is the source of truth, complemented by a high-performance SQLite index for retrieval, full-text search, and metadata management [docs/design-decisions.md:40-47]().

Sources: [docs/ARCHITECTURE.md:7-22](), [docs/design-decisions.md:40-47]()

## System Overview & Data Flow

The system operates as a long-running server (`ai-memory serve`) managing data flow from external agent hooks to internal persistence layers [docs/ARCHITECTURE.md:47-60]().

### Data Flow Diagram
This diagram illustrates the transition from agent-initiated events (Natural Language and JSON space) into the internal storage actors (Code Entity Space) using specific code symbols.

```mermaid
graph TD
    subgraph "Agent Space (External)"
        A["AgentCLI"]
        B["HookScript[_lib.sh]"]
    end

    subgraph "ai-memory-hooks (Ingestion)"
        C["RouterPostHook[crates/ai-memory-hooks/src/router.rs]"]
        D["HookEnvelope[crates/ai-memory-hooks/src/payload.rs]"]
        E["SanitizerLayer[ai_memory_core::sanitize::Sanitizer]"]
    end

    subgraph "ai-memory-store (Persistence)"
        F["WriterHandleActor[crates/ai-memory-store/src/writer.rs]"]
        G[("MemorySqlite[crates/ai-memory-store/src/lib.rs]")]
    end

    subgraph "ai-memory-wiki (Source of Truth)"
        H["WikiStruct[crates/ai-memory-wiki/src/wiki.rs]"]
        I[/"MarkdownFiles[wiki/]/]
    end

    A -->|executes| B
    B -->|JSON Payload| C
    C -->|normalizes| D
    D -->|scrubs privacy| E
    E -->|WriteCmd| F
    F -->|SQL Transactions| G
    F -->|Atomic File IO| H
    H -->|writes| I
    I -.->|Watcher Reconciliation| G
```
Sources: [docs/ARCHITECTURE.md:25-61](), [crates/ai-memory-hooks/src/router.rs:1-45](), [crates/ai-memory-store/src/writer.rs:1-20]()

## Dual-Layer Storage Model

The architecture relies on two synchronized storage layers:

1.  **Markdown Wiki (Source of Truth):** A git-versioned directory of Markdown files stored on disk, ensuring memory is human-readable, portable, and easily backed up [docs/design-decisions.md:43-46]().
2.  **SQLite Index (Derived Data):** A SQLite database (`db/memory.sqlite`) containing FTS5 full-text search tables, packed vector embeddings, and relational metadata [crates/ai-memory-store/src/lib.rs:97-120]().

### Storage Interaction Diagram
This diagram maps high-level storage concepts to specific Rust structs and database entities bridging system concepts to code symbols.

```mermaid
graph LR
    subgraph "Code Entity Space"
        W["WikiStruct[crates/ai-memory-wiki/src/wiki.rs]"]
        S["StoreStruct[crates/ai-memory-store/src/lib.rs]"]
        WH["WriterHandleActor[crates/ai-memory-store/src/writer.rs]"]
        RP["ReaderPool[crates/ai-memory-store/src/reader.rs]"]
    end

    subgraph "Physical Storage"
        DB[("MemorySqliteDb[db/memory.sqlite]")]
        FS[/"WikiMarkdownFiles[wiki/*.md]"/]
    end

    W -- "Manages" --> FS
    S -- "Owns" --> WH
    S -- "Spawns" --> RP
    WH -- "Exclusive Write Lock" --> DB
    RP -- "Shared Read Pool" --> DB
    W -- "Triggers Indexing" --> WH
```
Sources: [crates/ai-memory-store/src/lib.rs:112-145](), [crates/ai-memory-wiki/src/wiki.rs:121-140]()

## Core Types and Identity (3-Tuple Scoping)

Every memory item, page, and session is anchored by a universal identity coordinate known as the **3-tuple scoping**: `(WorkspaceId, ProjectId, PagePath)` [crates/ai-memory-core/src/ids.rs:1-7](). 

*   `WorkspaceId`: Top-level tenant or user boundary [crates/ai-memory-core/src/ids.rs:80]().
*   `ProjectId`: Middle coordinate isolating individual code repositories or workspaces [crates/ai-memory-core/src/ids.rs:81]().
*   `PagePath`: POSIX-style relative path inside the wiki tree (e.g., `concepts/foo.md`, `decisions/bar.md`) [crates/ai-memory-core/src/ids.rs:96-105]().

This design prevents cross-project collision and ensures deterministic hierarchy mapping across disk and database indices.

Sources: [crates/ai-memory-core/src/ids.rs:1-105]()

## Subsystems & Child Pages

The core architecture delegates deep responsibilities to specialized sub-modules and child pages:

- [Storage Layer: SQLite Store](#2.1) — Deep dive into single-writer/multi-reader SQLite: `WriterHandle` actor, `ReaderPool`, ops, schema migrations (80 SQL files), FTS5 query building, page ingestion windows, belief/authority tables, and error handling.
- [Wiki Layer: Markdown Filesystem](#2.2) — How the git-versioned Markdown wiki works: atomic writes, `Wiki` coordinator, filesystem watcher, `git2` integration, markdown/frontmatter parsing, ledger, wiki migrations (OKF conformance) and backups.
- [Hook Ingestion Pipeline](#2.3) — How agent lifecycle events flow in: `/hook` and `/hook/batch` endpoints, `HookEnvelope` payload normalization, capture policy, rate limiting, session synthesis, assistant capture, and auto-handoff.
- [Memory Tiers and Retention (Decay, Dream, Experience)](#2.4) — The four memory tiers, decay formula and `DecayCandidate` scoring, forget-sweep, curator, cold-cluster dream pass, entropy filter and experience extraction, pinned/slot immunity.
- [Scope Resolution & Active Project](#2.5) — How `(workspace_id, project_id, path)` identity is resolved: `ActiveProject` markers, store scope module, auto-scope heuristics, CLI `resolve_scope` ladder, and container/host cwd fallbacks.
- [Cross-Project Profile & Rules Promotion](#2.6) — The cross-project profile subsystem: profile harvesting from sessions, classification prompts, core/store/consolidate profile modules, `admin_profile` routes, and promotion of project rules to global scope.

Sources: [crates/ai-memory-store/src/lib.rs:1-40](), [crates/ai-memory-wiki/src/wiki.rs:1-145](), [crates/ai-memory-hooks/src/router.rs:1-35]()

## Cross-Cutting Invariants

*   **Single Binary:** All components (MCP server, HTTP server, CLI, and Background Workers) compile into a single `ai-memory` executable [docs/ARCHITECTURE.md:9-11]().
*   **Privacy First:** A `Sanitizer` layer scrubs sensitive patterns (keys, tokens) before data hits the `WriterHandle` actor [crates/ai-memory-core/src/sanitize.rs:1-40](), [docs/ARCHITECTURE.md:61-63]().
*   **Self-Healing:** Schema migrations run on startup using `refinery`, accompanied by periodic integrity audits ensuring alignment between the SQLite index and Markdown files [docs/design-decisions.md:16](), [crates/ai-memory-store/src/lib.rs:135-146]().
*   **Backpressure & Non-Blocking Hooks:** The `/hook` endpoint responds immediately (`202 Accepted` or `429 Too Many Requests` when saturated) ensuring agent CLIs never block on persistence latency [crates/ai-memory-hooks/src/router.rs:1-10]().

Sources: [docs/ARCHITECTURE.md:9-63](), [docs/design-decisions.md:16](), [crates/ai-memory-store/src/lib.rs:135-146](), [crates/ai-memory-hooks/src/router.rs:1-10]()

---

# Page: Storage Layer: SQLite Store

# Storage Layer: SQLite Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-hooks/src/router.rs](crates/ai-memory-hooks/src/router.rs)
- [crates/ai-memory-mcp/src/admin.rs](crates/ai-memory-mcp/src/admin.rs)
- [crates/ai-memory-store/src/api_credentials.rs](crates/ai-memory-store/src/api_credentials.rs)
- [crates/ai-memory-store/src/lib.rs](crates/ai-memory-store/src/lib.rs)
- [crates/ai-memory-store/src/migrations.rs](crates/ai-memory-store/src/migrations.rs)
- [crates/ai-memory-store/src/ops.rs](crates/ai-memory-store/src/ops.rs)
- [crates/ai-memory-store/src/reader.rs](crates/ai-memory-store/src/reader.rs)
- [crates/ai-memory-store/src/writer.rs](crates/ai-memory-store/src/writer.rs)
- [crates/ai-memory-store/tests/suite/mod.rs](crates/ai-memory-store/tests/suite/mod.rs)
- [crates/ai-memory-wiki/src/wiki.rs](crates/ai-memory-wiki/src/wiki.rs)
- [docs/lifecycle-ops.md](docs/lifecycle-ops.md)
- [docs/security-boundaries.md](docs/security-boundaries.md)

</details>



The storage layer is responsible for the persistence of all memory entities, including raw agent observations, sessions, wiki page metadata, belief states, page authority, and vector embeddings. It implements a **single-writer / multi-reader** architecture to ensure data integrity and eliminate SQLite "database is locked" errors.

## Purpose and Scope

This page provides a deep technical dive into the SQLite storage engine managed by the `ai-memory-store` crate. It covers the `WriterHandle` actor thread, `ReaderPool` concurrency model, schema migrations via `refinery`, FTS5 query building with stopword filtering, page-grain ingestion windows (`valid_from`/`valid_to`), belief and page authority tables, mutating operations (`ops.rs`), and error handling (`StoreError`).

Sources: [crates/ai-memory-store/src/lib.rs:1-10](), [crates/ai-memory-store/src/error.rs:61-164]()

---

## Architecture: WriterHandle Actor & ReaderPool

The system uses a partitioned access model for the SQLite database located at `<data_dir>/db/memory.sqlite` [crates/ai-memory-store/src/lib.rs:1-6]().

### WriterHandle (The Actor)
All mutating operations (`INSERT`, `UPDATE`, `DELETE`) are serialized through a single dedicated OS thread [crates/ai-memory-store/src/writer.rs:1-8]().
- **Implementation**: The `WriterHandle` is a cloneable handle that sends `WriteCmd` variants over an `mpsc` channel to a background worker loop [crates/ai-memory-store/src/writer.rs:13-54]().
- **Concurrency**: By construction, exactly one `rusqlite::Connection` has write access, preventing contention during heavy ingestion or consolidation [crates/ai-memory-store/src/writer.rs:3-8]().
- **Transactions**: Every command (e.g., `UpsertPage`, `PurgeProject`) is executed within its own SQL transaction to maintain atomicity [crates/ai-memory-store/src/ops.rs:1-6]().

### ReaderPool
Read operations are handled by a thread-safe pool of read-only connections [crates/ai-memory-store/src/reader.rs:1-7]().
- **WAL Mode**: The database is opened in Write-Ahead Logging (WAL) mode, allowing unlimited concurrent readers to operate alongside the single writer without blocking [crates/ai-memory-store/src/reader.rs:3-7]().
- **Soft Cap**: The pool maintains a soft cap on active connections to bound file-descriptor usage [crates/ai-memory-store/src/reader.rs:5-7]().

### System Component Interaction
The following diagram bridges Natural Language concepts to the specific Code Entities managing the storage lifecycle.

**Storage Layer Entity Map**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Memory Persistence"]
        B["Concurrent Reading"]
        C["Atomic Updates"]
    end

    subgraph "Code_Entity_Space"
        direction LR
        Store["ai_memory_store_lib"]
        Writer["WriterHandle"]
        Reader["ReaderPool"]
        Ops["ops_rs"]
    end

    A --- Store
    B --- Reader
    C --- Writer
    Writer -- "sends WriteCmd" --> WriterWorker["WriterWorker"]
    WriterWorker -- "executes" --> Ops
    Store -- "manages" --> Writer
    Store -- "manages" --> Reader
```
Sources: [crates/ai-memory-store/src/lib.rs:1-10](), [crates/ai-memory-store/src/writer.rs:1-54](), [crates/ai-memory-store/src/reader.rs:1-7](), [crates/ai-memory-store/src/ops.rs:1-6]().

---

## Schema Migrations & refinery Integration

Database schema evolution is managed via `refinery` [crates/ai-memory-store/src/migrations.rs:1-5](). Migrations are embedded in the binary and run automatically when `Store::open` or migration runners are invoked [crates/ai-memory-store/src/migrations.rs:24-32]().

- **Foreign Keys**: FK enforcement is toggled `OFF` during migration execution to allow table reconstructions and `ON` during runtime to ensure data integrity [crates/ai-memory-store/src/migrations.rs:166-178]().
- **Version Tracking**: The `refinery_schema_history` table tracks applied migrations, supporting checksum verification and repair for cross-platform newline discrepancies [crates/ai-memory-store/src/migrations.rs:35-103]().

**Key Migration Safeguards**
- **Migration History Gap**: If an earlier embedded migration is missing from the store history, `refinery` reports a gap classified as `StoreError::MigrationHistoryGap` [crates/ai-memory-store/src/migrations.rs:130-139]().
- **Data Schema Ahead**: If the store schema version exceeds the binary's supported refinery ceiling, `StoreError::DataSchemaAhead` is returned to prevent unsafe downgrades or version corruption [crates/ai-memory-store/src/migrations.rs:140-146]().

Sources: [crates/ai-memory-store/src/migrations.rs:1-150]()

---

## Page Ingestion Windows & Temporal Validity

The store tracks version timelines at both link grain and page grain to power audit and historical `as_of` queries [crates/ai-memory-store/src/reader.rs:58-102]().

### Page-Grain Ingestion Windows
- **`valid_from`**: Mirrors the version's own creation timestamp [crates/ai-memory-store/src/ops.rs:65-73]().
- **`valid_to`**: Set to the creation timestamp of the superseding version, the retirement instant for successor-less retirements, or `NULL` while the version is latest-live [crates/ai-memory-store/src/ops.rs:65-73]().
- **Backfill**: Managed via batch operations such as `backfill_page_windows` and `backfill_page_windows_in_batches`, ensuring large datasets update without exhausting transaction logs [crates/ai-memory-store/src/ops.rs:70-78]().

**Temporal Window Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        TN["Temporal Validity Tracking"]
    end

    subgraph "Code_Entity_Space"
        Upsert["UpsertPage"]
        NewVersion["NewPage"]
        ValidWindow["backfill_page_windows"]
        QueryWin["not_expired"]
    end

    TN --> Upsert
    Upsert --> NewVersion
    NewVersion --> ValidWindow
    ValidWindow --> QueryWin
```
Sources: [crates/ai-memory-store/src/ops.rs:65-78](), [crates/ai-memory-store/src/reader.rs:58-102]().

---

## Belief & Authority Tables

The storage engine tracks structured confidence and authority metadata across entities through dedicated modules (`ai_memory_store::belief`) [crates/ai-memory-store/src/belief.rs:1-20]().

- **Confidence Calculations**: The `confidence` function and `BeliefInputs` struct evaluate evidence weight and contradiction penalties to compute normalized certainty scores capped at `CONFIDENCE_CAP` [crates/ai-memory-store/src/lib.rs:52-55]().
- **Authority Metrics**: Page authority and source reliability are factored into retrieval weighting, ensuring operator-seeded markdown files or verified multi-session agreements rank higher than noisy ephemeral outputs [crates/ai-memory-store/src/reader.rs:90-105]().

Sources: [crates/ai-memory-store/src/lib.rs:52-55](), [crates/ai-memory-store/src/belief.rs:1-40]()

---

## FTS5 Query Preparation & Search

The store utilizes SQLite's **FTS5** extension for full-text search across pages and raw observations [crates/ai-memory-store/src/fts_query.rs:1-30]().

### FTS5 Query Preparation
To prevent syntax errors from natural language, `prepare_fts5_query` and `prepare_cjk_fts5_query` sanitize inputs [crates/ai-memory-store/src/reader.rs:40-42]().
- It identifies unknown bare column syntax and quotes terms to search keywords rather than FTS5 column filters [crates/ai-memory-store/src/fts_query.rs:1-40]().
- It preserves logical operators like `OR`, `AND`, `NOT`, and `NEAR` [crates/ai-memory-store/src/fts_query.rs:1-40]().
- Multi-word queries are parsed with configurable stopwords via `FtsStopwords` to maximize indexing recall [crates/ai-memory-store/src/fts_query.rs:1-40]().

Sources: [crates/ai-memory-store/src/fts_query.rs:1-40](), [crates/ai-memory-store/src/reader.rs:40-42]()

---

## Mutating Ops & Transaction Boundaries

All state transitions are grouped into atomic transactions implemented in `ops.rs` [crates/ai-memory-store/src/ops.rs:1-6](). Key operations include:
- **`purge_project`**: Deletes project rows, associated sessions, observations, handoffs, and returns a `PurgeSummary` detailing deleted paths for filesystem cleanup [crates/ai-memory-store/src/ops.rs:121-160]().
- **`reorg_sessions`**: Retrofits sessions to per-cwd projects and returns a `ReorgSummary` [crates/ai-memory-store/src/ops.rs:16-26]().
- **Embedding Upserts**: Batches vector embedding writes for persistent similarity search [crates/ai-memory-store/src/ops.rs:64-73]().

Sources: [crates/ai-memory-store/src/ops.rs:1-160]()

---

## Error Handling & Recovery

Errors raised during storage operations are encapsulated in `StoreError` [crates/ai-memory-store/src/error.rs:1-20]().

- **`DataSchemaAhead`**: Triggered when the store has a migration applied that exceeds the binary's supported refinery ceiling, ensuring the binary fails safely instead of opening an incompatible database [crates/ai-memory-store/src/migrations.rs:140-146]().
- **`AmbiguousMatch`**: Prevents resolution collisions when multiple entities match an identity or name without adequate scoping [crates/ai-memory-store/src/error.rs:61-64]().

Sources: [crates/ai-memory-store/src/error.rs:1-20](), [crates/ai-memory-store/src/migrations.rs:140-146]()

---

# Page: Wiki Layer: Markdown Filesystem

# Wiki Layer: Markdown Filesystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-consolidate/src/types.rs](crates/ai-memory-consolidate/src/types.rs)
- [crates/ai-memory-core/src/okf.rs](crates/ai-memory-core/src/okf.rs)
- [crates/ai-memory-web/src/markdown.rs](crates/ai-memory-web/src/markdown.rs)
- [crates/ai-memory-wiki/Cargo.toml](crates/ai-memory-wiki/Cargo.toml)
- [crates/ai-memory-wiki/src/backup.rs](crates/ai-memory-wiki/src/backup.rs)
- [crates/ai-memory-wiki/src/confinement.rs](crates/ai-memory-wiki/src/confinement.rs)
- [crates/ai-memory-wiki/src/error.rs](crates/ai-memory-wiki/src/error.rs)
- [crates/ai-memory-wiki/src/git.rs](crates/ai-memory-wiki/src/git.rs)
- [crates/ai-memory-wiki/src/lib.rs](crates/ai-memory-wiki/src/lib.rs)
- [crates/ai-memory-wiki/src/markdown.rs](crates/ai-memory-wiki/src/markdown.rs)
- [crates/ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs](crates/ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs)
- [crates/ai-memory-wiki/src/watcher.rs](crates/ai-memory-wiki/src/watcher.rs)
- [docs/MIGRATION-2.0.md](docs/MIGRATION-2.0.md)
- [docs/okf.md](docs/okf.md)
- [docs/typed-edges.md](docs/typed-edges.md)

</details>



## Purpose and Scope
The wiki layer (`ai-memory-wiki`) owns the markdown-on-disk source of truth for all persistent memory [crates/ai-memory-wiki/src/lib.rs:1-6](). Its primary responsibilities include coordinating atomic file writes, parsing and emitting frontmatter via `serde-saphyr` [crates/ai-memory-wiki/src/markdown.rs:1-7](), maintaining synchronization with the SQLite index through write-through operations [crates/ai-memory-wiki/src/wiki.rs](), running background filesystem watchers and periodic reconciliations [crates/ai-memory-wiki/src/watcher.rs:1-30](), integrating `libgit2` for version control [crates/ai-memory-wiki/src/git.rs:1-14](), enforcing Open Knowledge Format (OKF) v0.2 conformance and backup-gated migrations [crates/ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs:1-20](), and managing data backups [crates/ai-memory-wiki/src/backup.rs:1-9]().

Sources: [crates/ai-memory-wiki/src/lib.rs:1-17](), [crates/ai-memory-wiki/src/watcher.rs:1-30](), [crates/ai-memory-wiki/src/git.rs:1-14]()

## The Wiki Coordinator and On-Disk Layout
The `Wiki` struct serves as the primary coordinator for all filesystem operations, holding the path to the wiki root (typically `<data_dir>/wiki/`) and interacting with the SQLite storage layer.

Pages are structured hierarchically on disk to prevent namespace collisions across workspaces and projects:
`<wiki_root>/<workspace_id>/<project_id>/<page-path>`

Both `workspace_id` and `project_id` are represented as UUID strings on disk.

### Diagram: Wiki Write and Storage Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        MarkdownFile["MarkdownFile (.md)"]
        GitRepo["GitRepository (.git)"]
    end

    subgraph "CodeEntitySpace"
        WikiStruct["ai_memory_wiki::wiki::Wiki::write_page"]
        ParseFn["ai_memory_wiki::markdown::parse"]
        EmitFn["ai_memory_wiki::markdown::emit"]
        AtomicWrite["ai_memory_wiki::atomic::write_atomic"]
        WriterActor["ai_memory_store::WriterHandle"]
        GitAdapter["ai_memory_wiki::GitAdapter"]
    end

    WikiStruct --> ParseFn
    WikiStruct --> EmitFn
    EmitFn --> AtomicWrite
    AtomicWrite --> MarkdownFile
    WikiStruct --> WriterActor
    WikiStruct --> GitAdapter
    GitAdapter --> GitRepo
```
Sources: [crates/ai-memory-wiki/src/lib.rs:1-31](), [crates/ai-memory-wiki/src/git.rs:34-43]()

## Atomic Writes and Persistence (`atomic.rs`)
Every file owned by the wiki layer is written using a temporary file creation, data synchronization, atomic rename, and parent directory fsync sequence. 

The `write_atomic` function creates a tempfile prefixed with `.ai-memory-tmp.` inside the target file's parent directory, writes the payload, syncs data, and executes persistence logic to handle transient OS constraints. On Windows platforms, sharing and locking violations caused by external indexers or antivirus scanners trigger a bounded linear backoff retry policy [crates/ai-memory-wiki/src/atomic.rs:1-123]().

Sources: [crates/ai-memory-wiki/src/atomic.rs:1-123]()

## Markdown and Frontmatter Parsing (`markdown.rs`)
The markdown parser deliberately bypasses generic crates like `gray_matter` in favor of `serde-saphyr` to prevent comment loss and key reordering corruption during round-trips [crates/ai-memory-wiki/src/markdown.rs:1-7](). 

* `ai_memory_wiki::markdown::parse`: Strips leading UTF-8 BOM characters, identifies the canonical `---\n<yaml>\n---\n` YAML frontmatter block at the document root, and converts it into a `serde_json::Value` while retaining the remaining text as the document body [crates/ai-memory-wiki/src/markdown.rs:43-87]().
* `ai_memory_wiki::markdown::emit`: Serializes `Markdown` structures back to strings via `serde-saphyr` with specific serializer options, omitting empty or null frontmatter blocks [crates/ai-memory-wiki/src/markdown.rs:25-31, 89-115]().
* `ai_memory_wiki::markdown::derive_title`: Resolves page titles using a fallback priority order: frontmatter `title` field, the first `# ` markdown heading in the body, or the file path stem [crates/ai-memory-wiki/src/markdown.rs:117-140]().
* Typed edges (`Relations`, `PageKind`, `SlotKind`) are supported and serialized into frontmatter objects under closed-vocabulary relation keys (`causes`, `fixes`, `contradicts`) [crates/ai-memory-consolidate/src/types.rs:33-81]().

Sources: [crates/ai-memory-wiki/src/markdown.rs:1-140](), [crates/ai-memory-consolidate/src/types.rs:33-81]()

## Filesystem Watcher and Reconciliation Loop (`watcher.rs`)
The `WatcherHandle` coordinates background synchronization between external filesystem modifications and the SQLite database index [crates/ai-memory-wiki/src/watcher.rs:56-61]().

* **Debounced Events**: Implemented via `notify_debouncer_full` with a 300ms debounce window (`DEBOUNCE_WINDOW`) [crates/ai-memory-wiki/src/watcher.rs:48-49, 77-95](). Changes to markdown files trigger event processing, reading disk state and reindexing pages [crates/ai-memory-wiki/src/watcher.rs:5-9](). Own-writes are short-circuited via body hash checks in the store.
* **Reconciliation Pass**: Runs every 30 seconds (`RECONCILE_INTERVAL`), executing a full-tree walk to catch dropped OS events or buffer overflows [crates/ai-memory-wiki/src/watcher.rs:10-15, 45-46, 150-154](). If reconciliation fails consecutively past `DEGRADED_AFTER` (5 failures), error logs escalate to surface degradation [crates/ai-memory-wiki/src/watcher.rs:156-161]().

### Diagram: Watcher and Reconciliation Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FileSystemDir["WikiRootDirectory"]
    end

    subgraph "CodeEntitySpace"
        WatcherHandleStruct["ai_memory_wiki::watcher::WatcherHandle"]
        DebouncerEngine["notify_debouncer_full::new_debouncer_opt"]
        RunLoopTask["ai_memory_wiki::watcher::run_loop"]
        WikiStoreSync["ai_memory_wiki::Wiki::reindex_page"]
    end

    FileSystemDir --> WatcherHandleStruct
    WatcherHandleStruct --> DebouncerEngine
    DebouncerEngine --> RunLoopTask
    RunLoopTask --> WikiStoreSync
```
Sources: [crates/ai-memory-wiki/src/watcher.rs:1-179]()

## Git Integration (`git.rs`)
The `GitAdapter` provides a thread-safe wrapper around `libgit2` for versioning the wiki repository [crates/ai-memory-wiki/src/git.rs:34-43]().

* **Initialization**: Lazily initializes git repositories on wiki open [crates/ai-memory-wiki/src/git.rs:3-6]().
* **Identity Masking**: All commits enforce a fixed author identity (`ai-memory <ai-memory@local>`) defined by `COMMIT_AUTHOR_NAME` and `COMMIT_AUTHOR_EMAIL` to prevent leaking host git configurations [crates/ai-memory-wiki/src/git.rs:25-29]().
* **Path Staging**: Tracks paths modified by internal write paths or watches, staging them for subsequent commits [crates/ai-memory-wiki/src/git.rs:8-13]().
* **Racy Read Handling**: Detects concurrent file modifications via `is_racy_read` and handles backoff retries during staging operations [crates/ai-memory-wiki/src/git.rs:82-98]().

Sources: [crates/ai-memory-wiki/src/git.rs:1-177]()

## Wiki Migrations and OKF Conformance (`m2026_09_okf_conformance.rs`, `backup.rs`)
Structural changes to markdown files and database representations are governed by wiki migrations orchestrated by `run_wiki_migrations` [crates/ai-memory-wiki/src/lib.rs:34]().

The `OkfConformance` migration enforces Open Knowledge Format v0.2 conformance [crates/ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs:28-45](). It gates execution using a verified pre-migration backup of the entire data directory via `snapshot_before_db_migration` taken *before* SQLite schema migrations run, ensuring 1.x restorability [crates/ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs:69-94](). It stores receipt metadata via `BackupReceipt` (`pre-migration-backup.json`) [crates/ai-memory-wiki/src/backup.rs:20-43](). Container environments detect ephemeral home directories through `running_in_container` and default backup destinations to `<data_dir>/backups/` via `destination_dir` [crates/ai-memory-wiki/src/backup.rs:64-120]().

Sources: [crates/ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs:1-161](), [crates/ai-memory-wiki/src/backup.rs:1-161](), [docs/MIGRATION-2.0.md:1-158](), [docs/okf.md:1-124]()

## Event Ledger (`ledger.rs`)
The per-project rolling event log records chronological audit trails under each project root. 

* **File Rotation**: Events are written to `log-YYYY-MM.md` files where the filename is derived dynamically from the event timestamp, ensuring zero in-process rotation overhead and efficient git blob storage.
* **Format**: Lines strictly follow standard log formats, allowing line-filtering tools to parse logs without parsing full markdown.

Sources: [crates/ai-memory-wiki/src/ledger.rs:1-100]()

---

# Page: Hook Ingestion Pipeline

# Hook Ingestion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/src/commands/hook.rs](crates/ai-memory-cli/src/commands/hook.rs)
- [crates/ai-memory-cli/src/commands/render_shared.rs](crates/ai-memory-cli/src/commands/render_shared.rs)
- [crates/ai-memory-core/src/ids.rs](crates/ai-memory-core/src/ids.rs)
- [crates/ai-memory-core/src/ingest_metrics.rs](crates/ai-memory-core/src/ingest_metrics.rs)
- [crates/ai-memory-core/src/lib.rs](crates/ai-memory-core/src/lib.rs)
- [crates/ai-memory-hooks/src/brief_tiers.rs](crates/ai-memory-hooks/src/brief_tiers.rs)
- [crates/ai-memory-hooks/src/capture_policy.rs](crates/ai-memory-hooks/src/capture_policy.rs)
- [crates/ai-memory-hooks/src/lib.rs](crates/ai-memory-hooks/src/lib.rs)
- [crates/ai-memory-hooks/src/payload.rs](crates/ai-memory-hooks/src/payload.rs)
- [crates/ai-memory-hooks/src/recap.rs](crates/ai-memory-hooks/src/recap.rs)
- [crates/ai-memory-hooks/src/session_end_equivalence.rs](crates/ai-memory-hooks/src/session_end_equivalence.rs)
- [crates/ai-memory-hooks/src/synth.rs](crates/ai-memory-hooks/src/synth.rs)
- [crates/ai-memory-hooks/tests/fixtures/capture-policy.json](crates/ai-memory-hooks/tests/fixtures/capture-policy.json)
- [crates/ai-memory-store/tests/suite/session_observations.rs](crates/ai-memory-store/tests/suite/session_observations.rs)
- [docs/design-tiered-session-brief.md](docs/design-tiered-session-brief.md)
- [docs/external-lifecycle.md](docs/external-lifecycle.md)
- [docs/marker-file.md](docs/marker-file.md)

</details>



The Hook Ingestion Pipeline is the primary entry point for passive memory capture. It provides a high-performance, fire-and-forget interface that allows AI coding agents to stream their lifecycle events (prompts, tool calls, session boundaries) into the system without blocking the user experience.

## Pipeline Overview

The pipeline is implemented primarily in the `ai-memory-hooks` crate `[crates/ai-memory-hooks/src/lib.rs:1-81]()`. It transforms raw, agent-specific JSON payloads into normalized `Observation` records and manages the transition of ephemeral session data into the durable wiki. To decouple the agent's hot path from network latency, the CLI supports a local spooling mechanism that buffers events on disk before delivery.

### Data Flow Diagram: Hook Ingestion to Storage
This diagram illustrates the transition from agent events to storage and wiki synthesis, connecting natural language concepts directly to code entities across crates.

```mermaid
graph TD
    subgraph "AgentSpace"
        AgentCLI["Agent CLI"] -->|stdin JSON| NativeCommand["ai_memory_cli::commands::hook"]
        NativeCommand -->|spool_entry| LocalSpool["Local Disk Spool"]
        LocalSpool -->|drain| Endpoints["POST /hook or /hook/batch"]
    end

    subgraph "ai_memory_hooks::router"
        Endpoints -->|axum::extract::Json| HookRouter["router::hook_router"]
        HookRouter -->|parse & normalize| Envelope["payload::HookEnvelope"]
        Envelope -->|resolve_cwd| ProjectCache["router::ProjectCacheStore"]
    end

    subgraph "ai_memory_store & wiki"
        Envelope -->|WriterHandle::send| WriterActor["ai_memory_store::writer::WriterHandle"]
        Envelope -->|synthesize_session_page| WikiLayer["ai_memory_wiki::Wiki"]
    end

    style HookRouter stroke-width:2px
    style Envelope stroke-width:2px
    style WriterActor stroke-width:2px
```
Sources: [crates/ai-memory-hooks/src/lib.rs:1-23](), [crates/ai-memory-hooks/src/payload.rs:1-12](), [crates/ai-memory-hooks/src/synth.rs:53-98]()

## The `/hook` and `/hook/batch` Endpoints

The `/hook` and `/hook/batch` endpoints are exposed via `axum` in `crates/ai-memory-hooks/src/router.rs` `[crates/ai-memory-hooks/src/lib.rs:73-78]()`. They are designed for availability, returning `202 Accepted` immediately after request validation, while heavy operations execute safely in background tasks.

### Backpressure, Rate Limiting, and Concurrency Gates
To prevent memory exhaustion during tool-heavy bursts, the router employs explicit concurrency controls:
*   **In-Flight Limit:** Bounded by `DEFAULT_HOOK_INGEST_MAX_IN_FLIGHT`, returning `429 Too Many Requests` when saturated `[crates/ai-memory-hooks/src/router.rs:73-78]`.
*   **Ingest Gates:** Per-key process gates (`IngestGates`) prevent overlapping retries from racing the original delivery's downstream effects `[crates/ai-memory-hooks/src/router.rs:73-78]()`.

Sources: [crates/ai-memory-hooks/src/router.rs:73-78](), [crates/ai-memory-hooks/src/lib.rs:73-78]()

## Normalization: `HookEnvelope`

Different agent harnesses use varying conventions for lifecycle event names and fields. The `HookEnvelope` struct and associated parsing functions normalize these into a core vocabulary `[crates/ai-memory-hooks/src/payload.rs:1-131]()`.

| Stored Kind | Source Aliases |
| :--- | :--- |
| `session-start` | `SessionStart`, `session_start` |
| `user-prompt` | `UserPromptSubmit`, `beforeSubmitPrompt` |
| `pre-tool-use` | `PreToolUse`, `BeforeTool` |
| `post-tool-use` | `PostToolUse`, `AfterTool`, `postToolUseFailure` |
| `session-end` | `SessionEnd`, `session_end`, `stop` |

Sources: [crates/ai-memory-hooks/src/payload.rs:1-131]()

## Project Resolution and Caching

Every hook event requires a resolved `WorkspaceId` and `ProjectId`. Because hook clients frequently provide only a raw working directory (`cwd`), the system resolves paths dynamically.

### Resolution Steps
1.  **Explicit Overrides:** If the request provides `workspace` or `project` query parameters (from `.ai-memory.toml` marker walk-up), they take precedence `[crates/ai-memory-hooks/src/payload.rs:50-70]()`.
2.  **Project Strategy:** `ProjectStrategy` determines whether to use basename or repo-root resolution `[crates/ai-memory-hooks/src/payload.rs:70-76]()`.
3.  **Caching:** Results are stored in bounded caches to minimize filesystem stat overhead `[crates/ai-memory-hooks/src/router.rs:73-78]()`.

Sources: [crates/ai-memory-hooks/src/payload.rs:50-76](), [crates/ai-memory-hooks/src/router.rs:73-78]()

## Capture Policy & Local Spooling

Before an event is spooled or transmitted, the `CapturePolicy` subsystem inspects repository settings and path rules `[crates/ai-memory-hooks/src/capture_policy.rs:1-67]()`.

### Policy Rules
*   **Capture Mode:** `CaptureMode::Denylist` (default, capture unless excluded) versus `CaptureMode::Allowlist` (require an explicit `.ai-memory.toml` marker) `[crates/ai-memory-hooks/src/capture_policy.rs:35-48]()`.
*   **Dispositions:** Events evaluate to `CaptureDisposition::Keep`, `CaptureDisposition::Drop`, or `CaptureDisposition::MetadataOnly` `[crates/ai-memory-hooks/src/capture_policy.rs:78-88]()`.
*   **Ignore Patterns:** `ignore_paths` blocks specific glob paths up to `MAX_IGNORE_PATTERNS` `[crates/ai-memory-hooks/src/capture_policy.rs:7-12]()`.

Sources: [crates/ai-memory-hooks/src/capture_policy.rs:1-88]()

## Assistant-Message Capture

Certain harnesses attach the assistant's final response turn to `Stop` events (`last_assistant_message`). Because this text can contain sensitive code or secrets, capture is an explicit double opt-in feature `[crates/ai-memory-hooks/src/payload.rs:100-112]()`.

### Data Flow Diagram: Assistant Capture
```mermaid
graph TD
    subgraph "ClientHookTransformation"
        RawPayload["RawPayload"] -->|transform_for_client| AssistantField["ClientAssistantTransform"]
        AssistantField -->|strip raw field| UnconditionalStrip["strip_assistant_message_raw"]
        AssistantField -->|if opted-in & valid| SanitizerPass["Sanitizer & durable_body_cap"]
        SanitizerPass -->|splice marker| ProtocolMarker["_ai_memory_assistant Protocol"]
    end

    subgraph "ServerPersistence"
        ProtocolMarker -->|POST /hook?capture_assistant=1| HookHandler["ai_memory_hooks::router::hook_router"]
        HookHandler -->|validate version & scrub| StorePersistence["WriterHandle / Wiki Persistence"]
    end

    style UnconditionalStrip stroke-width:2px
    style SanitizerPass stroke-width:2px
    style HookHandler stroke-width:2px
```
Sources: [crates/ai-memory-hooks/src/payload.rs:100-112](), [crates/ai-memory-hooks/src/lib.rs:52-54]()

## Session Synthesis and Auto-Handoff

The conclusion of a session converts raw observations into structured wiki memory.

### Session Synthesis
When a `SessionEnd` is processed, `synthesize_session_page` executes `[crates/ai-memory-hooks/src/synth.rs:53-98]()`:
1.  **Tallying:** Aggregates tool calls and prompts `[crates/ai-memory-hooks/src/synth.rs:1-40]()`.
2.  **Title Derivation:** Extracts a title, skipping scaffolding or subagent preambles `[crates/ai-memory-hooks/src/synth.rs:100-150]()`.
3.  **Page Generation:** Creates a `NewPage` under `sessions/<session_id>.md` with an `episodic` tier `[crates/ai-memory-hooks/src/synth.rs:53-98]()`.

### Auto-Handoff Mechanism
Handoffs enable seamless context passing between sequential agent instances `[crates/ai-memory-core/src/handoff.rs:1-74]()`.

```mermaid
sequenceDiagram
    participant AgentA as AgentA (SessionEnd)
    participant Server as ai_memory_hooks::router (/hook)
    participant Writer as ai_memory_store::writer::WriterHandle
    participant AgentB as AgentB (SessionStart)

    AgentA->>Server: POST /hook (event=session-end)
    Note over Server,Writer: WriterHandle::EndSessionWithHandoff
    Server-->>AgentA: 202 Accepted
    
    AgentB->>Server: GET /handoff?agent=claude-code&cwd=...
    Note over Server: router::handle_handoff / fetch_and_accept_handoff
    Server-->>AgentB: 200 OK (HandoffContent baton)
```

Sources: [crates/ai-memory-hooks/src/synth.rs:53-98](), [crates/ai-memory-core/src/handoff.rs:1-74]()

---

# Page: Memory Tiers and Retention (Decay, Dream, Experience)

# Memory Tiers and Retention (Decay, Dream, Experience)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-consolidate/src/auto_improve.rs](crates/ai-memory-consolidate/src/auto_improve.rs)
- [crates/ai-memory-consolidate/src/cold_cluster.rs](crates/ai-memory-consolidate/src/cold_cluster.rs)
- [crates/ai-memory-consolidate/src/curator.rs](crates/ai-memory-consolidate/src/curator.rs)
- [crates/ai-memory-consolidate/src/dream.rs](crates/ai-memory-consolidate/src/dream.rs)
- [crates/ai-memory-consolidate/src/entropy_filter.rs](crates/ai-memory-consolidate/src/entropy_filter.rs)
- [crates/ai-memory-consolidate/src/experience.rs](crates/ai-memory-consolidate/src/experience.rs)
- [crates/ai-memory-consolidate/src/lint.rs](crates/ai-memory-consolidate/src/lint.rs)
- [crates/ai-memory-consolidate/src/sweep.rs](crates/ai-memory-consolidate/src/sweep.rs)
- [crates/ai-memory-consolidate/tests/fixtures/contradiction_evidence.json](crates/ai-memory-consolidate/tests/fixtures/contradiction_evidence.json)
- [crates/ai-memory-consolidate/tests/suite/aging_lifecycle.rs](crates/ai-memory-consolidate/tests/suite/aging_lifecycle.rs)
- [crates/ai-memory-consolidate/tests/suite/cold_cluster_sweep.rs](crates/ai-memory-consolidate/tests/suite/cold_cluster_sweep.rs)
- [crates/ai-memory-consolidate/tests/suite/contradiction_lint.rs](crates/ai-memory-consolidate/tests/suite/contradiction_lint.rs)
- [crates/ai-memory-consolidate/tests/suite/dream_pass.rs](crates/ai-memory-consolidate/tests/suite/dream_pass.rs)
- [crates/ai-memory-consolidate/tests/suite/entropy_experience.rs](crates/ai-memory-consolidate/tests/suite/entropy_experience.rs)
- [crates/ai-memory-store/migrations/V62__page_ingestion_windows.sql](crates/ai-memory-store/migrations/V62__page_ingestion_windows.sql)
- [crates/ai-memory-store/src/decay.rs](crates/ai-memory-store/src/decay.rs)
- [crates/ai-memory-store/src/testdata/V62__page_ingestion_windows.pre776.sql](crates/ai-memory-store/src/testdata/V62__page_ingestion_windows.pre776.sql)
- [docs/design-memory-aging.md](docs/design-memory-aging.md)
- [docs/design-page-ingestion-windows.md](docs/design-page-ingestion-windows.md)
- [docs/temporal.md](docs/temporal.md)

</details>



## Purpose and Scope

This page covers the memory lifecycle management subsystem in `ai-memory`, spanning memory tiering, retention calculation, forget-sweeps, rule-based curation, cold-cluster deduplication (the "dream" pass), and cross-session experience extraction with entropy filtering. It details how the engine balances high-signal permanent knowledge against transient episodic noise using zero-LLM mathematical primitives and supervised consolidation passes.

Sources: [crates/ai-memory-core/src/page.rs:22-31](), [crates/ai-memory-store/src/decay.rs:1-12](), [crates/ai-memory-consolidate/src/sweep.rs:1-29]()

---

## Memory Tiers and Immunity Rules

Every page in the system is assigned to one of four memory tiers defined in the `Tier` enum:

| Tier | Purpose | Retention Characteristics |
| :--- | :--- | :--- |
| **Working** | Current session context: last N observations and active files. | Rapid decay; intended to be consolidated or forgotten quickly. |
| **Episodic** | Per-session summaries with concept tags and files touched. | Moderate decay; only episodic pages are subject to M8 decay scores. [crates/ai-memory-consolidate/src/sweep.rs:7-9]() |
| **Semantic** | Distilled facts, preferences, and architecture notes. | High retention; skipped by the M8 decay formula pass. [crates/ai-memory-consolidate/src/sweep.rs:7-8]() |
| **Procedural** | Repeated patterns and system-level guidelines. | Maximum retention; skipped by the M8 decay formula pass. [crates/ai-memory-consolidate/src/sweep.rs:7-8]() |

### Pinned and Slot Immunity
Certain pages are immune to decay and forget-sweeps regardless of their tier:
*   **Pinned Pages**: Pages with `pinned: true` in their frontmatter or the `pinned` schema flag [crates/ai-memory-consolidate/src/sweep.rs:8-9]().
*   **Slot Pages**: Pages residing in `_slots/` (e.g., active project focus).
*   **Rule Pages**: Pages in `_rules/` containing system-level instructions.

Sources: [crates/ai-memory-core/src/page.rs:22-31](), [crates/ai-memory-consolidate/src/sweep.rs:7-15]()

---

## Decay Formula and DecayCandidate Scoring

The retention score of a page is calculated using a reinforcement-based decay formula implemented in `retention_score_with_breadth` [crates/ai-memory-store/src/decay.rs:94-120](). 

### Scoring Math
```
retention = salience · exp(−λ · age_days) + σ · ln(1 + access_count) · exp(−μ · days_since_access) · breadth
```

*   **Time Term**: `salience * exp(-lambda * age_days)` penalizes age since `updated_at` [crates/ai-memory-store/src/decay.rs:113]().
*   **Access Term**: `sigma * ln(1 + access_count) * exp(-mu * days_since_access) * breadth` rewards total hits, weighted by recency and actor breadth [crates/ai-memory-store/src/decay.rs:116-118]().
*   **Salience**: Clamped between `0.25` and `2.0`, adjusted via feedback (`Helpful`, `Stale`, `Wrong`) [crates/ai-memory-store/src/decay.rs:126-154]().

### Natural Language to Code Entity: Forget Sweep Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ForgetSweepCommand"] --> B["IdentifyColdPages"]
    end

    subgraph "CodeEntitySpace"
        B --> C["run_sweep"]
        C --> D["DecayCandidate"]
        D --> E["retention_score_with_breadth"]
        E -- "Score < cold_threshold" --> F["EvictedPage"]
        F --> G["Wiki::delete_page"]
        G --> H["SQLitePagesTable"]
    end
```

Sources: [crates/ai-memory-store/src/decay.rs:1-120](), [crates/ai-memory-consolidate/src/sweep.rs:47-90]()

---

## The Forget-Sweep Process

The `forget-sweep` process runs maintenance passes via `run_sweep` [crates/ai-memory-consolidate/src/sweep.rs:83-88]() in a specific order:

1.  **TTL Pass**: Hard-deletes pages whose frontmatter `expires_at` timestamp is in the past, bypassing pins and tier checks [crates/ai-memory-consolidate/src/sweep.rs:11-15]().
2.  **Episodic Decay Pass**: Evicts episodic pages scoring below `cold_threshold` by removing the Markdown file and creating a decay tombstone in SQLite [crates/ai-memory-consolidate/src/sweep.rs:7-9]().
3.  **Hard-Delete Pass**: Purges tombstones and supersession ancestry older than `hard_delete_after_days` [crates/ai-memory-consolidate/src/sweep.rs:17-19]().
4.  **Observation Prune Pass**: Deletes raw session observations older than `ObservationRetention::days` for sessions already distilled into a live page [crates/ai-memory-consolidate/src/sweep.rs:22-28]().

### Memory Retention Architecture

```mermaid
graph LR
    subgraph "SQLiteStore"
        T1["pages_table"] -- "access_count, updated_at" --> SC["SweepLogic"]
        T1 -- "expires_at" --> TTL["TTLPass"]
        OBS["observations_table"] -- "session_id" --> PRUNE["PrunePass"]
    end

    subgraph "ConsolidateLogic"
        SC -- "retention_score_with_breadth" --> DC["decay_module"]
        TTL -- "Hard Delete" --> WH["WriterHandle"]
        PRUNE -- "Batch Delete" --> WH
    end

    subgraph "FilesystemWiki"
        WH -- "Wiki::delete_page" --> FS["MarkdownFiles"]
    end
```

Sources: [crates/ai-memory-consolidate/src/sweep.rs:1-29](), [crates/ai-memory-store/src/decay.rs:1-117]()

---

## The Curator Report

The rule-based curator (`run_curator_report` [crates/ai-memory-consolidate/src/curator.rs:78]()) scans the store for maintenance findings without performing destructive actions:
*   **`cold_episodic`**: Predicts which episodic pages fall below `cold_threshold` [crates/ai-memory-consolidate/src/curator.rs:122-171]().
*   **`stale_slot`**: Flags outdated `_slots/` or `_slots/current-focus.md` files exceeding age thresholds [crates/ai-memory-consolidate/src/curator.rs:180-195]().
*   **Duplicate Titles & Dangling Links**: Detects structural anomalies across project scopes [crates/ai-memory-consolidate/src/curator.rs:178]().

Sources: [crates/ai-memory-consolidate/src/curator.rs:1-120]()

---

## Cold-Cluster Dream Pass (A3)

The A3 "dream" pass (`cold_cluster.rs`) performs zero-LLM deduplication over cold episodic pages using DBSCAN clustering over vector embeddings [crates/ai-memory-consolidate/src/cold_cluster.rs:1-15]().

### Algorithm and Data Flow
1.  **Adaptive Epsilon (`adaptive_eps`)**: Computes the k-distance elbow (kneedle algorithm) over sorted k-nearest-neighbor cosine distances, bounded by `max_eps` [crates/ai-memory-consolidate/src/cold_cluster.rs:42-77]().
2.  **DBSCAN (`dbscan`)**: Groups near-duplicate pages based on cosine distance (`1 - cosine_similarity`) [crates/ai-memory-consolidate/src/cold_cluster.rs:125-171]().
3.  **Collapse**: The highest-retention member survives; other cluster members are superseded with a merge note pointing to the survivor, preserving keep-tokens and provenance [crates/ai-memory-consolidate/src/sweep.rs:88-112]().

### Natural Language to Code Entity: Cold-Cluster Dream Pass

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DreamPassTrigger"] --> B["LoadColdEpisodicVectors"]
    end

    subgraph "CodeEntitySpace"
        B --> C["adaptive_eps"]
        C --> D["dbscan"]
        D --> E["MergedCluster"]
        E --> F["Wiki::write_page"]
        F --> G["SQLitePageEvidenceTable"]
    end
```

Sources: [crates/ai-memory-consolidate/src/cold_cluster.rs:1-171](), [crates/ai-memory-consolidate/src/sweep.rs:88-112]()

---

## Entropy Filter and Experience Extraction (A4)

Cross-session abstraction is driven by `run_experience_review` [crates/ai-memory-consolidate/src/experience.rs:67](), which evaluates the last $N$ session summary pages side-by-side to extract persistent workflows, preferences, and contradictions.

### Entropy Filter (`entropy_filter.rs`)
The A4 boilerplate pre-filter runs prior to consolidation to skip low-information text without incurring LLM costs or deleting data [crates/ai-memory-consolidate/src/entropy_filter.rs:1-17]():
*   **NearEmpty**: Non-whitespace character count below `min_chars` [crates/ai-memory-consolidate/src/entropy_filter.rs:145-148]().
*   **LowEntropy**: Shannon entropy per character below `min_bits_per_char` [crates/ai-memory-consolidate/src/entropy_filter.rs:150-152]().
*   **Repetitive**: Repetition ratio (`1 - distinct_tokens / total_tokens`) exceeds `max_repetition_ratio` [crates/ai-memory-consolidate/src/entropy_filter.rs:153-167]().

Sources: [crates/ai-memory-consolidate/src/entropy_filter.rs:1-167](), [crates/ai-memory-consolidate/src/experience.rs:67-121]()

---

# Page: Scope Resolution & Active Project

# Scope Resolution & Active Project

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-core/fixtures/remote_identity_cases.json](crates/ai-memory-core/fixtures/remote_identity_cases.json)
- [crates/ai-memory-core/src/active_project.rs](crates/ai-memory-core/src/active_project.rs)
- [crates/ai-memory-core/src/repository_identity.rs](crates/ai-memory-core/src/repository_identity.rs)
- [crates/ai-memory-hooks/tests/suite/idle_end.rs](crates/ai-memory-hooks/tests/suite/idle_end.rs)
- [crates/ai-memory-mcp/tests/suite/admin_metrics.rs](crates/ai-memory-mcp/tests/suite/admin_metrics.rs)
- [crates/ai-memory-mcp/tests/suite/autoscope_multiuser.rs](crates/ai-memory-mcp/tests/suite/autoscope_multiuser.rs)
- [crates/ai-memory-mcp/tests/suite/recap_identity.rs](crates/ai-memory-mcp/tests/suite/recap_identity.rs)
- [crates/ai-memory-mcp/tests/suite/stress_autoscope.rs](crates/ai-memory-mcp/tests/suite/stress_autoscope.rs)
- [crates/ai-memory-store/src/project_authz.rs](crates/ai-memory-store/src/project_authz.rs)
- [crates/ai-memory-store/src/project_coordinates.rs](crates/ai-memory-store/src/project_coordinates.rs)
- [crates/ai-memory-store/src/scope.rs](crates/ai-memory-store/src/scope.rs)
- [crates/ai-memory-store/tests/suite/identity_resolution.rs](crates/ai-memory-store/tests/suite/identity_resolution.rs)
- [docs/auto-scope.md](docs/auto-scope.md)
- [docs/design-per-project-authz.md](docs/design-per-project-authz.md)

</details>



This page details the technical architecture of identity resolution in `ai-memory`. It covers how operations are bound to the universal `(WorkspaceId, ProjectId, PagePath)` 3-tuple, how active projects are tracked across stateless boundaries via `ActiveProject`, how the storage layer resolves scopes without implicit side effects using `ai_memory_store::ScopeResolver`, how per-project authorization and repository identities (`V70__project_identity.sql`) protect shared servers, and how the CLI client ladders through explicit flags, markers, and fallback heuristics.

---

## 1. The Universal 3-Tuple Identity Model

Every record, page, and observation in `ai-memory` is anchored by a strongly-typed coordinate triplet: `WorkspaceId`, `ProjectId`, and `PagePath`. This isolates projects across workspaces while providing deterministic filesystem mappings.

*   `WorkspaceId` and `ProjectId` are UUID v7 newtypes providing time-ordered identifiers [crates/ai-memory-core/src/ids.rs:18-81]().
*   `PagePath` encapsulates relative paths within the wiki tree, enforcing POSIX-style `/` separators while rejecting absolute paths, Windows drive prefixes, backslashes, and dot segments (`.` or `..`) [crates/ai-memory-core/src/ids.rs:96-158]().

```rust
// Core coordinate representation in crates/ai-memory-core/src/ids.rs
pub struct ResolvedScope {
    pub workspace_id: WorkspaceId,
    pub project_id: ProjectId,
}
```

Sources: `crates/ai-memory-core/src/ids.rs:1-158`

---

## 2. In-Process Active Project State (`ActiveProject`) & Auto-Scope Heuristics

Because the Model Context Protocol (MCP) transport carries no working-directory context (`cwd`), tools like `memory_query` require an in-process mechanism to infer the active project from foreground agent lifecycle events [crates/ai-memory-core/src/active_project.rs:1-19](). 

`ActiveProject` manages this shared pointer using three distinct isolation modes defined by `ActiveProjectMode` [crates/ai-memory-core/src/active_project.rs:91-103]() and mid-session routing configured via `MidSessionRouting` [crates/ai-memory-core/src/active_project.rs:126-137]().

Title: ActiveProject Code Entity Space Integration
```mermaid
graph TD
    IncomingReq["Incoming MCP or Hook Request"] --> EvalMode["ActiveProjectMode Evaluation"]
    
    EvalMode -->|Single| GlobalSlot["Process-wide Slot Last-Write-Wins"]
    EvalMode -->|PerSession| SessionMap["Keyed by session_id"]
    EvalMode -->|PerActor| ActorMap["Keyed by user, session_id and Identity Slot"]
    
    GlobalSlot --> ResolveTuple["Resolved WorkspaceId, ProjectId Tuple"]
    SessionMap --> ResolveTuple
    ActorMap --> ResolveTuple
```
*Sources: `crates/ai-memory-core/src/active_project.rs:65-138`, `docs/auto-scope.md:1-34`*

### Isolation Modes & Memory Bounds
*   **`Single`**: The legacy process-wide slot with last-write-wins semantics [crates/ai-memory-core/src/active_project.rs:95]().
*   **`PerSession`**: Keys pointers by `session_id` to isolate concurrent agent runs within the same operator workspace [crates/ai-memory-core/src/active_project.rs:97-98]().
*   **`PerActor` (Default)**: Keys by `(user, session_id)` while maintaining user-only slots for session-less requests [crates/ai-memory-core/src/active_project.rs:99-103](). Entries are bound by an eviction TTL (`DEFAULT_PER_KEY_TTL`) and a maximum entry cap (`DEFAULT_MAX_ENTRIES`) enforced via `std::sync::RwLock` [crates/ai-memory-core/src/active_project.rs:64-80]().

Sources: `crates/ai-memory-core/src/active_project.rs:1-1806`, `docs/auto-scope.md:1-320`

---

## 3. Storage Scope Resolution (`ai_memory_store::ScopeResolver`)

HTTP admin routes, MCP tools, and web APIs delegate scope validation to `ScopeResolver` in the storage layer [crates/ai-memory-store/src/scope.rs:1-7](). This module enforces strict boundaries: reads never create scopes, while explicit writes allow workspace and project provisioning.

Title: ScopeResolver Code Entity Flow
```mermaid
sequenceDiagram
    participant Client as "MCP or HTTP Client"
    participant SR as "ai_memory_store::ScopeResolver"
    participant DB as "project_coordinates::matches"
    
    Client->>SR: "lookup_existing_scope()"
    SR->>DB: "Query projects table via SQLite index"
    alt Scope Exists
        DB-->>SR: "Match Found"
        SR-->>Client: "ResolvedScope (Explicit / Session)"
    else Scope Missing (Read Path)
        DB-->>SR: "None"
        SR-->>Client: "ScopeResolutionError::ProjectNotFound"
    else Scope Missing (Write Path)
        Client->>SR: "create_explicit_scope()"
        SR->>DB: "Insert or Promote Scope"
        DB-->>SR: "ResolvedWriteScope"
        SR-->>Client: "ResolvedScope"
    end
```
*Sources: `crates/ai-memory-store/src/scope.rs:1-165`, `crates/ai-memory-store/src/project_coordinates.rs:103-167`*

### Scope Sources and Error Handling
`ScopeSource` categorizes where a read coordinate originated (`Explicit`, `Session`, `SharedSlot`, `StartupSeed`, `Default`, or `DefaultAfterMismatch`) [crates/ai-memory-store/src/scope.rs:71-89](). 

If scope resolution fails, `ScopeResolutionError` returns structured failure statuses (such as `WorkspaceProjectPairRequired`, `AmbiguousUnscopedWrite`, or `ProjectNotFound`) which ensure bad inputs fail closed rather than mutating unintended scopes [crates/ai-memory-store/src/scope.rs:125-165]().

Sources: `crates/ai-memory-store/src/scope.rs:1-2769`, `crates/ai-memory-store/src/project_coordinates.rs:1-422`

---

## 4. Per-Project Authorization & Repository Identity Routing (#708)

On multi-user servers, attribution records *who* made a write but does not gate *whether* they were allowed to touch a given project. The `ai_memory_store::project_authz` module provides a single typed decision point (`authorize_project`) consulted by `ScopeResolver` [crates/ai-memory-store/src/project_authz.rs:1-8].

*   **AccessMode**: Stored in `projects.access_mode` (V68), values are either `AccessMode::Open` or `AccessMode::Restricted` [crates/ai-memory-store/src/project_authz.rs:54-61]().
*   **GrantLevel**: Stored in `project_grants.level`, supporting `GrantLevel::Read` and `GrantLevel::Write` [crates/ai-memory-store/src/project_authz.rs:87-94]().
*   **Repository Identity (V70)**: `V70__project_identity.sql` adds `identity` and `identity_source` columns to the `projects` table along with a unique partial index (`idx_projects_identity`) to prevent folder-name collisions across distinct codebases [crates/ai-memory-store/migrations/V70__project_identity.sql:29-44](). `RepositoryIdentity` normalizes URLs and marker specifications across clients [crates/ai-memory-core/src/repository_identity.rs:1-163]().

Sources: `crates/ai-memory-store/src/project_authz.rs:1-693`, `crates/ai-memory-core/src/repository_identity.rs:1-1262`, `crates/ai-memory-store/migrations/V70__project_identity.sql:1-45`

---

## 5. CLI Scope Resolution Ladder (`resolve_scope`) & Container/Host Cwd Fallbacks

When invoking CLI operations, the effective `(workspace, project)` pair is resolved independently using a prioritized ladder [crates/ai-memory-cli/src/commands/mod.rs:88-106]().

Title: CLI Resolution Ladder Execution
```mermaid
graph TD
    Start["CLI Invocation with Flags or Cwd"] --> CheckExplicit["1. Explicit Flags (--workspace / --project)"]
    
    CheckExplicit -->|Provided| ReturnExplicit["Use Explicit Values"]
    CheckExplicit -->|Omitted| CheckMarker["2. Nearest .ai-memory.toml Marker Walk"]
    
    CheckMarker -->|Found Marker| EvaluateMarker["Extract workspace and project or derive from repo or basename"]
    EvaluateMarker --> ReturnMarker["Use Marker-Derived Scope"]
    
    CheckMarker -->|No Marker Found| Fallback["3. Fall back to DEFAULT_WORKSPACE and cwd chain"]
    Fallback --> ReturnDefault["Use DEFAULT_WORKSPACE / scratch"]
```
*Sources: `crates/ai-memory-cli/src/commands/mod.rs:88-139`*

### Resolution Order
1.  **Explicit CLI Flags**: `--workspace` and `--project` passed directly to the command take immediate precedence if non-empty [crates/ai-memory-cli/src/commands/mod.rs:135-146]().
2.  **Marker Discovery (`.ai-memory.toml`)**: Walks up the directory tree to inspect workspace declarations and project pinning rules (such as `repo-root` or `basename(cwd)`) [crates/ai-memory-cli/src/commands/mod.rs:147-187](). Setting `AI_MEMORY_IGNORE_MARKER=1` bypasses this rung entirely [crates/ai-memory-cli/src/commands/mod.rs:134]().
3.  **Global Fallbacks**: Defaults to `DEFAULT_WORKSPACE` (`"default"`) and cwd-derived project strings [crates/ai-memory-cli/src/commands/mod.rs:96-97]().

Sources: `crates/ai-memory-cli/src/commands/mod.rs:88-187`

---

# Page: Cross-Project Profile & Rules Promotion

# Cross-Project Profile & Rules Promotion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/src/commands/profile.rs](crates/ai-memory-cli/src/commands/profile.rs)
- [crates/ai-memory-consolidate/prompts/profile_classify_system.md](crates/ai-memory-consolidate/prompts/profile_classify_system.md)
- [crates/ai-memory-consolidate/src/profile.rs](crates/ai-memory-consolidate/src/profile.rs)
- [crates/ai-memory-consolidate/tests/suite/profile_harvest.rs](crates/ai-memory-consolidate/tests/suite/profile_harvest.rs)
- [crates/ai-memory-core/src/profile.rs](crates/ai-memory-core/src/profile.rs)
- [crates/ai-memory-core/src/scaffolding.rs](crates/ai-memory-core/src/scaffolding.rs)
- [crates/ai-memory-mcp/src/admin_profile.rs](crates/ai-memory-mcp/src/admin_profile.rs)
- [crates/ai-memory-mcp/tests/suite/admin_profile_routes.rs](crates/ai-memory-mcp/tests/suite/admin_profile_routes.rs)
- [docs/cross-project-profile.md](docs/cross-project-profile.md)
- [docs/design-cross-project-profile.md](docs/design-cross-project-profile.md)

</details>



## Purpose & Scope
This page details the cross-project profile subsystem in `ai-memory`, which eliminates the friction of switching projects by harvesting, converging, and injecting user preferences, tooling choices, and working styles across all projects and harnesses [docs/cross-project-profile.md:1-14](). It covers the underlying data structures, harvesting heuristics, structured LLM classification via `ai-memory-consolidate::profile`, zero-LLM fallbacks, storage schemas, administrative REST routes in `ai-memory-mcp::admin_profile`, and the conceptual bridge to rules promotion [docs/design-cross-project-profile.md:1-5]().

Sources: [docs/cross-project-profile.md:1-14](), [docs/design-cross-project-profile.md:1-5]()

---

## Core Types & Scope Resolution

The cross-project profile relies on a 3-tuple scoping model managed by `ai-memory-core::profile` that dynamically determines where profile wiki pages reside based on deployment configurations (single-user vs. multi-user) and sharing flags (`[profile] share`) [crates/ai-memory-core/src/profile.rs:1-10]().

### Scoping Variants
- **Global (`EffectiveProfileShare::Global`)**: Stored in `default/_global` under the `profile/` path prefix (`PROFILE_PATH_PREFIX`). Shared across all workspaces for single-operator servers [docs/design-cross-project-profile.md:103-111]().
- **Workspace (`EffectiveProfileShare::Workspace`)**: Stored within each workspace under the reserved project name `_profile` (`WORKSPACE_PROFILE_PROJECT`) [crates/ai-memory-core/src/profile.rs:21-22]().
- **User (`EffectiveProfileShare::User`)**: Stored in a restricted project named `_profile.<user_id>` (`USER_PROFILE_PROJECT_PREFIX`) inside the default workspace, keyed by immutable `UserId` to guarantee strict data isolation between human operators in multi-user environments [crates/ai-memory-core/src/profile.rs:24-35]().

```mermaid
graph TD
    subcode["Code Entity Space: ai-memory-core::profile"]
    Config["ProfileShare Config"] -->|Auto| SingleUser{"Single Operator?"}
    SingleUser -->|Yes| Global["EffectiveProfileShare::Global (default/_global)"]
    SingleUser -->|No| User["EffectiveProfileShare::User (_profile.<user_id>)"]
    Config -->|Global| Global
    Config -->|Workspace| Workspace["EffectiveProfileShare::Workspace (_profile)"]
    Config -->|User| User
    Config -->|Off| Disabled["Profile Disabled"]

    Sources: [crates/ai-memory-core/src/profile.rs:53-154]()
```
Sources: [crates/ai-memory-core/src/profile.rs:1-154](), [docs/design-cross-project-profile.md:103-126]()

---

## Profile Harvesting & Convergence Subsystem

Profile maintenance is handled by a batch pass (`run_profile_pass`) implemented in `ai-memory-consolidate::profile` comprising two primary phases: **Harvest** and **Converge** [crates/ai-memory-consolidate/src/profile.rs:1-25]().

```mermaid
sequenceDiagram
    participant CLI as "ai-memory profile rebuild"
    participant API as "/admin/profile/rebuild"
    participant Harvester as "ai-memory-consolidate::profile"
    participant DB as "Store (SQLite + FTS5)"
    participant LLM as "LlmProvider / complete_structured"
    participant Wiki as "Wiki (Markdown Filesystem)"

    CLI->>API: POST /admin/profile/rebuild
    API->>Harvester: run_profile_pass(...)
    Harvester->>DB: Scan contributing project sessions & user prompts
    alt LLM Enabled
        Harvester->>LLM: CLASSIFY_SYSTEM_PROMPT (batches of 20)
        LLM--json->Harvester: Structured ProfileCandidate rows
    else Zero-LLM Fallback
        Harvester->>Harvester: Regex & PREFERENCE_MARKERS scan
    end
    Harvester->>DB: Insert into profile_candidates
    Harvester->>Harvester: Group by topic (Jaccard similarity >= 0.5)
    Harvester->>Wiki: Write profile/<category>/<slug>.md (supersedes old)
    Harvester--->API: ProfilePassReport
    API--->CLI: JSON metrics
```
Sources: [crates/ai-memory-consolidate/src/profile.rs:1-85](), [crates/ai-memory-mcp/src/admin_profile.rs:45-59]()

### Harvest Phase
For each contributing project (`profile_contribute = true`), the subsystem scans recent user prompts (`ObservationKind::UserPrompt`), curated pages (`_rules/`, `decisions/`, `gotchas/`, `procedures/`), and stack signals [crates/ai-memory-store/src/profile.rs:167-191](). Tool outputs are strictly excluded [crates/ai-memory-consolidate/src/profile.rs:8-9]().
- **Markers & Filters**: Sentences are evaluated against `PREFERENCE_MARKERS`, `GENERAL_MARKERS`, and `CAPABILITY_WORDS` to separate durable preferences from harness scaffolding and session-specific task instructions [crates/ai-memory-consolidate/src/profile.rs:83-188]().
- **Structured LLM Classification**: When an LLM provider is configured, sentences are processed via `complete_structured_with_operation_id` using `CLASSIFY_SYSTEM_PROMPT` in batches of 20 (`CLASSIFY_BATCH`) [crates/ai-memory-consolidate/src/profile.rs:37-40, 75](). If LLM execution fails, the system falls back to a deterministically complete zero-LLM path.

### Convergence Phase
Candidates are grouped by topic across projects using Jaccard token overlap (`TOPIC_OVERLAP_THRESHOLD = 0.5`) [crates/ai-memory-consolidate/src/profile.rs:53-61]().
- **Latest Ruling Wins**: Within any overlapping group, the newest statement supersedes older ones ("OptChat's latest ruling wins"). The previous page remains intact via the wiki's supersession chain (invariant #16: supersede, never destroy) [crates/ai-memory-consolidate/src/profile.rs:13-15](), [docs/design-cross-project-profile.md:71-73]().
- **Provenance Stamping**: Pages written by the harvester carry the frontmatter stamp `generated_by: profile-harvest` (`PROFILE_GENERATED_BY`) [crates/ai-memory-consolidate/src/profile.rs:54-55](). Hand-edited or third-party pages are never overwritten.

Sources: [crates/ai-memory-consolidate/src/profile.rs:1-205](), [docs/design-cross-project-profile.md:65-96]()

---

## Storage & Wiki Representation

Profile entries are stored as standard Markdown wiki pages under the `profile/` prefix (`PROFILE_PATH_PREFIX`) within the designated profile scope project [crates/ai-memory-core/src/profile.rs:18-20](), [crates/ai-memory-store/src/profile.rs:122-165]().

### Database Tables & Functions
- **`profile_candidates`**: Stores raw harvested findings with their source attribution (`ProfileCandidateSource`) before convergence [crates/ai-memory-consolidate/src/profile.rs:8-9]().
- **`profile_entries`**: Queried via store modules to load unexpired profile Markdown pages into bounded session-start digests (`render_digest`) [crates/ai-memory-core/src/profile.rs:6-7](), [crates/ai-memory-store/src/profile.rs:122-165]().
- **`project_stack_tags`**: Scans recent observations to extract technology tags (e.g., `rust`, `typescript`, `python`) to filter profile entries injected into active sessions [crates/ai-memory-store/src/profile.rs:167-191]().

Sources: [crates/ai-memory-core/src/profile.rs:1-177](), [crates/ai-memory-store/src/profile.rs:122-191]()

---

## Admin HTTP API & CLI Integration

Administrative control over profiles is exposed through `/admin/profile/*` endpoints implemented in `ai-memory-mcp::admin_profile` and consumed by the thin-client CLI dispatcher in `ai-memory-cli::commands::profile` [crates/ai-memory-cli/src/commands/profile.rs:1-10](), [crates/ai-memory-mcp/src/admin_profile.rs:1-8]()

### Route Table
| Endpoint | Method | Description |
|---|---|---|
| `/admin/profile/status` | `GET` | Returns effective mode, settings, entry count, and opt-outs [crates/ai-memory-mcp/src/admin_profile.rs:49](), [crates/ai-memory-mcp/src/admin_profile.rs:178-181]() |
| `/admin/profile/list` | `GET` | Lists all profile entries, scope tags, and enforcement flags [crates/ai-memory-mcp/src/admin_profile.rs:50]() |
| `/admin/profile/review` | `GET` | Reports active entries and waiting habits below the project threshold [crates/ai-memory-mcp/tests/suite/admin_profile_routes.rs:142-160]() |
| `/admin/profile/apply` | `GET` | Generates the managed configuration block for repository rules files [crates/ai-memory-mcp/src/admin_profile.rs:52]() |
| `/admin/profile/rebuild` | `POST` | Triggers a full harvest and convergence pass across contributing projects [crates/ai-memory-mcp/src/admin_profile.rs:53]() |

On multi-user deployments, all profile admin routes are protected by `require_root_for_multiuser_admin`, restricting execution to root actors (`AuthLevel::Root`) [crates/ai-memory-mcp/src/admin_profile.rs:53-99]().

Sources: [crates/ai-memory-mcp/src/admin_profile.rs:1-99](), [crates/ai-memory-cli/src/commands/profile.rs:1-37]()

---

## Rules Promotion & Cross-Project Bridging

While the cross-project profile automatically injects common preferences as defaults into session prompts, more permanent architectural guardrails may require explicit promotion into repository rule files (`AGENTS.md` / `CLAUDE.md`) [docs/design-rules-promotion.md:1-25]().

```mermaid
graph TD
    subcode["Code Entity Space: Rules & Profile Promotion Pipeline"]
    Session["Session Observations"] -->|Harvest| Candidate["profile_candidates / _rules/ pages"]
    Candidate -->|ai-memory profile apply| ManagedBlock["Managed Block in AGENTS.md / CLAUDE.md"]
    Candidate -->|SessionStart Briefing| ProfileDigest["🧭 ai-memory Profile Digest"]
    ProfileDigest -->|Fallback Default| AgentExecution["Agent Execution Context"]
    ManagedBlock -->|Governed Rule Override| AgentExecution

    Sources: [docs/design-cross-project-profile.md:15-51](), [docs/design-rules-promotion.md:44-59]()
```
Sources: [docs/design-cross-project-profile.md:15-51](), [docs/design-rules-promotion.md:1-128]()

### Key Distinctions
- **Retrieval vs. Governed Rules**: Retrieval knowledge resides in memory tiers for on-demand query access, whereas promoted rules occupy the scarce instruction budget (~150–200 lines) of repository rule files [docs/design-rules-promotion.md:25-38]().
- **Command-Driven Promotion**: Unlike automated session side effects, rules promotion is strictly human-command-driven (`ai-memory rules approve`/`remove`), ensuring context budgets do not bloat and model adherence remains high [docs/design-rules-promotion.md:99-126]().

Sources: [docs/design-cross-project-profile.md:15-51](), [docs/design-rules-promotion.md:1-128]()

---

# Page: MCP Server & Tools

# MCP Server & Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [crates/ai-memory-cli/src/commands/mcp_bridge.rs](crates/ai-memory-cli/src/commands/mcp_bridge.rs)
- [crates/ai-memory-cli/src/commands/serve.rs](crates/ai-memory-cli/src/commands/serve.rs)
- [crates/ai-memory-cli/src/config.rs](crates/ai-memory-cli/src/config.rs)
- [crates/ai-memory-cli/templates/config.default.toml](crates/ai-memory-cli/templates/config.default.toml)
- [crates/ai-memory-cli/tests/suite/mcp_bridge_stdio.rs](crates/ai-memory-cli/tests/suite/mcp_bridge_stdio.rs)
- [crates/ai-memory-core/src/routing_snippet.rs](crates/ai-memory-core/src/routing_snippet.rs)
- [crates/ai-memory-mcp/Cargo.toml](crates/ai-memory-mcp/Cargo.toml)
- [crates/ai-memory-mcp/src/lib.rs](crates/ai-memory-mcp/src/lib.rs)
- [crates/ai-memory-mcp/src/server.rs](crates/ai-memory-mcp/src/server.rs)
- [crates/ai-memory-mcp/tests/suite/mod.rs](crates/ai-memory-mcp/tests/suite/mod.rs)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/config-properties.md](docs/config-properties.md)
- [docs/usage.md](docs/usage.md)

</details>



This page provides an overview of the Model Context Protocol (MCP) server, the exposed tool surface, transport modes (`stdio` and Streamable HTTP), the MCP bridge, and how agents interact with memory. 

For detailed technical specifications, refer to the child pages:
- [MCP Tool Reference](#3.1) — Detailed specifications for all MCP tools and agent messaging.
- [Admin HTTP API](#3.2) — Reference for `/admin/*` endpoints and the `AdminState` container.
- [Hybrid Search & Retrieval](#3.3) — The hybrid retrieval pipeline, RRF fusion, and scoring.
- [Authentication, Users & Admission Webhooks](#3.4) — Authentication, tokens, multi-user accounts, and admission chains.

Sources: [crates/ai-memory-mcp/src/lib.rs:1-10](), [docs/ARCHITECTURE.md:1-40]()

---

## MCP Server Architecture & Transports

The core MCP server is instantiated via `AiMemoryServer`, which maintains handles to storage readers (`ReaderPool`), writers (`WriterHandle`), and the markdown wiki filesystem `Wiki` [crates/ai-memory-mcp/src/server.rs:218-245](). Incoming JSON-RPC requests are routed using `ToolRouter` from the `rmcp` crate [crates/ai-memory-mcp/src/server.rs:24-33]().

Supported transport modes include:
- **stdio**: Used for local, single-agent integrations via `mcp_bridge.rs` (`SessionAwareBridge` and `PreInitializeGate`), forwarding session IDs (`X-Memory-Actor-Session-Id`) for session-aware harnesses [crates/ai-memory-cli/src/commands/mcp_bridge.rs:60-159]().
- **Streamable HTTP**: Used for shared server environments, containerized deployments, and remote agent connections over HTTP/SSE [crates/ai-memory-cli/src/commands/mcp_bridge.rs:42-51]().

### Diagram: Natural Language Space to Code Entity Space (MCP Server)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Agent["AgentClaudeOrCursor"] -- "ToolCallJSON" --> McpClient["McpClient"]
        McpClient -- "stdioOrHttp" --> Transport["StreamableHttpClientTransport"]
    end

    subgraph "CodeEntitySpace"
        Transport --> Server["AiMemoryServer"]
        Server --> Router["ToolRouter"]
        
        subgraph "InternalToolHandlers"
            Router --> QueryTool["memory_query"]
            Router --> ConsolidateTool["memory_consolidate"]
            Router --> HandoffTool["memory_handoff_begin"]
            Router --> ImproveTool["memory_auto_improve"]
        end

        QueryTool --> ReaderPool["ReaderPool"]
        ConsolidateTool --> Consolidator["Consolidator"]
        HandoffTool --> WriterHandle["WriterHandle"]
        ImproveTool --> AutoImprove["run_auto_improve_review"]
    end

    subgraph "StorageSpace"
        ReaderPool --> Sqlite["sqliteConnectionFts5"]
        WriterHandle --> Sqlite
        Consolidator --> Wiki["WikiMarkdownFiles"]
    end
```
Sources: [crates/ai-memory-mcp/src/server.rs:24-33](), [crates/ai-memory-mcp/src/lib.rs:1-10](), [crates/ai-memory-cli/src/commands/mcp_bridge.rs:42-159]()

---

## Exposed Tool Surface

The server exposes a narrow toolset designed to give agents high-utility access to historical context without context window bloat. 

| Tool Name | Purpose | Key Code Entity |
| :--- | :--- | :--- |
| `memory_query` | Hybrid search (FTS5 + Vector + Graph) | `memory_query` [crates/ai-memory-mcp/src/server.rs:364-378]() |
| `memory_recent` | Lists recent wiki pages | `memory_recent` [crates/ai-memory-mcp/src/server.rs:382-393]() |
| `memory_briefing` | Structured JSON summary of activity | `memory_briefing` [crates/ai-memory-mcp/src/server.rs:400-410]() |
| `memory_consolidate` | Triggers LLM-based session distillation | `memory_consolidate` [crates/ai-memory-mcp/src/server.rs:468-479]() |
| `memory_handoff_begin` | Prepares context for the next agent | `memory_handoff_begin` [crates/ai-memory-mcp/src/server.rs:556-574]() |
| `memory_handoff_accept` | Consumes a pending handoff | `memory_handoff_accept` [crates/ai-memory-mcp/src/server.rs:596-608]() |
| `memory_status` | Returns DB health and page counts | `memory_status` [crates/ai-memory-mcp/src/server.rs:612-623]() |
| `memory_lint` | Audits wiki for contradictions | `memory_lint` [crates/ai-memory-mcp/src/server.rs:627-638]() |
| `memory_forget_sweep` | Prunes old or cold memory tiers | `memory_forget_sweep` [crates/ai-memory-mcp/src/server.rs:645-656]() |
| `memory_auto_improve` | Proposes wiki edits based on sessions | `memory_auto_improve` [crates/ai-memory-mcp/src/server.rs:687-700]() |

For complete argument schemas, error handling, and invocation patterns, see [MCP Tool Reference](#3.1).

Sources: [crates/ai-memory-mcp/src/server.rs:364-700]()

---

## Admin HTTP API & Thin-Client Integration

In addition to MCP protocol endpoints, the server hosts an **Admin HTTP API** used by the `ai-memory` CLI thin-client. This API handles administrative operations such as project bootstrapping, schema reindexing, database compaction, and backups.

The `AdminState` container manages lifecycle state and coordinates locking mechanisms (such as the bootstrap lock) to prevent concurrent initializations [crates/ai-memory-mcp/src/lib.rs:18-21]().

### Diagram: CLI Space to Code Entity Space (Admin API)

```mermaid
graph LR
    subgraph "CLISpace"
        CLI["CliBootstrapCommand"] -- "HttpPost" --> AdminRouter["admin_router"]
    end

    subgraph "CodeEntitySpace"
        AdminRouter --> State["AdminState"]
        State --> Lock["BootstrapLock"]
        Lock --> Provider["LlmProvider"]
        Provider --> WikiMigration["run_wiki_migrations"]
    end
```
Sources: [crates/ai-memory-mcp/src/lib.rs:18-21](), [crates/ai-memory-cli/src/commands/serve.rs:23-30]()

For endpoint specifications and security middleware details, see [Admin HTTP API](#3.2).

---

## Hybrid Search & Retrieval Pipeline

Search queries executed via `memory_query` rely on a multi-stage hybrid retrieval pipeline combining lexical search with semantic representations, graph-neighbor expansion, and reciprocal rank fusion (RRF). 

For details on ranking algorithms, authority scoring, and retrieval tuning, see [Hybrid Search & Retrieval](#3.3).

Sources: [crates/ai-memory-mcp/src/server.rs:364-378](), [docs/ARCHITECTURE.md:1-40]()

---

## Authentication, Users & Admission Webhooks

To secure multi-tenant or multi-user environments, the server implements robust authentication and authorization controls, including bearer tokens, multi-user accounts with per-user slots, and the admission-webhook chain authorizing sensitive writes, deletes, and handoffs.

For configuration instructions and API routes, see [Authentication, Users & Admission Webhooks](#3.4).

Sources: [crates/ai-memory-mcp/src/lib.rs:1-10](), [docs/ARCHITECTURE.md:1-40]()

---

# Page: MCP Tool Reference

# MCP Tool Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/src/commands/install_skills.rs](crates/ai-memory-cli/src/commands/install_skills.rs)
- [crates/ai-memory-core/src/routing_skills.rs](crates/ai-memory-core/src/routing_skills.rs)
- [crates/ai-memory-core/src/routing_skills/ai-memory-durable-pages/SKILL.md](crates/ai-memory-core/src/routing_skills/ai-memory-durable-pages/SKILL.md)
- [crates/ai-memory-core/src/routing_skills/ai-memory-handoff/SKILL.md](crates/ai-memory-core/src/routing_skills/ai-memory-handoff/SKILL.md)
- [crates/ai-memory-core/src/routing_skills/ai-memory-learning-maintenance/SKILL.md](crates/ai-memory-core/src/routing_skills/ai-memory-learning-maintenance/SKILL.md)
- [crates/ai-memory-core/src/routing_skills/grok-handoff-rule.md](crates/ai-memory-core/src/routing_skills/grok-handoff-rule.md)
- [crates/ai-memory-mcp/Cargo.toml](crates/ai-memory-mcp/Cargo.toml)
- [crates/ai-memory-mcp/src/lib.rs](crates/ai-memory-mcp/src/lib.rs)
- [crates/ai-memory-mcp/tests/suite/mod.rs](crates/ai-memory-mcp/tests/suite/mod.rs)
- [docs/agent-messaging.md](docs/agent-messaging.md)

</details>



## Purpose and Scope

The Model Context Protocol (MCP) server in `ai-memory` exposes specialized tools that allow AI agents to interact with long-term memory. These tools bridge the gap between the agent's natural language intents and the underlying storage systems (SQLite and the Markdown Wiki). The server is implemented via `AiMemoryServer` [crates/ai-memory-mcp/src/server.rs:1]() using the `rmcp` library for protocol handshakes and tool routing [crates/ai-memory-mcp/src/server.rs:31-33](). It defines strict payload limits such as `HANDOFF_SUMMARY_MAX_CHARS` (`3,000`), `MESSAGE_BODY_MAX_CHARS` (`8,000`), and `MESSAGE_SUBJECT_MAX_CHARS` (`200`) [crates/ai-memory-mcp/src/server.rs:36-47]().

Sources: [crates/ai-memory-mcp/src/server.rs:1-50]()

---

## Tool Execution Flow and Architecture

When an agent invokes an MCP tool, the request is parsed by the `ToolRouter` and dispatched to specific handlers [crates/ai-memory-mcp/src/server.rs:24-33](). 

### Natural Language to Code Entity Mapping: Retrieval Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentIntent: 'Find prior DB decisions'"]
    end

    subgraph "CodeEntitySpace"
        B["AiMemoryServer [crates/ai-memory-mcp/src/server.rs]"]
        C["ToolRouter [crates/ai-memory-mcp/src/server.rs]"]
        D["ReaderPool [crates/ai-memory-store/src/reader.rs]"]
    end

    subgraph "StorageSpace"
        E["HybridSearch [crates/ai-memory-store/src/reader.rs]"]
        F["SqliteStore [crates/ai-memory-store/src/lib.rs]"]
    end

    A -->|"Call: memory_query"| B
    B --> C
    C --> D
    D --> E
    E --> F
```
Sources: [crates/ai-memory-mcp/src/server.rs:1-33](), [crates/ai-memory-store/src/reader.rs:1-40]()

### Natural Language to Code Entity Mapping: Mutation Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentIntent: 'Save new project rule'"]
    end

    subgraph "CodeEntitySpace"
        B["AiMemoryServer [crates/ai-memory-mcp/src/server.rs]"]
        C["Sanitizer [crates/ai-memory-core/src/lib.rs]"]
        D["WriterHandle [crates/ai-memory-store/src/writer.rs]"]
    end

    subgraph "StorageSpace"
        E["Wiki [crates/ai-memory-wiki/src/wiki.rs]"]
        F["GitAdapter [crates/ai-memory-wiki/src/git.rs]"]
    end

    A -->|"Call: memory_write_page"| B
    B --> C
    C --> D
    D --> E
    E --> F
```
Sources: [crates/ai-memory-mcp/src/server.rs:1-33](), [crates/ai-memory-wiki/src/wiki.rs:135-154]()

---

## Retrieval Tools (`ai-memory-retrieval`)

These tools are clustered under the `ai-memory-retrieval` skill [crates/ai-memory-core/src/routing_skills.rs:61-68]().

| Tool | Purpose | Key Arguments |
|:---|:---|:---|
| `memory_query` | Hybrid search (FTS5 + Vector) for specific topics. Supports `explain: true` for ranking diagnosis. | `query`, `limit`, `project`, `global`, `explain`, `answer`, `reasoning` |
| `memory_recent` | Retrieves the $N$ most recently updated wiki pages. | `limit`, `project` |
| `memory_briefing` | Returns a structured snapshot of project activity (counts, rules, recent pages, pending messages). | `project`, `workspace` |
| `memory_explore` | Returns a prose digest for open-ended catch-up. | `focus`, `project` |
| `memory_status` | Reports system health and knowledge base size. | `project` |
| `memory_read_page` | Fetches a full page body after search or direct lookup, with optional graph link walking (`include_related`). | `path`, `include_related`, `related_depth` |
| `memory_read_session_observations` | Reads one session's raw hook observations in capture order. | `session_id`, `limit`, `offset`, `kinds` |

Sources: [crates/ai-memory-core/src/routing_skills.rs:61-68]()

---

## Context Handoff Tools (`ai-memory-handoff`)

Handoffs facilitate continuity between discrete agent sessions, grouped under `ai-memory-handoff` [crates/ai-memory-core/src/routing_skills.rs:69-74]().

*   **`memory_handoff_begin`**: Captures a summary, open questions, and next steps for the next agent [crates/ai-memory-core/src/routing_skills.rs:69-74](). Summaries are capped at `3,000` characters [crates/ai-memory-mcp/src/server.rs:36](), items at `1,500` characters [crates/ai-memory-mcp/src/server.rs:37](), and file paths at `512` characters [crates/ai-memory-mcp/src/server.rs:38]().
*   **`memory_handoff_accept`**: Explicitly retrieves and consumes a pending handoff.
*   **`memory_handoff_list`**: Inspects open handoffs without claiming or expiring them.
*   **`memory_handoff_cancel`**: Idempotently expires a mistaken pending handoff by ID.

Sources: [crates/ai-memory-mcp/src/server.rs:36-44](), [crates/ai-memory-core/src/routing_skills.rs:69-74]()

---

## Durable Knowledge & Wiki Tools (`ai-memory-durable-pages`)

Used for deliberate wiki mutations requested by the user or agent, clustered under `ai-memory-durable-pages` [crates/ai-memory-core/src/routing_skills.rs:81-86]().

*   **`memory_write_page`**: Writes or replaces a durable wiki page. Supports `expires_at` (RFC3339 or YYYY-MM-DD) for time-bounded notes, `expected_path`/`expected_page_id` precondition guards, and targets the `global` scope for cross-project preferences.
*   **`memory_patch_page`**: Atomically changes named Markdown sections in an existing page without re-emitting its frontmatter or unrelated body sections.
*   **`memory_delete_page`**: Removes a durable wiki page by exact path.
*   **`memory_restore_page`**: Lists page checkpoints or rolls back an earlier version (including deleted pages), restricted on multi-user servers.

Sources: [crates/ai-memory-core/src/routing_skills.rs:81-86](), [crates/ai-memory-core/src/routing_skills/ai-memory-durable-pages/SKILL.md:11-20]()

---

## Maintenance & Learning Tools (`ai-memory-learning-maintenance`)

These tools manage the lifecycle and quality of stored memory, registered under `ai-memory-learning-maintenance` [crates/ai-memory-core/src/routing_skills.rs:87-92]().

*   **`memory_consolidate`**: Compiles raw session observations into topical wiki pages on demand.
*   **`memory_auto_improve`**: Reviews a completed session for durable lessons and project-rule proposals, governed by `AutoImproveReviewConfig` [crates/ai-memory-mcp/src/server.rs:51-84]().
*   **`memory_lint`**: Audits the wiki for contradictions, stale guidance, and flagged feedback items.
*   **`memory_forget_sweep`**: Manually triggers the pruning of cold pages and TTL-expired records.
*   **`memory_feedback`**: Records whether a specific page is helpful, unhelpful, stale, or wrong, lowering its retention weight or flagging it for linting.

Sources: [crates/ai-memory-mcp/src/server.rs:51-84](), [crates/ai-memory-core/src/routing_skills.rs:87-92]()

---

## Cross-Project Messaging Tools (`ai-memory-agent-messaging`)

Asynchronous agent-to-agent messaging tools enable communication across sibling projects and workspaces, managed via `ai-memory-messaging` [crates/ai-memory-core/src/routing_skills.rs:75-80]() and backed by `docs/agent-messaging.md` [docs/agent-messaging.md:1-57]().

*   **`memory_message_send`**: Posts an asynchronous message to another project's inbox. Subject is capped at `200` characters [crates/ai-memory-mcp/src/server.rs:47]() and body at `8,000` characters [crates/ai-memory-mcp/src/server.rs:46](). Requires explicit destination and epistemic provenance (`measured`, `reported`, `inferred`, `unknown`) [docs/agent-messaging.md:33-37]().
*   **`memory_message_list`**: Lists pending or historical messages in the project inbox or outbox.
*   **`memory_message_pop`**: Acknowledges and claims a message from the inbox queue (claim-once semantics) [docs/agent-messaging.md:23-25]().
*   **`memory_message_cancel`**: Retracts a sent message or clears the outbox [docs/agent-messaging.md:56]().

Sources: [crates/ai-memory-mcp/src/server.rs:45-50](), [crates/ai-memory-core/src/routing_skills.rs:75-80](), [docs/agent-messaging.md:1-57]()

---

## Self-Routing Installation Tool (`ai-memory-routing-install`)

**`memory_install_self_routing`** returns the canonical routing snippet and managed skill payloads for the agent to install locally [crates/ai-memory-core/src/routing_skills.rs:93-98](). Because the MCP server cannot directly write to the host filesystem, it returns structured assets (`markered_block`, `managed_skills`, and `target_hints`) which the client writes using native file tools.

Sources: [crates/ai-memory-core/src/routing_skills.rs:93-98]()

---

# Page: Admin HTTP API

# Admin HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/src/commands/status.rs](crates/ai-memory-cli/src/commands/status.rs)
- [crates/ai-memory-consolidate/tests/suite/typed_edges.rs](crates/ai-memory-consolidate/tests/suite/typed_edges.rs)
- [crates/ai-memory-core/src/page.rs](crates/ai-memory-core/src/page.rs)
- [crates/ai-memory-hooks/src/router.rs](crates/ai-memory-hooks/src/router.rs)
- [crates/ai-memory-mcp/src/admin.rs](crates/ai-memory-mcp/src/admin.rs)
- [crates/ai-memory-mcp/tests/suite/admin_audit_log.rs](crates/ai-memory-mcp/tests/suite/admin_audit_log.rs)
- [crates/ai-memory-mcp/tests/suite/admin_backup.rs](crates/ai-memory-mcp/tests/suite/admin_backup.rs)
- [crates/ai-memory-mcp/tests/suite/admin_bootstrap.rs](crates/ai-memory-mcp/tests/suite/admin_bootstrap.rs)
- [crates/ai-memory-mcp/tests/suite/admin_move.rs](crates/ai-memory-mcp/tests/suite/admin_move.rs)
- [crates/ai-memory-mcp/tests/suite/admin_move_session.rs](crates/ai-memory-mcp/tests/suite/admin_move_session.rs)
- [crates/ai-memory-mcp/tests/suite/admin_phase3.rs](crates/ai-memory-mcp/tests/suite/admin_phase3.rs)
- [crates/ai-memory-mcp/tests/suite/admin_provider_error_logging.rs](crates/ai-memory-mcp/tests/suite/admin_provider_error_logging.rs)
- [crates/ai-memory-mcp/tests/suite/admin_purge.rs](crates/ai-memory-mcp/tests/suite/admin_purge.rs)
- [crates/ai-memory-mcp/tests/suite/admin_read_page.rs](crates/ai-memory-mcp/tests/suite/admin_read_page.rs)
- [crates/ai-memory-mcp/tests/suite/admin_rename.rs](crates/ai-memory-mcp/tests/suite/admin_rename.rs)
- [crates/ai-memory-mcp/tests/suite/admin_status_search.rs](crates/ai-memory-mcp/tests/suite/admin_status_search.rs)
- [crates/ai-memory-mcp/tests/suite/admin_write_page.rs](crates/ai-memory-mcp/tests/suite/admin_write_page.rs)
- [crates/ai-memory-store/src/lib.rs](crates/ai-memory-store/src/lib.rs)
- [crates/ai-memory-store/src/ops.rs](crates/ai-memory-store/src/ops.rs)
- [crates/ai-memory-store/src/reader.rs](crates/ai-memory-store/src/reader.rs)
- [crates/ai-memory-store/src/writer.rs](crates/ai-memory-store/src/writer.rs)
- [crates/ai-memory-store/tests/suite/related_walk.rs](crates/ai-memory-store/tests/suite/related_walk.rs)
- [crates/ai-memory-wiki/src/wiki.rs](crates/ai-memory-wiki/src/wiki.rs)
- [docs/lifecycle-ops.md](docs/lifecycle-ops.md)
- [docs/security-boundaries.md](docs/security-boundaries.md)

</details>



The Admin HTTP API provides a set of state-touching endpoints located under the `/admin/*` namespace. While core agent memory interactions are exposed via the Model Context Protocol (MCP), management operations—such as bootstrapping projects, taking backups, inspecting server status, running maintenance sweeps, and modifying wiki pages—are handled through standard HTTP POST and GET requests. The `ai-memory` CLI binary acts as a thin-client dispatcher for these endpoints, ensuring the server remains the single source of truth for the SQLite store and the Markdown wiki.

Sources: [crates/ai-memory-mcp/src/admin.rs:1-54](), [crates/ai-memory-mcp/tests/suite/admin_status_search.rs:1-12]()

## System Architecture and Data Flow

The Admin API is built using `axum` and mounted directly into the main server router in `ai_memory_mcp::admin`. It shares security and transport middleware with MCP and hook ingestion pipelines, including Bearer token authentication and host allowlisting.

### Code Entity Mapping: CLI to Server

The following diagram bridges the natural language CLI space to the server-side code entities responsible for routing and executing admin operations.

**CLI-to-Admin Mapping**
```mermaid
graph TD
    subgraph "CLI Space (Thin Client)"
        C_STATUS["ai-memory status"]
        C_BOOT["ai-memory bootstrap"]
        C_BACK["ai-memory backup"]
        C_WRITE["ai-memory write-page"]
        C_MOVE["ai-memory move-project"]
    end

    subgraph "HTTP Layer"
        H_STATUS["GET /admin/status"]
        H_BOOT["POST /admin/bootstrap"]
        H_BACK["POST /admin/backup"]
        H_WRITE["POST /admin/write-page"]
        H_MOVE["POST /admin/move-project"]
    end

    subgraph "Code Entity Space (Server)"
        S_STATE["AdminState"]
        S_ROUTER["admin_router"]
        S_BOOT_L["bootstrap_lock"]
        
        subgraph "Handlers"
            F_STATUS["handle_status"]
            F_BOOT["handle_bootstrap"]
            F_BACK["handle_backup"]
            F_WRITE["handle_write_page"]
            F_MOVE["handle_move_project"]
        end
    end

    C_STATUS --> H_STATUS
    C_BOOT --> H_BOOT
    C_BACK --> H_BACK
    C_WRITE --> H_WRITE
    C_MOVE --> H_MOVE

    H_STATUS --> S_ROUTER
    H_BOOT --> S_ROUTER
    H_BACK --> S_ROUTER
    H_WRITE --> S_ROUTER
    H_MOVE --> S_ROUTER

    S_ROUTER --> F_STATUS
    S_ROUTER --> F_BOOT
    S_ROUTER --> F_BACK
    S_ROUTER --> F_WRITE
    S_ROUTER --> F_MOVE

    F_BOOT -.-> S_BOOT_L
    F_STATUS --> S_STATE
```
Sources: [crates/ai-memory-mcp/tests/suite/admin_status_search.rs:17-44](), [crates/ai-memory-cli/src/http_client.rs:113-159]()

## AdminState and Security

All admin handlers operate on a shared `AdminState` struct defined in `ai_memory_mcp::admin` [crates/ai-memory-mcp/src/admin.rs:119-131](). This state provides thread-safe access to core subsystems:
*   **`writer`**: `WriterHandle` actor for serializing SQLite mutations [crates/ai-memory-mcp/src/admin.rs:121]() [crates/ai-memory-store/src/writer.rs:1-9]().
*   **`reader`**: `ReaderPool` connection pool for concurrent read operations and queries [crates/ai-memory-mcp/src/admin.rs:123]() [crates/ai-memory-store/src/reader.rs:1-8]().
*   **`wiki`**: `Wiki` handle governing atomic Markdown file operations and git synchronization [crates/ai-memory-mcp/src/admin.rs:125]() [crates/ai-memory-wiki/src/wiki.rs:1-5]().
*   **`bootstrap_lock`**: A `tokio::sync::Mutex<()>` used to serialize concurrent bootstrap requests, preventing race conditions in git operations and excessive LLM API expenditures [crates/ai-memory-mcp/src/admin.rs:139]() [crates/ai-memory-mcp/tests/suite/admin_status_search.rs:39]().

### Security and Middleware
The server wraps the admin router with authentication middleware. The CLI thin-client utilizes `ServerEndpoint` to resolve the base URL and bearer token from configuration files or environment variables (`AI_MEMORY_SERVER_URL`, `AI_MEMORY_AUTH_TOKEN`) [crates/ai-memory-cli/src/http_client.rs:113-159]().

Sources: [crates/ai-memory-mcp/src/admin.rs:115-131](), [crates/ai-memory-mcp/tests/suite/admin_status_search.rs:19-46](), [crates/ai-memory-cli/src/http_client.rs:113-159]()

## Endpoint Reference

The `/admin/*` endpoints cover four primary operational groups: lifecycle status, wiki/project management, maintenance, and search/audit.

### Lifecycle & Status
| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/admin/status` | `GET` | Returns server version, data directory paths, storage metrics, and lifetime entity counts [crates/ai-memory-mcp/src/admin.rs:10-10]() [crates/ai-memory-mcp/tests/suite/admin_status_search.rs:116](). |
| `/admin/metrics` | `GET` | Exposes content-free Prometheus counters and latency histograms [crates/ai-memory-mcp/src/admin.rs:11-11](). |
| `/admin/backup` | `POST` | Snapshots the SQLite database and wiki tree into a gzip tarball binary response [crates/ai-memory-mcp/src/admin.rs:5-5](). |
| `/admin/audit-log` | `GET` | Provides paginated read access to the append-only `audit_log` [crates/ai-memory-mcp/src/admin.rs:18-18](). |

Sources: [crates/ai-memory-mcp/src/admin.rs:5-18]()

### Wiki & Project Management
| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/admin/bootstrap` | `POST` | Ingests a pre-collected source bundle into seed wiki pages via the configured `LlmProvider` [crates/ai-memory-mcp/src/admin.rs:5-7](). |
| `/admin/write-page` | `POST` | Writes or updates a wiki page atomically [crates/ai-memory-mcp/src/admin.rs:47-47]() [crates/ai-memory-wiki/src/wiki.rs:1-2](). |
| `/admin/read-page` | `GET` | Fetches the full Markdown body and metadata of a single wiki page by path [crates/ai-memory-mcp/src/admin.rs:48-48](). |
| `/admin/purge-project` | `POST` | Deletes a project's database rows and wiki files (logical or physical via compaction options) [crates/ai-memory-mcp/src/admin.rs:28-29]() [docs/lifecycle-ops.md:11-11](). |
| `/admin/move-project` | `POST` | Moves a project into another workspace, performing a direct move or a copy-purge merge depending on destination state [crates/ai-memory-mcp/src/admin.rs:44-44]() [docs/lifecycle-ops.md:17-17](). |

Sources: [crates/ai-memory-mcp/src/admin.rs:5-49](), [docs/lifecycle-ops.md:11-17]()

### Maintenance & Indexing
| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/admin/reorg` | `POST` | Retro-fits recorded sessions to match per-cwd project scopes [crates/ai-memory-mcp/src/admin.rs:21-21](). |
| `/admin/lint` | `POST` | Executes the contradiction and link lint pass [crates/ai-memory-mcp/src/admin.rs:22-22]() [crates/ai-memory-consolidate/tests/suite/typed_edges.rs:118](). |
| `/admin/forget-sweep` | `POST` | Runs the retention and decay forget-sweep pass [crates/ai-memory-mcp/src/admin.rs:23-23](). |
| `/admin/embed` | `POST` | Backfills vector embeddings for latest wiki pages [crates/ai-memory-mcp/src/admin.rs:24-24](). |

Sources: [crates/ai-memory-mcp/src/admin.rs:21-24]()

## Implementation Detail: The Bootstrap Lock

The bootstrap operation is resource-intensive, orchestrating chunked LLM analysis, file writes, and git checkpointing. To eliminate race conditions and avoid redundant concurrency overhead, the server coordinates execution via `bootstrap_lock` [crates/ai-memory-mcp/tests/suite/admin_status_search.rs:39]().

**Bootstrap Concurrency Flow**
```mermaid
sequenceDiagram
    participant CLI as CLIClient
    participant H as handle_bootstrap
    participant L as bootstrap_lock
    participant LLM as LlmProvider
    participant W as WikiStore

    CLI->>H: "POST /admin/bootstrap"
    H->>L: "lock.await"
    Note over L: "Concurrent bootstrap requests wait here"
    L-->>H: "Lock acquired"
    H->>LLM: "Process sources in chunks"
    LLM-->>H: "Generated content"
    H->>W: "write_page and git commit"
    H->>L: "Drop lock"
    H-->>CLI: "200 OK BootstrapOutcome"
```
Sources: [crates/ai-memory-mcp/tests/suite/admin_status_search.rs:39]()

## Exception: Restore Command

While all primary mutation commands communicate over the HTTP Admin API, `ai-memory restore` operates as an offline file-system command rather than an HTTP endpoint. Database restoration requires the server process to be stopped because unpacking an archive over a live SQLite WAL writer would corrupt database state. The CLI client enforces this requirement through process checks before extracting archives.

Sources: [crates/ai-memory-cli/src/http_client.rs:1-12]()

---

# Page: Hybrid Search & Retrieval

# Hybrid Search & Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-consolidate/tests/suite/embeddings.rs](crates/ai-memory-consolidate/tests/suite/embeddings.rs)
- [crates/ai-memory-consolidate/tests/suite/local_embeddings.rs](crates/ai-memory-consolidate/tests/suite/local_embeddings.rs)
- [crates/ai-memory-consolidate/tests/suite/recall_eval.rs](crates/ai-memory-consolidate/tests/suite/recall_eval.rs)
- [crates/ai-memory-consolidate/tests/suite/search_quality.rs](crates/ai-memory-consolidate/tests/suite/search_quality.rs)
- [crates/ai-memory-llm/src/embedding_capacity.rs](crates/ai-memory-llm/src/embedding_capacity.rs)
- [crates/ai-memory-mcp/tests/suite/retrieval_via_tools.rs](crates/ai-memory-mcp/tests/suite/retrieval_via_tools.rs)
- [crates/ai-memory-store/src/fts_query.rs](crates/ai-memory-store/src/fts_query.rs)
- [crates/ai-memory-store/src/retrieval_tuning.rs](crates/ai-memory-store/src/retrieval_tuning.rs)
- [crates/ai-memory-store/tests/suite/cjk_search.rs](crates/ai-memory-store/tests/suite/cjk_search.rs)
- [crates/ai-memory-store/tests/suite/retrieval_observation_stream.rs](crates/ai-memory-store/tests/suite/retrieval_observation_stream.rs)
- [crates/ai-memory-store/tests/suite/retrieval_tuning_streams.rs](crates/ai-memory-store/tests/suite/retrieval_tuning_streams.rs)
- [docs/examples/jev-reranker-adapter/jev_rerank_shim_choice.py](docs/examples/jev-reranker-adapter/jev_rerank_shim_choice.py)
- [docs/examples/jev-reranker-adapter/test_jev_rerank_shim_choice.py](docs/examples/jev-reranker-adapter/test_jev_rerank_shim_choice.py)
- [docs/jev-reranker-adapter.md](docs/jev-reranker-adapter.md)
- [docs/local-embeddings.md](docs/local-embeddings.md)

</details>



The hybrid retrieval pipeline in `ai-memory` combines stopword-filtered lexical search (SQLite FTS5), dense vector embeddings over latest pages and abstract summaries (`page_abstract_embeddings`), graph-based relationship expansion via the `links` table, and Reciprocal Rank Fusion (RRF). It handles precise error-code lookups, semantic queries, session-recall routing, and opt-in observation streams.

The implementation resides primarily in `ReaderPool` within `crates/ai-memory-store/src/reader.rs`, leveraging SQLite FTS5, durable `page_embeddings` blobs, and runtime ranking tunings (`RetrievalTuning`).

## Search Pipeline Architecture

The retrieval pipeline merges multiple candidate streams through a unified RRF and authority-scoring framework.

### Data Flow & Component Mapping

The following diagram bridges the natural language space to the internal code entities and storage tables in `ai-memory-store`.

**Search Pipeline Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserQuery["User_Agent_Query_String"]
    end

    subgraph "Code_Entity_Space_ai_memory_store"
        RP["ReaderPool_hybrid_search"]
        FTS_P["prepare_fts5_query"]
        SRR["is_session_recall_query"]
        RRF["Reciprocal_Rank_Fusion_RRF"]
    end

    subgraph "Storage_and_Vector_Space"
        FTS5_Idx[("pages_fts_SQLite_FTS5")]
        Vec_Idx[("page_embeddings_BLOB")]
        Abs_Idx[("page_abstract_embeddings_L0")]
        Graph_Idx[("links_table")]
    end

    UserQuery --> RP
    RP --> FTS_P
    FTS_P --> FTS5_Idx
    RP -- "Embedder_embed_query" --> Vec_Idx
    RP -- "Abstract_Embeddings" --> Abs_Idx
    
    FTS5_Idx -- "Lexical_Hits" --> RRF
    Vec_Idx -- "Vector_Hits" --> RRF
    Abs_Idx -- "Abstract_Hits" --> RRF
    RRF -- "Top_Candidates" --> Graph_Idx
    Graph_Idx -- "Neighbor_Expansion" --> FinalResult["Final_PageHits"]
```
Sources: [crates/ai-memory-store/src/fts_query.rs:117-140](), [crates/ai-memory-store/src/retrieval_tuning.rs:156-164](), [crates/ai-memory-store/tests/suite/retrieval_observation_stream.rs:130-145]()

## Lexical Search (FTS5) & Query Pre-Processing

Lexical search relies on SQLite FTS5 `MATCH` queries. Raw user and agent queries undergo strict sanitization and stopword removal before hitting the index.

### Query Preparation & Stopword Filtering
The function `prepare_fts5_query` in `crates/ai-memory-store/src/fts_query.rs` handles query formatting and safety:
1. **Explicit Syntax Detection**: Checks if the query contains quotes, parentheses, or explicit FTS operators (`OR`, `AND`, `NOT`, `NEAR`) [crates/ai-memory-store/src/fts_query.rs:118-123]().
2. **Stopword Pruning**: Bare natural-language queries filter out high-frequency stopwords using `FtsStopwords` (defaulting to `DEFAULT_STOPWORDS` or operator-configured sets via `[search.fts] stopwords`) to prevent term-frequency dominance [crates/ai-memory-store/src/fts_query.rs:19-25](), [crates/ai-memory-store/src/fts_query.rs:124-140]().
3. **OR-Joining**: Non-explicit queries join tokens with `OR` rather than FTS5's default `AND`, ensuring high recall when combined with BM25 ranking (`ORDER BY rank`) [crates/ai-memory-store/src/fts_query.rs:106-116]().

Sources: [crates/ai-memory-store/src/fts_query.rs:19-140]()

## Vector Embedding Retrieval & Backend Policy

When an embedding provider is active, vector similarity operates alongside lexical search.

### Brute-Force Storage Policy
`ai-memory` stores embeddings as packed little-endian `f32` byte blobs in SQLite (`page_embeddings` and `page_abstract_embeddings`) [crates/ai-memory-store/tests/suite/retrieval_tuning_streams.rs:186-220](). 
- **Brute-Force Scope**: Because typical projects maintain hundreds to low thousands of pages, brute-force cosine similarity over latest pages provides inspectable, fast performance without native dependency overhead.
- **Abstract Vectors (L0 Stream)**: When `abstract_vectors` is enabled in `RetrievalTuning`, embeddings of frontmatter `abstract:` lines (`page_abstract_embeddings`) form an additional RRF stream, providing compact semantic matching [crates/ai-memory-store/src/retrieval_tuning.rs:46-48]().

Sources: [crates/ai-memory-store/src/retrieval_tuning.rs:46-48](), [crates/ai-memory-store/tests/suite/retrieval_tuning_streams.rs:186-220]()

## Graph-Neighbor Expansion, Expiry Guard & Page Authority

Retrieved candidates undergo graph expansion and authority normalization.
- **Wikilinks Graph**: The search engine follows relationships stored in the `links` table to expand context from top-scoring hits.
- **Expiry Guard**: All search queries apply `not_expired` filters to exclude pages past their `expires_at` threshold.
- **Page Authority & Belief**: Page authority scores adjust final ranks, ensuring maintained semantic pages outrank raw session notes unless explicitly overridden.

Sources: [crates/ai-memory-store/src/retrieval_tuning.rs:6-15]()

## Reciprocal Rank Fusion (RRF) & Retrieval Tuning

To merge lexical, vector, and abstract streams, `ai-memory` applies Reciprocal Rank Fusion:

$$Score(p) = \sum_{r \in R} \frac{1}{k + rank(p, r)}$$

### Opt-In Retrieval Tuning & Signals
Retrieval ranking behavior is governed by `RetrievalTuning` [crates/ai-memory-store/src/retrieval_tuning.rs:38-69]():
- **Session-Recall Routing**: Enabled via `session_recall_routing: true`, this zero-LLM lexical check identifies queries phrased as past-session lookups ("last time", "上次", "之前那次") using `is_session_recall_query` [crates/ai-memory-store/src/retrieval_tuning.rs:41-45](), [crates/ai-memory-store/src/retrieval_tuning.rs:156-164](). When triggered, session pages receive an authority boost to counteract their default penalty [crates/ai-memory-store/src/retrieval_tuning.rs:41-45]().
- **Abstract Vectors**: Incorporates the L0 abstract embedding stream into RRF fusion when `abstract_vectors: true` [crates/ai-memory-store/src/retrieval_tuning.rs:46-48]().
- **Observation Stream (R1)**: Enabled by default (`observation_stream: true`), matching observation bodies vote once per session for that session's latest `sessions/<id>.md` page as an additional RRF stream [crates/ai-memory-store/src/retrieval_tuning.rs:62-68](), [crates/ai-memory-store/tests/suite/retrieval_observation_stream.rs:1-4]().
- **Belief Authority Weight**: Folds derived confidence scores into page authority when `belief_authority_weight > 0.0` [crates/ai-memory-store/src/retrieval_tuning.rs:49-61]().

Sources: [crates/ai-memory-store/src/retrieval_tuning.rs:38-89](), [crates/ai-memory-store/tests/suite/retrieval_observation_stream.rs:1-4]()

## LLM Reranking & Jev Reranker Adapter

When `AI_MEMORY_RERANKER=llm` is active, top retrieval candidates are reordered using a chat provider or an external judge shim [docs/jev-reranker-adapter.md:1-6]().
- **Reranker Pipeline**: The reranker sends a structured request with a system prompt starting with `You are a retrieval reranker for a software project's memory wiki` and a user JSON payload containing query and candidates [docs/jev-reranker-adapter.md:33-45]().
- **Jev Reranker Adapter (`jev_rerank_shim_choice.py`)**: To prevent timeouts from heavy reasoning models, an stdlib-only Python adapter translates reranker requests into batched Jev `choice` calls, validating probabilities and failing closed on malformed responses [docs/jev-reranker-adapter.md:15-63]().

### Reranker Integration Flow
```mermaid
graph TD
    subgraph "Query_Execution"
        MemoryQuery["memory_query_tool"] --> RRFEngine["ReaderPool_hybrid_search"]
        RRFEngine --> TopCands["Top_RRF_Candidates"]
    end

    subgraph "Reranking_Subsystem"
        TopCands --> RerankCrate["ai_memory_llm_reranker"]
        RerankCrate --> AdapterScript["jev_rerank_shim_choice_py"]
        AdapterScript --> JevEndpoint["Jev_v1_systemone"]
    end

    JevEndpoint -- "Choice_Probabilities" --> AdapterScript
    AdapterScript -- "Relevance_Scores" --> RerankCrate
    RerankCrate -- "Reordered_PageHits" --> FinalOutput["Final_Ranked_Results"]
```
Sources: [docs/jev-reranker-adapter.md:27-48](), [docs/examples/jev-reranker-adapter/jev_rerank_shim_choice.py:125-153]()

## Fallback to Raw Observations & MCP Integration

When compiled wiki searches yield insufficient results, retrieval falls back to raw agent interaction logs and observations exposed via the MCP `memory_query` tool [crates/ai-memory-mcp/tests/suite/query_observation_stream.rs:1-10]().

Sources: [crates/ai-memory-mcp/tests/suite/query_observation_stream.rs:1-10]()

---

# Page: Authentication, Users & Admission Webhooks

# Authentication, Users & Admission Webhooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-mcp/src/auth.rs](crates/ai-memory-mcp/src/auth.rs)
- [crates/ai-memory-mcp/src/human_auth.rs](crates/ai-memory-mcp/src/human_auth.rs)
- [crates/ai-memory-store/src/api_credentials.rs](crates/ai-memory-store/src/api_credentials.rs)
- [crates/ai-memory-store/src/migrations.rs](crates/ai-memory-store/src/migrations.rs)
- [crates/ai-memory-wiki/src/admission.rs](crates/ai-memory-wiki/src/admission.rs)
- [docs/admission-webhooks.md](docs/admission-webhooks.md)
- [docs/users.md](docs/users.md)

</details>



ai-memory implements a flexible multi-tenant attribution and security model built on top of single-tenant wiki data [docs/users.md:1-16](). This page details the authentication rungs, human session management, native API credentials (`aim_` keys), actor context threading, per-user credential management, and the synchronous pre-persistence HTTP admission-webhook chain [docs/admission-webhooks.md:1-12]().

---

## 1. The Four Authentication Rungs & Actor Resolution

Every HTTP request entering the server is intercepted by the authorization middleware (`AuthState` and `BearerAuth`) and mapped to one of four authentication rungs [docs/users.md:53-64](). Resolution is sticky: matching stops at the first applicable credential [docs/users.md:65-68]().

The resolved identity is captured in an `ActorContext` struct [crates/ai-memory-core/src/actor.rs:45-89]() and the authorization level is represented by `AuthLevel` [crates/ai-memory-core/src/actor.rs:103-115]() containing `Anonymous`, `Root`, or `User` capabilities [crates/ai-memory-core/src/actor.rs:123-137]().

```mermaid
graph TD
    IncomingHTTPRequest["Incoming HTTP Request"] --> BearerAuthMiddleware{{"AuthState::BearerAuth"}}
    BearerAuthMiddleware --> CheckToken{{"Is Bearer Token Present?"}}
    CheckToken -- "No" --> Rung0["Rung 0: Anonymous"]
    CheckToken -- "Yes" --> MatchRoot{{"Matches AuthState::expected"}}
    MatchRoot -- "Yes" --> Rung1["Rung 1: Root / Admin"]
    MatchRoot -- "No" --> MatchProxy{{"Matches AuthState::actor_proxy_bearer"}}
    MatchProxy -- "Yes" --> Rung1b["Rung 1b: Proxy-Asserted User"]
    MatchProxy -- "No" --> MatchDB{{"Matches api_credentials::token_hash"}}
    MatchDB -- "Yes" --> Rung2["Rung 2: DB User"]
    MatchDB -- "No" --> Rung3["Rung 3: 401 Reject"]

    subgraph "Authentication Rungs"
        Rung0
        Rung1
        Rung1b
        Rung2
        Rung3
    end
```
*Figure 1: Request Authentication Pipeline (`AuthState`, `BearerAuth`, `MultiUserResolver`, `ActorContext`)*

### Rung Specifications
*   **Rung 0 — Anonymous**: Triggered when no `[auth].bearer_token` is configured [docs/users.md:59](). Preserves zero-config loopback compatibility.
*   **Rung 1 — Root**: Triggered when the `Authorization: Bearer` token matches `[auth].bearer_token` [docs/users.md:60](). Attributes to `[auth].root_username` if specified [docs/users.md:60]().
*   **Rung 1b — Proxy-Asserted User**: Triggered via `[auth].actor_proxy_bearer_token` [docs/users.md:61](). Extracts identity headers (`X-Memory-Actor-*`) if the request originates from a trusted proxy [docs/users.md:61,107-114]().
*   **Rung 2 — DB User**: Authenticated via native `aim_` API credentials stored in SQLite (`api_credentials.token_hash`) combined with a per-server `TokenPepper` [docs/users.md:62](). Always resolves as `AuthLevel::User` [docs/users.md:62]().
*   **Rung 3 — 401 Reject**: Bearer token present but matches no valid credential [docs/users.md:63]().

Sources: [docs/users.md:53-73](), [crates/ai-memory-core/src/actor.rs:45-137](), [crates/ai-memory-mcp/src/auth.rs:33-97]()

---

## 2. Human Password Authentication, Sessions & CSRF

Human browser interaction is managed separately from machine bearer tokens [docs/users.md:70-73](). Passwords are hashed using Argon2id PHC strings and restricted to 12–1024 UTF-8 bytes [docs/users.md:89]().

### Cookie & CSRF Transport
*   **`ai_memory_session`**: `HttpOnly` cookie containing a hashed session secret (`ams_`) [docs/users.md:77]() validated against live web sessions in SQLite.
*   **`ai_memory_csrf`**: Readable CSRF cookie required in the `x-csrf-token` header for cookie-authenticated mutation methods (`POST`/`PUT`/`PATCH`/`DELETE`) [docs/users.md:77-79](). Machine Bearers bypass CSRF requirements [docs/users.md:79]().

### Rate Limiting
The login endpoint (`POST /auth/login`) is defended by `LoginLimiter`, enforcing a per-IP failure window (`LOGIN_WINDOW = Duration::from_secs(60)`, limit `10` attempts) before executing expensive Argon2id verifications [crates/ai-memory-mcp/src/human_auth.rs:39-190]().

Sources: [docs/users.md:74-106](), [crates/ai-memory-mcp/src/human_auth.rs:39-190]()

---

## 3. Native API Credentials & Multi-User Attribution

Multi-user mode stores user entities and scoped API credentials inside SQLite [crates/ai-memory-store/src/api_credentials.rs:1-682]().

*   **Key Generation**: `generate_api_key()` creates a token prefixed with `NATIVE_API_KEY_PREFIX` (`aim_`) followed by 43 URL-safe random bytes derived via `getrandom` [crates/ai-memory-store/src/api_credentials.rs:12-24]().
*   **Hot-Path Lookup**: `find_active_user_by_token_hash()` checks incoming token hashes against `api_credentials.token_hash` while ensuring non-revoked and unexpired statuses [crates/ai-memory-store/src/api_credentials.rs:152-182]().
*   **Credential Lifecycle**: The store layer supports counting active credentials via `count_active_api_credentials_for_user()`, rotating hashes with `rotate_api_credential()`, revoking keys with `revoke_api_credential()`, and updating usage telemetry via `touch_api_credential()` [crates/ai-memory-store/src/api_credentials.rs:86-146]().
*   **Audit Integration**: Every write operation carries the resolved `ActorContext`, ensuring that downstream audit logs record the exact user name, email, or client identifier [docs/users.md:11]().

Sources: [crates/ai-memory-store/src/api_credentials.rs:1-182](), [crates/ai-memory-core/src/actor.rs:45-89]()

---

## 4. Admission Webhook Chain & Pre-Persistence Security

The HTTP admission-webhook chain provides a synchronous extension point that intercepts wiki writes, deletes, project/workspace purges, and handoff operations just before durable commits occur [docs/admission-webhooks.md:1-12]().

```mermaid
graph TD
    WikiOperation["Wiki Write / Handoff Operation"] --> AdmissionChainRun{{"AdmissionChain::run_blocking_webhooks"}}
    AdmissionChainRun --> IterWebhooks{{"For each WebhookConfig"}}
    IterWebhooks --> HttpPost["HTTP POST to External Webhook Service"]
    HttpPost --> RequestHeaders{{"X-Memory-Op: AdmissionOp"}}
    HttpPost --> RequestPayload{{"{ page: Markdown, ctx: AdmissionContext }"}}
    HttpPost --> ServiceResponse{{"Webhook Service Response"}}
    ServiceResponse -- "200 OK (Mutated Page)" --> ApplyMutation["Apply Mutation to Markdown"]
    ServiceResponse -- "204 No Content" --> ContinueChain["Continue Chain (No Mutation)"]
    ServiceResponse -- "4xx/5xx Error" --> HandlePolicy{{"Handle FailurePolicy"}}
    HandlePolicy -- "Ignore" --> ContinueChain
    HandlePolicy -- "Reject" --> AbortOp["Abort Operation (WikiError)"]
    ApplyMutation --> IterWebhooks
    ContinueChain --> IterWebhooks
    IterWebhooks -- "All webhooks processed" --> DurableCommit["Atomic Persistence / Store Upsert"]
    AbortOp --> OperationFailed["Operation Failed"]
```
*Figure 2: Admission Webhook Chain Flow (`Wiki::write_page`, `AdmissionContext`, `WebhookConfig`, `FailurePolicy`)* [crates/ai-memory-wiki/src/admission.rs:1-158]()

### Lifecycle Operations (`AdmissionOp`)
Webhooks subscribe to specific event types defined in `AdmissionOp` [crates/ai-memory-wiki/src/admission.rs:42-100]():
*   `WritePage`: Direct updates via MCP tools or CLI [crates/ai-memory-wiki/src/admission.rs:84-88]()
*   `Consolidate`: LLM consolidation passes (invoked twice: preflight with empty body, and commit-time with real content) [docs/admission-webhooks.md:46-54]()
*   `Delete`: Single-page removal [crates/ai-memory-wiki/src/admission.rs:92-94]()
*   `PurgeProject`, `PurgeSession`, `PurgeWorkspace`: Destruction flows [crates/ai-memory-wiki/src/admission.rs:102-115]()
*   `MoveProject`, `MoveSession`: Project or session relocation [crates/ai-memory-wiki/src/admission.rs:116-125]()
*   `HandoffBegin`, `HandoffAccept`, `HandoffCancel`: Baton passing lifecycle events [crates/ai-memory-wiki/src/admission.rs:126-137]()
*   `MessageSend`, `MessagePop`, `MessageCancel`: Cross-project message lifecycle [crates/ai-memory-wiki/src/admission.rs:138-146]()

### Failure Policies & Loop Prevention
*   **`FailurePolicy::Ignore`**: Logs a warning on webhook timeout or error and continues with unmutated data [crates/ai-memory-wiki/src/admission.rs:1-18]().
*   **`FailurePolicy::Reject`**: Aborts the underlying write or operation entirely [crates/ai-memory-wiki/src/admission.rs:1-18]().
*   **Loop Prevention**: Callers can set `X-Memory-Skip-Admission-Chain` to prevent recursive re-invocation when webhooks perform callback writes [crates/ai-memory-wiki/src/admission.rs:23-28]().

Sources: [docs/admission-webhooks.md:1-114](), [crates/ai-memory-wiki/src/admission.rs:1-158]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/src/commands/bootstrap.rs](crates/ai-memory-cli/src/commands/bootstrap.rs)
- [crates/ai-memory-cli/src/commands/llm_test.rs](crates/ai-memory-cli/src/commands/llm_test.rs)
- [crates/ai-memory-consolidate/prompts/batch_consolidate_system.md](crates/ai-memory-consolidate/prompts/batch_consolidate_system.md)
- [crates/ai-memory-consolidate/prompts/bootstrap_system.md](crates/ai-memory-consolidate/prompts/bootstrap_system.md)
- [crates/ai-memory-consolidate/prompts/lint_system.md](crates/ai-memory-consolidate/prompts/lint_system.md)
- [crates/ai-memory-consolidate/prompts/single_consolidate_system.md](crates/ai-memory-consolidate/prompts/single_consolidate_system.md)
- [crates/ai-memory-consolidate/src/bootstrap.rs](crates/ai-memory-consolidate/src/bootstrap.rs)
- [crates/ai-memory-consolidate/src/consolidator.rs](crates/ai-memory-consolidate/src/consolidator.rs)
- [crates/ai-memory-consolidate/src/lib.rs](crates/ai-memory-consolidate/src/lib.rs)
- [crates/ai-memory-llm/src/factory.rs](crates/ai-memory-llm/src/factory.rs)
- [crates/ai-memory-llm/src/lib.rs](crates/ai-memory-llm/src/lib.rs)
- [crates/ai-memory-llm/src/openai_compat.rs](crates/ai-memory-llm/src/openai_compat.rs)
- [crates/ai-memory-llm/src/opencode.rs](crates/ai-memory-llm/src/opencode.rs)
- [docs/llm-providers.md](docs/llm-providers.md)

</details>



The `ai-memory` system relies on Large Language Models (LLMs) for high-level reasoning tasks that transform raw agent activity into a structured knowledge base. This integration is handled by primary subsystems: a provider abstraction layer that normalizes different API dialects [crates/ai-memory-llm/src/lib.rs:1-9](), a consolidation pipeline that synthesizes session logs into wiki pages [crates/ai-memory-consolidate/src/consolidator.rs:1-6](), and a bootstrap system for seeding new wikis from project history [crates/ai-memory-consolidate/src/bootstrap.rs:1-16]().

For comprehensive details on each component, refer to the child pages:
- [LLM Provider Abstraction](#4.1) — The `LlmProvider` trait, factory, and provider implementations [crates/ai-memory-llm/src/factory.rs:27-51](), [crates/ai-memory-llm/src/provider.rs:1-20]().
- [Consolidation Pipeline](#4.2) — Observation synthesis, routing, and frontmatter assembly [docs/llm-providers.md:37-46]().
- [Bootstrap & Backfill](#4.3) — Seeding from project history and doctor commands [docs/llm-providers.md:69-77]().
- [Auto-Improvement Loop](#4.4) — Background session reviews and proposal staging [docs/llm-providers.md:8-20]().

### System Overview: From Observations to Wiki

The following diagram illustrates how the LLM integration bridges the gap between raw "Natural Language Space" (user prompts, tool outputs) and the structured "Code Entity Space" (Markdown files, SQLite records), mapping system components to code entities (`ai_memory_llm`, `LlmProvider`, `factory::build_provider`).

**LLM Data Flow Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentHookIngress"] -- "HookEnvelope" --> B["HookIngestionPipeline"]
        B -- "Observation" --> C[("SQLiteStore")]
    end

    subgraph "LLMIntegrationLayer"
        D["Consolidator"] -- "FetchObservations" --> C
        D -- "build_batch_request()" --> E["Arc<dyn LlmProvider>"]
        E -- "complete_structured()" --> F["ConsolidationPipeline"]
    end

    subgraph "CodeEntitySpace"
        F -- "WritePageRequest" --> G["WikiFilesystem"]
        F -- "IndexPage" --> C
        H["Bootstrap"] -- "SeedFromGitAndDocs" --> F
    end

    style E stroke-width:2px
    style F stroke-width:2px
    style H stroke-width:2px
```
**Sources:** [crates/ai-memory-llm/src/lib.rs:1-34](), [crates/ai-memory-llm/src/factory.rs:27-51](), [crates/ai-memory-consolidate/src/consolidator.rs:1-172]()

---

## LLM Provider Abstraction (#4.1)

To avoid vendor lock-in and handle the varied dialects of modern LLM APIs, `ai-memory` uses the `LlmProvider` trait [crates/ai-memory-llm/src/provider.rs:1-20](). Each provider (such as `OpenAiProvider`, `AnthropicProvider`, `GeminiProvider`, `OpenAiCompatProvider`, and `OpenCodeProvider`) ships with a native, typed `reqwest` client to ensure schema strictness and prevent silent field dropping [crates/ai-memory-llm/src/lib.rs:1-9]().

Key architectural aspects:
*   **Provider Choice & Factory**: The `ProviderChoice` enum lists available backends (Anthropic, OpenAI, Gemini, Codex, Copilot, OpenCode, etc.), mapped via `factory::build_provider` and `ProviderConfig` [crates/ai-memory-llm/src/factory.rs:27-51](), [crates/ai-memory-llm/src/factory.rs:115-155]().
*   **Embedder Trait**: A parallel `Embedder` trait handles vector embeddings through implementations like `OpenAiEmbedder`, `VoyageEmbedder`, `GoogleEmbedder`, and local candle embeddings (`LocalEmbedder`) [crates/ai-memory-llm/src/embedding.rs:38-88](), [crates/ai-memory-llm/src/factory.rs:158-198]().
*   **Reasoning and Normalization**: Providers support `ReasoningEffort` configuration, and compatibility wrappers handle normalization such as stripping `<think>` blocks from local engines [crates/ai-memory-llm/src/openai.rs:119-122](), [crates/ai-memory-llm/src/factory.rs:115-155]().

For deep technical details, OAuth/OIDC flows, fallback chains, and local embeddings, see [LLM Provider Abstraction](#4.1).

**Sources:** [crates/ai-memory-llm/src/lib.rs:1-34](), [crates/ai-memory-llm/src/factory.rs:27-155](), [crates/ai-memory-llm/src/embedding.rs:38-88](), [crates/ai-memory-llm/src/openai.rs:119-122]()

---

## Consolidation Pipeline (#4.2)

The consolidation pipeline transforms ephemeral session observations into durable wiki entries via the `Consolidator` structure [crates/ai-memory-consolidate/src/consolidator.rs:158-172](). When consolidation is triggered (on pre-compact, manually via `memory_consolidate`, or opt-in at session end), the system queries observations and formats prompt requests [docs/llm-providers.md:8-16]().

Key components covered in the child page:
*   **Prompt Customization**: Projects can define `_prompts/consolidation.md` to tailor consolidation style and preferences [docs/llm-providers.md:37-46]().
*   **Page Routing & Synthesis**: Classifying observations into `PageKind` categories, handling single vs multi-page consolidation, typed edges, and OKF frontmatter assembly [docs/ai-memory-consolidate/prompts/batch_consolidate_system.md:1-115]().
*   **Linting and Contradictions**: Subsystem checking for contradiction and enforcing faithfulness rules [docs/llm-providers.md:34-39]().

For details on prompt templates, routing, and validation, see [Consolidation Pipeline](#4.2).

**Sources:** [docs/llm-providers.md:8-46](), [crates/ai-memory-consolidate/src/consolidator.rs:158-172](), [docs/ai-memory-consolidate/prompts/batch_consolidate_system.md:1-115]()

---

## Bootstrap & Backfill (#4.3)

The bootstrap subsystem allows initializing an empty wiki from project history (git log, README, documentation files, and module headers) through the `Bootstrap` engine [crates/ai-memory-consolidate/src/bootstrap.rs:1-31](). It manages token budgeting, chunked LLM calls, idempotency via manifests, and dry-run modes [crates/ai-memory-consolidate/src/bootstrap.rs:17-31]().

Key aspects:
*   **Project Seeding**: Ingests repository documentation and history to produce initial structured wiki files using `BootstrapSource` and `SourceKind` classifications [crates/ai-memory-consolidate/src/bootstrap.rs:107-162]().
*   **Repair and Maintenance**: Provides backfill and doctor commands for repairing and reindexing existing data structures.

For complete coverage of token budgeting, idempotency, and backfill execution, see [Bootstrap & Backfill](#4.3).

**Sources:** [docs/llm-providers.md:69-77](), [crates/ai-memory-consolidate/src/bootstrap.rs:1-162]()

---

## Auto-Improvement Loop (#4.4)

The auto-improvement loop reviews completed agent sessions to propose background wiki edits. It operates on phased token budgets, stages proposals, logs pending writes to an audit trail, and respects the `require_approval` setting or scheduled background runner configuration [docs/llm-providers.md:8-20]().

**Auto-Improvement Workflow**
```mermaid
graph TD
    subgraph "BackgroundTaskSpace"
        A["AutoImproveScheduler"] -- "SelectSessions" --> B["LlmProvider::complete"]
        B -- "IdentifyGaps" --> C["AutoImproveProposal"]
    end

    subgraph "StagingAndAudit"
        C -- "ApplyBudget" --> D["ProposalProjection"]
        D -- "AuditTrail" --> E["PendingWritesStore"]
    end

    subgraph "CommitPhase"
        E -- "RequireApproval" --> F["WikiFilesystemCommit"]
        E -- "AutoApprove" --> F
    end
```
**Sources:** [docs/llm-providers.md:8-20](), [crates/ai-memory-consolidate/src/lib.rs:33-51]()

For details on phased budgets, proposal staging, projection, and the background runner, see [Auto-Improvement Loop](#4.4).

**Sources:** [docs/llm-providers.md:8-20](), [crates/ai-memory-consolidate/src/lib.rs:33-51]()

---

# Page: LLM Provider Abstraction

# LLM Provider Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/src/commands/llm_test.rs](crates/ai-memory-cli/src/commands/llm_test.rs)
- [crates/ai-memory-llm/src/anthropic.rs](crates/ai-memory-llm/src/anthropic.rs)
- [crates/ai-memory-llm/src/auth.rs](crates/ai-memory-llm/src/auth.rs)
- [crates/ai-memory-llm/src/codex.rs](crates/ai-memory-llm/src/codex.rs)
- [crates/ai-memory-llm/src/codex_responses.rs](crates/ai-memory-llm/src/codex_responses.rs)
- [crates/ai-memory-llm/src/copilot.rs](crates/ai-memory-llm/src/copilot.rs)
- [crates/ai-memory-llm/src/cursor_agent.rs](crates/ai-memory-llm/src/cursor_agent.rs)
- [crates/ai-memory-llm/src/embedding.rs](crates/ai-memory-llm/src/embedding.rs)
- [crates/ai-memory-llm/src/error.rs](crates/ai-memory-llm/src/error.rs)
- [crates/ai-memory-llm/src/factory.rs](crates/ai-memory-llm/src/factory.rs)
- [crates/ai-memory-llm/src/fallback.rs](crates/ai-memory-llm/src/fallback.rs)
- [crates/ai-memory-llm/src/gemini.rs](crates/ai-memory-llm/src/gemini.rs)
- [crates/ai-memory-llm/src/google.rs](crates/ai-memory-llm/src/google.rs)
- [crates/ai-memory-llm/src/lib.rs](crates/ai-memory-llm/src/lib.rs)
- [crates/ai-memory-llm/src/oidc.rs](crates/ai-memory-llm/src/oidc.rs)
- [crates/ai-memory-llm/src/openai.rs](crates/ai-memory-llm/src/openai.rs)
- [crates/ai-memory-llm/src/openai_compat.rs](crates/ai-memory-llm/src/openai_compat.rs)
- [crates/ai-memory-llm/src/openai_oauth.rs](crates/ai-memory-llm/src/openai_oauth.rs)
- [crates/ai-memory-llm/src/opencode.rs](crates/ai-memory-llm/src/opencode.rs)
- [crates/ai-memory-llm/src/stored_token.rs](crates/ai-memory-llm/src/stored_token.rs)
- [crates/ai-memory-llm/src/types.rs](crates/ai-memory-llm/src/types.rs)
- [crates/ai-memory-llm/tests/suite/anthropic_provider.rs](crates/ai-memory-llm/tests/suite/anthropic_provider.rs)
- [crates/ai-memory-llm/tests/suite/copilot_provider.rs](crates/ai-memory-llm/tests/suite/copilot_provider.rs)
- [crates/ai-memory-llm/tests/suite/cursor_provider.rs](crates/ai-memory-llm/tests/suite/cursor_provider.rs)
- [crates/ai-memory-llm/tests/suite/embedder_retry_after.rs](crates/ai-memory-llm/tests/suite/embedder_retry_after.rs)
- [crates/ai-memory-llm/tests/suite/mod.rs](crates/ai-memory-llm/tests/suite/mod.rs)
- [crates/ai-memory-llm/tests/suite/openai_compat_strict.rs](crates/ai-memory-llm/tests/suite/openai_compat_strict.rs)
- [crates/ai-memory-llm/tests/support/fake_codex.rs](crates/ai-memory-llm/tests/support/fake_codex.rs)
- [docs/llm-provider-comparison.md](docs/llm-provider-comparison.md)
- [docs/llm-provider-fallback.md](docs/llm-provider-fallback.md)
- [docs/llm-providers.md](docs/llm-providers.md)
- [tests/e2e/handoff_smoke.sh](tests/e2e/handoff_smoke.sh)

</details>



## Purpose & Scope
This page details the LLM integration layer in `ai-memory`, defined primarily in `crates/ai-memory-llm/` [crates/ai-memory-llm/src/lib.rs:1-9](). The subsystem provides a unified abstraction (`LlmProvider` and `Embedder` traits) implemented via native, typed `reqwest` clients rather than generic multi-provider gateways like LiteLLM, ensuring schema adherence and preventing unknown keyword drops [crates/ai-memory-llm/src/lib.rs:1-9](). It covers provider implementations (OpenAI, Anthropic, Gemini, Copilot, Codex, OpenCode, Cursor agent, and OpenAI-compatible endpoints), OAuth/OIDC authentication flows, fallback chains, structured output mechanisms, and local vector embeddings.

Sources: [crates/ai-memory-llm/src/lib.rs:1-9]()

---

## Provider Architecture & Factory

The system instantiates concrete implementations of `LlmProvider` through `factory::build_provider`, mapping a `ProviderChoice` enum and a `ProviderConfig` struct into an `Arc<dyn LlmProvider>` [crates/ai-memory-llm/src/factory.rs:1-155]().

### The LlmProvider Trait
The `LlmProvider` trait specifies the asynchronous methods required for chat completions and raw structured outputs [crates/ai-memory-llm/src/lib.rs:96-96]().

| Method | Description | Source |
| :--- | :--- | :--- |
| `name()` | Returns the wire-format provider string identifier. | [crates/ai-memory-llm/src/lib.rs:96-96]() |
| `model()` | Returns the active model identifier string. | [crates/ai-memory-llm/src/lib.rs:96-96]() |
| `complete()` | Executes an unstructured chat completion request. | [crates/ai-memory-llm/src/lib.rs:96-96]() |
| `complete_structured_raw()` | Low-level method that requests and returns raw JSON based on a JSON schema. | [crates/ai-memory-llm/src/lib.rs:96-96]() |

Sources: [crates/ai-memory-llm/src/lib.rs:96-96]()

### Provider Mapping and Ingress Flow

Diagram: Provider Factory Routing
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["Config"] -- "ProviderConfig" --> B["factory::build_provider"]
        B --> C{"ProviderChoice"}
        C -- "Anthropic" --> D["AnthropicProvider"]
        C -- "OpenAi" --> E["OpenAiProvider"]
        C -- "Gemini" --> F["GeminiProvider"]
        C -- "OpenAiCompat" --> G["OpenAiCompatProvider"]
        C -- "OpenAiOAuth" --> H["OpenAiOAuthProvider"]
        C -- "Codex" --> I["CodexProvider"]
        C -- "Copilot" --> J["CopilotProvider"]
        C -- "OpenCode" --> K["OpenCodeProvider"]
        C -- "Cursor" --> Z["CursorAgentProvider"]
    end

    subgraph "Natural Language Space"
        D -- "Messages API" --> L["Anthropic API"]
        E -- "Chat Completions" --> M["OpenAI API"]
        F -- "Generative Language" --> N["Google Gemini API"]
        G -- "v1/chat/completions" --> O["Ollama / vLLM"]
        H -- "Codex Responses" --> P["ChatGPT Backend"]
        I -- "Codex CLI Auth" --> Q["Codex App-Server"]
        J -- "vscode-chat" --> R["GitHub Copilot"]
        K -- "OpenAI-compat / Zen" --> S["OpenCode Cloud"]
        Z -- "agent --print --mode ask" --> T["Cursor CLI"]
    end
```
Sources: [crates/ai-memory-llm/src/factory.rs:27-51](), [crates/ai-memory-llm/src/factory.rs:115-155]()

---

## Concrete Provider Implementations

Each provider targets specific wire protocols and authentication requirements:

*   **OpenAiProvider**: Implements OpenAI Chat Completions with native support for `response_format = { type: "json_schema", strict: true }` [crates/ai-memory-llm/src/lib.rs:16-17](). Supports both `Official` and `Compat` request dialects [crates/ai-memory-llm/src/openai.rs:90-97]().
*   **AnthropicProvider**: Implements the Anthropic Messages API using static API keys or OAuth subscription tokens with pinned beta headers [crates/ai-memory-llm/src/lib.rs:13-15]().
*   **GeminiProvider**: Interfaces with the Google Generative Language API, mapping assistant roles to `"model"` and injecting `responseMimeType` [crates/ai-memory-llm/src/gemini.rs:1-189]().
*   **OpenAiCompatProvider**: Wraps `OpenAiProvider` with a configurable base URL for local engines like Ollama, vLLM, or LM Studio, defaulting to a tolerant JSON extractor [crates/ai-memory-llm/src/openai_compat.rs:58-93]().
*   **OpenAiOAuthProvider**: Manages ChatGPT/Codex OAuth tokens, communicating directly with the Codex Responses API and handling account IDs extracted from JWT claims [crates/ai-memory-llm/src/openai_oauth.rs:1-147]().
*   **CodexProvider**: Reuses CLI-owned authentication files and delegates refresh mechanisms to `codex app-server` or local credential files [crates/ai-memory-llm/src/lib.rs:73-76]().
*   **CopilotProvider**: Exchanges GitHub user tokens for short-lived Copilot API tokens, routing chat and embedding requests through GitHub Copilot's infrastructure using integration headers (`vscode-chat`) [crates/ai-memory-llm/src/copilot.rs:1-75]().
*   **OpenCodeProvider**: Routes requests to OpenCode's Go endpoint or Zen catalogue via OpenAI-compatible endpoints with specific session headers (`x-opencode-session`) [crates/ai-memory-llm/src/opencode.rs:30-49]().
*   **CursorAgentProvider**: Shells out to the logged-in Cursor Agent CLI (`agent --print --mode ask`) using an allowlisted environment to process untrusted session text safely [crates/ai-memory-llm/src/cursor_agent.rs:1-119]().

Sources: [crates/ai-memory-llm/src/lib.rs:11-34](), [crates/ai-memory-llm/src/openai.rs:90-97](), [crates/ai-memory-llm/src/copilot.rs:1-75](), [crates/ai-memory-llm/src/opencode.rs:30-49](), [crates/ai-memory-llm/src/cursor_agent.rs:1-119]()

---

## Structured Output & Schema Sanitization

Structured extraction relies on `schemars`-generated JSON schemas adapted to each provider's constraints:

| Provider | Strategy | Implementation Detail |
| :--- | :--- | :--- |
| **Anthropic** | Tool Use Mode | Sets `tools[0]` to the target schema with `tool_choice = "tool"`, parsing the resulting `tool_use` content block [crates/ai-memory-llm/src/lib.rs:13-15](). |
| **OpenAI / Copilot / Codex** | Strict JSON Schema | Uses `response_format = { type: "json_schema", strict: true }` [crates/ai-memory-llm/src/lib.rs:16-18](). |
| **Gemini** | Native JSON Mode | Sends `responseMimeType = "application/json"` and an OpenAPI 3 subset schema where `$ref`s are inlined and Draft-2020-12 keywords are stripped [crates/ai-memory-llm/src/lib.rs:23-25](). |
| **OpenAI-Compat** | Tolerant Parsing | Asks for `json_object` or falls back to stripping reasoning blocks (`<think>`, `<thinking>`) and extracting the first balanced `{...}` JSON block [crates/ai-memory-llm/src/lib.rs:31-34](). |
| **Cursor** | Prompt-Carried Schema | Schema travels in the prompt; response is parsed leniently with serde deserialization as the sole validation [crates/ai-memory-llm/src/lib.rs:26-30](). |

Sources: [crates/ai-memory-llm/src/lib.rs:11-35](), [crates/ai-memory-llm/src/openai_compat.rs:30-56]()

---

## OAuth, OIDC Flows & Token Persistence

Authentication helpers under `auth/`, `oidc.rs`, and `stored_token.rs` handle multi-provider credential lifecycles:
*   **OIDC (`oidc.rs`)**: Implements device authorization (`request_device_code`), polling token endpoints (`poll_token_once`), and refreshing access tokens (`refresh_access_token`) using standard OIDC discovery (`OidcDiscovery`) [crates/ai-memory-llm/src/oidc.rs:136-140]().
*   **Stored Tokens (`stored_token.rs`, `openai_oauth.rs`)**: Manages token persistence via `StoredOAuthToken`, automatically refreshing expired access tokens using stored refresh tokens [crates/ai-memory-llm/src/openai_oauth.rs:66-116]().
*   **Copilot Token Exchange (`copilot.rs`)**: Exchanges GitHub OAuth user tokens for transient Copilot API bearer tokens, managing expiration margins (`COPILOT_REFRESH_MARGIN_MS`) [crates/ai-memory-llm/src/copilot.rs:60-136]().

Sources: [crates/ai-memory-llm/src/oidc.rs:136-140](), [crates/ai-memory-llm/src/openai_oauth.rs:66-116](), [crates/ai-memory-llm/src/copilot.rs:60-136]()

---

## Fallback Chains & Circuit Breakers

The `FallbackLlmProvider` encapsulates a primary and backup provider list with circuit-breaking capabilities (`CIRCUIT_COOLDOWN`) to gracefully handle transient provider failures or rate limits [crates/ai-memory-llm/src/fallback.rs:1-127](). When an execution fails on a candidate, the fallback wrapper records the failure state and rotates to the next available `Candidate` in the chain [crates/ai-memory-llm/src/fallback.rs:1-127]().

Sources: [crates/ai-memory-llm/src/fallback.rs:1-127]()

---

## Embedder Trait & Local Embeddings

The `Embedder` trait provides asynchronous text embedding for hybrid retrieval and index generation [crates/ai-memory-llm/src/embedding.rs:33-88]().

Diagram: Embedder Routing and Providers
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["Embedder::embed"] --> B["factory::build_embedder"]
        B --> C["OpenAiEmbedder"]
        B --> D["VoyageEmbedder"]
        B --> E["GoogleEmbedder"]
        B --> F["OpenAiCompatEmbedder"]
        B --> G["LocalEmbedder"]
        B --> H["CopilotEmbedder"]
    end

    subgraph "Natural Language Space"
        C -- "POST /v1/embeddings" --> I["OpenAI API"]
        D -- "POST /v1/embeddings" --> J["Voyage AI API"]
        E -- "POST /embedContent" --> K["Google Gemini API"]
        F -- "POST /embeddings" --> L["Local Ollama / vLLM"]
        G -- "In-process Candle/BERT" --> M["Local Disk Model File"]
        H -- "POST /embeddings" --> N["GitHub Copilot API"]
    end
```
Sources: [crates/ai-memory-llm/src/embedding.rs:33-88](), [crates/ai-memory-llm/src/factory.rs:157-165]()

### Implementations
*   **OpenAiEmbedder**: Calls OpenAI's `/v1/embeddings` endpoint with head-truncation (`OPENAI_EMBED_MAX_TOKENS`) [crates/ai-memory-llm/src/embedding.rs:29-166]().
*   **VoyageEmbedder**: Integrates Voyage AI embedding endpoints [crates/ai-memory-llm/src/embedding.rs:1-1024]().
*   **GoogleEmbedder**: Interfaces with Gemini's `embedContent` API [crates/ai-memory-llm/src/embedding.rs:1-1024]().
*   **CopilotEmbedder**: Reuses Copilot authentication to query GitHub's OpenAI-compatible embedding endpoint [crates/ai-memory-llm/src/lib.rs:109-114]().
*   **LocalEmbedder (`local.rs`)**: Built with the `local-embeddings` feature flag, providing in-process pure-Rust embeddings (`all-MiniLM-L6-v2`, 384 dimensions) using `candle` without requiring network access or an external server, loading weights from `<data_dir>/models/` [crates/ai-memory-llm/src/lib.rs:134-135]().

Sources: [crates/ai-memory-llm/src/embedding.rs:29-166](), [crates/ai-memory-llm/src/lib.rs:134-135]()

---

# Page: Consolidation Pipeline

# Consolidation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [crates/ai-memory-cli/src/commands/bootstrap.rs](crates/ai-memory-cli/src/commands/bootstrap.rs)
- [crates/ai-memory-consolidate/prompts/batch_consolidate_system.md](crates/ai-memory-consolidate/prompts/batch_consolidate_system.md)
- [crates/ai-memory-consolidate/prompts/bootstrap_system.md](crates/ai-memory-consolidate/prompts/bootstrap_system.md)
- [crates/ai-memory-consolidate/prompts/lint_system.md](crates/ai-memory-consolidate/prompts/lint_system.md)
- [crates/ai-memory-consolidate/prompts/single_consolidate_system.md](crates/ai-memory-consolidate/prompts/single_consolidate_system.md)
- [crates/ai-memory-consolidate/prompts/wikilinks_fragment.md](crates/ai-memory-consolidate/prompts/wikilinks_fragment.md)
- [crates/ai-memory-consolidate/src/bootstrap.rs](crates/ai-memory-consolidate/src/bootstrap.rs)
- [crates/ai-memory-consolidate/src/consolidator.rs](crates/ai-memory-consolidate/src/consolidator.rs)
- [crates/ai-memory-consolidate/src/lib.rs](crates/ai-memory-consolidate/src/lib.rs)
- [crates/ai-memory-consolidate/src/lint.rs](crates/ai-memory-consolidate/src/lint.rs)
- [crates/ai-memory-consolidate/src/prompt_template.rs](crates/ai-memory-consolidate/src/prompt_template.rs)
- [crates/ai-memory-consolidate/tests/fixtures/contradiction_evidence.json](crates/ai-memory-consolidate/tests/fixtures/contradiction_evidence.json)
- [crates/ai-memory-consolidate/tests/suite/aging_lifecycle.rs](crates/ai-memory-consolidate/tests/suite/aging_lifecycle.rs)
- [crates/ai-memory-consolidate/tests/suite/contradiction_lint.rs](crates/ai-memory-consolidate/tests/suite/contradiction_lint.rs)
- [crates/ai-memory-store/migrations/V62__page_ingestion_windows.sql](crates/ai-memory-store/migrations/V62__page_ingestion_windows.sql)
- [crates/ai-memory-store/src/testdata/V62__page_ingestion_windows.pre776.sql](crates/ai-memory-store/src/testdata/V62__page_ingestion_windows.pre776.sql)
- [docs/design-memory-aging.md](docs/design-memory-aging.md)
- [docs/design-page-ingestion-windows.md](docs/design-page-ingestion-windows.md)
- [docs/temporal.md](docs/temporal.md)

</details>



The **Consolidation Pipeline** is the intelligence layer of `ai-memory` that transforms raw, chronological session observations, git history, and project documentation into structured, durable knowledge within the Karpathy-style LLM Wiki [crates/ai-memory-consolidate/src/lib.rs:1-9](). It manages the entire lifecycle of memory consolidation from initial project bootstrapping (`Bootstrap`) to periodic health audits (`Linting`) and session-end summarization (`Consolidator`) [crates/ai-memory-consolidate/src/lib.rs:11-31]().

---

## Architecture Overview

The pipeline operates as a series of structured LLM transformations using type-safe schemas from `ai_memory_llm` to ensure model outputs map directly to Rust entities that can be written safely to the `Wiki` and `Store`.

### Data Flow: Natural Language Space to Code Entity Space

The following diagram bridges the natural language inputs and LLM transformation layer to the concrete Rust types and persistence layers in the codebase.

**Consolidation Data Flow Architecture**
```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        NL1["GitCommitLogAndDocs"]
        NL2["SessionObservations"]
        NL3["ExistingWikiPages"]
    end

    subgraph ConsolidationLogic["ConsolidationLogic"]
        BL1["collect_sources / bootstrap.rs"]
        BL2["Consolidator::consolidate_session"]
        BL3["run_lint / lint.rs"]
        
        LLM["LlmProvider"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        CE1["BootstrapBatch"]
        CE2["ConsolidatedBatch"]
        CE3["LintReport"]
        
        ST1["Wiki::write_page"]
        ST2["StoreSQLite"]
    end

    NL1 --> BL1
    BL1 -->|"BootstrapSource"| LLM
    LLM -->|"JSON"| CE1
    
    NL2 -->|"Observation"| BL2
    BL2 -->|"ChatRequest"| LLM
    LLM -->|"JSON"| CE2
    
    NL3 -->|"DecayCandidate"| BL3
    BL3 -->|"ChatRequest"| LLM
    LLM -->|"JSON"| CE3

    CE1 --> ST1
    CE2 --> ST1
    ST1 --> ST2
```
Sources: [crates/ai-memory-consolidate/src/consolidator.rs:130-187](), [crates/ai-memory-consolidate/src/bootstrap.rs:80-144](), [crates/ai-memory-consolidate/src/lint.rs:1-172]()

---

## Consolidation Modes & Prompt Engineering

The pipeline supports single-page and multi-page batch consolidation orchestrated by the `Consolidator` struct [crates/ai-memory-consolidate/src/consolidator.rs:158-170]().

### 1. Single-Page Consolidation (M7a)
`Consolidator::consolidate_session` processes an individual session's observation log against its heuristic session page [crates/ai-memory-consolidate/src/consolidator.rs:1-172](). It uses the `single_consolidate_system.md` system prompt and parses structured output into a `ConsolidatedPage` [crates/ai-memory-consolidate/src/types.rs:10-31]().

### 2. Multi-Page Consolidation (M7b) & Prompt Assembly
Batch consolidation uses `ConsolidatedBatch` via `batch_consolidate_system.md` to allow the LLM to fan out insights into multiple wiki pages [crates/ai-memory-consolidate/src/types.rs:159-163](). 

*   **Compile-Time Prompt Assembly:** Prompts are assembled at compile-time using the `prompt_with_wikilinks!` macro in `prompt_template.rs`, injecting the shared `wikilinks_fragment.md` and per-prompt slot parameters [crates/ai-memory-consolidate/src/prompt_template.rs:1-102]().
*   **Transient Error Resilience:** LLM calls invoke `complete_structured_with_retry`, enforcing a bounded retry loop (`CONSOLIDATION_LLM_MAX_ATTEMPTS = 3`, `CONSOLIDATION_LLM_RETRY_DELAY = 2s`) for transient HTTP `429` or `5xx` errors while failing fast on deterministic `4xx` errors [crates/ai-memory-consolidate/src/consolidator.rs:107-153]().
*   **Error Redirection:** Failures are summarized securely via `redacted_error_summary` to prevent leaking response bodies, tokens, or URLs [crates/ai-memory-consolidate/src/consolidator.rs:73-102]().

Sources: [crates/ai-memory-consolidate/src/consolidator.rs:73-170](), [crates/ai-memory-consolidate/src/types.rs:10-163](), [crates/ai-memory-consolidate/src/prompt_template.rs:1-102]()

### PageKind Routing Table

Generated pages are categorized by their semantic `PageKind` [crates/ai-memory-consolidate/src/types.rs:92-115]():

| PageKind | Target Path Pattern | Purpose |
| :--- | :--- | :--- |
| `Rule` | `_rules/<slug>.md` | Project-wide constraints or operational conventions [crates/ai-memory-consolidate/src/types.rs:95-99](). |
| `Decision` | `decisions/<slug>.md` | Architectural decisions (ADR-shaped records) [crates/ai-memory-consolidate/src/types.rs:100-103](). |
| `Gotcha` | `gotchas/<slug>.md` | Failure modes, surprises, or edge-case warnings [crates/ai-memory-consolidate/src/types.rs:104-107](). |
| `Procedure` | `procedures/<slug>.md` | Multi-step recurring operational workflows [crates/ai-memory-consolidate/src/types.rs:108-109](). |
| `Fact` | `concepts/<slug>.md` | General architectural concepts (Default tier) [crates/ai-memory-consolidate/src/types.rs:110-114](). |

Sources: [crates/ai-memory-consolidate/src/types.rs:92-115]()

### Prompt Execution and Error Flow

**Prompt Assembly and Execution Pipeline**
```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        TPL["prompts/single_consolidate_system.md"]
        WIK["prompts/wikilinks_fragment.md"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        MAC["prompt_with_wikilinks! macro"]
        REQ["ChatRequest"]
        FUN["complete_structured_with_retry"]
        ERR["redacted_error_summary"]
    end

    TPL --> MAC
    WIK --> MAC
    MAC -->|"AssembledPrompt"| REQ
    REQ --> FUN
    FUN -->|"LlmError::is_transient"| ERR
```
Sources: [crates/ai-memory-consolidate/src/consolidator.rs:107-153](), [crates/ai-memory-consolidate/src/prompt_template.rs:1-102](), [crates/ai-memory-consolidate/prompts/single_consolidate_system.md:1-127]()

---

## Typed Edges

Wiki pages can declare explicit, typed relationships to other pages using the `Relations` structure embedded in frontmatter [crates/ai-memory-consolidate/src/types.rs:33-81]().

*   **Closed Vocabulary:** To prevent unstructured folksonomies, relation kinds are strictly limited to `causes`, `fixes`, and `contradicts` [crates/ai-memory-consolidate/src/types.rs:50-60]().
*   **Strict JSON Schema Compatibility:** `Relations` is structured as a fixed-shape object rather than an open map (`BTreeMap`), ensuring robust compatibility with strict structured-output inference engines [crates/ai-memory-consolidate/src/types.rs:35-44]().
*   **Storage Integration:** Edges map directly onto the underlying SQLite `links` table via the `link_type` column [docs/typed-edges.md:78-80]().

Sources: [crates/ai-memory-consolidate/src/types.rs:33-81]()

---

## OKF Frontmatter Assembly

Every write processed via `Wiki::write_page` passes through an enforcement layer that normalizes frontmatter into Open Knowledge Format (OKF v0.2) compliance [docs/okf.md:1-96]().

*   **Deterministic Normalization:** `okf::conform_frontmatter` automatically populates missing required keys (`type`, `generated.by`, `generated.at`, `sources`, `stale_after`) based on path conventions and session provenance while preserving valid user fields [docs/okf.md:52-95]().
*   **Extension Preservation:** Custom metadata attributes (`tier`, `kind`, `slot_kind`, `pinned`, `summary`) are retained as spec-safe extension fields [docs/okf.md:64-66]().

Sources: [docs/okf.md:1-96]()

---

## Lint and Contradiction Subsystem

The lint subsystem (`run_lint`) performs automated health checks and contradiction detection across the wiki [crates/ai-memory-consolidate/src/lint.rs:1-172]().

### 1. Rule-Based Checks
Active by default without invoking an LLM, these checks evaluate structural anomalies:
*   **Stale Episodic Pages:** Flags unaccessed episodic pages exceeding a dynamic threshold calculated from the operator's decay lambda via `stale_days_for` [crates/ai-memory-consolidate/src/lint.rs:98-127]().
*   **Structural Defects:** Identifies empty bodies, duplicate titles across paths, and broken internal links.
*   **Declarative Contradictions:** Surfaces explicit `contradicts` relations declared in page frontmatter [crates/ai-memory-consolidate/tests/suite/typed_edges.rs:92-145]().

Sources: [crates/ai-memory-consolidate/src/lint.rs:98-127]()

### 2. Contradiction Detection Layers
*   **LLM-Driven Pass:** When `LintOptions.use_llm` is enabled, semantic page clusters are evaluated using `LINT_SYSTEM_PROMPT` to emit a `LintReport` containing structured `LintFinding` entries [crates/ai-memory-consolidate/src/lint.rs:16-63]().
*   **Zero-LLM Embedding Detector (A5):** Evaluates stored vector embeddings under the configured `EmbeddingCoord`, identifying pages within the `[contradiction_band_min, contradiction_band_max)` cosine-similarity band as advisory potential contradictions without triggering provider API calls [crates/ai-memory-consolidate/src/lint.rs:135-155](), [crates/ai-memory-consolidate/tests/suite/contradiction_lint.rs:1-199]().

Sources: [crates/ai-memory-consolidate/src/lint.rs:16-155](), [crates/ai-memory-consolidate/tests/suite/contradiction_lint.rs:1-199]()

---

# Page: Bootstrap & Backfill

# Bootstrap & Backfill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/src/commands/backfill.rs](crates/ai-memory-cli/src/commands/backfill.rs)
- [crates/ai-memory-cli/src/commands/bootstrap.rs](crates/ai-memory-cli/src/commands/bootstrap.rs)
- [crates/ai-memory-cli/src/commands/doctor.rs](crates/ai-memory-cli/src/commands/doctor.rs)
- [crates/ai-memory-cli/src/commands/run_autowire.rs](crates/ai-memory-cli/src/commands/run_autowire.rs)
- [crates/ai-memory-cli/src/commands/transcript_capture.rs](crates/ai-memory-cli/src/commands/transcript_capture.rs)
- [crates/ai-memory-cli/tests/suite/removal.rs](crates/ai-memory-cli/tests/suite/removal.rs)
- [crates/ai-memory-consolidate/prompts/batch_consolidate_system.md](crates/ai-memory-consolidate/prompts/batch_consolidate_system.md)
- [crates/ai-memory-consolidate/prompts/bootstrap_system.md](crates/ai-memory-consolidate/prompts/bootstrap_system.md)
- [crates/ai-memory-consolidate/prompts/lint_system.md](crates/ai-memory-consolidate/prompts/lint_system.md)
- [crates/ai-memory-consolidate/prompts/single_consolidate_system.md](crates/ai-memory-consolidate/prompts/single_consolidate_system.md)
- [crates/ai-memory-consolidate/src/bootstrap.rs](crates/ai-memory-consolidate/src/bootstrap.rs)
- [crates/ai-memory-consolidate/src/consolidator.rs](crates/ai-memory-consolidate/src/consolidator.rs)
- [crates/ai-memory-consolidate/src/lib.rs](crates/ai-memory-consolidate/src/lib.rs)
- [docs/design-boot-backfill.md](docs/design-boot-backfill.md)

</details>



## Purpose and Scope

This page documents the initialization, historical backfill, and data-repair subsystems of `ai-memory`. It covers seeding an empty wiki from project history (`ai-memory bootstrap`), replaying pre-existing local session transcripts into brand-new stores (`ai-memory backfill`), and auditing capture coverage across harnesses (`ai-memory doctor`).

Sources: [crates/ai-memory-consolidate/src/bootstrap.rs:1-168](), [crates/ai-memory-cli/src/commands/bootstrap.rs:33-148](), [docs/design-boot-backfill.md:1-250](), [crates/ai-memory-cli/src/commands/doctor.rs:1-176]()

---

## 1. Project Bootstrap (`ai-memory bootstrap`)

The `bootstrap` command resolves the "cold start" problem for new installations by performing a one-shot ingestion of historical project context (`git` logs, documentation, README files, and module doc-comments) into seed wiki pages via an LLM [crates/ai-memory-consolidate/src/bootstrap.rs:1-15]().

### Source Collection and Prioritization
The CLI scans local repositories and categorizes sources into `SourceKind` variants, each assigned a drop priority used during token budgeting [crates/ai-memory-consolidate/src/bootstrap.rs:87-122]().

| Source Kind | Drop Priority | Description |
| :--- | :--- | :--- |
| `SourceKind::ProjectRules` | `0` (Highest) | `CLAUDE.md`, `AGENTS.md`, or similar project-level rules [crates/ai-memory-consolidate/src/bootstrap.rs:107-132](). |
| `SourceKind::Readme` | `1` | The root `README.md` file [crates/ai-memory-consolidate/src/bootstrap.rs:107-134](). |
| `SourceKind::DocFile` | `2` | Markdown documentation files under `docs/` [crates/ai-memory-consolidate/src/bootstrap.rs:107-136](). |
| `SourceKind::GitCommit` | `3` | One-line summaries of recent git history [crates/ai-memory-consolidate/src/bootstrap.rs:107-138](). |
| `SourceKind::ModuleHeader` | `4` (Lowest) | Rust `//!` module-level doc-comments [crates/ai-memory-consolidate/src/bootstrap.rs:107-140](). |

Sources: [crates/ai-memory-consolidate/src/bootstrap.rs:107-142]()

### Token Budgeting and Chunking
Input tokens are estimated locally using `CHARS_PER_TOKEN` (fixed at `4`) [crates/ai-memory-consolidate/src/bootstrap.rs:53-53](). When total tokens exceed `max_input_tokens`, `prune_sources_to_budget` drops low-priority sources first [crates/ai-memory-consolidate/src/bootstrap.rs:19-23](). Large bundles are partitioned into sequential LLM chunks using `plan_bootstrap_chunks` based on `chunk_input_tokens` to prevent context limit errors [crates/ai-memory-consolidate/src/bootstrap.rs:21-23]().

Sources: [crates/ai-memory-consolidate/src/bootstrap.rs:19-23](), [crates/ai-memory-consolidate/src/bootstrap.rs:53-53]()

### Idempotency and Dry-Run
First-run execution writes a manifest to `<wiki>/<workspace>/<project>/bootstrap.md` [crates/ai-memory-consolidate/src/bootstrap.rs:27-28](). Subsequent runs fail with `BootstrapError::AlreadyBootstrapped` unless `--force` is supplied [crates/ai-memory-consolidate/src/bootstrap.rs:70-81](). Dry-run mode (`--dry-run`) plans the operation entirely client-side without executing remote calls or consuming LLM tokens [crates/ai-memory-cli/src/commands/bootstrap.rs:118-130]().

Sources: [crates/ai-memory-consolidate/src/bootstrap.rs:27-28](), [crates/ai-memory-consolidate/src/bootstrap.rs:70-81](), [crates/ai-memory-cli/src/commands/bootstrap.rs:118-130]()

Diagram: Bootstrap Pipeline Architecture (Natural Language Space to Code Entity Space)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        GitRepo["GitRepositoryAndDocs"] --> SourceColl["SourceCollectionAndReadmeFiles"]
    end

    subgraph "CodeEntitySpace"
        SourceColl --> CollectSources["collect_sources"]
        CollectSources --> PruneSources["prune_sources_to_budget"]
        PruneSources --> PlanChunks["plan_bootstrap_chunks"]
        PlanChunks --> BootstrapRun["Bootstrap::run"]
        BootstrapRun --> WriteWiki["Wiki::write_page"]
    end

    Sources: [crates/ai-memory-consolidate/src/bootstrap.rs:1-168](), [crates/ai-memory-cli/src/commands/bootstrap.rs:81-96]()
```

Sources: [crates/ai-memory-consolidate/src/bootstrap.rs:1-168](), [crates/ai-memory-cli/src/commands/bootstrap.rs:33-148]()

---

## 2. Pre-Hook Historical Backfill (`ai-memory backfill`)

Because lifecycle hooks are forward-only, installing `ai-memory` on an active project results in a cold start regarding past transcripts. The `ai-memory backfill` command imports pre-existing local session histories [docs/design-boot-backfill.md:40-47]().

### Ingestion Pipeline
Rather than writing to the internal workstream ledger, backfill replays transcripts through the live hook ingestion pipeline (`/hook/batch`) [docs/design-boot-backfill.md:7-19](). 
1. `export_transcript` (from `ai-memory-workstream`) reads harness session stores read-only, yielding a normalized `ExportedTranscript` [docs/design-boot-backfill.md:61-66]().
2. Events are batched into `POST /hook/batch` requests (capped at `HOOK_BATCH_ITEMS = 256`) [crates/ai-memory-cli/src/commands/backfill.rs:59-66]().
3. The server sanitizes and bounds every event, mapping them to real sessions and observations that consolidate into search-eligible wiki pages [docs/design-boot-backfill.md:61-81]().

Sources: [docs/design-boot-backfill.md:7-81](), [crates/ai-memory-cli/src/commands/backfill.rs:59-66]()

### Safeguards and Sentinels
- **Emptiness Gate:** Automatic backfill only executes if project session counts are zero [docs/design-boot-backfill.md:92-100]().
- **Sentinel Files:** To prevent repeated execution on boot, a local sentinel file is written to `<data_dir>/backfill-state/<hash(cwd)>` upon execution [crates/ai-memory-cli/src/commands/backfill.rs:137-143](). `--dry-run` operations skip creating this sentinel [docs/design-boot-backfill.md:26-27]().
- **Circuit Breakers:** Total imported events are bounded by `MAX_EVENTS_TOTAL = 50_000` [crates/ai-memory-cli/src/commands/backfill.rs:53-58]().

Sources: [docs/design-boot-backfill.md:26-28](), [docs/design-boot-backfill.md:92-100](), [crates/ai-memory-cli/src/commands/backfill.rs:53-58](), [crates/ai-memory-cli/src/commands/backfill.rs:137-143]()

Diagram: Backfill Data Flow (Natural Language Space to Code Entity Space)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawTranscripts["RawHarnessTranscriptsOnDisk"] --> TranscriptFiles["NativeSessionLogFiles"]
    end

    subgraph "CodeEntitySpace"
        TranscriptFiles --> ExportTranscript["export_transcript"]
        ExportTranscript --> TranscriptCapture["TranscriptCapture::decide"]
        TranscriptCapture --> PostBatch["POST /hook/batch"]
        PostBatch --> WriteSentinel["sentinel_path"]
    end

    Sources: [docs/design-boot-backfill.md:61-81](), [crates/ai-memory-cli/src/commands/backfill.rs:41-46](), [crates/ai-memory-cli/src/commands/backfill.rs:137-143]()
```

Sources: [docs/design-boot-backfill.md:1-250](), [crates/ai-memory-cli/src/commands/backfill.rs:1-154]()

---

## 3. Capture Coverage & Repair (`ai-memory doctor`)

The `ai-memory doctor` command detects gaps where a coding harness operates locally within a project directory but fails to register captured sessions on the server due to uninstalled hooks [crates/ai-memory-cli/src/commands/doctor.rs:1-20]().

### Implementation Mechanics
- **Local Scan:** `ai-memory doctor` iterates over `SCANNED_HARNESSES` (covering Claude, Codex, OpenCode, Kiro, Grok, and others) using read-only workstream adapters to count local native session files for the current working directory [crates/ai-memory-cli/src/commands/doctor.rs:46-61]().
- **Server Audit:** Queries `GET /admin/sessions/by-agent` to retrieve active server-side session totals per agent [crates/ai-memory-cli/src/commands/doctor.rs:105-118]().
- **Coverage Evaluation:** `CoverageRow::compute_uncaptured` flags harnesses that generated recent local session activity (`local_recent > 0`) but returned zero server captures (`captured == 0`) [crates/ai-memory-cli/src/commands/doctor.rs:79-103]().

Sources: [crates/ai-memory-cli/src/commands/doctor.rs:1-176]()

Diagram: Doctor Coverage Analysis
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LocalTranscripts["LocalHarnessTranscripts"] --> CoverageCheck["CaptureCoverageAudit"]
    end

    subgraph "CodeEntitySpace"
        CoverageCheck --> ScannedHarnesses["SCANNED_HARNESSES"]
        ScannedHarnesses --> ListNativeSessions["list_native_sessions"]
        ListNativeSessions --> ServerQuery["ByAgentResponse"]
        ServerQuery --> ComputeUncaptured["CoverageRow::compute_uncaptured"]
    end

    Sources: [crates/ai-memory-cli/src/commands/doctor.rs:36-61](), [crates/ai-memory-cli/src/commands/doctor.rs:91-103](), [crates/ai-memory-cli/src/commands/doctor.rs:105-118]()
```

Sources: [crates/ai-memory-cli/src/commands/doctor.rs:1-176]()

---

# Page: Auto-Improvement Loop

# Auto-Improvement Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-consolidate/Cargo.toml](crates/ai-memory-consolidate/Cargo.toml)
- [crates/ai-memory-consolidate/src/auto_improve.rs](crates/ai-memory-consolidate/src/auto_improve.rs)
- [crates/ai-memory-consolidate/src/auto_improve_schedule.rs](crates/ai-memory-consolidate/src/auto_improve_schedule.rs)
- [crates/ai-memory-consolidate/src/cold_cluster.rs](crates/ai-memory-consolidate/src/cold_cluster.rs)
- [crates/ai-memory-consolidate/src/dream.rs](crates/ai-memory-consolidate/src/dream.rs)
- [crates/ai-memory-consolidate/src/entropy_filter.rs](crates/ai-memory-consolidate/src/entropy_filter.rs)
- [crates/ai-memory-consolidate/src/experience.rs](crates/ai-memory-consolidate/src/experience.rs)
- [crates/ai-memory-consolidate/tests/suite/cold_cluster_sweep.rs](crates/ai-memory-consolidate/tests/suite/cold_cluster_sweep.rs)
- [crates/ai-memory-consolidate/tests/suite/dream_pass.rs](crates/ai-memory-consolidate/tests/suite/dream_pass.rs)
- [crates/ai-memory-consolidate/tests/suite/entropy_experience.rs](crates/ai-memory-consolidate/tests/suite/entropy_experience.rs)
- [crates/ai-memory-store/src/auto_improve.rs](crates/ai-memory-store/src/auto_improve.rs)
- [docs/auto-improve-eval-gates.md](docs/auto-improve-eval-gates.md)
- [docs/auto-improvement-loop.md](docs/auto-improvement-loop.md)
- [docs/examples/auto-improve-eval/README.md](docs/examples/auto-improve-eval/README.md)
- [docs/examples/auto-improve-eval/sample-proposal.json](docs/examples/auto-improve-eval/sample-proposal.json)
- [docs/examples/auto-improve-eval/score_proposal.py](docs/examples/auto-improve-eval/score_proposal.py)
- [docs/examples/auto-improve-eval/score_proposal.sh](docs/examples/auto-improve-eval/score_proposal.sh)
- [docs/examples/auto-improve-eval/test_score_proposal.py](docs/examples/auto-improve-eval/test_score_proposal.py)

</details>



The Auto-Improvement Loop is a background system that reviews completed agent sessions to identify durable lessons, patterns, and errors, proposing targeted wiki edits (such as updates to `_rules/`, `procedures/`, or `gotchas/`). Distinct from the immediate [Consolidation Pipeline](), the auto-improvement loop acts as a post-session curator that safely stages patches without mutating active agent contexts [docs/auto-improvement-loop.md:1-56]().

## Pipeline Overview & Data Flow

The subsystem runs in two distinct phases: a read-only LLM review pass that generates structured proposals, followed by a transactionally safe staging and auditing path [crates/ai-memory-consolidate/src/auto_improve.rs:1-6]().

**Figure 1: Auto-Improvement Data Flow from Observations to Staging**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Session["Agent_Session_Observations"]
        PromptEngine["Prompt Projection & Truncation"]
        LLMResponse["LlmProvider Structured Output"]
    end

    subgraph "Code_Entity_Space"
        Observation["Observation (ai_memory_core)"]
        Reviewer["run_auto_improve_review (auto_improve.rs)"]
        StageRun["stage_auto_improve_run_for_owner (ai_memory-store)"]
        Store["Store (ai_memory_store)"]
        Table["auto_improve_proposals table"]
    end

    Session --> Observation
    Observation --> PromptEngine
    PromptEngine --> Reviewer
    Reviewer --> LLMResponse
    LLMResponse --> StageRun
    StageRun --> Store
    Store --> Table
```
Sources: [crates/ai-memory-consolidate/src/auto_improve.rs:1-18](), [crates/ai-memory-store/src/auto_improve.rs:1-21](), [docs/auto-improvement-loop.md:1-10]()

---

## Phase 1: Review, Budgets & Projection

The review process begins by projecting session observations into a structured prompt using deterministic token and character constraints [crates/ai-memory-consolidate/src/auto_improve.rs:28-95]().

### Budget and Truncation Constants
- **Input Tokens**: Bounded by `DEFAULT_AUTO_IMPROVE_MAX_INPUT_TOKENS` (24,000 tokens) [crates/ai-memory-consolidate/src/auto_improve.rs:98-99]().
- **Observation Body Cap**: Individual observations are truncated via `MAX_OBSERVATION_BODY_CHARS` (1,500 characters) to prevent long tool outputs from exhausting context [crates/ai-memory-consolidate/src/auto_improve.rs:77-82]().
- **Patchable Context Pages**: Up to `DEFAULT_AUTO_IMPROVE_MAX_PATCHABLE_PAGES` (8 pages) from folders like `_rules/` and `procedures/` are provided as patch targets (`DEFAULT_AUTO_IMPROVE_PATCHABLE_PAGE_PREFIXES`) [crates/ai-memory-consolidate/src/auto_improve.rs:37-52]().

### Review Execution
The function `run_auto_improve_review` communicates with the configured model via `complete_structured_with_operation_id` [crates/ai-memory-consolidate/src/auto_improve.rs:15-18](). It evaluates confidence floors (`DEFAULT_AUTO_IMPROVE_MIN_CONFIDENCE = 0.75`) and minimum observation requirements (`DEFAULT_AUTO_IMPROVE_MIN_OBSERVATIONS = 8`) before generating proposals [crates/ai-memory-consolidate/src/auto_improve.rs:92-95]().

Sources: [crates/ai-memory-consolidate/src/auto_improve.rs:15-95](), [crates/ai-memory-consolidate/src/projection.rs:1-35]()

---

## Phase 2: Staging, Persistence & Audit Trail

Validated proposals are committed to SQLite through `stage_auto_improve_run_for_owner` in `ai-memory-store` [crates/ai-memory-store/src/auto_improve.rs:1-21]().

### Database Schema
The subsystem relies on dedicated SQLite tables managed under transactions:
- `auto_improve_runs`: Records review run metadata, provider/model identifiers, summaries, and warnings [crates/ai-memory-store/src/auto_improve.rs:7-8]().
- `auto_improve_proposals`: Holds staged page edits (`AutoImproveProposalOperation::Create` or `Update`), targeting paths, confidence scores, rationales, and base snapshots (`*_at_stage`) [crates/ai-memory-store/src/auto_improve.rs:9-12]().
- `auto_improve_proposal_events`: Append-only status tracking (`pending`, `approved`, `rejected`, `conflict`, `failed`) [crates/ai-memory-store/src/auto_improve.rs:13-17]().
- `auto_improve_rejections`: Stores normalized rejection fingerprints to prevent duplicate failed proposals [crates/ai-memory-store/src/auto_improve.rs:15-17]().

### Collision and Conflict Semantics
When a run attempts to stage a proposal targeting a path that already has a pending proposal from an *earlier* run, the store skips the duplicate entry and records it in a `skipped` vector, allowing non-colliding proposals in the same run to succeed [crates/ai-memory-store/src/auto_improve.rs:1-35](). However, duplicate targets *within the same run* will fail the entire batch wholesale [crates/ai-memory-store/src/auto_improve.rs:1-35]().

**Figure 2: Proposal Lifecycle States and Code Execution Paths**
```mermaid
stateDiagram-v2
    direction LR
    [*] --> Pending : "stage_auto_improve_run_for_owner()"
    Pending --> Approved : "approve_auto_improve_proposal()"
    Pending --> Rejected : "reject_auto_improve_proposal()"
    Approved --> Applied : "wiki.upsert_page()"
    Approved --> Failed : "Write_Error"
    Pending --> Conflict : "Target_Page_Changed"
```
Sources: [crates/ai-memory-store/src/auto_improve.rs:40-54](), [docs/auto-improvement-loop.md:1-45]()

---

## External Evaluation Gate

For critical sections like `_rules/` and `procedures/`, an optional external evaluation gate (`AutoImproveEvalConfig`) can be activated [crates/ai-memory-consolidate/src/auto_improve.rs:115-136]().

When `enabled` is true, a designated executable command or the built-in `structure` checker runs against the proposal [crates/ai-memory-consolidate/src/auto_improve.rs:115-136](). The proposal is only accepted if the scorer returns a score delta exceeding `min_delta` within `timeout_secs` [crates/ai-memory-consolidate/src/auto_improve.rs:115-136](), [docs/auto-improve-eval-gates.md:1-50]().

Sources: [crates/ai-memory-consolidate/src/auto_improve.rs:115-136](), [docs/auto-improve-eval-gates.md:1-50]()

---

## Background Scheduler & Runner

The server-side background loop (`run_auto_improve_scheduler_tick`) coordinates periodic evaluation across all active project scopes [crates/ai-memory-consolidate/src/auto_improve_schedule.rs:146-160]().

### Scheduler Workflow
1. **Watermark Seeding**: At startup, `initialize_auto_improve_scheduler_scopes` ensures every scope has an initialized state row in `auto_improve_scheduler_state`, preventing historical sessions from triggering auto-reviews on upgrade [crates/ai-memory-consolidate/src/auto_improve_schedule.rs:59-87]().
2. **Session Claiming**: Completed sessions are claimed at-most-once using per-session database locks [crates/ai-memory-store/src/auto_improve.rs:18-20]().
3. **Approval Settings**: Bounded by `ScheduledAutoImproveSettings`, proposals are either auto-approved via `AUTO_IMPROVE_AUTO_APPROVE_AGENT` (`require_approval = false`) or left pending for manual operator review (`require_approval = true`) [crates/ai-memory-consolidate/src/auto_improve_schedule.rs:36-57]().

Sources: [crates/ai-memory-consolidate/src/auto_improve_schedule.rs:1-160](), [crates/ai-memory-store/src/auto_improve.rs:18-20]()

---

## Cross-Session Experience Pass

Extending the per-session auto-improvement loop, the cross-session experience pass (`run_experience_review`) reads recent session summaries side by side to extract higher-level workflow patterns, repeating preferences, and cross-session contradictions [crates/ai-memory-consolidate/src/experience.rs:1-77](). It reuses the exact same proposal staging, confidence floor, eval gate, and audit trail machinery as the per-session loop [crates/ai-memory-consolidate/src/experience.rs:1-16]().

Sources: [crates/ai-memory-consolidate/src/experience.rs:1-77]()

---

# Page: CLI Reference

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

# Page: Agent Integration Commands

# Agent Integration Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/ai-memory-cli/src/cli.rs](crates/ai-memory-cli/src/cli.rs)
- [crates/ai-memory-cli/src/commands/install_hooks.rs](crates/ai-memory-cli/src/commands/install_hooks.rs)
- [crates/ai-memory-cli/src/commands/install_instructions.rs](crates/ai-memory-cli/src/commands/install_instructions.rs)
- [crates/ai-memory-cli/src/commands/install_mcp.rs](crates/ai-memory-cli/src/commands/install_mcp.rs)
- [crates/ai-memory-cli/src/commands/install_skills.rs](crates/ai-memory-cli/src/commands/install_skills.rs)
- [crates/ai-memory-cli/src/commands/setup_agent.rs](crates/ai-memory-cli/src/commands/setup_agent.rs)
- [crates/ai-memory-cli/src/commands/uninstall.rs](crates/ai-memory-cli/src/commands/uninstall.rs)
- [crates/ai-memory-cli/tests/suite/routing_instructions.rs](crates/ai-memory-cli/tests/suite/routing_instructions.rs)
- [crates/ai-memory-core/src/routing_skills.rs](crates/ai-memory-core/src/routing_skills.rs)
- [crates/ai-memory-core/src/routing_skills/ai-memory-durable-pages/SKILL.md](crates/ai-memory-core/src/routing_skills/ai-memory-durable-pages/SKILL.md)
- [crates/ai-memory-core/src/routing_skills/ai-memory-handoff/SKILL.md](crates/ai-memory-core/src/routing_skills/ai-memory-handoff/SKILL.md)
- [crates/ai-memory-core/src/routing_skills/ai-memory-learning-maintenance/SKILL.md](crates/ai-memory-core/src/routing_skills/ai-memory-learning-maintenance/SKILL.md)
- [crates/ai-memory-core/src/routing_skills/ai-memory-retrieval/SKILL.md](crates/ai-memory-core/src/routing_skills/ai-memory-retrieval/SKILL.md)
- [crates/ai-memory-core/src/routing_skills/grok-handoff-rule.md](crates/ai-memory-core/src/routing_skills/grok-handoff-rule.md)
- [docs/install.md](docs/install.md)
- [docs/mcp-install.md](docs/mcp-install.md)
- [docs/support-matrix.md](docs/support-matrix.md)
- [plugins/claude-code/skills/ai-memory-retrieval/SKILL.md](plugins/claude-code/skills/ai-memory-retrieval/SKILL.md)
- [plugins/codex/skills/ai-memory-retrieval/SKILL.md](plugins/codex/skills/ai-memory-retrieval/SKILL.md)

</details>



This section details the CLI commands used to integrate `ai-memory` with various AI coding agents (`install-hooks`, `install-mcp`, `setup-agent`, `install-instructions`, `install-skills`, and `uninstall`). These commands manage agent lifecycle event capture, Model Context Protocol (MCP) server registration, proactive rule injection, Agent Skill assets, and symmetric cleanup.

---

## Atomic Configuration Merging & Safety

The integration suite follows a dry-run philosophy by default. Commands like `install-hooks` and `install-mcp` print configuration snippets to `stdout`. Users can opt into automatic configuration merging using the `--apply` flag, which relies on an idempotent atomic write mechanism [crates/ai-memory-cli/src/commands/install_hooks.rs:12-15]().

All `--apply` operations route through `apply_atomic` (and related helpers in `crates/ai-memory-cli/src/commands/apply_shared.rs`) [crates/ai-memory-cli/src/commands/install_hooks.rs:26-28](). The pipeline ensures system stability via:
1. **Idempotency Verification**: Comparing proposed changes against existing file contents. If identical, it returns `ApplyOutcome::NoOp` without modifying the filesystem.
2. **Safety Backups**: Generating a timestamped backup file (`.bak-<unix-ts>`) before applying any mutation to an existing configuration.
3. **Atomic Replacement**: Writing to a temporary sibling file, performing an explicit `fsync`, and renaming it over the destination path to prevent partial writes.

**Diagram: Atomic Configuration Merging Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI_ARGS["InstallHooksArgs"]
        APPLY_FLAG["ApplyFlag"]
    end

    subgraph "CodeEntitySpace"
        FN_APPLY["apply_atomic(Path,Fn)"]
        MUT_JSON["mutate_json(Value,Fn)"]
        MUT_TOML["mutate_toml(Table,Fn)"]
        OUTCOME["ApplyOutcome"]
    end

    CLI_ARGS --> FN_APPLY
    APPLY_FLAG --> FN_APPLY
    FN_APPLY --> MUT_JSON
    FN_APPLY --> MUT_TOML
    FN_APPLY --> OUTCOME
    OUTCOME -- "NoOp" --> NO_DISK["NoDiskMutation"]
    OUTCOME -- "Updated" --> BACKUP["WriteBackupAndSync"]
```
Sources: [crates/ai-memory-cli/src/commands/apply_shared.rs:24-131](), [crates/ai-memory-cli/src/cli.rs:1-50]()

Sources: [crates/ai-memory-cli/src/commands/apply_shared.rs:5-131]()

---

## Hook Installation (`install-hooks` & `setup-agent`)

The `install-hooks` command binds `ai-memory` to agent lifecycle events such as `SessionStart`, `PostToolUse`, and `UserPromptSubmit` [crates/ai-memory-cli/src/commands/install_hooks.rs:1-16]().

### Hook Profiles and Configuration Shapes
Different agents require distinct JSON or TOML hook structures. The codebase abstracts this via `HookConfigShape` variants [crates/ai-memory-cli/src/commands/uninstall.rs:59-65]():
- **`HookConfigShape::NestedHooksKey`**: Used by Claude Code, Codex, Cursor, Gemini CLI, and Command Code, where hooks reside under a nested `hooks` object [crates/ai-memory-cli/src/commands/uninstall.rs:61-62]().
- **`HookConfigShape::FlatHookFile`**: Used by Devin (`hooks.v1.json`), where the file root directly maps lifecycle events to command arrays [crates/ai-memory-cli/src/commands/uninstall.rs:63-64]().

Event tables and profiles (e.g., `ANTIGRAVITY_LIFECYCLE_EVENTS`, `CODEX_PROFILE`, `COPILOT_CLI_PROFILE`, `CURSOR_PROFILE`, `GEMINI_PROFILE`) define the exact trigger arrays supported per harness [crates/ai-memory-cli/src/commands/install_hooks.rs:33-43]().

### `setup-agent` (Docker Workflow)
For containerized deployments, `setup-agent` extracts vendored shell scripts from the image to a target host directory and generates configuration snippets mapping absolute host paths [crates/ai-memory-cli/src/commands/setup_agent.rs:1-33](). For harnesses like `Zero`, `Zcode`, `Hermes`, `Droid`, and `Muse`, hooks execute the native `ai-memory hook` command directly without intermediate shell scripts [crates/ai-memory-cli/src/commands/setup_agent.rs:103-128]().

Sources: [crates/ai-memory-cli/src/commands/install_hooks.rs:1-45](), [crates/ai-memory-cli/src/commands/setup_agent.rs:1-128](), [crates/ai-memory-cli/src/commands/uninstall.rs:59-65]()

---

## MCP Server Registration (`install-mcp`)

The `install-mcp` command generates tool provider configuration entries for supported clients [crates/ai-memory-cli/src/commands/install_mcp.rs:1-12](). 

Key architectural details include:
- **Token Protection**: Credentials managed via `[auth].bearer_token_file` are intentionally kept out of agent configuration files to prevent token leakage [crates/ai-memory-cli/src/commands/install_mcp.rs:109-114](). Session-aware or bridge-based entries delegate authentication to runtime files or environment variables like `AI_MEMORY_AUTH_TOKEN`.
- **Bridge Integration**: Clients lacking remote HTTP MCP support in native configs (such as Claude Desktop or Muse Code) utilize the `ai-memory mcp-bridge` stdio shim [crates/ai-memory-cli/src/commands/install_mcp.rs:144-154]().
- **Schema Flavors**: Supports multiple location strategies, including root `mcpServers`, root `servers` (VS Code), and top-level `context_servers` (Zed) [crates/ai-memory-cli/src/commands/install_mcp.rs:41-60]().

Sources: [crates/ai-memory-cli/src/commands/install_mcp.rs:1-158]()

---

## Routing Snippets and Agent Skills (`install-instructions` & `install-skills`)

Proactive agent behaviors are enforced via lightweight instructions and versioned Agent Skill assets.

- **Routing Snippet**: Maintained via `ai_memory_core::routing_snippet`, enclosed by `MARKER_START` (`<!-- ai-memory:start -->`) and `MARKER_END` (`<!-- ai-memory:end -->`) [crates/ai-memory-core/src/routing_snippet.rs:19-25](). This block instructs models on project scoping, retrieval best practices, and cross-project messaging [crates/ai-memory-core/src/routing_snippet.rs:29-127]().
- **Managed Skills**: Defined under `ai_memory_core::routing_skills` via the `MANAGED_SKILLS` array (`ai-memory-retrieval`, `ai-memory-handoff`, `ai-memory-messaging`, etc.) [crates/ai-memory-core/src/routing_skills.rs:72-109](). Each skill carries a `MANAGED_MARKER` tag and a dedicated `SKILL.md` asset [crates/ai-memory-core/src/routing_skills.rs:8-68]().

The `install-instructions` subcommand automatically resolves target rules files (`CLAUDE.md` or `AGENTS.md`) based on existing repository conventions [crates/ai-memory-cli/src/commands/install_instructions.rs:126-168]().

**Diagram: Routing Snippet and Skill Asset Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AGENT_RULES["AgentRulesFile(CLAUDE.md/AGENTS.md)"]
        PROACTIVE_QUERY["ProactiveMemoryQuery"]
        TOOL_ROUTING["ToolRoutingGuidance"]
    end

    subgraph "CodeEntitySpace"
        CLI_INSTALL_INSTR["install_instructions"]
        CLI_INSTALL_SKILLS["install_skills"]
        ROUTING_SNIPPET_BODY["compact_block/full_block"]
        MARKER_START["MARKER_START"]
        MARKER_END["MARKER_END"]
        MANAGED_SKILLS_ARRAY["MANAGED_SKILLS"]
        SKILL_MD_ASSET["SKILL.md Asset"]
    end

    CLI_INSTALL_INSTR --> ROUTING_SNIPPET_BODY
    ROUTING_SNIPPET_BODY -- "Wrapped by" --> MARKER_START
    ROUTING_SNIPPET_BODY -- "Wrapped by" --> MARKER_END
    MARKER_START & MARKER_END --> AGENT_RULES
    AGENT_RULES -- "Guides" --> PROACTIVE_QUERY

    CLI_INSTALL_SKILLS --> MANAGED_SKILLS_ARRAY
    MANAGED_SKILLS_ARRAY -- "Deploys" --> SKILL_MD_ASSET
    SKILL_MD_ASSET --> TOOL_ROUTING
    TOOL_ROUTING -- "Informs" --> PROACTIVE_QUERY
```
Sources: [crates/ai-memory-cli/src/commands/install_instructions.rs:59-64](), [crates/ai-memory-cli/src/commands/install_instructions.rs:126-168](), [crates/ai-memory-core/src/routing_snippet.rs:19-127](), [crates/ai-memory-core/src/routing_skills.rs:72-109]()

Sources: [crates/ai-memory-cli/src/commands/install_instructions.rs:1-168](), [crates/ai-memory-core/src/routing_skills.rs:1-109]()

---

## Plugin Generation (OpenClaw, OpenCode, OMP, Pi)

For harnesses supporting native plugins or extensions, `ai-memory` generates the required packaging assets:
1. **OpenClaw**: Generates an NPM package bundle containing `package.json`, plugin manifests, and entrypoint bindings [crates/ai-memory-cli/src/commands/uninstall.rs:70-76]().
2. **OpenCode / OMP / Pi**: Generates extension TypeScript files and configuration links to handle transcript capture and HTTP MCP bridging [crates/ai-memory-cli/src/commands/setup_agent.rs:90-100]().

Sources: [crates/ai-memory-cli/src/commands/setup_agent.rs:90-100](), [crates/ai-memory-cli/src/commands/uninstall.rs:69-81]()

---

## Symmetric Removal (`uninstall`)

The `uninstall` command provides a clean inverse to the installation commands, detecting `ai-memory` wiring across agent configurations and removing only managed blocks without disturbing third-party entries [crates/ai-memory-cli/src/commands/uninstall.rs:1-6]().

### Data Flow for Removal
The command constructs a vector of `PlannedChange` operations by scanning configuration paths and evaluating ownership markers (`generated_file_is_ours`) [crates/ai-memory-cli/src/commands/uninstall.rs:104-177](). It processes changes using `RewriteOp` variants for JSON/TOML structural updates and `DeleteKind` variants for generated plugin and skill files [crates/ai-memory-cli/src/commands/uninstall.rs:36-82]().

**Diagram: Uninstall and Cleanup Execution Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI_UNINSTALL["ai-memory uninstall --purge-data"]
    end

    subgraph "CodeEntitySpace"
        UNINSTALL_ARGS["UninstallArgs"]
        BUILD_PLAN["build_plan(UninstallArgs)"]
        PLANNED_CHANGE["PlannedChange"]
        REWRITE_OP["RewriteOp"]
        DELETE_KIND["DeleteKind"]
        IS_OURS["generated_file_is_ours(Path,DeleteKind)"]
    end

    CLI_UNINSTALL --> UNINSTALL_ARGS
    UNINSTALL_ARGS --> BUILD_PLAN
    BUILD_PLAN --> PLANNED_CHANGE
    PLANNED_CHANGE --> REWRITE_OP
    PLANNED_CHANGE --> DELETE_KIND
    DELETE_KIND --> IS_OURS
    IS_OURS -- "Verified" --> EXEC_DELETE["ExecuteFileDelete"]
```
Sources: [crates/ai-memory-cli/src/commands/uninstall.rs:9-177]()

Sources: [crates/ai-memory-cli/src/commands/uninstall.rs:1-177]()

---

# Page: Data Management Commands

# Data Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/src/commands/backup.rs](crates/ai-memory-cli/src/commands/backup.rs)
- [crates/ai-memory-cli/src/commands/backup_agents.rs](crates/ai-memory-cli/src/commands/backup_agents.rs)
- [crates/ai-memory-cli/src/commands/doctor/hermes.rs](crates/ai-memory-cli/src/commands/doctor/hermes.rs)
- [crates/ai-memory-cli/src/commands/doctor/presentation.rs](crates/ai-memory-cli/src/commands/doctor/presentation.rs)
- [crates/ai-memory-cli/src/commands/embed.rs](crates/ai-memory-cli/src/commands/embed.rs)
- [crates/ai-memory-cli/src/commands/finalize_session.rs](crates/ai-memory-cli/src/commands/finalize_session.rs)
- [crates/ai-memory-cli/src/commands/forget_sweep.rs](crates/ai-memory-cli/src/commands/forget_sweep.rs)
- [crates/ai-memory-cli/src/commands/grant.rs](crates/ai-memory-cli/src/commands/grant.rs)
- [crates/ai-memory-cli/src/commands/lint.rs](crates/ai-memory-cli/src/commands/lint.rs)
- [crates/ai-memory-cli/src/commands/message.rs](crates/ai-memory-cli/src/commands/message.rs)
- [crates/ai-memory-cli/src/commands/move_project.rs](crates/ai-memory-cli/src/commands/move_project.rs)
- [crates/ai-memory-cli/src/commands/path_util.rs](crates/ai-memory-cli/src/commands/path_util.rs)
- [crates/ai-memory-cli/src/commands/project.rs](crates/ai-memory-cli/src/commands/project.rs)
- [crates/ai-memory-cli/src/commands/project_init.rs](crates/ai-memory-cli/src/commands/project_init.rs)
- [crates/ai-memory-cli/src/commands/purge_project.rs](crates/ai-memory-cli/src/commands/purge_project.rs)
- [crates/ai-memory-cli/src/commands/purge_session.rs](crates/ai-memory-cli/src/commands/purge_session.rs)
- [crates/ai-memory-cli/src/commands/rename_project.rs](crates/ai-memory-cli/src/commands/rename_project.rs)
- [crates/ai-memory-cli/src/commands/restore.rs](crates/ai-memory-cli/src/commands/restore.rs)
- [crates/ai-memory-cli/src/commands/restore_agents.rs](crates/ai-memory-cli/src/commands/restore_agents.rs)
- [crates/ai-memory-cli/src/commands/restore_page.rs](crates/ai-memory-cli/src/commands/restore_page.rs)
- [crates/ai-memory-cli/src/commands/write_page.rs](crates/ai-memory-cli/src/commands/write_page.rs)
- [crates/ai-memory-cli/tests/suite/backup_agents.rs](crates/ai-memory-cli/tests/suite/backup_agents.rs)
- [docs/design-backup-agent-assets.md](docs/design-backup-agent-assets.md)

</details>



The `ai-memory` binary acts as a thin-client command dispatcher for managing the wiki and underlying SQLite store [crates/ai-memory-cli/src/commands/serve.rs:1-5](). While some commands operate directly on the local filesystem (such as `restore` and `reindex`), most state-touching commands communicate with a running `ai-memory serve` instance via the **Admin HTTP API** [crates/ai-memory-mcp/src/admin.rs:1-20]().

## Command Architecture and Data Flow

Data management commands follow a consistent architectural pattern: the CLI resolves configuration and project identity, then dispatches an authenticated JSON request to the server process [crates/ai-memory-cli/src/http_client.rs:1-11](). The server, hosting the `WriterHandle` [crates/ai-memory-mcp/tests/suite/admin_move.rs:47-47]() and `Wiki` [crates/ai-memory-mcp/tests/suite/admin_move.rs:48-48]() actors, executes the requested mutation safely.

### CLI to Server Interaction

Every state-touching subcommand utilizes `ServerEndpoint` to resolve the target origin URL, base-path prefix, and bearer authentication credentials [crates/ai-memory-cli/src/http_client.rs:93-139]().

**Figure 1: CLI Thin-Client Data Flow to Server Subsystems**
```mermaid
graph TD
    subgraph "CLI Space (ai-memory-cli)"
        A["CliCommandWritePage [crates/ai-memory-cli/src/commands/write_page.rs:49-55]"] --> B["ServerEndpoint::from_config_resolving_auth [crates/ai-memory-cli/src/http_client.rs:125-132]"]
        B --> C["post_json [crates/ai-memory-cli/src/http_client.rs:1-11]"]
    end

    subgraph "Server Space (ai-memory-mcp)"
        C -- "HTTP POST /admin/write-page" --> D["admin_router [crates/ai-memory-mcp/src/admin.rs:1-20]"]
        D --> E["handle_write_page [crates/ai-memory-mcp/src/admin.rs:52-65]"]
        E --> F["WriterHandle [crates/ai-memory-mcp/tests/suite/admin_move.rs:47]"]
        E --> G["Wiki [crates/ai-memory-mcp/tests/suite/admin_move.rs:48]"]
    end

    subgraph "Storage Space"
        F --> H["SqliteStore [crates/ai-memory-store/src/lib.rs:1-30]"]
        G --> I["MarkdownFilesystem [crates/ai-memory-wiki/src/lib.rs:1-30]"]
    end
```
Sources: [crates/ai-memory-cli/src/http_client.rs:58-69](), [crates/ai-memory-cli/src/http_client.rs:89-103](), [crates/ai-memory-cli/src/commands/write_page.rs:49-72](), [crates/ai-memory-mcp/src/admin.rs:133-148](), [crates/ai-memory-mcp/tests/suite/admin_move.rs:47-48]()

---

## Core Management Commands

The CLI exposes a robust suite of commands for querying, mutating, maintaining, and inspecting memory state.

| Command | Subcommand Module | Target Endpoint / Mechanism | Description |
| :--- | :--- | :--- | :--- |
| **`write-page`** | `commands::write_page` | `POST /admin/write-page` [crates/ai-memory-cli/src/commands/write_page.rs:73-91]() | Creates or updates a wiki page with frontmatter framing and tier parsing [crates/ai-memory-cli/src/commands/write_page.rs:1-5](). |
| **`read-page`** | `commands::read_page` | `GET /admin/read-page` | Retrieves the raw markdown body and frontmatter metadata for a given page path. |
| **`search`** | `commands::search` | `GET /admin/search` [crates/ai-memory-cli/src/commands/search.rs:3-4]() | Executes hybrid FTS5 and semantic queries returning ranked snippets [crates/ai-memory-cli/src/commands/search.rs:14-20](). |
| **`commit`** | `commands::commit` | `POST /admin/commit` [crates/ai-memory-mcp/src/admin.rs:13-13]() | Stages and commits all pending filesystem changes to the internal git repository. |
| **`status`** | `commands::status` | `GET /admin/status` [crates/ai-memory-cli/src/commands/status.rs:189-195]() | Reports runtime configuration, ingestion counters, and persistent SQLite counts. |
| **`pending-writes`** | `commands::pending_writes` | `GET /admin/pending-writes` | Audits staged auto-improvement proposals awaiting review or projection. |
| **`embed`** | `commands::embed` | `POST /admin/embed` [crates/ai-memory-cli/src/commands/embed.rs:68-81]() | Triggers vector embedding backfill across wiki pages with optional `--force` reembedding [crates/ai-memory-cli/src/commands/embed.rs:32-34](). |
| **`forget-sweep`** | `commands::forget_sweep` | `POST /admin/forget-sweep` [crates/ai-memory-cli/src/commands/forget_sweep.rs:30-39]() | Executes the retention sweep, applying decay formulas across memory tiers [crates/ai-memory-cli/src/commands/forget_sweep.rs:1-2](). |
| **`lint`** | `commands::lint` | `POST /admin/lint` [crates/ai-memory-cli/src/commands/lint.rs:25-38]() | Runs LLM-driven contradiction and inconsistency checks across project wiki pages [crates/ai-memory-cli/src/commands/lint.rs:1-2](). |
| **`curator`** | `commands::curator` | `POST /admin/curator` | Invokes the autonomous curation loop to synthesize episodic observations into semantic insights. |
| **`reindex`** | `commands::reindex` | Direct Store / Wiki API [crates/ai-memory-cli/src/commands/reindex.rs:41-68]() | Rebuilds the derived SQLite index from self-describing `_meta.md` manifests on disk [crates/ai-memory-cli/src/commands/reindex.rs:1-7](). |

Sources: [crates/ai-memory-cli/src/commands/write_page.rs:1-91](), [crates/ai-memory-cli/src/commands/search.rs:3-20](), [crates/ai-memory-cli/src/commands/status.rs:189-195](), [crates/ai-memory-cli/src/commands/embed.rs:32-81](), [crates/ai-memory-cli/src/commands/forget_sweep.rs:26-41](), [crates/ai-memory-cli/src/commands/lint.rs:24-41](), [crates/ai-memory-cli/src/commands/reindex.rs:35-89]()

---

## Project Lifecycle & Administrative Commands

Administrative subcommands govern project scopes, restructuring, cross-project messaging, and access grants.

| Command | Subcommand Module | Target Endpoint / Mechanism | Description |
| :--- | :--- | :--- | :--- |
| **`purge-project`** | `commands::purge_project` | `POST /admin/purge-project` [crates/ai-memory-cli/src/commands/purge_project.rs:11-38]() | Deletes a project and its associated pages/sessions from SQLite and disk, with dry-run preview support [crates/ai-memory-cli/src/commands/purge_project.rs:1-2](). |
| **`purge-session`** | `commands::purge_session` | `POST /admin/purge-session` [crates/ai-memory-cli/src/commands/purge_session.rs:11-29]() | Erases a specific session and its cascaded observations, handoffs, and auto-improve runs [crates/ai-memory-cli/src/commands/purge_session.rs:1-2](). |
| **`move-project`** | `commands::move_project` | `POST /admin/move-project` [crates/ai-memory-cli/src/commands/move_project.rs:10-28]() | Migrates a project between workspaces (lossless true-move or copy+purge merge) [crates/ai-memory-cli/src/commands/move_project.rs:1-2](). |
| **`rename-project`** | `commands::rename_project` | `POST /admin/rename-project` | Renames an existing project within its active workspace. |
| **`message`** | `commands::message` | `POST /admin/messages/send`, `GET /admin/messages` | Manages directed, claim-once notes between project mailboxes (inbox/outbox) [crates/ai-memory-cli/src/commands/message.rs:1-12](). |
| **`grant` / `revoke`** | `commands::grant` | `/admin/users/{username}/grant` | Manages per-project user permissions and role levels under root administration [crates/ai-memory-cli/src/commands/grant.rs:1-8](). |

Sources: [crates/ai-memory-cli/src/commands/purge_project.rs:1-38](), [crates/ai-memory-cli/src/commands/purge_session.rs:1-29](), [crates/ai-memory-cli/src/commands/move_project.rs:1-28](), [crates/ai-memory-cli/src/commands/message.rs:1-12](), [crates/ai-memory-cli/src/commands/grant.rs:1-8]()

---

## Backup, Restore, and Agent Asset Snapshots

Data integrity operations operate under strict safety checks and process guards.

| Command | Mechanism | Atomicity and Safety Guards |
| :--- | :--- | :--- |
| **`backup`** | `POST /admin/backup` | Utilizes SQLite's Online Backup API; ensures the live database writer is never raced [crates/ai-memory-cli/src/commands/backup.rs:4-5](). |
| **`restore`** | Local CLI operation | Lifecycle operation requiring the server to be completely stopped to prevent WAL corruption [crates/ai-memory-cli/src/commands/restore.rs:10-15](). Enforces process guards [crates/ai-memory-cli/src/commands/restore.rs:84-87]() and staged archive validation [crates/ai-memory-cli/src/commands/restore.rs:121-125](). |
| **`backup-agents`** | `commands::backup_agents` | Snapshots AI agent configurations, skills, and plugins into a portable archive with restricted permissions (`0600`) [crates/ai-memory-cli/src/commands/backup_agents.rs:1-5](). |
| **`restore-agents`** | `commands::restore_agents` | Unpacks agent assets into host configuration directories with dry-run support [crates/ai-memory-cli/tests/suite/backup_agents.rs:1-5](). |

**Figure 2: Natural Language to Code Entity Space: Restore Lifecycle & Process Guard Protection**
```mermaid
graph LR
    subgraph "Code Entity Space: restore.rs"
        SP["sibling_processes [crates/ai-memory-cli/src/commands/restore.rs:84-87]"] --> BM["busy_message [crates/ai-memory-cli/src/commands/restore.rs:86-86]"]
        SS["stage_then_swap [crates/ai-memory-cli/src/commands/restore.rs:165-174]"] --> DB["Store::open [crates/ai-memory-restore/src/lib.rs]"]
        SS --> RN["std::fs::rename [crates/ai-memory-cli/src/commands/restore.rs]"]
    end

    subgraph "Natural Language Space"
        SP -- "Refuses if running" --> L1["Prevent WAL Corruption"]
        SS -- "Validates snapshot" --> L2["Transactional Staging"]
        RN -- "Swaps atomically" --> L3["Zero-Downtime Swap"]
    end
```
Sources: [crates/ai-memory-cli/src/commands/restore.rs:10-87](), [crates/ai-memory-cli/tests/suite/backup_agents.rs:1-5](), [crates/ai-memory-cli/src/commands/backup_agents.rs:1-5]()

---

## Session Management

The `finalize-session` command allows manual synthesis of `SessionEnd` lifecycle events for agent harnesses that failed to report them [crates/ai-memory-cli/src/commands/finalize_session.rs:1-2](). 

The command fetches open sessions from the server via `GET /admin/open-sessions` [crates/ai-memory-cli/src/commands/finalize_session.rs:77-87]() and posts synthetic batch requests [crates/ai-memory-cli/src/commands/finalize_session.rs:108-118](). It also clears stale session ID pointer files in `<data_dir>/hook-state/` to prevent subsequent sessions from inheriting closed identifiers [crates/ai-memory-cli/src/commands/finalize_session.rs:126-126]().

Sources: [crates/ai-memory-cli/src/commands/finalize_session.rs:58-129]()

---

## Server and Maintenance Scheduler

The `ai-memory serve` command starts the core MCP server along with optional transport listeners and background maintenance workers [crates/ai-memory-cli/src/commands/serve.rs:1-12]().

### Transport Options
1. **Stdio**: Standard input/output transport for local agent integration.
2. **Streamable HTTP**: An HTTP transport mode operating in stateless or streaming configurations to support remote MCP clients.

### Maintenance Scheduler
The background scheduler spawns asynchronous worker tasks that periodically execute maintenance routines:
* **Retention Sweeps**: Automating `forget-sweep` memory decay evaluations. The `DecaySettings` in `config.rs` define parameters like `lambda`, `sigma`, `mu`, `cold_threshold`, and `observation_retention_days` [crates/ai-memory-cli/src/config.rs:89-146]().
* **Linting**: Executing `run_lint` to verify wiki graph consistency [crates/ai-memory-consolidate/src/lib.rs:12]().
* **Embedding Backfill**: Running `run_embedding_backfill` to ensure semantic search vectors remain indexed [crates/ai-memory-consolidate/src/lib.rs:11]().

**Figure 3: Natural Language to Code Entity Space: Server Maintenance Tasks**
```mermaid
graph LR
    subgraph "Code Entity Space: serve.rs & consolidate"
        MS["start_maintenance_scheduler [crates/ai-memory-cli/src/commands/serve.rs]"] --> LS["run_lint [crates/ai-memory-consolidate/src/lib.rs:12]"]
        MS --> RS["run_forget_sweep [crates/ai-memory-consolidate/src/lib.rs:10]"]
        MS --> EB["run_embedding_backfill [crates/ai-memory-consolidate/src/lib.rs:11]"]
    end

    subgraph "Natural Language Space"
        LS -- "Checks" --> C1["Knowledge Consistency"]
        RS -- "Enforces" --> C2["Memory Decay & Tiers"]
        EB -- "Powers" --> C3["Semantic Vector Search"]
    end
```
Sources: [crates/ai-memory-cli/src/commands/serve.rs:1-12](), [crates/ai-memory-consolidate/src/lib.rs:5-13](), [crates/ai-memory-cli/src/config.rs:89-146]()

---

## Utility & Helper Commands

The CLI also implements auxiliary management helpers:
* **`completions`**: Generates shell completion scripts for `bash`, `zsh`, `fish`, `powershell`, and `elvish` without requiring a running server instance [crates/ai-memory-cli/src/commands/completions.rs:1-25]().
* **Path Utilities**: Functions like `create_private_dir` enforce strict permission standards (`0700` on Unix) for sensitive operational files [crates/ai-memory-cli/src/commands/path_util.rs:10-33]().

Sources: [crates/ai-memory-cli/src/commands/completions.rs:1-25](), [crates/ai-memory-cli/src/commands/path_util.rs:1-33]()

---

# Page: Managed Workstreams (ai-memory run)

# Managed Workstreams (ai-memory run)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/src/commands/continue_session.rs](crates/ai-memory-cli/src/commands/continue_session.rs)
- [crates/ai-memory-cli/src/commands/resume.rs](crates/ai-memory-cli/src/commands/resume.rs)
- [crates/ai-memory-cli/src/commands/run.rs](crates/ai-memory-cli/src/commands/run.rs)
- [crates/ai-memory-cli/src/commands/show.rs](crates/ai-memory-cli/src/commands/show.rs)
- [crates/ai-memory-cli/tests/suite/yolo_ai_jail.rs](crates/ai-memory-cli/tests/suite/yolo_ai_jail.rs)
- [crates/ai-memory-core/src/workstream.rs](crates/ai-memory-core/src/workstream.rs)
- [crates/ai-memory-hooks/src/workstream.rs](crates/ai-memory-hooks/src/workstream.rs)
- [crates/ai-memory-store/src/error.rs](crates/ai-memory-store/src/error.rs)
- [crates/ai-memory-store/src/workstream.rs](crates/ai-memory-store/src/workstream.rs)
- [crates/ai-memory-workstream/src/harness.rs](crates/ai-memory-workstream/src/harness.rs)
- [crates/ai-memory-workstream/src/jail.rs](crates/ai-memory-workstream/src/jail.rs)
- [crates/ai-memory-workstream/src/lib.rs](crates/ai-memory-workstream/src/lib.rs)
- [crates/ai-memory-workstream/src/repository.rs](crates/ai-memory-workstream/src/repository.rs)
- [crates/ai-memory-workstream/src/transcript.rs](crates/ai-memory-workstream/src/transcript.rs)
- [docs/cookbook.md](docs/cookbook.md)
- [docs/design-yolo-safety-ai-jail.md](docs/design-yolo-safety-ai-jail.md)
- [docs/managed-harness-contributions.md](docs/managed-harness-contributions.md)
- [docs/managed-workstreams.md](docs/managed-workstreams.md)
- [scripts/managed-workstream-acceptance.sh](scripts/managed-workstream-acceptance.sh)

</details>



Managed Workstreams provide an opt-in launcher mechanism (`ai-memory run`) that enables seamless session continuity across a variety of AI agent harnesses, including Claude Code, Codex, OpenCode, Pi, Crush, Kimi Code, Command Code, Kiro CLI, Grok, Antigravity CLI, and GitHub Copilot CLI [docs/managed-workstreams.md:3-8](). This cross-harness orchestration allows a single logical coding session to move transparently between tools while preserving context, session state, and memory.

Beyond session continuity, the launcher automatically wires `ai-memory` capture hooks and MCP (Model Context Protocol) clients on the first launch per harness version and install location [docs/managed-workstreams.md:26-34](). This removes common friction points where capture fails due to uninstalled hooks [docs/managed-workstreams.md:30-31]().

---

## 1. System Architecture & Autowire Lifecycle

The entry point for managed workstreams is the `ai-memory run` CLI command, which wraps native harness executables [docs/managed-workstreams.md:3-8](). It coordinates repository scoping, automatic hook wiring, lease acquisition, and process launching.

### Autowiring and Launch Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User: 'ai-memory run claude'"]
        ActiveRepo["Active Git Repository"]
    end

    subgraph "Code Entity Space (CLI & Store)"
        RunEntry["ai_memory_cli::commands::run::run_from"]
        Autowire["ai_memory_cli::run_autowire::ensure_wired_with"]
        PrepareReq["ai_memory_core::PrepareManagedRunRequest"]
        StoreOp["ai_memory_store::workstream::PrepareWorkstreamRun"]
        LaunchPlan["ai_memory_workstream::build_launch_plan"]
    end

    UserRequest -->|invokes| RunEntry
    RunEntry -->|inspects workspace| ActiveRepo
    RunEntry -->|checks sentinel & wires| Autowire
    RunEntry -->|submits payload| PrepareReq
    PrepareReq -->|acquires lease| StoreOp
    StoreOp -->|returns context| LaunchPlan
```

When invoked, the launcher executes the following sequence:
1. **Repository and Scope Resolution:** Inspects the current directory to establish the `(workspace_id, project_id, path)` tuple [docs/cookbook.md:14-18]().
2. **Auto-Wire Check:** Checks if the target harness has its hooks and MCP client configured. If absent, it performs a one-time idempotent installation [docs/managed-workstreams.md:26-34]().
3. **Named Profiles & Environment Overrides:** Resolves named launch profiles defined in `config.toml` (e.g., `[run.profiles.work.env]`) to handle multi-account credentials [docs/managed-workstreams.md:50-72]().
4. **Lease Acquisition:** Sends a prepare request to the server to obtain a managed run lease, preventing concurrent race conditions [crates/ai-memory-store/src/workstream.rs:154-177]().
5. **Launch Planning:** Constructs process arguments and environment variables (such as `AI_MEMORY_PREVIOUS_SESSION_HISTORY`) before spawning the child process [docs/managed-workstreams.md:128-135]().

Sources: [docs/managed-workstreams.md:3-72](), [crates/ai-memory-cli/src/commands/run.rs:78-166](), [crates/ai-memory-store/src/workstream.rs:154-177]()

---

## 2. Supported Harnesses & Adapters

The managed workstreams subsystem supports a wide variety of native harnesses via the `ManagedHarness` enum and associated `AgentKind` mappings [crates/ai-memory-workstream/src/harness.rs:126-158]().

| Harness | `ManagedHarness` Variant | Core `AgentKind` | Native Executable | Store Type |
|---|---|---|---|---|
| Claude Code | `ManagedHarness::Claude` | `AgentKind::ClaudeCode` | `claude` | JSONL |
| Codex CLI | `ManagedHarness::Codex` | `AgentKind::Codex` | `codex` | JSONL |
| OpenCode | `ManagedHarness::OpenCode` | `AgentKind::OpenCode` | `opencode` | SQLite |
| OpenCode 2.0 Beta | `ManagedHarness::OpenCode2` | `AgentKind::OpenCode` | `opencode2` | SQLite |
| Pi Agent | `ManagedHarness::Pi` | `AgentKind::Pi` | `pi` | JSONL |
| Crush | `ManagedHarness::Crush` | `AgentKind::Crush` | `crush` | JSONL |
| Oh My Pi (OMP) | `ManagedHarness::Omp` | `AgentKind::Omp` | `omp` | JSONL |
| Kimi Code | `ManagedHarness::Kimi` | `AgentKind::KimiCode` | `kimi` | JSONL (rewritable) |
| Command Code | `ManagedHarness::CommandCode` | `AgentKind::CommandCode` | `command-code` / `cmdc` | JSONL |
| Kiro CLI v2/v3 | `ManagedHarness::Kiro` / `KiroV3` | `AgentKind::KiroCli` | `kiro-cli` | JSONL (rewritable) |
| Grok Build CLI | `ManagedHarness::Grok` | `AgentKind::Grok` | `grok` | JSONL (rewritable) |
| Antigravity CLI | `ManagedHarness::Antigravity` | `AgentKind::AntigravityCli` | `agy` | Protobuf (opaque) |
| GitHub Copilot CLI | `ManagedHarness::Copilot` | `AgentKind::Copilot` | `copilot` | JSONL (rewritable) |

The adapter layer parses user-facing names and manages dialect versioning (such as `OpenCodeDialect::parse_version_output`) to ensure compatibility with upstream CLI changes [crates/ai-memory-workstream/src/harness.rs:21-38, 160-180]().

Sources: [crates/ai-memory-workstream/src/harness.rs:21-180](), [docs/managed-harness-contributions.md:1-8]()

---

## 3. Transcript Normalization & Portable Event Ledger

Native transcript formats differ significantly across agent harnesses. Some store logs in append-only JSONL files, others use SQLite databases, and some employ opaque Protobuf files or rewrite journals in-place (e.g., Kimi, Kiro, Grok, Copilot) [crates/ai-memory-workstream/src/transcript.rs:141-152]().

### Transcript Extraction Pipeline

```mermaid
graph LR
    subgraph "Native Harness Stores"
        SqlStore["SQLite Session Store"]
        JsonlJournal["JSONL Journal File"]
        ProtoHistory["Protobuf History (.agy)"]
    end

    subgraph "Adapter Layer (ai_memory_workstream)"
        ExportFn["export_transcript()"]
        CursorVal["FileCursor with prefix_sha256"]
        Normalizer["Event Normalizer"]
    end

    subgraph "Server Storage"
        EventLedger["NewWorkstreamEvent Portable Ledger"]
    end

    SqlStore --> ExportFn
    JsonlJournal -->|validated via| CursorVal
    JsonlJournal --> ExportFn
    ProtoHistory -->|loss annotation logged| ExportFn
    ExportFn --> Normalizer
    Normalizer --> EventLedger
```

To prevent recursive loops, the ledger attaches the `MANAGED_WORKSTREAM_PACKET_MARKER` to events generated by background handoffs, allowing ingestion pipelines to skip or filter them [crates/ai-memory-core/src/workstream.rs:9-15](), [crates/ai-memory-workstream/src/transcript.rs:10-13]().

Sources: [crates/ai-memory-workstream/src/transcript.rs:48-152](), [crates/ai-memory-core/src/workstream.rs:9-15]()

---

## 4. Session Continuity, Resumption, and Workstream Leases

Managed workstreams support multiple continuation flows:
- **`ai-memory run`**: Resumes the most recent workstream or creates a new `default` workstream in the active checkout [docs/managed-workstreams.md:85-125]().
- **`ai-memory continue`**: Automatically discovers the newest local checkout and resumes its latest active session [crates/ai-memory-cli/src/commands/continue_session.rs:26-66]().
- **`ai-memory resume`**: Provides an interactive terminal UI for selecting and resuming past sessions across checkouts [crates/ai-memory-cli/src/commands/resume.rs:31-145]().

### Workstream Leasing Architecture

To prevent concurrent modifications by competing launcher processes, managed runs acquire a time-bounded lease managed by `ManagedRunAuthority` and `PrepareWorkstreamRun` [crates/ai-memory-store/src/workstream.rs:51-105, 154-177](). Leases are periodically renewed via heartbeat RPC calls and expire automatically if a launcher crashes or loses network connectivity [docs/managed-workstreams.md:46-56]().

Sources: [docs/managed-workstreams.md:46-135](), [crates/ai-memory-store/src/workstream.rs:51-177]()

---

## 5. YOLO & AI-Jail Sandboxing Integration

When launching harnesses in unsupervised modes via `--yolo` or `--true-yolo`, `ai-memory run` displays an interactive warning prompt in TTY environments to prevent accidental execution of destructive commands [docs/design-yolo-safety-ai-jail.md:10-56]().

If the host supports sandboxing and `ai-jail` is available, the launcher can re-execute the harness inside a restricted PID and filesystem namespace [docs/design-yolo-safety-ai-jail.md:57-107](). This isolates the agent's tool subprocesses while preserving necessary environment variables such as `AI_MEMORY_SERVER_URL` and authentication tokens [docs/design-yolo-safety-ai-jail.md:76-125]().

Sources: [docs/design-yolo-safety-ai-jail.md:10-125]()

---

# Page: Native Hook Command & Local Spool

# Native Hook Command & Local Spool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/src/commands/hook.rs](crates/ai-memory-cli/src/commands/hook.rs)
- [crates/ai-memory-cli/src/commands/hook_capture.rs](crates/ai-memory-cli/src/commands/hook_capture.rs)
- [crates/ai-memory-cli/src/commands/hook_spool.rs](crates/ai-memory-cli/src/commands/hook_spool.rs)
- [crates/ai-memory-cli/src/commands/openclaw_plugin.rs](crates/ai-memory-cli/src/commands/openclaw_plugin.rs)
- [crates/ai-memory-cli/src/commands/render_shared.rs](crates/ai-memory-cli/src/commands/render_shared.rs)
- [crates/ai-memory-cli/src/marker.rs](crates/ai-memory-cli/src/marker.rs)
- [crates/ai-memory-cli/tests/suite/backfill_e2e.rs](crates/ai-memory-cli/tests/suite/backfill_e2e.rs)
- [crates/ai-memory-cli/tests/suite/doctor_e2e.rs](crates/ai-memory-cli/tests/suite/doctor_e2e.rs)
- [crates/ai-memory-cli/tests/suite/e2e_support.rs](crates/ai-memory-cli/tests/suite/e2e_support.rs)
- [crates/ai-memory-cli/tests/suite/external_capture.rs](crates/ai-memory-cli/tests/suite/external_capture.rs)
- [crates/ai-memory-cli/tests/suite/external_capture_powershell.rs](crates/ai-memory-cli/tests/suite/external_capture_powershell.rs)
- [crates/ai-memory-cli/tests/suite/external_capture_ts.rs](crates/ai-memory-cli/tests/suite/external_capture_ts.rs)
- [crates/ai-memory-cli/tests/suite/message_e2e.rs](crates/ai-memory-cli/tests/suite/message_e2e.rs)
- [crates/ai-memory-core/src/ids.rs](crates/ai-memory-core/src/ids.rs)
- [crates/ai-memory-core/src/lib.rs](crates/ai-memory-core/src/lib.rs)
- [crates/ai-memory-hooks/src/capture_policy.rs](crates/ai-memory-hooks/src/capture_policy.rs)
- [crates/ai-memory-hooks/src/lib.rs](crates/ai-memory-hooks/src/lib.rs)
- [crates/ai-memory-hooks/src/payload.rs](crates/ai-memory-hooks/src/payload.rs)
- [crates/ai-memory-hooks/src/session_end_equivalence.rs](crates/ai-memory-hooks/src/session_end_equivalence.rs)
- [crates/ai-memory-hooks/src/synth.rs](crates/ai-memory-hooks/src/synth.rs)
- [crates/ai-memory-hooks/tests/fixtures/capture-policy.json](crates/ai-memory-hooks/tests/fixtures/capture-policy.json)
- [crates/ai-memory-mcp/tests/suite/agent_messages_tools.rs](crates/ai-memory-mcp/tests/suite/agent_messages_tools.rs)
- [docs/marker-file.md](docs/marker-file.md)
- [hooks/_lib.sh](hooks/_lib.sh)
- [hooks/lib/ai-memory-hook.ps1](hooks/lib/ai-memory-hook.ps1)
- [tests/hooks/test_lib.sh](tests/hooks/test_lib.sh)

</details>



## Purpose and Scope
The native hook command path (`ai-memory hook`) manages the lifecycle event ingestion pipeline for developer agents (such as Claude Code, Cursor, and Codex). To prevent blocking the agent's critical tool-use hot path on network latency or server downtime, the hook command performs an instant local write (spooling) rather than synchronous HTTP requests. Boundary events trigger incremental, start-pass, or detached background drains.

Sources:
- `crates/ai-memory-cli/src/commands/hook.rs:1-12`
- `crates/ai-memory-cli/src/commands/hook_spool.rs:1-16`

---

## 1. Stdin JSON Ingestion & Capture Disposition

When an agent triggers a lifecycle event, the raw JSON payload is ingested via standard input by `ai-memory hook`. The entry point parses the payload and resolves the current working directory (`cwd`) and session metadata using `canonical_context` [crates/ai-memory-cli/src/commands/hook_capture.rs:160-163]().

Marker discovery walks up the ancestor directories from the resolved `cwd` to locate the nearest `.ai-memory.toml` marker via `find_marker` [crates/ai-memory-cli/src/marker.rs:21-28]() or `find_settings_marker` [crates/ai-memory-cli/src/marker.rs:21-28](). The capture policy is then evaluated through `capture_policy` [crates/ai-memory-cli/src/commands/hook_capture.rs:26-36] to determine whether the event should be processed or dropped based on configured ignore paths.

```mermaid
graph TD
    A["AgentStdin"] --> B["ai_memory_cli::commands::hook::run"]
    B --> C["ai_memory_cli::commands::hook_capture::canonical_context"]
    C --> D["ai_memory_cli::marker::find_marker"]
    D --> E["ai_memory_cli::commands::hook_capture::capture_policy"]
    E -->|Admitted| F["ai_memory_cli::commands::hook_spool::SpoolEntry"]
    E -->|Ignored| G["DropEvent"]

    subgraph "Natural Language Space"
    S1["Agent Hook Event"] --> S2["Workspace Root Discovery"]
    S2 --> S3["Capture Filter Decision"]
    end

    S1 -.-> A
    S2 -.-> D
    S3 -.-> E
```
*Figure 1: Bridging Natural Language Hook Events to Code Entities in Ingestion & Capture.*

Sources:
- `crates/ai-memory-cli/src/commands/hook.rs:1-148`
- `crates/ai-memory-cli/src/commands/hook_capture.rs:26-36`
- `crates/ai-memory-cli/src/commands/hook_capture.rs:160-163`
- `crates/ai-memory-cli/src/marker.rs:21-28`

---

## 2. Local Disk Spool & TTL/Retry Model

Events that pass the capture policy are serialized into a `SpoolEntry` struct containing the target URL, JSON body, creation timestamp, and authentication mode (`AuthMode::Static`, `AuthMode::Oidc`, or `AuthMode::Anonymous`) [crates/ai-memory-cli/src/commands/hook_spool.rs:105-134]().

To prevent unbounded disk growth when a server remains unreachable, the spool enforces strict retention and retry limits:
- **Max Attempts**: Events are dropped after failed delivery passes governed by `MaxAttempts` [crates/ai-memory-cli/src/commands/hook_spool.rs:37-52].
- **Max Age**: Events older than `MAX_AGE_MS` (7 days) are pruned [crates/ai-memory-cli/src/commands/hook_spool.rs:52-54].
- **Spool File Cap**: A maximum of `MAX_SPOOL_FILES` (10,000 in production, 3 in tests) are retained per data directory [crates/ai-memory-cli/src/commands/hook_spool.rs:57-59].

Sources:
- `crates/ai-memory-cli/src/commands/hook_spool.rs:37-52`
- `crates/ai-memory-cli/src/commands/hook_spool.rs:52-54`
- `crates/ai-memory-cli/src/commands/hook_spool.rs:57-59`
- `crates/ai-memory-cli/src/commands/hook_spool.rs:105-134`

---

## 3. Drain Locking & Boundary Execution

Spooled events are flushed to the server during session boundaries. `session-start` performs a short, lock-aware synchronous cleanup pass before fetching briefing context, while `session-end` enqueues the final event and spawns a detached `hook-drain` subprocess [crates/ai-memory-cli/src/commands/hook.rs:3-10].

Drains are protected by exclusive file locking on the spool directory to prevent concurrent background processes from duplicating delivery attempts.

```mermaid
graph TD
    subgraph "Code Entity Space"
    H["ai_memory_cli::commands::hook_spool::SpoolEntry"] --> L["fs2::FileExt::try_lock_exclusive"]
    L -->|Locked| B["ai_memory_cli::commands::hook_spool::post_batch"]
    B -->|Success| C["fs::remove_file"]
    B -->|Failure| D["Increment Attempts / TTL Check"]
    end

    subgraph "Natural Language Space"
    NL1["Local Disk Queue"] --> NL2["Exclusive Drain Lock"]
    NL2 --> NL3["Batch HTTP Post"]
    NL3 --> NL4["Acknowledge & Purge"]
    end

    NL1 -.-> H
    NL2 -.-> L
    NL3 -.-> B
    NL4 -.-> C
```
*Figure 2: Mapping Spool Persistence and Locking to Code Functions.*

Sources:
- `crates/ai-memory-cli/src/commands/hook.rs:3-10`
- `crates/ai-memory-cli/src/commands/hook_spool.rs:23-32`

---

## 4. Incremental and Detached Background Drains

To balance freshness and performance, hook execution employs two draining strategies:
- **Incremental Drains**: Triggered during high-frequency events (`post-tool-use`) when the spool length exceeds `DEFAULT_INCREMENTAL_THRESHOLD` (32 items) [crates/ai-memory-cli/src/commands/hook.rs:60-66, 121-136]. This keeps light sessions fast while catching up busy streams under per-event timeouts [crates/ai-memory-cli/src/commands/hook.rs:81-84].
- **Detached Background Drains**: Triggered on cancellation or termination boundaries (`session-end`, `stop`, `pre-compact`) [crates/ai-memory-cli/src/commands/hook.rs:3-10]. The launcher `spawn_background_drainer` [crates/ai-memory-cli/src/commands/hook.rs:146-148]() detaches the child process with redirected null stdio and a dedicated error log.

Sources:
- `crates/ai-memory-cli/src/commands/hook.rs:3-10`
- `crates/ai-memory-cli/src/commands/hook.rs:60-66`
- `crates/ai-memory-cli/src/commands/hook.rs:81-84`
- `crates/ai-memory-cli/src/commands/hook.rs:121-136`
- `crates/ai-memory-cli/src/commands/hook.rs:146-148`

---

## 5. Briefing Markers & Session Context

Session-start events check for project briefing markers to determine whether compiled project insights should be injected into the agent context [crates/ai-memory-cli/src/commands/hook.rs:36-39](). This is handled by helper functions such as `marker_requests_briefing`, `marker_query_suffix_without_briefing`, and related routing functions [crates/ai-memory-cli/src/commands/hook_capture.rs:36-40].

Additionally, session identifiers are tracked across tool invocations using state handlers.

Sources:
- `crates/ai-memory-cli/src/commands/hook.rs:36-39`
- `crates/ai-memory-cli/src/commands/hook_capture.rs:36-40`

---

# Page: Marketplace Plugins (Claude Code / Codex)

# Marketplace Plugins (Claude Code / Codex)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [crates/ai-memory-cli/src/commands/plugin_origin.rs](crates/ai-memory-cli/src/commands/plugin_origin.rs)
- [crates/ai-memory-cli/src/commands/render_plugins.rs](crates/ai-memory-cli/src/commands/render_plugins.rs)
- [crates/ai-memory-cli/templates/plugin/ai-memory-hook.sh](crates/ai-memory-cli/templates/plugin/ai-memory-hook.sh)
- [crates/ai-memory-cli/templates/plugin/claude-code-README.md](crates/ai-memory-cli/templates/plugin/claude-code-README.md)
- [crates/ai-memory-cli/templates/plugin/codex-README.md](crates/ai-memory-cli/templates/plugin/codex-README.md)
- [crates/ai-memory-cli/tests/suite/plugins.rs](crates/ai-memory-cli/tests/suite/plugins.rs)
- [docs/benchmarks/consolidation-literal-fidelity-2026-10-15.md](docs/benchmarks/consolidation-literal-fidelity-2026-10-15.md)
- [docs/benchmarks/longmemeval-s-3.0.0-release.md](docs/benchmarks/longmemeval-s-3.0.0-release.md)
- [docs/changelog/2.x.md](docs/changelog/2.x.md)
- [docs/design-marketplace-plugins.md](docs/design-marketplace-plugins.md)
- [plugins/claude-code/.claude-plugin/plugin.json](plugins/claude-code/.claude-plugin/plugin.json)
- [plugins/claude-code/README.md](plugins/claude-code/README.md)
- [plugins/claude-code/hooks/hooks.json](plugins/claude-code/hooks/hooks.json)
- [plugins/claude-code/scripts/ai-memory-hook](plugins/claude-code/scripts/ai-memory-hook)
- [plugins/codex/.codex-plugin/plugin.json](plugins/codex/.codex-plugin/plugin.json)
- [plugins/codex/README.md](plugins/codex/README.md)
- [plugins/codex/scripts/ai-memory-hook](plugins/codex/scripts/ai-memory-hook)
- [tests/hooks/test_plugin_launcher.sh](tests/hooks/test_plugin_launcher.sh)

</details>



This page documents the implementation and architecture of the **ai-memory marketplace plugins**, specifically the **Claude Code** and **Codex** plugins supported in version 3.0. These plugins enable the integration of ai-memory's long-term memory and lifecycle event capture features into coding agents by shipping the necessary manifests, lifecycle hook scripts, bundled routing skills, and MCP tool servers—all packaged as thin plugins with no bundled binaries.

---

## Purpose and Scope

The `plugins/` directory and the associated `render_plugins` CLI command are responsible for generating the full plugin manifests, lifecycle hook launchers, bundled skills, and marketplace catalog files for both Claude Code and Codex plugins. These plugins reside inside the ai-memory repository and are versioned and validated as part of each release.

This system ensures:

- Proper manifests (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`) describing the plugin features and options [plugins/claude-code/.claude-plugin/plugin.json:1-40](), [plugins/codex/.codex-plugin/plugin.json:1-13]().
- Lifecycle hook launchers (`scripts/ai-memory-hook`) that forward lifecycle events to the installed **ai-memory** native binary [plugins/claude-code/scripts/ai-memory-hook:1-112]().
- Bundled routing skills providing memory tools and status reporting [crates/ai-memory-cli/src/commands/render_plugins.rs:147-162]().
- Marketplace catalog files pointing to the plugins with correct repository references [crates/ai-memory-cli/src/commands/render_plugins.rs:119-145]().
- Client-side filtering and capture policy enforcement remain fully native and consistent with `install-hooks` [crates/ai-memory-cli/src/commands/plugin_origin.rs:1-20]().
- A thin client footprint with no bundled binary, no build step, and no first-run downloads [docs/design-marketplace-plugins.md:16-27]().
- A CI workflow and drift tests to ensure committed plugin files always reflect source generation [crates/ai-memory-cli/tests/suite/plugins.rs:60-109]().

Sources:
- `plugins/claude-code/.claude-plugin/plugin.json:1-40`
- `plugins/codex/.codex-plugin/plugin.json:1-13`
- `crates/ai-memory-cli/src/commands/render_plugins.rs:19-162`
- `crates/ai-memory-cli/src/commands/plugin_origin.rs:1-20`
- `crates/ai-memory-cli/tests/suite/plugins.rs:60-109`
- `docs/design-marketplace-plugins.md:16-27`

---

## Plugin Architecture and Data Flow

### Overview

The marketplace plugins act as a **thin shim** between agent lifecycle events and the installed **ai-memory** binary. They neither contain ai-memory themselves nor process payloads or manage capture policy directly. Instead, they:

1. Provide **manifests** declaring the plugin identity, description, author, version, and configuration options [plugins/claude-code/.claude-plugin/plugin.json:1-40]().
2. Bundle **routing skills** that add memory-related capabilities to the agent's skill set [crates/ai-memory-cli/src/commands/render_plugins.rs:149-161]().
3. Include a **POSIX shell launcher script** that is invoked on each lifecycle event by the agent [plugins/claude-code/scripts/ai-memory-hook:1-14]().
4. Forward these lifecycle events to the native binary's `ai-memory hook` command, along with environment variables and flags [plugins/claude-code/scripts/ai-memory-hook:87-97]().
5. Rely on the binary to apply capture exclusions, spooling, scope resolution, and delivery to the ai-memory server [crates/ai-memory-cli/src/commands/plugin_origin.rs:4-15]().

Sources:
- `plugins/claude-code/.claude-plugin/plugin.json:1-40`
- `plugins/claude-code/scripts/ai-memory-hook:1-97`
- `crates/ai-memory-cli/src/commands/render_plugins.rs:149-161`
- `crates/ai-memory-cli/src/commands/plugin_origin.rs:4-15`

---

### Data Flow: Lifecycle Event Handling

Title: "Plugin Lifecycle Event Flow"
```mermaid
graph TD
    UserAgent["Agent (Claude Code / Codex)"]
    PluginLauncher["Plugin Hook Launcher<br>(plugins/claude-code/scripts/ai-memory-hook)"]
    NativeBinary["ai-memory Binary<br>(ai_memory_cli::commands::hook)"]
    PluginOriginModule["PluginOrigin Detection<br>(crates/ai-memory-cli/src/commands/plugin_origin.rs)"]
    CapturePolicy["Capture Policy Logic<br>and Spooling"]
    AiMemoryServer["ai-memory Server"]
    Skills["Bundled Routing Skills<br>(ai_memory_core::routing_skills::MANAGED_SKILLS)"]

    UserAgent -->|lifecycle event| PluginLauncher
    PluginLauncher -->|executes hook --event| NativeBinary
    NativeBinary -->|checks AI_MEMORY_HOOK_ORIGIN| PluginOriginModule
    PluginOriginModule -->|applies de-duplication| CapturePolicy
    CapturePolicy -->|stores event| AiMemoryServer
    UserAgent -->|memory tools via MCP| Skills

    classDef component fill:#f9f9f9,stroke:#000,stroke-width:1px
    class UserAgent,PluginLauncher,NativeBinary,PluginOriginModule,CapturePolicy,AiMemoryServer,Skills component
```

- The agent triggers a lifecycle event [plugins/claude-code/scripts/ai-memory-hook:13-14]().
- The plugin’s launcher script intercepts the event and hands it to the native binary for handling [plugins/claude-code/scripts/ai-memory-hook:87-97]().
- The native binary checks origin parameters via `PluginOrigin::from_env` [crates/ai-memory-cli/src/commands/plugin_origin.rs:48-56]().
- Events are checked against duplicate settings hooks, spooled locally, and delivered reliably to the ai-memory server endpoint [crates/ai-memory-cli/src/commands/plugin_origin.rs:68-87]().
- The bundled skills in the plugin provide additional user-invoked memory tools via MCP [crates/ai-memory-cli/src/commands/render_plugins.rs:155-160]().

Sources:
- `plugins/claude-code/scripts/ai-memory-hook:13-97`
- `crates/ai-memory-cli/src/commands/plugin_origin.rs:48-87`
- `crates/ai-memory-cli/src/commands/render_plugins.rs:155-160`

---

## Key Components and Implementation Details

### 1. `render_plugins` Command

- Located at: `crates/ai-memory-cli/src/commands/render_plugins.rs` [crates/ai-memory-cli/src/commands/render_plugins.rs:1-16]().
- Purpose: Generate all plugin files (`.claude-plugin/`, `.codex-plugin/`, `plugins/` subdirs, marketplace catalogs) [crates/ai-memory-cli/src/commands/render_plugins.rs:95-104]().
- Outputs:
  - `.claude-plugin/marketplace.json` [crates/ai-memory-cli/src/commands/render_plugins.rs:97]()
  - `.agents/plugins/marketplace.json` [crates/ai-memory-cli/src/commands/render_plugins.rs:98]()
  - `plugins/claude-code/` [crates/ai-memory-cli/src/commands/render_plugins.rs:101]()
  - `plugins/codex/` [crates/ai-memory-cli/src/commands/render_plugins.rs:102]()
- Uses source data from managed routing skills (`ai_memory_core::routing_skills::MANAGED_SKILLS`) and hardcoded lifecycle event lists [crates/ai-memory-cli/src/commands/render_plugins.rs:19-23]().
- Injects version and repository references to pin catalogs to release tags [crates/ai-memory-cli/src/commands/render_plugins.rs:110-117]().

Sources:
- `crates/ai-memory-cli/src/commands/render_plugins.rs:1-163`

---

### 2. Generated Plugin Files

- The plugin directories each contain:
  - **`plugin.json`** manifest (e.g. `plugins/claude-code/.claude-plugin/plugin.json` and `plugins/codex/.codex-plugin/plugin.json`) [plugins/claude-code/.claude-plugin/plugin.json:1-40](), [plugins/codex/.codex-plugin/plugin.json:1-13]().
  - **`scripts/ai-memory-hook`** launcher shell script for lifecycle events [crates/ai-memory-cli/src/commands/render_plugins.rs:35]()
  - Bundled **skills** under `skills/` (including a status skill) [crates/ai-memory-cli/src/commands/render_plugins.rs:153-160]()
  
#### Manifest Example (Claude Code plugin.json)

```json
{
  "name": "ai-memory",
  "displayName": "ai-memory",
  "version": "3.3.1",
  "description": "Long-term memory across sessions and harnesses. Hands each lifecycle event to the installed ai-memory binary...",
  "author": {
    "name": "AkitaOnRails",
    "url": "https://github.com/akitaonrails"
  },
  "homepage": "https://aimemory.sh",
  "repository": "https://github.com/akitaonrails/ai-memory",
  "license": "MIT",
  "keywords": ["memory", "mcp", "hooks", "handoff", "context"],
  "userConfig": {
    "server_url": {
      "type": "string",
      "title": "ai-memory server URL",
      "description": "Base URL of the ai-memory server. Leave empty to use the server_url from your ai-memory config.",
      "default": ""
    },
    "ai_memory_bin": {
      "type": "string",
      "title": "ai-memory executable",
      "description": "Absolute path to the ai-memory binary, only needed when it is not on PATH.",
      "default": "ai-memory"
    },
    "data_dir": {
      "type": "string",
      "title": "ai-memory data directory",
      "description": "Only for an install that uses a non-default data directory.",
      "default": ""
    }
  }
}
```

Sources:
- `plugins/claude-code/.claude-plugin/plugin.json:1-40`

---

### 3. Plugin Hook Launcher Script (`scripts/ai-memory-hook`)

- A POSIX shell script placed inside each plugin, generated from the template in `crates/ai-memory-cli/templates/plugin/ai-memory-hook.sh` [crates/ai-memory-cli/src/commands/render_plugins.rs:35]().
- Responsibilities:
  - Accepts `<agent>` and `<event>` arguments [plugins/claude-code/scripts/ai-memory-hook:13-14]().
  - Detects the installed `ai-memory` binary, falling back on common paths or `PATH` [plugins/claude-code/scripts/ai-memory-hook:68-82]().
  - If no binary is found, drains stdin, prints a JSON system message on `session-start` events, or `{}` otherwise, and exits 0 (never blocks the agent) [plugins/claude-code/scripts/ai-memory-hook:16-26]().
  - Sets environment variable `AI_MEMORY_HOOK_ORIGIN` to identify plugin origin (e.g., `claude-code-plugin`) [plugins/claude-code/scripts/ai-memory-hook:93-94]().
  - Runs the native binary command [plugins/claude-code/scripts/ai-memory-hook:89-96]():
    ```sh
    ai-memory hook --event <event> --agent <agent> [--data-dir <data_dir>] [--server-url <url>]
    ```
  - Supports user-configured options passed in as environment variables prefixed with `CLAUDE_PLUGIN_OPTION_` [plugins/claude-code/scripts/ai-memory-hook:58-60]().

Sources:
- `plugins/claude-code/scripts/ai-memory-hook:1-113`
- `crates/ai-memory-cli/src/commands/render_plugins.rs:35`

---

### 4. Plugin Origin Detection and Event Dropping

- Implemented in the crate `ai-memory-cli` module: `plugin_origin.rs` [crates/ai-memory-cli/src/commands/plugin_origin.rs:1-10]().
- The launcher sets `AI_MEMORY_HOOK_ORIGIN` env var to mark plugin-launched events (e.g. `claude-code-plugin` or `codex-plugin`) [crates/ai-memory-cli/src/commands/plugin_origin.rs:4-6]().
- The ai-memory binary uses `drops_plugin_event` to decide whether to **drop duplicate events** if the user also has explicit `install-hooks` for the same agent installed [crates/ai-memory-cli/src/commands/plugin_origin.rs:68-87]().
- Folderless or ephemeral sessions (no `cwd`) are dropped early to avoid noise from scratch sessions [crates/ai-memory-cli/src/commands/plugin_origin.rs:75-77]().
- Origin types supported: Claude Code, Codex, Droid (Factory Droid), Muse (Meta Muse Code) [crates/ai-memory-cli/src/commands/plugin_origin.rs:31-43]().

Sources:
- `crates/ai-memory-cli/src/commands/plugin_origin.rs:1-87`

---

## Marketplace Catalog Files

- The marketplace catalog files link frontend plugin managers (Claude Code, Codex) to pinned versions of the plugins hosted in this repository [crates/ai-memory-cli/src/commands/render_plugins.rs:119-145]().
- Files generated:
  - `.claude-plugin/marketplace.json` [crates/ai-memory-cli/src/commands/render_plugins.rs:97]()
  - `.agents/plugins/marketplace.json` [crates/ai-memory-cli/src/commands/render_plugins.rs:98]()

Sources:
- `crates/ai-memory-cli/src/commands/render_plugins.rs:95-145`

---

## Plugin CI and Drift Testing

- The plugin files committed in the repository are **automatically generated** by `ai-memory render-plugins` [crates/ai-memory-cli/src/commands/render_plugins.rs:1-16]().
- The integration test suite (`crates/ai-memory-cli/tests/suite/plugins.rs`) compares the generated output against the committed files on every test run to prevent drift [crates/ai-memory-cli/tests/suite/plugins.rs:65-109]().
- Tests also verify executable permissions, lack of credentials, and correct manifest versions matching workspace tags [crates/ai-memory-cli/tests/suite/plugins.rs:92-145]().

Sources:
- `crates/ai-memory-cli/tests/suite/plugins.rs:60-167`

---

## Bridge Diagrams from Natural Language to Code

### Diagram 1: From User Agent Events to Code Entities

Title: "Lifecycle Event Routing and Origin Detection Mapping"
```mermaid
graph TD
    A["UserAgent Lifecycle Event<br>(claude-code / codex)"]
    B["Plugin Launcher<br>plugins/claude-code/scripts/ai-memory-hook"]
    C["Environment Variable<br>AI_MEMORY_HOOK_ORIGIN = 'claude-code-plugin'"]
    D["Native Binary Hook Command<br>ai_memory_cli::commands::hook"]
    E["PluginOrigin Parser<br>crates/ai-memory-cli/src/commands/plugin_origin.rs"]
    F["Settings Hook Conflict Check<br>drops_plugin_event()"]
    G["Capture Pipeline & Spooling<br>ai_memory_core::hook_capture"]
    H["Marketplace Catalog<br>.claude-plugin/marketplace.json"]

    A -->|stdin json payload| B
    B -->|sets env| C
    C -->|exec| D
    D -->|reads origin| E
    E -->|evaluates| F
    F -->|retains unique events| G
    H -.->|references subdir| B

    classDef entity fill:#f9f9f9,stroke:#000,stroke-width:1px;
    class A,B,C,D,E,F,G,entity;
```

Sources:
- `plugins/claude-code/scripts/ai-memory-hook:1-97`
- `crates/ai-memory-cli/src/commands/plugin_origin.rs:40-87`

---

### Diagram 2: `render_plugins` Command Outputs and File Structure

Title: "render_plugins Crate Code Generation Structure"
```mermaid
graph TD
    RP["render_plugins() function<br>crates/ai-memory-cli/src/commands/render_plugins.rs"]
    
    RP -->|plugin.json| CC["plugins/claude-code/.claude-plugin/plugin.json"]
    RP -->|plugin.json| CX["plugins/codex/.codex-plugin/plugin.json"]
    RP -->|template include_str| HL["plugins/claude-code/scripts/ai-memory-hook"]
    RP -->|MANAGED_SKILLS| SK["plugins/claude-code/skills/"]
    RP -->|marketplace catalog json| MC1[".claude-plugin/marketplace.json"]
    RP -->|marketplace catalog json| MC2[".agents/plugins/marketplace.json"]

    classDef codeEntity fill:#f9f9f9,stroke:#000,stroke-width:1px;
    class RP,CC,CX,HL,SK,MC1,MC2 codeEntity;
```

Sources:
- `crates/ai-memory-cli/src/commands/render_plugins.rs:95-162`

---

## Summary Table of Key Plugin Files and Roles

| File/Directory                                  | Description                                                          |
|------------------------------------------------|----------------------------------------------------------------------|
| `plugins/claude-code/.claude-plugin/plugin.json`| Claude Code plugin manifest describing version, author, options [plugins/claude-code/.claude-plugin/plugin.json:1-40]() |
| `plugins/codex/.codex-plugin/plugin.json`       | Codex plugin manifest with required `mcpServers` config [plugins/codex/.codex-plugin/plugin.json:1-13]() |
| `plugins/claude-code/scripts/ai-memory-hook`    | Shell hook launcher script forwarding events to native binary [plugins/claude-code/scripts/ai-memory-hook:1-112]() |
| `plugins/codex/scripts/ai-memory-hook`           | Same as above, Codex-specific [plugins/codex/scripts/ai-memory-hook:1-112]() |
| `crates/ai-memory-cli/src/commands/render_plugins.rs` | CLI command generating all above files and catalogs [crates/ai-memory-cli/src/commands/render_plugins.rs:1-163]() |
| `crates/ai-memory-cli/src/commands/plugin_origin.rs` | Logic to deduplicate plugin-launched events over settings hooks [crates/ai-memory-cli/src/commands/plugin_origin.rs:1-87]() |

Sources:
- `plugins/claude-code/.claude-plugin/plugin.json:1-40`
- `plugins/codex/.codex-plugin/plugin.json:1-13`
- `plugins/claude-code/scripts/ai-memory-hook:1-113`
- `plugins/codex/scripts/ai-memory-hook:1-113`
- `crates/ai-memory-cli/src/commands/render_plugins.rs:1-163`
- `crates/ai-memory-cli/src/commands/plugin_origin.rs:1-87`

---

### Sources

- `plugins/claude-plugin/plugin.json:1-40`
- `plugins/codex/.codex-plugin/plugin.json:1-13`
- `.agents/plugins/marketplace.json:1-22`
- `.claude-plugin/marketplace.json:1-21`
- `docs/design-marketplace-plugins.md:1-120`
- `crates/ai-memory-cli/src/commands/render_plugins.rs:1-166`
- `plugins/claude-code/scripts/ai-memory-hook:1-113`
- `plugins/codex/scripts/ai-memory-hook:1-113`
- `crates/ai-memory-cli/templates/plugin/ai-memory-hook.sh:1-113`
- `tests/hooks/test_plugin_launcher.sh:1-143`
- `crates/ai-memory-cli/src/commands/plugin_origin.rs:1-149`
- `crates/ai-memory-cli/tests/suite/plugins.rs:1-192`

---

# Page: Agent Hook Scripts

# Agent Hook Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/src/commands/hook_capture.rs](crates/ai-memory-cli/src/commands/hook_capture.rs)
- [crates/ai-memory-cli/src/commands/hook_spool.rs](crates/ai-memory-cli/src/commands/hook_spool.rs)
- [crates/ai-memory-cli/src/commands/openclaw_plugin.rs](crates/ai-memory-cli/src/commands/openclaw_plugin.rs)
- [crates/ai-memory-cli/src/marker.rs](crates/ai-memory-cli/src/marker.rs)
- [hooks/_lib.sh](hooks/_lib.sh)
- [hooks/claude-code/post-tool-use.sh](hooks/claude-code/post-tool-use.sh)
- [hooks/claude-code/pre-compact.sh](hooks/claude-code/pre-compact.sh)
- [hooks/claude-code/pre-tool-use.sh](hooks/claude-code/pre-tool-use.sh)
- [hooks/claude-code/session-end.sh](hooks/claude-code/session-end.sh)
- [hooks/claude-code/session-start.sh](hooks/claude-code/session-start.sh)
- [hooks/claude-code/stop.sh](hooks/claude-code/stop.sh)
- [hooks/claude-code/user-prompt-submit.sh](hooks/claude-code/user-prompt-submit.sh)
- [hooks/lib/ai-memory-hook.ps1](hooks/lib/ai-memory-hook.ps1)
- [tests/hooks/test_lib.sh](tests/hooks/test_lib.sh)

</details>



Agent Hook Scripts provide the primary ingestion mechanism for `ai-memory`. They consist of lightweight, fire-and-forget shell and PowerShell scripts executed by AI agents across supported harnesses at specific lifecycle events. These scripts capture agent states as JSON payloads and forward them to the `ai-memory` server to maintain a persistent project history.

This is a parent page. For detailed per-agent lifecycle events and script variations, see [Hook Script Reference by Agent](#6.1). For details on workspace/project identification and capture policies, see [Marker File (.ai-memory.toml) & Capture Policy](#6.2).

## High-Level Workflow & Architecture

The hook system operates with zero heavy dependencies (utilizing POSIX `sed`, `awk`, and `cat`), ensuring minimal latency overhead during agent interactions.

1.  **Trigger**: An agent reaches a lifecycle milestone (e.g., `session-start`, `pre-tool-use`, `stop`).
2.  **Execution**: The agent executes a corresponding shell script (`.sh`) or PowerShell script (`.ps1`) staged in the user's data directory.
3.  **Discovery**: The script sources `_lib.sh` (or `ai-memory-hook.ps1`) to walk up the directory tree and discover any `.ai-memory.toml` marker file [hooks/_lib.sh:23-58](), [hooks/lib/ai-memory-hook.ps1:74-114]().
4.  **Transmission**: The payload is POSTed to the `/hook` endpoint or spooled locally [crates/ai-memory-cli/src/commands/hook_spool.rs:1-15]().
5.  **Handoff & Briefing**: On session initialization, scripts such as `session-start.sh` may synchronously fetch pending cross-agent handoffs [hooks/claude-code/session-start.sh:32-44]().

### Hook Execution Logic

The following diagram illustrates how hook scripts bridge agent runtimes to server endpoints using shared helper functions.

**Diagram: Hook Execution Logic**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        User["UserWorkspaceCWD"]
        Marker[".ai-memory.toml"]
    end

    subgraph "CodeEntitySpace"
        Agent["AIAgentRuntime"]
        HookScript["hooks/claude-code/post-tool-use.sh"]
        Lib["hooks/_lib.sh"]
        
        Agent -- "Executes" --> HookScript
        HookScript -- "Sources" --> Lib
        Lib -- "ai_memory_find_marker()" --> Marker
        Lib -- "ai_memory_extract_cwd()" --> User
    end

    subgraph "ServerSpace"
        Server["ai-memory-server"]
        HookRoute["/hook Endpoint"]
        
        HookScript -- "ai_memory_post_hook()" --> HookRoute
    end
```
Sources: [hooks/claude-code/post-tool-use.sh:1-27](), [hooks/_lib.sh:23-58](), [hooks/_lib.sh:194-203]()

## The Shared Helper Libraries (`_lib.sh` & `ai-memory-hook.ps1`)

To maintain code reuse and consistent parsing across agent scripts, common logic is abstracted into two helper libraries: POSIX shell `_lib.sh` for Unix-like environments, and `ai-memory-hook.ps1` for PowerShell/Windows environments.

Key capabilities provided by these libraries include:
*   **Marker Discovery**: Locating `.ai-memory.toml` while respecting `$HOME` and checkout boundaries [hooks/_lib.sh:23-58](), [hooks/lib/ai-memory-hook.ps1:74-114]().
*   **Lightweight Parsing**: Extracting TOML keys and flags using regex and string matching without external parsers like `toml-cli` or `jq` [hooks/_lib.sh:70-90](), [hooks/lib/ai-memory-hook.ps1:151-165]().
*   **Payload Normalization**: Extracting `cwd`, workspace roots, or container-specific project references from diverse agent payloads [hooks/_lib.sh:151-163](), [hooks/lib/ai-memory-hook.ps1:1-28]().
*   **Server Routing Detection**: Detecting if a marker file specifies a `server = ...` profile selection [hooks/_lib.sh:128-154](), [hooks/lib/ai-memory-hook.ps1:122-149]().

For detailed per-agent breakdowns and platform-specific POSIX versus PowerShell variants, see [Hook Script Reference by Agent](#6.1).

Sources: [hooks/_lib.sh:1-161](), [hooks/lib/ai-memory-hook.ps1:1-169]()

## Marker File Discovery & Capture Policy

Workspace and project identity are resolved via `.ai-memory.toml` marker files placed anywhere in the parent directory chain. The shared helper walks upward from the current working directory (`cwd`), stopping at `$HOME` or the nearest `.git` repository root to prevent cross-user or cross-project leakage [hooks/_lib.sh:23-45](). The native `ai-memory hook` command uses `find_marker` [crates/ai-memory-cli/src/commands/hook_capture.rs:26-34]() and `marker_capture_policy` [crates/ai-memory-cli/src/commands/hook_capture.rs:35-55]() to resolve the capture policy.

The marker file allows defining custom workspaces, project naming overrides, project strategies, ignore paths, and briefing configurations [crates/ai-memory-cli/src/commands/hook_capture.rs:84-110]().

### Marker File Resolution Walkup

The following diagram illustrates how the marker resolution walkup bridges workspace paths to local configuration files.

**Diagram: Marker File Resolution Walkup**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Root["/home/user/"]
        Client[".ai-memory.toml"]
        Project["project-repo/"]
        Subdir["src/"]
    end

    subgraph "CodeEntitySpace"
        Start["ai_memory_find_marker()"]
        Check1["Check src/.ai-memory.toml"]
        Check2["Check project-repo/.ai-memory.toml"]
        Check3["Check user/.ai-memory.toml"]
        
        Start --> Check1
        Check1 --> Check2
        Check2 --> Check3
        Check3 --> Client
    end
```
Sources: [hooks/_lib.sh:23-58](), [crates/ai-memory-cli/src/marker.rs:1-30]()

For full details on marker schemas, scope resolution rules, allowlist/denylist modes, and ignore paths, see [Marker File (.ai-memory.toml) & Capture Policy](#6.2).

Sources: [crates/ai-memory-cli/src/marker.rs:1-191](), [hooks/_lib.sh:1-136](), [crates/ai-memory-cli/src/commands/hook_capture.rs:26-55]()

## Staging and Installation

Hook scripts are staged into the user's local data directory (`~/.ai-memory/hooks/` or platform equivalents) via the `ai-memory install-hooks` command. This decouples hook execution from the source repository lifecycle. Some agents use generated TypeScript plugins rather than shell hook scripts [crates/ai-memory-cli/src/commands/openclaw_plugin.rs:23-65]().

The `ai-memory hook` command provides a native path for emitting lifecycle events, spooling them locally to disk before draining them to the server [crates/ai-memory-cli/src/commands/hook_spool.rs:1-15](). This local spooling mechanism ensures that agent operations are never blocked by network latency or server unavailability [crates/ai-memory-cli/src/commands/hook_spool.rs:1-11]().

Sources: [crates/ai-memory-cli/src/commands/openclaw_plugin.rs:23-65](), [crates/ai-memory-cli/src/commands/hook_spool.rs:1-22]()

---

# Page: Hook Script Reference by Agent

# Hook Script Reference by Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/src/commands/hook.rs](crates/ai-memory-cli/src/commands/hook.rs)
- [crates/ai-memory-cli/src/commands/render_shared.rs](crates/ai-memory-cli/src/commands/render_shared.rs)
- [crates/ai-memory-core/src/ids.rs](crates/ai-memory-core/src/ids.rs)
- [crates/ai-memory-core/src/lib.rs](crates/ai-memory-core/src/lib.rs)
- [crates/ai-memory-hooks/src/capture_policy.rs](crates/ai-memory-hooks/src/capture_policy.rs)
- [crates/ai-memory-hooks/src/lib.rs](crates/ai-memory-hooks/src/lib.rs)
- [crates/ai-memory-hooks/src/payload.rs](crates/ai-memory-hooks/src/payload.rs)
- [crates/ai-memory-hooks/src/session_end_equivalence.rs](crates/ai-memory-hooks/src/session_end_equivalence.rs)
- [crates/ai-memory-hooks/src/synth.rs](crates/ai-memory-hooks/src/synth.rs)
- [crates/ai-memory-hooks/tests/fixtures/capture-policy.json](crates/ai-memory-hooks/tests/fixtures/capture-policy.json)
- [docs/marker-file.md](docs/marker-file.md)
- [hooks/claude-code/post-tool-use.sh](hooks/claude-code/post-tool-use.sh)
- [hooks/claude-code/pre-compact.sh](hooks/claude-code/pre-compact.sh)
- [hooks/claude-code/pre-tool-use.sh](hooks/claude-code/pre-tool-use.sh)
- [hooks/claude-code/session-end.sh](hooks/claude-code/session-end.sh)
- [hooks/claude-code/session-start.sh](hooks/claude-code/session-start.sh)
- [hooks/claude-code/stop.sh](hooks/claude-code/stop.sh)
- [hooks/claude-code/user-prompt-submit.sh](hooks/claude-code/user-prompt-submit.sh)

</details>



This page provides a technical reference for the lifecycle hook scripts used to ingest session data from various AI agents into the `ai-memory` system. These scripts act as the entry point for the [Hook Ingestion Pipeline](2.3.-Hook-Ingestion-Pipeline)(), capturing JSON payloads from agent events and forwarding them to the server's `/hook` endpoint [hooks/claude-code/session-start.sh:2-7]().

## Purpose and Mechanism

Hook scripts are lightweight shims (POSIX shell or PowerShell) that bridge an agent's internal lifecycle events to the `ai-memory` server [hooks/claude-code/session-start.sh:2-7](). They perform three primary tasks:
1.  **Context Extraction**: Extract the Current Working Directory (`CWD`) and `session_id` from the agent's JSON payload [hooks/claude-code/session-start.sh:21-25]().
2.  **Project Resolution**: Search for a `.ai-memory.toml` marker file by walking up the directory tree to determine project identity and routing strategy [crates/ai-memory-cli/src/commands/render_shared.rs:1-11](), [docs/marker-file.md:37-44]().
3.  **Data Transmission**: Forward the payload via a `POST` request to the server, appending project metadata as query parameters [hooks/claude-code/session-start.sh:27-30]().

### Data Flow: Natural Language to Code Entity Space

The following diagram bridges natural language lifecycle actions to the concrete code entities (`ai_memory_extract_cwd`, `ai_memory_marker_qs`, `ai_memory_post_hook`, `ai_memory_get_handoff`) defined in the hook shell libraries.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentStartsSession"] --> B["ClaudeCodeHookScript"]
    end

    subgraph "CodeEntitySpace"
        B --> C["ai_memory_extract_cwd"]
        C --> D["ai_memory_marker_qs"]
        D --> E["ai_memory_post_hook"]
        E --> F["ai_memory_get_handoff"]
    end

    subgraph "ServerEndpoint"
        E --> G["POST /hook"]
        F --> H["GET /handoff"]
    end

    D -.-> I[".ai-memory.toml Marker Discovery"]
```
Sources: [hooks/claude-code/session-start.sh:15-38]()

## Supported Agents and Event Profiles

Different agents use varying vocabularies for similar lifecycle stages. `ai-memory` normalizes these into a consistent set of events via event arrays defined in `render_shared.rs` and consumed by the [Consolidation Pipeline](4.2.-Consolidation-Pipeline)() [crates/ai-memory-cli/src/commands/render_shared.rs:44-145]().

### Event Mapping Table

| Agent | session-start | session-end | pre-tool-use | post-tool-use | pre-compact | user-prompt | stop |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Claude Code** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Kimi Code** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Gemini CLI** | ✅ | - | ✅ | ✅ | ✅ | - | - |
| **Cursor** | ✅ | - | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Codex** | ✅ | ✅ | - | - | - | - | - |
| **OpenCode** | ✅ | ✅ | ✅ | ✅ | ✅ | - | - |
| **Devin** | ✅ | ✅ | - | - | - | - | - |
| **Antigravity** | ✅ | ✅ | ✅ | ✅ | - | - | - |
| **Grok** | ✅ | ✅ | ✅ | ✅ | - | - | - |
| **Kiro CLI** | ✅ | ✅ | ✅ | ✅ | - | - | - |
| **command-code** | ✅ | ✅ | - | - | - | - | - |
| **copilot-cli** | ✅ | ✅ | ✅ | ✅ | - | - | - |
| **pool** | ✅ | ✅ | - | - | - | - | - |

Sources: [crates/ai-memory-cli/src/commands/render_shared.rs:44-145]()

## Agent-Specific Implementation Details

### Claude Code
Claude Code provides comprehensive integration across its lifecycle hooks defined in `CLAUDE_CODE_EVENTS` [crates/ai-memory-cli/src/commands/render_shared.rs:44-58]().
*   **Handoff Logic**: The `session-start.sh` script calls `ai_memory_get_handoff` [hooks/claude-code/session-start.sh:38]() to prepend prior context automatically [hooks/claude-code/session-start.sh:4-7]().
*   **JSON Response**: Hooks emit `{}` or structured JSON (`hookSpecificOutput.additionalContext`) [hooks/claude-code/session-start.sh:40-43]().
*   **Timeouts**: Session end hooks have an extended shared budget governed by `CLAUDE_SESSION_END_TIMEOUT_SECS` [crates/ai-memory-cli/src/commands/render_shared.rs:75-78]().

Sources: [crates/ai-memory-cli/src/commands/render_shared.rs:44-78](), [hooks/claude-code/session-start.sh:1-45]()

### Kimi Code & Copilot CLI
Kimi Code and GitHub Copilot CLI use parallel hook event topologies (`KIMI_CODE_EVENTS` and `COPILOT_CLI_EVENTS`) featuring `PostToolUseFailure` aliasing [crates/ai-memory-cli/src/commands/render_shared.rs:96-131]().
*   **Payload Shape**: Copilot CLI uses PascalCase event names mapped to standard payload keys (`tool_name`, `tool_input`, `tool_result`), enabling free-riding on standard extraction rules [crates/ai-memory-cli/src/commands/render_shared.rs:109-119]().

Sources: [crates/ai-memory-cli/src/commands/render_shared.rs:96-131]()

### Factory Droid & Grok CLI
Droid and Grok define explicit event bundles (`DROID_EVENTS`, `GROK_EVENTS`) to filter out unsupported or non-standard subagent boundaries [crates/ai-memory-cli/src/commands/render_shared.rs:63-73,133-145]().

Sources: [crates/ai-memory-cli/src/commands/render_shared.rs:63-73,144-145]()

## Platform Variants (POSIX vs. PowerShell)

Hooks are provided in both POSIX (`.sh`) and PowerShell (`.ps1`) variants to maintain cross-platform execution parity.

### Execution Routing
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ShellExecution"] --> B["PosixShellScript"]
        A --> C["PowerShellScript"]
    end

    subgraph "CodeEntitySpace"
        B --> D["_lib.sh ai_memory_post_hook"]
        C --> E["ai-memory-hook.ps1 Invoke-AiMemoryHook"]
    end

    subgraph "ServerSpace"
        D --> F["POST /hook"]
        E --> F
    end
```
Sources: [hooks/claude-code/session-start.sh:15-17](), [crates/ai-memory-cli/src/commands/setup_agent.rs:103-127]()

## Native Hook Command & Local Spool

In addition to thin shell scripts, modern harnesses interact via the native `ai-memory hook` command path [crates/ai-memory-cli/src/commands/hook.rs:1-14](). 
*   **Spooling**: Events are spooled locally rather than blocking the agent hot path over synchronous network calls [crates/ai-memory-cli/src/commands/hook.rs:3-11]().
*   **Background Drains**: `session-end` enqueues and spawns a detached `hook-drain` process under an exclusive lock [crates/ai-memory-cli/src/commands/hook.rs:7-11]().

Sources: [crates/ai-memory-cli/src/commands/hook.rs:1-54]()

---

# Page: Marker File (.ai-memory.toml) & Capture Policy

# Marker File (.ai-memory.toml) & Capture Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/src/commands/hook.rs](crates/ai-memory-cli/src/commands/hook.rs)
- [crates/ai-memory-cli/src/commands/hook_capture.rs](crates/ai-memory-cli/src/commands/hook_capture.rs)
- [crates/ai-memory-cli/src/commands/hook_spool.rs](crates/ai-memory-cli/src/commands/hook_spool.rs)
- [crates/ai-memory-cli/src/commands/openclaw_plugin.rs](crates/ai-memory-cli/src/commands/openclaw_plugin.rs)
- [crates/ai-memory-cli/src/commands/render_shared.rs](crates/ai-memory-cli/src/commands/render_shared.rs)
- [crates/ai-memory-cli/src/marker.rs](crates/ai-memory-cli/src/marker.rs)
- [crates/ai-memory-core/src/ids.rs](crates/ai-memory-core/src/ids.rs)
- [crates/ai-memory-core/src/lib.rs](crates/ai-memory-core/src/lib.rs)
- [crates/ai-memory-core/src/sanitize.rs](crates/ai-memory-core/src/sanitize.rs)
- [crates/ai-memory-hooks/src/capture_policy.rs](crates/ai-memory-hooks/src/capture_policy.rs)
- [crates/ai-memory-hooks/src/lib.rs](crates/ai-memory-hooks/src/lib.rs)
- [crates/ai-memory-hooks/src/payload.rs](crates/ai-memory-hooks/src/payload.rs)
- [crates/ai-memory-hooks/src/session_end_equivalence.rs](crates/ai-memory-hooks/src/session_end_equivalence.rs)
- [crates/ai-memory-hooks/src/synth.rs](crates/ai-memory-hooks/src/synth.rs)
- [crates/ai-memory-hooks/tests/fixtures/capture-policy.json](crates/ai-memory-hooks/tests/fixtures/capture-policy.json)
- [docs/marker-file.md](docs/marker-file.md)
- [hooks/_lib.sh](hooks/_lib.sh)
- [hooks/lib/ai-memory-hook.ps1](hooks/lib/ai-memory-hook.ps1)
- [tests/hooks/test_lib.sh](tests/hooks/test_lib.sh)

</details>



The `.ai-memory.toml` configuration marker defines workspace identity, project routing strategies, briefing settings, and capture policies for AI agent sessions [docs/marker-file.md:1-127](). It allows the `ai-memory` system to bypass default heuristic behavior—such as using the current working directory's basename as the project name—to support advanced patterns like multi-client isolation, monorepo packaging, git worktree grouping, and granular capture/ignore rules [docs/marker-file.md:6-22]().

## Purpose and Scope

In `ai-memory`, every memory coordinate is anchored by a universal 3-tuple: `(WorkspaceId, ProjectId, PagePath)` [crates/ai-memory-core/src/ids.rs:3-4](). By default, the system assigns `workspace = "default"` and resolves the project name via normalized git remotes or falls back to `basename(cwd)` [docs/marker-file.md:8-9]().

The marker file provides a declarative configuration mechanism to:
*   **Isolate Clients:** Map `~/projects/client-a/` to a dedicated workspace, preventing cross-tenant memory leakage [docs/marker-file.md:13-14]().
*   **Group Monorepos:** Force all sub-packages within a monorepo to contribute to a unified project wiki [docs/marker-file.md:17-19]().
*   **Unify Worktrees:** Specify `project_strategy = "repo-root"` so linked git worktrees and nested subdirectories resolve to a single project identity [docs/marker-file.md:107-111]().
*   **Control Subagents:** Opt-in to dropping noisy subagent captures per-project via `drop_subagent` query forwarding [crates/ai-memory-hooks/src/payload.rs:85-89]().
*   **Enforce Capture Policies:** Specify `ignore_paths` or switch between denylist and allowlist capture modes [crates/ai-memory-hooks/src/capture_policy.rs:24-48]().

Sources: [docs/marker-file.md:1-23](), [crates/ai-memory-core/src/ids.rs:3-4](), [crates/ai-memory-hooks/src/capture_policy.rs:24-48](), [crates/ai-memory-hooks/src/payload.rs:85-89]()

## Marker Discovery & Tree Walk-Up

Marker discovery occurs on the client side—either within POSIX shell hooks, PowerShell scripts, or the native CLI thin-client—before any payload is transmitted to the server [hooks/_lib.sh:17-58]() [hooks/lib/ai-memory-hook.ps1:74-114]() [crates/ai-memory-cli/src/commands/hook_capture.rs:26-36](). This ensures that the server receives a pre-resolved identity scope.

### Discovery Logic (POSIX & PowerShell)
The shell library `_lib.sh` (and its PowerShell counterpart `ai-memory-hook.ps1`) implements an upward directory tree walk via `ai_memory_find_marker()` and `Get-AiMemoryMarkerToml()` [hooks/_lib.sh:23-58]() [hooks/lib/ai-memory-hook.ps1:74-114](). The walk starts at the agent's current working directory (`cwd`) and traverses parent directories until it locates `.ai-memory.toml` or hits a boundary [hooks/_lib.sh:46-57]() [hooks/lib/ai-memory-hook.ps1:102-113]().

**Boundary Rules:**
1.  **Inside $HOME:** The walk terminates at the user's `$HOME` directory to prevent leaking configurations from a shared system user account [hooks/_lib.sh:28-30]() [hooks/lib/ai-memory-hook.ps1:80-87]().
2.  **Outside $HOME:** The walk stops at the nearest checkout root containing a `.git` file or directory. If no git root exists outside home, only the exact `cwd` is inspected [hooks/_lib.sh:31-44]() [hooks/lib/ai-memory-hook.ps1:88-100]().

### Transparent Capture-Only Markers
A marker file whose only content is a `[capture]` section (such as `ignore_paths`) is **transparent** to the settings walk [docs/marker-file.md:46-55](). Functions like `ai_memory_marker_declares_settings()` in `_lib.sh` and `Test-AiMemoryMarkerDeclaresSettings` in PowerShell skip markers that declare no scope or server settings, continuing up to ancestor directories to resolve identity while retaining the nearest `ignore_paths` configuration [hooks/_lib.sh:109-122]() [hooks/lib/ai-memory-hook.ps1:55-72]().

Diagram: Marker Discovery and Tree Walk-Up
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_CWD["Agent Working Directory: /home/user/projects/client-a/webapp/src"]
        NL_MARKER[".ai-memory.toml (Ignore-paths only)"]
        NL_PARENT[".ai-memory.toml (Workspace & Project definitions)"]
    end

    subgraph "Code Entity Space"
        FIND["ai_memory_find_marker(dir) / Get-AiMemoryMarkerToml(Cwd)"]
        CHECK_SETTINGS["ai_memory_marker_declares_settings(file)"]
        PARSE_KEY["ai_memory_parse_toml_key(file, key)"]
        RESOLVE["ActiveProject Scope & CaptureConfig Resolution"]
    end

    NL_CWD -->|"Walk up tree"| FIND
    FIND -->|"Discovers"| NL_MARKER
    NL_MARKER -->|"Evaluates"| CHECK_SETTINGS
    CHECK_SETTINGS -->|"No settings declared (transparent)"| FIND
    FIND -->|"Continues walk up"| NL_PARENT
    NL_PARENT -->|"Declares workspace/project"| PARSE_KEY
    PARSE_KEY -->|"Extracted Identifiers"| RESOLVE
```
Sources: [hooks/_lib.sh:17-58](), [hooks/_lib.sh:109-122](), [hooks/lib/ai-memory-hook.ps1:55-114](), [docs/marker-file.md:35-56]()

## Schema and Configuration Options

The marker file is written in TOML and parsed via line-based regex in shell scripts (`ai_memory_parse_toml_key`, `ai_memory_parse_toml_flag`) and structured parsing in Rust (`read_capture_config_verbose`) [hooks/_lib.sh:70-89]() [crates/ai-memory-cli/src/commands/hook_capture.rs:67-110]().

| Key | Type | Description |
| :--- | :--- | :--- |
| `workspace` | String | **Required.** The workspace namespace (e.g., `movvia`, `client-a`) [docs/marker-file.md:100-100](). |
| `project` | String | **Optional.** Explicit project name override. Omit to use the canonical git remote path or fall back to `basename(cwd)` [docs/marker-file.md:102-105](). |
| `project_strategy` | String | **Optional.** Set to `"repo-root"` to derive remote-less project names from the main git repository root [docs/marker-file.md:107-111](). |
| `identity` | String | **Optional.** Pins the checkout repository identity (case-folded) to route captures regardless of local folder names [docs/marker-file.md:113-120](). |
| `identity_style` | String | **Optional.** Set to `"host_path"` to preserve legacy folder/split naming behavior, or `"path"` for whole repository path without host [docs/marker-file.md:122-127](). |
| `aliases` | Array[String] | **Optional.** Former names for this repository within the workspace (up to 16 entries) [docs/marker-file.md:129-130](). |
| `[capture].ignore_paths` | Array[String] | **Optional.** Whole-path glob patterns to exclude from capture [crates/ai-memory-hooks/src/capture_policy.rs:24-31](). |

### Naming Validation
Workspace and project names are strictly validated against character constraints (`^[a-z0-9][a-z0-9._-]*$`) [docs/marker-file.md:129-133](). Any invalid naming sequence causes server-side rejection or hook warning signals [docs/marker-file.md:134-136]().

Sources: [docs/marker-file.md:96-136](), [hooks/_lib.sh:70-89](), [crates/ai-memory-cli/src/commands/hook_capture.rs:67-110](), [crates/ai-memory-hooks/src/capture_policy.rs:24-31]()

## Capture Policy: Allowlist vs Denylist

Capture policies determine whether agent lifecycle events (prompts, tool calls, boundaries) are recorded or discarded [crates/ai-memory-hooks/src/capture_policy.rs:33-66]().

### Capture Modes
*   **Denylist (Default):** Absence of a marker implies normal capture behavior. Forgetting to add a marker captures everything [crates/ai-memory-hooks/src/capture_policy.rs:39-44]().
*   **Allowlist:** Absence of a marker results in zero capture. A `.ai-memory.toml` marker acts as an explicit opt-in [crates/ai-memory-hooks/src/capture_policy.rs:39-46]().

The function `repository_admits_capture()` evaluates this gate before any event is spooled or transmitted [crates/ai-memory-hooks/src/capture_policy.rs:61-66]():
```rust
pub const fn repository_admits_capture(mode: CaptureMode, marker_present: bool) -> bool {
    match mode {
        CaptureMode::Denylist => true,
        CaptureMode::Allowlist => marker_present,
    }
}
```[crates/ai-memory-hooks/src/capture_policy.rs:61-66]()

### Path Exclusions (`ignore_paths`)
Within the `[capture]` table, `ignore_paths` specifies glob patterns up to `MAX_IGNORE_PATTERNS` (128 entries) to exclude sensitive or noisy file paths from tool observation records [crates/ai-memory-hooks/src/capture_policy.rs:7-31](). The `CaptureConfig` structure parses these configurations [crates/ai-memory-hooks/src/capture_policy.rs:24-31](). 

The `CapturePolicy::inspect()` engine evaluates candidate paths against the active glob patterns and capture mode [crates/ai-memory-hooks/src/capture_policy.rs:31-86]().

Diagram: Capture Policy Decision Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        EVENT["Agent Tool Call / Prompt Event"]
        MARKER_CFG[".ai-memory.toml [capture] section"]
    end

    subgraph "Code Entity Space"
        HOOK["ai-memory hook (CLI)"]
        CAPTURE_POLICY["capture_policy(cwd) / marker_capture_policy()"]
        ADMITS["repository_admits_capture(mode, marker_present)"]
        INSPECT["CapturePolicy::inspect()"]
        DISPOSITION["CaptureDisposition (Keep / Drop / MetadataOnly)"]
        SPOILER["hook_spool::enqueue()"]
    end

    EVENT --> HOOK
    MARKER_CFG --> CAPTURE_POLICY
    HOOK --> CAPTURE_POLICY
    CAPTURE_POLICY --> ADMITS
    ADMITS -- "Allowed" --> INSPECT
    ADMITS -- "Denied (Allowlist)" --> DROP["Drop Event"]
    INSPECT --> DISPOSITION
    DISPOSITION -- "Keep / MetadataOnly" --> SPOILER
    DISPOSITION -- "Drop" --> DROP
```
Sources: [crates/ai-memory-hooks/src/capture_policy.rs:7-86](), [crates/ai-memory-cli/src/commands/hook_capture.rs:26-55](), [crates/ai-memory-cli/src/commands/hook.rs:20-40]()

## Multi-repo and Monorepo Patterns

### Monorepo Pattern
To group all packages under a single project wiki regardless of individual directory basenames:
```toml
# ~/projects/monorepo/.ai-memory.toml
workspace = "engineering"
project = "core-platform"
```
Every subdirectory within `monorepo/` resolves its identity to `engineering/core-platform` [docs/marker-file.md:17-19]().

### Multi-client Pattern
To isolate client data while preserving repository naming conventions:
```toml
# ~/work/client-a/.ai-memory.toml
workspace = "client-a"
# project is omitted; basename(cwd) drives project name
```
Work sessions in `~/work/client-a/api` resolve to `client-a/api`, while `~/work/client-a/web` routes to `client-a/web` [docs/marker-file.md:13-14]().

Sources: [docs/marker-file.md:6-22]()

## Implementation Details & Native CLI Integration

The `ai-memory-cli` crate shares marker reading logic via `crates/ai-memory-cli/src/marker.rs` [crates/ai-memory-cli/src/marker.rs:1-19](). Administrative commands (`search`, `bootstrap`, `status`) use this shared resolution code to ensure parity with shell hooks [crates/ai-memory-cli/src/marker.rs:71-94]().

When lifecycle events trigger, hook scripts construct query strings forwarding resolved parameters (`workspace`, `project`, `project_strategy`, `drop_subagent`, `default_global`, `identity`) to `POST /hook` [crates/ai-memory-hooks/src/payload.rs:50-131]() [hooks/_lib.sh:100-122]().

Sources: [crates/ai-memory-cli/src/marker.rs:1-94](), [crates/ai-memory-hooks/src/payload.rs:50-131](), [hooks/_lib.sh:100-122]()

---

# Page: Web UI & Frontend API

# Web UI & Frontend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-web/src/html_auth.rs](crates/ai-memory-web/src/html_auth.rs)
- [crates/ai-memory-web/src/lib.rs](crates/ai-memory-web/src/lib.rs)
- [crates/ai-memory-web/src/mount.rs](crates/ai-memory-web/src/mount.rs)
- [crates/ai-memory-web/src/routes/index.rs](crates/ai-memory-web/src/routes/index.rs)
- [crates/ai-memory-web/src/routes/mod.rs](crates/ai-memory-web/src/routes/mod.rs)
- [crates/ai-memory-web/templates/projects.html](crates/ai-memory-web/templates/projects.html)

</details>



## Purpose and Scope

This page provides a high-level overview of the read-only web interface and JSON API exposed by `ai-memory` when web services are enabled [crates/ai-memory-web/src/lib.rs:1-8]. While primary agent interactions occur via the Model Context Protocol (MCP) or direct lifecycle hooks, the `ai-memory-web` crate delivers a transparency layer for human developers to audit consolidated knowledge, inspect project state, and query memory via custom frontends [crates/ai-memory-web/src/lib.rs:1-37]().

This is a parent page. Detailed technical specifications are documented in its child pages:
- **[Templates, Routes & Markdown Rendering](#7.1)** — Covers Askama template definitions, route modules (`index`, `project`, `page`, `search`, `statics`, `inbox`, `agents`), Tailwind assets, mount wiring, and the markdown rendering pipeline [crates/ai-memory-web/src/lib.rs:9-32]().
- **[JSON Frontend API (/api/v1)](#7.2)** — Covers the read-only JSON API surface exposed under `/api/v1`, dual-auth models, and HTTPS-via-proxy deployment topologies [crates/ai-memory-web/src/lib.rs:33-37]().

Sources: `[crates/ai-memory-web/src/lib.rs:1-37]()`

---

## High-Level Architecture & Request Flow

The HTTP server is powered by [Axum](https://github.com/tokio-rs/axum) and orchestrated via mount wiring routines in `crates/ai-memory-web/src/mount.rs` [crates/ai-memory-web/src/mount.rs:1-8](). Requests are dispatched to either server-rendered HTML views or the JSON API, both sharing a unified application state (`WebState`) containing a SQLite `ReaderPool` and a versioned filesystem `Wiki` reference [crates/ai-memory-web/src/lib.rs:71-87]().

### Web Subsystem Request Flow
```mermaid
graph TD
    Client["Client Browser / API Client"] --> Router["axum::Router crates/ai-memory-web/src/mount.rs"]
    Router --> SSR["Server-Side Rendering Stack crates/ai-memory-web/src/routes/"]
    Router --> API["JSON Frontend API crates/ai-memory-web/src/routes/api.rs"]
    
    SSR --> WebState["WebState crates/ai-memory-web/src/state.rs"]
    API --> WebState
    
    WebState --> ReaderPool["ai_memory_store::ReaderPool"]
    WebState --> WikiFS["ai_memory_wiki::Wiki"]
```
Sources: `[crates/ai-memory-web/src/mount.rs:1-15](), [crates/ai-memory-web/src/lib.rs:71-87]()`

---

## Templates, Routes & Markdown Rendering

The server-side rendering stack translates database metadata and filesystem markdown files into type-safe HTML using [Askama](https://github.com/djc/askama) templates [crates/ai-memory-web/src/routes/index.rs:6-15](). Route modules handle index cards, project views, individual page reads, FTS5 search queries, mail inboxes, and agent sessions [crates/ai-memory-web/src/lib.rs:9-32](). Markdown content is processed with support for custom wikilinks and strict sanitization.

### Web UI Component Interaction
```mermaid
graph TD
    User["User Browser"] --> Request["HTTP Request"]
    Request --> AxumRouter["axum::Router crates/ai-memory-web/src/mount.rs"]
    
    subgraph Server-Side Rendering
        AxumRouter --> IndexRoute["/ crates/ai-memory-web/src/routes/index.rs"]
        AxumRouter --> ProjectRoute["/w/:ws/:proj crates/ai-memory-web/src/routes/project.rs"]
        AxumRouter --> PageRoute["/w/:ws/:proj/p/*path crates/ai-memory-web/src/routes/page.rs"]
        AxumRouter --> SearchRoute["/search crates/ai-memory-web/src/routes/search.rs"]
        AxumRouter --> StaticRoute["/static/*path crates/ai-memory-web/src/routes/statics.rs"]
    end

    IndexRoute --> ProjectsView["templates::ProjectsView crates/ai-memory-web/src/templates.rs"]
    ProjectRoute --> ProjectView["templates::ProjectView crates/ai-memory-web/src/templates.rs"]
    PageRoute --> PageView["templates::PageView crates/ai-memory-web/src/templates.rs"]
    SearchRoute --> SearchView["templates::SearchView crates/ai-memory-web/src/templates.rs"]

    ProjectsView --> BaseHTML["templates/base.html"]
    ProjectView --> BaseHTML
    PageView --> BaseHTML
    SearchView --> BaseHTML

    BaseHTML --> TailwindCSS["static/tailwind.css"]
    BaseHTML --> LogoPNG["static/logo.png"]

    ProjectsView --> ReaderPool
    ProjectView --> ReaderPool
    PageView --> ReaderPool
    SearchRoute --> ReaderPool

    PageRoute --> WikiFS
```
Sources: `[crates/ai-memory-web/src/lib.rs:9-32](), [crates/ai-memory-web/src/routes/index.rs:1-150](), [crates/ai-memory-web/src/mount.rs:1-25]()`

The `ai-memory-web` crate uses `askama` for server-side rendering, with templates defined in the `templates/` directory [crates/ai-memory-web/templates/projects.html:1-5](). The root project listing and dashboard render summary metrics, capture health statistics, and pending OKF migration notices [crates/ai-memory-web/templates/projects.html:6-86]().

For detailed documentation on routing modules, Askama view models, Tailwind styling assets, prefix normalization, and markdown parsing, see **[Templates, Routes & Markdown Rendering](#7.1)**.

Sources: `[crates/ai-memory-web/src/lib.rs:1-45](), [crates/ai-memory-web/templates/projects.html:1-86](), [crates/ai-memory-web/src/routes/index.rs:1-150]()`

---

## JSON Frontend API (`/api/v1`)

The `/api/v1` namespace provides a strictly read-only JSON interface for querying workspaces, projects, page metadata, full markdown contents, back-links, and search results [crates/ai-memory-web/src/lib.rs:33-37](). Mutating operations are deliberately excluded from this surface; all writes must route through administrative endpoints or MCP tools [crates/ai-memory-web/src/lib.rs:33-37](). The authentication model supports both human session mechanisms and machine Bearer tokens via Axum extractors and middleware [crates/ai-memory-web/src/routes/mod.rs:38-115]().

For detailed endpoint schemas, error models, and HTTPS reverse-proxy deployment guidance, see **[JSON Frontend API (/api/v1)](#7.2)**.

Sources: `[crates/ai-memory-web/src/lib.rs:33-37](), [crates/ai-memory-web/src/routes/mod.rs:38-115]()`

---

# Page: Templates, Routes & Markdown Rendering

# Templates, Routes & Markdown Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-consolidate/src/types.rs](crates/ai-memory-consolidate/src/types.rs)
- [crates/ai-memory-store/src/dashboard.rs](crates/ai-memory-store/src/dashboard.rs)
- [crates/ai-memory-web/src/html_auth.rs](crates/ai-memory-web/src/html_auth.rs)
- [crates/ai-memory-web/src/markdown.rs](crates/ai-memory-web/src/markdown.rs)
- [crates/ai-memory-web/src/mount.rs](crates/ai-memory-web/src/mount.rs)
- [crates/ai-memory-web/src/recall.rs](crates/ai-memory-web/src/recall.rs)
- [crates/ai-memory-web/src/routes/api.rs](crates/ai-memory-web/src/routes/api.rs)
- [crates/ai-memory-web/src/routes/inbox.rs](crates/ai-memory-web/src/routes/inbox.rs)
- [crates/ai-memory-web/src/routes/index.rs](crates/ai-memory-web/src/routes/index.rs)
- [crates/ai-memory-web/src/routes/page.rs](crates/ai-memory-web/src/routes/page.rs)
- [crates/ai-memory-web/src/routes/project.rs](crates/ai-memory-web/src/routes/project.rs)
- [crates/ai-memory-web/src/routes/search.rs](crates/ai-memory-web/src/routes/search.rs)
- [crates/ai-memory-web/src/templates.rs](crates/ai-memory-web/src/templates.rs)
- [crates/ai-memory-web/src/views.rs](crates/ai-memory-web/src/views.rs)
- [crates/ai-memory-web/static/tailwind.css](crates/ai-memory-web/static/tailwind.css)
- [crates/ai-memory-web/templates/base.html](crates/ai-memory-web/templates/base.html)
- [crates/ai-memory-web/templates/inbox.html](crates/ai-memory-web/templates/inbox.html)
- [crates/ai-memory-web/templates/page.html](crates/ai-memory-web/templates/page.html)
- [crates/ai-memory-web/templates/project.html](crates/ai-memory-web/templates/project.html)
- [crates/ai-memory-web/templates/projects.html](crates/ai-memory-web/templates/projects.html)
- [crates/ai-memory-web/templates/search.html](crates/ai-memory-web/templates/search.html)
- [crates/ai-memory-web/tests/suite/recall_trace.rs](crates/ai-memory-web/tests/suite/recall_trace.rs)
- [crates/ai-memory-web/tests/suite/routes.rs](crates/ai-memory-web/tests/suite/routes.rs)
- [crates/ai-memory-wiki/Cargo.toml](crates/ai-memory-wiki/Cargo.toml)
- [crates/ai-memory-wiki/src/lib.rs](crates/ai-memory-wiki/src/lib.rs)
- [crates/ai-memory-wiki/src/markdown.rs](crates/ai-memory-wiki/src/markdown.rs)
- [docs/features.md](docs/features.md)
- [docs/frontend-api.md](docs/frontend-api.md)
- [docs/typed-edges.md](docs/typed-edges.md)

</details>



## Purpose & Scope
This page details the implementation of the read-only web browser and Server-Side Rendering (SSR) pipeline within the `ai-memory-web` crate (`[crates/ai-memory-web/src/lib.rs:1-67]()`). It covers the `askama` template architecture, route module wiring (`index`, `project`, `page`, `search`, `pending`, `inbox`, `agents`, `statics`), mount prefix normalisation and base-path injection (`[crates/ai-memory-web/src/mount.rs:49-87]()`), Tailwind CSS styling (`[crates/ai-memory-web/static/tailwind.css:1]()`), recall trace rendering (`[crates/ai-memory-web/src/routes/search.rs:1-169]()`), and the `pulldown-cmark` markdown rendering pipeline (`[crates/ai-memory-web/src/markdown.rs:1-48]()`) featuring custom `[[wikilink]]` preprocessing and scope resolution.

Sources:
- `[crates/ai-memory-web/src/lib.rs:1-67]()`
- `[crates/ai-memory-web/src/mount.rs:49-87]()`
- `[crates/ai-memory-web/static/tailwind.css:1]()`
- `[crates/ai-memory-web/src/routes/search.rs:1-169]()`
- `[crates/ai-memory-web/src/markdown.rs:1-48]()`

---

## 1. Route Architecture & Mounting

The web subsystem exposes a read-only HTTP interface designed to run alongside the MCP transport on a single server instance. Routes are assembled via `[crates/ai-memory-web/src/routes/mod.rs:1-44]()` and can be mounted under a custom prefix or at the host root via `[crates/ai-memory-web/src/mount.rs:49-87]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "WebBrowserClient" -->|"HTTP GET Request"| "RouteMounting"
    end

    subgraph "CodeEntitySpace"
        "RouteMounting" -->|"Router Nesting"| router["ai_memory_web::mount::normalize_prefix"]
        router -->|"Build Router"| buildRoute["ai_memory_web::mount"]
        buildRoute -->|"Route Handlers"| handlersIndex["ai_memory_web::routes::index"]
        buildRoute -->|"Route Handlers"| handlersProject["ai_memory_web::routes::project"]
        buildRoute -->|"Route Handlers"| handlersPage["ai_memory_web::routes::page"]
        buildRoute -->|"Route Handlers"| handlersSearch["ai_memory_web::routes::search"]
        buildRoute -->|"Route Handlers"| handlersStatics["ai_memory_web::routes::statics"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 1: Route mounting and request flow from natural language concepts to Axum routing modules.*

Sources:
- `[crates/ai-memory-web/src/routes/mod.rs:1-44]()`
- `[crates/ai-memory-web/src/mount.rs:49-87]()`

---

## 2. Route Modules & Handlers

The `routes` directory splits HTTP handlers into distinct operational concerns:

*   **Index (`index.rs`)**: Handles `GET /` by querying project statistics and rendering card components (`[crates/ai-memory-web/tests/suite/routes.rs:123-158]()`). It also inspects backup receipts for the migration explainer dialog.
*   **Project (`project.rs`)**: Handles `GET /w/:workspace/:project`, building a hierarchical folder tree of knowledge pages and system pages, alongside recent activity lists and mailbox message previews (`[crates/ai-memory-web/templates/project.html:1-80](), [crates/ai-memory-web/tests/suite/routes.rs:161-205]()`).
*   **Page (`page.rs`)**: Handles `GET /w/:workspace/:project/p/*path`. It loads page metadata from SQLite (`[crates/ai-memory-web/src/routes/page.rs:49-58]()`), fetches the markdown document from the wiki store (`[crates/ai-memory-web/src/routes/page.rs:65-71]()`), strips leading H1 tags to prevent duplication in templates (`[crates/ai-memory-web/src/routes/page.rs:76-80]()`), and falls back to a namespace directory listing if the path matches a folder prefix (`[crates/ai-memory-web/src/routes/page.rs:54-55]()`).
*   **Search (`search.rs`)**: Handles `GET /search?q=…` by executing FTS5 queries against the reader pool and formatting search hit view-models (`[crates/ai-memory-web/src/routes/search.rs:79-169]()`). When `explain=1` is provided, it embeds the recall trace containing per-hit stream ranks, raw scores, RRF contributions, authority, and timings.
*   **Pending / Inbox / Agents**: Admin-gated views for pending auto-improvement proposals (`[docs/frontend-api.md:74-80]()`), project mailboxes (`[crates/ai-memory-web/templates/project.html:46-79]()`), and agent capability summaries (`[crates/ai-memory-web/templates/project.html:81-84]()`).
*   **Statics (`statics.rs`)**: Serves embedded static assets including `tailwind.css`, logos, and favicons.

Sources:
- `[crates/ai-memory-web/tests/suite/routes.rs:123-205]()`
- `[crates/ai-memory-web/src/routes/page.rs:49-80]()`
- `[crates/ai-memory-web/src/routes/search.rs:79-169]()`
- `[crates/ai-memory-web/templates/project.html:1-84]()`
- `[docs/frontend-api.md:74-80]()`

---

## 3. Askama Templates & View-Models

Server-side rendering relies on type-safe `askama` templates declared in `[crates/ai-memory-web/src/templates.rs:1-191]()`. Each view struct implements the `askama::Template` trait and maps view-models to HTML templates.

### URL Helper Functions
Templates construct links using relative paths that resolve against injected `<base href>` tags:
*   `project_href(workspace, project)` produces `w/{ws}/{proj}` (`[crates/ai-memory-web/src/templates.rs:21-27]`).
*   `page_href(workspace, project, path)` produces `w/{ws}/{proj}/p/{path}` with segment-by-segment percent encoding (`[crates/ai-memory-web/src/templates.rs:31-37]()`).
*   `humanize(iso)` converts ISO-8601 timestamps into relative strings like "3 hours ago" or "just now" (`[crates/ai-memory-web/src/templates.rs:155-188]()`).

Sources:
- `[crates/ai-memory-web/src/templates.rs:1-191]()`

---

## 4. Markdown Renderer & Wikilinks Pipeline

The markdown rendering pipeline (`[crates/ai-memory-web/src/markdown.rs:1-48]()`) converts raw markdown bodies into sanitised HTML using `pulldown-cmark`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    "RawMarkdownWithWikilinks" -->|"Unsafe Markdown Source"| "MarkdownPreprocessing"
    end

    subgraph "CodeEntitySpace"
    "MarkdownPreprocessing" -->|"Preprocess Wikilinks"| prep["ai_memory_web::markdown::preprocess_wikilinks"]
    prep -->|"Configure Parser"| parser["pulldown_cmark::Parser::new_ext"]
    parser -->|"Sanitize Events"| sanitize["ai_memory_web::markdown::sanitize_event"]
    sanitize -->|"Emit HTML"| html["pulldown_cmark::html::push_html"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 2: Markdown preprocessing, parsing, and sanitization pipeline bridging raw input to safe HTML.*

### Key Functions
*   `render_document(body, workspace, project)`: Enables GFM extensions (tables, footnotes, strikethrough, task lists, smart punctuation), preprocesses wikilinks, and pushes events through a sanitiser (`[crates/ai-memory-web/src/markdown.rs:29-48]()`).
*   `preprocess_wikilinks(body, workspace, project)`: Scans non-code text runs (skipping fenced code blocks, indented blocks, and inline backticks) to convert `[[target]]`, `[[target|label]]`, and cross-project scopes into standard markdown links (`[crates/ai-memory-web/src/markdown.rs:166-170]()`).
*   `scope_relative_link(dest, workspace, project)`: Rewrites internal relative page paths to absolute project-scoped URLs under the web mount (`[crates/ai-memory-web/src/markdown.rs:111-164]()`).

Sources:
- `[crates/ai-memory-web/src/markdown.rs:1-170]()`

---

## 5. Tailwind CSS & Asset Management

The web interface is styled using a compiled Tailwind CSS v3.4 stylesheet (`[crates/ai-memory-web/static/tailwind.css:1]()`). Theme adaptation between light and dark modes is handled natively by browser color-scheme preferences (`prefers-color-scheme`) via Tailwind utility classes embedded in the base layout. Static assets are compiled directly into the binary using Rust's `include_bytes!` macro within the statics route handler.

Sources:
- `[crates/ai-memory-web/static/tailwind.css:1]()`

---

# Page: JSON Frontend API (/api/v1)

# JSON Frontend API (/api/v1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/tests/suite/cross_origin_e2e.rs](crates/ai-memory-cli/tests/suite/cross_origin_e2e.rs)
- [crates/ai-memory-core/src/message.rs](crates/ai-memory-core/src/message.rs)
- [crates/ai-memory-store/tests/suite/agent_messages.rs](crates/ai-memory-store/tests/suite/agent_messages.rs)
- [crates/ai-memory-web/src/recall.rs](crates/ai-memory-web/src/recall.rs)
- [crates/ai-memory-web/src/routes/agents.rs](crates/ai-memory-web/src/routes/agents.rs)
- [crates/ai-memory-web/src/routes/api.rs](crates/ai-memory-web/src/routes/api.rs)
- [crates/ai-memory-web/src/routes/page.rs](crates/ai-memory-web/src/routes/page.rs)
- [crates/ai-memory-web/src/routes/project.rs](crates/ai-memory-web/src/routes/project.rs)
- [crates/ai-memory-web/src/routes/search.rs](crates/ai-memory-web/src/routes/search.rs)
- [crates/ai-memory-web/src/routes/session.rs](crates/ai-memory-web/src/routes/session.rs)
- [crates/ai-memory-web/src/templates.rs](crates/ai-memory-web/src/templates.rs)
- [crates/ai-memory-web/static/tailwind.css](crates/ai-memory-web/static/tailwind.css)
- [crates/ai-memory-web/templates/base.html](crates/ai-memory-web/templates/base.html)
- [crates/ai-memory-web/templates/page.html](crates/ai-memory-web/templates/page.html)
- [crates/ai-memory-web/templates/project.html](crates/ai-memory-web/templates/project.html)
- [crates/ai-memory-web/templates/search.html](crates/ai-memory-web/templates/search.html)
- [crates/ai-memory-web/tests/suite/operations.rs](crates/ai-memory-web/tests/suite/operations.rs)
- [crates/ai-memory-web/tests/suite/recall_trace.rs](crates/ai-memory-web/tests/suite/recall_trace.rs)
- [crates/ai-memory-web/tests/suite/routes.rs](crates/ai-memory-web/tests/suite/routes.rs)
- [docs/deploy.md](docs/deploy.md)
- [docs/frontend-api.md](docs/frontend-api.md)
- [docs/https-via-proxy.md](docs/https-via-proxy.md)
- [docs/security.md](docs/security.md)
- [docs/testing-dashboard.md](docs/testing-dashboard.md)
- [scripts/check-dashboard-core-mutations.py](scripts/check-dashboard-core-mutations.py)
- [tests/e2e/web_dashboard_browser.mjs](tests/e2e/web_dashboard_browser.mjs)
- [tests/e2e/web_dashboard_mutations.mjs](tests/e2e/web_dashboard_mutations.mjs)

</details>



The JSON Frontend API provides a read-only, structured interface (`/api/v1/*`) for third-party frontends, custom single-page applications (SPAs), and analytics clients, activated when the server runs with `--enable-web`. This reference details the architectural boundaries, authentication mechanisms, error models, caching semantics, endpoint implementations in `crates/ai-memory-web/src/routes/api.rs`, and HTTPS-via-proxy deployment guidance sourced from `docs/https-via-proxy.md` and `docs/frontend-api.md`.

---

## 1. Architectural Boundaries & Read-Only Invariant

The `/api/v1` endpoint surface is strictly read-only by construction [docs/frontend-api.md:10-16](). Handler functions do not invoke state-mutating writer operations. All data mutations (e.g., writing pages, running sweeps, consolidation, handoffs) must be directed through the `/admin/*` routes or through Model Context Protocol (MCP) tools [docs/frontend-api.md:14](). Furthermore, the crate configuration forbids write operations and destructive methods anywhere within the web crate [docs/frontend-api.md:14]().

When `--web-ui-dir` is active, SPAs can be hosted at `/web` (or a custom `--web-slug`) on the same origin as the API, sharing the same session cookie and security boundaries [docs/frontend-api.md:15]().

```mermaid
graph TD
    ClientRequest["Client API Request"] --> HttpRoute["HTTP GET /api/v1/*"]
    HttpRoute --> ApiRouter["ai_memory_web::routes::api::build(state: Arc<WebState>)"]
    ApiRouter --> Workspaces["ai_memory_web::routes::api::workspaces_handler()"]
    ApiRouter --> Projects["ai_memory_web::routes::api::projects_handler()"]
    ApiRouter --> Pages["ai_memory_web::routes::api::pages_handler()"]
    ApiRouter --> PageDetail["ai_memory_web::routes::api::page_handler()"]
    ApiRouter --> Graph["ai_memory_web::routes::api::graph_handler()"]
    Workspaces --> ReaderPool["ai_memory_store::ReaderPool"]
    Projects --> ReaderPool
    Pages --> ReaderPool
    PageDetail --> ReaderPool
    Graph --> ReaderPool

    style ClientRequest fill:none,stroke:#000,stroke-width:2px
    style HttpRoute fill:none,stroke:#000,stroke-width:2px
    style ApiRouter fill:none,stroke:#000,stroke-width:2px
    style Workspaces fill:none,stroke:#000,stroke-width:2px
    style Projects fill:none,stroke:#000,stroke-width:2px
    style Pages fill:none,stroke:#000,stroke-width:2px
    style PageDetail fill:none,stroke:#000,stroke-width:2px
    style Graph fill:none,stroke:#000,stroke-width:2px
    style ReaderPool fill:none,stroke:#000,stroke-width:2px
```

Sources: [docs/frontend-api.md:10-16](), [crates/ai-memory-web/src/routes/api.rs:30-93]()

---

## 2. Authentication & Security Model

`/api/v1/*` and `/admin/*` employ a dual-auth architecture supporting both human operators and machine-level agents [docs/frontend-api.md:40-54]():

*   **Human Operators:** Authenticate via `POST /auth/login` [docs/frontend-api.md:42-45](). The engine sets an `HttpOnly`, `SameSite=Strict` `ai_memory_session` cookie plus a readable `ai_memory_csrf` cookie [docs/frontend-api.md:42-45](). Browser mutations must duplicate the CSRF cookie value into the `X-CSRF-Token` header [docs/frontend-api.md:42-45]().
*   **Machine Clients:** Authenticate using `Authorization: Bearer <token>` headers [docs/frontend-api.md:46-48](). The static `AI_MEMORY_AUTH_TOKEN` grants root authority, while native `aim_` API keys operate at user level [docs/frontend-api.md:46-48](). Bearer tokens never authenticate `/auth/*` endpoints [docs/frontend-api.md:47]().
*   **Precedence & Fallbacks:** A recognized Bearer token takes precedence over browser credentials [docs/frontend-api.md:49-50](). Invalid Bearer tokens fail closed rather than falling back [docs/frontend-api.md:49-50]().
*   **DNS-Rebinding Guard:** Any incoming request carrying a disallowed `Host` header receives a `403 Forbidden` status before authentication evaluation occurs [docs/frontend-api.md:55]().

```mermaid
graph TD
    WebRequest["Incoming HTTP Request"] --> HostCheck["DNS-Rebinding Host Check"]
    HostCheck --> AuthPrecedence{"Auth Type?"}
    AuthPrecedence -->|Bearer Token| BearerEval["ai_memory_mcp::auth::require_bearer"]
    AuthPrecedence -->|Cookie / Session| HumanEval["POST /auth/login Session Validation"]
    BearerEval --> ReaderAccess["Reader Access Granted / Denied"]
    HumanEval --> CSRFCheck["X-CSRF-Token Verification"]
    CSRFCheck --> ReaderAccess

    style WebRequest fill:none,stroke:#000,stroke-width:2px
    style HostCheck fill:none,stroke:#000,stroke-width:2px
    style AuthPrecedence fill:none,stroke:#000,stroke-width:2px
    style BearerEval fill:none,stroke:#000,stroke-width:2px
    style HumanEval fill:none,stroke:#000,stroke-width:2px
    style CSRFCheck fill:none,stroke:#000,stroke-width:2px
    style ReaderAccess fill:none,stroke:#000,stroke-width:2px
```

Sources: [docs/frontend-api.md:40-54](), [crates/ai-memory-web/src/routes/api.rs:122-135]()

---

## 3. Error Model & Caching

### Error Responses
All error conditions return a JSON payload with a consistent structure and appropriate HTTP status codes:

```json
{ "error": "human-readable message" }
```

| HTTP Status | Condition |
| --- | --- |
| `400 Bad Request` | Invalid query parameters, malformed scope pairs, or missing required fields. |
| `401 Unauthorized` | Missing, expired, or invalid human session cookie or machine Bearer token. |
| `403 Forbidden` | Host header fails allowlist check, CSRF token mismatch, or lacking capability. |
| `404 Not Found` | Requested workspace, project, or page does not exist on disk or in the store. |
| `429 Too Many Requests` | Login/recovery rate limit or password-KDF queue saturation. |
| `500 Internal Server Error` | Reader pool or SQLite retrieval failure. Details are logged server-side rather than leaked to clients. |

### Caching Headers
Successful responses utilize helper functions `with_cache` and `with_no_store` defined in `crates/ai-memory-web/src/routes/api.rs` to control browser and intermediary caching behavior [crates/ai-memory-web/src/routes/api.rs:99-120]():
*   **`LIST_CACHE_MAX_AGE` (30s):** Applied to workspace lists, search summaries, and general listings via `with_cache` [crates/ai-memory-web/src/routes/api.rs:23](), [crates/ai-memory-web/src/routes/api.rs:99-105]().
*   **`PAGES_LIST_CACHE_MAX_AGE` (60s):** Applied to project page lists [crates/ai-memory-web/src/routes/api.rs:25]().
*   **`PAGE_CACHE_MAX_AGE` (300s):** Applied to individual page reads [crates/ai-memory-web/src/routes/api.rs:27]().
*   **`with_no_store`:** Applied to requests sensitive to session identity or containing owner-scoped prompt text [crates/ai-memory-web/src/routes/api.rs:113-120]().

Sources: [crates/ai-memory-web/src/routes/api.rs:23-120](), [docs/frontend-api.md:63-81]()

---

## 4. Endpoint Reference

All endpoints accept requests under the `/api/v1/` prefix [crates/ai-memory-web/src/routes/api.rs:30-93]().

### Workspaces & Projects
*   `GET /api/v1/workspaces`: Returns a summary list of all workspaces with aggregated statistics via `workspaces_handler` [crates/ai-memory-web/src/routes/api.rs:41](), [crates/ai-memory-web/src/routes/api.rs:122-135]().
*   `GET /api/v1/projects`: Returns projects across all workspaces via `projects_handler` [crates/ai-memory-web/src/routes/api.rs:42]().

### Pages & Search
*   `GET /api/v1/workspaces/{workspace}/projects/{project}/pages`: Lists all unexpired page summaries for a specific project scope via `pages_handler` [crates/ai-memory-web/src/routes/api.rs:44-46]().
*   `GET /api/v1/workspaces/{workspace}/projects/{project}/pages/{*path}`: Reads full page metadata, frontmatter, body markdown, and resolved links/backlinks via `page_handler` [crates/ai-memory-web/src/routes/api.rs:47-50]().
*   `GET /api/v1/search` / `POST /api/v1/search`: Executes FTS5 search queries across global or scoped indexes via `search_handler` and `search_post_handler` [crates/ai-memory-web/src/routes/api.rs:52-54]().

### Graphs & Briefings
*   `GET /api/v1/graph`: Returns cross-project entity links and dependency edges via `graph_handler` [crates/ai-memory-web/src/routes/api.rs:87](), [crates/ai-memory-web/src/routes/api.rs:145-176]().
*   `GET /api/v1/workspaces/{workspace}/projects/{project}/graph`: Returns in-project link graphs via `project_graph_handler` [crates/ai-memory-web/src/routes/api.rs:89-91]().
*   `GET /api/v1/workspaces/{workspace}/projects/{project}/briefing`: Returns briefing snapshots via `briefing_handler` [crates/ai-memory-web/src/routes/api.rs:64-66]().

Sources: [crates/ai-memory-web/src/routes/api.rs:30-93]()

---

## 5. HTTPS-via-Proxy Deployment Guidance

Because `ai-memory` does not terminate TLS natively by design, deployments exposed to local networks or the internet require an external reverse proxy (e.g., Caddy, nginx, Cloudflare Tunnel) to encrypt traffic and protect credentials and session cookies [docs/https-via-proxy.md:1-9]().

```mermaid
graph TD
    Client["External Client Request"] --> Proxy["TLS Terminator Caddy / Nginx"]
    Proxy --> AllowList["AI_MEMORY_ALLOWED_HOSTS Validation"]
    AllowList --> BindListener["AI_MEMORY_BIND Listener"]
    BindListener --> WebState["ai_memory_web::state::WebState"]

    style Client fill:none,stroke:#000,stroke-width:2px
    style Proxy fill:none,stroke:#000,stroke-width:2px
    style AllowList fill:none,stroke:#000,stroke-width:2px
    style BindListener fill:none,stroke:#000,stroke-width:2px
    style WebState fill:none,stroke:#000,stroke-width:2px
```

### Proxy Configuration Checklist
When fronting `ai-memory` with a reverse proxy, ensure the following parameters are correctly configured:
1.  **Allowed Hosts:** Set `AI_MEMORY_ALLOWED_HOSTS` to include your public domain so the DNS-rebinding guard permits forwarded requests [docs/https-via-proxy.md:126-134]().
2.  **Secure Cookies:** When human authentication is enabled on non-loopback listeners, set `AI_MEMORY_AUTH__SECURE_COOKIE=true` as an explicit signal that a trusted HTTPS proxy terminates TLS [docs/https-via-proxy.md:38-41]().
3.  **Subpath Hosting:** If hosting under a subpath (e.g., `/wiki`), configure `AI_MEMORY_BASE_PATH=/wiki` and preserve the prefix in your proxy pass [docs/https-via-proxy.md:136-155]().

Sources: [docs/https-via-proxy.md:1-165]()

---

# Page: Deployment & Operations

# Deployment & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.md](.github/ISSUE_TEMPLATE/bug.md)
- [.github/ISSUE_TEMPLATE/feature.md](.github/ISSUE_TEMPLATE/feature.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.mailmap](.mailmap)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [bin/ai-memory](bin/ai-memory)
- [bin/ai-memory.ps1](bin/ai-memory.ps1)
- [crates/ai-memory-cli/tests/suite/cross_origin_e2e.rs](crates/ai-memory-cli/tests/suite/cross_origin_e2e.rs)
- [crates/ai-memory-cli/tests/suite/packaging.rs](crates/ai-memory-cli/tests/suite/packaging.rs)
- [docs/deploy.md](docs/deploy.md)
- [docs/https-via-proxy.md](docs/https-via-proxy.md)
- [docs/security.md](docs/security.md)
- [scripts/check-native-packaging.sh](scripts/check-native-packaging.sh)
- [scripts/install-git-hooks.sh](scripts/install-git-hooks.sh)
- [scripts/install-hooks.sh](scripts/install-hooks.sh)
- [tests/wrapper_upgrade.sh](tests/wrapper_upgrade.sh)

</details>



This section provides an overview of the deployment strategies, security architecture, and operational maintenance for `ai-memory`. As a single-binary Rust application, `ai-memory` is designed to be portable, moving easily between a local developer machine, systemd/launchd native services, and remote homelab environments.

This is a **PARENT** page. Deep technical implementation details are delegated to its child pages:
- **Docker & Native Packaging**: See [Docker & Native Packaging](#8.1) for multi-stage Dockerfile targets, compose files, shell wrappers (`bin/ai-memory`, `bin/ai-memory.ps1`), AUR packages, and systemd/launchd configs.
- **Security & Privacy Model**: See [Security & Privacy Model](#8.2) for network loopback binding, bearer tokens, host allowlisting, web basic auth, and privacy scrubbing.
- **CI/CD and Release Process**: See [CI/CD and Release Process](#8.3) for GitHub Actions workflows, cross-compilation, Nix flakes, and AUR sync.
- **Lifecycle Ops & Migrations**: See [Lifecycle Ops & Migrations](#8.4) for pre-migration snapshots, database/wiki migrations, backups, and graceful shutdown handlers.

---

## Deployment Options

`ai-memory` supports multiple deployment modes tailored to different operational requirements:

1.  **Native Binary**: Running the compiled Rust binary directly. Built natively using Cargo, via the reproducible Nix flake [`flake.nix:1-120`](), or packaged for Arch Linux via AUR [`packaging/aur/PKGBUILD:1-81`]() and [`packaging/aur/PKGBUILD-bin:1-55`]().
2.  **Docker (Local & Containerized)**: Using container wrappers like `bin/ai-memory` [`bin/ai-memory:1-25`]() and `bin/ai-memory.ps1` [`bin/ai-memory.ps1:1-13`]() to mount local volumes and expose the Model Context Protocol (MCP) server.
3.  **Homelab (Remote Server)**: Deploying a long-lived containerized server on a remote LAN host with persistent volumes and reverse-proxy TLS termination [`docs/deploy.md:1-127`]().

### Native Execution vs. Containerization

| Feature | Native Binary | Docker / Homelab |
| :--- | :--- | :--- |
| **Persistence** | `~/.local/share/ai-memory` | Docker Volume (`ai-memory-data`) |
| **Networking** | `127.0.0.1:49374` | `0.0.0.0:49374` (Inside container namespace) |
| **Update Path** | `cargo install` / `nix profile upgrade` | `ai-memory upgrade` wrapper [`bin/ai-memory:11-12`]() |
| **Service Integration** | systemd / launchd units [`packaging/systemd/ai-memory.service:1-40`](), [`packaging/systemd/ai-memory-user.service:1-40`]() | Docker compose service [`docs/deploy.md:28-30`]() |

For full setup guides, configuration files, and wrapper scripts, see [Docker & Native Packaging](#8.1).

Sources: [`bin/ai-memory:1-25`](), [`bin/ai-memory.ps1:1-13`](), [`flake.nix:1-120`](), [`packaging/aur/PKGBUILD:1-81`](), [`docs/deploy.md:1-50`](), [`packaging/systemd/ai-memory.service:1-40`](), [`packaging/systemd/ai-memory-user.service:1-40`]()

---

## Security Model

The security architecture of `ai-memory` follows the principle of least privilege, protecting sensitive developer knowledge across local and networked boundaries.

### Network Isolation & Authentication
By default, the server binds strictly to the loopback interface (`127.0.0.1`), preventing external access. When deployed across a LAN or exposed via containers, it enforces a **Bearer Token** verification header [`docs/deploy.md:74-105`]() and uses host allowlists (`AI_MEMORY_ALLOWED_HOSTS`) to mitigate DNS rebinding vectors.

### Data Privacy & Sanitization
Incoming hook payloads and agent interactions pass through privacy filtering layers before being indexed or written to the SQLite store and Markdown wiki. On Unix systems, application directories are initialized with strict `0700` permissions to isolate runtime artifacts.

### Code Entity Space: Security Middleware

```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Request" --> "Authentication Check"
        "Authentication Check" --> "Privacy Scrubbing"
    end

    subgraph "Code Entity Space"
        Request[Request] --> AuthMiddleware[AuthMiddleware]
        AuthMiddleware -- "Validates AI_MEMORY_AUTH_TOKEN" --> Sanitizer[Sanitizer]
        Sanitizer -- "Strips PII and Secrets" --> WriterHandle[WriterHandle]
    end
```

For detailed threat models, cryptographic token checks, and environment configurations, see [Security & Privacy Model](#8.2).

Sources: [`docs/deploy.md:74-105`]()

---

## Operational Maintenance

`ai-memory` is engineered for resilient background operation, supporting self-contained state recovery, automated sweeps, and signal-safe process management.

### Automated Tasks & Health Checks
*   **Memory Decay & Sweep**: Background maintenance runs execute the `forget-sweep` routine, pruning ephemeral episodic data while preserving pinned semantic pages.
*   **Process Lifecycle**: The server handles `SIGINT` and `SIGTERM` signals explicitly, bounding shutdown times to drain in-flight storage transactions rather than forcing hard `SIGKILL` termination.

### Backup & Recovery
Because Markdown files inside the git-versioned wiki act as the ultimate source of truth alongside the derived SQLite index, standard filesystem backups or version control operations provide a complete recovery path.

### System Health & Maintenance Components

```mermaid
graph LR
    subgraph "Maintenance Jobs"
        memory_forget_sweep["memory_forget_sweep (CLI)"]
        memory_status["memory_status (CLI)"]
        ai_memory_backup["ai-memory backup (CLI)"]
    end

    subgraph "Code Entities"
        DecayEngine[DecayEngine]
        HealthCheckCmd[HealthCheckCmd]
        SqliteOnlineBackup[SqliteOnlineBackup]
        WikiSourceOfTruth[WikiSourceOfTruth]
    end

    memory_forget_sweep --> DecayEngine
    memory_status --> HealthCheckCmd
    ai_memory_backup --> SqliteOnlineBackup
    DecayEngine --> WikiSourceOfTruth
    SqliteOnlineBackup --> WikiSourceOfTruth
```

For operational runbooks, backup scripts, and migration instructions, see [Lifecycle Ops & Migrations](#8.4).

Sources: [`docs/deploy.md:140-150`]()

---

## Release & CI/CD

The project utilizes automated workflows for testing, packaging, and publishing:
*   **CI Validation**: GitHub Actions workflows like `nix.yml` validate formatting, run unit and integration suites, and enforce deny policies for dependencies and licenses.
*   **Cross-Compilation & Publishing**: Release pipelines compile multi-architecture binaries (`x86_64`, `aarch64`), publish container images, and sync PKGBUILD definitions to the Arch User Repository (AUR).
*   **Reproducible Builds**: The repository includes a `flake.nix` configuration ensuring hermetic builds via Nix [`flake.nix:1-120`]().

For details on release automation, workflows, and contribution guidelines, see [CI/CD and Release Process](#8.3).

Sources: [`flake.nix:1-120`](), [`packaging/aur/PKGBUILD:1-81`]()

---

# Page: Docker & Native Packaging

# Docker & Native Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug.md](.github/ISSUE_TEMPLATE/bug.md)
- [.github/ISSUE_TEMPLATE/feature.md](.github/ISSUE_TEMPLATE/feature.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/nix.yml](.github/workflows/nix.yml)
- [.mailmap](.mailmap)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [bin/ai-memory](bin/ai-memory)
- [bin/ai-memory.ps1](bin/ai-memory.ps1)
- [companions/ai-memory-macos/Sources/AIMemoryMenu/AppModel.swift](companions/ai-memory-macos/Sources/AIMemoryMenu/AppModel.swift)
- [companions/ai-memory-macos/Sources/AIMemoryMenu/MenuBarView.swift](companions/ai-memory-macos/Sources/AIMemoryMenu/MenuBarView.swift)
- [companions/ai-memory-macos/Sources/AIMemoryMenu/SettingsView.swift](companions/ai-memory-macos/Sources/AIMemoryMenu/SettingsView.swift)
- [companions/ai-memory-macos/Sources/AIMemoryMenuCore/ServerLog.swift](companions/ai-memory-macos/Sources/AIMemoryMenuCore/ServerLog.swift)
- [companions/ai-memory-macos/Sources/AIMemoryMenuCore/TokenStore.swift](companions/ai-memory-macos/Sources/AIMemoryMenuCore/TokenStore.swift)
- [companions/ai-memory-macos/Tests/AIMemoryMenuTests/DataDirTokenTests.swift](companions/ai-memory-macos/Tests/AIMemoryMenuTests/DataDirTokenTests.swift)
- [companions/ai-memory-macos/Tests/AIMemoryMenuTests/ServerLogTests.swift](companions/ai-memory-macos/Tests/AIMemoryMenuTests/ServerLogTests.swift)
- [crates/ai-memory-cli/src/commands/upgrade.rs](crates/ai-memory-cli/src/commands/upgrade.rs)
- [crates/ai-memory-cli/src/lib.rs](crates/ai-memory-cli/src/lib.rs)
- [crates/ai-memory-cli/tests/suite/packaging.rs](crates/ai-memory-cli/tests/suite/packaging.rs)
- [crates/ai-memory-cli/tests/suite/upgrade_e2e.rs](crates/ai-memory-cli/tests/suite/upgrade_e2e.rs)
- [crates/ai-memory-wiki/clippy.toml](crates/ai-memory-wiki/clippy.toml)
- [crates/ai-memory-wiki/src/atomic.rs](crates/ai-memory-wiki/src/atomic.rs)
- [docs/macos.md](docs/macos.md)
- [docs/windows.md](docs/windows.md)
- [flake.nix](flake.nix)
- [install.sh](install.sh)
- [nix/nixos-module.nix](nix/nixos-module.nix)
- [nix/settings-options.nix](nix/settings-options.nix)
- [nix/systemd-sandbox.nix](nix/systemd-sandbox.nix)
- [packaging/aur/PKGBUILD](packaging/aur/PKGBUILD)
- [packaging/aur/PKGBUILD-bin](packaging/aur/PKGBUILD-bin)
- [packaging/aur/README.md](packaging/aur/README.md)
- [packaging/aur/ai-memory.install](packaging/aur/ai-memory.install)
- [packaging/systemd/ai-memory-user.service](packaging/systemd/ai-memory-user.service)
- [packaging/systemd/ai-memory.service](packaging/systemd/ai-memory.service)
- [scripts/check-native-packaging.sh](scripts/check-native-packaging.sh)
- [scripts/install-git-hooks.sh](scripts/install-git-hooks.sh)
- [scripts/install-hooks.sh](scripts/install-hooks.sh)
- [scripts/onboarding-acceptance.sh](scripts/onboarding-acceptance.sh)
- [scripts/test-nixos-systemd-container.sh](scripts/test-nixos-systemd-container.sh)
- [tests/install_sh.sh](tests/install_sh.sh)
- [tests/wrapper_upgrade.sh](tests/wrapper_upgrade.sh)

</details>



This page details the deployment and packaging strategies for `ai-memory`, covering Docker containerization, native binary distribution, system-level integration for Linux and macOS, system services, Nix flakes, and platform-specific operational patterns.

---

## Purpose and Scope

The packaging subsystem ensures that `ai-memory` can run reliably across diverse environments—from lightweight containerized homelabs and developer Docker setups to native Linux service integrations (systemd, AUR, RPM, NixOS) and host-native installations on macOS and Windows. 

Sources: [bin/ai-memory:1-5](), [flake.nix:1-15](), [packaging/aur/PKGBUILD:1-15]()

---

## Docker Containerization & Multi-Stage Builds

The container build pipeline leverages a multi-stage `Dockerfile` to produce a secure, minimal runtime image containing the statically-linked Rust binary, runtime configurations, and bundled hook scripts.

### Build and Runtime Stages
1. **Builder Stage**: Utilizes `rust:1.95-slim-bookworm` [docker/Dockerfile:14]() with essential build tools (`pkg-config`, `build-essential`) [docker/Dockerfile:16-18]() to compile the workspace. It compiles the `ai-memory-cli` crate while skipping external tool downloads (e.g., setting `TAILWIND_SKIP=1` to use vendored assets) [docker/Dockerfile:29-32]().
2. **Runtime Stage**: Based on `debian:bookworm-slim` [docker/Dockerfile:34](), installing `ca-certificates` for secure outbound HTTPS communication with LLM providers [docker/Dockerfile:36](). Shipped hook templates are placed under `/usr/local/share/ai-memory/hooks` [docker/Dockerfile:42-46]().

### Security and Runtime Isolation
* **Non-Root User**: Creates a dedicated system user `ai-memory` (UID 1000) to own the `/data` directory [docker/Dockerfile:38-41]().
* **Execution Context**: The container runs under the unprivileged `ai-memory` user context [docker/Dockerfile:71,75,79]().
* **Environment Signaling**: Sets `AI_MEMORY_IN_CONTAINER=1` so the server recognizes that listening on `0.0.0.0` is a container namespace requirement rather than an insecure network exposure [docker/Dockerfile:56-61]().

Sources: [docker/Dockerfile:1-79]()

---

## Docker Thin-Client Wrappers (`bin/ai-memory` & `bin/ai-memory.ps1`)

The wrapper scripts (`bin/ai-memory` for POSIX shells [bin/ai-memory:1-49]() and `bin/ai-memory.ps1` for PowerShell [bin/ai-memory.ps1:1-32]()) allow users to invoke containerized commands as if they were local binaries, bridging the host filesystem with container volumes.

### Key Responsibilities and Intercepts
* **Volume Mounts**: Mounts host directories (e.g., `$HOME` to `/host-home` and current working directories to `/work`) so tools like `bootstrap` can read local source code and `install-hooks` can stage files on the host [bin/ai-memory:2-5](), [bin/ai-memory.ps1:1-10]().
* **Native Command Interception**: Certain subcommands (`run`, `show`, `continue`, `resume`, `workstreams`, `rename-workstream`) require direct host execution because they spawn host agent processes or inspect git checkouts. If `AI_MEMORY_NATIVE_BIN` is provided, the wrapper bypasses Docker and invokes the native client directly [bin/ai-memory:12-17](), [bin/ai-memory.ps1:70-83]().
* **Version Checking**: Performs a best-effort daily background check against Docker Hub digests to alert users of outdated images [bin/ai-memory:49-82]().

```mermaid
graph TD
    User["User: ai-memory run codex --yolo"] --> Wrapper["bin/ai-memory (Shell Script)"]
    Wrapper -- "Inspects AI_MEMORY_NATIVE_BIN" --> NativeCheck{{"Is native binary available?"}}
    NativeCheck -- "Yes" --> NativeExec["Invoke native binary (host PID/CLI)"]
    NativeCheck -- "No" --> DockerFallback["Invoke docker run -v /data:/data"]
    NativeExec --> HostAgent["Spawn host coding agent"]
    DockerFallback --> ContainerServe["Run ai-memory serve inside container"]
```

Sources: [bin/ai-memory:1-166](), [bin/ai-memory.ps1:1-182](), [scripts/check-native-packaging.sh:146-178]()

---

## Docker Compose & Homelab Production

Production deployments utilize `docker-compose` alongside environment files.

### Configuration & Deployment
* **Compose Topology**: Binds the loopback interface (`127.0.0.1:49374:49374`), mounts the persistent `ai-memory-data` volume, and passes configuration via `RUST_LOG` [docker/docker-compose.yml:12-44]().
* **Production Environment**: Secrets and deployment parameters are managed using `.env.production` (derived from `docker/.env.production.example`) [docker/.env.production.example:1-83]() and `bin/deploy.env` [bin/deploy.env.example:6-11]().
* **Deployment Script (`bin/deploy`)**: Enforces multi-architecture safety checks, builds and pushes images, and executes remote container updates via SSH [bin/deploy:73-114]().

Sources: [docker/docker-compose.yml:1-49](), [bin/deploy:1-123](), [docker/.env.production.example:1-83]()

---

## Native Packaging (AUR, RPM, and Release Tarballs)

For non-containerized Linux users, native packages and build scripts target Arch Linux (AUR) and RedHat/Fedora (RPM).

### Packaging Implementation
* **AUR PKGBUILDs**: Provides `ai-memory` (source build using Rust 1.95) [packaging/aur/PKGBUILD:16-61]() and `ai-memory-bin` (prebuilt GitHub release binary) [packaging/aur/PKGBUILD-bin:16-37](). Both install binaries to `/usr/bin`, configuration templates to `/etc/ai-memory/config.toml`, and hook assets to `/usr/share/ai-memory/hooks` [packaging/aur/PKGBUILD:66-75]().
* **Self-Contained Rust Build**: Compilations bundle SQLite statically via `rusqlite`'s `bundled` feature and vendor `libgit2` via `git2`'s `vendored-libgit2` feature, eliminating external system library dependencies [CONTRIBUTING.md:12-15](), [flake.nix:8-10]().
* **CI Packaging Verification**: The script `scripts/check-native-packaging.sh` validates systemd unit syntax, sysusers/tmpfiles rules, PKGBUILD `.SRCINFO` generation, and wrapper routing against temporary alternate roots without mutating host state [scripts/check-native-packaging.sh:1-181]().

```mermaid
graph TD
    Tag["GitHub Release Tag vX.Y.Z"] --> ReleaseWorkflow["release.yml Workflow"]
    ReleaseWorkflow --> UpdatePKGBUILD["Update AUR PKGBUILD & PKGBUILD-bin"]
    UpdatePKGBUILD --> GenerateSrcInfo["Generate .SRCINFO via makepkg"]
    GenerateSrcInfo --> PushAUR["Push to AUR Repository"]
    PushAUR --> UserInstall["User runs: yay -S ai-memory-bin"]
    UserInstall --> SystemPath["Install binary to /usr/bin, config to /etc"]
    SystemPath --> ServiceStart["Start systemd ai-memory.service"]
```

Sources: [packaging/aur/PKGBUILD:1-80](), [packaging/aur/PKGBUILD-bin:1-54](), [scripts/check-native-packaging.sh:1-181](), [CONTRIBUTING.md:12-15]()

---

## System Services: systemd and launchd

### Systemd (Linux)
* **System Service (`ai-memory.service`)**: Runs system-wide, utilizing `/var/lib/ai-memory` for persistent data and `/etc/ai-memory/config.toml` under a dedicated `ai-memory` user [packaging/systemd/ai-memory.service:1-24]().
* **User Service (`ai-memory-user.service`)**: Runs per-user under `~/.local/share/ai-memory` and `~/.config/ai-memory/config.toml` [packaging/systemd/ai-memory-user.service:1-15]().
* **Helper Configurations**: Backed by `packaging/sysusers/ai-memory.conf` and `packaging/tmpfiles/ai-memory.conf` to bootstrap runtime users and storage directories securely [packaging/sysusers/ai-memory.conf:1](), [packaging/tmpfiles/ai-memory.conf:1]().

### Launchd (macOS)
* **LaunchAgent Plist**: Defined in `packaging/launchd/com.github.akitaonrails.ai-memory.plist`, utilizing literal paths (no tilde or environment expansion) and setting `ProcessType` to `Interactive` to prevent launchd from throttling CPU/IO budgets required by the hook ingress pipeline [crates/ai-memory-cli/tests/suite/packaging.rs:132-166]().

Sources: [packaging/systemd/ai-memory.service:1-24](), [packaging/systemd/ai-memory-user.service:1-15](), [crates/ai-memory-cli/tests/suite/packaging.rs:132-166]()

---

## Nix Flake and NixOS Module

The project provides a reproducible Nix environment and a comprehensive NixOS module.

### Flake Outputs & NixOS Integration
* **`flake.nix`**: Exposes packages for native builds, development shells pinned to Rust 1.95 via `rust-overlay`, and evals for NixOS smoke tests [flake.nix:1-113](). It disables Tailwind CLI downloads during packaging by setting `TAILWIND_SKIP=1` [flake.nix:11-13]().
* **NixOS Module (`nix/nixos-module.nix`)**: Declares the `services.ai-memory` systemd daemon, supporting configurable bindings, data directories (`dataDir`), capability limits (`memoryMax`, `tasksMax`), and secret integration via `agenix`, `sops-nix`, or standard `environmentFile` [flake.nix:82-203](), [nix/nixos-module.nix:1-354]().

Sources: [flake.nix:1-203](), [nix/nixos-module.nix:1-354]()

---

## Platform Notes: Windows and macOS

### macOS
* **Native Binaries**: Published as architecture-specific tarballs (`ai-memory-macos-aarch64.tar.gz` and `ai-memory-macos-x86_64.tar.gz`) [docs/macos.md:4-5]().
* **Loopback Binding**: Binds to `127.0.0.1:49374` [docs/macos.md:19-21]().
* **Symlink Resolution**: Hook discovery correctly canonicalizes symlinked binary paths to locate sibling `hooks/` directories (addressing historical regression [#546]) [docs/macos.md:109-117]().

### Windows
* **Deployment Modes**: Supports running agents inside WSL2 (using standard Linux paths and POSIX `.sh` hooks) or as native Windows processes via PowerShell wrappers (`bin/ai-memory.ps1`) [docs/windows.md:3-31]().
* **Docker Desktop Networking**: Because Docker Desktop for Windows lacks native host bridging for Linux containers, thin-client CLI commands reach the server via `host.docker.internal` [docs/windows.md:75-83]().

Sources: [docs/macos.md:1-155](), [docs/windows.md:1-159]()

---

## Native Upgrade Mechanism (`ai-memory upgrade`)

The native upgrade subcommand (`crates/ai-memory-cli/src/commands/upgrade.rs`) manages release updates for tarball and zip installations:
1. **Version Resolution**: Fetches the latest release tag from GitHub [crates/ai-memory-cli/src/commands/upgrade.rs:74]().
2. **Checksum Verification**: Downloads the release archive and its `.sha256` companion, validating integrity against hard caps (`MAX_RELEASE_DOWNLOAD_BYTES`) [crates/ai-memory-cli/src/commands/upgrade.rs:49-53,155]().
3. **Atomic Replacement**: Safely extracts the archive and replaces the active binary and sibling hook directories using atomic renames [crates/ai-memory-cli/src/commands/upgrade.rs:80-81]().
4. **Hook Refresh**: Automatically re-runs `upgrade-refresh-hooks` using the newly written binary to regenerate agent integrations [crates/ai-memory-cli/src/commands/upgrade.rs:82-99]().

Sources: [crates/ai-memory-cli/src/commands/upgrade.rs:1-163](), [crates/ai-memory-cli/tests/suite/upgrade_e2e.rs:1-167]()

---

# Page: Security & Privacy Model

# Security & Privacy Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/secret-scan.yml](.github/workflows/secret-scan.yml)
- [.gitleaks.toml](.gitleaks.toml)
- [.gitleaksignore](.gitleaksignore)
- [DATA_HANDLING.md](DATA_HANDLING.md)
- [SECURITY.md](SECURITY.md)
- [crates/ai-memory-core/src/sanitize.rs](crates/ai-memory-core/src/sanitize.rs)
- [crates/ai-memory-hooks/src/router.rs](crates/ai-memory-hooks/src/router.rs)
- [crates/ai-memory-hooks/tests/suite/mod.rs](crates/ai-memory-hooks/tests/suite/mod.rs)
- [crates/ai-memory-hooks/tests/suite/powershell_server_routed.rs](crates/ai-memory-hooks/tests/suite/powershell_server_routed.rs)
- [crates/ai-memory-hooks/tests/suite/powershell_spool.rs](crates/ai-memory-hooks/tests/suite/powershell_spool.rs)
- [crates/ai-memory-mcp/src/admin.rs](crates/ai-memory-mcp/src/admin.rs)
- [crates/ai-memory-store/src/lib.rs](crates/ai-memory-store/src/lib.rs)
- [crates/ai-memory-store/src/ops.rs](crates/ai-memory-store/src/ops.rs)
- [crates/ai-memory-store/src/reader.rs](crates/ai-memory-store/src/reader.rs)
- [crates/ai-memory-store/src/writer.rs](crates/ai-memory-store/src/writer.rs)
- [crates/ai-memory-wiki/src/wiki.rs](crates/ai-memory-wiki/src/wiki.rs)
- [docs/airgapped-install.md](docs/airgapped-install.md)
- [docs/lifecycle-ops.md](docs/lifecycle-ops.md)
- [docs/security-boundaries.md](docs/security-boundaries.md)
- [docs/sso.md](docs/sso.md)
- [tests/hooks/test_spool_ps.ps1](tests/hooks/test_spool_ps.ps1)

</details>



The security and privacy architecture of `ai-memory` is engineered for single-tenant workstation and homelab deployments with optional multi-user attribution. It enforces local data confidentiality, proactive secret redaction, strict network boundaries, per-project isolation, and verifiable file permissions.

---

## Network Isolation and Default Binding

By default, the server binds its HTTP API to the loopback interface (`127.0.0.1`), restricting the MCP server and Admin API to local access only.

### Host Allowlisting and DNS Rebinding Protection

The HTTP server enforces an `AI_MEMORY_ALLOWED_HOSTS` allowlist (defaulting to `localhost`, `127.0.0.1`, and `::1`). Requests bearing a `Host` header outside this list are rejected with `403 Forbidden` to mitigate DNS rebinding attacks [SECURITY.md:86-89]().

### Request Body Size Limits

Inbound HTTP request bodies are bounded to prevent memory exhaustion:
- Standard endpoints (`/mcp`, `/hook`, `/workstream/*`) enforce a 10 MB limit.
- Administrative endpoints (`/admin/*`, including `/admin/bootstrap`) enforce a 32 MB limit.
- Web UI, `/api/v1`, and `/auth/*` routes use a 2 MB limit [SECURITY.md:91-95]().

### Non-Loopback Binding Guards

The server fails closed before serving unauthenticated non-loopback HTTP traffic unless `--allow-insecure-no-auth` is explicitly passed [SECURITY.md:65-67](). Inside containers, because port publishing (`-p`) operates on host namespaces, this check warns rather than aborts, shifting enforcement to host-side port binding specifications [SECURITY.md:69-74]().

**Diagram: Network Isolation Flow**

```mermaid
graph TD
  Req["IncomingHTTPRequest"] --> CheckHost{"HostHeaderInAllowlist?"}
  CheckHost -- No --> Reject403["Reject403Forbidden"]
  CheckHost -- Yes --> CheckBind{"IsNonLoopbackBind?"}
  CheckBind -- Yes --> CheckAuth{"BearerTokenPresentOrOverrideActive?"}
  CheckBind -- No --> Pass["ProcessRequest"]
  CheckAuth -- No --> Reject403
  CheckAuth -- Yes --> Pass
```

Sources: [SECURITY.md:65-95](), [crates/ai-memory-cli/src/commands/serve.rs:50-159]()

---

## Authentication & Authorization Model

`ai-memory` defines a strict four-rung authentication ladder:

| Level | Description | Enforcement / Implementation |
|-------|-------------|----------------------------|
| **0. Anonymous** | No bearer token presented | Admitted on loopback-only servers for safe read routes |
| **1. Root Admin** | Token matches `[auth].bearer_token_file` | Grants full `/admin/*` and write access |
| **1b. Proxy-Asserted** | Proxy provides trusted `X-Memory-Actor-*` headers alongside a proxy bearer token | Resolves to root only on exact `root_issuer` + `root_subject` match |
| **2. Database User** | Token matches a salted, hashed per-user `aim_` token | Attributed writes; zero admin access |

Middleware such as `require_bearer` extracts credentials, uses constant-time comparison via `subtle::ConstantTimeEq`, and populates `ActorContext` request extensions [SECURITY.md:97-108](). Web authentication relies on `HttpOnly` session cookies and rate-limited IP tracking via `LoginLimiter` [crates/ai-memory-mcp/src/human_auth.rs:29-70]().

Sources: [SECURITY.md:97-108](), [crates/ai-memory-mcp/src/auth.rs:20-28](), [crates/ai-memory-mcp/src/human_auth.rs:29-70]()

---

## The Sanitizer: Privacy and Secret Redaction Layer

The [`Sanitizer`] is a stateful, regex-driven scrubber initialized at startup. All user-facing text slices (such as lifecycle observations) pass through it before reaching durable storage [crates/ai-memory-core/src/sanitize.rs:1-12]().

### Redaction Scope and Mechanics

The sanitizer identifies bearer tokens, vendor-prefixed API keys (OpenAI/OpenRouter `sk-…`, Stripe `sk_live_`/`rk_live_`, GitHub `ghp_`/`github_pat_`, AWS `AKIA`/`ASIA`, Google `AIza…`, Slack `xoxb/xoxp`, etc.), PEM-bracketed private keys, and URL-embedded credentials [crates/ai-memory-core/src/sanitize.rs:16-35](). Operators can extend patterns using `[sanitize].extra_patterns` and define exemptions via `[sanitize].allowlist` [crates/ai-memory-core/src/sanitize.rs:24-28]().

Invisible Unicode characters (`Default_Ignorable_Code_Point`) are shadowed during pattern matching to prevent obfuscation bypasses, while control characters and terminal escape sequences are stripped [crates/ai-memory-core/src/sanitize.rs:36-65]().

### Typed Sanitized Boundary

Observed bodies are capped at 16 KiB (`OBSERVATION_BODY_MAX_BYTES`) and must be wrapped in `Sanitized<T>`, which can only be instantiated via `Sanitized::new()`, guaranteeing that unscrubbed strings cannot be persisted [crates/ai-memory-core/src/sanitize.rs:9-12, 49-51]().

**Diagram: Sanitizer & Ingress Data Flow**

```mermaid
graph TD
  AgentHook["AgentHookPayload"] --> HookRouter["hook_router"]
  HookRouter --> SanitizerEngine["Sanitizer::scrub()"]
  SanitizerEngine --> TypedBoundary["Sanitized<NewObservation>"]
  TypedBoundary --> WriterActor["WriterHandle"]
  WriterActor --> SQLiteStore["SQLite memory.sqlite"]
  WriterActor --> WikiFS["Markdown Wiki Files"]
```

Sources: [crates/ai-memory-core/src/sanitize.rs:1-65](), [crates/ai-memory-hooks/src/router.rs:1-10]()

---

## Per-Project Isolation & Confinement

Wiki files and SQLite rows are namespaced by the 3-tuple `(workspace_id, project_id, path)` [docs/security-boundaries.md:31-33]().

### Store Scope Resolution

Query helpers (`readable_repository_filter`, `ScopeResolver`) ensure queries are strictly bounded by workspace and project [crates/ai-memory-store/src/reader.rs:124-145](). Projects default to `open` mode, but operators can mark them `restricted`, limiting read/write access to creators, granted principals, and root [SECURITY.md:123-124]().

### Wiki Confinement

The wiki layer (`Wiki`) rejects symbolic links and filesystem reparse points across project roots, workspace roots, and descendant files during reads, writes, and indexing sweeps, preventing path traversal attacks [SECURITY.md:113-121]().

Sources: [docs/security-boundaries.md:31-33](), [crates/ai-memory-store/src/reader.rs:124-145](), [SECURITY.md:113-124]()

---

## Secret Scanning in Development (gitleaks Integration)

Automated secret scanning via [`gitleaks`] runs in CI/CD workflows and pre-commit hooks to detect accidental credential commits [SECURITY.md:82-94]().
- **Ruleset:** Scans against known vendor token formats, keys, and private blocks.
- **Fail-Closed:** Unreviewed findings fail pipeline executions.
- **Allowlist:** `.gitleaksignore` defines explicit test fixtures and placeholder hashes exempt from flagging [/.gitleaksignore:1-43]().

Sources: [SECURITY.md:82-94](), [.github/workflows/secret-scan.yml:1-25](), [/.gitleaksignore:1-43]()

---

## Capture Exclusions and Marker Files

Project behavior is governed by the `.ai-memory.toml` marker file, which defines workspace/project identity and capture policies [docs/security-boundaries.md:1-15](). The `[capture]` configuration block supports `ignore_paths` glob patterns to exclude sensitive local files or credentials from ingress pipelines.

Sources: [docs/security-boundaries.md:1-15]()

---

## Data Handling, Retention, and Airgapped Install

- **Local Storage:** All states reside locally within `<data_dir>` (SQLite database and git-versioned Markdown files) [SECURITY.md:28-34](). No telemetry or analytics exist [SECURITY.md:28-34]().
- **Data Egress:** External data transmission occurs exclusively through explicit opt-ins: cloud embedding APIs, assistant capture to LLM providers, or LLM-based search reranking [SECURITY.md:28-85]().
- **Retention & Cleanup:** Decay eviction prunes low-salience episodic memory over time, while TTL-bound pages expire automatically [docs/lifecycle-ops.md:1-22]().
- **Airgapped Support:** Operates entirely offline using local embedding models without external network dependencies [docs/airgapped-install.md:1-10]().

Sources: [SECURITY.md:28-85](), [docs/lifecycle-ops.md:1-22](), [docs/airgapped-install.md:1-10]()

---

## Documented Threat Model

The documented threat model outlines specific in-scope and out-of-scope boundaries [SECURITY.md:17-124]().

### File Permissions & Hook Spooling
On Unix systems, newly created data directories are provisioned as `0700`, and files (configurations, SQLite databases, managed workstreams, and spool items) are set to `0600` [SECURITY.md:29-34](). The hook spool (`<data_dir>/hook-spool/`) temporarily buffers captured lifecycle events prior to server ingestion; spool entries carry raw JSON payloads and are automatically drained or dropped after 7 days [SECURITY.md:38-48]().

### Backup Considerations
`ai-memory backup` generates gzipped tarballs containing live SQLite checkpoints and wiki files [docs/lifecycle-ops.md:1-22](). Archives may also capture `<data_dir>/config.toml`, which stores sensitive values like the API-key pepper; backups must be handled securely [SECURITY.md:49-53]().

Sources: [SECURITY.md:17-124](), [docs/lifecycle-ops.md:1-22]()

---

## Bridging Natural Language Space to Code Entity Space

### Diagram 1: Authentication & HTTP Boundary

```mermaid
graph LR
  Client["ClientRequest"] --> Serve["ai-memory serve\n(crates/ai-memory-cli)"]
  Serve --> Allowlist["HostAllowlist\n(AI_MEMORY_ALLOWED_HOSTS)"]
  Serve --> Middleware["require_bearer Middleware\n(crates/ai-memory-mcp/src/auth.rs)"]
  Middleware --> MCPRoute["/mcp Handler"]
  Middleware --> AdminRoute["/admin/* Handler\n(WriterHandle / AdminState)"]
```

Sources: [crates/ai-memory-mcp/src/auth.rs:20-28](), [crates/ai-memory-cli/src/commands/serve.rs:140-159]()

### Diagram 2: Privacy Scrubbing and Scope Routing Pipeline

```mermaid
graph TD
  NLInput["NaturalLanguageInput\n(Agent Hook JSON)"] --> HookRouter["hook_router\n(crates/ai-memory-hooks)"]
  HookRouter --> Sanitizer["Sanitizer::scrub()\n(ai_memory_core::sanitize)"]
  Sanitizer --> ScopeResolver["ScopeResolver\n(ai_memory_store::scope)"]
  ScopeResolver --> WriterActor["WriterHandle\n(Single-Writer Actor)"]
  WriterActor --> SQLiteStore["SQLite DB Storage\n(memory.sqlite)"]
  WriterActor --> WikiStore["Markdown Wiki Tree\n(Git-tracked .md files)"]
```

Sources: [crates/ai-memory-hooks/src/router.rs:1-52](), [crates/ai-memory-core/src/sanitize.rs:1-12](), [crates/ai-memory-store/src/scope.rs:1-20](), [crates/ai-memory-store/src/writer.rs:1-10]()

---

# References and Sources

- [docs/security-boundaries.md]()
- [SECURITY.md]()
- [docs/airgapped-install.md]()
- [docs/lifecycle-ops.md]()
- [crates/ai-memory-core/src/sanitize.rs]()
- [crates/ai-memory-mcp/src/auth.rs]()
- [crates/ai-memory-mcp/src/human_auth.rs]()
- [crates/ai-memory-cli/src/commands/serve.rs]()
- [crates/ai-memory-hooks/src/router.rs]()
- [crates/ai-memory-store/src/reader.rs]()
- [crates/ai-memory-store/src/scope.rs]()
- [crates/ai-memory-store/src/writer.rs]()
- [.github/workflows/secret-scan.yml]()
- [/.gitleaksignore]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/codeql/extensions/ai-memory-models/codeql-pack.yml](.github/codeql/extensions/ai-memory-models/codeql-pack.yml)
- [.github/codeql/extensions/ai-memory-models/models/log-barriers.model.yml](.github/codeql/extensions/ai-memory-models/models/log-barriers.model.yml)
- [.github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml](.github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/desktop.yml](.github/workflows/desktop.yml)
- [.github/workflows/plugins.yml](.github/workflows/plugins.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.gitignore](.gitignore)
- [bin/release](bin/release)
- [companions/ai-memory-client/src/lib.rs](companions/ai-memory-client/src/lib.rs)
- [companions/ai-memory-importer/src/agentmemory/export.rs](companions/ai-memory-importer/src/agentmemory/export.rs)
- [companions/ai-memory-importer/src/agentmemory/mod.rs](companions/ai-memory-importer/src/agentmemory/mod.rs)
- [crates/ai-memory-cli/src/commands/recovery.rs](crates/ai-memory-cli/src/commands/recovery.rs)
- [crates/ai-memory-cli/src/commands/user.rs](crates/ai-memory-cli/src/commands/user.rs)
- [crates/ai-memory-cli/tests/suite/repo_layout.rs](crates/ai-memory-cli/tests/suite/repo_layout.rs)
- [crates/ai-memory-wiki/src/ledger.rs](crates/ai-memory-wiki/src/ledger.rs)
- [deny.toml](deny.toml)
- [docker/.env.production.example](docker/.env.production.example)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/docker-compose.prod.yml.example](docker/docker-compose.prod.yml.example)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [tests/e2e/claude_plugin_smoke.py](tests/e2e/claude_plugin_smoke.py)

</details>



This page documents the automated Continuous Integration (CI) and Continuous Deployment (CD) pipelines, security compliance policies, release automation scripts, and contribution guidelines for `ai-memory`. The codebase leverages GitHub Actions for multi-platform test matrices, security analysis with custom CodeQL model packs, strict dependency auditing via `cargo-deny`, and container packaging.

---

## Continuous Integration (CI) and Workflows

The CI system is orchestrated via several GitHub Actions workflows under `.github/workflows/`. Every pull request and push to `main` undergoes automated quality gates [.github/workflows/ci.yml:1-11]().

### Workflow Topology and Execution
*   **`ci.yml`**: The primary pipeline handling `rustfmt`, `clippy` (`-D warnings`), the optional `management-ui` feature compilation, and parallel test execution using `cargo-nextest` [.github/workflows/ci.yml:27-102](). It also executes integration suites for companions such as `ai-memory-relay` and `ai-memory-importer` [.github/workflows/ci.yml:110-125]().
*   **`windows.yml`**: Dedicated native Windows validation running on schedule, pull requests modifying platform-sensitive files (detected via `dorny/paths-filter`), or via manual dispatch [.github/workflows/windows.yml:1-59](). It verifies path-resolution fallbacks, file locking (`ERROR_LOCK_VIOLATION`), and the Windows wrapper launcher `bin/ai-memory.ps1` [.github/workflows/windows.yml:99-118]().
*   **`codeql.yml`**: Static analysis pipeline executing security queries across Actions, JavaScript/TypeScript, Python, Swift, and Rust [.github/workflows/codeql.yml:26-41](). Rust code analysis loads local security models via `--model-packs=akitaonrails/ai-memory-models` and `--additional-packs=.github/codeql/extensions` [.github/codeql/codeql.yml:68-71]().
*   **Other Workflows**: Includes `nix.yml` (Nix flake evaluation), `plugins.yml` (marketplace plugin publishing), `desktop.yml` (Tauri desktop app builds), `sdk-ts-publish.yml` (TypeScript SDK publishing), and `secret-scan.yml` (gitleaks secret detection).

### CodeQL Model Packs and Invariant Validation
To prevent untrusted data from bypassing security boundaries, custom CodeQL path barriers are defined in `.github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml` [.github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml:1-27](). Functions like `ai_memory_wiki::confinement::project_root`, `project_path`, `workspace_path`, and `tree_path` are modeled as `barrierModel` entries to contain path-injection vulnerabilities [.github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml:23-26]().

To ensure these models do not become stale during refactoring, the integration test `codeql_model_targets_exist` in `crates/ai-memory-cli/tests/suite/repo_layout.rs` parses model extensions and verifies that every named function still exists in the specified source file [.github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml:1-27](), [crates/ai-memory-cli/tests/suite/repo_layout.rs:105-169]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        REPO_LAYOUT["crates/ai-memory-cli/tests/suite/repo_layout.rs"]
        CODEQL_TEST["codeql_model_targets_exist()"]
        PATH_CONF["ai_memory_wiki::confinement::tree_path()"]
        REPO_ROOT["ai_memory_wiki::git::repository_root()"]
    end

    subgraph "Natural Language Space"
        MODEL_DEF[".github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml"]
        BARRIER_DEF["CodeQL Barrier Model"]
    end

    MODEL_DEF -.->|Names target functions| CODEQL_TEST
    REPO_LAYOUT --> CODEQL_TEST
    CODEQL_TEST -->|Asserts existence of| PATH_CONF
    CODEQL_TEST -->|Asserts existence of| REPO_ROOT
    BARRIER_DEF -.->|Protects against path injection| PATH_CONF
```
Sources: [.github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml:1-27](), [crates/ai-memory-cli/tests/suite/repo_layout.rs:105-169]().

### Dependency Policy (`deny.toml`)
Dependency security and license compliance are enforced via `cargo-deny` with `--all-features` enabled [deny.toml:1-10](). The `deny.toml` configuration explicitly rejects GPL/AGPL transitive dependencies, permits only approved licenses (such as MIT, Apache-2.0, BSD, and ISC), denies wildcard version requirements, and restricts allowed registries to `crates.io` [deny.toml:26-54]().

**CI Pipeline and Compliance Flow**
```mermaid
graph TD
    subgraph "GitHub_Actions"
        CI_YML[".github/workflows/ci.yml"]
        CODEQL_YML[".github/workflows/codeql.yml"]
        WIN_YML[".github/workflows/windows.yml"]
    end

    subgraph "Verification Engines"
        CARGO_DENY["cargo deny check --all-features"]
        CODEQL_RUN["codeql database analyze"]
        NEXTEST["cargo nextest run --profile ci"]
    end

    subgraph "Policies & Models"
        DENY_CONF["deny.toml"]
        MODEL_YML[".github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml"]
    end

    CI_YML --> CARGO_DENY
    CARGO_DENY -.-> DENY_CONF
    CODEQL_YML --> CODEQL_RUN
    CODEQL_RUN -.-> MODEL_YML
    CI_YML --> NEXTEST
    WIN_YML --> NEXTEST
```
Sources: [.github/workflows/ci.yml:1-147](), [.github/workflows/codeql.yml:1-83](), [.github/workflows/windows.yml:1-142](), [deny.toml:1-54](), [.github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml:1-27]().

---

## Release Process and Distribution

Releases are initiated by pushing a semver version tag (`v*.*.*`) to the repository, which triggers `.github/workflows/release.yml` [.github/workflows/release.yml:1-23]().

### Local Release Preparation
Maintainers prepare releases using the local script `bin/release`, which performs the following sequence:
1.  **Version Validation**: Confirms tag versions match `[workspace.package].version` in `Cargo.toml` and plugin manifest versions [.github/workflows/release.yml:31-84]().
2.  **Audit & Verification**: Executes `cargo-deny` and runs test suites to ensure zero regressions.
3.  **Changelog Freezing**: Automatically moves `[Unreleased]` changelog entries into a dated version block and manages changelog archiving.
4.  **Tagging**: Creates an annotated git tag containing the release notes.

### Cross-Compilation and Docker Publishing
The release workflow builds native binaries for Linux (`x86_64`, `aarch64`), macOS, and Windows [.github/workflows/release.yml:86-221](). 

Docker images are published to Docker Hub utilizing multi-stage builds defined in `docker/Dockerfile` [docker/Dockerfile:1-87](). To avoid redundant compilation inside Docker jobs, CI targets prebuilt runtime stages by copying native release artifacts directly into the container image [docker/Dockerfile:77-87](). The runtime base image configures a non-root `ai-memory` user (`uid 1000`), sets up `/data` as the home directory, exposes port `49374`, and declares health checks using `ai-memory status` [docker/Dockerfile:42-75]().

### AUR Sync and Artifact Distribution
Upon successful binary compilation and GitHub Release asset attachment, the release workflow synchronizes the Arch User Repository (AUR) package using the provided `AUR_SSH_PRIVATE_KEY` [.github/workflows/release.yml:320-358](). Concurrently, the `sdk-ts-publish.yml` and `plugins.yml` workflows publish the TypeScript SDK to npm and package marketplace manifests for distribution [.github/workflows/sdk-ts-publish.yml:1-30](), [.github/workflows/plugins.yml:1-30]().

**Release Pipeline and Artifact Flow**
```mermaid
graph TD
    subgraph "Release Execution"
        TAG_PUSH["git push origin vX.Y.Z"]
        REL_WORKFLOW[".github/workflows/release.yml"]
        VALIDATE_VER["validate-version job"]
    end

    subgraph "Compilation & Packaging"
        LINUX_BUILD["linux binary build"]
        MACOS_BUILD["macos binary build"]
        WIN_BUILD["windows binary build"]
        TARBALL_GEN["Tarball & SHA256 Generation"]
    end

    subgraph "Publishing Targets"
        GH_RELEASE["GitHub Release Assets"]
        DOCKER_PUB["Docker Hub Registry"]
        AUR_UPD["AUR Package Sync"]
        NPM_PUB["TypeScript SDK (npm)"]
    end

    TAG_PUSH --> REL_WORKFLOW
    REL_WORKFLOW --> VALIDATE_VER
    VALIDATE_VER --> LINUX_BUILD
    VALIDATE_VER --> MACOS_BUILD
    VALIDATE_VER --> WIN_BUILD
    
    LINUX_BUILD --> TARBALL_GEN
    MACOS_BUILD --> TARBALL_GEN
    WIN_BUILD --> TARBALL_GEN
    
    TARBALL_GEN --> GH_RELEASE
    LINUX_BUILD --> DOCKER_PUB
    GH_RELEASE --> AUR_UPD
    REL_WORKFLOW --> NPM_PUB
    
    DOCKER_PUB -.-> DOCKERFILE["docker/Dockerfile"]
```
Sources: [.github/workflows/release.yml:1-769](), [docker/Dockerfile:1-87]().

---

## Contributing Guidelines and Repository Layout

Contributions to `ai-memory` follow structured conventions enforced by repository automation, pre-push hooks, and pull request review templates.

### Repository Layout Rules
To maintain code organization and build efficiency, repository layout rules are programmatically tested by `crates/ai-memory-cli/tests/suite/repo_layout.rs` [crates/ai-memory-cli/tests/suite/repo_layout.rs:1-100](). Integration tests are restricted to cost at most one test binary per crate, requiring them to be declared under `tests/suite/` rather than spawning independent root test binaries [crates/ai-memory-cli/tests/suite/repo_layout.rs:21-42]().

### Pull Request & Issue Templates
Contributors must adhere to PR gates and commit attribution requirements:
*   **PR Gates**: Before submitting changes, local verification must pass `cargo fmt`, `cargo clippy`, `cargo nextest run`, and `cargo deny check`.
*   **Changelog Enforcement**: User-facing features or bug fixes must include corresponding entries under `## [Unreleased]` in `CHANGELOG.md`.
*   **Git Hooks**: Local pre-push hooks installed via `scripts/install-git-hooks.sh` automatically execute test suites prior to pushing to remote repositories [CONTRIBUTING.md:1-194]().

Sources: [crates/ai-memory-cli/tests/suite/repo_layout.rs:1-100](), [CONTRIBUTING.md:1-194](), [deny.toml:1-54]().

---

# Page: Lifecycle Ops & Migrations

# Lifecycle Ops & Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/src/commands/backup.rs](crates/ai-memory-cli/src/commands/backup.rs)
- [crates/ai-memory-cli/src/commands/backup_agents.rs](crates/ai-memory-cli/src/commands/backup_agents.rs)
- [crates/ai-memory-cli/src/commands/restore.rs](crates/ai-memory-cli/src/commands/restore.rs)
- [crates/ai-memory-cli/src/commands/restore_agents.rs](crates/ai-memory-cli/src/commands/restore_agents.rs)
- [crates/ai-memory-cli/tests/suite/autoscope_env.rs](crates/ai-memory-cli/tests/suite/autoscope_env.rs)
- [crates/ai-memory-cli/tests/suite/backup_agents.rs](crates/ai-memory-cli/tests/suite/backup_agents.rs)
- [crates/ai-memory-cli/tests/suite/serve_shutdown.rs](crates/ai-memory-cli/tests/suite/serve_shutdown.rs)
- [crates/ai-memory-cli/tests/suite/shutdown_signals.rs](crates/ai-memory-cli/tests/suite/shutdown_signals.rs)
- [crates/ai-memory-core/src/okf.rs](crates/ai-memory-core/src/okf.rs)
- [crates/ai-memory-wiki/src/backup.rs](crates/ai-memory-wiki/src/backup.rs)
- [crates/ai-memory-wiki/src/error.rs](crates/ai-memory-wiki/src/error.rs)
- [crates/ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs](crates/ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs)
- [docs/MIGRATION-2.0.md](docs/MIGRATION-2.0.md)
- [docs/backup.md](docs/backup.md)
- [docs/design-backup-agent-assets.md](docs/design-backup-agent-assets.md)
- [docs/examples/backup/.gitignore](docs/examples/backup/.gitignore)
- [docs/examples/backup/README.md](docs/examples/backup/README.md)
- [docs/examples/backup/ai-memory-backup.service](docs/examples/backup/ai-memory-backup.service)
- [docs/examples/backup/ai-memory-backup.timer](docs/examples/backup/ai-memory-backup.timer)
- [docs/examples/backup/ai-memory-snapshot.sh](docs/examples/backup/ai-memory-snapshot.sh)
- [docs/okf.md](docs/okf.md)

</details>



This operational runbook manages the lifecycle of an `ai-memory` instance. It covers pre-migration snapshots, database and wiki migrations to version 2.0 (Open Knowledge Format v0.2), backup and restore procedures (including AI agent assets), data compaction, server shutdown signals, serve locking, recovery, and admission-webhook driven mirroring.

Sources: [docs/lifecycle-ops.md:1-29](), [docs/MIGRATION-2.0.md:1-22](), [crates/ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs:1-46]()

---

## Operational Safety Matrix

The following table summarizes the safety characteristics of various `ai-memory` commands, particularly those that modify the wiki or database.

| Command | Safe with server **running**? | Wipes data? | Reversible? | Notes |
|---|---|---|---|---|
| `purge-project --confirm` | ✅ yes | the one project's data, **plus** observations stamped elsewhere | no | Deletes UUID-namespaced wiki root and raw workstream segments. `--compact` rebuilds FTS and `VACUUM`s. [docs/lifecycle-ops.md:7-12]() |
| `purge-session --session-id --confirm` | ✅ yes | the one session's data | no | Deletes one session by UUID, its row, observations, authored handoffs, and `sessions/<id>.md`. [docs/lifecycle-ops.md:13-16]() |
| `handoffs --expire-all --confirm` | ✅ yes | no (state change only) | no (data kept) | Marks every open handoff in scope `expired`. [docs/lifecycle-ops.md:17-20]() |
| `rename-project --from --to` | ✅ yes | no | yes (rename back) | Column-only update on `projects.name`. [docs/lifecycle-ops.md:21-23]() |
| `backup --to` | ✅ yes | no | n/a | Streams gzipped tarball from online SQLite backup and wiki tree. [docs/lifecycle-ops.md:24-27]() |
| `restore-page --path --from` | ✅ yes | overwrites one markdown page version | yes | Restores page from git history, reindexes into SQLite. [docs/lifecycle-ops.md:28-31]() |
| `restore --from <tarball>` | ❌ **stop the server first** | overwrites entire data directory | no (without backup) | Refuses if any sibling `ai-memory` process is alive via sysinfo guard. [crates/ai-memory-cli/src/commands/restore.rs:1-32]() |
| `reindex` | ❌ **stop the server first** | no wiki wipe; requires clean DB | only with backup | Rebuilds pages, links, and FTS indexes from `wiki/`. [docs/lifecycle-ops.md:57-61]() |

Sources: [docs/lifecycle-ops.md:7-61](), [crates/ai-memory-cli/src/commands/restore.rs:1-32]()

---

## Wiki Migrations to 2.0 / OKF Conformance

Version 2.0 introduces the **Open Knowledge Format (OKF) v0.2** standard for wiki files [docs/okf.md:36-44](). The migration runs automatically upon first server startup on a pre-2.0 data directory.

### Migration Sequence & Safety Gate

The migration is handled by `OkfConformance` (`[crates/ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs:28-33]()`) and proceeds through strict ordered steps:

1. **Pre-Migration Snapshot**: Before the SQLite schema advances, `snapshot_before_db_migration` captures the entire data directory (`wiki/`, `db/`, configuration) into a verified tarball in the user's home or `AI_MEMORY_BACKUP_DIR` (`[crates/ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs:50-94]`, `[crates/ai-memory-wiki/src/backup.rs:85-120]()`). If the backup cannot be written or verified, migration aborts and the server refuses to start [docs/MIGRATION-2.0.md:35-37]().
2. **Git Checkpoint**: Checkpoints the wiki git repository with a `pre-okf-migration checkpoint` commit (`[crates/ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs:156-159]()`).
3. **Database Pass**: Conforms every latest `pages` row in-place to OKF v0.2 frontmatter specifications (`[crates/ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs:7-9]()`, `[crates/ai-memory-core/src/okf.rs:77-159]()`).
4. **Filesystem Pass**: Rewrites Markdown files in-place, updates `_meta.md` manifests, and generates missing project `index.md` files declaring `okf_version: "0.2"` (`[crates/ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs:10-15]()`, `[docs/okf.md:51-56]()`).
5. **Git Commit**: Records an `okf-migration` commit (`[crates/ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs:16]()`).

#### Diagram: OKF Migration & Backup Gate Flow

```mermaid
graph TD
    A["ai-memory serve starts"] --> B{"Is data_dir 1.x?"};
    B -- Yes --> C{"Pre-migration backup needed?"};
    C -- Yes --> D["snapshot_before_db_migration()"];
    D -- Success --> E["Record BackupReceipt in data_dir"];
    D -- Failure --> F["Abort: Server refuses to start"];
    E --> G["Git checkpoint: pre-okf-migration"];
    G --> H["OkfConformance::up() DB pass"];
    H --> I["Filesystem pass: conform Markdown & index.md"];
    I --> J["Git commit: okf-migration"];
    J --> K["Server starts normally"];
    B -- No --> K;
    C -- No --> K;
```

Sources: [docs/MIGRATION-2.0.md:15-58](), [crates/ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs:69-161](), [crates/ai-memory-wiki/src/backup.rs:125-154]()

---

### Container Deployments & Downgrade Guards

In container environments, home directories are ephemeral. The backup utility detects container presence via `AI_MEMORY_IN_CONTAINER`, `/.dockerenv`, or `/run/.containerenv` and defaults the archive location to persistent volumes like `/data/backups/` (`[crates/ai-memory-wiki/src/backup.rs:60-120]()`, `[docs/MIGRATION-2.0.md:76-86]()`). 

To prevent format corruption, a `wiki_migrations` database table records applied migrations. Opening a newer wiki format with an older binary returns a `NewerWikiFormat` error (`[docs/MIGRATION-2.0.md:142-150]()`).

Sources: [crates/ai-memory-wiki/src/backup.rs:60-120](), [docs/MIGRATION-2.0.md:68-150]()

---

## Backup, Restore & Agent Assets

### Data Directory Backup & Restore

- **`ai-memory backup --to <tarball>`**: Queries `/admin/backup` to stream an online SQLite backup (`sqlite3 .backup` via WAL mode concurrency) bundled with the wiki tree (`[crates/ai-memory-cli/src/commands/backup.rs:1-39]()`).
- **`ai-memory restore --from <tarball>`**: Validates that no sibling `ai-memory` processes are active (sysinfo guard), stages the extraction, opens the restored store to verify integrity, and swaps directories via atomic rename (`[crates/ai-memory-cli/src/commands/restore.rs:1-125]()`).

### AI Agent Asset Backups (`backup-agents`)

The CLI provides `ai-memory backup-agents` and `restore-agents` to snapshot AI agent configurations, skills, plugins, and instructions (`[crates/ai-memory-cli/src/commands/backup_agents.rs:1-122]()`).

- Discovers assets across agents (Claude Code, Codex, OpenCode, Gemini/Antigravity) across global and project scopes (`[crates/ai-memory-cli/src/commands/backup_agents.rs:160-199]()`).
- Enforces strict file permissions (`0o600`) on archives containing secrets when `--include-secrets` is passed (`[crates/ai-memory-cli/src/commands/backup_agents.rs:90-97]`, `[crates/ai-memory-cli/tests/suite/backup_agents.rs:173-181]()`).

Sources: [crates/ai-memory-cli/src/commands/backup_agents.rs:1-138](), [crates/ai-memory-cli/src/commands/restore.rs:1-119](), [crates/ai-memory-cli/src/commands/backup.rs:1-39]()

---

## Compaction, Reindexing & SQLite WAL Management

- **Compaction**: `--compact` flags on project/session purges rebuild FTS5 indexes and execute SQLite `VACUUM` to reclaim freed space in `memory.sqlite` (`[docs/lifecycle-ops.md:32-61]()`).
- **Reindexing**: Rebuilds pages, links, and FTS tables from the `wiki/` directory. Requires the server to be stopped and a clean database.

Sources: [docs/lifecycle-ops.md:32-61]()

---

## Server Shutdown Signals and Serve Locking

`ai-memory serve` implements robust signal handling for `SIGINT` and `SIGTERM`, ensuring clean teardowns in containerized environments (e.g., Docker PID 1 handling) (`[crates/ai-memory-cli/tests/suite/shutdown_signals.rs:1-28]()`).

- **Signal Handling**: Early signal interception prevents kernel default disposition drops and initiates a graceful shutdown sequence (`[crates/ai-memory-cli/tests/suite/shutdown_signals.rs:1-28]()`, `[crates/ai-memory-cli/tests/suite/serve_shutdown.rs:31-48]()`).
- **Shutdown Grace Period**: Bounded by `SHUTDOWN_GRACE` (~5 seconds) to drain worker queues, flush active transactions, and checkpoint/truncate the SQLite WAL file (`[crates/ai-memory-cli/tests/suite/shutdown_signals.rs:47-52]`, `[crates/ai-memory-cli/tests/suite/serve_shutdown.rs:146-147]()`).
- **Watcher Control**: `--no-watcher` disables the wiki filesystem watcher to avoid exhausting machine-global FSEvents/inotify limits in test or constrained deployments (`[crates/ai-memory-cli/tests/suite/serve_shutdown.rs:56-58]`, `[crates/ai-memory-cli/tests/suite/shutdown_signals.rs:73-76]()`).

Sources: [crates/ai-memory-cli/tests/suite/shutdown_signals.rs:1-65](), [crates/ai-memory-cli/tests/suite/serve_shutdown.rs:31-147]()

---

## Admission-Webhook Driven Mirroring and Policy Validation

Admission webhooks intercept mutations synchronously before durability:

- **Chaining**: Hooks execute sequentially inside `Wiki::write_page`, passing mutated content through the chain.
- **Failures & Policies**: `Reject` aborts the operation; `Ignore` logs and proceeds.
- **Loop Prevention**: `X-Memory-Skip-Admission-Chain` headers prevent recursive re-invocations.

Sources: [docs/admission-webhooks.md:1-114]()

---

## Architecture & Code Entity Mapping

### Diagram: Natural Language Space to Code Entity Space for Lifecycle Ops

```mermaid
graph LR
    subgraph NL["Natural Language Space"]
        NL1["Pre-migration snapshots"]
        NL2["OKF v0.2 wiki migration"]
        NL3["Data backup and restore"]
        NL4["Agent asset snapshotting"]
        NL5["Server shutdown & signals"]
        NL6["Admission webhooks"]
    end

    subgraph CE["Code Entity Space"]
        CE1["OkfConformance struct (ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs)"]
        CE2["snapshot_before_db_migration & BackupReceipt (ai-memory-wiki/src/backup.rs)"]
        CE3["Restore command runner (ai-memory-cli/src/commands/restore.rs)"]
        CE4["Agent asset discovery (ai-memory-cli/src/commands/backup_agents.rs)"]
        CE5["Signal handlers & serve shutdown (ai-memory-cli/tests/suite/shutdown_signals.rs)"]
        CE6["Admission webhook runner (ai-memory-wiki/src/admission.rs)"]
    end

    NL1 --> CE2
    NL2 --> CE1
    NL3 --> CE3
    NL4 --> CE4
    NL5 --> CE5
    NL6 --> CE6
```

Sources: [crates/ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs:1-46](), [crates/ai-memory-wiki/src/backup.rs:24-58](), [crates/ai-memory-cli/src/commands/restore.rs:83-119](), [crates/ai-memory-cli/src/commands/backup_agents.rs:160-199](), [crates/ai-memory-cli/tests/suite/shutdown_signals.rs:1-30]()

---

### Diagram: Lifecycle and Migration Execution Flow

```mermaid
flowchart TD
    A["Server Startup / CLI Command"] --> B{"Operation Type?"}
    B -->|Serve Start| C["Check 1.x store status"]
    C -->|Legacy Store| D["snapshot_before_db_migration()"]
    D -->|Success| E["OkfConformance migration pass"]
    E -->|Complete| F["Server ready & accepting traffic"]
    
    B -->|Restore Command| G["Verify no sibling ai-memory process"]
    G -->|Safe| H["Stage tarball & open test store"]
    H -->|Valid| I["Atomic rename live directories"]
    
    B -->|Shutdown Signal| J["SIGINT / SIGTERM intercepted"]
    J --> K["Graceful drain within SHUTDOWN_GRACE"]
    K --> L["Truncate SQLite WAL & exit 0"]
```

Sources: [crates/ai-memory-wiki/src/migrations/m2026_09_okf_conformance.rs:69-100](), [crates/ai-memory-cli/src/commands/restore.rs:83-125](), [crates/ai-memory-cli/tests/suite/shutdown_signals.rs:1-40]()

# End of Lifecycle Ops & Migrations page.

---

# Page: Testing & Evaluation

# Testing & Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/tests/suite/main.rs](crates/ai-memory-cli/tests/suite/main.rs)
- [evals/Cargo.toml](evals/Cargo.toml)
- [evals/README.md](evals/README.md)
- [evals/src/ab.rs](evals/src/ab.rs)
- [evals/src/main.rs](evals/src/main.rs)
- [evals/src/retrieval/dataset.rs](evals/src/retrieval/dataset.rs)
- [evals/src/retrieval/mod.rs](evals/src/retrieval/mod.rs)
- [evals/src/retrieval/qa.rs](evals/src/retrieval/qa.rs)
- [evals/src/retrieval/query.rs](evals/src/retrieval/query.rs)
- [evals/src/retrieval/report.rs](evals/src/retrieval/report.rs)
- [evals/src/retrieval/score.rs](evals/src/retrieval/score.rs)
- [evals/src/retrieval/server.rs](evals/src/retrieval/server.rs)
- [evals/tests/smoke.rs](evals/tests/smoke.rs)

</details>



The `ai-memory` codebase employs a multi-layered testing strategy to ensure reliability across its storage, ingestion, and retrieval pipelines. This includes standard unit tests, complex integration tests for the MCP/Admin surface, end-to-end shell scripts for agent handoffs, and a dedicated LLM evaluation harness (`ai-memory-eval`) for measuring consolidation quality and retrieval recall.

### Testing Architecture Overview

The testing infrastructure bridges raw code execution in Rust with the natural language space where LLMs and agents operate.

**Diagram: Testing Layer Coverage**
```mermaid
graph TD
    subgraph "External_Space"
        "handoff_smoke_sh"["handoff_smoke.sh (E2E)"]
        "ai_memory_eval_CLI"["ai_memory_eval CLI (evals/src/main.rs)"]
        "ai_memory_CLI"["ai-memory CLI (crates/ai-memory-cli)"]
    end

    subgraph "Admin_API_Layer"
        "admin_router"["admin_router (crates/ai-memory-mcp)"]
        "AdminState"["AdminState (crates/ai-memory-mcp)"]
    end

    subgraph "Core_Logic"
        "Wiki"["Wiki (crates/ai-memory-wiki)"]
        "Consolidator"["Consolidator (ai_memory_consolidate)"]
        "RetrievalTuning"["RetrievalTuning (ai-memory-store)"]
    end

    subgraph "Storage_Layer"
        "Store"["Store (crates/ai-memory-store)"]
        "WriterHandle"["WriterHandle (crates/ai-memory-store)"]
        "ReaderPool"["ReaderPool (crates/ai-memory-store)"]
    end

    "handoff_smoke_sh" -- "HTTP POST/GET" --> "admin_router"
    "ai_memory_eval_CLI" -- "Direct Call" --> "Consolidator"
    "ai_memory_eval_CLI" -- "Spawns" --> "ai_memory_serve"
    "ai_memory_serve" -- "HTTP/MCP" --> "admin_router"
    "ai_memory_CLI" -- "HTTP/MCP" --> "admin_router"
    "admin_router" -- "Uses" --> "AdminState"
    "AdminState" -- "Coordinates" --> "Wiki"
    "AdminState" -- "Coordinates" --> "Store"
    "Wiki" -- "Mutates" --> "WriterHandle"
    "Store" -- "Wraps" --> "WriterHandle"
    "ReaderPool" -- "Applies" --> "RetrievalTuning"
    "AdminState" -- "Queries" --> "ReaderPool"
```
Sources: [crates/ai-memory-store/tests/suite/mod.rs:1-35](), [evals/src/main.rs:1-14](), [evals/README.md:1-21]()

---

## 9.1 Integration & End-to-End Tests

Integration tests are primarily located in `crates/ai-memory-mcp/tests/suite` and `crates/ai-memory-store/tests/suite`. These tests instantiate a real `AdminState` backed by a temporary directory (`TempDir`) and a live SQLite `Store` to exercise the `admin_router` via `tower::ServiceExt::oneshot`. The `crates/ai-memory-cli/tests/suite/main.rs` harness defines numerous sibling modules (`auth_default_e2e`, `backfill_e2e`, `doctor_e2e`, `packaging`, `plugins`, etc.) covering CLI operations [crates/ai-memory-cli/tests/suite/main.rs:1-54]().

Key coverage areas include admin bootstrapping, project purging/renaming, maintenance tasks (`reorg`, `lint`, `forget-sweep`, `embed`), MCP transport modes (`mcp_bridge_stdio.rs`), and agent messaging. End-to-end smoke scripts validate shell hook ingestion pipelines and secret sanitization under realistic environments.

For details, see [Integration & End-to-End Tests](#9.1).

Sources: [crates/ai-memory-cli/tests/suite/main.rs:1-54](), [crates/ai-memory-store/tests/suite/mod.rs:1-35]()

---

## 9.2 Evaluation Harness & Benchmarks

The `evals/` workspace member contains a specialized binary (`ai-memory-eval`) defined in `evals/src/main.rs` for executing LLM provider A/B comparisons (`ab`), observation projections (`projection`), evidence-sufficiency abstention sweeps (`abstention`), and pinned retrieval benchmarks (`retrieval`) [evals/src/main.rs:1-66](). It is excluded from production binaries but fully integrated into CI testing workflows [evals/README.md:19-24]().

**Diagram: Retrieval Evaluation Pipeline**
```mermaid
graph TD
    subgraph "Dataset_Layer"
        "DatasetVariant"["DatasetVariant (evals/src/retrieval/dataset.rs)"]
    end

    subgraph "Evaluator_Harness"
        "RetrievalArgs"["RetrievalArgs (evals/src/retrieval/mod.rs)"]
        "EvalServer"["EvalServer (evals/src/retrieval/server.rs)"]
    end

    subgraph "Server_Stack"
        "HookIngest"["POST /hook/batch (evals/src/retrieval/ingest.rs)"]
        "MemoryQuery"["memory_query (evals/src/retrieval/query.rs)"]
        "Store"["Store (ai-memory-store)"]
    end

    subgraph "Scoring_And_Reporting"
        "score_question"["score_question (evals/src/retrieval/score.rs)"]
        "Report"["Report (evals/src/retrieval/report.rs)"]
    end

    "DatasetVariant" -- "Loads" --> "RetrievalArgs"
    "RetrievalArgs" -- "Configures" --> "EvalServer"
    "EvalServer" -- "Replays" --> "HookIngest"
    "HookIngest" -- "Writes" --> "Store"
    "EvalServer" -- "Queries" --> "MemoryQuery"
    "MemoryQuery" -- "Reads" --> "Store"
    "MemoryQuery" -- "Outputs" --> "score_question"
    "score_question" -- "Aggregates" --> "Report"
```
Sources: [evals/src/retrieval/mod.rs:1-166](), [evals/src/retrieval/dataset.rs:1-175](), [evals/src/retrieval/query.rs:1-185](), [evals/src/retrieval/score.rs:1-176](), [evals/src/retrieval/report.rs:1-186]()

The harness reports the accuracy/latency/context triple (`hit@k`, `recall@k`, `recall-all@k`, round-trip latency percentiles, and token cost estimations) alongside literal fidelity checks for consolidation prompts [evals/src/retrieval/mod.rs:9-17]().

For details, see [Evaluation Harness & Benchmarks](#9.2).

Sources: [evals/src/main.rs:1-66](), [evals/src/retrieval/mod.rs:1-166](), [evals/README.md:1-111]()

---

## 9.3 Companion Crates & Tools

The `companions/` directory houses peripheral tools, SDKs, services, and graphical interfaces that interface with `ai-memory`. These include TypeScript/Rust client SDKs, bidirectional sync daemons, Tauri/Swift desktop applications, and memory migration importers. Each companion project maintains its own test suites and verification flows within CI.

For details, see [Companion Crates & Tools](#9.3).

Sources: [evals/README.md:19-24]()

---

# Page: Integration & End-to-End Tests

# Integration & End-to-End Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ai-memory-cli/tests/suite/backfill_e2e.rs](crates/ai-memory-cli/tests/suite/backfill_e2e.rs)
- [crates/ai-memory-cli/tests/suite/doctor_e2e.rs](crates/ai-memory-cli/tests/suite/doctor_e2e.rs)
- [crates/ai-memory-cli/tests/suite/e2e_support.rs](crates/ai-memory-cli/tests/suite/e2e_support.rs)
- [crates/ai-memory-cli/tests/suite/external_capture.rs](crates/ai-memory-cli/tests/suite/external_capture.rs)
- [crates/ai-memory-cli/tests/suite/external_capture_powershell.rs](crates/ai-memory-cli/tests/suite/external_capture_powershell.rs)
- [crates/ai-memory-cli/tests/suite/external_capture_ts.rs](crates/ai-memory-cli/tests/suite/external_capture_ts.rs)
- [crates/ai-memory-cli/tests/suite/main.rs](crates/ai-memory-cli/tests/suite/main.rs)
- [crates/ai-memory-cli/tests/suite/message_e2e.rs](crates/ai-memory-cli/tests/suite/message_e2e.rs)
- [crates/ai-memory-hooks/tests/suite/idle_end.rs](crates/ai-memory-hooks/tests/suite/idle_end.rs)
- [crates/ai-memory-mcp/tests/suite/admin_metrics.rs](crates/ai-memory-mcp/tests/suite/admin_metrics.rs)
- [crates/ai-memory-mcp/tests/suite/agent_messages_tools.rs](crates/ai-memory-mcp/tests/suite/agent_messages_tools.rs)
- [crates/ai-memory-mcp/tests/suite/autoscope_multiuser.rs](crates/ai-memory-mcp/tests/suite/autoscope_multiuser.rs)
- [crates/ai-memory-mcp/tests/suite/recap_identity.rs](crates/ai-memory-mcp/tests/suite/recap_identity.rs)
- [crates/ai-memory-mcp/tests/suite/stress_autoscope.rs](crates/ai-memory-mcp/tests/suite/stress_autoscope.rs)
- [crates/ai-memory-store/tests/suite/multi_session.rs](crates/ai-memory-store/tests/suite/multi_session.rs)

</details>



The `ai-memory` project employs a comprehensive suite of tests spanning integration and end-to-end (E2E) methodologies. These tests rigorously verify system correctness from internal store operations through to CLI interactions, agent lifecycle hooks, multi-agent coordination workflows, and multi-actor concurrency under the production authentication and autoscope stack.

This leaf page (9.1) details the integration and E2E test implementations for:

- MCP admin and tool integration suites  
- Store layer integration suites (including multi-session safety and cross-scope protections)  
- Consolidation lifecycle suites  
- CLI end-to-end tests (`doctor`, `backfill`, `message`, packaging, upgrade)  
- Hook shell tests (POSIX & PowerShell) and external capture gating  
- Concurrency and multi-actor stress testing (`stress_autoscope.rs`, `autoscope_multiuser.rs`)  
- Cross-session handoff smoke test and managed workstream acceptance scripts

---

## 1. MCP Admin / Tool Integration Suites

The core MCP tools and admin HTTP API are tested extensively within `crates/ai-memory-mcp/tests/suite`, ensuring that the routing service, auth layers, and tool execution behave correctly.

- **Admin Bootstrap** tests validate `/admin/bootstrap` for dry-run semantics, validation, and LLM provider presence checks. They confirm no DB or disk writes occur when dry-running, and proper errors surface for invalid inputs or missing LLM configurations.  
- **Project Management** covers purge, rename, and move logic—ensuring the SQLite store and physical Markdown wiki on disk remain consistent. Purge explicitly requires a `confirm: true` flag, and renaming moves the project row atomically across indexes and disk folders.  
- **Maintenance & Search** suites exercise reorganization, forget-sweep, and lint endpoints alongside status and full-text search retrieval accuracy.  
- **Backup and Recovery** verify that `.tar.gz` archive streaming includes the SQLite DB snapshot and the wiki content. Reading via DB fallback activates if the Markdown file is absent but the DB has the latest content.  

### MCP Admin Request to Store Layer Mapping

```mermaid
sequenceDiagram
    participant T as "Integration Test"
    participant R as "axum admin_router"
    participant H as "AdminState Handlers"
    participant W as "Wiki Coordinator & Store.Writer"
    participant FS as "Filesystem (.md)"
    participant DB as "SQLite (pages table)"

    T->>R: HTTP POST /admin/write-page (JSON)
    R->>H: write_page_handler(AdminState, Json<WritePageRequest>)
    H->>W: Wiki::write_page()
    W->>FS: atomic_write(page.md)
    W->>DB: upsert_page(new_page)
    DB-->T: confirmation/searchable
```

**Sources:**  
* [crates/ai-memory-mcp/tests/suite/admin_bootstrap.rs:1-108]()  
* [crates/ai-memory-mcp/tests/suite/admin_purge.rs:1-205]()  
* [crates/ai-memory-mcp/tests/suite/admin_phase3.rs:1-183]()  
* [crates/ai-memory-mcp/tests/suite/admin_status_search.rs:1-126]()  
* [crates/ai-memory-mcp/tests/suite/admin_backup.rs:1-166]()  
* [crates/ai-memory-mcp/tests/suite/admin_read_page.rs:1-112]()  
* [crates/ai-memory-mcp/tests/suite/admin_move.rs:1-11]()

---

## 2. Store Layer Integration Suites

Located in `crates/ai-memory-store/tests/suite`, these suites target core SQLite persistence, concurrency guarantees, and cross-session safety invariants at scale:

- **Multi-Session Isolation & Safety (`multi_session.rs`)**: Asserts team and parallel-harness workflows where shared knowledge written by one operator is readable by another in the same project via `author_id` attribution, while session boundaries and handoff batons maintain strict ownership (refusing foreign session IDs or foreign rowids with `StoreError::SessionCollision`) [crates/ai-memory-store/tests/suite/multi_session.rs:1-176]().
- **Retrieval Tuning** tests confirm that `session_recall_routing` boosts episodic content as desired, while abstract vector streams trigger re-ranking only when enabled.  
- **Belief & Authority** suites verify page ranking based on authority tiers (`Semantic` > `Episodic`) among equal scoring candidates.  
- **Agent Messages** exercises cross-project message lifecycle—creating, listing, single-claim enforcement, and cancellation.

**Sources:**  
* [crates/ai-memory-store/tests/suite/multi_session.rs:1-190]()  
* [crates/ai-memory-store/tests/suite/retrieval_tuning_streams.rs:1-267]()  
* [crates/ai-memory-store/tests/suite/belief_authority.rs:1-11]()  
* [crates/ai-memory-store/tests/suite/agent_messages.rs:1-11]()  

---

## 3. Consolidation Lifecycle Suites

Testing complex lifecycle transformations from raw observations into enriched wiki pages within `crates/ai-memory-consolidate/tests/suite`:

- **Aging Lifecycle** covers decay heuristics and forget-sweep pruning.  
- **Dream Pass** focuses on knowledge distillation and cluster sweeps.  
- **Embeddings & Local Embeddings** verify correct generation and indexing from diverse LLM providers and local embedding models (`candle`).  
- **Contradiction Lint** tests the audit tool for detecting inconsistent or contradictory corpus knowledge.

**Sources:**  
* [crates/ai-memory-consolidate/tests/suite/aging_lifecycle.rs:1-11]()  
* [crates/ai-memory-consolidate/tests/suite/cold_cluster_sweep.rs:1-11]()  
* [crates/ai-memory-consolidate/tests/suite/dream_pass.rs:1-11]()  
* [crates/ai-memory-consolidate/tests/suite/embeddings.rs:1-11]()  
* [crates/ai-memory-consolidate/tests/suite/local_embeddings.rs:1-11]()  
* [crates/ai-memory-consolidate/tests/suite/contradiction_lint.rs:1-11]()  

---

## 4. MCP Tool Integration Mapping

The key MCP tools map to core storage, consolidation, and improvement entities as illustrated below:

```mermaid
graph TD
    subgraph "MCP Tools"
        MQ["memory_query"]
        MRP["memory_read_page"]
        MC["memory_consolidate"]
        MAI["memory_auto_improve"]
        ML["memory_lint"]
        MFS["memory_forget_sweep"]
    end

    subgraph "Code Entity Implementations"
        SR["Store::reader::hybrid_search()"]
        SW["Store::writer::upsert_page()"]
        CP["ConsolidationPipeline::run()"]
        AIL["AutoImprovementLoop::run()"]
        LS["LintService::run()"]
        FSW["ForgetSweepWorker::run()"]
    end

    MQ --> SR
    MRP --> SR
    MC --> CP
    MAI --> AIL
    ML --> LS
    MFS --> FSW
```

**Sources:**  
* [crates/ai-memory-core/src/routing_skills/ai-memory-retrieval/SKILL.md:11-20]()  
* [crates/ai-memory-core/src/routing_skills/ai-memory-learning-maintenance/SKILL.md:11-17]()  
* [crates/ai-memory-store/src/lib.rs:1-10]()  
* [crates/ai-memory-consolidate/src/lib.rs:1-10]()  
* [crates/ai-memory-mcp/tests/suite/retrieval_via_tools.rs:1-11]()  
* [crates/ai-memory-mcp/tests/suite/agent_messages_tools.rs:1-11]()  

---

## 5. CLI End-to-End (E2E) Tests

The `crates/ai-memory-cli/tests/suite` directory hosts stateful CLI-driven E2E test suites sharing common harness utilities (`e2e_support.rs`) [crates/ai-memory-cli/tests/suite/e2e_support.rs:1-57](). These spawn the `ai-memory` binary with subcommands and verify real effects against a live `ai-memory serve` child process.

### Doctor Command E2E
- Detects capture gaps by comparing local harness transcripts against sessions captured on the server.  
- Flags missing agents with suggested `install-hooks` remedial commands.  
- Verifies that backfilling previously uncaptured sessions clears the warning.  
Unix-gated due to reliance on POSIX session transcript layouts [crates/ai-memory-cli/tests/suite/doctor_e2e.rs:33-156]().

### Backfill Command E2E
- Seeds a clean project store, imports local harness transcripts by replaying events via `/hook`, and verifies imported sessions become queryable.  
- Validates idempotency (`skipped_non_empty` on second run without `--force`) and dry-run behavior.  
- Ensures redacted sensitive tokens (`sk-*`) do not persist in any form on DB, wiki, or handoff [crates/ai-memory-cli/tests/suite/backfill_e2e.rs:1-82]().

### Message Command E2E
- Verifies cross-project messaging commands (`send`, `list`, `pop`, `cancel`):  
  - Messages appear only to intended recipients and senders.  
  - Messages are claimed exactly once.  
  - Cancellations remove messages from recipient inbox before retrieval.  
- Covers complete messaging lifecycle and enforced claim-once security constraints [crates/ai-memory-cli/tests/suite/message_e2e.rs:1-144]().

### Packaging & Shut Down Signal Tests
- Confirm that the binary is valid and assets are accessible (`packaging.rs`).  
- Validate clean shutdown signals for both stdio and HTTP transports (`serve_shutdown.rs`, `shutdown_signals.rs`) [crates/ai-memory-cli/tests/suite/main.rs:35-49]().

**Sources:**  
* [crates/ai-memory-cli/tests/suite/e2e_support.rs:1-175]()  
* [crates/ai-memory-cli/tests/suite/doctor_e2e.rs:33-160]()  
* [crates/ai-memory-cli/tests/suite/backfill_e2e.rs:1-90]()  
* [crates/ai-memory-cli/tests/suite/message_e2e.rs:1-165]()  
* [crates/ai-memory-cli/tests/suite/main.rs:1-54]()

---

## 6. Hook Shell & External Capture Tests

The agent lifecycle hooks (`hooks/`) and client integrations are tested via shell and PowerShell integration suites:

- **External Capture Gate (`external_capture.rs`, `external_capture_powershell.rs`)**: Verifies the `AI_MEMORY_CAPTURE_OWNER` environment variable effectively suppresses capture POSTs and queues while still allowing handoff GETs and inspection checks (`--check-capture`), preventing duplicate captures by external orchestrators [crates/ai-memory-cli/tests/suite/external_capture.rs:50-123]().
- **Generated TypeScript Integration (`external_capture_ts.rs`)**: Tests the OpenCode plugin generated by `install-hooks` against a loopback Node runtime harness, verifying that `capturePolicy` correctly silences transmission when an external owner is present without silencing context transformations or handoffs [crates/ai-memory-cli/tests/suite/external_capture_ts.rs:1-140]().

**Sources:**  
* [crates/ai-memory-cli/tests/suite/external_capture.rs:1-162]()  
* [crates/ai-memory-cli/tests/suite/external_capture_ts.rs:1-150]()  

---

## 7. Concurrency & Multi-Actor Stress Testing

To guard against data races in the active project cache, mutexes, and LRU eviction order under production wiring, dedicated stress suites run in `crates/ai-memory-mcp/tests/suite`:

- **Autoscope Concurrency Stress (`stress_autoscope.rs`)**: Interleaves `/hook` events (`process_envelope` -> `ActiveProject::set_for`) with `/mcp` tool calls (`actor_key_from_parts` -> `ActiveProject::get_for`) under genuine `tokio::spawn` concurrency across multiple seeded projects [crates/ai-memory-mcp/tests/suite/stress_autoscope.rs:1-138]().
- **Multi-User Autoscope Auth (`autoscope_multiuser.rs`)**: Tests `auto_scope.mode = per_actor` integrated with the production multi-user auth chain (hashed bearer tokens, valid `users` table rows, and middleware mapping credentials to `ActorContext.user`), verifying that isolated actors never leak project state across scopes [crates/ai-memory-mcp/tests/suite/autoscope_multiuser.rs:1-145]().
- **Admin Metrics & Recap Identity (`admin_metrics.rs`, `recap_identity.rs`)**: Validates dual-auth middleware protection on `/admin/metrics` and `/recap`, ensuring metrics counters update while sensitive text canaries never leak into scrape labels [crates/ai-memory-mcp/tests/suite/admin_metrics.rs:1-148]().

**Sources:**  
* [crates/ai-memory-mcp/tests/suite/stress_autoscope.rs:1-140]()  
* [crates/ai-memory-mcp/tests/suite/autoscope_multiuser.rs:1-145]()  
* [crates/ai-memory-mcp/tests/suite/admin_metrics.rs:1-148]()  
* [crates/ai-memory-mcp/tests/suite/recap_identity.rs:1-105]()  

---

## 8. Handoff Smoke Test & Managed Workstream Acceptance

- **Handoff Smoke Test (`tests/e2e/handoff_smoke.sh`)**: Performs an end-to-end smoke test of cross-session handoff and recall by pushing observations through `/hook`, verifying handoff retrieval on session start, and validating that secret redaction sanitizers protect API keys from persistence anywhere.
- **Managed Workstreams**: The aggregate execution of CLI E2E tests, multi-session verification (`multi_session.rs`), and MCP integration suites forms an acceptance pipeline for managed workstreams—ensuring session continuity, scope isolation, and tool completeness across parallel harnesses.

**Sources:**  
* [crates/ai-memory-store/tests/suite/multi_session.rs:1-50]()  
* [crates/ai-memory-cli/tests/suite/main.rs:1-54]()  

---

# Summary Diagram: Natural Language Features to Code Entities

```mermaid
graph TD
    NL["Natural Language Concepts"]
    NL -->|Hooks ingress| HookScripts["hooks/ (POSIX + PowerShell scripts)"]
    NL -->|Session handoffs| Handoff["Store::writer::accept_handoff()"]
    NL -->|CLI commands| CLI["ai-memory CLI binary dispatcher"]

    subgraph "Code Entity Space"
        HookScripts --> HookHandler["ai_memory_hooks::hook_router()"]
        Handoff --> StoreHandoff["ai_memory_store::Store::writer"]
        CLI --> CliCommands["ai_memory_cli::commands"]
    end

    CLI -->|runs| MCPTools["ai_memory_mcp::AiMemoryServer"]
    MCPTools -->|operate on| StoreLayer["ai_memory_store::Store"]
    StoreLayer --> ConsolidatePipeline["ai_memory_consolidate::ConsolidationPipeline"]
    ConsolidatePipeline --> LLMIntegration["ai_memory_llm::LlmProvider"]
```

**Sources:**  
* [crates/ai-memory-cli/tests/suite/main.rs:1-54]()  
* [crates/ai-memory-store/tests/suite/multi_session.rs:1-45]()  

---

# Summary Diagram: MCP Tools to Storage & Consolidation

```mermaid
graph LR
    Tools["MCP Tools (memory_query, memory_consolidate, message, ...)"] --> Store["Store Layer (SQLite DB & Markdown Wiki)"]
    Store --> Consolidate["Consolidation Pipeline (ConsolidationPipeline::run)"]
    Consolidate --> AutoImprove["Auto-Improvement & Lint Tools (LintService::run)"]
    AutoImprove --> Store
```

**Sources:**  
* [crates/ai-memory-mcp/tests/suite/stress_autoscope.rs:1-135]()  
* [crates/ai-memory-mcp/tests/suite/admin_metrics.rs:1-120]()

---

# Page: Evaluation Harness & Benchmarks

# Evaluation Harness & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/benchmarks/README.md](docs/benchmarks/README.md)
- [docs/benchmarks/longmemeval-s-3.3.0-release.md](docs/benchmarks/longmemeval-s-3.3.0-release.md)
- [docs/benchmarks/longmemeval-s-decomposition-2026-10-12.md](docs/benchmarks/longmemeval-s-decomposition-2026-10-12.md)
- [docs/benchmarks/retrieval-ab-r2.md](docs/benchmarks/retrieval-ab-r2.md)
- [docs/comparison.md](docs/comparison.md)
- [docs/competitive-parity.md](docs/competitive-parity.md)
- [docs/research-2026-landscape.md](docs/research-2026-landscape.md)
- [evals/Cargo.toml](evals/Cargo.toml)
- [evals/README.md](evals/README.md)
- [evals/fixtures/abstention/v1.json](evals/fixtures/abstention/v1.json)
- [evals/src/ab.rs](evals/src/ab.rs)
- [evals/src/abstention.rs](evals/src/abstention.rs)
- [evals/src/main.rs](evals/src/main.rs)
- [evals/src/retrieval/dataset.rs](evals/src/retrieval/dataset.rs)
- [evals/src/retrieval/grep.rs](evals/src/retrieval/grep.rs)
- [evals/src/retrieval/ingest.rs](evals/src/retrieval/ingest.rs)
- [evals/src/retrieval/mod.rs](evals/src/retrieval/mod.rs)
- [evals/src/retrieval/qa.rs](evals/src/retrieval/qa.rs)
- [evals/src/retrieval/query.rs](evals/src/retrieval/query.rs)
- [evals/src/retrieval/reachability.rs](evals/src/retrieval/reachability.rs)
- [evals/src/retrieval/report.rs](evals/src/retrieval/report.rs)
- [evals/src/retrieval/score.rs](evals/src/retrieval/score.rs)
- [evals/src/retrieval/server.rs](evals/src/retrieval/server.rs)
- [evals/tests/smoke.rs](evals/tests/smoke.rs)

</details>



The `evals/` directory hosts a Rust-based evaluation harness aimed at comprehensive testing and benchmarking of `ai-memory`'s consolidation prompts and retrieval subsystems. It supports comparative A/B testing of large language model (LLM) providers on the consolidation pipeline, fidelity checks on prompt projections without LLMs, offline evidence-sufficiency abstention checks, and an end-to-end retrieval benchmark using the LongMemEval dataset.

This harness is an independent workspace member, separate from the production `ai-memory` binary and container images [evals/README.md:19-25]().

Sources: [evals/README.md:1-25](), [evals/src/main.rs:1-16]()

---

## Purpose and Scope

This evaluation setup targets reproducibility, tooling visibility, and precision in testing:

- **Consolidation Prompt Fidelity:** Examines how closely LLMs follow the consolidation prompt instructions, capturing any losses or hallucinations in structured output [evals/README.md:5-8]().
- **Structured Output Parsing:** Validates model completions against the expected JSON schema using `ai_memory_llm::complete_structured` to detect parse failures [evals/README.md:41-44]().
- **Retrieval Accuracy:** Measures standard IR metrics such as `hit@k`, `recall@k`, and `recall-all@k` on the LongMemEval-S question dataset [evals/src/retrieval/score.rs:1-16](), [docs/benchmarks/retrieval-ab-r2.md:7-8]().
- **Retrieval Latency:** Reports median and 95th-percentile round-trip times for `memory_query` across the MCP server endpoint [docs/benchmarks/retrieval-ab-r2.md:7-12]().
- **Context Token Consumption:** Estimates the token load an agent would incur reading the retrieval results, based on title and snippet size heuristics (`chars/4`) [docs/benchmarks/retrieval-ab-r2.md:9-12]().
- **End-to-End QA-Accuracy:** Optional mode where an LLM synthesizes answers using the retrieved context which are then graded by an LLM judge [docs/benchmarks/retrieval-ab-r2.md:17-23]().
- **Abstention & Evidence Sufficiency:** Offline threshold sweeps over versioned answerable, hard-negative, conflicting, partial, and missing-channel fixtures [evals/README.md:15-18]().

Sources: [evals/README.md:1-25](), [evals/src/retrieval/score.rs:1-16](), [docs/benchmarks/retrieval-ab-r2.md:7-23]()

---

## Architecture and Data Flow

The `ai-memory-eval` binary exposes four main subcommands through `evals/src/main.rs`:

- `ab`: Runs side-by-side comparisons of two LLM providers on the consolidation prompt and scores literal fidelity [evals/README.md:5-8]().
- `projection`: Performs zero-LLM analysis of which input facts the observation projection keeps for prompt construction [evals/README.md:9-11]().
- `retrieval`: Drives the LongMemEval retrieval benchmark end-to-end through an `ai-memory serve` subprocess, including ingestion and querying of haystack sessions [evals/README.md:12-14]().
- `abstention`: Evaluates evidence sufficiency and response abstention thresholds against versioned fixtures [evals/README.md:15-18]().

```mermaid
graph TD
    A["ai-memory-eval"] --> B{"Command"}
    B -- "Ab(AbArgs)" --> C["ab::run()"]
    B -- "Projection(ProjectionArgs)" --> D["projection::run()"]
    B -- "Retrieval(RetrievalArgs)" --> E["retrieval::run()"]
    B -- "Abstention(AbstentionArgs)" --> F["abstention::run()"]

    subgraph "ab subcommand"
        C --> G["LLM Consolidation A/B Test"]
        G --> H["Load JSON fixtures (evals/fixtures/)"]
        G --> I["Build batch request (ai_memory_consolidate::build_batch_request)"]
        G --> J["Complete Structured (ai_memory_llm::complete_structured)"]
        G --> K["Score literal fidelity via evals::fidelity"]
    end

    subgraph "retrieval subcommand"
        E --> L["Start ai-memory serve subprocess (EvalServer)"]
        L --> M["Replay haystack sessions (POST /hook/batch)"]
        L --> N["Query server via MCP memory_query"]
        N --> O["Score retrieval with score::score_question"]
        O --> P["Produce markdown + JSON reports via evals::retrieval::report"]
    end
```

Sources: [evals/src/main.rs:25-66](), [evals/README.md:3-25]()

---

### Retrieval Harness Data Flow

The retrieval subcommand orchestrates a controlled environment where sessions from the LongMemEval-S dataset are ingested into a fresh, isolated `ai-memory serve` instance, and then queries are run over this ingested data to compute retrieval metrics.

```mermaid
graph TD
    D["LongMemEval-S Dataset"] --> R["retrieval::run()"]
    R --> Q["Question iterator"]
    R --> S["EvalServer (ai-memory serve subprocess)"]
    Q --> I["Ingest haystack sessions (ingest::project_for)"]
    I --> H["POST /hook/batch"]
    H --> AS["ai-memory serve writes sessions"]
    Q --> MQ["Query memory_query over MCP"]
    MQ --> MCP["MCP /memory_query handler on server"]
    MCP --> AS
    AS --> MQ["Return ranked hits"]
    MQ --> SC["score::score_question for metrics"]
    SC --> R
    R --> RP["report::to_markdown + JSON report"]
    RP --> O["Output directory (evals/runs/<timestamp>)"]
```

Sources: [evals/src/retrieval/mod.rs:1-41](), [evals/src/retrieval/ingest.rs:1-10](), [evals/src/retrieval/query.rs:1-40](), [evals/src/retrieval/score.rs:54-117](), [evals/src/retrieval/report.rs:20-46]()

---

### Core Submodules under `evals/src/retrieval/`

The retrieval harness is modularized into specialized subcomponents:

- **`dataset.rs`**: Manages dataset loading, variant selection (`Variant::S`, `Variant::SCleaned`), dataset downloading, and question record parsing [evals/src/retrieval/dataset.rs:1-98]().
- **`ingest.rs`**: Handles session replay modes (`IngestMode::Hooks`, `IngestMode::WholeSession`, `IngestMode::CapturedSession`) and date prefix injection [evals/src/retrieval/ingest.rs:1-50]().
- **`query.rs`**: Interacts with the running `EvalServer` via MCP `memory_query`, parsing responses into `Retrieved` items and `HitContext` structures [evals/src/retrieval/query.rs:1-100]().
- **`score.rs`**: Implements `score_question` computing `hit@k`, `recall@k`, and `recall-all@k` alongside latencies and token estimates [evals/src/retrieval/score.rs:24-117]().
- **`report.rs`**: Formats structured results into JSON and human-readable Markdown reports containing hardware metadata and git commit hashes [evals/src/retrieval/report.rs:20-186]().
- **`qa.rs`**: Optional R2b QA-accuracy module that synthesizes answers via LLM and grades them using an LLM-as-judge [evals/src/retrieval/qa.rs:1-167]().
- **`grep.rs`**: Provides an offline whole-session term-overlap baseline evaluator without running an `ai-memory` server [evals/src/retrieval/mod.rs:25-30]().
- **`reachability.rs`**: Analyzes whether answer-bearing turns survive into pages, observations, and embedding windows [evals/src/retrieval/mod.rs:25-30]().

Sources: [evals/src/retrieval/mod.rs:33-41](), [evals/src/retrieval/score.rs:24-117](), [evals/src/retrieval/report.rs:20-186](), [evals/src/retrieval/qa.rs:1-167]()

---

## Published Benchmarks

Published retrieval benchmarks live in `docs/benchmarks/`, containing fully verifiable provenance including dataset checksums, git commits, and system info [docs/benchmarks/README.md:1-11]().

| Date       | Dataset        | Mode                        | Overall hit@5 | Report File                                      |
|------------|----------------|-----------------------------|---------------|-------------------------------------------------|
| 2026-10-29 | LongMemEval-S  | Zero-LLM FTS + Obs Stream (3.3.0) | **0.951** | [longmemeval-s-3.3.0-release.md]()               |
| 2026-10-29 | LongMemEval-S  | Local Embeddings + Obs Stream (3.3.0) | **0.945** | [longmemeval-s-3.3.0-release.md]()               |
| 2026-10-13 | LongMemEval-S  | Zero-LLM FTS + Obs Stream (3.0.0) | 0.951         | [longmemeval-s-3.0.0-release.md]()               |
| 2026-10-13 | LongMemEval-S  | Local Embeddings + Obs Stream (3.0.0) | 0.945         | [longmemeval-s-3.0.0-release.md]()               |
| 2026-09-21 | LongMemEval-S  | Local Embeddings (2.4 RC)    | 0.815         | [retrieval-ab-r2.md]()                            |
| 2026-09-21 | LongMemEval-S  | Zero-LLM, stopword-filtered FTS | 0.666         | [retrieval-ab-r2.md]()                            |

The observation stream introduction in version 3.0 (retained through 3.3.0) significantly boosts zero-LLM retrieval performance from 0.662 up to 0.951 [docs/benchmarks/retrieval-ab-r2.md:100-110]().

Sources: [docs/benchmarks/README.md:1-47](), [docs/benchmarks/retrieval-ab-r2.md:100-110]()

---

## Natural Language to Code Entity Mapping Diagrams

### Diagram 1: Linking Natural Evaluation Concepts to Code Modules in `evals/`

```mermaid
graph TD
    A["Natural Language: Consolidation A/B"] --> B["evals::ab"]
    A --> C["ai_memory_consolidate::build_batch_request"]
    A --> D["ai_memory_llm::complete_structured"]

    E["Natural Language: Literal Fidelity Scoring"] --> F["evals::fidelity"]
    G["Natural Language: Fixtures"] --> H["evals/fixtures/*.json"]

    I["Natural Language: Projection (zero-LLM)"] --> J["evals::projection"]

    K["Natural Language: Retrieval Benchmark"] --> L["evals::retrieval"]
    L --> M["evals::retrieval::dataset"]
    L --> N["evals::retrieval::ingest"]
    L --> O["evals::retrieval::query"]
    L --> P["evals::retrieval::score"]
    L --> Q["evals::retrieval::report"]
    L --> R["evals::retrieval::server"]
    L --> S["evals::retrieval::qa"]
    L --> T["evals::retrieval::grep"]
```

Sources: [evals/src/main.rs:1-66](), [evals/src/retrieval/mod.rs:33-41](), [evals/README.md:1-25]()

---

### Diagram 2: Retrieval Harness Data Flow Bridging Natural Language Concepts to Code & Executables

```mermaid
flowchart LR
    subgraph Dataset
        DS["DatasetVariant / Question"]
    end

    subgraph EvalHarness
        RH["retrieval::run()"]
        HI["ingest::project_for()"]
        MQ["query::memory_query()"]
        SC["score::score_question()"]
        RP["report::to_markdown()"]
    end

    subgraph ServerProcess
        SERVE["EvalServer (ai-memory serve)"]
        HHOOK["POST /hook/batch"]
        MCP["memory_query MCP tool"]
        STORE["SQLite Store & Wiki Markdown"]
    end

    DS --> RH
    RH --> HI
    HI --> HHOOK
    HHOOK --> SERVE
    SERVE --> STORE
    RH --> MQ
    MQ --> MCP
    MCP --> SERVE
    SERVE --> MQ
    MQ --> SC
    SC --> RP
```

Sources: [evals/src/retrieval/mod.rs:1-41](), [evals/src/retrieval/ingest.rs:1-50](), [evals/src/retrieval/query.rs:1-100](), [evals/src/retrieval/score.rs:54-117](), [evals/src/retrieval/report.rs:20-186]()

---

# Summary

The evaluation harnesses under `evals/` provide objective, automated verification for critical subsystems in `ai-memory`:
- The `ab` and `projection` modules evaluate prompt adherence, structured JSON extraction, and literal fidelity.
- The `retrieval` module measures search effectiveness across the full stack using `hit@k`, `recall@k`, round-trip latency, and token consumption metrics.
- The `abstention` module audits evidence sufficiency against versioned test fixtures.
- All published baselines in `docs/benchmarks/` maintain strict provenance tracking via git commits and dataset checksums.

Sources: [evals/README.md:1-25](), [evals/src/main.rs:1-66](), [docs/benchmarks/README.md:1-11]()

---

# Page: Companion Crates & Tools

# Companion Crates & Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companions/ai-memory-importer/Cargo.lock](companions/ai-memory-importer/Cargo.lock)
- [companions/ai-memory-importer/Cargo.toml](companions/ai-memory-importer/Cargo.toml)
- [companions/ai-memory-importer/README.md](companions/ai-memory-importer/README.md)
- [companions/ai-memory-importer/src/agentmemory/mock.rs](companions/ai-memory-importer/src/agentmemory/mock.rs)
- [companions/ai-memory-importer/src/document.rs](companions/ai-memory-importer/src/document.rs)
- [companions/ai-memory-importer/src/main.rs](companions/ai-memory-importer/src/main.rs)
- [companions/ai-memory-importer/src/mcp.rs](companions/ai-memory-importer/src/mcp.rs)
- [companions/ai-memory-wikisync/Cargo.lock](companions/ai-memory-wikisync/Cargo.lock)
- [companions/ai-memory-wikisync/Cargo.toml](companions/ai-memory-wikisync/Cargo.toml)
- [companions/ai-memory-wikisync/README.md](companions/ai-memory-wikisync/README.md)
- [companions/ai-memory-wikisync/src/bidi.rs](companions/ai-memory-wikisync/src/bidi.rs)
- [companions/ai-memory-wikisync/src/client.rs](companions/ai-memory-wikisync/src/client.rs)
- [companions/ai-memory-wikisync/src/lib.rs](companions/ai-memory-wikisync/src/lib.rs)
- [companions/ai-memory-wikisync/src/main.rs](companions/ai-memory-wikisync/src/main.rs)
- [companions/ai-memory-wikisync/src/mcp.rs](companions/ai-memory-wikisync/src/mcp.rs)
- [companions/ai-memory-wikisync/src/state.rs](companions/ai-memory-wikisync/src/state.rs)
- [companions/ai-memory-wikisync/src/sync.rs](companions/ai-memory-wikisync/src/sync.rs)
- [companions/ai-memory-wikisync/tests/api_server.rs](companions/ai-memory-wikisync/tests/api_server.rs)
- [docs/companion-crates.md](docs/companion-crates.md)
- [docs/design-client-sdk.md](docs/design-client-sdk.md)

</details>



This page provides an overview of the optional companion projects housed in the `companions/` directory that extend core `ai-memory` functionality. These companions interact solely through public APIs (HTTP and MCP) and do not modify the core server code or directly access its storage. For detailed technical breakdowns, refer to the child pages linked throughout this overview.

Sources: [docs/companion-crates.md:1-23]()

---

## Companion Integration Rules

The companion projects operate under strict integration principles to preserve the modularity and security of the core `ai-memory` server [docs/companion-crates.md:24-56]():
- **Allowed interactions:** Companions may query read-only `/api/v1` HTTP endpoints [docs/companion-crates.md:33-34](), call public MCP tools (`memory_write_page`, `memory_delete_page`, `memory_read_page`, `memory_query`) [docs/companion-crates.md:35-36](), invoke operator admin endpoints (`/admin/write-page`, `/admin/delete-page`) [docs/companion-crates.md:37-39](), and supply alternative static SPAs via `--web-ui-dir` [docs/companion-crates.md:40-41]().
- **Prohibited actions:** Companions must not become Cargo workspace members of core by default [docs/companion-crates.md:47-49](), add unneeded core MCP tools or admin endpoints [docs/companion-crates.md:50-51](), write wiki files or SQLite rows directly [docs/companion-crates.md:52](), or bypass authorization (`AuthLevel::authorize`), admission webhooks, actor attribution, or scope resolution [docs/companion-crates.md:53-55]().

```mermaid
flowchart TB
  subgraph "Companion Workspace"
    UI["UI / CLI / Custom Logic"]
    Queue["Queue / State / Replay"]
  end

  subgraph "ai-memory Core Server"
    API["/api/v1 read-only api/v1"]
    MCP["/mcp transport (memory_write_page, memory_query)"]
    Admin["/admin/* endpoints"]
    Storage["Wiki + SQLite Store"]
  end

  UI -->|HTTP GET| API
  UI -->|HTTP POST JSON-RPC| MCP
  Queue -->|Conditional MCP Write| MCP
  Admin --> Storage
  MCP --> Storage
```
Sources: [docs/companion-crates.md:10-22]()

---

## Importer (Agent Memory Migration)

The `ai-memory-importer` crate (`companions/ai-memory-importer/`) facilitates migration and ingestion of external memory corpora into `ai-memory` without expanding the core server surface area [companions/ai-memory-importer/README.md:1-6](). It supports OH-My-ClaudeCode (OMC) markdown wiki directories, generic external-conversation JSON envelopes replayed via `/hook/batch`, Obsidian vault agentmemory exports, and bounded local document extraction (PDF, DOCX, XLSX, text) [companions/ai-memory-importer/src/main.rs:43-54](), [companions/ai-memory-importer/README.md:8-135]().

For detailed migration mechanics, manifest schemas, and MCP precondition handling, see [Importer (Agent Memory Migration)](#9.3.4).

Sources: [docs/companion-crates.md:116-134](), [companions/ai-memory-importer/src/main.rs:35-55]()

---

## Desktop & macOS Menubar Apps

The desktop ecosystem includes the Tauri-based cross-platform desktop application (`companions/ai-memory-desktop`) and the native Swift macOS menubar application (`companions/ai-memory-macos`). These tools provide local graphical control planes, menubar quick status access, LaunchAgent coordination, log inspection, and server lifecycle supervision over loopback HTTP interfaces.

For details on the Tauri configuration, Swift `AppModel`, `LaunchdController`, and capture-and-dedup plans, see [Desktop & macOS Menubar Apps](#9.3.3).

Sources: [docs/companion-crates.md:1-23]()

---

## TypeScript SDK & Programmatic Clients

The TypeScript SDK resides under `companions/ai-memory-ts` alongside the Rust `ai-memory-client` crate. It provides typed, documented, and tested client libraries for JavaScript and TypeScript applications to interact with `ai-memory` over HTTP and MCP surfaces without raw JSON-RPC management.

For details on schema modules, client test suites, and programmatic access patterns, see [TypeScript SDK & Programmatic Clients](#9.3.1).

Sources: [docs/companion-crates.md:88-97]()

---

## Relay & Wikisync Services

The companion services package external lifecycle event delivery and team wiki synchronization:
- `ai-memory-relay` provides a local durable queue that batches and retries external lifecycle events via `/hook/batch`, preserving session provenance and idempotent retry keys [docs/companion-crates.md:99-114]().
- `ai-memory-wikisync` is a bidirectional sync daemon that synchronizes explicitly allowlisted page families between a running `ai-memory` server and a git repository, using three-way comparison and executing all writes through conditional MCP tools [companions/ai-memory-wikisync/README.md:1-112](), [companions/ai-memory-wikisync/src/bidi.rs:1-16]().

For test harnesses, state tracking (`state.json`), and conflict resolution policies (`--prefer`), see [Relay & Wikisync Services](#9.3.2).

Sources: [docs/companion-crates.md:70-115](), [companions/ai-memory-wikisync/README.md:1-20]()

---

## Companion Crates CI Validation

Companion crates maintain independent workspaces and are excluded from the root `cargo test --workspace` build graph [docs/companion-crates.md:116-121](). However, they are continuously validated via dedicated CI jobs that enforce code formatting, Clippy rules, and test coverage.

```mermaid
flowchart LR
  Trigger["GitHub Actions Workflow"]
  CI["ci.yml Workflow"]
  Job["companions / windows Jobs"]

  Trigger --> CI
  CI --> Job
  Job --> Lint["cargo fmt --check"]
  Job --> Clip["cargo clippy --manifest-path companions/... -D warnings"]
  Job --> Test["cargo test --manifest-path companions/..."]
```

Sources: [companions/ai-memory-wikisync/README.md:20-32](), [companions/ai-memory-importer/README.md:4-7]()

---

# Page: TypeScript SDK & Programmatic Clients

# TypeScript SDK & Programmatic Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/codeql/extensions/ai-memory-models/codeql-pack.yml](.github/codeql/extensions/ai-memory-models/codeql-pack.yml)
- [.github/codeql/extensions/ai-memory-models/models/log-barriers.model.yml](.github/codeql/extensions/ai-memory-models/models/log-barriers.model.yml)
- [.github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml](.github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml)
- [companions/ai-memory-client/src/lib.rs](companions/ai-memory-client/src/lib.rs)
- [companions/ai-memory-importer/src/agentmemory/export.rs](companions/ai-memory-importer/src/agentmemory/export.rs)
- [companions/ai-memory-importer/src/agentmemory/mod.rs](companions/ai-memory-importer/src/agentmemory/mod.rs)
- [companions/ai-memory-ts/CHANGELOG.md](companions/ai-memory-ts/CHANGELOG.md)
- [companions/ai-memory-ts/README.md](companions/ai-memory-ts/README.md)
- [companions/ai-memory-ts/docs/arguments.md](companions/ai-memory-ts/docs/arguments.md)
- [companions/ai-memory-ts/schema/tools.json](companions/ai-memory-ts/schema/tools.json)
- [companions/ai-memory-ts/src/capabilities.ts](companions/ai-memory-ts/src/capabilities.ts)
- [companions/ai-memory-ts/src/client.ts](companions/ai-memory-ts/src/client.ts)
- [companions/ai-memory-ts/src/core.ts](companions/ai-memory-ts/src/core.ts)
- [companions/ai-memory-ts/src/coverage.ts](companions/ai-memory-ts/src/coverage.ts)
- [companions/ai-memory-ts/src/types.ts](companions/ai-memory-ts/src/types.ts)
- [companions/ai-memory-ts/test/integration/reads.test.ts](companions/ai-memory-ts/test/integration/reads.test.ts)
- [companions/ai-memory-ts/test/unit/client.test.ts](companions/ai-memory-ts/test/unit/client.test.ts)
- [companions/ai-memory-ts/test/unit/transport.test.ts](companions/ai-memory-ts/test/unit/transport.test.ts)
- [crates/ai-memory-cli/src/commands/recovery.rs](crates/ai-memory-cli/src/commands/recovery.rs)
- [crates/ai-memory-cli/src/commands/user.rs](crates/ai-memory-cli/src/commands/user.rs)
- [crates/ai-memory-cli/tests/suite/repo_layout.rs](crates/ai-memory-cli/tests/suite/repo_layout.rs)
- [crates/ai-memory-wiki/src/ledger.rs](crates/ai-memory-wiki/src/ledger.rs)

</details>



## Purpose and Scope

This page details the design, implementation, and usage of the **TypeScript SDK** (`companions/ai-memory-ts`) and the **Rust client crate** (`ai-memory-client`) companion projects. These companions enable programmatic access to ai-memory's storage, query, and handoff features via typed, scoped, and error-aware client libraries.

The SDKs wrap the server's Model Context Protocol (MCP) tools and HTTP REST APIs, offering abstractions, typed exceptions, and validations without requiring direct storage manipulation or agent hook execution.

Sources: 
- `companions/ai-memory-ts/src/client.ts:1-216` []()
- `companions/ai-memory-ts/CHANGELOG.md:1-53` []()

---

## 1. Overview of TypeScript SDK and Rust Client Crate

### 1.1 Companion Project Role
- **Core Separation:** ai-memory core is a single binary managing the Markdown wiki, SQLite store, and MCP interfaces. Companion crates provide clients built strictly on public HTTP and MCP surfaces without opening storage files.
- **TypeScript SDK (`companions/ai-memory-ts`):** Used by editor plugins, TypeScript agents, and web tools for typed RPC operations [companions/ai-memory-ts/CHANGELOG.md:41-52]().
- **Rust Client Crate (`companions/ai-memory-client`):** Provides internal privacy functions, credential scrubbing, and typed wrappers for Rust-native importers and relays.

Sources: 
- `companions/ai-memory-ts/CHANGELOG.md:41-53` []()

### 1.2 Client SDK Design Goals
- **Fully Typed Interfaces:** Mappings for MCP tools, REST endpoints, and identity discovery (`AiMemoryClient`, `PagesNamespace`) [companions/ai-memory-ts/src/client.ts:1-165]() [companions/ai-memory-ts/src/types.ts:1-92]().
- **Typed Error Taxonomy:** Explicit exception classes (`PreconditionFailedError`, `ArgumentError`, `ProtocolError`) for robust error management [companions/ai-memory-ts/test/unit/client.test.ts:88-95]() [companions/ai-memory-ts/src/core.ts:16]().
- **Scope Enforcement:** Workspace and project 3-tuple validation on client method arguments via `scope.ts` and `Core.scope()` [companions/ai-memory-ts/src/core.ts:118-121]().

Sources:
- `companions/ai-memory-ts/src/client.ts:1-165` []()
- `companions/ai-memory-ts/src/core.ts:16-121` []()
- `companions/ai-memory-ts/test/unit/client.test.ts:88-95` []()

---

## 2. The TypeScript SDK `companions/ai-memory-ts`

### 2.1 Core Classes and Plumbing
- **`AiMemoryClient` (`src/client.ts`)**: Central client class managing namespace access (`pages`, `handoffs`, `messages`), scope resolution, and initialization [companions/ai-memory-ts/src/client.ts:1-165]().
- **`Core` (`src/core.ts`)**: Manages session handshakes via `Core.#initialize`, tool schema indexing via `Core.toolIndex()`, and JSON-RPC invocation via `Core.invoke()` and `Core.callTool()` [companions/ai-memory-ts/src/core.ts:107-194]().
- **`PagesNamespace` (`src/client.ts`)**: Implements `write()`, `patch()`, `read()`, and `delete()` methods, translating camelCase arguments to server wire formats [companions/ai-memory-ts/src/client.ts:164-216]() [companions/ai-memory-ts/src/types.ts:56-186]().

Sources:
- `companions/ai-memory-ts/src/client.ts:1-216` []()
- `companions/ai-memory-ts/src/core.ts:107-194` []()
- `companions/ai-memory-ts/src/types.ts:56-186` []()

### 2.2 Schema and Coverage Validation
- **Tool Coverage Registry (`src/coverage.ts`)**: Classifies server tools as wrapped or unwrapped, enumerating valid wire arguments and checking them against `schema/tools.json` [companions/ai-memory-ts/src/coverage.ts:11-217]() [companions/ai-memory-ts/schema/tools.json:1-60]().
- **Branded Types (`src/types.ts`)**: Defines `UntrustedText` to remind consumers that memory data is historical context, not direct executable instructions [companions/ai-memory-ts/src/types.ts:17-24]().

Sources:
- `companions/ai-memory-ts/src/coverage.ts:11-217` []()
- `companions/ai-memory-ts/schema/tools.json:1-60` []()
- `companions/ai-memory-ts/src/types.ts:17-24` []()

---

## 3. The Rust Client Crate `companions/ai-memory-client`

### 3.1 Importers and Privacy Functions
- The Rust client and importer modules (`companions/ai-memory-importer/src/agentmemory/mod.rs`) perform validation on destination prefixes (`validate_dest_prefix`), sanitize record IDs (`validate_id`), and check for embedded credentials via `ai_memory_client::reject_sensitive()` [companions/ai-memory-importer/src/agentmemory/mod.rs:86-142]().
- Path confinement is enforced via CodeQL-modeled barriers such as `ai_memory_wiki::confinement::tree_path` [.github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml:23-27]().

Sources:
- `companions/ai-memory-importer/src/agentmemory/mod.rs:86-142` []()
- `.github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml:23-28` []()

---

## 4. Diagrams Bridging Natural Language to Code Entities

### Diagram 1: Natural Language Execution to TypeScript SDK Code Entities

```mermaid
flowchart TD
  Agent["AgentOrToolWorkspace (\"Natural Language / CLI Space\")"]
  SDK["AiMemoryClient (\"companions/ai-memory-ts/src/client.ts\")"]
  Core["CoreClass (\"companions/ai-memory-ts/src/core.ts\")"]
  PagesNs["PagesNamespace (\"companions/ai-memory-ts/src/client.ts\")"]
  ScopeMod["resolveScope (\"companions/ai-memory-ts/src/scope.ts\")"]
  Transport["TransportLayer (\"companions/ai-memory-ts/src/transport.ts\")"]
  Coverage["TOOL_COVERAGE (\"companions/ai-memory-ts/src/coverage.ts\")"]
  Schema["ToolsJsonSchema (\"companions/ai-memory-ts/schema/tools.json\")"]
  Server["AiMemoryServerMCP (\"/mcp endpoint\")"]

  Agent -->|"invokes methods"| SDK
  SDK --> Core
  SDK --> PagesNs
  PagesNs --> ScopeMod
  Core --> Coverage
  Coverage --> Schema
  Core --> Transport
  Transport -->|"tools/call JSON-RPC"| Server
```

Sources:
- `companions/ai-memory-ts/src/client.ts:1-216` []()
- `companions/ai-memory-ts/src/core.ts:107-194` []()
- `companions/ai-memory-ts/src/coverage.ts:11-217` []()
- `companions/ai-memory-ts/schema/tools.json:1-60` []()

### Diagram 2: Rust Companion Client & Importer Path Confinement

```mermaid
flowchart TD
  RustCli["RustImporterTool (\"Natural Language Ingest\")"]
  Module["AgentMemoryModule (\"companions/ai-memory-importer/src/agentmemory/mod.rs\")"]
  ValidatePrefix["validate_dest_prefix()"]
  ValidateId["validate_id()"]
  RejectSens["reject_sensitive()"]
  TreePath["ai_memory_wiki::confinement::tree_path"]
  ClientCrate["AiMemoryClientCrate (\"companions/ai-memory-client\")"]
  ServerStorage["AiMemoryDerivedStore (\"SQLite / Markdown\")"]

  RustCli --> Module
  Module --> ValidatePrefix
  Module --> ValidateId
  Module --> RejectSens
  ValidatePrefix --> TreePath
  Module --> ClientCrate
  ClientCrate -->|"scoped MCP calls"| ServerStorage
```

Sources:
- `companions/ai-memory-importer/src/agentmemory/mod.rs:86-142` []()
- `.github/codeql/extensions/ai-memory-models/models/path-barriers.model.yml:23-28` []()

---

## 5. Summary Table of Key Client SDK Components

| Component | Description | Location |
|---|---|---|
| `AiMemoryClient` | Main SDK client class; calls MCP tools and API with scope checks | `companions/ai-memory-ts/src/client.ts` |
| `Core` | Shared plumbing for initialization, tool indexing, and RPC invocation | `companions/ai-memory-ts/src/core.ts` |
| `TOOL_COVERAGE` | Tool classification registry and schema verification | `companions/ai-memory-ts/src/coverage.ts` |
| Scope & Errors | Scope validation and typed exception hierarchy | `companions/ai-memory-ts/src/scope.ts`, `src/errors.ts` |
| Importer Module | Vault conversion and path safety rules | `companions/ai-memory-importer/src/agentmemory/mod.rs` |

Sources:
- `companions/ai-memory-ts/src/client.ts:1-165` []()
- `companions/ai-memory-ts/src/core.ts:107-194` []()
- `companions/ai-memory-ts/src/coverage.ts:11-217` []()
- `companions/ai-memory-importer/src/agentmemory/mod.rs:86-142` []()

---

# Page: Relay & Wikisync Services

# Relay & Wikisync Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companions/ai-memory-relay/README.md](companions/ai-memory-relay/README.md)
- [companions/ai-memory-relay/src/ack.rs](companions/ai-memory-relay/src/ack.rs)
- [companions/ai-memory-relay/src/http.rs](companions/ai-memory-relay/src/http.rs)
- [companions/ai-memory-relay/src/queue.rs](companions/ai-memory-relay/src/queue.rs)
- [companions/ai-memory-relay/src/relay.rs](companions/ai-memory-relay/src/relay.rs)
- [companions/ai-memory-relay/tests/relay.rs](companions/ai-memory-relay/tests/relay.rs)
- [companions/ai-memory-wikisync/Cargo.lock](companions/ai-memory-wikisync/Cargo.lock)
- [companions/ai-memory-wikisync/Cargo.toml](companions/ai-memory-wikisync/Cargo.toml)
- [companions/ai-memory-wikisync/README.md](companions/ai-memory-wikisync/README.md)
- [companions/ai-memory-wikisync/src/bidi.rs](companions/ai-memory-wikisync/src/bidi.rs)
- [companions/ai-memory-wikisync/src/client.rs](companions/ai-memory-wikisync/src/client.rs)
- [companions/ai-memory-wikisync/src/lib.rs](companions/ai-memory-wikisync/src/lib.rs)
- [companions/ai-memory-wikisync/src/main.rs](companions/ai-memory-wikisync/src/main.rs)
- [companions/ai-memory-wikisync/src/mcp.rs](companions/ai-memory-wikisync/src/mcp.rs)
- [companions/ai-memory-wikisync/src/state.rs](companions/ai-memory-wikisync/src/state.rs)
- [companions/ai-memory-wikisync/src/sync.rs](companions/ai-memory-wikisync/src/sync.rs)
- [companions/ai-memory-wikisync/tests/api_server.rs](companions/ai-memory-wikisync/tests/api_server.rs)
- [docs/companion-crates.md](docs/companion-crates.md)
- [docs/design-client-sdk.md](docs/design-client-sdk.md)
- [tests/e2e/external_relay_smoke.py](tests/e2e/external_relay_smoke.py)
- [tests/e2e/test_external_relay_smoke.py](tests/e2e/test_external_relay_smoke.py)

</details>



This page documents the **Relay** and **Wikisync** companion services for the ai-memory system, focusing on their implementation, data flow, key functions, classes, and integration test harnesses. These services function as critical middlewares complementing ai-memory's core lifecycle event capture and wiki page management. The **Relay** provides reliable, persistent lifecycle event capture through queued delivery, while the **Wikisync** maintains bidirectional synchronization between the ai-memory server's indexed wiki pages and a local Git-based Markdown repository, ensuring the team's shared memory is consistent and reviewable.

---

## Overview

- **ai-memory-relay:**  
  A local SQLite-backed queue service that persists externally captured lifecycle events and reliably delivers them to the ai-memory server's `/hook/batch` HTTP endpoint [companions/ai-memory-relay/README.md:1-7](). It supports ordering, batching, retries, partial acknowledgements, and failure isolation based on session and event identity scopes.

- **ai-memory-wikisync:**  
  A standalone Rust Cargo package acting as a team wiki synchronization daemon [companions/ai-memory-wikisync/README.md:1-15](). It keeps allowlisted wiki page families in sync between the live ai-memory server and a checked-in Markdown directory inside a Git project. It supports unidirectional export and bidirectional sync with conflict detection, dry-run plan modes, CI gating, and post-merge Git hook installation for automation.

Both services have their own test suites and end-to-end smoke tests validating delivery, idempotency, correct synchronous semantics, and error handling.

Sources: `docs/companion-crates.md:1-134](), `companions/ai-memory-wikisync/README.md:1-143](), `companions/ai-memory-relay/README.md:1-157]()

---

## 1. ai-memory-relay: Queue, Acknowledgement & Identity Service

### Purpose and Role

The `ai-memory-relay` complements ai-memory deployment scenarios where lifecycle event delivery must be durable and survive process restarts or network interruptions [companions/ai-memory-relay/README.md:1-7](). Events captured externally (e.g., from orchestrators) may be enqueued locally and asynchronously flushed in batches to the server's `/hook/batch` endpoint. This decouples event capture from immediate network dependency on the ai-memory server.

### Core Components

- **Queue Storage:**  
  Built on an embedded SQLite queue stored at a configured directory (`--queue-dir`) [companions/ai-memory-relay/README.md:26-37](). The queue contains serialized event batches and retains multiple delivery attempts with deterministic `ingest_key` deduplication [companions/ai-memory-relay/README.md:96-106]().

- **Identity & Validation:**  
  Events are validated for proper schema and identity using the `identity` module, ensuring strict session and event deduplication and policy compliance [companions/ai-memory-relay/README.md:82-89](). The queue rejects conflicting reuse of ingest keys.

- **Flush & Delivery:**  
  Flush operations pull at most one event at a time per session to maintain order, producing a batch to send over HTTP [companions/ai-memory-relay/README.md:107-113](). HTTP responses with partial acknowledgements are parsed and applied atomically to the queue [companions/ai-memory-relay/README.md:118-125]().

- **Concurrent Safety & Recovery:**  
  A single flush holds a lock to prevent concurrent flushes [companions/ai-memory-relay/README.md:113-116](). Crashes leave the queue in a consistent state. Receipt acknowledgements are robustly validated to prevent message loss or duplication.

### Key Functions & Data Flow

- **`enqueue(dir, path)`**: Enqueues an event batch from a JSON array file at `path` into the SQLite queue under `dir`. Validates schema and identities at insertion [companions/ai-memory-relay/src/relay.rs:126-143]().  

- **`flush(dir)`**: Sends queued events in batches to the configured server URL, handling partial or noncontiguous acknowledgments robustly [companions/ai-memory-relay/README.md:118-125](). On successful acknowledgement, purges those events from the queue [companions/ai-memory-relay/README.md:118-125]().

- **`status(dir)`**: Provides a JSON summary of the queue's current state, including pending items and receipt counts [companions/ai-memory-relay/README.md:157-157]().

Sources: `companions/ai-memory-relay/README.md:1-157](), `companions/ai-memory-relay/src/relay.rs:1-176]()

---

## 2. ai-memory-wikisync: Bidirectional Sync Daemon

### Purpose and Role

The `ai-memory-wikisync` companion maintains a two-way synchronization between pages hosted on a running ai-memory server and a local Git-tracked Markdown directory inside a project repository [companions/ai-memory-wikisync/README.md:1-15]():

- Export pages from the server to Markdown files (`export` command) [companions/ai-memory-wikisync/README.md:9-10]().
- Import Markdown edits on disk back to the server via MCP tools (`sync` command) [companions/ai-memory-wikisync/README.md:10-12]().
- Handle conflicts, deletes, and versioning explicitly [companions/ai-memory-wikisync/README.md:49-53]().
- Provide a `plan` mode to dry-run changes without writing [companions/ai-memory-wikisync/README.md:36-42]().
- Integrate with Git via a post-merge hook that automatically triggers sync after merges [companions/ai-memory-wikisync/README.md:12-14]().
- Store a per-clone sync state file to track file versions and server ETag values [companions/ai-memory-wikisync/README.md:91-96]().

### Architecture and Modules

- **Modules:**
  - **`client`**: Read-only frontend HTTP client using `/api/v1` paths to incrementally list and fetch server pages with ETag validation [companions/ai-memory-wikisync/README.md:118-123]().
  - **`state`**: Manages the per-clone JSON state file `.ai-memory-wikisync/state.json`, recording file SHA-256s and server ETags for three-way version control [companions/ai-memory-wikisync/README.md:91-96]().
  - **`sync`**: Drives the three-way classification of pages comparing (Disk file, Base synced state, Server body), handling writes and divergent edits carefully [companions/ai-memory-wikisync/src/sync.rs:1-10]().
  - **`bidi`**: Implements two-way sync decision logic, resolving conflicts, propagating deletes optionally, and creating import and export actions [companions/ai-memory-wikisync/src/bidi.rs:1-17](). Uses MCP calls for server writes/deletes with version precondition checks [companions/ai-memory-wikisync/src/bidi.rs:11-16]().
  - **`mcp`**: MCP protocol client to invoke `memory_write_page` and `memory_delete_page` tools conditionally with expected version IDs to maintain server consistency.
  - **`page_file`**: Serialization of pages as Markdown files with YAML frontmatter [companions/ai-memory-wikisync/README.md:73-83]().
- **CLI**: The standalone binary `ai-memory-wikisync` exposes subcommands (`plan`, `export`, `sync`, `install-hook`, `uninstall-hook`) [companions/ai-memory-wikisync/README.md:36-53]().

### Data Flow for Two-Way Synchronization

1. **Listing and Reading Server Pages** (`client::ApiClient`):  
   Uses incremental paging via `/api/v1` endpoints plus individual page fetches with ETag caching [companions/ai-memory-wikisync/README.md:118-123]().

2. **Local File Scan and Read**:  
   Reads Markdown files from specified families within a destination directory [companions/ai-memory-wikisync/README.md:63-66](). Files include validated paths, frontmatter metadata, and body [companions/ai-memory-wikisync/README.md:73-83]().

3. **Load Clone Sync State** (`state::load`):  
   Deserializes `.ai-memory-wikisync/state.json` recording SHA-256 and server ETags of the last export for each page [companions/ai-memory-wikisync/README.md:91-96]().

4. **Three-Way Classification per Page** (`sync::classify`):  
   Compares on-disk file, base state, and current server body bytes and hashes to decide classification (`Unchanged`, `Write`, `Divergent`) [companions/ai-memory-wikisync/src/sync.rs:63-72]().

5. **Two-Way Sync Decision Logic** (`bidi::decide`):  
   Considers disk, base state, server versions, conflict policies (`prefer`), and delete propagation to decide actions (`Export`, `Import`, `Conflict`, `DeleteOnServer`, etc.) [companions/ai-memory-wikisync/src/bidi.rs:74-98]().

6. **Write to Server via MCP** (`mcp::McpClient`):  
   Calls `memory_write_page` or `memory_delete_page` with version preconditions to enforce conditional writes preventing lost updates [companions/ai-memory-wikisync/src/bidi.rs:11-16]().

7. **Update State File Atomically** (`state::save`):  
   After writes/deletes succeed, the sync state is updated and saved atomically to avoid inconsistency on crashes [companions/ai-memory-wikisync/src/sync.rs:7-9]().

### Diagram: Wikisync Natural Language to Code Entity Mapping

```mermaid
flowchart TB
    NL["Natural Language Space"]
    CE["Code Entity Space"]

    NL -->|ReadsServerPages| Client["client::ApiClient"]
    NL -->|ClassifiesFiles| Sync["sync::classify & sync::run"]
    NL -->|TracksSyncState| State["state::SyncState & state::acquire_write_lock"]
    NL -->|SendsServerWrites| Mcp["mcp::McpClient"]
    NL -->|ResolvesConflicts| Bidi["bidi::decide"]

    classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px,font-family:monospace;
    class Client,Sync,State,Mcp,Bidi code;
```

Sources: `companions/ai-memory-wikisync/README.md:1-143](), `companions/ai-memory-wikisync/src/sync.rs:1-196](), `companions/ai-memory-wikisync/src/bidi.rs:1-176](), `companions/ai-memory-wikisync/src/state.rs:1-177]()

---

## 3. Integration & External Test Harnesses

### ai-memory-relay Test Harness

- Written in Rust under `companions/ai-memory-relay/tests/relay.rs` [companions/ai-memory-relay/tests/relay.rs:1-10]().
- Uses sandboxed temporary directories for queue hosting to retain failed test evidence [companions/ai-memory-relay/tests/relay.rs:33-54]().
- Implements an HTTP stub server scripting different response types (JSON payloads, acceptance, redirects, closed sockets) [companions/ai-memory-relay/tests/relay.rs:101-194]().

### ai-memory-wikisync Fixture Server & Tests

- `companions/ai-memory-wikisync/tests/api_server.rs` provides an in-process fixture HTTP server mocking `/api/v1` responses [companions/ai-memory-wikisync/tests/api_server.rs:1-6]().
- Validates paging, authorization, state file behaviors, three-way classification, divergent file handling, and MCP client conditional write preconditions [companions/ai-memory-wikisync/tests/api_server.rs:1-6]().

### External Relay Smoke Test

- `tests/e2e/external_relay_smoke.py` is a Python end-to-end test launching isolated ai-memory server, relay, and HTTP proxy layers [tests/e2e/external_relay_smoke.py:1-15, 87-147]().
- Validates real-process interaction, token-based authentication, queue flushes with dropped and intermittent responses, exit codes, and precise error markers [tests/e2e/external_relay_smoke.py:50-85, 148-182]().

Sources: `companions/ai-memory-relay/tests/relay.rs:1-201](), `companions/ai-memory-wikisync/tests/api_server.rs:1-194](), `tests/e2e/external_relay_smoke.py:1-182]()

---

## 4. Sample Data Flow Diagrams

### Diagram 1: ai-memory-relay Event Enqueue & Flush Flow

```mermaid
sequenceDiagram
    participant Producer as "EventProducer"
    participant Relay as "ai-memory-relay"
    participant Queue as "queue::Queue"
    participant Server as "ServerEndpoint(/hook/batch)"

    Producer->>Relay: "enqueue_events"
    Relay->>Queue: "Queue::enqueue"
    loop FlushLoop
        Relay->>Queue: "Queue::poll_batch"
        Relay->>Server: "POST /hook/batch"
        Server-->>Relay: "BatchAckResponse"
        Relay->>Queue: "Queue::acknowledge"
    end
```

Sources: `companions/ai-memory-relay/src/relay.rs:1-176](), `companions/ai-memory-relay/tests/relay.rs:1-201]()

---

### Diagram 2: ai-memory-wikisync Two-Way Sync Data Flow

```mermaid
flowchart LR
    NL["NaturalLanguageSpace"]
    CE["CodeEntitySpace"]

    Server["/api/v1 Server"] --> ApiClient["client::ApiClient"]
    Files["Local Markdown Files"] --> SyncMod["sync::classify"]
    StateFile[".ai-memory-wikisync/state.json"] --> StateMod["state::SyncState"]
    
    SyncMod --> BidiMod["bidi::decide"]
    ApiClient --> BidiMod
    BidiMod --> McpClient["mcp::McpClient"]
    McpClient --> Server
    BidiMod --> FileWrite["sync::write_if_unchanged"]
    FileWrite --> Files

    classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px,font-family:monospace;
    class ApiClient,SyncMod,StateMod,BidiMod,McpClient,FileWrite code;
```

Sources: `companions/ai-memory-wikisync/src/client.rs:1-50](), `companions/ai-memory-wikisync/src/sync.rs:1-100](), `companions/ai-memory-wikisync/src/bidi.rs:1-100](), `companions/ai-memory-wikisync/src/state.rs:1-100]()

---

## Summary Table

| Service | Purpose | Key Modules / Files | Testing Strategy |
| --- | --- | --- | --- |
| **ai-memory-relay** | Persistent queued lifecycle event delivery | `companions/ai-memory-relay/src/relay.rs](), `companions/ai-memory-relay/src/queue.rs]() | In-Rust stub tests & Python e2e smoke tests [tests/e2e/external_relay_smoke.py:1-182]() |
| **ai-memory-wikisync** | Bidirectional team wiki synchronization | `companions/ai-memory-wikisync/src/bidi.rs](), `companions/ai-memory-wikisync/src/sync.rs]() | In-process axum fixture server tests [companions/ai-memory-wikisync/tests/api_server.rs:1-194]() |

Sources: `docs/companion-crates.md:1-134](), `companions/ai-memory-relay/README.md:1-157](), `companions/ai-memory-wikisync/README.md:1-143]()

---

# Page: Desktop & macOS Menubar Apps

# Desktop & macOS Menubar Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companions/ai-memory-macos/README.md](companions/ai-memory-macos/README.md)
- [companions/ai-memory-macos/Sources/AIMemoryMenu/AppModel.swift](companions/ai-memory-macos/Sources/AIMemoryMenu/AppModel.swift)
- [companions/ai-memory-macos/Sources/AIMemoryMenu/MenuBarView.swift](companions/ai-memory-macos/Sources/AIMemoryMenu/MenuBarView.swift)
- [companions/ai-memory-macos/Sources/AIMemoryMenu/SettingsView.swift](companions/ai-memory-macos/Sources/AIMemoryMenu/SettingsView.swift)
- [companions/ai-memory-macos/Sources/AIMemoryMenuCore/LaunchdController.swift](companions/ai-memory-macos/Sources/AIMemoryMenuCore/LaunchdController.swift)
- [companions/ai-memory-macos/Sources/AIMemoryMenuCore/ProcessRunner.swift](companions/ai-memory-macos/Sources/AIMemoryMenuCore/ProcessRunner.swift)
- [companions/ai-memory-macos/Sources/AIMemoryMenuCore/ServerLog.swift](companions/ai-memory-macos/Sources/AIMemoryMenuCore/ServerLog.swift)
- [companions/ai-memory-macos/Sources/AIMemoryMenuCore/TokenStore.swift](companions/ai-memory-macos/Sources/AIMemoryMenuCore/TokenStore.swift)
- [companions/ai-memory-macos/Tests/AIMemoryMenuTests/DataDirTokenTests.swift](companions/ai-memory-macos/Tests/AIMemoryMenuTests/DataDirTokenTests.swift)
- [companions/ai-memory-macos/Tests/AIMemoryMenuTests/LaunchdControllerTests.swift](companions/ai-memory-macos/Tests/AIMemoryMenuTests/LaunchdControllerTests.swift)
- [companions/ai-memory-macos/Tests/AIMemoryMenuTests/ProcessRunnerTests.swift](companions/ai-memory-macos/Tests/AIMemoryMenuTests/ProcessRunnerTests.swift)
- [companions/ai-memory-macos/Tests/AIMemoryMenuTests/ServerLogTests.swift](companions/ai-memory-macos/Tests/AIMemoryMenuTests/ServerLogTests.swift)
- [docs/design-message-decisions.md](docs/design-message-decisions.md)
- [docs/desktop/antigravity.md](docs/desktop/antigravity.md)
- [docs/desktop/capture-and-dedup.md](docs/desktop/capture-and-dedup.md)
- [docs/desktop/chatgpt-desktop.md](docs/desktop/chatgpt-desktop.md)
- [docs/desktop/claude-desktop.md](docs/desktop/claude-desktop.md)
- [docs/desktop/codex-desktop.md](docs/desktop/codex-desktop.md)
- [docs/desktop/cursor.md](docs/desktop/cursor.md)
- [docs/desktop/desktop-landscape.md](docs/desktop/desktop-landscape.md)
- [docs/desktop/extensions.md](docs/desktop/extensions.md)
- [docs/desktop/grok-desktop.md](docs/desktop/grok-desktop.md)
- [docs/desktop/installer-and-coexistence.md](docs/desktop/installer-and-coexistence.md)
- [docs/desktop/plan.md](docs/desktop/plan.md)
- [docs/desktop/verification-2026-10.md](docs/desktop/verification-2026-10.md)
- [docs/desktop/zed.md](docs/desktop/zed.md)
- [docs/macos.md](docs/macos.md)
- [docs/prior-art-implementation-findings.md](docs/prior-art-implementation-findings.md)

</details>



### Purpose & Scope

This leaf page details the desktop companion architectures and multi-harness integration research for `ai-memory`. It covers two principal companion implementations: the Tauri-v2-based cross-platform desktop wrapper (`companions/ai-memory-desktop`) and the Swift-based native macOS menu bar accessory app (`companions/ai-memory-macos`). Additionally, it outlines the desktop harness research, capture topology, and session deduplication strategies derived from RFC #878 and associated analysis documents under `docs/desktop/`.

Sources: [docs/desktop/plan.md:1-129](), [companions/ai-memory-macos/README.md:1-65]()

---

## 1. Tauri Desktop Companion App

The Tauri v2-based desktop companion (`companions/ai-memory-desktop`) provides a cross-platform desktop interface for managing the `ai-memory` daemon without requiring manual CLI operations. 

### Architecture & Components

- **Configuration (`tauri.conf.json`)**: Defines window bindings, CSP restrictions, application identifiers, and Tauri capabilities.
- **Rust Core (`src/lib.rs`)**: Manages lifecycle initialization, inter-process communication (IPC) commands exposed to the web frontend, and server process supervision.
- **Frontend UI (`ui/` assets)**: Bundles static HTML/JS assets or loads the server's local `/web` endpoint (`ai-memory setup --web`) directly within the native window container.
- **Workflows (`.github/workflows/desktop.yml`)**: Automates cross-compilation, asset bundling, code signing placeholders, and release packaging for macOS, Windows, and Linux targets.

The Tauri app enforces server coexistence rules: it checks for an existing active loopback instance (`127.0.0.1:49374`), handles launcher path stability, respects `server_profiles` inheritance, and avoids stomping system `PATH` entries.

Sources: [docs/desktop/plan.md:119-129]()

---

## 2. Swift macOS Menu Bar App

The Swift-based macOS companion (`companions/ai-memory-macos`) is a self-contained accessory application (`.app` bundle) that resides exclusively in the macOS menu bar (without a Dock icon). It packages the compiled `ai-memory` runtime binary, bundles default lifecycle hook configurations, and manages the user's `launchd` service (`com.github.akitaonrails.ai-memory`).

### Core Classes & Implementation

- **`AppModel` (`AppModel.swift`)**: An `@Observable` main-actor class that maintains runtime state, polls server health, tracks `launchd` status (`LaunchdState`), and exposes properties (`headlineVersion`, `statisticLines`) to SwiftUI views [companions/ai-memory-macos/Sources/AIMemoryMenu/AppModel.swift:1-41]().
- **`LaunchdController`**: Manages template rendering, plist writing into `~/Library/LaunchAgents/`, and bootstrap/bootout lifecycle operations via `launchctl` [companions/ai-memory-macos/Sources/AIMemoryMenu/AppModel.swift:142-188]().
- **`TokenStore`**: Protocol implemented by `KeychainTokenStore` for secure storage of API bearer credentials, supplemented by `DataDirToken` for file-backed tokens in the user data directory [companions/ai-memory-macos/Sources/AIMemoryMenu/AppModel.swift:22-39]().
- **`ServerLog` & `StartFailure` (`ServerLog.swift`)**: Tails `~/Library/Logs/ai-memory/stderr.log` (bounded by `maxBytes`) to extract the exact stack trace or error message when daemon startup fails, preventing blind red status indicators [companions/ai-memory-macos/Sources/AIMemoryMenuCore/ServerLog.swift:1-55]().

```mermaid
title "Swift Menu Bar App Health & Launchd Architecture"
graph TD
    subgraph "UI Space"
        AM[AppModel.swift] -->|polls| HC[HealthClient]
        AM -->|queries state| LC[LaunchdController]
    end
    subgraph "Filesystem & Daemon Space"
        LC -->|writes plist| LA["~/Library/LaunchAgents/com.github.akitaonrails.ai-memory.plist"]
        LC -->|executes| BIN["ai-memory binary"]
        BIN -->|writes stderr| SL["~/Library/Logs/ai-memory/stderr.log"]
        AM -->|reads tail via ServerLog.swift| SL
    end
    subgraph "Security"
        AM -->|reads token| TS[KeychainTokenStore / DataDirToken]
    end
```

Sources: [companions/ai-memory-macos/README.md:1-65](), [companions/ai-memory-macos/Sources/AIMemoryMenu/AppModel.swift:1-197](), [companions/ai-memory-macos/Sources/AIMemoryMenuCore/ServerLog.swift:1-55]()

---

## 3. Desktop Harness Research & Capture Plans

Research documented in `docs/desktop/` (reconciling RFC #878) investigates how various desktop coding assistants and IDEs integrate with local event streams and MCP endpoints [docs/desktop/plan.md:1-129]().

### Ecosystem Capture Matrix

| Desktop Surface | Hook Support | Local Transcript / Store | Capture Integration Path |
|---|---|---|---|
| **Claude Desktop (Code Tab)** | Yes (via `~/.claude/settings.json`) | `~/.claude/projects/<cwd>/<uuid>.jsonl` | Zero code; runs underlying Claude Code hooks directly [docs/desktop/desktop-landscape.md:9-10]() |
| **Codex Desktop** | Yes (`~/.codex/hooks.json`) | `~/.codex/sessions/**/rollout-*.jsonl` | `codex app-server` fires trusted hooks automatically [docs/desktop/desktop-landscape.md:10-11]() |
| **Antigravity IDE / CLI** | Yes (`.agents/hooks.json`) | `~/.gemini/antigravity-ide/brain/<id>/` | Maps `PreInvocation`/`PostInvocation`/`Stop` to `/hook` observations [docs/desktop/plan.md:60-64]() |
| **Cursor** | Yes (`~/.cursor/hooks.json` + Claude fallback) | `~/.cursor/projects/<slug>/agent-transcripts/` | Native hooks and automated Claude hook imports [docs/desktop/cursor.md:23-50]() |
| **Claude Desktop (Chat Tab)** | None | Cloud only | Model-discretion explicit MCP tools (`memory_capture_conversation`) [docs/desktop/desktop-landscape.md:9-12]() |

```mermaid
title "Desktop Harness Event Routing to Code Entity Space"
graph TD
    subgraph "Natural Language & Desktop Space"
        CD[Claude Desktop Code Tab]
        CX[Codex Desktop App]
        AG[Antigravity IDE]
        CR[Cursor Composer]
    end

    subgraph "Code Entity Space (ai-memory-hooks / core)"
        CD -->|reads settings.json| HookRouter[crates/ai-memory-hooks/src/router.rs]
        CX -->|codex app-server| HookCmd[crates/ai-memory-cli/src/commands/hook.rs]
        AG -->|workspace hooks| PayloadParser[crates/ai-memory-hooks/src/payload.rs]
        CR -->|claude-compatible import| Sanitizer[ai_memory_core::sanitize]
        
        HookRouter -->|POST /hook| StoreWriter[crates/ai-memory-store/src/ops.rs]
        HookCmd -->|POST /hook| StoreWriter
        PayloadParser -->|POST /hook| StoreWriter
        Sanitizer -->|POST /hook| StoreWriter
    end
```

Sources: [docs/desktop/plan.md:1-129](), [docs/desktop/capture-and-dedup.md:1-121](), [docs/desktop/desktop-landscape.md:1-17](), [docs/desktop/cursor.md:1-128]()

---

## 4. Session Identity & Deduplication

To prevent duplicate session proliferation across multiple surfaces sharing an underlying engine (such as the Claude CLI and Claude Desktop Code tab), `ai-memory` enforces strict session identity rules:

- **Surface Convergence**: Surface variants sharing an underlying session identifier (e.g., Claude Code CLI and Claude Desktop Code tab sharing the same CLI UUID) map to a single logical session using the unified composite key `(agent, session_id)` [docs/desktop/capture-and-dedup.md:118-121]().
- **Scratch Workspace Routing**: Folderless desktop sessions that generate ephemeral scratch directories (`~/.config/Claude/scratch-workspaces/...`) are aggregated or handled via designated project strategies to avoid fragmenting the wiki with excessive one-off project nodes [docs/desktop/capture-and-dedup.md:68-81]().
- **Sanitization Invariant**: Regardless of the originating desktop harness or transport mechanism (stdio, Streamable HTTP, or local file hook), all ingested observation payloads must pass through the sanitization layer before entering `/hook` or `/hook/batch` endpoints, guaranteeing that raw wiki or database bypasses never occur [docs/desktop/capture-and-dedup.md:1-7]().

Sources: [docs/desktop/capture-and-dedup.md:1-121]()

---

# Page: Importer (Agent Memory Migration)

# Importer (Agent Memory Migration)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companions/ai-memory-importer/Cargo.lock](companions/ai-memory-importer/Cargo.lock)
- [companions/ai-memory-importer/Cargo.toml](companions/ai-memory-importer/Cargo.toml)
- [companions/ai-memory-importer/README.md](companions/ai-memory-importer/README.md)
- [companions/ai-memory-importer/src/agentmemory/e2e.rs](companions/ai-memory-importer/src/agentmemory/e2e.rs)
- [companions/ai-memory-importer/src/agentmemory/export/tests.rs](companions/ai-memory-importer/src/agentmemory/export/tests.rs)
- [companions/ai-memory-importer/src/agentmemory/mock.rs](companions/ai-memory-importer/src/agentmemory/mock.rs)
- [companions/ai-memory-importer/src/agentmemory/vault.rs](companions/ai-memory-importer/src/agentmemory/vault.rs)
- [companions/ai-memory-importer/src/document.rs](companions/ai-memory-importer/src/document.rs)
- [companions/ai-memory-importer/src/main.rs](companions/ai-memory-importer/src/main.rs)
- [companions/ai-memory-importer/src/mcp.rs](companions/ai-memory-importer/src/mcp.rs)
- [crates/ai-memory-cli/src/commands/agentmemory_residue.rs](crates/ai-memory-cli/src/commands/agentmemory_residue.rs)
- [crates/ai-memory-cli/src/commands/service_host.rs](crates/ai-memory-cli/src/commands/service_host.rs)
- [crates/ai-memory-cli/src/commands/setup.rs](crates/ai-memory-cli/src/commands/setup.rs)
- [crates/ai-memory-cli/src/commands/user_service.rs](crates/ai-memory-cli/src/commands/user_service.rs)
- [crates/ai-memory-cli/tests/suite/auth_default_e2e.rs](crates/ai-memory-cli/tests/suite/auth_default_e2e.rs)
- [crates/ai-memory-cli/tests/suite/service_host_windows.rs](crates/ai-memory-cli/tests/suite/service_host_windows.rs)
- [crates/ai-memory-cli/tests/suite/setup_e2e.rs](crates/ai-memory-cli/tests/suite/setup_e2e.rs)

</details>



## Purpose and Scope

The `companions/ai-memory-importer` tool provides data migration and document ingestion utilities for transferring existing agent memory corpora, flat Markdown wikis, external conversations, and local document archives into a running `ai-memory` server instance. This leaf page details the crate's standalone workspace topology, document conversion engines, agentmemory vault and export parsers, the MCP conditional-write verification layer, and the CLI residue cleanup subsystem.

Sources: `companions/ai-memory-importer/README.md:1-12`, `companions/ai-memory-importer/Cargo.toml:1-11` [()]

---

## Importer Crate Architecture & Topology

The `ai-memory-importer` tool is isolated from the root workspace. Its `Cargo.toml` maintains a separate `[workspace]` and relies exclusively on crates.io dependencies alongside the `ai-memory-client` library [companions/ai-memory-importer/README.md:4-6] [()]. The CLI interface is defined using `clap` subcommands [companions/ai-memory-importer/src/main.rs:35-54] [()].

```mermaid
graph TD
    subgraph "Natural Language Space: Importer CLI"
        CLI["Cli Command Dispatcher"]
        Omc["OMC Flat Wiki Importer"]
        Conv["External Conversation Replay"]
        Vault["Agentmemory Vault Importer"]
        Export["Agentmemory JSON Export"]
        Doc["Local Document Extractor"]
    end

    subgraph "Code Entity Space: Importer Crates"
        MainRs["companions/ai-memory-importer/src/main.rs:35-54"]
        DocRs["companions/ai-memory-importer/src/document.rs:43-79"]
        VaultRs["companions/ai-memory-importer/src/agentmemory/vault.rs:43-69"]
        McpRs["companions/ai-memory-importer/src/mcp.rs:104-124"]
    end

    CLI -->|OmcWiki| Omc
    CLI -->|ExternalConversation| Conv
    CLI -->|AgentmemoryVault| Vault
    CLI -->|AgentmemoryExport| Export
    CLI -->|Document| Doc

    Omc --> MainRs
    Conv --> MainRs
    Vault --> VaultRs
    Doc --> DocRs
    VaultRs --> McpRs
    DocRs --> McpRs
```

Sources: `companions/ai-memory-importer/README.md:4-7`, `companions/ai-memory-importer/src/main.rs:35-54` [()]

---

## Supported Migration Sources & Document Conversion

The importer handles several external formats, transforming them into structured Markdown wiki pages and conversation replays [companions/ai-memory-importer/README.md:8-140] [()]:

1. **OMC Wiki Directory (`OmcWiki`)**: Reads top-level `*.md` files from an `oh-my-claudecode` flat Markdown wiki directory, ignoring `index.md` and `session-log-*` by default, and writes deterministic paths under `omc/<slug>.md` [companions/ai-memory-importer/README.md:10-15] [()].
2. **Generic External Conversations (`ExternalConversation`)**: Accepts a structured JSON conversation envelope containing `project`, `source`, `session_id`, and a list of `messages` (`system`, `user`, `assistant`), replaying them through the `/hook/batch` endpoint [companions/ai-memory-importer/README.md:17-50] [()].
3. **Local Documents (`Document`)**: Extracts bounded local files (UTF-8 text, Markdown, text-layer PDF via `lopdf`, DOCX, PPTX, XLSX, WebVTT, and SRT) into attributed wiki pages under `imported/documents/` [companions/ai-memory-importer/README.md:127-140, companions/ai-memory-importer/src/document.rs:43-92] [()].

Sources: `companions/ai-memory-importer/README.md:8-140`, `companions/ai-memory-importer/src/document.rs:43-92` [()]

---

## Agentmemory Vault Export, Mock, and E2E Modules

The `agentmemory` subsystem processes exports from Obsidian and JSON export dumps [companions/ai-memory-importer/README.md:52-125] [()]:

- **Vault Export (`VaultArgs`)**: Parses directories produced by agentmemory's Obsidian export (`memories/`, `lessons/`, `crystals/`, `sessions/`) containing YAML frontmatter and `[[id]]` wikilinks. Internal links are rewritten to correspond with their new wiki paths [companions/ai-memory-importer/src/agentmemory/vault.rs:43-70] [()].
- **Mock Server (`MockState`, `MockServer`)**: Implements a stateful test harness in `companions/ai-memory-importer/src/agentmemory/mock.rs` that validates conditional write semantics (`create_only`, `expected_page_id`) and tracks version chains across test runs [companions/ai-memory-importer/src/agentmemory/mock.rs:34-95] [()].

```mermaid
graph TD
    subgraph "Natural Language Space: Vault & Export Engine"
        VaultDir["Obsidian Vault Export Directory"]
        ExportJson["Agentmemory JSON Export File"]
        MockSrv["Stateful Mock Server"]
    end

    subgraph "Code Entity Space: Parser & Test Harness"
        VaultPlan["companions/ai-memory-importer/src/agentmemory/vault.rs:150-188"]
        MockHandle["companions/ai-memory-importer/src/agentmemory/mock.rs:102-132"]
        McpClientVerify["companions/ai-memory-importer/src/mcp.rs:108-124"]
    end

    VaultDir --> VaultPlan
    ExportJson --> VaultPlan
    MockSrv --> MockHandle
    VaultPlan --> McpClientVerify
```

Sources: `companions/ai-memory-importer/src/agentmemory/vault.rs:43-188`, `companions/ai-memory-importer/src/agentmemory/mock.rs:34-132` [()]

---

## MCP Interface & Conditional-Write Seam

All writes performed by the agentmemory and document importer routes execute through the public Model Context Protocol (MCP) tools `memory_write_page` and `memory_read_page` [companions/ai-memory-importer/src/mcp.rs:1-10] [()]. 

To prevent race conditions and unintended overwrites, the importer verifies server compatibility and enforces conditional preconditions:

```rust
pub(crate) enum Precondition<'a> {
    Absent,
    Latest(&'a str),
}
```

The client calls `ensure_conditional_writes()` to verify that the target server supports `create_only` and `expected_page_id` parameters [companions/ai-memory-importer/src/mcp.rs:108-124] [()]:

```mermaid
sequenceDiagram
    participant Importer as "ImportClient (ai-memory-importer)"
    participant Server as "MCP Server / MockServer"

    Importer->>Server: "tools/list"
    Server-->>Importer: "Return schema with create_only & expected_page_id"
    Note over Importer: ensure_conditional_writes() passes (ai-memory >= 3.0)
    
    Importer->>Server: "tools/call: memory_write_page (create_only: true)"
    alt Page Exists / Conflict
        Server-->>Importer: "PreconditionFailed error"
    else Page Absent
        Server-->>Importer: "Returns page_id"
    end
```

Sources: `companions/ai-memory-importer/src/mcp.rs:1-157` [()]

---

## CLI Residue Cleanup Command

When migrating from legacy memory storage systems or cleaning up obsolete agentmemory residues, `ai-memory` provides specialized CLI residue management [crates/ai-memory-cli/src/commands/agentmemory_residue.rs:1-50] [()]. This module inspects filesystem paths, scans configurations for deprecated hook registrations or leftover state stores, and removes untracked residues safely.

Sources: `crates/ai-memory-cli/src/commands/agentmemory_residue.rs:1-50` [()]

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/ai-memory-cli/Cargo.toml](crates/ai-memory-cli/Cargo.toml)
- [crates/ai-memory-cli/src/commands/serve.rs](crates/ai-memory-cli/src/commands/serve.rs)
- [crates/ai-memory-cli/src/config.rs](crates/ai-memory-cli/src/config.rs)
- [crates/ai-memory-cli/templates/config.default.toml](crates/ai-memory-cli/templates/config.default.toml)
- [crates/ai-memory-core/src/routing_snippet.rs](crates/ai-memory-core/src/routing_snippet.rs)
- [crates/ai-memory-hooks/src/router.rs](crates/ai-memory-hooks/src/router.rs)
- [crates/ai-memory-mcp/src/admin.rs](crates/ai-memory-mcp/src/admin.rs)
- [crates/ai-memory-mcp/src/server.rs](crates/ai-memory-mcp/src/server.rs)
- [crates/ai-memory-store/src/lib.rs](crates/ai-memory-store/src/lib.rs)
- [crates/ai-memory-store/src/ops.rs](crates/ai-memory-store/src/ops.rs)
- [crates/ai-memory-store/src/reader.rs](crates/ai-memory-store/src/reader.rs)
- [crates/ai-memory-store/src/writer.rs](crates/ai-memory-store/src/writer.rs)
- [crates/ai-memory-wiki/src/wiki.rs](crates/ai-memory-wiki/src/wiki.rs)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/config-properties.md](docs/config-properties.md)
- [docs/lifecycle-ops.md](docs/lifecycle-ops.md)
- [docs/security-boundaries.md](docs/security-boundaries.md)
- [docs/usage.md](docs/usage.md)

</details>



This page defines the technical terms, architectural components, and domain-specific jargon used throughout the `ai-memory` codebase. It serves as a reference for onboarding engineers to map conceptual requirements to concrete implementation details.

Sources: [docs/ARCHITECTURE.md:1-15]()

---

## Core Concepts & Jargon

### Karpathy-style Wiki
The primary storage philosophy of the system. Instead of treating memory as a raw stream of chat logs or an opaque vector database, `ai-memory` compiles agent activity into a human-readable, git-versioned Markdown wiki. Pages are incrementally rewritten (consolidated) as sessions end, creating a durable narrative of project decisions and facts [docs/ARCHITECTURE.md:16-22]().

Sources: [docs/ARCHITECTURE.md:16-22]()

---

### Supersession (M7)
The versioning mechanism for wiki pages. When a page is updated (e.g., during consolidation), the existing database row is marked `is_latest = 0` and a new row is inserted with `is_latest = 1`. This creates a "supersession chain" in the database while the filesystem reflects only the latest version [CHANGELOG.md:70-74]().

Sources: [CHANGELOG.md:70-74]()

---

### M8 Decay (Retention)
The system's self-healing memory management that calculates a `retention_score` for pages based on their tier, access frequency, and age:
- **Soft-delete:** Pages with a score below the `cold_threshold` are hidden from standard search but remain on disk.
- **Hard-delete:** Pages soft-deleted for longer than `hard_delete_after_days` are purged from the filesystem and database.
- **Observation Pruning:** An opt-in fourth pass deletes raw `observations` rows older than a configured age, provided their session has been distilled into a live summary page [CHANGELOG.md:67-91]().

Sources: [CHANGELOG.md:67-91](), [crates/ai-memory-store/src/decay.rs:57-61]()

---

### Observation
The raw unit of memory capture. Each event recorded by an agent's lifecycle hook (e.g., a prompt submission, tool usage, session start) is stored as an `Observation` row in SQLite. These form the basis for consolidation into coherent wiki pages [crates/ai-memory-store/src/writer.rs:1-10]().

Sources: [crates/ai-memory-store/src/writer.rs:1-10]()

---

### Consolidation
The transformational process converting raw `Observations` into structured, readable `Wiki` pages. Two modes exist:
- **Single-page consolidation:** Generates a session summary page using rule-based heuristics without LLM assistance.
- **Multi-page consolidation (M7b):** Uses an LLM to create detailed concept files categorized as `concepts/`, `decisions/`, `gotchas/`, `procedures/`, and `_rules/` [docs/ARCHITECTURE.md:75-82]().

Sources: [docs/ARCHITECTURE.md:75-82]()

---

### Auto-Improvement Loop
A scheduled background runner that reviews completed sessions, proposes wiki page edits, stages them in the `pending_writes` audit trail, and optionally auto-approves them to apply improvements without user intervention [docs/ARCHITECTURE.md:97-115]().

Sources: [docs/ARCHITECTURE.md:97-115]()

---

### Dream Pass
An optional, LLM-powered maintenance operation that rewrites clusters of cold/decayed pages into a single, condensed coherent page. It merges related ephemeral notes into a durable summary, marking merged members superseded but never deletes them outright. The dream pass runs idle-time and is disabled by default [CHANGELOG.md:60-87]().

Sources: [CHANGELOG.md:60-87]()

---

### Forget-Sweep
A retention enforcement command that removes expired or low-utility pages and their metadata from the store and filesystem. Part of the M8 Decay strategy, it reclaims space and keeps the wiki relevant. Invoked through the `forget-sweep` command or periodic maintenance [crates/ai-memory-mcp/src/server.rs:9-11]().

Sources: [crates/ai-memory-mcp/src/server.rs:9-11]()

---

### Handoff Baton
Records that capture the state and context at session end for cross-agent or cross-session continuity. The baton holds summary information and open issues for subsequent agents to claim, enabling smooth task handoffs with type safety and exactly-once semantics [crates/ai-memory-mcp/src/server.rs:36-43]().

Sources: [crates/ai-memory-mcp/src/server.rs:36-43]()

---

### Admission Chain
A series of external HTTP webhook calls arranged in a chain, executed just before writing page content (frontmatter & body) to the wiki. This allows third-party validation, transformation, or rejection of data before persistence [crates/ai-memory-wiki/src/wiki.rs:1-20]().

Sources: [crates/ai-memory-wiki/src/wiki.rs:1-20]()

---

### Capture Policy
Rules defined in the `.ai-memory.toml` marker file controlling which agent lifecycle events are captured and emitted to the store. Policies include allowlists, denylists, ignore paths, and monorepo-aware patterns to minimize noise and respect privacy [crates/ai-memory-hooks/src/capture_policy.rs:41-45]().

Sources: [crates/ai-memory-hooks/src/capture_policy.rs:41-45]()

---

### Memory Tiers
The classification hierarchy that governs decay behavior:
- **Working:** Current, actively used pages.
- **Episodic:** Sessions and logs.
- **Semantic:** Concepts, decisions, and durable knowledge.
- **Procedural:** Rules and runbooks.

Each tier has custom decay formulas and immunity to forgetting based on pin status and access [crates/ai-memory-store/src/decay.rs:57-61]().

Sources: [crates/ai-memory-store/src/decay.rs:57-61]()

---

### Marker File (`.ai-memory.toml`)
A project-scoped TOML file placed at the project root discovered by the agent `_lib.sh` helper. It declares the workspace name, project identifier, capture policy strategies (e.g., allowlist/denylist paths), and other settings. It is the pivotal source for scope resolution and capture filtering [crates/ai-memory-hooks/src/payload.rs:47-50]().

Sources: [crates/ai-memory-hooks/src/payload.rs:47-50]()

---

### Hook Profile
Agent-specific collections of lifecycle event scripts and support files bundled for installation. Hook profiles enable capturing the activity of diverse agent tools by wiring their event hooks to `ai-memory` ingestion endpoints [crates/ai-memory-cli/src/commands/serve.rs:15-18]().

Sources: [crates/ai-memory-cli/src/commands/serve.rs:15-18]()

---

### Schema Flavor
The JSON schema variant governing structured output from the LLM during consolidations or auto-improvement passes. Different schema flavors define expected object shapes and validation rules ensuring interoperability [crates/ai-memory-mcp/src/server.rs:26-34]().

Sources: [crates/ai-memory-mcp/src/server.rs:26-34]()

---

### Spool
A local disk-backed, persistent queue system for native `ai-memory hook` commands that are emitted asynchronously. It provides idempotency keys, retry semantics, TTL-based cleanup, and locking to ensure low-latency event capture without blocking agent hot paths [docs/ARCHITECTURE.md:53-64]().

Sources: [docs/ARCHITECTURE.md:53-64]()

---

### Workstream
A managed, cross-harness session continuity abstraction that allows agents running with different CLI tools or environments to join, resume, or continue sessions. Workstreams offer global coordination and history tracking across agent types [Cargo.toml:13-13]().

Sources: [Cargo.toml:13-13]()

---

### AI Jail
A sandbox environment invoked by `ai-memory run --yolo` that restricts the execution context to improve security and isolation. The jailed run uses environment variables for tokens and URLs, ensuring safe coupling without leaking credentials on the command line [CHANGELOG.md:101-106]().

Sources: [CHANGELOG.md:101-106]()

---

### Profile Harvest
The process of extracting workspace- and project-wide profile data from sessions and consolidations. These profiles capture habitual patterns, package manager choice, architecture styles, and test layouts, enabling seamless context passing across projects [crates/ai-memory-store/src/lib.rs:80-85]().

Sources: [crates/ai-memory-store/src/lib.rs:80-85]()

---

## Technical Components & Code Entities

### System Data Flow: From Agent Event to Wiki Page

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Lifecycle Event"]
    end

    subgraph "Code Entity Space"
        B["Hook Script (hooks/codex/session-end.sh)"]
        C["POST /hook endpoint (crates/ai-memory-hooks/src/router.rs)"]
        D["HookEnvelope (crates/ai-memory-hooks/src/payload.rs)"]
        E["WriterHandle (crates/ai-memory-store/src/writer.rs)"]
        F["SQLite DB (memory.sqlite)"]
        G["Wiki (crates/ai-memory-wiki/src/wiki.rs)"]
        H["Consolidator (crates/ai-memory-consolidate/src/lib.rs)"]
    end

    A -->|"Triggers"| B
    B -->|"HTTP POST /hook"| C
    C -->|"Parses and validates payload"| D
    D -->|"Ends async work, calls"| E
    E -->|"Writes Observation, Sessions, Handoff"| F
    E -->|"Triggers wiki write-page for session summary"| G
    G -->|"Writes Markdown file to disk"| "Filesystem"
    E -->|"Enqueues session consolidation job"| H
    H -->|"Reads observations"| F
    H -->|"Generates wiki pages and indexes"| G
    G -->|"Writes new markdown files and updates DB"| F
```

Sources: [crates/ai-memory-hooks/src/router.rs:1-35](), [docs/ARCHITECTURE.md:31-52](), [crates/ai-memory-store/src/writer.rs:1-15](), [crates/ai-memory-wiki/src/wiki.rs:1-25]()

---

### Storage Layer Architecture

```mermaid
graph LR
    subgraph "ai-memory-store Module"
        A["Store (crates/ai-memory-store/src/lib.rs)"]
        B["WriterHandle Actor (crates/ai-memory-store/src/writer.rs)"]
        C["ReaderPool (crates/ai-memory-store/src/reader.rs)"]
        D[("SQLite DB: memory.sqlite")]
    end

    A -->|"Spawns"| B
    A -->|"Creates"| C
    B -->|"Sends write commands (WriteCmd via MPSC channel)"| D
    C -->|"Executes read-only queries"| D
```

Sources: [crates/ai-memory-store/src/lib.rs:1-10](), [crates/ai-memory-store/src/reader.rs:1-8](), [docs/ARCHITECTURE.md:36-40]()

---

## Key Terms Table

| Term | Definition | Code Pointer |
|-------|------------|--------------|
| `ObservationKind` | Enum representing agent lifecycle event types like `user-prompt`, `post-tool-use`. | [crates/ai-memory-core/src/lib.rs:18-21]() |
| `AdmittedSession` | Writer-created capability object authorizing follow-up mutations on a persisted session. | [crates/ai-memory-store/src/ops.rs:40-48]() |
| `Sanitizer` | Privacy-layer removing sensitive information during ingestion before storage. | [crates/ai-memory-core/src/lib.rs:14-16]() |
| `Handoff` | DB record passing context (e.g., summary, open issues) between agent sessions for continuity. | [crates/ai-memory-core/src/lib.rs:16-18]() |
| `FTS5` | SQLite Full-Text Search engine enabling text query capabilities. | [docs/ARCHITECTURE.md:20-22]() |
| `RRF` (Reciprocal Rank Fusion) | Algorithm merging rank lists from different retrieval sources (vector + FTS5). | [crates/ai-memory-store/src/reader.rs:104-105]() |
| `Tier` | Classification of page importance/retention (Working, Episodic, Semantic, Procedural). | [crates/ai-memory-core/src/lib.rs:14-14]() |
| `Managed Workstream` | Cross-agent synchronization mechanism for managed session lifecycles across harnesses. | [crates/ai-memory-workstream/src/lib.rs:1-10]() |
| `Belief-strength confidence` | Computed confidence based on sessions supporting each version, their distinctness, and contradiction count (0-LLM). | [crates/ai-memory-store/src/lib.rs:55-55]() |
| `OKF` | Open Knowledge Format, structured YAML frontmatter metadata specification the wiki conforms to. | [crates/ai-memory-wiki/src/wiki.rs:1-10]() |

Sources: [crates/ai-memory-core/src/lib.rs:1-30](), [crates/ai-memory-store/src/ops.rs:40-48](), [docs/ARCHITECTURE.md:20-22]()

---

## Abbreviations & Acronyms

| Abbreviation | Definition | Comments / Code Pointer |
|--------------|------------|-------------------------|
| MCP | Model Context Protocol | Agent-server communication protocol [crates/ai-memory-mcp/src/server.rs:1-10]() |
| WAL | Write-Ahead Logging | SQLite mode enabling safe concurrent readers and a single writer [crates/ai-memory-store/src/lib.rs:1-7]() |
| CWD | Current Working Directory | Used during scope resolution and capture filtering [crates/ai-memory-hooks/src/router.rs:70-78]() |
| RNG | Random Number Generator | Used for bearer token generation [Cargo.toml:117-118]() |

Sources: [crates/ai-memory-mcp/src/server.rs:1-10](), [crates/ai-memory-store/src/lib.rs:1-7](), [Cargo.toml:117-118]()

---

## Extended Explanation: Connecting Natural Language Concepts to Code Entities

This diagram illustrates how the concept of "capture policy," rooted in user configuration, interfaces with data ingestion in code.

```mermaid
graph TD
    A["User workspace: .ai-memory.toml Marker File"]
    B["CapturePolicy Struct (crates/ai-memory-hooks/src/capture_policy.rs)"]
    C["Payload Sanitization (Sanitizer)"]
    D["Hook Envelope Parsing (HookEnvelope)"]
    E["Hook Router POST /hook (router.rs)"]
    F["WriterHandle WriteCmd Queue"]
    G["SQLite Observations Table"]

    A -->|"Defines capture rules"| B
    E -->|"Receives raw JSON event"| D
    D -->|"Applies CapturePolicy.allow"| B
    D -->|"Sanitizes event"| C
    C -->|"Produces cleaned observation"| F
    F -->|"Persists observation"| G
```

This shows how the marker file's capture policy defines what agent events get admitted, sanitized, and stored.

Sources: [crates/ai-memory-hooks/src/router.rs:1-40](), [crates/ai-memory-hooks/src/capture_policy.rs:1-45]()

---

## Extended Explanation: Connecting Natural Language "Memory Tiers" to Internal Data Layer

```mermaid
graph TD
    A["Wiki Page"]
    B["Page Metadata: Tier (Working, Episodic, Semantic, Procedural)"]
    C["DecaySettings & Retention Scores"]
    D["Forget-Sweep Maintenance"]
    E["SQLite Table: pages"]
    F["Search Ranking & Hybrid Retrieval"]

    A --> B
    B --> C
    C --> D
    E -->|"Page metadata rows"| A
    D -->|"Deletes or hides pages"| E
    B --> F
```

Memory tiers are assigned as metadata to wiki pages. DecaySettings compute retention scores per tier, informing the forget-sweep process to decide what pages to soft-delete or hard-delete. This metadata also influences search ranking in hybrid retrieval.

Sources: [crates/ai-memory-store/src/decay.rs:1-65](), [crates/ai-memory-mcp/src/server.rs:1-25](), [docs/ARCHITECTURE.md:1-50]()

---

# References and Sources

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [crates/ai-memory-core/src/lib.rs](crates/ai-memory-core/src/lib.rs)
- [crates/ai-memory-hooks/src/router.rs](crates/ai-memory-hooks/src/router.rs)
- [crates/ai-memory-hooks/src/capture_policy.rs](crates/ai-memory-hooks/src/capture_policy.rs)
- [crates/ai-memory-hooks/src/payload.rs](crates/ai-memory-hooks/src/payload.rs)
- [crates/ai-memory-store/src/writer.rs](crates/ai-memory-store/src/writer.rs)
- [crates/ai-memory-store/src/ops.rs](crates/ai-memory-store/src/ops.rs)
- [crates/ai-memory-store/src/reader.rs](crates/ai-memory-store/src/reader.rs)
- [crates/ai-memory-store/src/decay.rs](crates/ai-memory-store/src/decay.rs)
- [crates/ai-memory-store/src/lib.rs](crates/ai-memory-store/src/lib.rs)
- [crates/ai-memory-wiki/src/wiki.rs](crates/ai-memory-wiki/src/wiki.rs)
- [crates/ai-memory-consolidate/src/lib.rs](crates/ai-memory-consolidate/src/lib.rs)
- [crates/ai-memory-mcp/src/server.rs](crates/ai-memory-mcp/src/server.rs)
- [crates/ai-memory-workstream/src/lib.rs](crates/ai-memory-workstream/src/lib.rs)
- [crates/ai-memory-cli/src/commands/serve.rs](crates/ai-memory-cli/src/commands/serve.rs)

---

This glossary page documents all essential internal and domain-specific terminology to help engineers navigate and understand the `ai-memory` codebase effectively.