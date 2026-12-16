<!-- source: DeepWiki mcp.deepwiki.com · repo chenhg5/cc-connect · page 2 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cmd/cc-connect/main.go](cmd/cc-connect/main.go)
- [config.example.toml](config.example.toml)
- [config/config.go](config/config.go)
- [config/config_test.go](config/config_test.go)
- [docs/usage.md](docs/usage.md)
- [docs/usage.zh-CN.md](docs/usage.zh-CN.md)

</details>



This document describes cc-connect's configuration system, including the TOML file structure, runtime updates, and persistence mechanisms. Configuration defines projects, agents, platforms, and all system-wide settings.

For information about specific configuration sections:
- Agent provider configuration and switching: see [API Provider Management](#2.3)
- Hot-reload and runtime updates: see [Runtime Configuration Updates](#2.4)
- Complete TOML file reference: see [Configuration File Reference](#2.1)
- Project setup and multi-project architecture: see [Project Configuration](#2.2)

## Overview

The configuration system serves as the foundation for cc-connect's multi-project architecture. A single `config.toml` file defines:

- **Projects**: Each project binds one agent (with a working directory or base directory) to one or more messaging platforms. [config.example.toml:11-14]()
- **Global settings**: Language, data directory, rate limits, speech/TTS, logging, and display truncation. [config/config.go:85-119]()
- **Global Providers**: Define API keys once and reference them in multiple projects via `provider_refs`. [config.example.toml:65-70]()
- **Custom commands and aliases**: Reusable slash commands and natural language triggers defined globally. [config/config.go:94-95]()
- **Security and Resource Controls**: Banned words, per-session rate limiting, and outgoing message throttling. [config/config.go:96-104]()
- **Advanced Orchestration**: OS-level user isolation via `run_as_user` to sandbox agent execution. [config.example.toml:109-148]()

The configuration is loaded at startup in `main.go` using `config.Load(configPath)` [cmd/cc-connect/main.go:163-167](). It can be reloaded at runtime or persisted automatically when users make changes through chat commands.

**Sources**: [config.example.toml:1-177](), [config/config.go:85-119](), [cmd/cc-connect/main.go:163-177]()

## Configuration File Structure

### File Location and Path Resolution

The configuration file path is resolved in `main.go` via `resolveConfigPath` [cmd/cc-connect/main.go:135](). It typically looks for:

1. The path provided by the `--config` CLI flag. [cmd/cc-connect/main.go:117]()
2. `./config.toml` in the current working directory.
3. `~/.cc-connect/config.toml` in the user's home directory (recommended). [INSTALL.md:113]()

The resolved path is stored in `config.ConfigPath` to facilitate runtime saving [config/config.go:84]().

**Data directory** (session storage) defaults to `~/.cc-connect` but can be overridden via the `data_dir` field [config/config.go:87]().

**Sources**: [cmd/cc-connect/main.go:117-169](), [config/config.go:83-87](), [config.example.toml:37-40](), [INSTALL.md:110-115]()

### TOML Structure Overview

```toml
# Global settings
language = "en"
data_dir = "~/.cc-connect"
attachment_send = "on"

[log]
level = "info"

# Global Providers shared across projects
[[providers]]
name = "anthropic"
api_key = "${ANTHROPIC_API_KEY}"
agent_types = ["claudecode"]

[display]
thinking_max_len = 300
tool_max_len = 500

[stream_preview]
enabled = true
interval_ms = 1500

# Project definitions
[[projects]]
name = "backend-api"
run_as_user = "sandbox-user"

[projects.agent]
type = "claudecode"
[projects.agent.options]
work_dir = "/path/to/code"

[[projects.platforms]]
type = "feishu"
[projects.platforms.options]
app_id = "${FEISHU_APP_ID}"
```

**Sources**: [config.example.toml:1-177]()

## Configuration Data Model

### TOML to Go Struct Mapping

The following diagram maps the TOML structure to Go entities defined in `config/config.go`.

```mermaid
graph TB
    TOML["config.toml<br/>(TOML file)"]
    
    Config["Config struct<br/>(config/config.go:86-137)"]
    
    Projects["[]ProjectConfig<br/>(config/config.go:94)"]
    AgentCfg["AgentConfig<br/>(config/config.go:215-220)"]
    PlatformCfg["[]PlatformConfig<br/>(config/config.go:230-233)"]
    ProviderCfg["[]ProviderConfig<br/>(config/config.go:222-228)"]
    
    Commands["[]CommandConfig<br/>(config/config.go:95)"]
    RateLimit["RateLimitConfig<br/>(config/config.go:105)"]
    OutgoingLimit["OutgoingRateLimitConfig<br/>(config/config.go:106)"]
    
    TOML --> Config
    
    Config --> Projects
    Config --> Commands
    Config --> RateLimit
    Config --> OutgoingLimit
    
    Projects --> AgentCfg
    Projects --> PlatformCfg
    
    %% Global Providers
    Config --> GlobalProviders["[]ProviderConfig<br/>(config/config.go:92)"]
    
    AgentCfg --> ProviderCfg
    
    Config -.->|DataDir| DataDir["string"]
    Config -.->|Language| Language["string"]
    
    AgentCfg -.->|Type| AgentType["string"]
    AgentCfg -.->|Options| AgentOpts["map[string]any"]
    
    PlatformCfg -.->|Type| PlatType["string"]
    PlatformCfg -.->|Options| PlatOpts["map[string]any"]
```

**Sources**: [config/config.go:86-233]()

### Core Configuration Structs

| Struct | TOML Section | Purpose | Key Fields |
|--------|--------------|---------|------------|
| `Config` | (root) | Top-level configuration | `DataDir`, `Projects`, `Providers`, `Language`, `RateLimit` |
| `ProjectConfig` | `[[projects]]` | Project definition | `Name`, `Mode`, `Agent`, `Platforms`, `RunAsUser` |
| `AgentConfig` | `[projects.agent]` | Agent configuration | `Type`, `Options`, `Providers` |
| `PlatformConfig` | `[[projects.platforms]]` | Platform connection | `Type`, `Options` |
| `ProviderConfig` | `[[providers]]` | LLM provider credentials | `Name`, `APIKey`, `BaseURL`, `Model` |
| `OutgoingRateLimitConfig`| `[outgoing_rate_limit]` | Platform-side throttling | `MaxPerSecond`, `Burst`, `Platforms` (map) |
| `StreamPreviewConfig` | `[stream_preview]` | Real-time IM updates | `Enabled`, `IntervalMs`, `MinDeltaChars` |
| `DisplayConfig` | `[display]` | Content truncation | `ThinkingMaxLen`, `ToolMaxLen` |

**Sources**: [config/config.go:86-240]()

## Global Configuration Settings

### Language and Localization
- **Field**: `language` [config/config.go:99]()
- **Values**: "en", "zh", etc.
- **Behavior**: If empty, the system attempts auto-detect from user's first message [config.example.toml:23-24]().

### Rate Limiting
- **Inbound**: `[rate_limit]` controls how many messages a user can send per session window [config/config.go:105]().
- **Outbound**: `[outgoing_rate_limit]` prevents API bans on platforms by throttling outgoing messages [config/config.go:106]().

### Webhook and Management API
- **Webhook**: `[webhook]` exposes an HTTP endpoint for external triggers like Git hooks [config/config.go:151-156]().
- **Management**: `[management]` enables a REST API for the Web UI [config/config.go:177-183]().
- **Bridge**: `[bridge]` enables a WebSocket bridge for external platform adapters [config/config.go:159-165]().

**Sources**: [config.example.toml:159-177](), [config/config.go:86-183]()

## Configuration Lifecycle

### Load and Validation Flow

The system validates the configuration immediately after loading to ensure all required fields are present.

```mermaid
stateDiagram-v2
    [*] --> Load: config.Load(path)
    Load --> Validate: cfg.validate()
    
    state Validate {
        [*] --> ProjectsExist: At least one project?
        ProjectsExist --> ProjectNames: Each has Name?
        ProjectNames --> AgentTypes: Each has Agent.Type?
        AgentTypes --> PlatformCheck: Each has Platforms?
        PlatformCheck --> RunAsCheck: Valid run_as_user?
        RunAsCheck --> [*]
    }
    
    Validate --> EngineInit: Success
    Validate --> Exit: Failure (slog.Error)
    
    EngineInit --> [*]: Running
```

**Validation Rules**:
1. At least one `[[projects]]` entry is required [config/config_test.go:22]().
2. Every project must have a `name` [config/config_test.go:31]().
3. Every project must have an `agent.type` [config/config_test.go:45]().
4. `run_as_user` must not be root and must contain valid characters [config/config.go:71-75]().
5. Multi-workspace projects require a `base_dir` [config/config_test.go:83]().

**Sources**: [config/config.go:64-78](), [config/config_test.go:13-105](), [cmd/cc-connect/main.go:163-188]()

### Hot-Reload and Persistence

The `config` package provides several functions to modify the `config.toml` file at runtime. These functions use a global mutex `configMu` to ensure thread safety [config/config.go:81]().

| Function | Persistence Trigger | Code Reference |
|----------|---------------------|----------------|
| `SaveActiveProvider` | Switching active LLM provider | [config/config.go:323-347]() |
| `AddCommand` / `RemoveCommand` | Adding/Removing slash commands | [config/config.go:485-537]() |
| `SaveLanguage` | Changing bot language | [config/config.go:446-462]() |
| `AddProviderToConfig` | Adding a new API provider | [config/config.go:350-382]() |

Changes are saved using `saveConfig(cfg)`, which performs an atomic write by creating a temporary file and renaming it to `ConfigPath` [config/config.go:420-443]().

**Sources**: [config/config.go:80-537]()

## Summary

The configuration system is designed for high-density operation where a single `cc-connect` process manages multiple codebases and messaging platforms.

- **Isolation**: Each project in the config is instantiated as a separate `core.Engine` [cmd/cc-connect/main.go:193-255]().
- **Security**: Includes `run_as_user` for OS-level sandboxing of agents [config.example.toml:109-148]().
- **Persistence**: Runtime changes to providers, models, and commands are automatically flushed back to `config.toml` [config/config.go:420-443]().

For detailed reference, see:
- [Configuration File Reference](#2.1)
- [Project Configuration](#2.2)
- [API Provider Management](#2.3)
- [Runtime Configuration Updates](#2.4)

**Sources**: [cmd/cc-connect/main.go:193-255](), [config/config.go:86-137]()

---

