<!-- source: DeepWiki mcp.deepwiki.com · repo openinterpreter/openinterpreter · page 6 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mintignore](.mintignore)
- [codex-rs/config/src/config_toml.rs](codex-rs/config/src/config_toml.rs)
- [codex-rs/config/src/profile_toml.rs](codex-rs/config/src/profile_toml.rs)
- [codex-rs/config/src/schema.rs](codex-rs/config/src/schema.rs)
- [codex-rs/core-api/src/lib.rs](codex-rs/core-api/src/lib.rs)
- [codex-rs/core/config.schema.json](codex-rs/core/config.schema.json)
- [codex-rs/core/src/config/config_tests.rs](codex-rs/core/src/config/config_tests.rs)
- [codex-rs/core/src/config/mod.rs](codex-rs/core/src/config/mod.rs)
- [codex-rs/core/src/session/config_lock.rs](codex-rs/core/src/session/config_lock.rs)
- [codex-rs/features/src/feature_configs.rs](codex-rs/features/src/feature_configs.rs)
- [codex-rs/features/src/lib.rs](codex-rs/features/src/lib.rs)
- [codex-rs/features/src/tests.rs](codex-rs/features/src/tests.rs)
- [codex-rs/thread-manager-sample/src/main.rs](codex-rs/thread-manager-sample/src/main.rs)
- [docs-site/assets/open-interpreter-terminal-hero.png](docs-site/assets/open-interpreter-terminal-hero.png)
- [docs-site/terminal-index.mdx](docs-site/terminal-index.mdx)
- [docs/acp.md](docs/acp.md)
- [docs/app-server.md](docs/app-server.md)
- [docs/auto-review.md](docs/auto-review.md)
- [docs/config.md](docs/config.md)
- [docs/example-config.md](docs/example-config.md)
- [docs/github-action.md](docs/github-action.md)
- [docs/sdk.md](docs/sdk.md)
- [scripts/test-codex-sdk-compat.sh](scripts/test-codex-sdk-compat.sh)

</details>



The Open Interpreter configuration system is a multi-layered, hierarchical engine designed to resolve settings from a variety of sources ranging from hardcoded defaults to runtime CLI overrides. It manages everything from model selection and provider credentials to security sandboxing policies and experimental feature toggles.

## Layered Configuration Precedence

The effective configuration is resolved by merging layers in a specific order of precedence. Higher-precedence values override lower ones.

| Precedence | Source | Location / Method |
| :--- | :--- | :--- |
| 1 (Lowest) | Built-in Defaults | Hardcoded in the Rust core |
| 2 | System/Managed | Administrative or environment-specific defaults |
| 3 | User Config | `~/.openinterpreter/config.toml` [docs/config.md:6-11]() |
| 4 | Project Config | `.openinterpreter/config.toml` (if directory is trusted) [docs/config.md:13-17]() |
| 5 | Profile | Selected via `--profile <name>` [docs/config.md:60-73]() |
| 6 (Highest) | CLI Overrides | `-c key=value`, `--enable`, or dedicated flags [docs/config.md:19-30]() |

The system uses `ConfigLayerStack` to manage these levels and ensures that sensitive settings (like project-level overrides) are only applied if the directory is trusted [codex-rs/core/src/config/mod.rs:10-12]().

Sources: [docs/config.md:21-33](), [codex-rs/core/src/config/mod.rs:10-12]()

## Core Components

The configuration system is partitioned into three primary areas:

### 1. Config Struct and Schema
The `Config` struct in the core library is the central source of truth for a running session [codex-rs/core/src/config/mod.rs:176-200](). It is mirrored by `ConfigToml`, which defines the persistent disk format [codex-rs/config/src/config_toml.rs:152-160](). The system also maintains a formal JSON schema for validation and editor support.
*   **Key Fields:** `model`, `model_provider`, `sandbox_mode`, `approval_policy`, and `mcp_servers` [codex-rs/core/config.schema.json:155-185]().
*   **Validation:** The `ConfigToml` struct uses `schemars` to generate `config.schema.json` [codex-rs/config/src/config_toml.rs:54-57]().

For details, see [Config Struct and ConfigBuilder](#6.1).

### 2. Config Loader and Profiles
The `config_loader` handles the IO-heavy task of finding files on disk, resolving relative paths, and applying profiles.
*   **Profiles:** Named groups of settings defined in `[profiles.<name>]` sections of the TOML [docs/config.md:60-73]().
*   **Feature Flags:** Managed via the `Features` struct and `[features]` table, allowing granular control over subsystems like `memories`, `hooks`, or `unified_exec` [codex-rs/features/src/lib.rs:82-180]().

For details, see [Config Loader, Profiles, and Feature Flags](#6.2).

### 3. Model Providers and Harnesses
This subsystem maps abstract model names to specific API implementations.
*   **Providers:** Built-in support for OpenAI, Bedrock, Ollama, and LM Studio, with support for custom OpenAI-compatible endpoints [codex-rs/config/src/config_toml.rs:31-37]().
*   **Harnesses:** Compatibility modes (e.g., `claude-code`, `kimi-cli`) that reshape the agent's prompt and tool surface to match other AI interfaces [docs/config.md:133-148]().

For details, see [Model Providers and Harness Modes](#6.3).

## Data Flow: From File to Runtime

The following diagram illustrates how the `ConfigLoader` transforms static TOML files and CLI arguments into the active `Config` struct used by the `ThreadManager`.

### Configuration Resolution Flow
```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        USER_TOML["~/.openinterpreter/config.toml"]
        PROJ_TOML[".openinterpreter/config.toml"]
        CLI_ARGS["--profile fast -c model=gpt-4"]
    end

    subgraph "Code Entity Space (Rust)"
        CL["codex_config::loader::load_config_layers_state"]
        CT["codex_config::config_toml::ConfigToml"]
        CP["codex_config::profile_toml::ConfigProfile"]
        CB["codex_core::config::ConfigBuilder"]
        CONF["codex_core::config::Config"]
        TM["codex_core::ThreadManager"]
    end

    USER_TOML --> CL
    PROJ_TOML --> CL
    CLI_ARGS --> CL
    
    CL --> CT
    CT -- "extract profile" --> CP
    CP --> CB
    CT --> CB
    CB -- "build()" --> CONF
    CONF --> TM
```
Sources: [codex-rs/core/src/config/mod.rs:10-33](), [codex-rs/config/src/config_toml.rs:152-160](), [codex-rs/thread-manager-sample/src/main.rs:133-153]()

## Feature Flag Architecture

Features are defined in the `codex-features` crate. Each feature has a `Stage` (UnderDevelopment, Experimental, Stable, Deprecated, or Removed) which dictates its visibility in the TUI `/experimental` menu and its default state [codex-rs/features/src/lib.rs:36-51]().

### Feature Lifecycle Mapping
```mermaid
graph LR
    subgraph "Feature Definitions (codex_features::Feature)"
        F_SHELL["Feature::ShellTool"]
        F_MEM["Feature::MemoryTool"]
        F_CODE["Feature::CodeMode"]
        F_UA["Feature::RuntimeMetrics"]
    end

    subgraph "Stages (codex_features::Stage)"
        STABLE["Stage::Stable"]
        EXP["Stage::Experimental"]
        DEV["Stage::UnderDevelopment"]
    end

    F_SHELL --> STABLE
    F_UA --> EXP
    F_MEM --> EXP
    F_CODE --> EXP
```
Sources: [codex-rs/features/src/lib.rs:36-51](), [codex-rs/features/src/lib.rs:83-140]()

## Security and Sandboxing Config

The configuration system enforces security through `sandbox_mode` and `approval_policy`. These settings determine whether the agent can write to the workspace, access the network, or execute commands without user confirmation [docs/config.md:47-52]().

*   **Managed Permissions:** Users can define named profiles in a `[permissions]` table to whitelist specific filesystem paths or network domains [codex-rs/config/src/config_toml.rs:8-9]().
*   **Enforcement:** The `Permissions` struct in the core library materializes these TOML settings into actionable policies for the execution environment [codex-rs/thread-manager-sample/src/main.rs:189-192]().

Sources: [codex-rs/core/src/config/mod.rs:104-113](), [codex-rs/config/src/config_toml.rs:180-185](), [docs/config.md:47-52]()

---

