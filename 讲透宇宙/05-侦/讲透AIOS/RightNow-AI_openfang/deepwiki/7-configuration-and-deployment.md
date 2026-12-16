<!-- source: DeepWiki mcp.deepwiki.com · repo RightNow-AI/openfang · page 7 Configuration and Deployment · fetched 2026-11-16 -->

# Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [crates/openfang-api/Cargo.toml](crates/openfang-api/Cargo.toml)
- [crates/openfang-api/src/session_auth.rs](crates/openfang-api/src/session_auth.rs)
- [crates/openfang-cli/src/bundled_agents.rs](crates/openfang-cli/src/bundled_agents.rs)
- [docker-compose.yml](docker-compose.yml)
- [docs/configuration.md](docs/configuration.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [openfang.toml.example](openfang.toml.example)

</details>



This page covers the configuration system, deployment strategies, and daemon lifecycle management for OpenFang. It explains how to initialize the system, configure LLM providers and API settings, manage the daemon process, and deploy OpenFang in different environments.

**Related pages:**
- For detailed `config.toml` schema and all available settings, see [Configuration Reference](#7.1)
- For daemon lifecycle commands and health monitoring, see [Daemon Management](#7.2)
- For credential storage and API key management, see [Security and Credentials](#7.3)
- For migration guides from other frameworks, see [Migration from Other Frameworks](#7.4)

---

## System Architecture

OpenFang supports two deployment modes:

| Mode | Description | Use Case | Persistence |
|------|-------------|----------|-------------|
| **Daemon Mode** | HTTP API server with persistent kernel | Production, multi-client access, channel bridges | Agents persist across CLI invocations |
| **Single-Shot Mode** | In-process kernel for one command | Scripting, CI/CD, quick tasks | Agents destroyed when process exits |

The CLI automatically detects whether a daemon is running by checking for a PID file or using the `openfang status` command [docs/troubleshooting.md:36-40](). The API server handles 100+ REST/WS/SSE endpoints and facilitates real-time communication [CHANGELOG.md:96-97]().

**Sources:** [docs/troubleshooting.md:36-40](), [crates/openfang-api/Cargo.toml:1-6](), [CHANGELOG.md:96-97]()

---

## Configuration Hierarchy

OpenFang resolves configuration from multiple sources with a clear precedence order. The system supports structured configuration via `config.toml` and environment variables for secrets.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Env["Environment Variables"]
        ConfigFile["Main Configuration File"]
        DotEnv["Dotenv Secrets"]
        Defaults["System Defaults"]
    end

    subgraph "Code Entity Space"
        KernelConfig["struct KernelConfig<br/>(openfang_types::config)"]
        UserConfig["struct UserConfig<br/>(openfang_types::config)"]
        WebConfig["struct WebConfig<br/>(openfang_types::config)"]
        LlmConfig["struct LlmConfig<br/>(openfang_types::config)"]
    end

    Env -->|"OPENFANG_* overrides"| KernelConfig
    ConfigFile -->|"~/.openfang/config.toml"| KernelConfig
    DotEnv -->|"Loaded via resolve_api_key()"| LlmConfig
    Defaults -->|"#[serde(default)]"| KernelConfig
    
    KernelConfig --> UserConfig
    KernelConfig --> WebConfig
    KernelConfig --> LlmConfig
```

**Precedence (highest to lowest):**
1. **Environment variables** — Override everything (e.g. `OPENFANG_ALLOW_NO_AUTH=1` [CHANGELOG.md:14-14]()).
2. **`config.toml`** — Located at `~/.openfang/config.toml` [docs/configuration.md:31-35](). Every struct uses `#[serde(default)]`, making all fields optional [docs/configuration.md:41-41]().
3. **`~/.openfang/.env`** — Auto-loaded for API keys and secrets.
4. **Built-in defaults** — Fallback values provided by the `Default` trait implementations [docs/configuration.md:41-41]().

**Sources:** [docs/configuration.md:29-72](), [CHANGELOG.md:14-14]()

---

## Configuration Hot-Reload

The system supports hot-reloading for many components, including channel adapters and LLM provider settings, without requiring a full restart. Configuration hot-reload occurs via polling with a 30-second interval [CHANGELOG.md:105-105]().

| Hot-Reloadable | Restart Required |
|----------------|------------------|
| `channels` (Telegram, Discord, etc.) | `api_listen` address |
| `default_model` & `fallback_providers` | `data_dir` or `home_dir` |
| `web` search providers | `api_key` (Global Auth) |
| `users` (RBAC roles/bindings) | `network_enabled` (P2P) |

**Sources:** [docs/configuration.md:39-45](), [CHANGELOG.md:105-105]()

---

## Initialization Workflow

The `openfang init` command creates the workspace structure. It establishes the `home_dir` (default `~/.openfang`), `data_dir` for SQLite persistence, and installs 30 bundled agent templates [docs/configuration.md:83-84](), [crates/openfang-cli/src/bundled_agents.rs:121-134]().

```mermaid
graph TB
    Start["openfang init"]
    CreateDirs["Create Directories<br/>~/.openfang/{data,agents}"]
    InstallAgents["fn install_bundled_agents()<br/>(openfang_cli::bundled_agents)"]
    DetectKeys["Scan Env for API Keys<br/>(OPENAI, ANTHROPIC, etc.)"]
    WriteConfig["Write config.toml<br/>(Minimal or Full)"]
    
    Start --> CreateDirs
    CreateDirs --> InstallAgents
    InstallAgents --> DetectKeys
    DetectKeys --> WriteConfig
    WriteConfig --> Complete["Ready for 'openfang start'"]
```

**Sources:** [docs/troubleshooting.md:104-109](), [docs/configuration.md:48-72](), [crates/openfang-cli/src/bundled_agents.rs:121-134]()

---

## Daemon Lifecycle and Health

### Lifecycle Management
The daemon provides a heartbeat monitor to ensure 24/7 autonomous operation. It detects unresponsive agents and manages the transition between `reactive`, `continuous`, and `proactive` execution modes [CHANGELOG.md:45-45]().

### Health Monitoring
The API exposes health status via `/api/health`. Public requests receive a minimal status, while authenticated requests can access `/api/health/detail` [docs/troubleshooting.md:44-47](). Prometheus metrics are also available at `/api/metrics` [CHANGELOG.md:102-102]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        Health["GET /api/health<br/>(openfang_api)"]
        Metrics["GET /api/metrics<br/>(openfang_api)"]
        Registry["struct AgentRegistry<br/>(openfang_kernel)"]
    end

    subgraph "Daemon States"
        Running["AgentState::Running"]
        Crashed["AgentState::Crashed"]
        Terminated["AgentState::Terminated"]
    end

    Health -->|"Queries"| Registry
    Metrics -->|"Aggregates"| Registry
```

**Sources:** [docs/troubleshooting.md:42-49](), [CHANGELOG.md:45-45](), [CHANGELOG.md:102-102]()

---

## Security and Credentials

OpenFang implements a three-tier credential resolution system. Secrets are **never stored in `config.toml`** directly; instead, they are resolved from environment variables defined in fields like `api_key_env` [docs/configuration.md:43-43]().

### Authentication and RBAC
- **Global Auth**: If `api_key` is set in the root config, all API calls require a Bearer token [docs/configuration.md:231-232]().
- **RBAC**: Users are defined with roles (`owner`, `admin`, `user`, `viewer`) and bound to specific channel IDs (e.g., Telegram UID) [docs/configuration.md:182-196]().
- **Dashboard Security**: Dashboard passwords use `Argon2id` hashing with random salts to prevent brute-force attacks [crates/openfang-api/src/session_auth.rs:58-80](). This replaced legacy SHA256 hashing [CHANGELOG.md:31-38]().
- **Session Tokens**: Dashboard sessions use HMAC-SHA256 signed tokens containing username and expiry [crates/openfang-api/src/session_auth.rs:1-18]().

**Sources:** [crates/openfang-api/src/session_auth.rs:1-80](), [docs/configuration.md:43-43](), [docs/configuration.md:182-196](), [CHANGELOG.md:31-38]()

---

## Deployment Strategies

### Local Development
Run with `RUST_LOG=debug` to see detailed kernel and driver logs [docs/troubleshooting.md:51-57](). Use `openfang doctor` to diagnose configuration, database, or dependency issues [docs/troubleshooting.md:22-34]().

### Production / Docker
For production, use the provided `docker-compose.yml`. Ensure `api_listen` is set to a reachable interface and mount the `openfang-data` volume for persistence [docker-compose.yml:5-26]().

**Sources:** [docs/troubleshooting.md:22-57](), [docker-compose.yml:5-26](), [docs/configuration.md:86-91]()

---

