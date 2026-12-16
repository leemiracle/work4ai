<!-- source: DeepWiki mcp.deepwiki.com · repo AstrBotDevs/AstrBot · extra page Default Configuration and Metadata · fetched 2026-11-19 -->

# Default Configuration and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [astrbot/cli/__init__.py](astrbot/cli/__init__.py)
- [astrbot/core/config/default.py](astrbot/core/config/default.py)
- [changelogs/v4.24.5.md](changelogs/v4.24.5.md)
- [changelogs/v4.25.0.md](changelogs/v4.25.0.md)
- [changelogs/v4.25.1.md](changelogs/v4.25.1.md)
- [changelogs/v4.25.2.md](changelogs/v4.25.2.md)
- [changelogs/v4.25.3.md](changelogs/v4.25.3.md)
- [changelogs/v4.9.1.md](changelogs/v4.9.1.md)
- [changelogs/v4.9.2.md](changelogs/v4.9.2.md)
- [dashboard/src/assets/mdi-subset/materialdesignicons-subset.css](dashboard/src/assets/mdi-subset/materialdesignicons-subset.css)
- [dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff](dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff)
- [dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff2](dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff2)
- [dashboard/src/i18n/locales/en-US/features/config-metadata.json](dashboard/src/i18n/locales/en-US/features/config-metadata.json)
- [dashboard/src/i18n/locales/ru-RU/features/config-metadata.json](dashboard/src/i18n/locales/ru-RU/features/config-metadata.json)
- [dashboard/src/i18n/locales/zh-CN/features/config-metadata.json](dashboard/src/i18n/locales/zh-CN/features/config-metadata.json)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



**Purpose and Scope**: This page details AstrBot's default configuration architecture, focusing on the `DEFAULT_CONFIG` structure, the `CONFIG_METADATA_2` schema, and configuration versioning constants defined in `astrbot/core/config/default.py`. It establishes how baseline configuration values, validation parameters, and dynamic UI rendering metadata are structured. Runtime management, APIs, and profiles are documented in [Configuration API and Management](2.2.5).

---

## Overview

AstrBot's configuration system relies on two foundational dictionaries and several supporting constants defined in `astrbot/core/config/default.py`:

1. **`DEFAULT_CONFIG`** — A nested dictionary containing default configuration values for all application domains.
2. **`CONFIG_METADATA_2`** — A metadata schema dictionary providing data types, descriptions, constraints, and UI rendering hints.
3. **`WEBHOOK_SUPPORTED_PLATFORMS`** — A list of platforms supporting webhook integration modes.

These components work together to ensure type safety during startup, provide validation rules, and drive dynamic UI generation in the web dashboard.

### High-Level Configuration Architecture (Natural Language to Code Entity Mapping)

```mermaid
graph TB
    subgraph "CodeEntitySpace_ConfigModule [astrbot/core/config/default.py]"
        DC["DEFAULT_CONFIG"]
        CM2["CONFIG_METADATA_2"]
        WSP["WEBHOOK_SUPPORTED_PLATFORMS"]
        PWM["PERSONAL_WECHAT_CONFIG_METADATA"]
    end

    subgraph "CodeEntitySpace_ConfigDomains"
        PS["platform_settings"]
        PSrc["provider_sources"]
        Prov["provider"]
        PSet["provider_settings"]
        AR["agent_runner"]
        SA["subagent_orchestrator"]
    end

    subgraph "CodeEntitySpace_Consumers"
        ABC["AstrBotConfig"]
        Validator["check_config_integrity"]
        WebUI["VueDashboardUI"]
    end

    DC --> PS
    DC --> PSrc
    DC --> Prov
    DC --> PSet
    DC --> AR
    DC --> SA

    DC --> ABC
    ABC --> Validator
    CM2 --> WebUI
    WSP --> Validator
    PWM --> WebUI
```

Sources: [astrbot/core/config/default.py:1-193]()

---

## `DEFAULT_CONFIG` Structure

The `DEFAULT_CONFIG` dictionary [astrbot/core/config/default.py:65-178]() defines the baseline parameters used when no user configuration file exists at `data/cmd_config.json`. It specifies a `config_version` integer to track configuration migrations.

### Major Configuration Domains

```mermaid
graph TD
    DefaultConfig["DEFAULT_CONFIG"] --> PlatformSettings["platform_settings"]
    DefaultConfig --> ProviderSources["provider_sources"]
    DefaultConfig --> Provider["provider"]
    DefaultConfig --> ProviderSettings["provider_settings"]
    DefaultConfig --> AgentRunner["agent_runner"]
    DefaultConfig --> SubagentOrchestrator["subagent_orchestrator"]
```

Sources: [astrbot/core/config/default.py:65-193]()

### `platform_settings` Domain
Controls message routing, rate limiting, sender whitelists, and reply behaviors. Key default fields include:
- `unique_session`: `False` (isolates platform sessions)
- `rate_limit`: Configures timing (`60` seconds), count (`30`), and strategy (`"stall"` or `"discard"`)
- `enable_id_white_list`: `True`
- `segmented_reply`: Configures automated text splitting based on regex or word thresholds [astrbot/core/config/default.py:67-108]().

Sources: [astrbot/core/config/default.py:67-108]()

### `provider_settings` Domain
Manages AI model behavior, image captioning, web searches, sandboxes, and safety options [astrbot/core/config/default.py:111-178](). It holds configuration for:
- `enable`: `True` (master switch)
- `web_search`: `False` (enables internet access tools)
- `streaming_response`: `False`
- `sandbox`: Container environments configuration including `booter` (`"shipyard_neo"`) and resource TTLs [astrbot/core/config/default.py:156-172]().

Sources: [astrbot/core/config/default.py:111-178]()

### `agent_runner` Domain
Defines the AI agent execution engine [astrbot/core/config/default.py:179-182](). 
- `runner_type`: Defaults to `"local"` (built-in agent runner). Supports external executors like Dify, Coze, Dashscope, and DeerFlow.
- `config`: Dynamically populated via `get_agent_runner_config_default("local")`.

Sources: [astrbot/core/config/default.py:179-182](), [dashboard/src/i18n/locales/en-US/features/config-metadata.json:4-24]()

### `subagent_orchestrator` Domain
Manages multi-agent delegation [astrbot/core/config/default.py:184-193]().
- `main_enable`: `False`
- `remove_main_duplicate_tools`: `False`
- `router_system_prompt`: Defines instructions for the task router model.

Sources: [astrbot/core/config/default.py:184-193]()

---

## `CONFIG_METADATA_2` Schema and Metadata

The `CONFIG_METADATA_2` dictionary provides a declarative metadata schema used by the dashboard UI and validation services. Each key corresponds to a configuration property, describing:
- Field type (`string`, `int`, `bool`, `list`, `object`)
- Localized description and help hints (localized through i18n JSON files such as [dashboard/src/i18n/locales/en-US/features/config-metadata.json]() and [dashboard/src/i18n/locales/zh-CN/features/config-metadata.json]())
- Visibility modifiers (`invisible`, `secret`)
- Platform templates (`config_template`) for quick-start configurations.

### Specialized Metadata: Personal WeChat
`PERSONAL_WECHAT_CONFIG_METADATA` defines hidden or specialized options for the Personal WeChat (`weixin_oc`) platform adapter, such as base URLs, polling intervals, and secure tokens [astrbot/core/config/default.py:14-52]().

Sources: [astrbot/core/config/default.py:14-52](), [dashboard/src/i18n/locales/en-US/features/config-metadata.json:1-163]()

---

## Versioning and Constants

AstrBot relies on several versioning constants to ensure schema and runtime compatibility:

| Constant Name | Source Location | Value / Default | Description |
| ------------- | --------------- | --------------- | ----------- |
| `VERSION` | [astrbot/core/config/default.py:5-11]() | Imported from `__version__` | Core application framework version |
| `DB_PATH` | [astrbot/core/config/default.py:13]() | `"data_v4.db"` | Default SQLite database file path |
| `config_version` | [astrbot/core/config/default.py:66]() | `3` | Configuration schema version inside `DEFAULT_CONFIG` |

### Version Synchronization (Natural Language to Code Entity Mapping)

```mermaid
graph TD
    ProjectToml["pyproject.toml"] --> AstrBotInit["astrbot/__init__.py"]
    AstrBotInit --> ConfigDefault["astrbot/core/config/default.py"]
    AstrBotInit --> CliInit["astrbot/cli/__init__.py"]

    subgraph "CodeEntitySpace_VersionSync"
        ProjectToml --- VersionAttr["version = 4.28.0"]
        AstrBotInit --- PackageVersion["__version__"]
        ConfigDefault --- ModuleVersion["VERSION = __version__"]
        CliInit --- CliModule["cli_module"]
    end
```

Sources: [astrbot/core/config/default.py:5-11](), [pyproject.toml:3](), [astrbot/cli/__init__.py:1-3]()

---

## Summary Table: Key Configuration Entities

| Natural Language Concept | Code Entity / Symbol | File Path & Line Range | Role / Description |
|--------------------------|---------------------|------------------------|--------------------|
| Default Configuration | `DEFAULT_CONFIG` | [astrbot/core/config/default.py:65-178]() | Baseline configuration dictionary loaded on fresh startup |
| Configuration Metadata | `CONFIG_METADATA_2` | [astrbot/core/config/default.py:270-1404]() | Schema definitions for validation and dynamic UI generation |
| Version Identifier | `VERSION` | [astrbot/core/config/default.py:5-11]() | Package version indicator synced with project metadata |
| Webhook Support List | `WEBHOOK_SUPPORTED_PLATFORMS` | [astrbot/core/config/default.py:54-62]() | List of platforms supporting unified webhook bindings |
| Personal WeChat Config | `PERSONAL_WECHAT_CONFIG_METADATA` | [astrbot/core/config/default.py:14-52]() | Specialized metadata schema for Weixin OC adapter |

Sources: [astrbot/core/config/default.py:1-193]()

---

