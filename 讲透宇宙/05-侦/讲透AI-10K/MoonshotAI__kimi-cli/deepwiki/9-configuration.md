<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/kimi-cli · page 9 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/configuration/config-files.md](docs/en/configuration/config-files.md)
- [docs/zh/configuration/config-files.md](docs/zh/configuration/config-files.md)
- [src/kimi_cli/config.py](src/kimi_cli/config.py)
- [tests/core/test_config.py](tests/core/test_config.py)

</details>



This document provides a comprehensive guide to the configuration system in Kimi Code CLI. It covers the configuration file structure, environment variable overrides, runtime settings, and how these entities map to the underlying codebase.

For information about OAuth authentication and credential storage, see [OAuth and Authentication](#9.7). For details on data file locations beyond configuration, see [Data Locations](#9.8).

## Overview

Kimi Code CLI uses a TOML-based configuration system (with legacy JSON support) to manage LLM providers, models, and agent behavior [docs/en/configuration/config-files.md:3-3](). The primary configuration file is located at `~/.kimi/config.toml` [docs/en/configuration/config-files.md:7-7](). On first run, the CLI automatically generates a default configuration file if one does not exist [docs/en/configuration/config-files.md:7-7]().

The configuration system is built using Pydantic models in `src/kimi_cli/config.py` to ensure type safety, validation, and serialization [src/kimi_cli/config.py:8-16]().

Sources: [docs/en/configuration/config-files.md:3-7](), [src/kimi_cli/config.py:8-16]()

## Configuration File Structure

The `Config` class is the root entity that aggregates all sub-configurations, including model lists, provider settings, and loop control parameters [src/kimi_cli/config.py:186-215](). It also manages global defaults like `default_thinking`, `default_yolo`, and the `theme` [docs/en/configuration/config-files.md:27-36](). If a legacy configuration format is detected, the CLI handles migration [docs/zh/configuration/config-files.md:236-240]().

Title: Configuration Model Hierarchy
```mermaid
classDiagram
    class "Config" {
        +str "default_model"
        +bool "default_thinking"
        +bool "default_yolo"
        +str "default_editor"
        +dict["str", "LLMModel"] "models"
        +dict["str", "LLMProvider"] "providers"
        +LoopControl "loop_control"
        +Services "services"
        +MCPConfig "mcp"
        +BackgroundConfig "background"
        +list["HookDef"] "hooks"
    }

    class "LLMProvider" {
        +ProviderType "type"
        +str "base_url"
        +SecretStr "api_key"
        +OAuthRef "oauth"
        +dict "custom_headers"
        +dict "env"
    }

    class "LLMModel" {
        +str "provider"
        +str "model"
        +int "max_context_size"
        +set "capabilities"
    }

    class "LoopControl" {
        +int "max_steps_per_turn"
        +int "max_retries_per_step"
        +int "reserved_context_size"
        +float "compaction_trigger_ratio"
        +int "max_ralph_iterations"
    }

    "Config" "1" *-- "many" "LLMModel" : "models"
    "Config" "1" *-- "many" "LLMProvider" : "providers"
    "Config" "1" *-- "1" "LoopControl" : "loop_control"
    "LLMProvider" "1" o-- "0..1" "OAuthRef" : "oauth"
```

Sources: [src/kimi_cli/config.py:186-215](), [src/kimi_cli/config.py:35-59](), [src/kimi_cli/config.py:60-74](), [src/kimi_cli/config.py:75-96]()

For details, see [Configuration File Structure](#9.1).

## LLM Provider Configuration

The `LLMProvider` class defines connection parameters for different AI platforms [src/kimi_cli/config.py:35-38](). Supported `ProviderType` values include `kimi`, `openai_legacy`, `openai_responses`, `anthropic`, `gemini`, `vertexai`, and internal testing providers like `_echo` [src/kimi_cli/config.py:21-21]().

| Field | Code Entity | Description |
| :--- | :--- | :--- |
| `type` | `LLMProvider.type` | The backend driver to use (e.g., `kimi`, `anthropic`) [src/kimi_cli/config.py:38-39]() |
| `base_url` | `LLMProvider.base_url` | The API endpoint for the provider [src/kimi_cli/config.py:40-41]() |
| `api_key` | `LLMProvider.api_key` | Stored as `SecretStr` to prevent accidental logging/exposure [src/kimi_cli/config.py:42-43]() |
| `oauth` | `LLMProvider.oauth` | Optional reference to external credentials managed by `OAuthManager` [src/kimi_cli/config.py:52-53]() |
| `env` | `LLMProvider.env` | Environment variables to set before provider instantiation [src/kimi_cli/config.py:44-45]() |

Sources: [src/kimi_cli/config.py:21-59](), [docs/en/configuration/config-files.md:96-103]()

For details, see [LLM Provider Configuration](#9.2).

## Model Configuration

The `LLMModel` class maps a friendly name to a specific model ID on a provider [src/kimi_cli/config.py:60-66](). It also defines constraints like `max_context_size` (in tokens) and specific `capabilities` such as `thinking`, `always_thinking`, `image_in`, or `video_in` [src/kimi_cli/config.py:21-21](), [src/kimi_cli/config.py:67-70]().

Sources: [src/kimi_cli/config.py:21-21](), [src/kimi_cli/config.py:60-74](), [docs/en/configuration/config-files.md:123-128]()

For details, see [Model Configuration](#9.3).

## Loop Control and Limits

Agent execution behavior is governed by the `LoopControl` model [src/kimi_cli/config.py:75-76](). This manages the intensity of the agent's work loop and triggers context compaction to stay within model limits [src/kimi_cli/config.py:75-96]().

| Setting | Default | Code Entity |
| :--- | :--- | :--- |
| Max Steps | 1000 | `LoopControl.max_steps_per_turn` [src/kimi_cli/config.py:78-83]() |
| Max Retries | 3 | `LoopControl.max_retries_per_step` [src/kimi_cli/config.py:84-85]() |
| Ralph Iterations | 0 | `LoopControl.max_ralph_iterations` [src/kimi_cli/config.py:86-87]() |
| Reserved Context | 50,000 | `LoopControl.reserved_context_size` [src/kimi_cli/config.py:88-91]() |
| Compaction Ratio | 0.85 | `LoopControl.compaction_trigger_ratio` [src/kimi_cli/config.py:92-95]() |

Sources: [src/kimi_cli/config.py:75-96]()

For details, see [Loop Control and Limits](#9.4).

## Services Configuration

The `Services` class handles external integrations like `MoonshotSearchConfig` and `MoonshotFetchConfig` [src/kimi_cli/config.py:162-169](). These are used by tools to perform web searches and fetch URL content when the `kimi` platform is used [docs/en/configuration/config-files.md:80-86](). These configurations also support `OAuthRef` for secure credential management [src/kimi_cli/config.py:137-138](). The `MCPConfig` also defines client-side settings for the Multi-Agent Communication Protocol, such as `tool_call_timeout_ms` [src/kimi_cli/config.py:171-176]().

Sources: [src/kimi_cli/config.py:128-169](), [docs/en/configuration/config-files.md:80-86](), [src/kimi_cli/config.py:171-176]()

For details, see [Services Configuration](#9.5).

## Environment Variables

Environment variables provide high-precedence overrides for configuration settings. They allow users to bypass configuration files for sensitive keys or quick testing.

Title: Environment Variable Mapping to Code Entities
```mermaid
graph TD
    subgraph "Provider Overrides"
        KIMI_BASE_URL["KIMI_BASE_URL"] --> LLMProvider_base_url["LLMProvider.base_url"]
        KIMI_API_KEY["KIMI_API_KEY"] --> LLMProvider_api_key["LLMProvider.api_key"]
        KIMI_MODEL_NAME["KIMI_MODEL_NAME"] --> LLMModel_model["LLMModel.model"]
        KIMI_MODEL_MAX_CONTEXT_SIZE["KIMI_MODEL_MAX_CONTEXT_SIZE"] --> LLMModel_max_context_size["LLMModel.max_context_size"]
        KIMI_MODEL_CAPABILITIES["KIMI_MODEL_CAPABILITIES"] --> LLMModel_capabilities["LLMModel.capabilities"]
        OPENAI_BASE_URL["OPENAI_BASE_URL"] --> LLMProvider_base_url
        OPENAI_API_KEY["OPENAI_API_KEY"] --> LLMProvider_api_key
    end
    subgraph "Global Overrides"
        KIMI_SHARE_DIR["KIMI_SHARE_DIR"] --> get_share_dir["get_share_dir()"]
    end
    subgraph "Update Control"
        KIMI_CLI_NO_AUTO_UPDATE["KIMI_CLI_NO_AUTO_UPDATE"] --> DisableAutoUpdateCheck["Disable Auto Update Check"]
    end
```

Sources: [src/kimi_cli/share.py:14]()

For details, see [Environment Variables](#9.6).

## OAuth and Authentication

The `OAuthRef` class facilitates credential storage outside the main configuration file [src/kimi_cli/config.py:26-32](). It supports `keyring` or `file` backends [src/kimi_cli/config.py:29-29](). This allows the CLI to perform secure login flows via the `/login` command without persisting plain-text tokens in `config.toml` [src/kimi_cli/config.py:52-53]().

Sources: [src/kimi_cli/config.py:26-32](), [src/kimi_cli/config.py:52-53]()

For details, see [OAuth and Authentication](#9.7).

## Data Locations

Kimi CLI organizes its data within a central directory (defaulting to `~/.kimi`) [docs/en/configuration/config-files.md:7-7]().

- **Configuration**: `config.toml` (or legacy formats) [docs/en/configuration/config-files.md:3-3]()
- **MCP Settings**: Managed via `MCPConfig` and `mcp.json` [src/kimi_cli/config.py:178-185]()
- **Credentials**: Managed via `OAuthRef` storage keys in the `credentials/` directory [src/kimi_cli/config.py:29-32]()
- **Hooks**: Lifecycle hooks defined in the `Config.hooks` list [src/kimi_cli/config.py:20-20]()
- **Background Tasks**: Runtime limits and behaviors defined in `BackgroundConfig` [src/kimi_cli/config.py:98-121]()

Sources: [docs/en/configuration/config-files.md:3-7](), [src/kimi_cli/config.py:20-20](), [src/kimi_cli/config.py:29-32](), [src/kimi_cli/config.py:98-121](), [src/kimi_cli/config.py:178-185]()

For details, see [Data Locations](#9.8).

---

