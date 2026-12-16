<!-- source: DeepWiki mcp.deepwiki.com · repo sansan0/TrendRadar · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-Cherry-Studio.md](README-Cherry-Studio.md)
- [README.md](README.md)
- [setup-windows.bat](setup-windows.bat)

</details>



This page guides you through the initial setup, configuration, and first run of TrendRadar. It provides a high-level overview of deployment options, configuration files, setup tooling, and validation workflows to get TrendRadar operational in your environment.

For detailed instructions and deep technical details, please refer to the child pages:
- **Installation and Setup:** [Installation and Setup](#2.1)
- **Main Configuration:** [Main Configuration (config.yaml)](#2.2)
- **Keyword Configuration:** [Keyword Configuration (frequency_words.txt)](#2.3)
- **Scheduling Configuration:** [Scheduling Configuration (timeline.yaml)](#2.4)
- **Visual Configuration Editor:** [Visual Configuration Editor](#2.5)
- **First Run and Testing:** [First Run and Testing](#2.6)

---

## Deployment Mode Selection

TrendRadar supports three primary deployment modes. The choice of deployment mode dictates how the application handles persistence, scheduling, and execution routines (`python -m trendradar`) [README-EN.md:38-41](), [pyproject.toml:19-21]().

### Deployment Mode Comparison

| Mode | Best For | Storage Backend | Execution Mechanism | Configuration Method |
|------|----------|-----------------|---------------------|---------------------|
| **GitHub Actions** | Trial users, zero-cost monitoring | `RemoteStorageBackend` (S3-compatible) | Scheduled via `.github/workflows/crawler.yml` | GitHub Secrets + `config/` files |
| **Docker** | Continuous operation, NAS/home server | `LocalStorageBackend` (SQLite) | Cron scheduler via `SCHEDULE` environment variable | `.env` file + `config/` files |
| **Local Python** | Development, testing, customization | `LocalStorageBackend` (SQLite) | Manual execution or custom cron wrapper | `config/` files only |

**Deployment Mode Architecture and Code Entities**

```mermaid
graph TB
    subgraph "Natural Language Deployment Space"
        UserChoice["User Deployment Choice"]
        CloudTrial["Cloud / Trial Environment"]
        AlwaysOn["Always-On Server Environment"]
        LocalDev["Local Development Environment"]
    end

    subgraph "Code Entity Space"
        UserChoice --> CloudTrial
        UserChoice --> AlwaysOn
        UserChoice --> LocalDev

        CloudTrial --> GHAWorkflow[".github/workflows/crawler.yml"]
        GHAWorkflow --> MainModule["trendradar.__main__.main()"]
        MainModule --> RemoteStorage["RemoteStorageBackend<br/>(S3 Storage)"]

        AlwaysOn --> DockerCompose["docker-compose.yml"]
        DockerCompose --> EntrypointScript["docker/entrypoint.sh"]
        EntrypointScript --> SupercronicEngine["Supercronic<br/>(SCHEDULE variable)"]
        SupercronicEngine --> MainModuleDocker["trendradar.__main__.main()"]
        MainModuleDocker --> LocalStorageDocker["LocalStorageBackend<br/>(SQLite DB)"]

        LocalDev --> PyProject["pyproject.toml / setup scripts"]
        PyProject --> MainModuleLocal["trendradar.__main__.main()"]
        MainModuleLocal --> LocalStorageLocal["LocalStorageBackend<br/>(SQLite DB)"]
    end
```

Sources: [README-EN.md:38-41](), [pyproject.toml:19-21](), [config/config.yaml:42-45]()

For comprehensive installation instructions across these environments, see [Installation and Setup](#2.1).

---

## Configuration Files Structure

TrendRadar uses a modular configuration system centered around the `config/` directory. These files control data collection sources, filtering rules, RSS feeds, AI behavior, and execution schedules.

### Configuration File Purposes

| File | Primary Purpose | Key Code & Config Elements |
|------|-----------------|----------------------------|
| `config.yaml` | Main settings for platforms, RSS, AI, and notifications | `app`, `platforms`, `rss`, `report`, `filter`, `schedule` [config/config.yaml:1-205]() |
| `frequency_words.txt` | Keyword matching rules and filtering syntax | `[GLOBAL_FILTER]`, `[WORD_GROUPS]`, regex patterns |
| `timeline.yaml` | Scheduling presets and time period definitions | `presets`, `day_plans`, `periods` |
| `ai_interests.txt` | Interest descriptions for AI-based filtering | Natural language interest profiles |

**Configuration Loading Architecture**

```mermaid
graph LR
    subgraph "Configuration Files"
        CFG["config/config.yaml"]
        FW["config/frequency_words.txt"]
        TL["config/timeline.yaml"]
    end

    subgraph "Parsing & Initialization Code Entities"
        CFG --> CM["ConfigManager.load_config()"]
        FW --> CM
        TL --> CM
        CM --> Val["Schema Validation"]
        Val --> AppCtx["AppContext.__init__()"]
        AppCtx --> ServiceOrchestration["Service Orchestration"]
    end
```

Sources: [config/config.yaml:1-205](), [README-EN.md:56-68]()

For deep dives into each configuration file, refer to:
- [Main Configuration (config.yaml)](#2.2)
- [Keyword Configuration (frequency_words.txt)](#2.3)
- [Scheduling Configuration (timeline.yaml)](#2.4)

---

## Setup Script Assistance

For users deploying locally or setting up Model Context Protocol (MCP) integrations (such as with Cherry Studio or Claude Desktop), TrendRadar provides automated setup scripts like `setup-windows.bat` [setup-windows.bat:1-181]() and corresponding shell scripts. These scripts verify Python versions, automatically install package managers like `uv`, sync project dependencies via `pyproject.toml`, and check for existing configuration templates.

For details on managing configuration via the web UI, see [Visual Configuration Editor](#2.5).

Sources: [setup-windows.bat:1-181](), [README-Cherry-Studio.md:64-78]()

---

## First Run and System Validation

After completing initial setup and configuration, you should validate system health and execution correctness before enabling automated scheduling. TrendRadar provides built-in diagnostics and testing commands to verify notification dispatch, database connectivity, and environment parameters.

For a step-by-step walkthrough of executing TrendRadar for the first time, testing notification channels, and running diagnostic checks, see [First Run and Testing](#2.6).

Sources: [config/config.yaml:155-173](), [README-EN.md:56-68]()

---

