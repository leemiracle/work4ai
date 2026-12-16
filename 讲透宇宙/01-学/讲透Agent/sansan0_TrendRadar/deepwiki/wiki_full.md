# Page: TrendRadar Overview

# TrendRadar Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-EN.md](README-EN.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [version](version)

</details>



## Purpose and Scope

TrendRadar is a high-performance news aggregation and analysis system designed to combat information overload. It monitors trending topics from 11+ platforms (Zhihu, Weibo, Bilibili, etc.) and RSS feeds, filtering content through user-defined keyword groups and delivering personalized notifications through 9+ channels. The system features advanced AI integration via LiteLLM for multi-dimensional analysis, translation, and smart filtering.

TrendRadar supports a Model Context Protocol (MCP) server for conversational data queries and interactive push capabilities. It is designed for flexible deployment across GitHub Actions (with remote cloud storage), Docker (local persistence), and direct Python environments.

**Current Version**: 6.11.0 [version:1-1]()

Sources: [README-EN.md:7-43](), [README.md:7-45](), [version:1-1]()

---

## System Purpose

TrendRadar transforms passive algorithm-driven consumption into active information acquisition. Users configure specific keywords (e.g., "AI", "Nvidia", "Policy") once, and the system delivers only relevant trending news, preventing "app fatigue" and "information bubbles."

**Core Value Proposition**:
- **Multi-Platform Aggregation**: Unifies 11+ major platforms and arbitrary RSS feeds into one stream.
- **Sophisticated Filtering**: Supports regex, required/excluded word logic, and AI-based interest scoring.
- **Weighted Ranking**: Calculates "Hotspot Weight" based on rank, frequency, and platform hot values.
- **Intelligent Analysis**: Leverages LLMs for trend summarization, sentiment detection, and cross-platform signals.
- **Flexible Delivery**: Atomic message batching for 9+ notification channels including Feishu, Telegram, and WeWork.

Sources: [README-EN.md:7-43](), [README.md:7-45]()

---

## High-Level Architecture

TrendRadar is organized into functional subsystems managed by a central service orchestrator and configured through `pyproject.toml` dependency definitions and entry points.

Title: TrendRadar System Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["User News & Trend Requests"]
        NewsSources["Multi-Platform News Sources"]
    end

    subgraph "Code Entity Space"
        MainEntry["trendradar.__main__:main"]
        MCPRun["mcp_server.server:run_server"]
        AppCtx["trendradar/context.py:AppContext"]
        StorageMgr["trendradar/storage/manager.py"]
        LiteLLMClient["litellm==1.82.6"]
    end

    UserReq --> MCPRun
    NewsSources --> MainEntry
    MainEntry --> AppCtx
    MCPRun --> AppCtx
    AppCtx --> StorageMgr
    AppCtx --> LiteLLMClient
```

Title: Component Flow and Code Entity Mapping
```mermaid
graph TB
    subgraph "Acquisition & Control"
        NewsAPI["NewsNow API Client"]
        RSSFetcher["feedparser==6.0.12"]
    end
    
    subgraph "Core Processing"
        Main["trendradar.__main__:main"]
        Context["trendradar/context.py"]
        Analyzer["trendradar/core/analyzer.py"]
        Frequency["trendradar/core/frequency.py"]
    end
    
    subgraph "Storage & AI Integration"
        StorageManager["trendradar/storage/manager.py"]
        LiteLLM["litellm==1.82.6"]
        FastMCP["fastmcp==2.12.5"]
    end
    
    NewsAPI --> Main
    RSSFetcher --> Main
    Main --> Context
    Context --> Analyzer
    Context --> Frequency
    Context --> StorageManager
    Analyzer --> LiteLLM
    StorageManager --> FastMCP
```

Sources: [pyproject.toml:1-31](), [version:1-1]()

---

## Core Components

### Application Entry Point

The system is executed via `python -m trendradar` or through package scripts defined in project configuration [pyproject.toml:19-21]().

**Key Classes and Scripts**:
- `trendradar = "trendradar.__main__:main"`: CLI and standard execution entry point [pyproject.toml:20-20]().
- `trendradar-mcp = "mcp_server.server:run_server"`: Model Context Protocol server entry point [pyproject.toml:21-21]().
- `AppContext`: Centralized provider for configuration, storage, and shared services.

Sources: [pyproject.toml:19-22]()

---

## Data Processing Pipeline

The system processes data through a hierarchical pipeline, combining traditional keyword matching with modern AI filtering.

1. **Acquisition**: Fetches data from `newsnow` API and RSS sources (`feedparser==6.0.12`).
2. **Normalization**: Standardizes URLs and content formats.
3. **Keyword Filtering**: Matches against frequency word configurations using regex and logic (+/- word markers).
4. **AI Smart Filtering**: (Optional) Scores news based on interest profiles using LLM clients (`litellm==1.82.6`).
5. **Weighting**: Calculates hotness scores to prioritize content.
6. **AI Analysis**: Generates summaries and insights using LiteLLM.
7. **Distribution**: Generates HTML reports and sends multi-channel notifications.

Sources: [pyproject.toml:6-17]()

---

## Storage Architecture

TrendRadar supports dual-backend storage, automatically selecting the appropriate mode based on the environment and boto3/sqlite integrations.

- **LocalStorageBackend**: Uses SQLite (`pyproject.toml` dependencies) for local or Docker deployments.
- **RemoteStorageBackend**: Designed for GitHub Actions using `boto3==1.42.76` for S3-compatible storage synchronization.

Sources: [pyproject.toml:1-17]()

---

## Deployment Models

| Deployment | Storage | Scheduler | Use Case |
| :--- | :--- | :--- | :--- |
| **GitHub Actions** | Remote (S3/R2/Boto3) | GitHub Cron | Serverless, free execution |
| **Docker** | Local Volume | Supercronic | Self-hosted, reliable persistence |
| **Local Python** | Local Files | OS Cron / Manual | Development and testing (`uv` / Python >=3.12) |

Sources: [README-EN.md:38-43](), [pyproject.toml:5-17]()

---

## MCP AI Analysis System

TrendRadar includes a Model Context Protocol (MCP) server (`trendradar-mcp`, powered by `fastmcp==2.12.5`) which allows AI clients to interact with the system's data.

**Features**:
- **Data Access**: Query historical news, trends, and RSS feeds via AI tools.
- **Interactive Tools**: Tools for date resolution, topic search, and sentiment analysis.
- **AI Push**: Enables AI models to generate and send notifications directly to configured channels.

Sources: [pyproject.toml:10-10](), [pyproject.toml:21-21]()

---

# Page: Getting Started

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-Cherry-Studio.md](README-Cherry-Studio.md)
- [mcp_server/utils/date_parser.py](mcp_server/utils/date_parser.py)
- [pyproject.toml](pyproject.toml)
- [setup-mac.sh](setup-mac.sh)
- [setup-windows-en.bat](setup-windows-en.bat)
- [setup-windows.bat](setup-windows.bat)
- [start-http.bat](start-http.bat)
- [start-http.sh](start-http.sh)
- [uv.lock](uv.lock)

</details>



This page covers the installation requirements, setup procedures, and environment preparation for TrendRadar. It details automated deployment scripts for Windows and macOS platforms, UV package manager integration, dependency mapping, and configuration validation required to run TrendRadar in different deployment modes.

Sources: [pyproject.toml:1-31](), [setup-windows.bat:1-181](), [setup-mac.sh:1-118]()

## Prerequisites

TrendRadar requires specific system components to be installed prior to running the deployment scripts:

| Requirement | Minimum Version | Code Validation / Reference |
|-------------|----------------|---------------------------|
| Python | 3.12+ (3.10+ supported in scripts) | `python --version` [pyproject.toml:5-5](), [setup-windows.bat:48-48]() |
| UV Package Manager | Latest | `uv --version` (auto-installed via scripts) [setup-windows.bat:57-104]() |
| Internet Connection | - | Required for package fetching via `uv sync` [setup-windows.bat:113-114]() |

The project explicitly defines Python `>=3.12` in its metadata [pyproject.toml:5-5](), aligned with the dependency lockfile specifications [uv.lock:3-3]().

Sources: [pyproject.toml:5-5](), [uv.lock:3-3](), [setup-windows.bat:45-54]()

## Setup Script Architecture

TrendRadar provides platform-specific orchestration scripts (`setup-windows.bat`, `setup-windows-en.bat`, and `setup-mac.sh`) that automate python environment creation, dependency synchronization, and configuration file verification.

### Title: Setup Script Execution Flow - Code Entity Mapping
```mermaid
graph TB
    subgraph "Windows Deployment"
        WinStart["setup-windows.bat"]
        WinPyCheck["python --version"]
        WinUVCheck["where uv"]
        WinUVInstall["PowerShell Install or pip"]
        WinSync["uv sync"]
        WinConfigCheck["config/config.yaml"]
    end
    
    subgraph "macOS Deployment"
        MacStart["setup-mac.sh"]
        MacPyCheck["command -v uv"]
        MacUVInstall["curl -LsSf astral.sh/uv/install.sh"]
        MacSync["uv sync"]
        MacConfigCheck2["config/config.yaml"]
    end
    
    subgraph "Python Package Metadata"
        ReadPyproject["pyproject.toml"]
        CreateVenv[".venv/ Virtual Env"]
        InstallDeps["uv.lock Dependencies"]
    end
    
    subgraph "Application Entrypoints"
        MainScript["trendradar.__main__:main"]
        MCPServer["mcp_server.server:run_server"]
    end
    
    WinStart --> WinPyCheck --> WinUVCheck
    WinUVCheck -->|Not Found| WinUVInstall --> WinSync
    WinUVCheck -->|Found| WinSync
    WinSync --> WinConfigCheck
    
    MacStart --> MacPyCheck
    MacPyCheck -->|Not Found| MacUVInstall --> MacSync
    MacPyCheck -->|Found| MacSync
    MacSync --> MacConfigCheck2
    
    WinSync --> ReadPyproject
    MacSync --> ReadPyproject
    ReadPyproject --> CreateVenv
    CreateVenv --> InstallDeps
    
    InstallDeps --> MainScript
    InstallDeps --> MCPServer
```

The setup scripts enforce a strict multi-stage validation pipeline:
1. Root directory resolution to locate `pyproject.toml` [setup-windows.bat:10-24]()
2. Interpreter checks for `python` availability [setup-windows.bat:45-53]()
3. Package manager verification (`uv`), executing an automated bootstrap fallback if missing [setup-windows.bat:57-90]()
4. Virtual environment provisioning via `uv sync` [setup-windows.bat:113-114]()

Sources: [setup-windows.bat:11-151](), [setup-mac.sh:17-84](), [pyproject.toml:1-17]()

## Windows Installation Process

The automated batch scripts `setup-windows.bat` and `setup-windows-en.bat` handle environment initialization on Windows systems:

- **Root Directory Detection**: Uses `%~dp0` to establish the absolute project boundary, ensuring reliable file access regardless of the invocation shell working directory [setup-windows.bat:10-18]().
- **Dependency Syncing**: Invokes `uv sync` to construct an isolated `.venv` directory based on `pyproject.toml` and locks versions using `uv.lock` [setup-windows.bat:113-128]().
- **Configuration Check**: Verifies the presence of `config/config.yaml`, prompting the user if manual instantiation from `config/config.example.yaml` is required [setup-windows.bat:138-151]().

Sources: [setup-windows.bat:1-181](), [setup-windows-en.bat:1-176]()

## macOS Installation Process

For macOS and Unix-like environments, `setup-mac.sh` coordinates identical initialization tasks:

1. **UV Bootstrap**: Verifies `uv` availability via `command -v uv`, downloading and sourcing the binary from `astral.sh` if absent [setup-mac.sh:22-58]().
2. **Environment Assembly**: Executes `uv sync` to provision dependencies [setup-mac.sh:66-73]().
3. **Script Permissions**: Automatically grants execution privileges to control scripts such as `start-http.sh` [setup-mac.sh:86-87]().

Sources: [setup-mac.sh:1-118]()

## Dependency Management and Entrypoints

TrendRadar leverages `uv` for high-performance dependency management. Core runtime libraries and entry points are declared within `pyproject.toml`:

| Package / Module | Version / Target | Role in Codebase |
|------------------|------------------|------------------|
| `requests` | 2.33.0 | HTTP client for news crawling [pyproject.toml:7-7]() |
| `fastmcp` | 2.12.5 | Model Context Protocol server framework [pyproject.toml:10-10]() |
| `litellm` | 1.82.6 | AI model abstraction layer for analysis [pyproject.toml:14-14]() |
| `feedparser` | 6.0.12 | RSS and Atom feed normalization [pyproject.toml:12-12]() |
| `PyYAML` | 6.0.3 | Configuration file parser (`config.yaml`) [pyproject.toml:9-9]() |
| `trendradar` script | `trendradar.__main__:main` | Main application entry point [pyproject.toml:20-20]() |
| `trendradar-mcp` script | `mcp_server.server:run_server` | MCP interactive analysis server [pyproject.toml:21-21]() |

Sources: [pyproject.toml:1-31](), [uv.lock:1-47]()

## MCP Server Setup and Deployment Modes

TrendRadar incorporates an MCP server layer to support interactive querying via AI clients (e.g., Cherry Studio, Claude Desktop). 

### HTTP Mode Launch Architecture

### Title: HTTP Mode Launch Flow - Code Entity Mapping
```mermaid
sequenceDiagram
    participant User as "User"
    participant Script as "start-http.sh / start-http.bat"
    participant Runtime as "uv runtime"
    participant ServerModule as "mcp_server.server:run_server"

    User->>Script: "Invoke start-http script"
    Script->>Script: "Verify .venv directory existence"
    Script->>Runtime: "uv run python -m mcp_server.server --transport http --host 0.0.0.0 --port 3333"
    Runtime->>ServerModule: "Execute run_server()"
    ServerModule->>ServerModule: "Bind HTTP listener to port 3333"
    ServerModule-->>User: "Server ready at http://localhost:3333/mcp"
```

Users can deploy the server in either **STDIO mode** (configured via direct `uv` invocation parameters inside AI client settings) or **HTTP mode** using the provided control scripts (`start-http.bat` or `start-http.sh`) [start-http.bat:23-23](), [start-http.sh:21-21](), [README-Cherry-Studio.md:135-154]().

Sources: [start-http.bat:1-25](), [start-http.sh:1-21](), [README-Cherry-Studio.md:1-154]()

## Project Structure Validation

Before initiating first use or executing runtime commands, verify that the working directory contains the structural layout expected by the codebase:

| Path / Directory | Component Type | Source Reference |
|------------------|----------------|------------------|
| `config/config.yaml` | Application configuration | [setup-windows.bat:139-150]() |
| `trendradar/` | Core business logic and crawling modules | [pyproject.toml:31-31]() |
| `mcp_server/` | MCP tools and `DateParser` helpers | [pyproject.toml:31-31](), [mcp_server/utils/date_parser.py:14-15]() |
| `.venv/` | Isolated Python runtime environment | [setup-mac.sh:65-66]() |
| `output/` | Local storage directory for generated SQLite data and reports | [README-Cherry-Studio.md:27-27]() |

Sources: [pyproject.toml:30-31](), [setup-windows.bat:139-151](), [README-Cherry-Studio.md:23-28](), [mcp_server/utils/date_parser.py:1-15]()

---

# Page: Main Configuration (config.yaml)

# Main Configuration (config.yaml)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.en.yaml](config/config.en.yaml)
- [config/config.yaml](config/config.yaml)
- [tests/test_ai_extra_params.py](tests/test_ai_extra_params.py)
- [trendradar/ai/client.py](trendradar/ai/client.py)
- [trendradar/core/config.py](trendradar/core/config.py)

</details>



This page provides a comprehensive technical guide to the primary configuration file `config.yaml`. This file serves as the central orchestration point for TrendRadar, defining data sources, reporting logic, AI integration parameters, and notification channels.

## Configuration Loading Architecture

The configuration is managed by the `trendradar.core.loader` module, which implements a hierarchical loading strategy. It merges values from `config.yaml` with environment variable overrides to support both local development and containerized deployments (Docker/GitHub Actions).

```mermaid
flowchart TD
    subgraph "Config Input Space"
        YAML["config/config.yaml"]
        ENV["Environment Variables"]
        Timeline["config/timeline.yaml"]
    end

    subgraph "Code Entity Space: trendradar.core.loader"
        Loader["loader.py"]
        AppLoad["_load_app_config()"]
        CrawlerLoad["_load_crawler_config()"]
        ReportLoad["_load_report_config()"]
        ScheduleLoad["_load_schedule_config()"]
    end

    YAML --> Loader
    ENV --> Loader
    Timeline --> ScheduleLoad
    
    Loader --> AppLoad
    Loader --> CrawlerLoad
    Loader --> ReportLoad
    Loader --> ScheduleLoad

    AppLoad --> AppCtx["AppContext (Singleton)"]
    CrawlerLoad --> AppCtx
    ReportLoad --> AppCtx
    ScheduleLoad --> AppCtx
```
Sources: [trendradar/core/loader.py:8-126](), [config/config.yaml:1-20]()

## 1. Basic Application Settings (`app`)

Defines the fundamental environment for the application, specifically time handling and update notifications.

| Key | Type | Default | Description |
|:---|:---|:---|:---|
| `timezone` | String | `Asia/Shanghai` | Affects all display times, scheduling logic, and database timestamps. |
| `show_version_update` | Boolean | `true` | Whether to check and display update prompts for the core system. |

Sources: [config/config.yaml:13-21](), [trendradar/core/loader.py:42-52]()

## 2. Platform & RSS Data Sources

TrendRadar distinguishes between **Platforms** (hot-list aggregation) and **RSS Feeds** (stream-based subscriptions).

### 2.1 Hot-list Platforms (`platforms`)
Platforms fetch data via a `newsnow` compatible API [config/config.yaml:50-54](). Each source can be validated using `expected_domain` to prevent link hijacking [config/config.yaml:58-62]().

| Source ID | Name | Expected Domain |
|:---|:---|:---|
| `toutiao` | 今日头条 | `toutiao.com` |
| `baidu` | 百度热搜 | `baidu.com` |
| `wallstreetcn-hot` | 华尔街见闻 | `wallstreetcn.com` |
| `weibo` | 微博 | `weibo.com` |
| `zhihu` | 知乎 | `zhihu.com` |

Sources: [config/config.yaml:64-102](), [trendradar/core/loader.py:55-66]()

### 2.2 RSS Subscriptions (`rss`)
RSS items are processed with a `freshness_filter` to avoid redundant notifications for older articles [config/config.yaml:117-124]().

- **Global Freshness**: `max_age_days` sets the retention window [config/config.yaml:121]().
- **Per-Feed Override**: Individual feeds can define their own `max_age_days` or be disabled entirely [config/config.yaml:125-138]().

Sources: [config/config.yaml:113-151](), [trendradar/core/loader.py:176-206]()

## 3. Reporting and Filtering Logic

### 3.1 Report Modes (`report`)
The `mode` determines how data is aggregated before being sent to the notification engine [config/config.yaml:155-160]().

- `daily`: Aggregates all matching news from the current calendar day [config/config.yaml:157]().
- `current`: Only includes news currently present on the platform's hot-list [config/config.yaml:158]().
- `incremental`: Only includes news that has appeared since the last successful run [config/config.yaml:159]().

### 3.2 Filtering Strategy (`filter`)
Users can choose between deterministic keyword matching or semantic AI classification [config/config.yaml:177-183]().

```mermaid
graph LR
    subgraph "Filtering Engine"
        Method{"filter.method"}
        KW["Keyword Matcher"]
        AI["AI Classifier"]
    end

    subgraph "Data Sources"
        KW_File["frequency_words.txt"]
        AI_File["ai_interests.txt"]
    end

    Method -- "keyword" --> KW
    Method -- "ai" --> AI
    KW_File -.-> KW
    AI_File -.-> AI
    
    KW --> Result["Filtered News Items"]
    AI --> Result
```
Sources: [config/config.yaml:155-188](), [trendradar/core/loader.py:69-83]()

## 4. Notification System (`notification`)

TrendRadar supports multi-channel, multi-account notifications. The configuration allows for semicolon-separated values to support multiple recipients per channel using `parse_multi_account_config` [trendradar/core/config.py:11-37]().

### Supported Channels & Keys
| Channel | Primary Key | Secondary Key |
|:---|:---|:---|
| **ServerChan** | `sct_key` | - |
| **PushDeer** | `pushdeer_key` | - |
| **Bark** | `bark_url` | - |
| **Telegram** | `tg_token` | `tg_chat_id` |
| **DingTalk** | `dingtalk_token` | `dingtalk_secret` |
| **Feishu** | `feishu_url` | `feishu_secret` |
| **Slack** | `slack_url` | - |
| **Email** | `smtp_user` | `smtp_pass`, `receiver_email` |

### Multi-Account Implementation
The `parse_multi_account_config` function splits configuration strings [trendradar/core/config.py:11-37](). If multiple accounts are used, TrendRadar validates that paired keys (like `tg_token` and `tg_chat_id`) have matching counts using `validate_paired_configs` [trendradar/core/config.py:40-92](), and limits excess accounts via `limit_accounts` [trendradar/core/config.py:97-125]().

Sources: [config/config.yaml:228-350](), [trendradar/core/config.py:1-152](), [trendradar/core/loader.py:86-104]()

## 5. Advanced & AI Configuration

### 5.1 AI Provider & LiteLLM Integration (`ai`)
TrendRadar uses LiteLLM via `AIClient` to interface with over 100 AI providers [trendradar/ai/client.py:5-16]().
- **Model & Authentication**: Configured via `MODEL` and `API_KEY` (or `AI_API_KEY` environment variable) [trendradar/ai/client.py:35-36]().
- **Supplemental Parameters**: `EXTRA_PARAMS` in `config.yaml` allows passing custom headers, `top_p`, `presence_penalty`, or `stop` sequences directly to LiteLLM without overriding core parameters [trendradar/ai/client.py:44-51](), [tests/test_ai_extra_params.py:65-74]().
- **Batching**: Managed by `ai_filter.batch_size` and `ai_filter.batch_interval` to optimize token usage and avoid rate limits [config/config.yaml:192-194]().

### 5.2 Unified Scheduling (`schedule`)
When `schedule.enabled` is `true`, the application ignores the static `report.mode` and instead uses the `preset` defined in `timeline.yaml` to determine behavior based on the current time [config/config.yaml:42-45]().

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        ConfigYaml["config.yaml (app, schedule, ai)"]
        TimelineYaml["timeline.yaml (time periods)"]
    end

    subgraph "Code Entity Space: trendradar.core.loader & trendradar.ai.client"
        LoaderMod["loader.py: _load_schedule_config()"]
        ClientMod["client.py: AIClient.__init__()"]
    end

    ConfigYaml --> LoaderMod
    ConfigYaml --> ClientMod
    TimelineYaml --> LoaderMod
```
Sources: [config/config.yaml:13-46](), [trendradar/ai/client.py:18-51](), [trendradar/core/loader.py:8-126]()

---

# Page: Keyword Configuration (frequency_words.txt)

# Keyword Configuration (frequency_words.txt)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/frequency_words.en.txt](config/frequency_words.en.txt)
- [config/frequency_words.txt](config/frequency_words.txt)
- [config/timeline.en.yaml](config/timeline.en.yaml)
- [docs/assets/i18n.js](docs/assets/i18n.js)
- [tests/test_frequency.py](tests/test_frequency.py)
- [trendradar/core/frequency.py](trendradar/core/frequency.py)

</details>



The `frequency_words.txt` file defines keyword-based filtering rules implemented in `trendradar/core/frequency.py` [trendradar/core/frequency.py:1-14]() that control which news items appear in TrendRadar reports and notifications. This file is the core content filter transforming raw multi-platform feeds into personalized digests.

For scheduling details, see [Scheduling Configuration (timeline.yaml)](). For reporting mechanics, see [Report Generation and Modes]().

---

## File Structure and Parsing Architecture

The configuration file is divided into two primary sections, parsed by `load_frequency_words()` [trendradar/core/frequency.py:96-144]():

**Diagram: Natural Language Space to Code Entity Space (Parser & Section Mapping)**
```mermaid
graph TB
    subgraph "Natural Language Space"
        Config["frequency_words.txt"]
        GFSection["[GLOBAL_FILTER] Section"]
        WGSection["[WORD_GROUPS] Section"]
    end

    subgraph "Code Entity Space"
        Loader["load_frequency_words()"]
        ParseWord["_parse_word()"]
        GlobalVars["global_filters: List[Dict]"]
        ProcessedGroups["processed_groups: List[Dict]"]
    end

    Config -->|Loaded via open()| Loader
    GFSection -->|Parsed into| GlobalVars
    WGSection -->|Parsed into| ProcessedGroups
    Loader --> ParseWord
```
Sources: [config/frequency_words.txt:1-30](), [trendradar/core/frequency.py:96-144]()

### Section Definitions

| Section | Purpose | Behavior | Default |
|---------|---------|----------|---------|
| `[GLOBAL_FILTER]` | Exclude unwanted content globally | News matching ANY word is discarded across all groups | Optional |
| `[WORD_GROUPS]` | Include desired content groups | News matching ANY word group is included | Default section if no marker present |

**Parser State Machine:**
```mermaid
stateDiagram-v2
    [*] --> WORD_GROUPS: "load_frequency_words()"
    
    WORD_GROUPS --> GLOBAL_FILTER: "Encounter [GLOBAL_FILTER]"
    GLOBAL_FILTER --> WORD_GROUPS: "Encounter [WORD_GROUPS]"
    WORD_GROUPS --> WORD_GROUPS: "Process group via _parse_word()"
    GLOBAL_FILTER --> GLOBAL_FILTER: "Process filter via _parse_word()"
```
Sources: [trendradar/core/frequency.py:140-166]()

---

## Basic Syntax and Single Keyword Matching

The simplest configuration entry is a plain string per line:
```
华为
```
This matches any news title containing "华为" via `_word_matches()` [trendradar/core/frequency.py:73-83]():
```python
return word_config["word"].lower() in title_lower
```
Sources: [trendradar/core/frequency.py:73-94](), [config/frequency_words.txt:65-70]()

---

## Advanced Syntax Features and Matching Logic

Keywords support modifiers (`+`, `!`, `@`), regex patterns (`/.../`), and aliases (`=>`).

**Diagram: Natural Language Space to Code Entity Space (Rule Modifiers & Data Structures)**
```mermaid
graph TB
    subgraph "Natural Language Space"
        Rule1["+苹果 (Required Word)"]
        Rule2["!水果 (Filter Word)"]
        Rule3["@5 (Display Limit)"]
        Rule4["/pattern/ => Alias (Regex & Display Name)"]
    end

    subgraph "Code Entity Space"
        ReqList["group_required_words: List[Dict]"]
        FilterList["filter_words: List[Dict]"]
        MaxCount["group_max_count: int"]
        ParsedDict["_parse_word() -> Dict[is_regex, pattern, display_name]"]
    end

    Rule1 -->|Appended to| ReqList
    Rule2 -->|Appended to| FilterList
    Rule3 -->|Assigned to| MaxCount
    Rule4 -->|Processed by| ParsedDict
```
Sources: [trendradar/core/frequency.py:186-210](), [config/frequency_words.txt:46-54]()

### Required Words (`+` prefix)
Requires multiple keywords to be simultaneously present using `group_required_words` [trendradar/core/frequency.py:185-206](). All must evaluate to `True` via `_word_matches()` [trendradar/core/frequency.py:73-83]().
Sources: [trendradar/core/frequency.py:203-206]()

### Filter Words (`!` prefix)
Excludes specific patterns within a word group, populating `filter_words` [trendradar/core/frequency.py:198-202]().
Sources: [trendradar/core/frequency.py:198-202]()

### Regular Expressions (`/pattern/`)
Compiled via `re.compile(pattern_str, re.IGNORECASE)` inside `_parse_word()` [trendradar/core/frequency.py:53-53](). Invalid regex strings fall back gracefully with a warning [trendradar/core/frequency.py:61-63]().
Sources: [trendradar/core/frequency.py:45-70]()

### Display Names (`=> alias`) and Group Aliases (`[GroupName]`)
Parsed via `_parse_word()` [trendradar/core/frequency.py:32-43]() by splitting on `=>`. Group aliases are assigned to `group_alias` [trendradar/core/frequency.py:175-183]() and override line-level aliases during final report formatting [trendradar/core/frequency.py:219-228]().
Sources: [trendradar/core/frequency.py:32-43](), [trendradar/core/frequency.py:175-183]()

---

## Keyword Matching Algorithm

The multi-stage evaluation pipeline is orchestrated by `matches_word_groups()` [trendradar/core/frequency.py:243-306]().

**Execution Flow Diagram**
```mermaid
graph TB
    Start["matches_word_groups(title)"]
    
    Start --> Validate{"isinstance(title, str)<br/>and title.strip()?"}
    Validate -->|No| ReturnFalse1["return False"]
    Validate -->|Yes| GlobalCheck{"_word_matches() on<br/>global_filters?"}
    
    GlobalCheck -->|Yes| ReturnFalse2["return False"]
    GlobalCheck -->|No| FilterCheck{"_word_matches() on<br/>filter_words?"}
    
    FilterCheck -->|Yes| ReturnFalse3["return False"]
    FilterCheck -->|No| GroupLoop["Iterate word_groups"]
    
    GroupLoop --> RequiredCheck{"all(group_required_words)<br/>match?"}
    RequiredCheck -->|No| NextGroup["Continue loop"]
    RequiredCheck -->|Yes| NormalCheck{"any(group_normal_words)<br/>match?"}
    
    NormalCheck -->|No| NextGroup
    NormalCheck -->|Yes| ReturnTrue["return True"]
    
    NextGroup --> MoreGroups{"More groups?"}
    MoreGroups -->|Yes| GroupLoop
    MoreGroups -->|No| ReturnFalse4["return False"]
```
Sources: [trendradar/core/frequency.py:243-306]()

---

## Configuration Validation and Environment Override

- **Environment Override:** The configuration file path is read from the `FREQUENCY_WORDS_PATH` environment variable [trendradar/core/frequency.py:123-125](). Short filenames fallback to `config/custom/keyword/` [trendradar/core/frequency.py:129-134]().
- **Validation:** Type checking guarantees titles are strings [trendradar/core/frequency.py:262-265](), and regex compilation exceptions are caught to maintain stability [trendradar/core/frequency.py:61-63]().

Sources: [trendradar/core/frequency.py:52-65](), [trendradar/core/frequency.py:122-134](), [trendradar/core/frequency.py:262-265]()

---

## Visual Configuration Editor

A web-based visual configuration editor is hosted at `https://sansan0.github.io/TrendRadar/` [config/frequency_words.txt:6]() to construct and validate `frequency_words.txt` payloads.

Sources: [config/frequency_words.txt:6]()

---

# Page: Scheduling Configuration (timeline.yaml)

# Scheduling Configuration (timeline.yaml)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/timeline.yaml](config/timeline.yaml)
- [trendradar/core/scheduler.py](trendradar/core/scheduler.py)

</details>



## Purpose and Scope

This page explains the unified scheduling system, which controls **when** TrendRadar performs each operation: data collection, AI analysis, and notification pushing. The scheduling system is configured through `config/timeline.yaml` and referenced in `config.yaml`.

The system uses a **periods + day_plans + week_map** model to provide granular control over execution behavior based on the time of day and day of the week.

**What this page covers:**
- Preset templates and time period definitions.
- Day plan assignments and behavior configuration.
- Execution flow and once-per-period tracking.
- Integration with storage backends for persistent state management.

Sources: [trendradar/core/scheduler.py:1-7](), [config/timeline.yaml:1-12]()

---

## Configuration File Structure

The scheduling system uses two configuration files that work together:

### config.yaml: Schedule Section
The `schedule` block in `config.yaml` determines if the scheduler is active and which template it uses.

```yaml
schedule:
  enabled: true                      # Master switch for scheduling system
  preset: "morning_evening"          # Which preset template to use (e.g., "always_on", "custom")
```

When `enabled: false`, the system returns a default `ResolvedSchedule` with all functions enabled and `report_mode` falling back to the global `report.mode` setting [trendradar/core/scheduler.py:109-122]().

Sources: [trendradar/core/scheduler.py:109-122]()

### timeline.yaml: Complete Time Schedule
The `config/timeline.yaml` file defines the internal logic of the presets. It is composed of three main parts:
1.  **Presets**: Named templates (e.g., `morning_evening`, `always_on`, `office_hours`) [config/timeline.yaml:107-227]().
2.  **Day Plans**: Collections of time periods assigned to specific types of days (e.g., `all_day`) [config/timeline.yaml:139-198]().
3.  **Periods**: Specific time windows defining behavior [config/timeline.yaml:180-194]().

Sources: [config/timeline.yaml:107-198]()

---

## Core Scheduling Logic

The `Scheduler` class [trendradar/core/scheduler.py:35]() resolves the current time into a `ResolvedSchedule` object [trendradar/core/scheduler.py:18-33]().

### The Resolution Process

1.  **Load Preset**: The scheduler loads the template specified in `config.yaml` from `timeline.yaml` [trendradar/core/scheduler.py:77-100]().
2.  **Determine Day Plan**: It looks up the current day of the week (1-7) in the `week_map` to find the active `day_plan` [trendradar/core/scheduler.py:128-135]().
3.  **Find Active Period**: It iterates through the periods listed in the `day_plan` to find the first one that contains the current time [trendradar/core/scheduler.py:138]().
4.  **Merge Configuration**: If a period is found, its settings are merged with the preset's `default` configuration [trendradar/core/scheduler.py:141]().

### Natural Language to Code Entity Space

The following diagram maps the concepts found in the YAML configuration to the internal Python classes and resolution logic.

**Timeline Resolution Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        YAML_Preset["preset: 'morning_evening'"]
        YAML_WeekMap["week_map: {1: 'all_day'}"]
        YAML_DayPlan["day_plans: {all_day: {periods: [...]}}"]
        YAML_Period["periods: {evening_summary: {start: '20:00', ...}}"]
    end

    subgraph "CodeEntitySpace"
        Class_Scheduler["class Scheduler"]
        Func_Resolve["Scheduler.resolve()"]
        Func_FindActive["Scheduler._find_active_period()"]
        Data_Resolved["class ResolvedSchedule"]
    end

    YAML_Preset --> Class_Scheduler
    YAML_WeekMap --> Func_Resolve
    YAML_DayPlan --> Func_Resolve
    YAML_Period --> Func_FindActive
    Func_Resolve --> Data_Resolved
    Func_FindActive --> Data_Resolved
```
Sources: [trendradar/core/scheduler.py:35-188](), [config/timeline.yaml:107-198]()

---

## Period Configuration Fields

Each time period and the `default` section can configure the following behaviors:

| Field | Type | Description |
| :--- | :--- | :--- |
| `collect` | bool | Whether to crawl platforms and RSS feeds [trendradar/core/scheduler.py:164]() |
| `analyze` | bool | Whether to trigger AI analysis [trendradar/core/scheduler.py:165]() |
| `push` | bool | Whether to send notifications [trendradar/core/scheduler.py:166]() |
| `report_mode` | str | `daily`, `current`, or `incremental` [trendradar/core/scheduler.py:167]() |
| `ai_mode` | str | `daily` (full day) or `current` (latest items) [trendradar/core/scheduler.py:168]() |
| `once.analyze` | bool | If true, AI analysis runs only once per period [trendradar/core/scheduler.py:169]() |
| `once.push` | bool | If true, notifications are sent only once per period [trendradar/core/scheduler.py:170]() |
| `frequency_file` | str | Optional: Override the default keyword frequency file [trendradar/core/scheduler.py:171]() |
| `filter_method` | str | Optional: Override filtering method (`keyword` or `ai`) [trendradar/core/scheduler.py:172]() |

Sources: [trendradar/core/scheduler.py:156-174](), [config/timeline.yaml:124-133]()

---

## Once-Per-Period Execution Tracking

To prevent redundant AI costs or notification spam, the scheduler supports "once" execution flags. This is implemented by checking a persistence layer before execution.

### Execution Flow for "Once" Flags

```mermaid
sequenceDiagram
    participant App as AppContext
    participant Sched as Scheduler
    participant Store as StorageBackend
    
    App->>Sched: resolve()
    Sched-->>App: ResolvedSchedule (once_push=True)
    
    App->>Sched: already_executed(period_key, "push", date)
    Sched->>Store: has_period_executed(date, period_key, "push")
    Store-->>Sched: False (Not yet executed)
    Sched-->>App: False
    
    App->>App: execute_push()
    
    App->>Sched: record_execution(period_key, "push", date)
    Sched->>Store: record_period_execution(date, period_key, "push")
    Note over Store: Updates SQLite period_executions table
```

**Database Schema**: The tracking uses the `period_executions` table in the SQLite database, which stores `date`, `period_key`, and `action` [trendradar/storage/sqlite_mixin.py:113-120]().

Sources: [trendradar/core/scheduler.py:255-280](), [trendradar/storage/sqlite_mixin.py:113-120]()

---

## Preset Templates Overview

TrendRadar provides several built-in presets in `timeline.yaml` to handle common scheduling needs [config/timeline.yaml:107-227]().

### 1. always_on
*   **Purpose**: Real-time monitoring [config/timeline.yaml:110-114]().
*   **Behavior**: Collects and pushes all day using `incremental` mode. No AI analysis by default [config/timeline.yaml:124-133]().
*   **Periods**: None (uses `default` for the whole day) [config/timeline.yaml:138]().

### 2. morning_evening (Recommended)
*   **Purpose**: General daily use [config/timeline.yaml:153-156]().
*   **Behavior**: Incremental pushes during the day. A special `evening_summary` period (20:00-22:00) triggers a full `daily` report with AI analysis [config/timeline.yaml:180-194]().
*   **Once Control**: AI and Push are restricted to once within the evening window [config/timeline.yaml:191-193]().

### 3. office_hours
*   **Purpose**: Business day focus [config/timeline.yaml:213-215]().
*   **Behavior**: Three specific periods: `morning_briefing`, `noon_hotspots`, and `evening_summary`. Silent outside these hours [config/timeline.yaml:223-228]().

Sources: [config/timeline.yaml:107-228]()

---

## Overlap Policy

If the current time matches multiple defined periods, the scheduler applies a conflict resolution policy defined in `timeline.yaml` under `overlap.policy` [trendradar/core/scheduler.py:216]():

*   **error_on_overlap**: Raises a `ValueError` (Default).
*   **last_wins**: Uses the period defined last in the `day_plan`.
*   **first_wins**: Uses the period defined first in the `day_plan`.

Sources: [trendradar/core/scheduler.py:215-227]()

---

## Visual Configuration Editor

Users are encouraged to use the Visual Configuration Editor to generate `timeline.yaml`. The editor provides a GUI for:
*   Visualizing the 24-hour timeline across the week.
*   Toggling behavior switches (`collect`/`analyze`/`push`) via checkboxes.
*   Adjusting start/end times via sliders.
*   Mapping `day_plans` to `week_map` via a grid.

Sources: [config/timeline.yaml:15]()

---

# Page: Visual Configuration Editor

# Visual Configuration Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_image/editor.png](_image/editor.png)
- [docs/assets/script.js](docs/assets/script.js)
- [docs/assets/style.css](docs/assets/style.css)
- [docs/index.html](docs/index.html)
- [trendradar/core/cdn.py](trendradar/core/cdn.py)

</details>



The Visual Configuration Editor is a web-based client-side tool designed to edit TrendRadar's core configuration files (`config.yaml`, `frequency_words.txt`, and `timeline.yaml`) through an interactive graphical interface. It provides real-time bidirectional synchronization between raw text/YAML and structured visual controls while preserving all file comments and formatting.

For details on the underlying configuration file structures, refer to [Main Configuration (config.yaml)](./2.2), [Keyword Configuration (frequency_words.txt)](./2.3), and [Scheduling Configuration (timeline.yaml)](./2.4).

---

## Access and Deployment

The editor is hosted as a pure static site on GitHub Pages (`https://sansan0.github.io/TrendRadar/`). Because it operates entirely client-side, no configuration data or credentials are ever transmitted to any remote server; all state is persisted locally in the browser's `localStorage`.

| Aspect | Technical Details | Code / File Reference |
|--------|------------------|----------------------|
| **Deployment Mode** | Static HTML/CSS/JS (GitHub Pages) | `[docs/index.html:1-17]()` |
| **Data Persistence** | `localStorage` keys for configs and timestamps | `[docs/assets/script.js:116-122]()` |
| **Dependencies** | Tailwind CSS, FontAwesome, js-yaml (4.1.0), SortableJS (1.15.0) | `[docs/index.html:8-14]()` |
| **Privacy Guarantee** | Client-side execution, zero server telemetry | `[docs/index.html:29-32]()` |

Sources: `[docs/index.html:7-17]`, `[docs/index.html:29-32]`, `[docs/assets/script.js:116-122]()`

---

## User Interface Architecture

The editor interface utilizes a side-by-side layout: the left side contains the source code editors with custom syntax highlighting, and the right side renders interactive module configuration cards or specialized editors.

```mermaid
graph TB
    subgraph "Remote Source Layer"
        Base["GITHUB_RAW_BASE"] --> Path["remoteConfigPath(type)"]
        Path --> Fallback["fetchWithFallback(url)"]
    end
    
    subgraph "Execution Flow"
        Fallback -->|Response Text| Parse["js-yaml Parser"]
        Parse --> Render["renderControls() / UI Mapping"]
        Render --> Bind["DOM Event Listeners"]
    end

    style Base fill:#fff,stroke:#333,stroke-width:1px
    style Fallback fill:#fff,stroke:#333,stroke-width:1px
    style Parse fill:#fff,stroke:#333,stroke-width:1px
```
**Diagram: Remote Loading & CDN Fallback Code Architecture**

The diagram above bridges the natural language concept of "loading official configuration templates" to the exact functions (`remoteConfigPath()`, `fetchWithFallback()`, `GITHUB_RAW_BASE`) implemented in the codebase.

Sources: `[docs/assets/script.js:124-190]`, `[trendradar/core/cdn.py:18-91]()`

---

## Tab System and File Management

The editor manages three distinct configuration documents via a unified tab navigation system. Each tab maintains its own underlying text buffer, save timestamp, and storage key.

| Tab Name | Target File | Textarea DOM ID | Backdrop DOM ID | Storage Key Variable |
|----------|-------------|-----------------|-----------------|----------------------|
| **Config** | `config.yaml` | `yaml-editor` | `yaml-backdrop` | `STORAGE_KEY_CONFIG` (`trendradar_config_yaml`) |
| **Frequency** | `frequency_words.txt` | `frequency-editor` | `frequency-backdrop` | `STORAGE_KEY_FREQUENCY` (`trendradar_frequency_txt`) |
| **Timeline** | `timeline.yaml` | `timeline-editor` | `timeline-backdrop` | `STORAGE_KEY_TIMELINE` (`trendradar_timeline_yaml`) |

Switching between tabs via `switchTab()` toggles the active CSS classes and updates the visibility of the corresponding save-time indicators (`save-time-config`, `save-time-frequency`, `save-time-timeline`).

Sources: `[docs/index.html:56-101]`, `[docs/assets/script.js:116-122]()`

---

## Editor Features and Syntax Highlighting

### Dual-Layer Highlighting Architecture

To keep the text inputs fully editable while rendering colored YAML comments, the editor implements a dual-layer synchronized architecture. A transparent `textarea` layer sits directly on top of a rendered HTML backdrop layer.

```mermaid
graph TB
    subgraph "DOM Layer Stack"
        Wrap["highlight-editor-wrap"]
        Backdrop["highlight-backdrop (z-index: 1)"]
        Textarea["highlight-textarea (z-index: 2)"]
    end
    
    subgraph "Functions"
        Input["User types in yaml-editor"] --> TA["updateBackdrop('yaml-editor', 'yaml-backdrop')"]
        TA --> Highlight["applyHighlight(text)"]
        Highlight --> Render["Injects <span class=\"syntax-comment\">"]
        Textarea -->|Scroll Event| Scroll["syncScroll('yaml-editor', 'yaml-backdrop')"]
        Scroll --> Backdrop
    end

    style Wrap fill:#fff,stroke:#333,stroke-width:1px
    style Backdrop fill:#fff,stroke:#333,stroke-width:1px
    style Textarea fill:#fff,stroke:#333,stroke-width:1px
```
**Diagram: Dual-Layer Highlighting and Synchronization Flow**

This diagram illustrates how user input inside `yaml-editor` triggers `updateBackdrop()` and `applyHighlight()`, ensuring that `#` comments are styled with the `.syntax-comment` class while scrolling is mirrored perfectly via `syncScroll()`.

Sources: `[docs/assets/script.js:16-44]`, `[docs/assets/style.css:38-92]()`

### Remote Loading and CDN Fallback

Users can load the latest official templates from the repository via the top-level loader button. The frontend implements a robust multi-source fallback mechanism mirroring the Python backend (`cdn.py`), iterating through GitHub raw endpoints and multiple jsDelivr CDN mirrors.

| Source Priority | Endpoint URL / Pattern |
|-----------------|------------------------|
| **Primary** | `https://raw.githubusercontent.com/sansan0/TrendRadar/refs/heads/master/` |
| **Fallback 1** | `https://fastly.jsdelivr.net/gh/sansan0/TrendRadar@master/` |
| **Fallback 2** | `https://cdn.jsdelivr.net/gh/sansan0/TrendRadar@master/` |
| **Fallback 3** | `https://gcore.jsdelivr.net/gh/sansan0/TrendRadar@master/` |

Sources: `[docs/assets/script.js:124-190]`, `[trendradar/core/cdn.py:22-34]()`

---

## Configuration Module System

The `config.yaml` visual pane is generated dynamically using the `MODULE_DEFS` registry array. Each module definition maps a specific YAML section to a UI card container.

```javascript
const MODULE_DEFS = [
    { id: 1, nameKey: "mod.app", key: "app", editable: false },
    { id: 2, nameKey: "mod.platforms", key: "platforms", editable: true },
    { id: 3, nameKey: "mod.rss", key: "rss", editable: true },
    { id: 4, nameKey: "mod.report", key: "report", editable: true },
    { id: "4.5", nameKey: "mod.filter", key: "filter", editable: true },
    { id: "4.6", nameKey: "mod.ai_filter", key: "ai_filter", editable: true },
    { id: 5, nameKey: "mod.display", key: "display", editable: true },
    { id: 6, nameKey: "mod.notification", key: "notification", editable: true, partial: true },
    { id: 7, nameKey: "mod.storage", key: "storage", editable: false },
    { id: 8, nameKey: "mod.ai", key: "ai", editable: true },
    { id: 9, nameKey: "mod.ai_analysis", key: "ai_analysis", editable: true },
    { id: 10, nameKey: "mod.ai_translation", key: "ai_translation", editable: true },
    { id: 11, nameKey: "mod.advanced", key: "advanced", editable: false }
];
```

- **Editable Modules**: Render interactive inputs, toggles, and sortable lists (e.g., `platforms`, `rss`, `ai`).
- **Locked/Read-Only Modules**: Render as collapsed or locked cards (`app`, `storage`, `advanced`) with descriptive notices.

Sources: `[docs/assets/script.js:94-108]()`

---

## Bidirectional Synchronization

1. **YAML to UI Parsing**: When raw YAML text is modified or loaded, `js-yaml` parses the document structure. Form controls iterate over object keys (e.g., `ai.model`, `report.push_channels`) and populate input values.
2. **UI to YAML Mutation**: Changing a form input triggers targeted string replacement or AST-safe YAML reconstruction. The editor preserves existing comments by matching line structures and inline hashes.

Sources: `[docs/index.html:12]`, `[docs/assets/script.js:2-4]()`

---

## Specialized Editors: Frequency Words and Timeline

### Frequency Words Editor (`frequency_words.txt`)
- Parses section headers enclosed in square brackets (e.g., `[GLOBAL_FILTER]`, `[WORD_GROUPS]`).
- Renders keywords as interactive tag items (`.tag-item`) supporting regex patterns and alias definitions (`pattern => alias`).
- Provides insert zones (`.insert-zone`) between card groups for adding custom categories.

Sources: `[docs/assets/style.css:217-277]()`

### Timeline Schedule Editor (`timeline.yaml`)
- Visualizes scheduling plans across a 24-hour week-view grid.
- Allows configuring period blocks (`morning`, `noon`, `evening`) and execution flags (`collect`, `analyze`, `push`).

Sources: `[docs/assets/style.css:1-36]()`

---

# Page: First Run and Testing

# First Run and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trendradar/commands/__init__.py](trendradar/commands/__init__.py)
- [trendradar/commands/doctor.py](trendradar/commands/doctor.py)
- [trendradar/commands/status.py](trendradar/commands/status.py)
- [trendradar/commands/test_notification.py](trendradar/commands/test_notification.py)
- [trendradar/commands/version.py](trendradar/commands/version.py)

</details>



This page guides you through running TrendRadar for the first time, executing diagnostic and testing commands (`--doctor`, `--status`, `--test-notification`, `--version`), and verifying correct system operation across deployment modes.

For initial configuration setup, see [Main Configuration (config.yaml)](#2.2), [Keyword Configuration (frequency_words.txt)](#2.3), and [Scheduling Configuration (timeline.yaml)](#2.4). For deployment-specific execution setup, see [GitHub Actions Deployment](#6.1), [Docker Deployment](#6.2), or [Local Python Deployment](#6.3).

---

## Pre-Run Checklist

Before executing TrendRadar for the first time, verify that the required configuration files are present and properly structured:

| File | Location | Required | Purpose |
|------|----------|----------|---------|
| `config.yaml` | `config/config.yaml` | Yes | Main configuration: platforms, modes, notification webhooks |
| `frequency_words.txt` | `config/frequency_words.txt` | Yes* | Keyword filtering rules (*can be empty if using AI filtering) |
| `timeline.yaml` | `config/timeline.yaml` | No | Scheduling configuration (falls back to default schedule if missing) |

**Environment Health Check**: Before executing a full crawl or daemon loop, run the built-in diagnostic command to validate the environment [trendradar/commands/doctor.py:59-63]():
```bash
python -m trendradar --doctor
```
This inspects the Python version, checks file existence, validates configuration parsing, verifies AI connectivity, and tests output directory permissions [trendradar/commands/doctor.py:68-198]().

**Sources:** [trendradar/commands/doctor.py:59-198](), [trendradar/commands/__init__.py:8-11]()

---

## Diagnostics and Testing Subcommands (Code Entity Mapping)

TrendRadar features a modular CLI subcommand architecture located in `trendradar/commands/`. The following diagram bridges natural language diagnostic operations to their underlying Python functions and modules.

Title: "CLI Diagnostics Architecture and Code Entities"
```mermaid
graph TD
    CLI["python -m trendradar"] --> ParseArgs["__main__.py argument parser"]
    
    ParseArgs -->|"--doctor"| Doc["run_doctor()<br/>[trendradar/commands/doctor.py:59]"]
    ParseArgs -->|"--status"| Stat["handle_status_commands()<br/>[trendradar/commands/status.py:10]"]
    ParseArgs -->|"--test-notification"| Test["run_test_notification()<br/>[trendradar/commands/test_notification.py:65]"]
    ParseArgs -->|"--version"| Ver["check_all_versions()<br/>[trendradar/commands/version.py:54]"]
    
    Doc --> CheckEnv["_check_with_config()<br/>[trendradar/commands/doctor.py:128]"]
    Doc --> SaveDocReport["_save_report()<br/>[trendradar/commands/doctor.py:23]"]
    
    Stat --> InitCtxStat["AppContext(config)<br/>[trendradar/context.py]"]
    Stat --> ResolveSch["scheduler.resolve()<br/>[trendradar/commands/status.py:20]"]
    
    Test --> BuildRep["_build_test_report_data()<br/>[trendradar/commands/test_notification.py:11]"]
    Test --> BuildHTML["_create_test_html_file()<br/>[trendradar/commands/test_notification.py:43]"]
    Test --> Dispatch["NotificationDispatcher.dispatch_all()<br/>[trendradar/commands/test_notification.py:123]"]
    
    Ver --> FetchRemote["_fetch_remote_version()<br/>[trendradar/commands/version.py:34]"]
    Ver --> Compare["_compare_version()<br/>[trendradar/commands/version.py:22]"]
```
**Sources:** [trendradar/commands/__init__.py:1-18](), [trendradar/commands/doctor.py:59-125](), [trendradar/commands/status.py:10-60](), [trendradar/commands/test_notification.py:65-148](), [trendradar/commands/version.py:54-138]()

---

## Detailed Command Reference

### 1. Environment Health Check (`--doctor`)
The `run_doctor` function performs a comprehensive system check [trendradar/commands/doctor.py:59-125]():
- **Python Version**: Validates `sys.version_info >= (3, 10)` [trendradar/commands/doctor.py:69-74]().
- **Required Files**: Checks for `config.yaml` and `frequency_words.txt` [trendradar/commands/doctor.py:80-93]().
- **Configuration Loading**: Invokes `load_config(config_path)` [trendradar/commands/doctor.py:102]().
- **Scheduler Validation**: Instantiates `AppContext` and resolves timeline rules [trendradar/commands/doctor.py:130-136]().
- **AI Configuration**: Validates AI client settings via `AIClient.validate_config()` [trendradar/commands/doctor.py:146-156]().
- **Storage Backend**: Checks remote S3 or local SQLite parameters [trendradar/commands/doctor.py:161-184]().
- **Report Generation**: Writes a JSON diagnostic report to `output/meta/doctor_report.json` [trendradar/commands/doctor.py:23-57]().

**Sources:** [trendradar/commands/doctor.py:16-198]()

### 2. Notification Connectivity Test (`--test-notification`)
The `run_test_notification` function verifies multi-channel notification reachability without waiting for a scheduled trigger [trendradar/commands/test_notification.py:65-148]():
- Validates that at least one notification channel (Feishu, Telegram, Email, Slack, etc.) is configured [trendradar/commands/test_notification.py:72-87]().
- Constructs synthetic test report data using `_build_test_report_data()` [trendradar/commands/test_notification.py:11-41]().
- Generates a temporary HTML test file via `_create_test_html_file()` [trendradar/commands/test_notification.py:43-62]().
- Dispatches the test notification payload via `NotificationDispatcher.dispatch_all()` [trendradar/commands/test_notification.py:123-130]().

Below is the internal data flow for the notification test pipeline:

Title: "Notification Test Dispatch Pipeline"
```mermaid
graph TD
    Start["run_test_notification(config)<br/>[trendradar/commands/test_notification.py:65]"] --> CheckChannels["Check webhook/token existence<br/>[trendradar/commands/test_notification.py:72]"]
    
    CheckChannels -->|Found| CloneCfg["Clone and override display regions<br/>HOTLIST=True, others=False<br/>[trendradar/commands/test_notification.py:89]"]
    CheckChannels -->|None| Fail["Print error and return False<br/>[trendradar/commands/test_notification.py:85]"]
    
    CloneCfg --> BuildData["_build_test_report_data(ctx)<br/>[trendradar/commands/test_notification.py:11]"]
    CloneCfg --> BuildHTML["_create_test_html_file(ctx)<br/>[trendradar/commands/test_notification.py:43]"]
    
    BuildData --> InitDispatcher["NotificationDispatcher(...)<br/>[trendradar/commands/test_notification.py:109]"]
    BuildHTML --> InitDispatcher
    
    InitDispatcher --> Dispatch["dispatcher.dispatch_all(...)<br/>[trendradar/commands/test_notification.py:123]"]
    Dispatch --> PrintResults["Print channel success/failure matrix<br/>[trendradar/commands/test_notification.py:137]"]
```
**Sources:** [trendradar/commands/test_notification.py:11-148]()

### 3. Schedule and Behavioral Status (`--status`)
The `handle_status_commands` function displays the active runtime state [trendradar/commands/status.py:10-60]():
- Resolves the current time, timezone, and date string via `AppContext` [trendradar/commands/status.py:22-26]().
- Inspects the active schedule (`day_plan`, `period_key`, `period_name`) [trendradar/commands/status.py:28-34]().
- Evaluates operational flags (`collect`, `analyze`, `push`, `report_mode`, `ai_mode`) [trendradar/commands/status.py:35-40]().
- Inspects once-per-day execution trackers to show whether AI analysis or notification pushes have already run today for the current period [trendradar/commands/status.py:42-53]().

**Sources:** [trendradar/commands/status.py:10-60]()

### 4. Version and Update Verification (`--version`)
The `check_all_versions` function compares the local installation against remote tags [trendradar/commands/version.py:54-138]():
- Fetches the remote program version from `VERSION_CHECK_URL` [trendradar/commands/version.py:65]().
- Inspects local configuration files (`config.yaml`, `timeline.yaml`, `frequency_words.txt`, etc.) for embedded version headers [trendradar/commands/version.py:93-131]().
- Reports whether an update is required [trendradar/commands/version.py:135-138]().

**Sources:** [trendradar/commands/version.py:54-138]()

---

## First Run Behavior by Deployment Mode

### GitHub Actions First Run
- **Trigger**: Automatic push or manual workflow dispatch [trendradar/commands/doctor.py:175]().
- **Storage**: Automatically detects `GITHUB_ACTIONS=true` and initializes `RemoteStorageBackend` if S3 parameters are provided [trendradar/commands/doctor.py:175-179]().

### Docker First Run
- **Startup**: `docker-compose up -d` executes `/entrypoint.sh`, which starts either cron mode via `supercronic` or a single-run job [trendradar/commands/doctor.py:181]().
- **Storage**: Defaults to `LocalStorageBackend` persisting data in mounted volumes under `output/` [trendradar/commands/doctor.py:181]().

### Local Python First Run
- **Command**: `python -m trendradar`
- **Initialization**: Loads configuration, initializes `AppContext`, configures local database storage, and performs the scheduled aggregation cycle [trendradar/commands/doctor.py:102]().

**Sources:** [trendradar/commands/doctor.py:102-184]()

---

## Troubleshooting First Run Issues

| Symptom | Diagnostic Command | Root Cause & Code Reference |
|---------|--------------------|----------------------------|
| **AI Analysis Fails** | `python -m trendradar --doctor` | AI model configuration or API key invalid [trendradar/commands/doctor.py:144-156]() |
| **No Notification Delivered** | `python -m trendradar --test-notification` | Missing webhook URL, invalid token, or network proxy issue [trendradar/commands/test_notification.py:72-87]() |
| **Unexpected Execution Skip** | `python -m trendradar --status` | Timeline period key mismatch or once-per-day lock already triggered [trendradar/commands/status.py:28-53]() |
| **Storage Write Error** | `python -m trendradar --doctor` | Insufficient permissions on `output/` directory [trendradar/commands/doctor.py:190-198]() |

**Sources:** [trendradar/commands/doctor.py:144-198](), [trendradar/commands/test_notification.py:65-87](), [trendradar/commands/status.py:28-53]()

---

# Page: Core Application Architecture

# Core Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trendradar/__init__.py](trendradar/__init__.py)
- [trendradar/__main__.py](trendradar/__main__.py)

</details>



## Purpose and Scope

This page provides a high-level overview of TrendRadar's internal architecture, explaining how core components interact to transform raw news data into filtered, analyzed, and distributed reports. It covers the application's execution flow, service orchestration patterns, and data transformation pipeline.

As a parent page, this section introduces key architectural pillars and links to detailed child pages for deep technical dives:
- Application lifecycle and dependency injection: [Application Context and Service Orchestration](#3.1)
- News and RSS fetching mechanisms: [Data Collection and Crawling](#3.2)
- Keyword matching and scoring algorithms: [Keyword Filtering and Scoring Engine](#3.3)
- Report mode logic (daily/current/incremental): [Report Generation and Modes](#3.4)
- SQLite schema and storage backend selection: [Storage Architecture](#3.5)
- Timeline-based execution control: [Scheduling and Execution Control](#3.6)

For deployment configurations, see [Deployment Options](#6). For notification setup, see [Notification System](#5).

**Sources:** [trendradar/__main__.py:30-65](), [trendradar/context.py:47-76]()

---

## Application Entry Points and Core Classes

TrendRadar's execution begins at one of two entry points, both leading to the same core orchestration logic:

| Entry Point | File | Purpose |
|-------------|------|---------|
| Module execution | [trendradar/__main__.py:1-7]() | Primary entry via `python -m trendradar` |
| Package export | [trendradar/context.py:47-76]() | `AppContext` for dependency management |

The main execution logic resides in the `NewsAnalyzer` class [trendradar/__main__.py:30-156](), which orchestrates the entire news aggregation pipeline. The `AppContext` class [trendradar/context.py:47-230]() serves as a service locator and dependency injection container, providing centralized access to all core services (storage, schedulers, notification dispatchers, AI analyzers).

**Sources:** [trendradar/__main__.py:30-65](), [trendradar/context.py:47-76]()

---

## Main Execution Flow

The following diagram illustrates the complete execution flow from program start to completion, showing actual method names and decision points:

```mermaid
flowchart TD
    Start["main()"] --> LoadConfig["load_config()"]
    LoadConfig --> CreateAnalyzer["NewsAnalyzer(config)"]
    
    CreateAnalyzer --> InitContext["AppContext(config)"]
    InitContext --> InitStorage["_init_storage_manager()"]
    InitStorage --> CreateFetcher["DataFetcher()"]
    
    CreateAnalyzer --> Run["NewsAnalyzer.run()"]
    
    Run --> CheckEnabled{"ctx.config['ENABLE_CRAWLER']"}
    CheckEnabled -->|false| SkipCrawl["Skip Crawl"]
    CheckEnabled -->|true| CrawlNews["_crawl_data()"]
    
    CrawlNews --> FetchPlatforms["DataFetcher.crawl_websites()"]
    FetchPlatforms --> SaveNews["storage_manager.save_news_data()"]
    
    SaveNews --> CheckRSS{"ctx.rss_enabled"}
    CheckRSS -->|true| CrawlRSS["_crawl_rss_data()"]
    CheckRSS -->|false| ExecuteStrategy
    
    CrawlRSS --> SaveRSS["storage_manager.save_rss_data()"]
    SaveRSS --> ExecuteStrategy["_execute_mode_strategy()"]
    
    ExecuteStrategy --> CreateScheduler["ctx.create_scheduler()"]
    CreateScheduler --> ResolveSchedule["scheduler.resolve()"]
    
    ResolveSchedule --> CheckCollect{"schedule.collect"}
    CheckCollect -->|false| SkipPipeline["Skip pipeline"]
    CheckCollect -->|true| RunPipeline["_run_analysis_pipeline()"]
    
    RunPipeline --> CountFreq["ctx.count_frequency()"]
    CountFreq --> ConvertDisplay{"display_mode == 'platform'"}
    ConvertDisplay -->|true| ConvertStats["convert_keyword_stats_to_platform_stats()"]
    ConvertDisplay -->|false| CheckAI
    ConvertStats --> CheckAI{"AI_ANALYSIS.ENABLED"}
    
    CheckAI -->|true| RunAI["_run_ai_analysis()"]
    CheckAI -->|false| GenHTML
    RunAI --> GenHTML["ctx.generate_html_report()"]
    
    GenHTML --> CheckNotif{"should_send_notification"}
    CheckNotif -->|true| SendNotif["_send_notification_if_needed()"]
    CheckNotif -->|false| Cleanup
    
    SendNotif --> CheckSchedulePush{"schedule.push"}
    CheckSchedulePush -->|true| DispatchAll["dispatcher.dispatch_all()"]
    
    DispatchAll --> Cleanup["ctx.cleanup()"]
    SkipPipeline --> Cleanup
    Cleanup --> End["End"]
```

**Key Decision Points:**

1. **ENABLE_CRAWLER**: Global kill switch for data collection [trendradar/__main__.py:128-135]().
2. **rss_enabled**: Whether RSS aggregation is configured [trendradar/context.py:113-115]().
3. **schedule.collect**: Scheduler control for data collection [trendradar/core/scheduler.py:23-48]().
4. **display_mode**: Switch between `keyword` and `platform` display formats [trendradar/context.py:123-125]().
5. **schedule.push**: Scheduler control for notifications [trendradar/core/scheduler.py:23-48]().

**Sources:** [trendradar/__main__.py:154-156](), [trendradar/context.py:183-209](), [trendradar/core/scheduler.py:14-49]()

---

## AppContext Service Orchestration Pattern

The `AppContext` class implements a service locator pattern, providing lazy initialization and centralized access to all subsystems:

```mermaid
graph TB
    subgraph "NewsAnalyzer"
        RunMethod["run()"]
        CtxField["self.ctx: AppContext"]
    end
    
    subgraph "AppContext (Service Locator)"
        Config["config: Dict"]
        GetStorage["get_storage_manager()"]
        CreateScheduler["create_scheduler()"]
        CreateDispatcher["create_notification_dispatcher()"]
        
        LoadFreqWords["load_frequency_words()"]
        CountFrequency["count_frequency()"]
        DetectNewTitles["detect_new_titles()"]
        GenerateHTML["generate_html_report()"]
    end
    
    subgraph "Managed Services"
        StorageMgr["StorageManager<br/>(Local or Remote)"]
        Scheduler["Scheduler<br/>(timeline resolution)"]
        Dispatcher["NotificationDispatcher<br/>(multi-channel)"]
        AITranslator["AITranslator<br/>(batch translation)"]
    end
    
    CtxField --> Config
    RunMethod --> GetStorage
    RunMethod --> CreateScheduler
    RunMethod --> CreateDispatcher
    
    GetStorage --> StorageMgr
    CreateScheduler --> Scheduler
    CreateDispatcher --> Dispatcher
```

For details on service lifecycle management and dependency injection, see [Application Context and Service Orchestration](#3.1).

**Sources:** [trendradar/context.py:47-79](), [trendradar/context.py:183-209]()

---

## Data Transformation Pipeline

News items flow through multiple transformation stages, each producing progressively refined data structures:

```mermaid
flowchart LR
    subgraph "Stage 1: Collection"
        RawAPI["Platform APIs"]
        CrawlResults["DataFetcher.crawl_websites()"]
    end
    
    subgraph "Stage 2: Normalization"
        NewsData["NewsData<br/>(Normalized container)"]
        NewsItem["NewsItem<br/>(Individual entry)"]
    end
    
    subgraph "Stage 3: Storage"
        SQLite["SQLite Tables:<br/>news_items<br/>rss_items<br/>rank_history"]
    end
    
    subgraph "Stage 4: Analysis"
        Stats["stats: List[Dict]<br/>(Keyword counts)"]
        NewTitles["new_titles: Dict<br/>(Latest additions)"]
    end
    
    subgraph "Stage 5: Output"
        HTML["HTML Report"]
        Notification["Notification Payloads"]
    end
    
    RawAPI --> CrawlResults
    CrawlResults -->|convert_crawl_results_to_news_data| NewsData
    NewsData -->|save_news_data| SQLite
    
    SQLite -->|read_today_titles| Stats
    SQLite -->|detect_new_titles| NewTitles
    
    Stats --> HTML
    Stats --> Notification
```

For specific fetching implementations, see [Data Collection and Crawling](#3.2).

**Sources:** [trendradar/storage/base.py:14-48](), [trendradar/storage/sqlite_mixin.py:119-151](), [trendradar/report/generator.py:14-139]()

---

## Mode Strategy Pattern

TrendRadar implements three report modes, each with distinct data selection and notification behavior:

| Mode | Data Source | Description |
|------|-------------|-------------|
| `incremental` | [trendradar/__main__.py:35-40]() | Only focuses on new news; no notification if no new items. |
| `current` | [trendradar/__main__.py:41-47]() | Current list matching news + new items section. |
| `daily` | [trendradar/__main__.py:48-53]() | All matching news from the entire day + new items section. |

For details on how report structures are rendered, see [Report Generation and Modes](#3.4).

**Sources:** [trendradar/__main__.py:34-53](), [trendradar/report/generator.py:31-66]()

---

## Storage Architecture

TrendRadar automatically manages SQLite databases for news and RSS data, using a Mixin to provide shared logic for both local and remote backends.

- **Schema Management**: Tables are initialized from `schema.sql` and `rss_schema.sql` [trendradar/storage/sqlite_mixin.py:57-103]().
- **Normalization**: URLs are normalized to prevent duplicates [trendradar/storage/sqlite_mixin.py:159-160]().
- **History Tracking**: Changes in titles and ranks are recorded over time [trendradar/storage/sqlite_mixin.py:179-193]().

For further details on backends and persistence strategies, see [Storage Architecture](#3.5).

**Sources:** [trendradar/storage/sqlite_mixin.py:18-103](), [trendradar/storage/sqlite_mixin.py:158-193]()

---

## Subsystem Overview

The core architecture is divided into six major subsystems, each documented in detail in dedicated child pages:

| Subsystem | Page | Primary Responsibilities |
|-----------|------|-------------------------|
| **Application Context** | [Application Context and Service Orchestration](#3.1) | Service lifecycle, dependency management [trendradar/context.py:47-76]() |
| **Data Collection** | [Data Collection and Crawling](#3.2) | News/RSS fetching, API integration [trendradar/__main__.py:78-81]() |
| **Filtering & Scoring** | [Keyword Filtering and Scoring Engine](#3.3) | Keyword matching, hotspot calculation [trendradar/core/__init__.py:21-26]() |
| **Report Generation** | [Report Generation and Modes](#3.4) | Mode logic, HTML rendering [trendradar/report/generator.py:142-182]() |
| **Storage Architecture** | [Storage Architecture](#3.5) | SQLite schema, persistence [trendradar/storage/sqlite_mixin.py:18-51]() |
| **Scheduling** | [Scheduling and Execution Control](#3.6) | Timeline resolution, execution control [trendradar/core/scheduler.py:14-21]() |

**Sources:** [trendradar/context.py:47-76](), [trendradar/report/generator.py:142-182](), [trendradar/storage/sqlite_mixin.py:18-51]()

---

# Page: Application Context and Service Orchestration

# Application Context and Service Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_server/__init__.py](mcp_server/__init__.py)
- [mcp_server/tools/system.py](mcp_server/tools/system.py)
- [trendradar/__main__.py](trendradar/__main__.py)
- [trendradar/context.py](trendradar/context.py)
- [trendradar/core/loader.py](trendradar/core/loader.py)
- [trendradar/report/generator.py](trendradar/report/generator.py)
- [trendradar/storage/sqlite_mixin.py](trendradar/storage/sqlite_mixin.py)
- [version_mcp](version_mcp)

</details>



## Purpose and Scope

This document describes the **AppContext** service provider system, which serves as the central dependency container and facade for all TrendRadar operations. The `AppContext` class, defined in [trendradar/context.py:47-537](), consolidates configuration access, service instantiation, and utility functions into a single cohesive interface, eliminating direct global state dependencies throughout the codebase.

For information about storage backend selection and data persistence, see [Storage Architecture](#3.5). For details on how the application initializes and runs, see [Data Collection and Crawling](#3.2).

Sources: [trendradar/context.py:47-537](), [trendradar/__init__.py:1-13]()

---

## Architecture Overview

The `AppContext` class implements the **Service Provider Pattern**, acting as a centralized registry and factory for all application services. All major subsystems access their dependencies through this context object rather than importing global configuration or instantiating services directly.

### Service Provider Architecture (Code Entity Mapping)

```mermaid
graph TB
    NewsAnalyzer["NewsAnalyzer<br/>(trendradar/__main__.py:30)"]
    AppContext["AppContext<br/>(trendradar/context.py:47)"]
    ConfigProps["Configuration Properties<br/>(timezone, platforms, weight_config)"]
    TimeOps["Time Operations<br/>(trendradar/utils/time.py)"]
    StorageMgr["StorageManager<br/>(trendradar/storage/base.py)"]
    DataOps["Data Operations<br/>(trendradar/core/__init__.py)"]
    FreqWords["Frequency Words<br/>(trendradar/core/analyzer.py)"]
    AIFilter["AIFilterPipeline<br/>(trendradar/ai/filter_pipeline.py:43)"]
    ReportGen["Report Generation<br/>(trendradar/report/generator.py)"]
    NotifDispatch["NotificationDispatcher<br/>(trendradar/notification/dispatcher.py)"]
    Cleanup["Resource Cleanup<br/>(cleanup() in trendradar/context.py)"]

    NewsAnalyzer -->|"self.ctx = AppContext(config)"| AppContext
    AppContext --> ConfigProps
    AppContext --> TimeOps
    AppContext --> StorageMgr
    AppContext --> DataOps
    AppContext --> FreqWords
    AppContext --> AIFilter
    AppContext --> ReportGen
    AppContext --> NotifDispatch
    AppContext --> Cleanup
    
    DataOps -.->|"uses"| StorageMgr
    ReportGen -.->|"uses"| FreqWords
    NotifDispatch -.->|"uses"| ReportGen
```

Sources: [trendradar/context.py:44-537](), [trendradar/__main__.py:30-66]()

---

## AppContext Initialization and Lifecycle

### Instantiation Pattern

The `AppContext` is instantiated once per application run with a configuration dictionary [trendradar/context.py:69-79]().

| Lifecycle Phase | Method | Purpose |
|----------------|--------|---------|
| **Initialization** | `__init__(config)` | Store config reference, initialize `_storage_manager=None` [trendradar/context.py:69-79]() |
| **Service Access** | Property methods | Provide lazy access to config values and services [trendradar/context.py:82-157]() |
| **Storage Init** | `get_storage_manager()` | Lazy-initialize storage backend on first access [trendradar/context.py:183-209]() |
| **Cleanup** | `cleanup()` | Close connections, delete temp files, remove old data [trendradar/context.py:469-475]() |

Sources: [trendradar/context.py:69-79](), [trendradar/context.py:183-209](), [trendradar/context.py:469-475]()

### Service Initialization Flow

```mermaid
sequenceDiagram
    participant Main as "trendradar/__main__.py"
    participant AC as "AppContext (trendradar/context.py)"
    participant SM as "get_storage_manager (trendradar/storage/__init__.py)"
    
    Main->>AC: "AppContext(config)"
    AC->>AC: "self.config = config"
    AC->>AC: "self._storage_manager = None"
    
    Note over Main,AC: "Lazy initialization on first access"
    
    Main->>AC: "get_storage_manager()"
    AC->>AC: "if _storage_manager is None:"
    AC->>SM: "get_storage_manager(backend_type, ...)"
    SM-->>AC: "storage_manager instance"
    AC->>AC: "self._storage_manager = instance"
    AC-->>Main: "storage_manager"
    
    Note over Main,AC: "Subsequent calls return cached instance"
    
    Main->>AC: "get_storage_manager()"
    AC-->>Main: "cached storage_manager"
```

Sources: [trendradar/context.py:183-209](), [trendradar/storage/base.py:1-50]()

---

## Configuration Access Services

The `AppContext` exposes configuration values through read-only properties, providing type-safe access and default values.

### Configuration Properties Table

| Property | Type | Default | Purpose |
|----------|------|---------|---------|
| `timezone` | `str` | `"Asia/Shanghai"` | Time zone for all datetime operations [trendradar/context.py:82-85]() |
| `rank_threshold` | `int` | `50` | Ranking threshold for filtering [trendradar/context.py:87-90]() |
| `weight_config` | `Dict` | `{}` | Weight calculation parameters [trendradar/context.py:92-95]() |
| `platforms` | `List[Dict]` | `[]` | Platform configuration list [trendradar/context.py:97-100]() |
| `platform_ids` | `List[str]` | `[]` | Extracted platform ID list [trendradar/context.py:102-105]() |
| `rss_config` | `Dict` | `{}` | RSS subsystem configuration [trendradar/context.py:107-110]() |
| `rss_enabled` | `bool` | `False` | Whether RSS is enabled [trendradar/context.py:112-115]() |
| `display_mode` | `str` | `"keyword"` | Display mode: `"keyword"` or `"platform"` [trendradar/context.py:122-125]() |
| `filter_method` | `str` | `"keyword"` | Filter strategy: `"keyword"` or `"ai"` [trendradar/context.py:139-141]() |
| `region_order` | `List[str]` | See below | Region display order [trendradar/context.py:133-137]() |

**Default Region Order:** `["hotlist", "rss", "new_items", "standalone", "ai_analysis"]` [trendradar/context.py:135]()

Sources: [trendradar/context.py:82-157]()

---

## Time Operations Services

All time-related operations are timezone-aware and centralized through the `AppContext`, ensuring consistent time handling across the application.

### Time Service Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `get_time()` | `datetime` | Get current time in configured timezone [trendradar/context.py:160-162]() |
| `format_date()` | `str` | Format date as `YYYY-MM-DD` for folder names [trendradar/context.py:164-166]() |
| `format_time()` | `str` | Format time as `HH-MM` for file names [trendradar/context.py:168-170]() |
| `get_time_display()` | `str` | Format time as `HH:MM` for display [trendradar/context.py:172-174]() |
| `convert_time_display(time_str)` | `str` | Convert `HH-MM` to `HH:MM` [trendradar/context.py:176-179]() |

Sources: [trendradar/context.py:160-179](), [trendradar/utils/time.py:1-93]()

---

## Storage Services

The `AppContext` provides unified access to storage operations through the `StorageManager`, abstracting away the backend selection logic.

### Storage Manager Instantiation

The storage manager is **lazy-initialized** on first access through `get_storage_manager()`. Configuration parameters are extracted from the `STORAGE` block in `config.yaml` [trendradar/context.py:183-209]().

### Data Operation Methods

| Method | Parameters | Return Type | Purpose |
|--------|-----------|-------------|---------|
| `get_output_path()` | `subfolder`, `filename` | `str` | Generate path: `output/{subfolder}/{date}/{filename}` [trendradar/context.py:211-215]() |
| `read_today_titles()` | `platform_ids`, `quiet` | `Tuple[Dict, Dict, Dict]` | Read all titles from today's database [trendradar/context.py:219-223]() |
| `detect_new_titles()` | `platform_ids`, `quiet` | `Dict` | Detect new titles in latest crawl [trendradar/context.py:225-229]() |
| `is_first_crawl()` | - | `bool` | Check if this is the first crawl today [trendradar/context.py:231-233]() |

Sources: [trendradar/context.py:183-233](), [trendradar/storage/sqlite_mixin.py:119-200]()

---

## Analysis Services

The `AppContext` encapsulates keyword matching, frequency counting, and AI filtering logic.

### Frequency Word Processing

| Method | Parameters | Return Type | Purpose |
|--------|-----------|-------------|---------|
| `load_frequency_words()` | `frequency_file` | `Tuple[List[Dict], List[str], List[str]]` | Load word groups and filters [trendradar/context.py:237-240]() |
| `matches_word_groups()` | `title`, `word_groups`, ... | `bool` | Check if title matches keyword rules [trendradar/context.py:242-252]() |

### Statistical Analysis

The `count_frequency()` method orchestrates word frequency counting with parameters injected from configuration [trendradar/context.py:254-285]().

Sources: [trendradar/context.py:237-285](), [trendradar/core/analyzer.py:1-100]()

### AI Filter Pipeline

The `get_ai_filter_pipeline()` method initializes the AI-powered interest filtering system, injecting the LiteLLM-based AI configuration [trendradar/context.py:287-299]().

Sources: [trendradar/context.py:287-299](), [trendradar/ai/filter_pipeline.py:1-60]()

---

## Report Generation Services

The `AppContext` provides methods for preparing and rendering reports, coordinating between data processing and presentation layers.

### Report Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `prepare_report()` | Transform stats into report data structure [trendradar/context.py:303-317]() | `Dict` |
| `generate_html()` | Generate HTML report and save to file [trendradar/context.py:319-354]() | `str` (path) |
| `render_html()` | Render HTML content from report data [trendradar/context.py:356-372]() | `str` (HTML) |
| `split_content()` | Split content into size-limited batches [trendradar/context.py:403-441]() | `List[str]` |

Sources: [trendradar/context.py:303-441](), [trendradar/report/generator.py:14-141]()

---

## Notification Services

The `AppContext` creates notification service instances that handle multi-channel delivery.

### Notification Service Factories

| Factory Method | Returns | Purpose |
|---------------|---------|---------|
| `create_notification_dispatcher()` | `NotificationDispatcher` | Create multi-channel notification sender [trendradar/context.py:444-459]() |
| `create_push_manager()` | `PushRecordManager` | Create push record tracker for once-per-day limiting [trendradar/context.py:461-466]() |

### Content Splitting for Multi-Platform Delivery

The `split_content()` method ensures notification content fits platform size limits (e.g., Feishu: 29KB, DingTalk: 20KB) while maintaining atomic sections [trendradar/context.py:403-441]().

Sources: [trendradar/context.py:403-466](), [trendradar/notification/__init__.py:1-45]()

---

## Resource Lifecycle and Cleanup

The `AppContext` manages resource lifecycle through explicit cleanup, ensuring proper teardown of connections and removal of expired data.

### Cleanup Operations

1. **Delete expired data**: Remove database records older than `RETENTION_DAYS` [trendradar/context.py:469-475]().
2. **Close connections**: Close SQLite connections and remote storage clients [trendradar/context.py:469-475]().
3. **Release references**: Set storage manager to `None` for garbage collection [trendradar/context.py:469-475]().

Sources: [trendradar/context.py:469-475](), [trendradar/storage/sqlite_mixin.py:75-102]()

---

## Natural Language Space to Code Entity Mapping

To bridge conceptual capabilities with actual implementation, the following diagram maps high-level operational domains to their corresponding code components within the repository structure.

### Domain-to-Code Mapping

```mermaid
graph LR
    NL_Time["\"Time Operations\""] --> Code_Time["\"trendradar.utils.time\""]
    NL_Storage["\"Storage Management\""] --> Code_Storage["\"trendradar.storage.base.StorageManager\""]
    NL_Config["\"Configuration Loading\""] --> Code_Config["\"trendradar.core.loader.load_config()\""]
    NL_Report["\"Report Generation\""] --> Code_Report["\"trendradar.report.generator\""]
    NL_Context["\"Application Context\""] --> Code_Context["\"trendradar.context.AppContext\""]

    Code_Context -.->|"manages"| Code_Storage
    Code_Context -.->|"manages"| Code_Time
    Code_Context -.->|"invokes"| Code_Report
```

Sources: [trendradar/context.py:47-537](), [trendradar/core/loader.py:1-50]()

---

## Design Patterns and Benefits

### Patterns Implemented

| Pattern | Implementation | Benefit |
|---------|---------------|---------|
| **Facade** | `AppContext` provides unified interface to subsystems [trendradar/context.py:47-67]() | Simplifies complex interactions |
| **Service Locator** | Central registry for service instances [trendradar/context.py:183-209]() | Decouples clients from service creation |
| **Lazy Initialization** | `get_storage_manager()` creates on first access [trendradar/context.py:183-209]() | Reduces startup time and memory |
| **Dependency Injection** | Config and functions passed to services [trendradar/context.py:69-79]() | Improves testability |

Sources: [trendradar/context.py:47-67]()

---

# Page: Data Collection and Crawling

# Data Collection and Crawling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_time.py](tests/test_time.py)
- [trendradar/ai/filter.py](trendradar/ai/filter.py)
- [trendradar/ai/translator.py](trendradar/ai/translator.py)
- [trendradar/core/analyzer.py](trendradar/core/analyzer.py)
- [trendradar/core/data.py](trendradar/core/data.py)
- [trendradar/crawler/fetcher.py](trendradar/crawler/fetcher.py)
- [trendradar/crawler/rss/fetcher.py](trendradar/crawler/rss/fetcher.py)
- [trendradar/crawler/rss/parser.py](trendradar/crawler/rss/parser.py)
- [trendradar/notification/dispatcher.py](trendradar/notification/dispatcher.py)
- [trendradar/utils/__init__.py](trendradar/utils/__init__.py)
- [trendradar/utils/time.py](trendradar/utils/time.py)
- [trendradar/utils/url.py](trendradar/utils/url.py)

</details>



## Purpose and Scope

This document details how TrendRadar collects news data from external sources, normalizes it into internal data structures, and prepares it for storage and analysis. The system supports two primary data collection pipelines:

1. **Platform Trending Data**: Hot topics from Chinese news platforms via the NewsNow API or compatible endpoints [trendradar/crawler/fetcher.py:21-25]().
2. **RSS/Atom/JSON Feeds**: Custom subscriptions from blogs, news sites, and feed aggregators [trendradar/crawler/rss/fetcher.py:31-36]().

For information on how collected data is persisted, see [Storage Architecture](3.5). For details on how data is filtered, deduplicated, and scored after collection, see [Keyword Filtering and Scoring Engine](3.3).

Sources: [trendradar/crawler/fetcher.py:21-25](), [trendradar/crawler/rss/fetcher.py:31-36]()

---

## System Overview

The data collection system operates via two distinct execution flows that run during scheduled analysis cycles.

**Platform Pipeline: News Crawling**
```mermaid
graph LR
    subgraph "Code Entity Space"
        PlatformConfig["config.yaml<br/>(platforms)"]
        DataFetcher["DataFetcher<br/>(trendradar/crawler/fetcher.py)"]
        CrawlWebsites["DataFetcher.crawl_websites()"]
        CheckDomain["DataFetcher._check_domain_safety()"]
        NewsData["NewsData<br/>(trendradar/storage/base.py)"]
    end

    subgraph "External Space"
        NewsNowAPI["NewsNow API<br/>(https://newsnow.busiyi.world/api/s)"]
    end
    
    PlatformConfig --> DataFetcher
    DataFetcher --> CrawlWebsites
    CrawlWebsites -->|HTTP GET| NewsNowAPI
    NewsNowAPI -->|JSON Payload| CrawlWebsites
    CrawlWebsites --> CheckDomain
    CheckDomain -->|Normalized Items| NewsData
```

**RSS Pipeline: Feed Parsing**
```mermaid
graph LR
    subgraph "Code Entity Space"
        RSSConfig["config.yaml<br/>(rss)"]
        RSSFetcher["RSSFetcher<br/>(trendradar/crawler/rss/fetcher.py)"]
        RSSParser["RSSParser<br/>(trendradar/crawler/rss/parser.py)"]
        RSSData["RSSData<br/>(trendradar/storage/base.py)"]
    end

    subgraph "External Space"
        Feeds["XML/Atom/JSON Feeds<br/>(Remote Servers)"]
    end
    
    RSSConfig --> RSSFetcher
    RSSFetcher -->|fetch_all| RSSParser
    RSSParser -->|HTTP GET| Feeds
    Feeds -->|Raw Feed Content| RSSParser
    RSSParser -->|ParsedRSSItem| RSSData
```

Sources: [trendradar/crawler/fetcher.py:21-40](), [trendradar/crawler/rss/fetcher.py:31-44](), [trendradar/crawler/rss/parser.py:35-50]()

---

## Platform Data Collection

### DataFetcher Class

The `DataFetcher` class [trendradar/crawler/fetcher.py:21-22]() coordinates the retrieval of trending lists from external platform APIs.

*   `fetch_data`: Manages HTTP requests for a single platform ID, incorporating a robust retry strategy with randomized backoff (`min_retry_wait` to `max_retry_wait`) [trendradar/crawler/fetcher.py:86-151]().
*   `crawl_websites`: Loops through a configured list of platforms, enforcing `request_interval` pacing between requests to avoid rate-limiting [trendradar/crawler/fetcher.py:153-203]().
*   `_check_domain_safety`: Validates that URLs returned by external APIs use HTTPS and match expected domain names [trendradar/crawler/fetcher.py:52-84]().

### Security and Domain Safety

To prevent malicious API payloads from injecting unsafe hyperlinks (e.g., userinfo spoofing via `https://baidu.com@evil.com`), the system parses URLs using Python's standard `urlparse` and checks hostname matches against `domain_rules` [trendradar/crawler/fetcher.py:52-84](). Any platform failing safety validation has its items discarded for that cycle [trendradar/crawler/fetcher.py:190-201]().

Sources: [trendradar/crawler/fetcher.py:52-84](), [trendradar/crawler/fetcher.py:153-203]()

---

## RSS Feed Collection

### RSSFetcher and Multi-Format Support

The `RSSFetcher` class [trendradar/crawler/fetcher.py:31-36]() manages RSS ingestion. It integrates with `RSSParser` [trendradar/crawler/rss/parser.py:35-50]() to support three standards:
1.  **RSS 2.0 / Atom**: Processed via the `feedparser` library [trendradar/crawler/rss/parser.py:65-70]().
2.  **JSON Feed 1.1**: Parsed natively via JSON structures adhering to `jsonfeed.org` specifications [trendradar/crawler/rss/parser.py:79-94]().

### Freshness Filtering and Storage

While `RSSFetcher` retrieves all active items from feeds, freshness filtering is applied downstream [trendradar/crawler/fetcher.py:129-150](). Global or feed-specific `max_age_days` settings dictate whether articles are included in notifications [trendradar/crawler/rss/fetcher.py:21-29](). However, all fetched items are persisted to the database to ensure complete historical continuity [trendradar/crawler/rss/fetcher.py:149-152]().

### Request Pacing and Jitter

To be a polite consumer of remote RSS servers, `RSSFetcher` introduces randomized jitter into request intervals:
```python
# trendradar/crawler/rss/fetcher.py:194-197
if i > 0:
    interval = self.request_interval / 1000
    jitter = random.uniform(-0.2, 0.2) * interval
    time.sleep(interval + jitter)
```

Sources: [trendradar/crawler/rss/fetcher.py:129-152](), [trendradar/crawler/rss/parser.py:35-94]()

---

## Data Normalization

Raw inputs from APIs and feeds are normalized into structured data objects before persistence.

### URL Normalization (`normalize_url`)

To guarantee accurate deduplication across multiple fetch cycles, URLs undergo normalization via `normalize_url` [trendradar/utils/url.py:38-128](). This removes platform-specific tracking parameters (e.g., Weibo's `band_rank` or `Refer`) and generic tracking tokens (`utm_source`, `ref`, timestamp parameters) while sorting query parameters alphabetically [trendradar/utils/url.py:16-35]().

### Data Structures

*   `NewsItem` / `NewsData`: Represent platform trending topics and container payloads [trendradar/storage/base.py]() [trendradar/crawler/fetcher.py:205-220]().
*   `ParsedRSSItem` / `RSSItem` / `RSSData`: Intermediate and final storage models for feeds [trendradar/crawler/rss/parser.py:25-32]() [trendradar/storage/base.py]().

`RSSParser` strips HTML tags from summaries and truncates content exceeding `max_summary_length` (default 500 characters) [trendradar/crawler/rss/parser.py:38-48]().

Sources: [trendradar/utils/url.py:38-128](), [trendradar/crawler/rss/parser.py:38-48]()

---

## AI-Enhanced Collection (Smart Filtering)

When enabled, `AIFilter` [trendradar/ai/filter.py:36-64]() processes collected items to refine relevance:
1.  **Tag Extraction**: Extracts semantic categories from user interest descriptions (`ai_interests.txt`) [trendradar/ai/filter.py:119-128]().
2.  **Batch Classification**: Evaluates incoming news titles against extracted tags in batches [trendradar/ai/filter.py:48]().
3.  **Relevance Scoring**: Assigns `relevance_score` metrics used by scoring and reporting engines [trendradar/ai/filter.py:21-34]().

Sources: [trendradar/ai/filter.py:36-64](), [trendradar/ai/filter.py:119-128]()

---

# Page: Keyword Filtering and Scoring Engine

# Keyword Filtering and Scoring Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_frequency.py](tests/test_frequency.py)
- [tests/test_time.py](tests/test_time.py)
- [trendradar/core/analyzer.py](trendradar/core/analyzer.py)
- [trendradar/core/frequency.py](trendradar/core/frequency.py)
- [trendradar/utils/__init__.py](trendradar/utils/__init__.py)
- [trendradar/utils/time.py](trendradar/utils/time.py)
- [trendradar/utils/url.py](trendradar/utils/url.py)

</details>



This page documents TrendRadar's keyword-based filtering system and hotspot scoring algorithm. The engine processes incoming news items through a multi-stage pipeline: global filtering → keyword matching → group-level exclusions → URL deduplication → trend analysis → hotspot scoring.

---

## Configuration Files

The keyword filtering system is controlled by two primary configuration sources:

| File | Purpose | Format |
|------|---------|--------|
| `config/frequency_words.txt` | Keyword groups, filters, and display rules | Plain text with special syntax |
| `config/config.yaml` | Scoring weights, thresholds, and display options | YAML structured config |

Sources: [trendradar/core/frequency.py:96-121](), [trendradar/core/analyzer.py:133-140]()

---

## Keyword Configuration Syntax

### frequency_words.txt Structure

The `frequency_words.txt` file defines keyword groups separated by blank lines. Each group represents a logical topic or theme that will be tracked and reported together.

```mermaid
graph TB
    subgraph "frequency_words.txt File Structure"
        File["frequency_words.txt"]
        
        File --> GlobalSection["[GLOBAL_FILTER] Section<br/>(Optional, highest priority)"]
        File --> Groups["Word Groups<br/>(Separated by blank lines)"]
        
        GlobalSection --> GF1["!excluded_keyword_1"]
        GlobalSection --> GF2["!excluded_keyword_2"]
        
        Groups --> G1["Group 1<br/>Theme: DeepSeek"]
        Groups --> G2["Group 2<br/>Theme: Huawei"]
        
        G1 --> G1W1["/DeepSeek|梁文锋/i"]
        G1 --> G1W2["=> DeepSeek"]
        
        G2 --> G2W1["/华为|鸿蒙/i"]
        G2 --> G2W2["+Required word"]
        G2 --> G2W3["!Excluded word"]
        G2 --> G2W4["@5"]
    end
```
Sources: [trendradar/core/frequency.py:102-112](), [trendradar/core/frequency.py:139-161]()

### Syntax Types

The file supports seven distinct syntax patterns, parsed by `_parse_word` and `load_frequency_words`:

| Syntax | Format | Purpose | Implementation |
|--------|--------|---------|----------------|
| **Normal Keyword** | `keyword` | Basic substring match | [trendradar/core/frequency.py:65-70]() |
| **Regex Pattern** | `/pattern/` | Regular expression matching | [trendradar/core/frequency.py:48-63]() |
| **Display Name** | `=> alias` | Override group display name | [trendradar/core/frequency.py:36-41]() |
| **Required Word** | `+word` | Must co-occur with others | [trendradar/core/frequency.py:204-206]() |
| **Excluded Word** | `!word` | Reject if present in title | [trendradar/core/frequency.py:198-202]() |
| **Quantity Limit** | `@number` | Max items for this group | [trendradar/core/frequency.py:190-197]() |
| **Global Filter** | `[GLOBAL_FILTER]` | Highest priority exclusions | [trendradar/core/frequency.py:163-171]() |

Sources: [trendradar/core/frequency.py:22-70](), [trendradar/core/frequency.py:189-210]()

---

## Filtering Pipeline Architecture

### Processing Flow

The core logic resides in `count_word_frequency`, which iterates through all scraped results and applies the keyword rules.

```mermaid
graph TB
    Input["results_to_process<br/>(from analyzer.py)"]
    
    Stage1{"Stage 1:<br/>Global Filter<br/>global_filters"}
    Stage2{"Stage 2:<br/>Keyword Match<br/>required/normal"}
    Stage3{"Stage 3:<br/>Group Filter<br/>filter_words"}
    Stage4["Stage 4:<br/>URL Deduplication<br/>normalize_url()"]
    Stage5["Stage 5:<br/>Scoring Engine<br/>calculate_news_weight()"]
    
    Discard["❌ Discard"]
    Output["word_stats<br/>(Grouped & Scored)"]
    
    Input --> Stage1
    Stage1 -->|"match filter"| Discard
    Stage1 -->|"pass"| Stage2
    Stage2 -->|"no match"| Discard
    Stage2 -->|"match"| Stage3
    Stage3 -->|"match !"| Discard
    Stage3 -->|"pass"| Stage4
    Stage4 --> Stage5
    Stage5 --> Output
```
Sources: [trendradar/core/analyzer.py:93-132](), [trendradar/core/analyzer.py:223-300]()

### Rule Matching Execution Bridge

This diagram associates natural language rules with code entities in `frequency.py`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NLGlobal["Global Exclusions<br/>(e.g., spam)"]
        NLPattern["Regex Rules<br/>(/pattern/i)"]
        NLSub["Substring Rules<br/>(keyword)"]
    end

    subgraph "Code Entity Space"
        Parser["frequency.py<br/>_parse_word()"]
        Matcher["frequency.py<br/>_word_matches()"]
        Loader["frequency.py<br/>load_frequency_words()"]
    end

    NLGlobal --> Loader
    NLPattern --> Parser
    NLSub --> Parser
    Parser --> Matcher
```
Sources: [trendradar/core/frequency.py:22-70](), [trendradar/core/frequency.py:73-94]()

### URL Normalization and Deduplication

To ensure accurate cross-platform frequency counts, URLs are normalized to remove tracking and platform-specific dynamic parameters via `normalize_url`.

**Logic:**
1. **Platform-Specific:** Removes `band_rank` and `Refer` for Weibo.
2. **Common Tracking:** Removes `utm_*`, `ref`, `share_id`, etc.
3. **Canonicalization:** Sorts query parameters alphabetically.

Sources: [trendradar/utils/url.py:16-35](), [trendradar/utils/url.py:38-63]()

---

## Hotspot Scoring Algorithm

### Weight Formula

The function `calculate_news_weight` computes a float value used for sorting hotspots. It normalizes three different signals into a unified 0-100 scale before applying weights.

```python
# trendradar/core/analyzer.py:57-61
total_weight = (
    rank_weight * weight_config["RANK_WEIGHT"]
    + frequency_weight * weight_config["FREQUENCY_WEIGHT"]
    + hotness_weight * weight_config["HOTNESS_WEIGHT"]
)
```

### Component Calculations

| Component | Logic | Formula / Implementation |
|-----------|-------|--------------------------|
| **Rank Weight** | Reward high positions (1-10) | `(sum(11 - min(rank, 10)) / count) * 10` [trendradar/core/analyzer.py:43-48]() |
| **Frequency Weight**| Reward persistence/cross-platform | `min(count, 10) * 10` [trendradar/core/analyzer.py:51]() |
| **Hotness Weight** | Ratio of top-tier rankings | `(high_rank_count / total_ranks) * 100` [trendradar/core/analyzer.py:53-55]() |

Sources: [trendradar/core/analyzer.py:17-63]()

---

## Data Flow and Code Entities

### From Scraped Data to Scored Report

This diagram bridges the gap between raw data storage and the analytical engine.

```mermaid
graph LR
    subgraph "Code Entity Space"
        DataModule["data.py<br/>read_all_today_titles()"]
        FreqModule["frequency.py<br/>load_frequency_words()"]
        AnalyzerModule["analyzer.py<br/>count_word_frequency()"]
        WeightFunc["analyzer.py<br/>calculate_news_weight()"]
        UrlUtil["url.py<br/>normalize_url()"]
    end

    subgraph "Natural Language Space"
        DB[("SQLite Database")]
        TxtConfig["frequency_words.txt"]
        Report["Final Scored List"]
    end

    DB --> DataModule
    TxtConfig --> FreqModule
    DataModule --> AnalyzerModule
    FreqModule --> AnalyzerModule
    UrlUtil --> AnalyzerModule
    AnalyzerModule --> WeightFunc
    WeightFunc --> Report
```
Sources: [trendradar/core/frequency.py:96-121](), [trendradar/core/analyzer.py:93-132]()

### Time Handling in Analysis

The engine uses `convert_time_for_display` to transform internal storage formats (HH-MM) into user-friendly strings (HH:MM) for report generation.

Sources: [trendradar/utils/time.py:81-93](), [trendradar/core/analyzer.py:66-90]()

---

## Sorting and Display Control

The `count_word_frequency` function supports multiple operational modes that change how filtering is applied:

| Mode | Behavior | Source |
|------|----------|--------|
| `daily` | Processes all titles collected today. | [trendradar/core/analyzer.py:202-211]() |
| `incremental` | Only processes "new" titles detected in the latest crawl. | [trendradar/core/analyzer.py:158-166]() |
| `current` | Processes only titles currently active on the hotlist. | [trendradar/core/analyzer.py:167-200]() |

**Quantity Limits:**
- **Global:** `max_news_per_keyword` in `config.yaml`.
- **Per-Group:** `@number` syntax in `frequency_words.txt`. The per-group limit takes precedence.

Sources: [trendradar/core/analyzer.py:93-132](), [trendradar/core/frequency.py:190-197]()

---

# Page: Report Generation and Modes

# Report Generation and Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trendradar/context.py](trendradar/context.py)
- [trendradar/report/formatter.py](trendradar/report/formatter.py)
- [trendradar/report/generator.py](trendradar/report/generator.py)
- [trendradar/report/helpers.py](trendradar/report/helpers.py)
- [trendradar/report/html.py](trendradar/report/html.py)
- [trendradar/report/rss_html.py](trendradar/report/rss_html.py)
- [trendradar/storage/sqlite_mixin.py](trendradar/storage/sqlite_mixin.py)

</details>



This document provides a technical deep-dive into TrendRadar's report generation system and the three report modes (`daily`, `current`, `incremental`) that control how news data is filtered, aggregated, and formatted. It covers data preparation pipelines, HTML/text rendering engines, platform-specific formatting, and persistence storage mechanisms.

For information about scheduling and execution control, see [3.6 Scheduling and Execution Control](). For notification dispatch of generated reports, see [5.1 Multi-Channel Configuration]().

---

## 1. Overview of Report Modes

TrendRadar supports three distinct operating modes that dictate which news items are selected, processed, and packaged into reports or notifications.

### Mode Definitions and Behavior

| Mode | Internal Identifier | Inclusion Criteria | Trigger Condition | Primary Application |
|------|-------------------|-------------------|---------------------|------------------|
| Daily Summary | `daily` | All aggregated items collected across the entire day | On scheduled cron/timer | Comprehensive daily archiving and high-level trend reviews |
| Current Hotlist | `current` | News items extracted from the most recent crawl batch | On scheduled cron/timer | Real-time monitoring of instantaneous ranking shifts |
| Incremental Monitor | `incremental` | Strictly newly discovered news items in the latest batch | Triggered when new items are found | Alert-style notifications avoiding duplicate entries |

**Sources:** [trendradar/report/generator.py:19-31](), [trendradar/report/html.py:36-37]()

---

## 2. Report Data Preparation and Filtering

Before rendering takes place, raw statistics and titles are passed through `prepare_report_data` in `trendradar/report/generator.py` to filter noise and structure the dataset based on active rules.

### Data Filtering Logic
The preparation algorithm verifies that items appearing in the "New Items" section have successfully passed through primary keyword or AI filters, preventing unfiltered noise from contaminating reports.

```python
# trendradar/report/generator.py:46-60
    # 过滤新增标题：只保留在 stats 中存活的标题（即通过了 AI/关键词过滤的标题）
    filtered_new_titles = {}
    if new_titles and id_to_name:
        for source_id, titles_data in new_titles.items():
            filtered_titles = {}
            for title, title_data in titles_data.items():
                if title in stats_title_set:
                    filtered_titles[title] = title_data
            if filtered_titles:
                filtered_new_titles[source_id] = filtered_titles
```

### Mode-Specific Visibility Rules
- **Incremental Mode (`incremental`)**: The specialized "New Items" section is suppressed since the primary list itself consists exclusively of new arrivals [trendradar/report/generator.py:66-66]().
- **Daily/Current Modes (`daily`/`current`)**: Both aggregated trends and the specific "New" section are rendered, unless all crawled items are identified as new [trendradar/report/generator.py:65-68]().

**Sources:** [trendradar/report/generator.py:38-139]()

---

## 3. HTML and Text Report Generation Pipeline

HTML reports serve as the primary visual artifact for TrendRadar. They are orchestrated by `generate_html_report` and rendered using templates defined in `render_html_content`.

### Generation Architecture

```mermaid
graph TB
    RawData["RawNewsAndStatsData"]
    
    subgraph "ReportGenerationPipeline"
        Prep["prepare_report_data()"]
        Trans["translate_report_func()"]
        Render["render_html_content()"]
        GenHTML["generate_html_report()"]
    end
    
    subgraph "StorageAndPersistence"
        Snapshot["TimestampSnapshot<br/>output/html/YYYY-MM-DD/HH-MM.html"]
        Latest["LatestReportSymlink<br/>output/html/latest/mode.html"]
    end
    
    RawData --> Prep
    Prep --> Trans
    Trans --> Render
    Render --> GenHTML
    GenHTML --> Snapshot
    GenHTML --> Latest
```
**Diagram: HTML Report Generation Pipeline**
**Sources:** [trendradar/report/generator.py:142-218](), [trendradar/report/html.py:16-54](), [trendradar/context.py:30-34]()

### Display Regions Assembly
The HTML renderer builds layout sections following a configurable sequence (`region_order`). The default rendering hierarchy is:
1. `hotlist`: Primary keyword/trend-clustered items.
2. `rss`: Filtered and grouped RSS feed entries.
3. `new_items`: Highlighted newly emerged topics.
4. `standalone`: Unfiltered raw platform feeds (if configured).
5. `ai_analysis`: Rich AI-synthesized summaries.

**Sources:** [trendradar/report/html.py:50-53](), [trendradar/context.py:133-137]()

---

## 4. Platform-Specific Formatting

To ensure notifications display correctly across diverse client applications, TrendRadar utilizes a unified formatting engine located in `trendradar/report/formatter.py`.

### Formatting Implementation (`format_title_for_platform`)
This function handles platform-specific text decoration:
- **Rank Highlighting**: Applies bolding or color tags when a rank meets or exceeds `rank_threshold` [trendradar/report/helpers.py:153-162]().
- **Trend Calculation**: Evaluates `rank_timeline` arrays to append directional arrows (📈 for upward ranking shifts, 📉 for drops) [trendradar/report/helpers.py:164-167]().
- **Markup Translation**: Adapts hyperlinks into platform-native markup (e.g., Markdown `[title](url)` for Feishu/DingTalk or HTML `<a>` tags for Telegram) [trendradar/report/formatter.py:60-155]().

```mermaid
graph LR
    Item["NewsItemDict"] --> Formatter["format_title_for_platform()"]
    
    subgraph "PlatformTargets"
        Feishu["FeishuFormatter<br/>(Rich Text / Color)"]
        Telegram["TelegramFormatter<br/>(HTML Tags)"]
        Slack["SlackFormatter<br/>(mrkdwn)"]
        HTMLReport["HTMLRenderer<br/>(DOM Elements)"]
    end
    
    Formatter --> Feishu
    Formatter --> Telegram
    Formatter --> Slack
    Formatter --> HTMLReport
```
**Diagram: Platform Formatting Strategy**
**Sources:** [trendradar/report/formatter.py:13-212](), [trendradar/report/helpers.py:92-167]()

---

## 5. Storage Integration and File Persistence

Generated reports and underlying telemetry are persisted via storage backends implementing SQLite mixin structures.

### SQLite Schema and Mixin Integration
`SQLiteStorageMixin` governs database interactions for both local and remote persistence layers:
- **Rank History Tracking**: Records how item positions fluctuate over time within `rank_history` tables [trendradar/storage/sqlite_mixin.py:189-194]().
- **Title Change Auditing**: Captures title modifications for identical source URLs via `title_changes` tables [trendradar/storage/sqlite_mixin.py:179-186]().

### File Output Structure
`AppContext` resolves flat directory paths to guarantee consistent file organization:
- **Timestamped HTML Snapshots**: `output/html/{date_folder}/{time_filename}.html` [trendradar/context.py:211-215]()
- **RSS HTML Snapshots**: `output/rss_html/{date_folder}/{time_filename}.html` [trendradar/report/rss_html.py:39-46]()

**Sources:** [trendradar/storage/sqlite_mixin.py:119-200](), [trendradar/context.py:183-215]()

---

# Page: Storage Architecture

# Storage Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/ai_translation_prompt.txt](config/ai_translation_prompt.txt)
- [trendradar/storage/__init__.py](trendradar/storage/__init__.py)
- [trendradar/storage/ai_filter_schema.sql](trendradar/storage/ai_filter_schema.sql)
- [trendradar/storage/base.py](trendradar/storage/base.py)
- [trendradar/storage/local.py](trendradar/storage/local.py)
- [trendradar/storage/manager.py](trendradar/storage/manager.py)
- [trendradar/storage/remote.py](trendradar/storage/remote.py)
- [trendradar/storage/rss_schema.sql](trendradar/storage/rss_schema.sql)
- [trendradar/storage/schema.sql](trendradar/storage/schema.sql)

</details>



## Purpose and Scope

This document details TrendRadar's storage architecture, which manages the persistence of news items, RSS feeds, AI filter metadata, and scheduling execution states. The system employs an environment-aware persistence layer built around SQLite, supporting both local file systems and S3-compatible remote object storage backends.

For details on how storage interacts with the scheduler, see [Scheduling and Execution Control](3.6). For information on the raw data collection pipeline prior to storage persistence, refer to [Data Collection and Crawling](3.2).

Sources: [trendradar/storage/manager.py:1-41](), [trendradar/storage/base.py:1-12]()

---

## Backend Selection Strategy

The storage subsystem automatically determines whether to run against local files or remote object stores by evaluating runtime environment flags and user configuration. This design allows the same application logic to function uniformly across serverless tasks (GitHub Actions), containerized clusters (Docker), and local developer workstations.

### Backend Selection Flow

Title: Backend Selection Flow Mapping to StorageManager Methods

```mermaid
flowchart TD
    Start[""AppContext.get_storage_manager()""] --> GetConfig[""StorageManager.__init__()""]
    GetConfig --> CheckMode[""StorageManager._resolve_backend_type()""]
    
    CheckMode -->|"auto"| DetectEnv[""StorageManager.is_github_actions()""]
    CheckMode -->|"local"| UseLocal[""LocalStorageBackend""]
    CheckMode -->|"remote"| UseRemote[""RemoteStorageBackend""]
    
    DetectEnv --> IsGHA{"Is GHA True?"}
    IsGHA -->|"True"| CheckRemoteConfig[""StorageManager._has_remote_config()""]
    IsGHA -->|"False"| UseLocal
    
    CheckRemoteConfig -->|"Valid S3 Config"| UseRemote
    CheckRemoteConfig -->|"Missing Config"| FallbackLocal[""Fallback to LocalStorageBackend""]
    
    UseLocal --> CreateLocal[""LocalStorageBackend.__init__()""]
    UseRemote --> CreateRemote[""RemoteStorageBackend.__init__()""]
    FallbackLocal --> CreateLocal
    
    CreateLocal --> Ready[""StorageBackend Instance Ready""]
    CreateRemote --> Ready
```

Sources: [trendradar/storage/manager.py:73-106](), [trendradar/storage/manager.py:150-174](), [trendradar/context.py:183-209]()

### Configuration Parameters

The `StorageManager._has_remote_config()` method inspects configuration variables and environment parameters to establish S3 client connectivity:

| Configuration Key | Environment Variable | Purpose |
|------------------|---------------------|---------|
| `remote.endpoint_url` | `S3_ENDPOINT_URL` | S3-compatible API endpoint (e.g., Cloudflare R2, MinIO, OSS) |
| `remote.bucket_name` | `S3_BUCKET_NAME` | Target storage bucket identifier |
| `remote.access_key_id` | `S3_ACCESS_KEY_ID` | API access key credentials |
| `remote.secret_access_key` | `S3_SECRET_ACCESS_KEY` | API secret key credentials |
| `remote.region` | `S3_REGION` | Storage region override (optional) |

Sources: [trendradar/storage/manager.py:108-125](), [trendradar/context.py:196-202]()

---

## Storage Backend Architecture

### Class Hierarchy and Code Entities

Title: Storage Backend Class Hierarchy and Mixin Pattern

```mermaid
classDiagram
    class StorageBackend {
        <<interface>>
        +save_news_data(NewsData data) bool
        +get_today_all_data(date) NewsData
        +get_latest_crawl_data(date) NewsData
        +detect_new_titles(NewsData current_data) Dict
        +save_rss_data(RSSData data) bool
        +get_rss_data(date) RSSData
        +has_period_executed(date_str, period_key, action) bool
        +record_period_execution(date_str, period_key, action) bool
    }
    
    class SQLiteStorageMixin {
        <<mixin>>
        +_init_tables(sqlite3.Connection conn, str db_type)
        +_save_news_data_impl(NewsData data, str log_prefix)
        +_get_today_all_data_impl(str date)
        +_detect_new_titles_impl(NewsData current_data)
        +_save_rss_data_impl(RSSData data, str log_prefix)
        -_get_connection(str date, str db_type)
    }
    
    class LocalStorageBackend {
        -Path data_dir
        -bool enable_txt
        -bool enable_html
        -Dict _db_connections
        +_get_db_path(date, db_type) Path
        +_get_connection(date, db_type) Connection
    }
    
    class RemoteStorageBackend {
        -str bucket_name
        -str endpoint_url
        -boto3.client s3_client
        -Path temp_dir
        -List _downloaded_files
        +_download_sqlite(date, db_type) Path
        +_upload_sqlite(date, db_type) bool
        +_check_object_exists(r2_key) bool
    }
    
    class StorageManager {
        -str backend_type
        -dict remote_config
        -StorageBackend _backend
        +get_backend() StorageBackend
        +pull_from_remote() int
    }
    
    StorageBackend <|.. LocalStorageBackend
    StorageBackend <|.. RemoteStorageBackend
    SQLiteStorageMixin <|-- LocalStorageBackend
    SQLiteStorageMixin <|-- RemoteStorageBackend
    StorageManager --> StorageBackend : ""manages""
```

Sources: [trendradar/storage/base.py:8-12](), [trendradar/storage/sqlite_mixin.py:18-51](), [trendradar/storage/local.py:26-64](), [trendradar/storage/remote.py:41-122](), [trendradar/storage/manager.py:19-28]()

### Key Design Patterns

- **Mixin Pattern**: `SQLiteStorageMixin` implements core SQL persistence workflows (`_save_news_data_impl`, `_save_rss_data_impl`, query builders). Both `LocalStorageBackend` and `RemoteStorageBackend` inherit this mixin, avoiding storage-layer logic duplication.
- **Strategy Pattern**: `StorageManager` acts as a facade that resolves environment specifics and provisions the concrete `StorageBackend` instance.

Sources: [trendradar/storage/sqlite_mixin.py:18-51](), [trendradar/storage/manager.py:150-174]()

---

## SQLite Schema and Data Models

### Database File Layout

TrendRadar separates news and RSS records into distinct SQLite database files partitioned by date using a flat directory layout:

```
output/
├── news/
│   ├── 2025-12-28.db
│   └── 2025-12-29.db
└── rss/
    ├── 2025-12-28.db
    └── 2025-12-29.db
```

Sources: [trendradar/storage/local.py:82-100](), [trendradar/storage/remote.py:152-164]()

### News Database Schema (`schema.sql` & `ai_filter_schema.sql`)

Title: News Database Entity Relationship Diagram

```mermaid
erDiagram
    news_items ||--o{ rank_history : ""tracks""
    news_items ||--o{ title_changes : ""logs""
    news_items }o--|| platforms : ""belongs_to""
    crawl_records ||--o{ crawl_source_status : ""contains""
    crawl_source_status }o--|| platforms : ""references""
    
    news_items {
        INTEGER id PK
        TEXT title
        TEXT platform_id FK
        INTEGER rank
        TEXT url
        TEXT mobile_url
        TEXT first_crawl_time
        TEXT last_crawl_time
        INTEGER crawl_count
    }
    
    rank_history {
        INTEGER id PK
        INTEGER news_item_id FK
        INTEGER rank
        TEXT crawl_time
    }
    
    title_changes {
        INTEGER id PK
        INTEGER news_item_id FK
        TEXT old_title
        TEXT new_title
    }
    
    platforms {
        TEXT id PK
        TEXT name
        INTEGER is_active
    }
    
    crawl_records {
        INTEGER id PK
        TEXT crawl_time
        INTEGER total_items
    }
    
    period_executions {
        INTEGER id PK
        TEXT execution_date
        TEXT period_key
        TEXT action
    }
```

- `news_items`: Stores unique items identified by `url` and `platform_id` (enforced via unique index).
- `rank_history`: Captures temporal shifts in source rankings across crawls.
- `title_changes`: Logs audit trails when an item's title changes while retaining its URL.
- `period_executions`: Tracks execution states for scheduled actions (replacing legacy push records).
- `ai_filter_tags`, `ai_filter_results`, `ai_filter_analyzed_news`: Support LLM-driven filtering pipelines (defined in `ai_filter_schema.sql`).

Sources: [trendradar/storage/schema.sql:1-122](), [trendradar/storage/ai_filter_schema.sql:1-66]()

### RSS Database Schema (`rss_schema.sql`)

- `rss_feeds`: Subscription sources configuration and state.
- `rss_items`: Filtered articles tracked by feed ID and URL/GUID unique indices.
- `rss_push_records`: State tracking for daily push windows and AI analysis execution.

Sources: [trendradar/storage/rss_schema.sql:1-107]()

---

## LocalStorageBackend Implementation

`LocalStorageBackend` manages direct read/write file access against the local filesystem.

### Connection Management and Caching

Database connections are cached within `_db_connections` using file path keys. Invoking `_get_connection()` automatically provisions tables via `_init_tables()` if the database file is newly created.

```python
# trendradar/storage/local.py
def _get_connection(self, date: Optional[str] = None, db_type: str = "news") -> sqlite3.Connection:
    db_path = str(self._get_db_path(date, db_type))
    if db_path not in self._db_connections:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        self._init_tables(conn, db_type)
        self._db_connections[db_path] = conn
    return self._db_connections[db_path]
```

Sources: [trendradar/storage/local.py:102-121](), [trendradar/storage/sqlite_mixin.py:75-90]()

---

## RemoteStorageBackend and Synchronization

`RemoteStorageBackend` facilitates stateless operations in environment providers such as GitHub Actions by downloading remote SQLite state files into a local temporary workspace, executing transactional writes via `SQLiteStorageMixin`, and pushing the updated state back to S3 object storage.

### Download-Modify-Upload Lifecycle

Title: Remote Storage Execution Lifecycle with Code Entities

```mermaid
sequenceDiagram
    participant RB as ""RemoteStorageBackend""
    participant S3 as ""boto3.client s3_client""
    participant Temp as ""LocalStorageBackend temp_dir""
    participant Mixin as ""SQLiteStorageMixin""

    RB->>S3: ""s3_client.head_object()""
    alt Object Exists
        S3-->>RB: ""200 OK""
        RB->>S3: ""s3_client.get_object()""
        S3-->>RB: ""File Stream""
        RB->>Temp: ""Save to local .db""
    else Missing / New Day
        S3-->>RB: ""404 NoSuchKey""
        RB->>Temp: ""Initialize empty .db""
    end
    
    RB->>Mixin: ""_save_news_data_impl()""
    Mixin->>Temp: ""Execute SQLite DML""
    
    RB->>Temp: ""Read updated local .db""
    RB->>S3: ""s3_client.put_object()""
    RB->>Temp: ""Cleanup temp file""
```

Sources: [trendradar/storage/remote.py:182-249](), [trendradar/storage/remote.py:335-379](), [trendradar/storage/remote.py:540-573]()

### S3 Provider Compatibility

`RemoteStorageBackend` dynamically configures signature versions based on endpoint strings:
- **SigV2 (`s3`)**: Enabled for Tencent Cloud COS and Alibaba Cloud OSS endpoints to avoid chunked transfer encoding limitations.
- **SigV4 (`s3v4`)**: Default for AWS S3, Cloudflare R2, and MinIO.

Sources: [trendradar/storage/remote.py:94-116]()

---

## Data Models Reference

Data payloads are modeled using Python `@dataclass` structures defined in the base module:

| Dataclass | Purpose | Primary Attributes |
|-----------|---------|-------------------|
| `NewsItem` | Individual headline entity | `title`, `url`, `rank`, `crawl_time`, `ranks`, `rank_timeline` |
| `NewsData` | Batch news collection | `date`, `crawl_time`, `items` (`Dict[str, List[NewsItem]]`), `id_to_name` |
| `RSSItem` | Individual RSS article | `title`, `url`, `guid`, `published_at`, `summary` |
| `RSSData` | Batch RSS collection | `date`, `crawl_time`, `items` (`Dict[str, List[RSSItem]]`) |

Sources: [trendradar/storage/base.py:14-121](), [trendradar/storage/base.py:178-212]()

---

# Page: Scheduling and Execution Control

# Scheduling and Execution Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/timeline.yaml](config/timeline.yaml)
- [trendradar/core/scheduler.py](trendradar/core/scheduler.py)

</details>



## Purpose and Scope

The scheduling system in TrendRadar provides fine-grained temporal control over when the application performs data collection, AI analysis, and notification delivery. Rather than executing all operations on every run, the scheduler evaluates the current time against configured time periods (defined in `timeline.yaml`) to dynamically enable or disable specific actions and override report modes.

This page documents:
- How time periods map to execution behaviors (`collect`, `analyze`, `push`)
- The `ResolvedSchedule` resolution process and period matching
- Once-per-day execution tracking to prevent duplicates in ephemeral environments
- Integration with the main analysis pipeline and storage backends

Sources: [trendradar/core/scheduler.py:1-7](), [trendradar/core/loader.py:107-125]()

---

## Core Scheduling Concepts

### ResolvedSchedule

The scheduler produces a `ResolvedSchedule` object that encapsulates all time-based decisions for the current execution:

| Field | Type | Description |
|-------|------|-------------|
| `collect` | `bool` | Whether to perform data collection (crawling) |
| `analyze` | `bool` | Whether to run AI analysis |
| `push` | `bool` | Whether to send notifications |
| `report_mode` | `str` | Report mode override: `daily`, `current`, or `incremental` |
| `ai_mode` | `str` | AI mode override: `follow_report`, `daily`, `current`, or `incremental` |
| `once_analyze` | `bool` | Whether AI analysis should execute only once per day in this period |
| `once_push` | `bool` | Whether notification push should execute only once per day in this period |
| `period_key` | `str` | Unique identifier for the current time period (e.g., `"evening_summary"`) |
| `period_name` | `str` | Human-readable period name (optional) |
| `day_plan` | `str` | Day plan identifier (e.g., `"all_day"`) |
| `frequency_file`| `str` | Path to a specific keyword file for this period |

Sources: [trendradar/core/scheduler.py:17-33]()

---

## Configuration Structure

### config.yaml Schedule Section

The master switch and preset selection are defined in `config.yaml`. The loader supports environment variable overrides for these settings.

```yaml
schedule:
  enabled: true                         # Master switch
  preset: "morning_evening"             # Preset template name from timeline.yaml
```

Sources: [trendradar/core/loader.py:107-125]()

### timeline.yaml Structure

The `timeline.yaml` file defines presets and custom schedules. It uses a three-tier model: `periods` -> `day_plans` -> `week_map`.

- **Periods**: Named blocks of time with specific behavior flags.
- **Day Plans**: A sequence of period keys to be evaluated for a specific type of day.
- **Week Map**: Mapping of ISO weekdays (1-7) to day plan keys.

Sources: [config/timeline.yaml:107-209](), [trendradar/core/scheduler.py:124-138]()

---

## Schedule Resolution Process

### Resolution Logic

The `Scheduler.resolve()` method determines the active configuration based on the system time and configured timezone.

### Diagram: Schedule Resolution Flow
```mermaid
graph TD
    Start["Scheduler.resolve()"] --> CheckEnabled{"Is enabled?"}
    CheckEnabled -- "No" --> ReturnDefaults["Return Default Schedule<br/>(collect=True, analyze=True, push=True)"]
    CheckEnabled -- "Yes" --> GetTime["Get Current Time (Configured TZ)"]
    
    GetTime --> MapWeekday["Map Weekday to DayPlan<br/>(week_map)"]
    MapWeekday --> FindPeriod["Find Active Period in DayPlan<br/>(_find_active_period)"]
    
    FindPeriod --> MergeConfig["Merge Period Config with Defaults<br/>(_merge_with_default)"]
    MergeConfig --> BuildResolved["Create ResolvedSchedule Object"]
    
    BuildResolved --> ReturnResolved["Return ResolvedSchedule"]
```

Sources: [trendradar/core/scheduler.py:102-188]()

### Time Range Resolution

The scheduler supports cross-midnight periods (e.g., `22:00-07:00`). If multiple periods overlap, the system applies conflict resolution based on order or overlap strategy.

Sources: [trendradar/core/scheduler.py:35-46](), [trendradar/core/scheduler.py:102-206]()

---

## Execution Tracking System

### Once-Per-Day Mechanism

To prevent redundant AI analysis or notifications in high-frequency cron environments, TrendRadar tracks execution status in a database.

### Diagram: Execution Tracking Flow
```mermaid
sequenceDiagram
    participant M as __main__.py
    participant S as Scheduler
    participant ST as StorageManager
    participant DB as SQLite / Remote S3

    M->>S: resolve()
    S-->>M: ResolvedSchedule(once_analyze=True)
    
    M->>S: already_executed(period_key, "analyze", date)
    S->>ST: has_period_executed(date, period_key, "analyze")
    ST->>DB: SELECT FROM period_executions
    DB-->>S: Result (True/False)
    S-->>M: already_executed?
    
    alt Not Executed
        M->>M: _run_ai_analysis()
        M->>S: record_execution(period_key, "analyze", date)
        S->>ST: record_period_execution(date, period_key, "analyze")
        ST->>DB: INSERT INTO period_executions
        ST->>DB: _upload_sqlite() (If Remote)
    else Already Executed
        M->>M: Skip Analysis
    end
```

Sources: [trendradar/core/scheduler.py:35-46](), [trendradar/core/scheduler.py:102-188]()

### Storage Schema

Execution records are persisted in the `period_executions` table. In remote storage mode, the database is synchronized to S3-compatible storage after every successful record to ensure persistence across ephemeral GitHub Action runs.

Sources: [trendradar/core/scheduler.py:35-46]()

---

## Integration with Main Pipeline

The execution engine uses the `ResolvedSchedule` at multiple checkpoints to gate execution.

### Execution Gate Logic

| Gate | Code Location | Condition |
| :--- | :--- | :--- |
| **Collection Gate** | `trendradar/__main__.py` | `if not schedule.collect: return None` |
| **AI Analysis Gate** | `trendradar/__main__.py` | `if not schedule.analyze: return None` |
| **Notification Gate** | `trendradar/__main__.py` | `if not schedule.push: return False` |

Sources: [trendradar/core/scheduler.py:102-188]()

### Natural Language to Code Entity Mapping

### Diagram: Natural Language Space to Code Entity Space Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        T1["TimeWindows"]
        T2["OnceADayPush"]
        T3["WeekendMode"]
    end

    subgraph "CodeEntitySpace"
        C1["Scheduler.resolve()"]
        C2["ResolvedSchedule.once_push"]
        C3["timeline.yaml -> week_map"]
        C4["period_executions table"]
    end

    T1 --> C1
    T2 --> C2
    T2 --> C4
    T3 --> C3
```

Sources: [trendradar/core/scheduler.py:17-33](), [trendradar/core/scheduler.py:124-138]()

---

## Schedule Status Inspection

Users can verify the resolved schedule for the current moment using command-line inspection flags. This invokes diagnostic status logic which creates a dry-run context to print the active flags and timeline mapping.

Sources: [trendradar/core/scheduler.py:102-188]()

---

# Page: AI Integration

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trendradar/ai/__init__.py](trendradar/ai/__init__.py)
- [trendradar/ai/analyzer.py](trendradar/ai/analyzer.py)
- [trendradar/ai/formatter.py](trendradar/ai/formatter.py)

</details>



## Purpose and Scope

This document serves as the parent overview for TrendRadar's AI-powered capabilities, including news analysis, translation, model configuration via LiteLLM, and smart filtering. TrendRadar leverages large language models to extract structured insights, translate reports, and filter news items based on user-defined interests.

Because this is a parent page, it provides a high-level architectural view of how the AI subsystems interact with the core application. For detailed implementation guides, configuration parameters, and prompt customizations, please refer to the child pages:
- [AI Analysis Push](#4.1)
- [AI Translation](#4.2)
- [AI Provider Configuration](#4.3)
- [AI Smart Filtering](#4.4)

---

## Shared AI Architecture and Model Gateway

TrendRadar uses a unified AI gateway built around LiteLLM (`AIClient` [trendradar/ai/client.py:15-121]()). This allows the system to seamlessly communicate with over 100 LLM providers (OpenAI, DeepSeek, Anthropic, Ollama, etc.) using a single configuration schema defined in `config.yaml` and loaded via `_load_ai_config()` [trendradar/core/loader.py:261-282]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserConfig["User Configuration\nconfig.yaml / ai section"]
        EnvVars["Environment Variables\nAI_API_KEY / AI_MODEL"]
    end

    subgraph "Code Entity Space"
        Loader["_load_ai_config()\ntrendradar/core/loader.py:261"]
        Client["AIClient\ntrendradar/ai/client.py:15"]
        Analyzer["AIAnalyzer\ntrendradar/ai/analyzer.py:75"]
        Translator["AITranslator\ntrendradar/ai/translator.py"]
        Filter["AIFilterPipeline\ntrendradar/ai/filter_pipeline.py:10"]
        LiteLLM["litellm.completion()"]
    end

    UserConfig --> Loader
    EnvVars --> Loader
    Loader --> Client
    Client --> Analyzer
    Client --> Translator
    Client --> Filter
    Analyzer --> LiteLLM
    Translator --> LiteLLM
    Filter --> LiteLLM
```

**Diagram: Unified AI Gateway Architecture**

Sources: [trendradar/core/loader.py:261-282](), [trendradar/ai/client.py:15-121](), [trendradar/ai/analyzer.py:75-115]()

---

## 4.1 AI Analysis Push

The AI analysis subsystem processes collected hotlists and RSS feeds to generate synthesized intelligence reports. Managed by `AIAnalyzer` [trendradar/ai/analyzer.py:75](), it constructs prompts using templates (such as `ai_analysis_prompt.txt`), sends requests through the `AIClient` [trendradar/ai/client.py:15](), and parses the output into structured sections like core trends, controversy, weak signals, and strategy recommendations (`AIAnalysisResult` [trendradar/ai/analyzer.py:34-64]()).

Formatted outputs are rendered for various notification channels using specialized formatters in `trendradar/ai/formatter.py`. For details on quotas, prompt customization, and output rendering, see [AI Analysis Push](#4.1).

Sources: [trendradar/ai/analyzer.py:34-115](), [trendradar/ai/formatter.py:1-20]()

---

## 4.2 AI Translation

TrendRadar provides built-in translation capabilities via `AITranslator` [trendradar/ai/translator.py]() to convert aggregated news titles, summaries, and entire report blocks into target languages (e.g., English, Traditional Chinese). It batches items to optimize token usage and respects custom prompt directives to preserve technical terms and markdown structure.

For details on language configuration, prompt templates, and batch processing behavior, see [AI Translation](#4.2).

Sources: [trendradar/ai/translator.py:1-50]()

---

## 4.3 AI Provider Configuration

Configuring AI backends is centralized under the `ai` block in `config.yaml`. The system supports custom API base endpoints (`api_base`), timeout values, maximum token limits, and robust fallback chains (`fallback_models`) handled directly by `AIClient` [trendradar/ai/client.py:15-121]().

For a complete guide to configuring model names (e.g., `deepseek/deepseek-chat`), API keys, and endpoints across different providers, see [AI Provider Configuration](#4.3).

Sources: [trendradar/ai/client.py:15-121](), [trendradar/core/loader.py:261-282]()

---

## 4.4 AI Smart Filtering

Beyond simple keyword matching, TrendRadar features an AI smart filtering pipeline (`AIFilterPipeline` [trendradar/ai/filter_pipeline.py:10]()). This pipeline evaluates incoming news against user-defined interest profiles stored in `ai_interests.txt`, extracts semantic tags, scores relevance, and automatically falls back to standard keyword filters if the LLM service is unavailable or rate-limited.

For details on interest file configuration, scoring thresholds, and the fallback mechanism, see [AI Smart Filtering](#4.4).

Sources: [trendradar/ai/filter_pipeline.py:1-40]()

---

# Page: AI Analysis Push

# AI Analysis Push

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/ai_analysis_prompt.txt](config/ai_analysis_prompt.txt)
- [trendradar/ai/analyzer.py](trendradar/ai/analyzer.py)
- [trendradar/ai/formatter.py](trendradar/ai/formatter.py)
- [trendradar/ai/prompt_loader.py](trendradar/ai/prompt_loader.py)

</details>



This page documents the AI-powered analysis feature that generates deep insights from trending news and RSS content. The AI analysis module uses large language models via a unified LiteLLM client to analyze trending patterns, sentiment, cross-platform correlations, trajectory metrics, and standalone feed summaries.

---

## Purpose and Scope

The AI Analysis Push feature enables TrendRadar to:
- Generate intelligent, structured summaries of trending topics across multiple platforms.
- Detect sentiment patterns, public controversies, and emotional spectrums.
- Identify cross-platform correlations, signal detection, and weak signals using trajectory data.
- Enforce strict token and news quotas via `MAX_NEWS_FOR_ANALYSIS` [trendradar/ai/analyzer.py:108]().
- Produce standalone summaries for unfiltered platform or RSS data sources [trendradar/ai/analyzer.py:111]().
- Format and push analysis results to multiple notification channels (Feishu, WeWork, Telegram, Slack, etc.) [trendradar/ai/formatter.py:1-220]().

**Sources:** [trendradar/ai/analyzer.py:1-64](), [config/ai_analysis_prompt.txt:1-186]()

---

## System Architecture and Execution Flow

The analysis pipeline bridges natural language processing prompts with concrete Python classes and methods in the `trendradar.ai` package. 

```mermaid
flowchart TB
    subgraph "Natural Language & Configuration Space"
        PromptTemplate["ai_analysis_prompt.txt<br/>[system] & [user] templates"]
        PromptVars["Dynamic Variables<br/>{language}, {news_content}, {rss_content}"]
    end

    subgraph "Code Entity Space"
        Scheduler["ScheduleResolver.resolve()<br/>(timeline.yaml)"]
        AnalyzerClass["AIAnalyzer.analyze()<br/>[trendradar/ai/analyzer.py:120]"]
        ClientClass["AIClient<br/>[trendradar/ai/client.py]"]
        ResultDataclass["AIAnalysisResult<br/>[trendradar/ai/analyzer.py:34]"]
        Formatter["trendradar.ai.formatter<br/>render_ai_analysis_xxx()"]
    end

    PromptTemplate --> AnalyzerClass
    PromptVars --> AnalyzerClass
    Scheduler --> AnalyzerClass
    AnalyzerClass --> ClientClass
    ClientClass --> ResultDataclass
    ResultDataclass --> Formatter
```
**Sources:** [trendradar/ai/analyzer.py:34-143](), [trendradar/ai/prompt_loader.py:16-56]()

---

## Quota Control and Data Preparation

The `AIAnalyzer` implements strict news limits and priority sorting before dispatching payloads to the large language model.

```mermaid
flowchart TB
    subgraph "Data Inputs"
        RawStats["stats: List[Dict]<br/>(Hotlist Items)"]
        RawRSS["rss_stats: List[Dict]<br/>(RSS Items)"]
        Standalone["standalone_data: Dict"]
    end

    subgraph "AIAnalyzer Code Space"
        PrepMethod["AIAnalyzer._prepare_news_content()<br/>[trendradar/ai/analyzer.py]"]
        QuotaLimit["max_news = analysis_config.get('MAX_NEWS_FOR_ANALYSIS', 50)<br/>[trendradar/ai/analyzer.py:108]"]
        HotlistPriority["Prioritize Hotlist Items"]
        RSSPriority["Fill remaining slots with RSS Items"]
        TrajectoryFormat["Format Ranks & Trajectories:<br/>Rank(Time)->Rank(Time)"]
    end

    RawStats --> PrepMethod
    RawRSS --> PrepMethod
    Standalone --> PrepMethod
    PrepMethod --> QuotaLimit
    QuotaLimit --> HotlistPriority
    HotlistPriority --> RSSPriority
    RSSPriority --> TrajectoryFormat
```

- **Quota Enforcement**: The total number of items sent for analysis is bounded by `MAX_NEWS_FOR_ANALYSIS` (default `50`) [trendradar/ai/analyzer.py:108]().
- **Priority Queue**: Hotlist items take primary allocation, while RSS items consume the remaining capacity [trendradar/ai/analyzer.py:169-170]().
- **Trajectory Encoding**: Historical rank changes are serialized into a timeline format (e.g., `1(09:30)→2(10:00)`) to assist the model in detecting sudden spikes or decay [config/ai_analysis_prompt.txt:48-61]().

**Sources:** [trendradar/ai/analyzer.py:108-170](), [config/ai_analysis_prompt.txt:48-61]()

---

## Prompt Customization and Template Loading

Prompt templates are managed externally in the `config/` directory and loaded at runtime via `load_prompt_template` [trendradar/ai/prompt_loader.py:16-56]().

### Template Structure (`ai_analysis_prompt.txt`)
The prompt file uses `[system]` and `[user]` demarcation blocks to separate persona instructions from runtime data injection [config/ai_analysis_prompt.txt:23-146]().

| Block | Role | Code Handler |
|---|---|---|
| `[system]` | Defines the AI persona (e.g., Senior OSINT Analyst), mental models, signal detection heuristics, and strict JSON output formatting rules. | `load_prompt_template()` [trendradar/ai/prompt_loader.py:16-56]() |
| `[user]` | Contains placeholders for report metadata, keywords, hotlist content, RSS content, and standalone feeds. | `AIAnalyzer.analyze()` [trendradar/ai/analyzer.py:184-198]() |

**Sources:** [config/ai_analysis_prompt.txt:23-186](), [trendradar/ai/prompt_loader.py:16-56]()

---

## Output Sections and Result Dataclass

The AI model's JSON response is parsed into the `AIAnalysisResult` dataclass, which defines 6 structured core analysis sections [trendradar/ai/analyzer.py:34-44]():

| Section Name | Dataclass Field | Description | Length Limit |
|---|---|---|---|
| 核心热点态势 | `core_trends` | Macro-trends, cross-platform resonance, and dominant narratives. | 200 chars [config/ai_analysis_prompt.txt:105] |
| 舆论风向争议 | `sentiment_controversy` | Sentiment spectrum, cognitive clashes, and core conflicts. | 100 chars [config/ai_analysis_prompt.txt:111] |
| 异动与弱信号 | `signals` | Trajectory anomalies (sudden spikes, re-entries, platform temperature differentials). | 150 chars [config/ai_analysis_prompt.txt:116] |
| RSS深度洞察 | `rss_insights` | Hard technical details and expert perspectives from RSS feeds. | 100 chars [config/ai_analysis_prompt.txt:124] |
| 研判策略建议 | `outlook_strategy` | Forward-looking predictions and actionable guidance categorized by role. | Variable [config/ai_analysis_prompt.txt:132] |
| 独立展示区概括 | `standalone_summaries` | Dictionary mapping source identifiers to per-source summaries (`Dict[str, str]`). | 100 chars/source [config/ai_analysis_prompt.txt:139] |

**Sources:** [trendradar/ai/analyzer.py:34-64](), [config/ai_analysis_prompt.txt:103-145]()

---

## Formatting and Pushing Results

Once `AIAnalysisResult` is populated, the `trendradar.ai.formatter` module transforms the fields into channel-specific markup [trendradar/ai/formatter.py:1-220]():

- **Text Normalization**: `_format_list_content` normalizes numbering, appends missing newlines, and guards against broken markdown sequences [trendradar/ai/formatter.py:18-65]().
- **Markdown Channels (Feishu, WeWork, Slack, ntfy)**: Rendered via `render_ai_analysis_markdown` and `render_ai_analysis_feishu`, ensuring HTML entity escaping for source brackets (`&#91;`, `&#93;`) to prevent CommonMark reference link collisions [trendradar/ai/formatter.py:88-151]().
- **DingTalk**: Rendered with heading level 3 (`###`) and 4 (`####`) markdown tags [trendradar/ai/formatter.py:153-195]().
- **Plain Text**: Rendered with bracketed headers for text-only notification channels [trendradar/ai/formatter.py:197-228]().

**Sources:** [trendradar/ai/formatter.py:18-228]()

---

# Page: AI Translation

# AI Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/ai_translation_prompt.txt](config/ai_translation_prompt.txt)
- [trendradar/ai/filter.py](trendradar/ai/filter.py)
- [trendradar/ai/translator.py](trendradar/ai/translator.py)
- [trendradar/crawler/rss/fetcher.py](trendradar/crawler/rss/fetcher.py)
- [trendradar/notification/dispatcher.py](trendradar/notification/dispatcher.py)
- [trendradar/storage/base.py](trendradar/storage/base.py)

</details>



## Purpose and Scope

This page documents TrendRadar's AI-powered translation feature, which automatically translates push notification content into a target language before delivery. AI Translation operates within the `NotificationDispatcher` and utilizes the `AITranslator` class to process content in batches [trendradar/notification/dispatcher.py:73-100](). This feature allows users to receive news updates in their preferred language regardless of the source language.

**Key Capabilities:**
- **Batch Processing:** Groups multiple news titles into single API calls to minimize latency and costs [trendradar/notification/dispatcher.py:162-172]().
- **Multi-Region Scope:** Supports selective translation of Hotlists, RSS feeds, and Standalone display regions [trendradar/ai/translator.py:51-55]().
- **Prompt-Driven:** Uses customizable system and user prompts to ensure translation quality and format preservation [trendradar/ai/translator.py:59-64]().
- **LiteLLM Integration:** Leverages the `AIClient` wrapper for compatibility with over 100 AI providers [trendradar/ai/translator.py:6-7]().

Sources: [trendradar/notification/dispatcher.py:73-100](), [trendradar/ai/translator.py:6-55]()

---

## Technical Architecture

The translation logic is decoupled from the news crawling and analysis phases. It is triggered just before the final notification dispatch.

### Code Entity Relationship

```mermaid
classDiagram
    class NotificationDispatcher {
        +AITranslator translator
        +translate_content(report_data, rss_items, ...)
        +dispatch_all()
    }
    class AITranslator {
        +AIClient client
        +str target_language
        +dict scope
        +translate_batch(texts)
        - _format_batch_content(texts)
        - _parse_batch_response(response, expected_count)
    }
    class AIClient {
        +chat(messages)
    }
    class BatchTranslationResult {
        +List~TranslationResult~ results
        +int success_count
        +str raw_response
    }

    NotificationDispatcher --> AITranslator : uses
    AITranslator --> AIClient : uses
    AITranslator ..> BatchTranslationResult : returns
```
Sources: [trendradar/notification/dispatcher.py:43-71](), [trendradar/ai/translator.py:37-64]()

### Data Flow: Natural Language to Code Entity

This diagram illustrates how a raw news title is processed through the system's translation entities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawTitle["'字节跳动发布大模型' (CN)"]
        TargetLang["'English'"]
    end

    subgraph "CodeEntitySpace"
        Dispatcher["NotificationDispatcher.translate_content()"]
        Translator["AITranslator.translate_batch()"]
        Client["AIClient.chat()"]
        Prompt["ai_translation_prompt.txt"]
    end

    RawTitle --> Dispatcher
    TargetLang --> Dispatcher
    Dispatcher -->|ExtractTitles| Translator
    Prompt -->|LoadTemplate| Translator
    Translator -->|FormatNumberedList| Client
    Client -->|LiteLLMCall| AIResponse["'ByteDance releases LLM'"]
    AIResponse -->|ParseAndBackfill| Dispatcher
```
Sources: [trendradar/notification/dispatcher.py:113-160](), [trendradar/ai/translator.py:165-181]()

---

## Batch Processing Strategy

To optimize performance, `NotificationDispatcher` collects titles from all enabled display regions and passes them to `AITranslator` [trendradar/notification/dispatcher.py:113-157]().

1.  **Collection:** Titles are gathered from `report_data` (stats and new_titles), `rss_items`, `rss_new_items`, and `standalone_data` [trendradar/notification/dispatcher.py:118-157]().
2.  **Batching:** The system uses `BATCH_SIZE` (default 100) and `BATCH_INTERVAL` (default 2s) to group titles, preventing API rate limiting and excessive token overhead [trendradar/notification/dispatcher.py:163-166]().
3.  **Formatting:** Titles are formatted as a numbered list before being sent to the AI to ensure the response can be accurately mapped back to the original items [trendradar/ai/translator.py:167-172]().
4.  **Backfilling:** Once the AI returns the translated list, the `NotificationDispatcher` uses recorded index locations to swap original titles with translated ones in the data structure [trendradar/notification/dispatcher.py:189-215]().

Sources: [trendradar/notification/dispatcher.py:113-166](), [trendradar/ai/translator.py:165-199]()

---

## Configuration

AI Translation is configured via the `AI_TRANSLATION` block in `config.yaml`.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `ENABLED` | bool | Master toggle for the translation feature [trendradar/ai/translator.py:52](). |
| `LANGUAGE` | str | The target language (e.g., "English", "Japanese") [trendradar/ai/translator.py:53](). |
| `SCOPE` | dict | Map of regions to translate: `HOTLIST`, `RSS`, `STANDALONE` [trendradar/ai/translator.py:54](). |
| `BATCH_SIZE` | int | Number of titles per API request (default: 100) [trendradar/notification/dispatcher.py:164](). |
| `BATCH_INTERVAL` | int | Seconds to wait between batches (default: 2) [trendradar/notification/dispatcher.py:165](). |
| `PROMPT_FILE` | str | Filename of the prompt template in the config directory [trendradar/ai/translator.py:61](). |

Sources: [trendradar/ai/translator.py:48-64](), [trendradar/notification/dispatcher.py:163-166]()

---

## Prompt Engineering

The system uses a specific prompt template (`config/ai_translation_prompt.txt`) to guide the AI. The prompt is split into `[system]` and `[user]` roles [config/ai_translation_prompt.txt:14-30]().

**Key Requirements in Default Prompt:**
- **Strict Format:** AI must preserve numbering and order [config/ai_translation_prompt.txt:21]().
- **Language Purity:** No "Original + Translation" mixed output; only the target language is allowed [config/ai_translation_prompt.txt:23]().
- **Completeness:** Every item in the list must be checked and translated if it doesn't match the target language [config/ai_translation_prompt.txt:22]().

**Variables:**
- `{target_language}`: Replaced by the `LANGUAGE` config [trendradar/ai/translator.py:171]().
- `{content}`: Replaced by the numbered list of titles [trendradar/ai/translator.py:172]().

Sources: [config/ai_translation_prompt.txt:1-30](), [trendradar/ai/translator.py:165-172]()

---

## Error Handling and Debugging

The translation module is designed to be resilient:
- **Empty Content:** If no titles are found for translation, the process skips gracefully [trendradar/notification/dispatcher.py:158-160]().
- **AI Failure:** If an API call fails, the system logs the error and falls back to the original untranslated text for that batch to ensure notifications are still sent [trendradar/ai/translator.py:196-205]().
- **Parsing Robustness:** The parser is designed to handle cases where the AI might return slightly malformed lists or different item counts than expected [trendradar/ai/translator.py:186-188]().

Sources: [trendradar/notification/dispatcher.py:158-160](), [trendradar/ai/translator.py:186-205]()

---

# Page: AI Provider Configuration

# AI Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.en.yaml](config/config.en.yaml)
- [config/config.yaml](config/config.yaml)
- [tests/test_ai_extra_params.py](tests/test_ai_extra_params.py)
- [trendradar/ai/client.py](trendradar/ai/client.py)

</details>



This page documents how to configure AI model providers for TrendRadar's AI Analysis and AI Translation features. Both features share the same AI provider configuration defined in the `ai` section of `config.yaml` and managed via LiteLLM [trendradar/ai/client.py:5-7]().

**Scope**: This page covers AI model provider setup, LiteLLM integration, authentication, retry mechanisms, custom endpoints, and advanced parameter forwarding. For AI Analysis feature configuration, see [4.1 AI Analysis Push](). For translation-specific settings, see [4.2 AI Translation]().

---

## LiteLLM Unified Interface

TrendRadar uses **LiteLLM** as a unified client library to connect to 100+ AI providers through a standardized interface [trendradar/ai/client.py:5-7](). This design allows switching between providers (DeepSeek, OpenAI, Google Gemini, Anthropic Claude, local Ollama, etc.) with minimal configuration changes.

### Architecture: Natural Language to Code Entity Mapping

The following diagram bridges user configuration concepts to the underlying Python classes and functions in `trendradar/ai/client.py`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserConfig["User Configuration (YAML/Env)"] --> ProviderSelection["Model Provider Selection & Fallbacks"]
    end
    
    subgraph "Code Entity Space"
        AIClientInit["AIClient.__init__() trendradar/ai/client.py:18-51"] --> AIClientChat["AIClient.chat() trendradar/ai/client.py:52-114"]
        AIClientChat --> LiteLLMCompletion["litellm.completion() trendradar/ai/client.py:104"]
        AIClientInit --> ValidateConf["AIClient.validate_config() trendradar/ai/client.py:116-134"]
    end
    
    ProviderSelection --> AIClientInit
```

**Key Design Principle**: All AI features consume a unified configuration dictionary instantiated by `AIClient` [trendradar/ai/client.py:15-17](). This ensures consistent provider settings across all analysis and translation pipelines.

**Sources**: [trendradar/ai/client.py:15-133]()

---

## Core Configuration Parameters

The `ai` section in `config.yaml` defines shared parameters for all AI features. These are mapped to `AIClient` attributes during initialization [trendradar/ai/client.py:35-44]().

| Parameter | Type | Description | Default | Environment Variable |
|-----------|------|-------------|---------|---------------------|
| `MODEL` | string | Provider and model name in LiteLLM format | `"deepseek/deepseek-chat"` | `AI_MODEL` |
| `API_KEY` | string | API authentication key | `""` | `AI_API_KEY` |
| `API_BASE` | string | Custom API endpoint URL (optional) | `""` | `AI_API_BASE` |
| `TIMEOUT` | int | Request timeout in seconds | `120` | `AI_TIMEOUT` |
| `TEMPERATURE` | float | Sampling temperature (0.0-2.0) | `1.0` | N/A |
| `MAX_TOKENS` | int | Maximum tokens to generate (0=disabled) | `5000` | N/A |
| `NUM_RETRIES` | int | Number of retry attempts on failure | `2` | N/A |
| `FALLBACK_MODELS` | list | Backup models to try if primary fails | `[]` | N/A |
| `EXTRA_PARAMS` | dict | Additional keyword arguments passed to LiteLLM | `{}` | N/A |

**Configuration Example**:

```yaml
ai:
  model: "deepseek/deepseek-chat"
  api_key: ""                       # Fallbacks to AI_API_KEY env var
  api_base: ""                      # Leave empty for default provider endpoint
  timeout: 120
  temperature: 1.0
  max_tokens: 5000
  num_retries: 2
  fallback_models: []
  extra_params: {}
```

**Sources**: [config/config.yaml:1-196](), [trendradar/ai/client.py:35-50]()

---

## Provider Format and Examples

LiteLLM uses the format `provider/model_name` to identify which API to call. The provider prefix determines the authentication method, request format, and endpoint routing.

### Provider Examples Table

| Provider | Model String Example | API Key Source | Notes |
|----------|---------------------|----------------|-------|
| **DeepSeek** | `deepseek/deepseek-chat` | DeepSeek API key | Cost-effective, recommended default |
| **OpenAI** | `openai/gpt-4o` | OpenAI API key | Requires appropriate temperature settings |
| **Google Gemini** | `gemini/gemini-2.5-flash` | Google AI API key | Fast processing tier |
| **Anthropic** | `anthropic/claude-3-5-sonnet` | Anthropic API key | Strong reasoning capabilities |
| **Ollama** | `ollama/llama3` | N/A (local) | Requires local Ollama service |

**Validation**: The `AIClient.validate_config()` method ensures the model string follows the `provider/model` format by checking for the `/` separator [trendradar/ai/client.py:129-131]().

**Sources**: [trendradar/ai/client.py:116-133]()

---

## Custom Endpoints and Extra Parameters

The `API_BASE` parameter allows connecting to **any OpenAI-compatible API**, including self-hosted gateways or proxies. Furthermore, `EXTRA_PARAMS` permits forwarding supplemental configuration headers and parameters (such as `top_p`, `presence_penalty`, or `extra_headers`) directly to LiteLLM [trendradar/ai/client.py:43-50]() without overriding core request parameters [trendradar/ai/client.py:102-105]().

### Request Parameter Assembly Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        ConfigExtra["Extra Parameters & Custom Headers in YAML"] --> RequestPayload["LiteLLM Completion Payload"]
    end
    
    subgraph "Code Entity Space"
        InitExtra["self.extra_params trendradar/ai/client.py:44"] --> MergeLogic["{**self.extra_params, **kwargs} trendradar/ai/client.py:99"]
        MergeLogic --> GuardCheck["key not in params check trendradar/ai/client.py:100"]
        GuardCheck --> CallCompletion["completion(**params) trendradar/ai/client.py:104"]
        UnitTest["AIExtraParamsTests tests/test_ai_extra_params.py:15-152"] -.validates.-> MergeLogic
    end
    
    RequestPayload --> InitExtra
```

**Implementation Details**:
- Non-dictionary values supplied to `EXTRA_PARAMS` are ignored with a warning message [trendradar/ai/client.py:45-50]().
- Core parameters (`model`, `messages`, `temperature`, `timeout`, `num_retries`) cannot be overwritten by `EXTRA_PARAMS` [trendradar/ai/client.py:99-102]().

**Sources**: [trendradar/ai/client.py:35-50](), [trendradar/ai/client.py:99-105](), [tests/test_ai_extra_params.py:15-151]()

---

## Environment Variable Override

Environment variables take precedence over configuration file values, enabling secure credential management in containerized or CI/CD deployments.

### Supported Environment Variables

| Environment Variable | Overrides | Type | Example |
|---------------------|-----------|------|---------|
| `AI_MODEL` | `ai.model` | string | `"openai/gpt-4o"` |
| `AI_API_KEY` | `ai.api_key` | string | `"sk-proj-abc123..."` |
| `AI_API_BASE` | `ai.api_base` | string | `"https://api.openai.com/v1"` |
| `AI_TIMEOUT` | `ai.timeout` | int | `180` |

**Implementation**: `AIClient` reads `API_KEY` with a fallback to `os.environ.get("AI_API_KEY", "")` [trendradar/ai/client.py:36]().

**Sources**: [trendradar/ai/client.py:35-37]()

---

## Retry and Fallback Mechanisms

TrendRadar implements error resilience via automatic retries and fallback models configured through LiteLLM.

- **`NUM_RETRIES`**: Specifies how many times LiteLLM should retry failed requests [trendradar/ai/client.py:41]().
- **`FALLBACK_MODELS`**: A list of alternative model identifiers evaluated sequentially if the primary model invocation fails [trendradar/ai/client.py:42]().

**Implementation**: Both properties are injected into the parameters passed to `litellm.completion()` [trendradar/ai/client.py:76](), [trendradar/ai/client.py:93-94]().

**Sources**: [trendradar/ai/client.py:41-42](), [trendradar/ai/client.py:76](), [trendradar/ai/client.py:93-94]()

---

## Configuration Validation

Before initiating network calls, `AIClient.validate_config()` performs programmatic checks to prevent malformed requests [trendradar/ai/client.py:116-133]().

**Validation Checks**:
1. **Model Presence**: Ensures `self.model` is not empty [trendradar/ai/client.py:123-124]().
2. **API Key Presence**: Verifies that `self.api_key` is supplied [trendradar/ai/client.py:126-127]().
3. **Format Integrity**: Confirms that the model string contains the required `/` delimiter separating the provider and model name [trendradar/ai/client.py:129-131]().

**Sources**: [trendradar/ai/client.py:116-133]()

---

# Page: AI Smart Filtering

# AI Smart Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/ai_filter/extract_prompt.txt](config/ai_filter/extract_prompt.txt)
- [config/ai_filter/prompt.txt](config/ai_filter/prompt.txt)
- [config/ai_filter/update_tags_prompt.txt](config/ai_filter/update_tags_prompt.txt)
- [config/ai_interests.txt](config/ai_interests.txt)
- [config/custom/ai/.gitkeep](config/custom/ai/.gitkeep)
- [config/custom/keyword/.gitkeep](config/custom/keyword/.gitkeep)
- [trendradar/ai/filter_pipeline.py](trendradar/ai/filter_pipeline.py)
- [trendradar/storage/ai_filter_schema.sql](trendradar/storage/ai_filter_schema.sql)

</details>



The AI Smart Filtering system provides a natural language interface for news classification within TrendRadar. Unlike traditional keyword matching, which relies on exact string overlaps, the AI Smart Filtering pipeline uses Large Language Models (LLMs) to understand the semantic context of user interests and map heterogeneous news titles from hotlists and RSS feeds to structured categories.

## 1. Overview and Configuration

The filtering logic is driven by a natural language description file, typically `config/ai_interests.txt`. Users describe their interests in plain text (e.g., focusing on AI models, chips, and autonomous driving) [config/ai_interests.txt:9-27](). 

### Configuration Parameters
The behavior of the filter is controlled via the `AI_FILTER` section in `config.yaml`:
*   **BATCH_SIZE**: Number of news titles sent to the LLM in a single request (default: 200) [trendradar/ai/filter_pipeline.py:85-86]().
*   **INTERESTS_FILE**: The target description file [trendradar/ai/filter_pipeline.py:79-80]().
*   **PROMPT_FILE**: The template used for batch classification [trendradar/ai/filter_pipeline.py:88]().
*   **EXTRACT_PROMPT_FILE**: The template used for extracting tags from natural language [trendradar/ai/filter_pipeline.py:89]().

Sources: [config/ai_interests.txt:1-33](), [trendradar/ai/filter_pipeline.py:20-90]()

---

## 2. Technical Pipeline

The `AIFilterPipeline` class orchestrates a multi-stage process: interest hash computation, tag synchronization, pending news collection, batch classification, and database persistence [trendradar/ai/filter_pipeline.py:64-74]().

### Stage A: Interest & Tag Extraction
When the system detects a change in the hash of the interests file [trendradar/ai/filter_pipeline.py:105-116](), it initiates tag management:
1.  The `AIFilter.load_interests_content` function reads the raw text file [trendradar/ai/filter_pipeline.py:92]().
2.  The LLM uses `config/ai_filter/extract_prompt.txt` to produce a structured JSON list of tags and descriptions if no previous tags exist [config/ai_filter/extract_prompt.txt:1-25]().
3.  If tags already exist from a previous version, `config/ai_filter/update_tags_prompt.txt` evaluates a change ratio and decides whether to keep, add, or remove tags to maintain historical continuity [config/ai_filter/update_tags_prompt.txt:1-43]().

### Stage B: Batch Classification
Once tags are stabilized, the system processes pending news:
1.  **Collection**: `_collect_pending_news` identifies items in the database that have not been analyzed against the current interest hash [trendradar/ai/filter_pipeline.py:131-132]().
2.  **Batching**: Titles are grouped by `BATCH_SIZE` to optimize token usage [trendradar/ai/filter_pipeline.py:85-86]().
3.  **Classification**: The LLM receives the tag list and a numbered list of news titles using `config/ai_filter/prompt.txt`, returning a JSON array containing item IDs, matched tag IDs, and relevance scores [config/ai_filter/prompt.txt:1-31]().
4.  **Scoring**: The `relevance_score` (0.0 to 1.0) is stored in the `ai_filter_results` table [trendradar/storage/ai_filter_schema.sql:28-38]().

### Data Flow Diagram

The following diagram bridges the Natural Language Space to the Code Entity Space by linking configuration files and prompts to concrete Python functions and database structures.

**Title: "AI Filtering Logic Flow"**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ai_interests.txt"]
        B["extract_prompt.txt"]
        C["prompt.txt"]
    end

    subgraph "CodeEntitySpace"
        D["AIFilterPipeline.run()"]
        E["AIFilter.compute_interests_hash()"]
        F["AIFilter.extract_tags()"]
        G["AIFilterPipeline._classify_batches()"]
    end

    subgraph "StorageSpace"
        H[("ai_filter_tags")]
        I[("ai_filter_results")]
        J[("ai_filter_analyzed_news")]
    end

    A -- "RawText" --> E
    E -- "MD5Hash" --> D
    F -- "JSONTags" --> H
    B -- "SystemPrompt" --> F
    
    H -- "ActiveTags" --> G
    C -- "ClassificationTemplate" --> G
    
    G -- "MatchStatus" --> J
    G -- "RelevanceScore" --> I
```
Sources: [config/ai_interests.txt:9-27](), [config/ai_filter/extract_prompt.txt:1-25](), [config/ai_filter/prompt.txt:1-31](), [trendradar/ai/filter_pipeline.py:64-172](), [trendradar/storage/ai_filter_schema.sql:10-53]()

---

## 3. Storage and Persistence Schema

The AI filter utilizes three dedicated tables within the SQLite database to manage state and prevent redundant LLM calls [trendradar/storage/ai_filter_schema.sql:1-66]().

| Table Name | Purpose | Key Columns |
| :--- | :--- | :--- |
| `ai_filter_tags` | Stores extracted categories and versioning | `tag`, `description`, `priority`, `version`, `prompt_hash`, `interests_file` [trendradar/storage/ai_filter_schema.sql:10-21]() |
| `ai_filter_results` | Maps news items to matched tags | `news_item_id`, `source_type`, `tag_id`, `relevance_score`, `status` [trendradar/storage/ai_filter_schema.sql:28-38]() |
| `ai_filter_analyzed_news` | De-duplication log for analyzed items | `news_item_id`, `source_type`, `interests_file`, `prompt_hash`, `matched` [trendradar/storage/ai_filter_schema.sql:45-53]() |

The `prompt_hash` links records to a specific version of the interest file [trendradar/storage/ai_filter_schema.sql:18](). If the file content changes, the hash changes, triggering tag updates and re-evaluation of items [trendradar/ai/filter_pipeline.py:106-116]().

Sources: [trendradar/storage/ai_filter_schema.sql:1-66](), [trendradar/ai/filter_pipeline.py:106-116]()

---

## 4. Execution Logic and Fallback

The AI Filtering system complements the core keyword system by acting as a secondary or primary semantic filter.

### Pipeline Execution Flow
The pipeline execution is triggered via `AIFilterPipeline.run()` [trendradar/ai/filter_pipeline.py:64]() which coordinates:
1.  **Loading**: `load_interests_content` locates and reads the interest file [trendradar/ai/filter_pipeline.py:92]().
2.  **Tag Synchronization**: Compares `stored_hash` against `current_hash` and calls `_handle_tag_update` if mismatches occur [trendradar/ai/filter_pipeline.py:106-116]().
3.  **Collection**: Gathers unanalyzed news items while respecting freshness parameters [trendradar/ai/filter_pipeline.py:131-137]().

### Fallback to Keyword Matching and Pre-filtering
Even when AI filtering is enabled, the system uses standard parameters such as `RANK_THRESHOLD` and `MAX_NEWS_PER_KEYWORD` to prune candidate lists before sending titles to the LLM, reducing token consumption [trendradar/ai/filter_pipeline.py:46-48](). If `ai_interests.txt` is missing or empty, the pipeline aborts execution and returns an error result [trendradar/ai/filter_pipeline.py:93-94]().

### Component Interaction Diagram

**Title: "AI Filtering Component Interaction"**
```mermaid
graph LR
    subgraph "PipelineLayer"
        P["AIFilterPipeline"]
    end

    subgraph "AILayer"
        F["AIFilter"]
    end

    subgraph "StorageLayer"
        S["StorageManager"]
        DB[("ai_filter_schema.sql")]
    end

    P -- "1. run()" --> F
    P -- "2. begin_batch()" --> S
    S -- "3. SQL Operations" --> DB
    P -- "4. _build_filter_result()" --> Result["AIFilterResult"]
```
Sources: [trendradar/ai/filter_pipeline.py:20-173](), [trendradar/storage/ai_filter_schema.sql:1-66]()

---

# Page: Notification System

# Notification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trendradar/ai/filter.py](trendradar/ai/filter.py)
- [trendradar/ai/translator.py](trendradar/ai/translator.py)
- [trendradar/crawler/rss/fetcher.py](trendradar/crawler/rss/fetcher.py)
- [trendradar/notification/__init__.py](trendradar/notification/__init__.py)
- [trendradar/notification/dispatcher.py](trendradar/notification/dispatcher.py)

</details>



The Notification System is responsible for delivering processed news reports to various communication platforms and services. It handles content formatting, batch splitting, size limits enforcement, multi-account support, and delivery reliability across 9+ notification channels (`NotificationDispatcher`) [trendradar/notification/dispatcher.py:43-49]().

**Scope**: This page covers the overall notification architecture, supported channels, core sending functions, and integration points. For specific topics, see:
- Configuration details for all channels: [Multi-Channel Configuration](#5.1)
- Display regions and content ordering: [Display Regions and Content Control](#5.2)
- Message formatting and splitting: [Message Formatting and Batching](#5.3)

---

## Supported Notification Channels

TrendRadar supports multiple notification channels, each with platform-specific formatting and size constraints managed by `NotificationDispatcher` [trendradar/notification/dispatcher.py:43-49]().

| Channel | Type | Format | Max Size | Multi-Account Support |
|---------|------|--------|----------|-----------------------|
| **Feishu (飞书/Lark)** | Instant Messaging | Text/Interactive | 29KB | Yes (via `;`) [trendradar/notification/dispatcher.py:6-7]() |
| **DingTalk (钉钉)** | Instant Messaging | Markdown | 20KB | Yes (via `;`) [trendradar/notification/dispatcher.py:6-7]() |
| **WeWork (企业微信)** | Instant Messaging | Markdown/Text | 4KB | Yes (via `;`) [trendradar/notification/dispatcher.py:6-7]() |
| **Telegram** | Instant Messaging | HTML | 4KB | Yes (via `;`) [trendradar/notification/dispatcher.py:6-7]() |
| **Email** | Email | HTML File | N/A | Yes (multiple recipients) |
| **ntfy** | Mobile Push | Markdown | 3.8KB | Yes (via `;`) [trendradar/notification/dispatcher.py:6-7]() |
| **Bark** | Mobile Push (iOS) | Markdown | 3.6KB | Yes (via `;`) [trendradar/notification/dispatcher.py:6-7]() |
| **Slack** | Collaboration | mrkdwn | 4KB | Yes (via `;`) [trendradar/notification/dispatcher.py:6-7]() |
| **Generic Webhook** | Custom | JSON | 4KB | Yes (via `;`) [trendradar/notification/dispatcher.py:6-7]() |

Sources: [trendradar/notification/dispatcher.py:1-11](), [trendradar/notification/__init__.py:37-47]()

---

## Architecture Overview

Title: Notification Dispatch and Routing Architecture

```mermaid
graph TB
    subgraph "ReportSources"
        ReportData["report_data<br/>(stats, new_titles)"]
        RSSData["rss_items / rss_new_items"]
        StandaloneData["standalone_data"]
    end
    
    subgraph "NotificationOrchestrator"
        Dispatcher["NotificationDispatcher<br/>dispatcher.py"]
        Translator["AITranslator<br/>translator.py"]
        AccountRouter["parse_multi_account_config<br/>config.py"]
    end
    
    subgraph "ContentProcessing"
        Splitter["split_content_into_batches<br/>splitter.py"]
        BatchBuilder["add_batch_headers<br/>batch.py"]
    end
    
    subgraph "ChannelSenders"
        Feishu["send_to_feishu<br/>senders.py"]
        DingTalk["send_to_dingtalk<br/>senders.py"]
        WeWork["send_to_wework<br/>senders.py"]
        Telegram["send_to_telegram<br/>senders.py"]
        Email["send_to_email<br/>senders.py"]
        Ntfy["send_to_ntfy<br/>senders.py"]
        Bark["send_to_bark<br/>senders.py"]
        Slack["send_to_slack<br/>senders.py"]
        Generic["send_to_generic_webhook<br/>senders.py"]
    end
    
    ReportData --> Dispatcher
    RSSData --> Dispatcher
    StandaloneData --> Dispatcher
    
    Dispatcher --> Translator
    Translator --> AccountRouter
    AccountRouter --> Splitter
    
    Splitter --> BatchBuilder
    
    BatchBuilder --> Feishu
    BatchBuilder --> DingTalk
    BatchBuilder --> WeWork
    BatchBuilder --> Telegram
    BatchBuilder --> Email
    BatchBuilder --> Ntfy
    BatchBuilder --> Bark
    BatchBuilder --> Slack
    BatchBuilder --> Generic
```

Sources: [trendradar/notification/dispatcher.py:43-188](), [trendradar/notification/__init__.py:37-47]()

---

## Core Code Components

### Notification Dispatcher

The `NotificationDispatcher` class serves as the central hub for all outgoing messages. It manages multi-account parsing, optional AI translation, and routes data to specific sender functions [trendradar/notification/dispatcher.py:43-71]().

Key methods include:
- `translate_content`: Uses `AITranslator` to translate titles across all display regions (Hotlist, RSS, Standalone) before pushing [trendradar/notification/dispatcher.py:73-97]().
- `dispatch_all`: Iterates through enabled channels, handles multi-account splitting via `parse_multi_account_config`, and invokes sender functions [trendradar/notification/dispatcher.py:18-23]().

### Sender Functions

Each notification channel is implemented as a dedicated sender function in `trendradar/notification/senders.py`. All sender functions share a pattern that integrates content batching and size checking.

- `send_to_feishu`: Supports Card 2.0 and standard Text [trendradar/notification/__init__.py:38]()
- `send_to_dingtalk`: Markdown format with title keyword support [trendradar/notification/__init__.py:39]()
- `send_to_wework`: Markdown/Text modes, observing size limits [trendradar/notification/__init__.py:40]()
- `send_to_telegram`: HTML format with bot token/chat ID [trendradar/notification/__init__.py:41]()
- `send_to_email`: SMTP auto-config via `SMTP_CONFIGS` [trendradar/notification/__init__.py:46-47]()
- `send_to_ntfy`: Markdown, batching with reverse order for mobile [trendradar/notification/__init__.py:43]()
- `send_to_bark`: Markdown, batching with reverse order for iOS [trendradar/notification/__init__.py:44]()
- `send_to_slack`: `mrkdwn` format conversion [trendradar/notification/__init__.py:45]()
- `send_to_generic_webhook`: Custom JSON template support [trendradar/notification/dispatcher.py:34]()

Sources: [trendradar/notification/dispatcher.py:25-35](), [trendradar/notification/__init__.py:19-48]()

---

## Multi-Account and Credential Parsing

Title: Multi-Account Credential Resolution Pipeline

```mermaid
graph LR
    subgraph "ConfigurationSpace"
        Config["config.yaml"] --> Parse["parse_multi_account_config<br/>config.py"]
        Parse --> Validate["validate_paired_configs<br/>config.py"]
        Validate --> Limit["limit_accounts<br/>config.py"]
    end
    
    subgraph "ExecutionSpace"
        Limit --> Loop["NotificationDispatcher.dispatch_all<br/>dispatcher.py"]
        Loop --> S1["Account 1 Sender"]
        Loop --> S2["Account 2 Sender"]
        Loop --> S3["Account 3 Sender"]
    end
```

**Constraints**:
- **Maximum Accounts**: Controlled by `MAX_ACCOUNTS_PER_CHANNEL` (default: 3) [trendradar/notification/dispatcher.py:70]().
- **Paired Parameters**: For channels like Telegram, the number of `bot_token` entries must match the number of `chat_id` entries [trendradar/core/config.py]() (validated via `validate_paired_configs`) [trendradar/notification/dispatcher.py:22]().

Sources: [trendradar/notification/dispatcher.py:18-71](), [trendradar/core/config.py]()

---

## AI Translation Integration

The notification system can translate news titles before delivery using `AITranslator` [trendradar/ai/translator.py:37-50]().

1. **Scope Selection**: Translation can be toggled for `HOTLIST`, `RSS`, and `STANDALONE` regions [trendradar/notification/dispatcher.py:118-156]().
2. **Batch Processing**: Titles are collected and sent to the AI in batches (default size 100) to optimize API usage and speed [trendradar/notification/dispatcher.py:164-188]().
3. **Template-Based**: Uses prompt templates to instruct the AI on the target language and formatting [trendradar/ai/translator.py:60-63]().

Sources: [trendradar/notification/dispatcher.py:73-188](), [trendradar/ai/translator.py:37-63]()

---

## Content Delivery Details

### Message Batching and Splitting
Because platforms have strict size limits (e.g., 4KB for Telegram/Slack), the system uses `split_content_into_batches` to break large reports into multiple messages [trendradar/notification/__init__.py:33-35]().
- **Headers**: `add_batch_headers` adds sequence indicators (e.g., `(1/3)`) to messages [trendradar/notification/__init__.py:27]().
- **Intervals**: Batch intervals prevent triggering platform rate limits during multi-message bursts [trendradar/notification/dispatcher.py:180-181]().

### Mobile Push Optimization
For mobile-centric channels like **Bark** and **ntfy**, the dispatcher reverses the batch order. This ensures that when a user opens their notification center, the first batch (containing the summary and top news) appears prominently at the top.

### Email Delivery
The email sender uses a dictionary of `SMTP_CONFIGS` to automatically configure server settings for common providers like Gmail, QQ, and Outlook based on the sender's address [trendradar/notification/__init__.py:46-47]().

Sources: [trendradar/notification/__init__.py:19-47](), [trendradar/notification/dispatcher.py:179-181]()

---

## Related Sub-Pages

For deep technical details on specific notification components, refer to:
- [Multi-Channel Configuration](#5.1) — Detailed setup for all 9+ channels.
- [Display Regions and Content Control](#5.2) — Managing what content appears in which order.
- [Message Formatting and Batching](#5.3) — Technical implementation of splitting and formatting.

---

# Page: Multi-Channel Configuration

# Multi-Channel Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_image/feishu-bot/step1-group-settings.png](_image/feishu-bot/step1-group-settings.png)
- [_image/feishu-bot/step2-group-bot.png](_image/feishu-bot/step2-group-bot.png)
- [_image/feishu-bot/step3-custom-bot.png](_image/feishu-bot/step3-custom-bot.png)
- [_image/feishu-bot/step4-set-name.png](_image/feishu-bot/step4-set-name.png)
- [_image/feishu-bot/step5-webhook-url.png](_image/feishu-bot/step5-webhook-url.png)
- [_image/wework.png](_image/wework.png)
- [trendradar/notification/senders.py](trendradar/notification/senders.py)

</details>



This document details the configuration requirements, structure, and options for TrendRadar's notification system, which supports 9+ push channels with multi-account capabilities. This page focuses on **how to configure** each channel. For information about message formatting, batching, and size limits, see [Message Formatting and Batching](#5.3). For push timing control, see [Display Regions and Content Control](#5.2).

---

## Configuration Hierarchy

TrendRadar uses a hierarchical configuration system where environment variables override base configuration file settings. This design accommodates different deployment methods.

```mermaid
graph LR
    config_yaml["config.yaml"] -->|"Default values"| system["ConfigurationSystem"]
    env_vars["EnvironmentVariables"] -->|"Override"| system
    gh_secrets["GitHubSecrets"] -->|"Injected as env vars"| env_vars
    docker_env["docker/.env"] -->|"Mounted as env vars"| env_vars
    system --> runtime["RuntimeConfiguration"]
```
**Sources:** [.github/workflows/crawler.yml:131-168](), [docker/.env:1-97]()

**Configuration Sources:**

| Source | Priority | Use Case | Location |
|--------|----------|----------|----------|
| `config/config.yaml` | Lowest | Base configuration, local development | [.github/workflows/crawler.yml:131-135]() |
| Environment Variables | Highest | Deployment-specific overrides | System environment |
| GitHub Secrets | High (via env vars) | GitHub Actions deployment | [.github/workflows/crawler.yml:139-168]() |
| `docker/.env` | High (via env vars) | Docker deployment | [docker/.env:1-97]() |

**Sources:** [.github/workflows/crawler.yml:131-168](), [docker/.env:1-97]()

---

## Multi-Account Support Architecture

All channels except Email support multi-account configuration, allowing simultaneous push to multiple destinations per channel. The system parses these strings and iterates through each account during the notification phase via functions defined in `trendradar/notification/senders.py`.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
    nl_config["'Multiple Feishu URLs separated by semicolon'"]
    nl_pair["'Telegram Token and Chat ID pairs'"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    ce_sender["trendradar/notification/senders.py"]
    ce_feishu["send_to_feishu()"]
    ce_tg["send_to_telegram()"]
    ce_env[".env / GitHub Secrets"]
    end

    nl_config -.-> ce_env
    nl_pair -.-> ce_env
    ce_env --> ce_sender
    ce_sender --> ce_feishu
    ce_sender --> ce_tg
```
**Sources:** [docker/.env:13-53](), [trendradar/notification/senders.py:96-103]()

**Multi-Account Configuration Format:**
Multi-account support is implemented by splitting strings by the `;` character.

```bash
# docker/.env or GitHub Secrets
FEISHU_WEBHOOK_URL=url1;url2;url3
TELEGRAM_BOT_TOKEN=token1;token2
TELEGRAM_CHAT_ID=12345;67890
```

**Limits:**
- Maximum accounts per channel: Typically 3 (configurable in `config.yaml`).
- Separator: Semicolon (`;`).
- Paired configurations (Telegram, ntfy) must have equal counts.

**Sources:** [docker/.env:13-53](), [trendradar/notification/senders.py:96-103]()

---

## Channel-Specific Configuration

### Feishu (飞书 / Lark)

Feishu supports both standard webhooks and Interactive Cards (Card 2.0).

**Configuration Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `FEISHU_WEBHOOK_URL` | string | Yes | Feishu webhook URL |

**Implementation Detail:**
The sender [trendradar/notification/senders.py:178-196]() automatically detects the webhook type. If `www.feishu.cn` is in the URL, it uses `msg_type: "text"`. Otherwise, it defaults to `msg_type: "interactive"` using the Card 2.0 schema.

**Sources:** [trendradar/notification/senders.py:96-215](), [docker/.env:13-14]()

---

### Telegram

Telegram requires paired configuration of bot token and chat ID.

**Configuration Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `TELEGRAM_BOT_TOKEN` | string | Yes | Bot token from @BotFather |
| `TELEGRAM_CHAT_ID` | string | Yes | Target chat ID |

**Multi-Account (Paired):**
```bash
TELEGRAM_BOT_TOKEN=token1;token2
TELEGRAM_CHAT_ID=chat1;chat2
```

**Sources:** [docker/.env:15-18](), [.github/workflows/crawler.yml:140-141]()

---

### Email (SMTP)

Email supports multiple recipients (comma-separated) and includes pre-configured SMTP settings for major providers.

**Configuration Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `EMAIL_FROM` | string | Yes | Sender email address |
| `EMAIL_PASSWORD` | string | Yes | SMTP password/auth code |
| `EMAIL_TO` | string | Yes | Recipients (comma-separated) |
| `EMAIL_SMTP_SERVER` | string | No | SMTP server address |
| `EMAIL_SMTP_PORT` | string | No | SMTP port |

**Auto-Configuration:**
The system contains a mapping `SMTP_CONFIGS` [trendradar/notification/senders.py:69-93]() for common domains like `gmail.com`, `qq.com`, `outlook.com`, `163.com`, etc., handling server addresses, ports, and encryption (SSL/TLS) automatically.

**Sources:** [trendradar/notification/senders.py:69-93](), [docker/.env:26-31]()

---

### WeWork (企业微信)

Supports group bots with Markdown or personal WeChat push via `text` mode.

**Configuration Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `WEWORK_WEBHOOK_URL` | string | Yes | WeCom webhook URL |
| `WEWORK_MSG_TYPE` | string | No | `markdown` or `text` |

**Markdown Processing:**
When using `text` mode (often for personal WeChat integration), the system uses `strip_markdown()` [trendradar/notification/formatters.py:11-69]() to remove formatting while preserving URLs.

**Sources:** [docker/.env:21-24](), [trendradar/notification/formatters.py:11-69]()

---

### ntfy, Bark, & Slack

| Channel | Key Variable | Description |
|---------|--------------|-------------|
| **ntfy** | `NTFY_TOPIC` | Subscription topic. Supports custom `NTFY_SERVER_URL` and `NTFY_TOKEN` [docker/.env:33-40](). |
| **Bark** | `BARK_URL` | iOS push URL including the device key [docker/.env:42-43](). |
| **Slack** | `SLACK_WEBHOOK_URL` | Slack Incoming Webhook URL [docker/.env:45-46](). |

**Slack Formatting:**
Markdown is converted to Slack's specific `mrkdwn` format using `convert_markdown_to_mrkdwn()` [trendradar/notification/formatters.py:72-93](), which translates links to `<url|text>` and bolding to `*text*`.

**Sources:** [docker/.env:33-46](), [trendradar/notification/formatters.py:72-93]()

---

### Generic Webhook

Allows integration with any platform (Discord, Matrix, etc.) via a JSON template.

**Configuration Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `GENERIC_WEBHOOK_URL` | string | Yes | The endpoint URL |
| `GENERIC_WEBHOOK_TEMPLATE` | string | Yes | JSON string with `{title}` and `{content}` |

**Example Template:**
`{"content": "{content}"}`

**Sources:** [docker/.env:48-53](), [.github/workflows/crawler.yml:156-157]()

---

## Data Flow: From Trigger to Notification

```mermaid
graph TD
    subgraph ExecutionTrigger["Execution Trigger"]
    cron["CRON_SCHEDULE"]
    manual["workflow_dispatch"]
    end

    subgraph CodeExecutionSpace["Code Execution Space"]
    app["trendradar/__main__.py"]
    sender["trendradar/notification/senders.py"]
    formatter["trendradar/notification/formatters.py"]
    end

    cron --> app
    manual --> app
    app --> formatter
    formatter --> sender
    sender -->|"HTTP POST"| webhooks["External APIs<br/>(Feishu, TG, Slack, etc.)"]
```
**Sources:** [.github/workflows/crawler.yml:38-40](), [trendradar/notification/senders.py:1-16](), [trendradar/notification/formatters.py:1-6]()

---

## Security Best Practices

1. **GitHub Actions:** Sensitive tokens must be stored in **Repository Secrets** and mapped to environment variables in the workflow file [.github/workflows/crawler.yml:139-168]().
2. **Docker:** Use the `docker/.env` file [docker/.env:1-97]() to manage credentials. Ensure this file is never committed to public repositories.
3. **Environment Overrides:** In `docker-compose.yml`, variables are passed from the `.env` file to the container environment [docker/docker-compose.yml:18-56]().

**Sources:** [.github/workflows/crawler.yml:139-168](), [docker/docker-compose.yml:18-56](), [docker/.env:1-97]()

---

# Page: Display Regions and Content Control

# Display Regions and Content Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.yaml](config/config.yaml)
- [trendradar/notification/renderer.py](trendradar/notification/renderer.py)

</details>



This page documents TrendRadar's display region system, which controls what content appears in push notifications and HTML reports, and in what order. The display region system provides fine-grained control over five distinct content sections: `hotlist` (keyword-matched trending), `new_items` (incremental updates), `rss` (RSS feeds), `standalone` (unfiltered complete rankings), and `ai_analysis` (AI-generated insights).

**Scope**: This page covers display region configuration, region ordering, enable/disable toggles, and the data flow within the rendering engine. For message formatting and splitting across channels, see [Message Formatting and Batching](#5.3).

---

## Display Regions Overview

TrendRadar organizes all push content into five independent display regions. Each region represents a distinct content type with specific data sources and filtering rules.

### Region Types and Data Flow

```mermaid
graph TB
    subgraph "Data Sources"
        NewsAPI["NewsAPI"] --> ReportData["ReportData"]
        RSSFeeds["RSSFeeds"] --> RSSItems["RSSItems"]
        AIEngine["AIEngine"] --> AIResult["AIResult"]
    end
    
    subgraph "trendradar.notification.renderer"
        direction TB
        hotlist["hotlist"]
        new_items["new_items"]
        rss["rss"]
        standalone["standalone"]
        ai_analysis["ai_analysis"]
    end
    
    subgraph "Output Formatting"
        render_feishu_content["render_feishu_content"]
        render_dingtalk_content["render_dingtalk_content"]
    end

    ReportData --> hotlist
    ReportData --> new_items
    RSSItems --> rss
    AIResult --> ai_analysis
    
    hotlist --> render_feishu_content
    new_items --> render_feishu_content
    rss --> render_feishu_content
    
    hotlist --> render_dingtalk_content
    new_items --> render_dingtalk_content
```
Sources: [trendradar/notification/renderer.py:14-16](), [trendradar/notification/renderer.py:18-42](), [trendradar/notification/renderer.py:150-172]()

### Region Definitions

| Region Key | Code Reference | Data Source | Purpose |
|------------|--------------|-------------|---------|
| `hotlist` | `stats_content` | `report_data["stats"]` | Aggregated trending topics filtered by keywords/AI. |
| `new_items` | `new_titles_content` | `report_data["new_titles"]` | Brand-new topics since last run, including platforms and RSS. |
| `rss` | `rss_content` | `rss_items` | RSS content grouped by keywords or feed identity. |
| `standalone` | `standalone_content` | `report_data["standalone"]` | Complete rankings/feeds without keyword filtering. |
| `ai_analysis` | `ai_content` | `report_data["ai_analysis"]` | Deep insights and trends generated by LiteLLM. |

Sources: [trendradar/notification/renderer.py:47-76](), [trendradar/notification/renderer.py:79-98](), [trendradar/notification/renderer.py:101-103]()

---

## Region Ordering Configuration

The visual sequence of content in notifications is determined by the `DEFAULT_REGION_ORDER` list and can be overridden via configuration.

### Implementation in Renderer

In `trendradar/notification/renderer.py`, the `DEFAULT_REGION_ORDER` defines the standard sequence: `["hotlist", "rss", "new_items", "standalone", "ai_analysis"]` [trendradar/notification/renderer.py:14-16]().

When rendering content (e.g., for Feishu or DingTalk), the function iterates through the `region_order` and appends content only if the corresponding data exists in the `region_contents` mapping [trendradar/notification/renderer.py:113-120]().

```mermaid
graph LR
    Config["Config"] -- "region_order" --> Renderer["Renderer"]
    
    subgraph "Assembly Loop"
        IterateOrder["Iterate Order"] --> CheckMapping["Check Mapping"]
        CheckMapping -- "Has Content?" --> AppendText["Append to Text"]
        AppendText -- "Add Separator" --> NextRegion["Next Region"]
    end
```
Sources: [trendradar/notification/renderer.py:113-120]()

---

## Content Control and Formatting

### Rank Highlighting and Trends
Content control extends to how individual items are displayed. The formatting helpers apply conditional formatting based on the rank threshold and timeline metrics.

- **High Ranking**: If `min_rank <= rank_threshold`, the rank is wrapped in platform-specific highlight tags.
- **Trend Calculation**: The system calculates "up" (📈) or "down" (📉) arrows by comparing the current rank against history.

### Statistical Summaries
The `hotlist` region includes a statistical summary where counts are color-coded based on frequency:
- **Hot (>= 10 items)**: Displayed with 🔥 emoji and red color [trendradar/notification/renderer.py:59-60]().
- **Rising (>= 5 items)**: Displayed with 📈 emoji and orange color [trendradar/notification/renderer.py:61-62]().
- **Normal**: Displayed with 📌 emoji [trendradar/notification/renderer.py:64-64]().

Sources: [trendradar/notification/renderer.py:53-64]()

---

## Standalone Display Configuration

The `standalone` region provides a way to show complete, unfiltered platform rankings. This serves two independent purposes: visual reporting and AI context.

### Dual Purpose Logic

| Purpose | Toggle | Code Effect |
|---------|--------|-------------|
| **Push Display** | `display.regions.standalone` | Controls inclusion in the `region_order` assembly loop. |
| **AI Analysis** | `ai_analysis.include_standalone` | Includes raw ranking data in the prompt sent to the AI model. |

Sources: [config/config.yaml:1-196]()

---

## Message Assembly Logic

The final message is assembled by the `render_*_content` functions. They handle data gaps and error reporting:

1. **Empty State**: If no content is generated across all regions, a "No matching hotwords" message is returned based on the current `mode` (daily/incremental/current) [trendradar/notification/renderer.py:121-128]().
2. **Error Reporting**: If specific platforms failed during crawling, a warning section is appended listing the `failed_ids` [trendradar/notification/renderer.py:130-136]().
3. **Metadata**: Every message concludes with a timestamp and, if applicable, a version update notification [trendradar/notification/renderer.py:138-146]().

Sources: [trendradar/notification/renderer.py:121-146]()

---

# Page: Message Formatting and Batching

# Message Formatting and Batching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trendradar/notification/batch.py](trendradar/notification/batch.py)
- [trendradar/notification/formatters.py](trendradar/notification/formatters.py)
- [trendradar/notification/splitter.py](trendradar/notification/splitter.py)

</details>



This page explains how TrendRadar formats notification content for different channels and splits messages into batches to comply with platform size limits. Message formatting converts base Markdown content to channel-specific formats (plain text, HTML, mrkdwn, or JSON). Batching ensures messages respect platform constraints while maintaining content integrity across multiple deliveries.

For configuring which channels to use, see [Multi-Channel Configuration](#5.1). For controlling which content regions appear in notifications, see [Display Regions and Content Control](#5.2).

---

## Format Conversion Pipeline

All notification content starts as **Markdown** (the base format) and is converted to channel-specific formats before delivery. The conversion happens in the sender functions based on each platform's requirements.

### Code Entity Space to System Logic

```mermaid
graph TB
    BaseContent["Base Content<br/>(Markdown)"]
    
    subgraph "Format Conversion Layer [trendradar/notification/senders.py]"
        MarkdownPass["Keep Markdown<br/>(feishu, dingtalk, wework, ntfy, bark)"]
        HTMLConvert["Convert to HTML<br/>(telegram, email)"]
        PlainConvert["strip_markdown()<br/>(wework text mode)"]
        MrkdwnConvert["convert_markdown_to_mrkdwn()<br/>(slack)"]
        JSONTemplate["Apply JSON Template<br/>(generic_webhook)"]
    end
    
    subgraph "Channel Delivery [trendradar/notification/senders.py]"
        Feishu["Feishu<br/>text.content field"]
        DingTalk["DingTalk<br/>markdown.text field"]
        WeWork["WeChat Work<br/>markdown.content or text.content"]
        Telegram["Telegram<br/>HTML parse_mode"]
        Email["Email<br/>MIMEText html part"]
        Ntfy["ntfy<br/>Markdown header"]
        Bark["Bark<br/>markdown field"]
        Slack["Slack<br/>text field with mrkdwn"]
        GenericWebhook["Generic Webhook<br/>Custom JSON payload"]
    end
    
    BaseContent --> MarkdownPass
    BaseContent --> HTMLConvert
    BaseContent --> PlainConvert
    BaseContent --> MrkdwnConvert
    BaseContent --> JSONTemplate
    
    MarkdownPass --> Feishu
    MarkdownPass --> DingTalk
    MarkdownPass --> WeWork
    MarkdownPass --> Ntfy
    MarkdownPass --> Bark
    
    HTMLConvert --> Telegram
    HTMLConvert --> Email
    
    PlainConvert --> WeWork
    
    MrkdwnConvert --> Slack
    
    JSONTemplate --> GenericWebhook
```
**Sources:** [trendradar/notification/senders.py:1-1327]()

### Format Conversion Functions

| Function | Purpose | Used By |
|----------|---------|---------|
| (none) | Keep Markdown as-is | Feishu, DingTalk, WeChat Work (markdown mode), ntfy, Bark |
| `strip_markdown()` [trendradar/notification/formatters.py:11-69]() | Remove all Markdown syntax for plain text | WeChat Work (text mode) |
| (HTML conversion) | Convert Markdown to HTML | Telegram (parse_mode: HTML), Email (MIMEText) |
| `convert_markdown_to_mrkdwn()` [trendradar/notification/formatters.py:72-93]() | Convert Markdown to Slack's mrkdwn format | Slack |
| `json.dumps()` with template | Apply custom JSON template with placeholders | Generic Webhook |

The conversion happens in each sender function immediately before constructing the platform-specific payload. For example:

- **Telegram** [trendradar/notification/senders.py:566-571](): Uses HTML format with `parse_mode: "HTML"`.
- **Slack** [trendradar/notification/senders.py:1221-1222](): Converts to mrkdwn format using `convert_markdown_to_mrkdwn()` [trendradar/notification/formatters.py:72-93]().
- **WeChat Work** [trendradar/notification/senders.py:432-440](): Strips Markdown if `msg_type` is "text" using `strip_markdown()` [trendradar/notification/formatters.py:11-69](), otherwise keeps Markdown.

**Sources:** [trendradar/notification/formatters.py:11-93](), [trendradar/notification/senders.py:432-440](), [trendradar/notification/senders.py:566-571](), [trendradar/notification/senders.py:1221-1230]()

---

## Platform Size Limits

Each notification platform imposes maximum message size constraints. TrendRadar enforces these limits through configurable batch sizes in `config.yaml` or hardcoded defaults in `splitter.py` [trendradar/notification/splitter.py:124-129]().

### Size Limit Table

| Platform | Batch Size (bytes) | Default Value | Notes |
|----------|-------------------|---------------|-------|
| Feishu/Lark | 29,000 | `DEFAULT_BATCH_SIZES["feishu"]` | Largest limit, supports long reports |
| DingTalk | 20,000 | `DEFAULT_BATCH_SIZES["dingtalk"]` | Medium limit |
| Telegram | 4,000 | (hardcoded) | Telegram API limit for text messages |
| Slack | 4,000 | `DEFAULT_BATCH_SIZES["default"]` | Conservative limit for webhook payloads |
| ntfy | 3,800 | `DEFAULT_BATCH_SIZES["ntfy"]` | Strict 4KB limit with margin for headers |
| Bark | 3,600 | (hardcoded) | APNs 4KB limit with margin |
| Email | (unlimited) | N/A | HTML files can be any size |

**Sources:** [trendradar/notification/splitter.py:124-129](), [config/config.yaml:501](), [trendradar/notification/senders.py:86-87](), [trendradar/notification/senders.py:773-774]()

---

## Batch Splitting Implementation

The splitting logic is centralized in `trendradar/notification/splitter.py` [trendradar/notification/splitter.py:1-1871]() and `trendradar/notification/batch.py` [trendradar/notification/batch.py:1-221](). It ensures that messages are divided at line boundaries to prevent breaking titles or links.

### Data Flow and Code Entities

```mermaid
graph TD
    Data["report_data (Dict)"] --> SplitContent["split_content_into_batches()<br/>(splitter.py)"]
    
    subgraph "Core Splitting Logic"
        SplitContent --> Lines["_split_content_by_lines()<br/>(splitter.py)"]
        Lines --> Boundary["truncate_at_line_boundary()<br/>(batch.py)"]
        Boundary --> SafeAppend["_safe_append_batch()<br/>(splitter.py)"]
    end
    
    SafeAppend --> HeaderAdd["add_batch_headers()<br/>(batch.py)"]
    HeaderAdd --> Result["List[str] (Batches)"]
```
**Sources:** [trendradar/notification/splitter.py:19-51](), [trendradar/notification/splitter.py:135-183](), [trendradar/notification/batch.py:73-92](), [trendradar/notification/batch.py:179-221]()

### Content Splitting Logic
The function `split_content_into_batches` [trendradar/notification/splitter.py:135-183]() orchestrates the assembly of different report regions (hotlist, RSS, AI analysis, etc.) based on `region_order` [trendradar/notification/splitter.py:132](). 

Key behaviors include:
1. **Line-Boundary Splitting**: `_split_content_by_lines` [trendradar/notification/splitter.py:19-51]() splits content into chunks where each chunk size + footer size is less than `max_bytes`. It uses `\n` as the delimiter.
2. **Footer Preservation**: `truncate_preserving_footer` [trendradar/notification/batch.py:95-132]() identifies common footer markers (e.g., `\n\n更新时间`) and ensures the footer is kept intact even if the body must be truncated.
3. **Safe Appending**: `_safe_append_batch` [trendradar/notification/splitter.py:54-79]() handles cases where a new section might push a batch over the limit, automatically triggering a split.

**Sources:** [trendradar/notification/splitter.py:19-51](), [trendradar/notification/splitter.py:54-79](), [trendradar/notification/batch.py:95-132]()

### Batch Header Addition
After content is split into chunks, `add_batch_headers` [trendradar/notification/batch.py:179-221]() is called. It:
1. Calculates the worst-case header size (e.g., `[第 99/99 批次]`) using `get_max_batch_header_size` [trendradar/notification/batch.py:34-47]().
2. Prepends the formatted header to each batch using `get_batch_header` [trendradar/notification/batch.py:11-32]().
3. If adding a header pushes a batch over the limit, it performs a final truncation preserving the footer [trendradar/notification/batch.py:95-132]().

**Sources:** [trendradar/notification/batch.py:11-47](), [trendradar/notification/batch.py:95-132](), [trendradar/notification/batch.py:179-221]()

---

## Batch Delivery Mechanism

Once batches are prepared, they are delivered sequentially.

### Sequential Delivery Pattern
All sender functions (e.g., Feishu, DingTalk) iterate through the list of batches and send them one by one. A `time.sleep(batch_interval)` [trendradar/notification/senders.py:163-204]() is used between sends to avoid rate limiting.

### Reversed Batch Order (ntfy and Bark)
For platforms that display notifications in a "stack" (newest on top), TrendRadar reverses the batch list so that the first part of the report appears at the top of the user's notification list.
- **ntfy**: Reverses batches at [trendradar/notification/senders.py:870-885]().
- **Bark**: Reverses batches at [trendradar/notification/senders.py:1057-1072]().

**Sources:** [trendradar/notification/senders.py:163-204](), [trendradar/notification/senders.py:870-885](), [trendradar/notification/senders.py:1057-1072]()

---

## Configuration Summary

| Parameter | Location | Default | Purpose |
|-----------|----------|---------|---------|
| `advanced.batch_size` | `config.yaml` | Platform-specific | User-defined override for size limits |
| `advanced.batch_send_interval` | `config.yaml` | 3 | Seconds between batch sends |
| `DEFAULT_BATCH_SIZES` | `splitter.py` [trendradar/notification/splitter.py:124-129]() | `{feishu: 29000, ...}` | Hardcoded fallback limits |
| `DEFAULT_REGION_ORDER` | `splitter.py` [trendradar/notification/splitter.py:132]() | `["hotlist", "rss", ...]` | Default sequence of content blocks |

**Sources:** [config/config.yaml:501](), [trendradar/notification/splitter.py:124-132]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/crawler.yml](.github/workflows/crawler.yml)
- [README.md](README.md)
- [docker/.env](docker/.env)
- [docker/docker-compose-build.yml](docker/docker-compose-build.yml)
- [docker/docker-compose.yml](docker/docker-compose.yml)

</details>



This document provides a high-level overview of the three deployment methods supported by TrendRadar and explains how the system selects storage backends based on the detected environment. 

This is a parent page. For detailed, step-by-step setup instructions, please refer to the respective child pages:
- For GitHub Actions, see [GitHub Actions Deployment](#6.1)
- For Docker, see [Docker Deployment](#6.2)
- For local python environments, see [Local Python Deployment](#6.3)

For feature configuration after deployment, see [Main Configuration (config.yaml)](#2.2). For container management, see [Container Management](#7).

---

## Deployment Architecture Overview

TrendRadar supports three distinct deployment strategies optimized for different user requirements, ranging from zero-infrastructure cloud execution to fully self-hosted Docker containers and local development environments.

**Deployment Methods Overview**

```mermaid
graph TB
    subgraph "Deployment Methods"
        GHA["GitHub Actions<br/>Cloud Execution"]
        Docker["Docker<br/>Containerized"]
        Local["Local Python<br/>Direct Execution"]
    end
    
    subgraph "Auto Storage Selection"
        Detection["Environment Detection<br/>StorageManager.__init__"]
        Remote["RemoteStorage<br/>S3-compatible"]
        LocalStore["LocalStorage<br/>SQLite"]
    end
    
    subgraph "Configuration Sources"
        Secrets["GitHub Secrets"]
        EnvFile[".env File"]
        ConfigYAML["config/config.yaml"]
    end
    
    subgraph "Scheduling"
        Cron1["GitHub Actions<br/>cron schedule"]
        Supercronic["supercronic<br/>in container"]
        Manual["Manual/Cron<br/>on host"]
    end
    
    GHA --> Detection
    Docker --> Detection
    Local --> Detection
    
    Detection -->|"S3 credentials<br/>present"| Remote
    Detection -->|"No S3 config<br/>or local preferred"| LocalStore
    
    GHA --> Secrets
    Docker --> EnvFile
    Local --> ConfigYAML
    
    Secrets --> ConfigYAML
    EnvFile --> ConfigYAML
    
    GHA --> Cron1
    Docker --> Supercronic
    Local --> Manual
```

Sources: [.github/workflows/crawler.yml:136-170](), [docker/docker-compose.yml:10-15]()

---

## Deployment Method Comparison

The choice of deployment method depends on your infrastructure availability, desired uptime, and maintenance preferences.

| Aspect | GitHub Actions | Docker | Local Python |
|--------|---------------|--------|--------------|
| **Hosting** | GitHub cloud runners | Container on own infrastructure | Direct on host OS |
| **Storage** | Remote S3 mandatory | Local SQLite (default) | Local SQLite (default) |
| **Scheduling** | GitHub cron syntax | supercronic in container | Host cron or manual |
| **Configuration** | GitHub Secrets + config.yaml | .env file + config.yaml | config.yaml only |
| **Trial Mode** | Yes (7-day check-in) | No | No |
| **Network** | GitHub IP addresses | Container network | Host network |
| **Best For** | No infrastructure, automated | Always-on server/NAS | Development, testing |
| **Persistence** | Remote cloud storage | Docker volumes | Local filesystem |
| **Port Exposure** | N/A | 8080 (web), 3333 (MCP) | As configured |

Sources: [.github/workflows/crawler.yml:6-27](), [docker/docker-compose.yml:7-8](), [docker/.env:92-97]()

---

## Storage Backend Auto-Selection

TrendRadar features automatic storage backend selection depending on whether it runs in a cloud CI environment or a local/container setup.

**Storage Selection Flow**

```mermaid
flowchart TD
    Start["StorageManager Initialization"]
    
    CheckEnv{"GITHUB_ACTIONS<br/>environment variable?"}
    CheckS3{"S3 credentials<br/>configured?"}
    
    UseRemote["RemoteStorage<br/>S3 Backend"]
    UseLocal["LocalStorage<br/>SQLite Backend"]
    
    GHAPath["GitHub Actions Path"]
    DockerLocalPath["Docker/Local Path"]
    
    Start --> CheckEnv
    
    CheckEnv -->|"True"| GHAPath
    CheckEnv -->|"False"| DockerLocalPath
    
    GHAPath --> CheckS3
    CheckS3 -->|"All present:<br/>S3_BUCKET_NAME<br/>S3_ACCESS_KEY_ID<br/>S3_SECRET_ACCESS_KEY<br/>S3_ENDPOINT_URL"| UseRemote
    CheckS3 -->|"Missing any"| UseLocal
    
    DockerLocalPath --> UseLocal
    
    UseRemote --> End["Backend Selected"]
    UseLocal --> End
```

Sources: [.github/workflows/crawler.yml:163-170](), [docker/docker-compose.yml:47-52]()

---

## Configuration Hierarchy

Each deployment mechanism merges configuration layers differently:

*   **GitHub Actions**: Uses GitHub Secrets [.github/workflows/crawler.yml:138-168]() combined with `config/config.yaml`.
*   **Docker**: Reads from `docker/.env` [docker/.env:1-97](), `docker-compose.yml` environment blocks [docker/docker-compose.yml:14-56](), and the mounted `config/config.yaml` [docker/docker-compose.yml:11]().
*   **Local Python**: Directly consumes host environment variables and `config/config.yaml`.

Sources: [.github/workflows/crawler.yml:131-134](), [docker/docker-compose.yml:10-12](), [docker/.env:7-97]()

---

## Prerequisites by Deployment Method

### GitHub Actions Deployment
For details, see [GitHub Actions Deployment](#6.1).
- Requires a free GitHub account and an S3-compatible storage service for persistent historical data.
- Relies on GitHub Secrets for configuration [.github/workflows/crawler.yml:138-168]().
- Includes a trial mode requiring manual "Check In" actions every 7 days [.github/workflows/crawler.yml:6-13]().

### Docker Deployment
For details, see [Docker Deployment](#6.2).
- Requires Docker and Docker Compose installed on a host or NAS.
- Utilizes pre-built container images `wantcat/trendradar` and `wantcat/trendradar-mcp` [docker/docker-compose.yml:3,59]().
- Mounts local configuration and output volumes [docker/docker-compose.yml:11-12]().

### Local Python Deployment
For details, see [Local Python Deployment](#6.3).
- Requires Python 3.12+ [docker/Dockerfile:1]() and `uv` package manager [.github/workflows/crawler.yml:122]().
- Executed directly via `python -m trendradar` [.github/workflows/crawler.yml:170]().

Sources: [.github/workflows/crawler.yml:6-13](), [.github/workflows/crawler.yml:122-170](), [docker/docker-compose.yml:3-59]()

---

## Execution Modes and Scheduling

**Scheduling Comparison**

```mermaid
graph TB
    subgraph "GitHub Actions Scheduling"
        GHACron["cron: '33 * * * *'<br/>.github/workflows/crawler.yml"]
        GHAManual["workflow_dispatch<br/>manual trigger"]
        GHAExpiry["Trial Mode Check<br/>7-day cycle"]
    end
    
    subgraph "Docker Scheduling"
        DockerCron["CRON_SCHEDULE<br/>env variable"]
        Supercronic["supercronic process<br/>in container"]
        DockerOnce["RUN_MODE=once<br/>single execution"]
    end
    
    subgraph "Local Scheduling"
        LocalManual["python -m trendradar<br/>manual run"]
    end
    
    GHACron --> GHAExpiry
    GHAManual --> GHAExpiry
    DockerCron --> Supercronic
```

Sources: [.github/workflows/crawler.yml:38-40](), [docker/.env:93-97](), [docker/Dockerfile:7-51]()

---

# Page: GitHub Actions Deployment

# GitHub Actions Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/clean-crawler.yml](.github/workflows/clean-crawler.yml)
- [.github/workflows/crawler.yml](.github/workflows/crawler.yml)
- [_image/secrets.png](_image/secrets.png)
- [docker/.env](docker/.env)
- [docker/docker-compose-build.yml](docker/docker-compose-build.yml)
- [docker/docker-compose.yml](docker/docker-compose.yml)

</details>



## Purpose and Scope

This document covers deploying TrendRadar on GitHub Actions with scheduled execution and remote storage. GitHub Actions deployment is designed for users who want cloud-based execution without maintaining infrastructure, using GitHub's free compute resources with a 7-day trial cycle.

For continuous operation without trial limitations, see [Docker Deployment](#6.2). For development and testing, see [Local Python Deployment](#6.3). For storage architecture details, see [Storage Architecture](#3.5).

Sources: [.github/workflows/crawler.yml:1-39]()

---

## Overview

GitHub Actions deployment operates in **trial mode** with a 7-day renewable cycle. It automatically uses remote S3-compatible storage (Cloudflare R2, AWS S3, Alibaba Cloud OSS, Tencent Cloud COS, or MinIO) instead of local SQLite to keep the repository clean and data persistent across ephemeral runner instances.

**Key Characteristics:**
- **Ephemeral Environment**: Each workflow run starts with a fresh Ubuntu container [.github/workflows/crawler.yml:52]().
- **Remote Storage**: Data persists in S3-compatible cloud storage via `RemoteStorageBackend` [trendradar/storage/remote.py:41-122]().
- **Scheduled Execution**: Runs on cron schedule (default: every hour at minute 33) [.github/workflows/crawler.yml:38]().
- **Trial Mode**: 7-day cycle with check-in renewal requirement [.github/workflows/crawler.yml:9-13]().
- **Zero Maintenance**: No server management needed beyond initial secret configuration.

Sources: [.github/workflows/crawler.yml:1-53]()

---

## Trial Mode System

### 7-Day Cycle Mechanism

Title: "Trial Mode Expiration Check Flow"
```mermaid
graph TD
    Trigger["Workflow Triggered (Cron/Manual)"] --> CheckExp["Check Expiration Step"]
    CheckExp --> GetRuns["gh api workflow_runs"]
    GetRuns --> CalcAge["Calculate DIFF_SECONDS =<br/>Current - First Run Date"]
    
    CalcAge --> IsExpired{"DIFF_SECONDS ><br/>604800?"}
    
    IsExpired -->|"Yes"| Disable["gh workflow disable crawler.yml"]
    Disable --> Stop["Exit 1 (Stop Execution)"]
    
    IsExpired -->|"No"| ShowLeft["Show DAYS_LEFT"]
    ShowLeft --> Continue["Proceed to Setup & Crawl"]
    
    subgraph "Code & API Space"
        GetRuns
        Disable
    end

    style Trigger fill:#fff,stroke:#333,stroke-width:2px
    style CheckExp fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [.github/workflows/crawler.yml:62-94]()

### Check-In Renewal Process

The "Check In" workflow resets the 7-day countdown by clearing workflow run history using the `Mattraks/delete-workflow-runs` action.

| Action | Result |
|--------|--------|
| Run "Check In" workflow | Deletes all previous runs via `workflow_dispatch` [.github/workflows/clean-crawler.yml:11-28](). |
| First run after Check In | Becomes the new baseline date for the expiration check [.github/workflows/crawler.yml:70-76](). |
| Subsequent runs | Calculate age from this new baseline [.github/workflows/crawler.yml:81-93](). |
| Cycle expires (7 days) | Workflow auto-disables to save shared resources [.github/workflows/crawler.yml:87](). |

**Important:** Check-in **resets** the cycle (starts a fresh 7-day countdown), it does not **extend** it cumulatively [.github/workflows/crawler.yml:11-13]().

Sources: [.github/workflows/clean-crawler.yml:1-28](), [.github/workflows/crawler.yml:6-25]()

---

## Deployment Architecture

Title: "GitHub Actions to Code Entity Mapping"
```mermaid
graph TB
    subgraph "GitHub Actions Workflow (crawler.yml)"
        Schedule["Cron Trigger: '33 * * * *'"]
        CheckExp["Check Expiration Step"]
        SetupPython["actions/setup-python@v6"]
        InstallUV["astral-sh/setup-uv@v7"]
        SyncDeps["uv sync --frozen"]
        RunTR["uv run python -m trendradar"]
        
        Schedule --> CheckExp
        CheckExp --> SetupPython
        SetupPython --> InstallUV
        InstallUV --> SyncDeps
        SyncDeps --> RunTR
    end
    
    subgraph "TrendRadar Code Entity Space"
        Main["trendradar.__main__.py"]
        AppContext["AppContext (core/__init__.py)"]
        StorageManager["StorageManager (storage/__init__.py)"]
        RemoteBackend["RemoteStorageBackend (storage/remote.py)"]
        
        RunTR --> Main
        Main --> AppContext
        AppContext --> StorageManager
        StorageManager --> RemoteBackend
    end
    
    subgraph "Cloud Services"
        S3[("S3 Storage<br/>(R2/OSS/COS)")]
        AI["AI Provider<br/>(LiteLLM)"]
        Notif["Notification Channels"]
    end
    
    RemoteBackend <-->|"Download/Upload DB"| S3
    AppContext --> AI
    AppContext --> Notif
```
Sources: [.github/workflows/crawler.yml:1-170](), [trendradar/storage/remote.py:41-122]()

---

## Storage Backend Selection Logic

The storage backend automatically switches to `RemoteStorageBackend` when the `GITHUB_ACTIONS` environment variable is detected.

Title: "Storage Backend Resolution Flow"
```mermaid
graph TD
    Init["AppContext Initialization"] --> GetSM["get_storage_manager()"]
    GetSM --> DetectEnv{"os.environ.get<br/>('GITHUB_ACTIONS')<br/>== 'true'?"}
    
    DetectEnv -->|"Yes"| Remote["Initialize RemoteStorageBackend"]
    DetectEnv -->|"No"| Local["Initialize LocalStorageBackend"]
    
    Remote --> S3Check{"S3 Secrets<br/>Present?"}
    S3Check -->|"Yes"| S3Init["Setup boto3 client<br/>tempfile.mkdtemp()"]
    S3Check -->|"No"| Error["Fallback/Error"]
```
**Workflow Environment Configuration:**
The workflow explicitly sets `GITHUB_ACTIONS: true` to trigger this logic [.github/workflows/crawler.yml:169]().

Sources: [.github/workflows/crawler.yml:169](), [trendradar/storage/remote.py:54-122]()

---

## Required GitHub Secrets Configuration

Secrets are configured in **Settings → Secrets and variables → Actions**.

### Remote Storage (S3-Compatible)
These are required for data persistence across GitHub Actions runs [.github/workflows/crawler.yml:163-168]().

| Secret Name | Description |
|-------------|-------------|
| `S3_BUCKET_NAME` | Name of the bucket (e.g., Cloudflare R2 bucket) |
| `S3_ACCESS_KEY_ID` | Access key ID for S3 provider |
| `S3_SECRET_ACCESS_KEY` | Secret access key for S3 provider |
| `S3_ENDPOINT_URL` | Custom endpoint URL (e.g., `https://xxx.r2.cloudflarestorage.com`) |
| `S3_REGION` | Region code (use `auto` for R2) |

### AI and Notifications
Optional secrets to enable AI analysis and message delivery [.github/workflows/crawler.yml:138-162]().

| Category | Secrets |
|----------|---------|
| **AI** | `AI_API_KEY`, `AI_MODEL`, `AI_API_BASE`, `AI_ANALYSIS_ENABLED` |
| **Notification** | `FEISHU_WEBHOOK_URL`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `DINGTALK_WEBHOOK_URL`, `WEWORK_WEBHOOK_URL`, `EMAIL_FROM`, `EMAIL_PASSWORD`, `EMAIL_TO`, `NTFY_TOPIC`, `BARK_URL`, `SLACK_WEBHOOK_URL`, `GENERIC_WEBHOOK_URL` |

Sources: [.github/workflows/crawler.yml:138-168](), [docker/.env:10-77]()

---

## Remote Storage Architecture

### Implementation Details
`RemoteStorageBackend` implements a "Download-Modify-Upload" pattern to handle the ephemeral nature of GitHub Actions runners.

1. **Initialization**: Creates a temporary directory using `tempfile.mkdtemp()` [trendradar/storage/remote.py:79]().
2. **Download**: On database access, it checks S3 for the daily database file (e.g., `news/YYYY-MM-DD.db`). If found, it downloads it via `get_object` [trendradar/storage/remote.py:203-238]().
3. **Local Modification**: TrendRadar performs standard SQLite operations on the local copy [trendradar/storage/remote.py:144-162]().
4. **Upload**: After execution, the file is uploaded back to S3 using `put_object`. It explicitly sets `ContentLength` to avoid chunked encoding issues with some S3 providers [trendradar/storage/remote.py:239-300]().
5. **Cleanup**: Closes connections and removes the temporary directory [trendradar/storage/remote.py:116-122]().

### Data Retention
Remote storage supports automatic cleanup based on the `retention_days` configuration. It uses a paginator to list objects with the `news/` prefix and deletes those older than the threshold [trendradar/storage/remote.py:574-650]().

Sources: [trendradar/storage/remote.py:41-650]()

---

## Execution Flow

Title: "GitHub Actions Execution Sequence"
```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant TR as TrendRadar (Python)
    participant S3 as Remote S3 Storage
    
    GHA->>GHA: Expiration Check (7-day trial)
    GHA->>GHA: uv sync (Install deps)
    GHA->>TR: python -m trendradar
    TR->>TR: Detect GITHUB_ACTIONS=true
    TR->>S3: Download daily DB (if exists)
    TR->>TR: Crawl Platforms & Filter Keywords
    TR->>TR: Generate Reports & AI Analysis
    TR->>S3: Upload modified daily DB
    TR->>TR: Cleanup Temp Files
    GHA->>GHA: Workflow Finish
```
Sources: [.github/workflows/crawler.yml:114-170](), [trendradar/storage/remote.py:203-300]()

---

## Troubleshooting

### Trial Expired
If the logs show `⚠️ Trial expired. Run 'Check In' to renew.`, you must manually trigger the "Check In" workflow [.github/workflows/crawler.yml:85-88](). This deletes run history and allows the system to start a new 7-day window [.github/workflows/clean-crawler.yml:20-28]().

### Config Missing
The workflow includes a verification step: `if [ ! -f config/config.yaml ]; then exit 1; fi`. Ensure you have committed your configuration files to the repository or mapped them correctly [.github/workflows/crawler.yml:128-134]().

### S3 Upload Errors
Common with Alibaba Cloud OSS or Tencent Cloud COS. `RemoteStorageBackend` attempts to mitigate this by setting `Signature Version` to `s3` (V2) for specific endpoints and ensuring `ContentLength` is provided during upload [trendradar/storage/remote.py:95-110](), [trendradar/storage/remote.py:250-260]().

Sources: [.github/workflows/crawler.yml:85-134](), [trendradar/storage/remote.py:95-260]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/crawler.yml](.github/workflows/crawler.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [docker/.env](docker/.env)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/docker-compose-build.yml](docker/docker-compose-build.yml)
- [docker/docker-compose.yml](docker/docker-compose.yml)

</details>



This document covers deploying TrendRadar using Docker Compose for continuous operation on local machines, NAS devices, or cloud servers. Docker deployment provides containerized execution with persistent storage, automatic scheduling via `supercronic`, and optional MCP service integration.

For GitHub Actions cloud deployment with trial mode, see [GitHub Actions Deployment](#6.1). For direct Python execution in development environments, see [Local Python Deployment](#6.3). For detailed container build processes and CI/CD integration, see [Building Custom Images](#7.3).

---

## Docker Architecture Overview

TrendRadar's Docker deployment consists of two independent services defined in [docker/docker-compose.yml](). The primary `trendradar` service handles data collection, processing, and notifications, while the optional `trendradar-mcp` service provides AI analysis capabilities via the Model Context Protocol.

### Service Relationship Diagram

```mermaid
graph TB
    subgraph "Host System"
        ConfigDir["../config/<br/>config.yaml<br/>frequency_words.txt<br/>timeline.yaml"]
        OutputDir["../output/<br/>SQLite DBs<br/>HTML Reports<br/>TXT Snapshots"]
        EnvFile["docker/.env<br/>Environment Variables"]
    end
    
    subgraph "Docker Compose Network"
        subgraph "trendradar Container"
            Entrypoint["/entrypoint.sh<br/>Startup Script"]
            RunMode{"RUN_MODE?"}
            OnceMode["Once Mode:<br/>python -m trendradar"]
            CronMode["Cron Mode:<br/>supercronic"]
            WebServer["manage.py<br/>Web Server<br/>Port 8080"]
            TrendRadarApp["trendradar package<br/>AppContext<br/>DataFetcher<br/>NotificationDispatcher"]
        end
        
        subgraph "trendradar-mcp Container"
            MCPServer["MCP Server<br/>Port 3333<br/>14 Analysis Tools"]
            MCPStorage["Read-only access to<br/>output/ SQLite DBs"]
        end
    end
    
    subgraph "External Access"
        Browser["Browser<br/>localhost:8080"]
        MCPClient["MCP Clients<br/>localhost:3333"]
    end
    
    EnvFile --> Entrypoint
    ConfigDir -->|"ro mount"| Entrypoint
    ConfigDir -->|"ro mount"| MCPServer
    OutputDir -->|"rw mount"| TrendRadarApp
    OutputDir -->|"ro mount"| MCPStorage
    
    Entrypoint --> RunMode
    RunMode -->|"once"| OnceMode
    RunMode -->|"cron"| CronMode
    
    CronMode --> TrendRadarApp
    OnceMode --> TrendRadarApp
    
    Entrypoint -.optional.-> WebServer
    
    TrendRadarApp --> OutputDir
    
    Browser -.HTTP GET.-> WebServer
    MCPClient -.HTTP POST.-> MCPServer
    
    WebServer -.serves.-> OutputDir
```

Sources: [docker/docker-compose.yml:1-72](), [docker/entrypoint.sh:1-50](), [docker/Dockerfile:1-81]()

---

## Service Configuration: trendradar

The `trendradar` service is the core data collection and notification system. It runs continuously using the `restart: unless-stopped` policy and executes scheduled tasks based on cron expressions.

### Image and Container

| Property | Value | Description |
|----------|-------|-------------|
| Image | `wantcat/trendradar:latest` | Official pre-built image from Docker Hub |
| Container Name | `trendradar` | Fixed container name for management commands |
| Restart Policy | `unless-stopped` | Survives host reboots, stops only on manual `docker stop` |
| Base Image | `python:3.12-slim-bookworm` | Minimal Debian-based Python 3.12 runtime |

Sources: [docker/docker-compose.yml:2-5](), [docker/Dockerfile:1]()

### Port Mapping

```
127.0.0.1:${WEBSERVER_PORT:-8080}:${WEBSERVER_PORT:-8080}
```

The web server port binds to `127.0.0.1` by default for security, preventing external network access. The `${WEBSERVER_PORT:-8080}` syntax reads from `.env` with `8080` as the default fallback. The Python server in [docker/manage.py]() binds to the port specified in the `WEBSERVER_PORT` environment variable.

Sources: [docker/docker-compose.yml:8](), [docker/.env:7](), [docker/manage.py:15-16]()

### Volume Mounts

| Host Path | Container Path | Mode | Purpose |
|-----------|----------------|------|---------|
| `../config` | `/app/config` | `ro` | Configuration files (read-only prevents accidental modification) |
| `../output` | `/app/output` | `rw` | Persistent storage for SQLite databases, HTML reports, and snapshots |

The relative paths `../config` and `../output` assume `docker-compose.yml` is executed from the `docker/` subdirectory. The read-only mount on `config/` enforces immutability during runtime, requiring a container restart for configuration changes.

Sources: [docker/docker-compose.yml:10-12](), [docker/Dockerfile:75]()

---

## Service Configuration: trendradar-mcp

The `trendradar-mcp` service provides the Model Context Protocol (MCP) interface for AI-powered analysis queries. It is independent of the main service and optional for basic operation.

### Image and Networking

| Property | Value | Description |
|----------|-------|-------------|
| Image | `wantcat/trendradar-mcp:latest` | Separate MCP server image |
| Container Name | `trendradar-mcp` | Fixed name for client configuration |
| Port | `${MCP_HOST:-127.0.0.1}:${MCP_PORT:-3333}:3333` | MCP HTTP server binding |
| Restart Policy | `unless-stopped` | Independent lifecycle from main service |

The MCP service uses the same volume mounts as the main service but typically only requires read access to the `output/` directory to query historical data.

Sources: [docker/docker-compose.yml:58-72](), [docker/.env:80-86]()

---

## Environment Variable Configuration

Docker deployment supports configuration override via environment variables defined in [docker/.env](). Variables are loaded by the `entrypoint.sh` script and take precedence over `config.yaml` values for specific parameters.

### Core Environment Variables

| Category | Variable | Purpose | Example |
|----------|----------|---------|---------|
| **Execution Control** | `RUN_MODE` | `cron` for scheduled, `once` for single execution | `cron` |
| | `CRON_SCHEDULE` | Cron expression for execution frequency | `*/30 * * * *` |
| | `IMMEDIATE_RUN` | Execute immediately on container start | `true` |
| **Web Server** | `WEBSERVER_PORT` | Port binding for web interface | `8080` |
| **Notification Channels** | `FEISHU_WEBHOOK_URL` | Feishu/Lark webhook (multi-account: semicolon-separated) | `url1;url2` |
| | `TELEGRAM_BOT_TOKEN` | Telegram bot token (multi-account: semicolon-separated) | `token1;token2` |
| | `EMAIL_FROM` | Sender email address | `sender@example.com` |
| | `EMAIL_SMTP_SERVER` | SMTP server address | `smtp.gmail.com` |
| **AI Configuration** | `AI_ANALYSIS_ENABLED` | Enable AI analysis push | `true` |
| | `AI_API_KEY` | LiteLLM-compatible API key | `sk-...` |
| | `AI_MODEL` | Model identifier (`provider/model_name`) | `deepseek/deepseek-chat` |
| **Remote Storage** | `S3_ENDPOINT_URL` | S3-compatible storage endpoint | `https://...` |
| | `S3_BUCKET_NAME` | Bucket identifier | `trendradar-data` |

Sources: [docker/.env:1-97](), [docker/docker-compose.yml:14-57]()

---

## Container Lifecycle Management

The container lifecycle is controlled by [docker/entrypoint.sh](), which implements three execution paths based on the `RUN_MODE` environment variable.

### Entrypoint Execution Flow

```mermaid
stateDiagram-v2
    [*] --> CheckConfig: Container Start
    
    CheckConfig --> ValidateFiles: Check config.yaml<br/>frequency_words.txt
    ValidateFiles --> CheckMode: Files Exist
    
    state CheckMode <<choice>>
    CheckMode --> OnceMode: RUN_MODE=once
    CheckMode --> CronMode: RUN_MODE=cron (default)
    CheckMode --> CustomMode: Other value
    
    state OnceMode {
        [*] --> ExecutePython: python -m trendradar
        ExecutePython --> [*]: Exit
    }
    
    state CronMode {
        [*] --> GenerateCrontab: Generate /tmp/crontab
        GenerateCrontab --> ValidateCron: supercronic -test
        ValidateCron --> CheckImmediate: Validation OK
        
        CheckImmediate --> RunImmediately: IMMEDIATE_RUN=true
        CheckImmediate --> StartWebServer: Run Finished
        CheckImmediate --> StartWebServer: IMMEDIATE_RUN=false
        
        StartWebServer --> StartSupercronic: manage.py start_webserver
        StartSupercronic --> SupercronicPID1: exec supercronic<br/>as PID 1
        SupercronicPID1 --> [*]: Running
    }
    
    ValidateFiles --> ErrorExit: Missing files
    ErrorExit --> [*]: Exit code 1
```

Sources: [docker/entrypoint.sh:1-52]()

### Configuration Validation

The entrypoint script performs mandatory validation before execution:

1. **File Existence Check** [docker/entrypoint.sh:5-8](): Verifies `/app/config/config.yaml` and `/app/config/frequency_words.txt` exist.
2. **Cron Syntax Validation** [docker/entrypoint.sh:18-21](): Validates the `CRON_SCHEDULE` format using a regex check and `supercronic -test` [docker/entrypoint.sh:29-32]().
3. **PID 1 Operation** [docker/entrypoint.sh:47](): `supercronic` is executed using `exec` to replace the shell process as PID 1, ensuring proper signal handling for container termination.

---

## Building Custom Images

TrendRadar provides pre-built multi-architecture images, but custom builds are supported for modifications or specific environment requirements.

### Build Process (Dockerfile)

The [docker/Dockerfile]() uses a multi-stage approach and the `uv` package manager for efficient dependency management:

1. **Supercronic Setup** [docker/Dockerfile:5-51](): Downloads and verifies the `supercronic` binary for the specific `TARGETARCH` (amd64 or arm64).
2. **UV Installation** [docker/Dockerfile:54](): Copies the `uv` binary from the official image.
3. **Dependency Layering** [docker/Dockerfile:57-59](): Copies `pyproject.toml` and `uv.lock` first to cache dependency installation.
4. **Project Installation** [docker/Dockerfile:62-65](): Copies the source code and installs the project in a virtual environment located at `/app/.venv`.
5. **Entrypoint Configuration** [docker/Dockerfile:70-81](): Prepares the startup script and sets environment variables like `CONFIG_PATH`.

Sources: [docker/Dockerfile:1-81]()

### Multi-Architecture CI/CD

The GitHub Actions workflow [.github/workflows/docker.yml]() automates the build and push process:

- **Platforms**: `linux/amd64,linux/arm64` [.github/workflows/docker.yml:67]().
- **Triggers**: Tagged releases (`v*` for crawler, `mcp-v*` for MCP) or manual dispatch [.github/workflows/docker.yml:3-19]().
- **Registry**: Pushes to Docker Hub under the `wantcat` organization [.github/workflows/docker.yml:54,116]().

Sources: [.github/workflows/docker.yml:1-134]()

---

## Management Utility (manage.py)

The [docker/manage.py]() script provides internal tools for container management and status reporting.

| Function | Code Entity | Description |
|----------|-------------|-------------|
| Manual Run | `manual_run()` | Triggers a single execution of `python -m trendradar` [docker/manage.py:21-33]() |
| Cron Parsing | `parse_cron_schedule()` | Converts cron expressions into human-readable strings [docker/manage.py:36-114]() |
| Status Check | `show_status()` | Detailed report on PID 1, environment, and file health [docker/manage.py:117-184]() |
| Web Server | `start_webserver()` | Launches a simple HTTP server for the `output/` directory [docker/manage.py:228-251]() |

Sources: [docker/manage.py:1-251]()

---

# Page: Local Python Deployment

# Local Python Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-Cherry-Studio.md](README-Cherry-Studio.md)
- [mcp_server/utils/date_parser.py](mcp_server/utils/date_parser.py)
- [setup-mac.sh](setup-mac.sh)
- [setup-windows-en.bat](setup-windows-en.bat)
- [setup-windows.bat](setup-windows.bat)
- [start-http.bat](start-http.bat)
- [start-http.sh](start-http.sh)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page covers running TrendRadar directly using Python in a local development or server environment. Local Python deployment executes TrendRadar as a native Python process without containerization or cloud automation, storing data in local SQLite databases.

For cloud-based automated execution with remote storage, see [GitHub Actions Deployment](6.1). For containerized deployment with built-in scheduling, see [Docker Deployment](6.2).

Sources: [pyproject.toml:3](), [uv.lock:3]()

---

## Prerequisites

### Python Version

TrendRadar requires **Python 3.12 or higher** as specified in the project metadata [uv.lock:3]().

```bash
# Check your Python version
python --version
```

### Dependency Management (uv)

The project recommends using `uv` for extremely fast dependency resolution and virtual environment management [setup-windows.bat:59-105](), [setup-mac.sh:23-58]().

### Operating System Compatibility

| Platform | Support Status | Native Setup Scripts |
|----------|---------------|----------------------|
| **Windows** | Full support | `setup-windows.bat`, `setup-windows-en.bat` [setup-windows.bat:1-6](), [setup-windows-en.bat:1-6]() |
| **macOS** | Full support | `setup-mac.sh` [setup-mac.sh:1-13]() |
| **Linux** | Full support | Manual setup via `uv sync` [setup-windows.bat:113](), [setup-mac.sh:66]() |

Sources: [uv.lock:3](), [setup-windows.bat:1-181](), [setup-windows-en.bat:1-176](), [setup-mac.sh:1-118]()

---

## Installation and Setup

### Automated Setup (Recommended)

The codebase provides scripts to automate environment creation and dependency installation.

#### Windows
1. Open a terminal in the project root [setup-windows.bat:18-19]().
2. Run `setup-windows.bat` [setup-windows.bat:1-181]() (or `setup-windows-en.bat` for English output [setup-windows-en.bat:1-176]()).
3. The script will:
    - Validate project structure [setup-windows.bat:27-40]().
    - Install `uv` if missing [setup-windows.bat:59-93]().
    - Run `uv sync` to install dependencies from `pyproject.toml` [setup-windows.bat:113-135]().
    - Check for `config/config.yaml` [setup-windows.bat:139-152]().

#### macOS / Linux
1. Open a terminal in the project root [setup-mac.sh:17]().
2. Run `bash setup-mac.sh` [setup-mac.sh:1-118]().
3. The script will:
    - Install `uv` via `curl` if missing [setup-mac.sh:23-58]().
    - Run `uv sync` to create a virtual environment in `.venv` [setup-mac.sh:66-73]().
    - Verify configuration files [setup-mac.sh:80-84]().

### Manual Installation

If you prefer manual control:

```bash
# Install uv
pip install uv

# Sync dependencies and create venv
uv sync
```

Sources: [setup-windows.bat:1-181](), [setup-windows-en.bat:1-176](), [setup-mac.sh:1-118]()

---

## Execution Methods

### 1. TrendRadar Core (Crawler & Analyzer)

To run the main news aggregation and analysis logic:

```bash
# Run using the entry point defined in pyproject.toml
uv run trendradar

# Or run as a module
uv run python -m trendradar
```

The `trendradar` command maps to the core execution module.

### 2. MCP Server (AI Interaction)

The Model Context Protocol (MCP) server allows AI clients (like Claude Desktop or Cherry Studio) to query your local TrendRadar data [README-Cherry-Studio.md:1-154]().

#### STDIO Mode (Subprocess)
Used by IDEs and desktop AI apps [README-Cherry-Studio.md:103-118]().
```bash
uv run trendradar-mcp
```

#### HTTP Mode (Network)
Used for remote access or web-based AI clients [README-Cherry-Studio.md:135-154]().
```bash
# Windows
start-http.bat

# macOS/Linux
./start-http.sh
```
The HTTP server runs on `http://localhost:3333/mcp` by default [start-http.bat:19](), [start-http.sh:17]().

Sources: [start-http.bat:1-25](), [start-http.sh:1-21](), [README-Cherry-Studio.md:1-154]()

---

## Local Deployment Data Flow

The following diagram bridges the **Natural Language Space** (User/AI interactions) to the **Code Entity Space** (Python modules and scripts).

### Local Execution Data Flow
"How local components interact"

```mermaid
graph TD
    subgraph "EntryPoints"
        CLI["trendradar_command"]
        MCP_CLI["trendradar_mcp_command"]
        HTTP_SCRIPT["start_http_script"]
    end

    subgraph "CoreLogic"
        Main["main_py"]
        Ctx["AppContext"]
    end

    subgraph "MCPService"
        Server["mcp_server_server"]
        DateUtil["DateParser"]
    end

    subgraph "LocalStorage"
        DB["sqlite_db"]
        Config["config_yaml"]
    end

    CLI --> Main
    Main --> Ctx
    Ctx --> Config
    Ctx --> DB

    MCP_CLI --> Server
    HTTP_SCRIPT --> Server
    Server --> DateUtil
    Server -.-> DB
```

Sources: [start-http.bat:1-25](), [start-http.sh:1-21](), [mcp_server/utils/date_parser.py:14-121]()

---

## Local AI Integration (MCP)

When running locally, you can connect AI clients to TrendRadar to perform natural language queries on your collected news [README-Cherry-Studio.md:102-130]().

### Date Resolution Logic
The local deployment includes a `DateParser` to translate natural language into SQL-compatible dates for local database queries [mcp_server/utils/date_parser.py:14-90]().

| Natural Language | Resolved to (Example) | Code Entity |
|------------------|-----------------------|-------------|
| "今天" (Today) | `datetime.now()` | `DateParser.CN_DATE_MAPPING` [mcp_server/utils/date_parser.py:18-23]() |
| "最近3天" | `timedelta(days=3)` | `DateParser.RANGE_EXPRESSIONS` [mcp_server/utils/date_parser.py:32-78]() |
| "Last Monday" | Previous Monday date | `DateParser.WEEKDAY_EN` [mcp_server/utils/date_parser.py:86-89]() |

Sources: [mcp_server/utils/date_parser.py:14-90]()

### Natural Language to Tool Mapping
"How AI queries trigger local code"

```mermaid
graph LR
    subgraph "NaturalLanguageInput"
        Q1["Search_News_Query"]
        Q2["Analyze_Trends_Query"]
    end

    subgraph "MCPToolLayer"
        T1["search_news"]
        T2["analyze_trends"]
    end

    subgraph "DateParsing"
        P1["DateParser_parse_date_query"]
    end

    subgraph "DataAccess"
        SQL["SQLite_SELECT"]
    end

    Q1 --> T1
    T1 --> P1
    P1 --> SQL
    Q2 --> T2
    T2 --> SQL
```

Sources: [mcp_server/utils/date_parser.py:92-121]()

---

## Configuration Management

Local deployment relies on primary configuration files located in the `config/` directory [setup-windows.bat:139-152](), [setup-mac.sh:80-84]():

1.  **`config.yaml`**: Main application settings (API keys, enabled platforms, storage paths).
2.  **`frequency_words.txt`**: Keyword filtering rules.
3.  **`timeline.yaml`**: Local execution schedules.

### Initializing Configuration
If `config.yaml` is missing, setup scripts prompt the user to copy the example configuration file [setup-windows.bat:139-147](), [setup-mac.sh:80-84]().

```bash
cp config/config.example.yaml config/config.yaml
```

Sources: [setup-windows.bat:139-152](), [setup-mac.sh:80-84]()

---

## Troubleshooting Local Setup

### Virtual Environment Not Found
If running `start-http.bat` or `start-http.sh` fails with an error indicating the virtual environment was not found, ensure you have executed the respective setup script (`setup-windows.bat` or `setup-mac.sh`) first [start-http.bat:10-16](), [start-http.sh:8-14]().

### UV Command Not Found
If `uv` is not found in your PATH after automated installation attempts, the scripts fall back or instruct manual verification using `where uv` or `which uv` [setup-windows.bat:150-158](), [setup-mac.sh:90]().

### Python Version Mismatch
The project requires Python 3.12+ [uv.lock:3](). Using older versions will cause dependency resolution via `uv sync` to fail [setup-windows.bat:113-133](), [setup-mac.sh:66-73]().

Sources: [uv.lock:3](), [start-http.bat:10-16](), [start-http.sh:8-14](), [setup-windows.bat:113-158](), [setup-mac.sh:66-90]()

---

# Page: Container Management

# Container Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docker/manage.py](docker/manage.py)

</details>



This document covers advanced Docker configuration, build processes, and container lifecycle management for TrendRadar. It provides a high-level overview of the Docker services architecture, runtime scheduling via Supercronic, management utilities, and multi-architecture image builds. 

---

## 7.1 Docker Services and Orchestration

TrendRadar's containerized architecture consists of two primary services: `trendradar` (handling news crawling, analysis, and report generation) and `trendradar-mcp` (providing the Model Context Protocol server for interactive AI querying). Both services utilize strict volume mounts for read-only configurations and persistent output directories.

For details, see [Docker Services and Orchestration](#7.1).

```mermaid
graph TB
    subgraph "Host System"
        HostConfig["config/"]
        HostOutput["output/"]
    end
    
    subgraph "trendradar container"
        Entrypoint["/entrypoint.sh"]
        Supercronic["supercronic (PID 1)"]
        PythonApp["python -m trendradar"]
        ManagePy["manage.py start_webserver"]
        
        Entrypoint --> Supercronic
        Supercronic --> PythonApp
        Entrypoint --> ManagePy
    end
    
    subgraph "trendradar-mcp container"
        MCPServer["python -m mcp_server.server"]
    end
    
    HostConfig -->|"/app/config:ro"| Entrypoint
    HostConfig -->|"/app/config:ro"| MCPServer
    PythonApp -->|"LocalStorageBackend"| HostOutput
    MCPServer -->|"sqlite3"| HostOutput
```

Sources: [docker/Dockerfile:1-81](), [docker/entrypoint.sh:1-52]()

---

## 7.2 Container Lifecycle and Management

The container runtime is governed by `/entrypoint.sh`, which evaluates the `RUN_MODE` environment variable (`cron` or `once`) [docker/entrypoint.sh:10-15](). In `cron` mode, the script validates the `CRON_SCHEDULE` expression [docker/entrypoint.sh:17-21](), generates a temporary crontab [docker/entrypoint.sh:24](), launches the internal web server via `manage.py` [docker/entrypoint.sh:40-42](), and executes `supercronic` as PID 1 to maintain proper signal handling [docker/entrypoint.sh:45-47](). The `manage.py` utility further provides diagnostics, cron expression parsing, and server control [docker/manage.py:1-115]().

For details, see [Container Lifecycle and Management](#7.2).

```mermaid
graph LR
    Start["Container Startup"] --> CheckMode{"RUN_MODE?"}
    CheckMode -->|"once"| RunOnce["python -m trendradar"]
    CheckMode -->|"cron"| ValidateCron["Validate CRON_SCHEDULE"]
    ValidateCron --> GenCron["Generate /tmp/crontab"]
    GenCron --> StartWeb["manage.py start_webserver"]
    StartWeb --> StartSupercronic["exec supercronic"]
```

Sources: [docker/entrypoint.sh:1-52](), [docker/manage.py:1-115]()

---

## 7.3 Building Custom Images

TrendRadar images are built using multi-stage-like optimization patterns with `uv` for ultra-fast dependency resolution and layer caching [docker/Dockerfile:53-65](). The build process leverages Docker Buildx and QEMU within GitHub Actions workflows to support multi-architecture deployments (`linux/amd64` and `linux/arm64`) [.github/workflows/docker.yml:35-73]().

For details, see [Building Custom Images](#7.3).

```mermaid
graph LR
    Dockerfile["docker/Dockerfile"] --> TargetArch["Extract TARGETARCH"]
    TargetArch --> SupercronicInstall["Download Architecture-specific Supercronic"]
    SupercronicInstall --> UVInstall["Copy uv & Sync Dependencies"]
    UVInstall --> BuildImage["Build Final Image (amd64/arm64)"]
```

Sources: [docker/Dockerfile:1-81](), [.github/workflows/docker.yml:1-134]()

---

# Page: Docker Services and Orchestration

# Docker Services and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/crawler.yml](.github/workflows/crawler.yml)
- [docker/.env](docker/.env)
- [docker/Dockerfile.mcp](docker/Dockerfile.mcp)
- [docker/docker-compose-build.yml](docker/docker-compose-build.yml)
- [docker/docker-compose.yml](docker/docker-compose.yml)

</details>



This document describes TrendRadar's dual-container Docker architecture, covering service definitions, volume mounts, networking, and Docker Compose orchestration. It focuses on the structural aspects of how the two containers (`trendradar` and `trendradar-mcp`) are organized and communicate.

For information about container lifecycle management, entrypoint logic, and runtime behavior, see [7.2 Container Lifecycle and Management](). For initial deployment setup, see [6.2 Docker Deployment]().

---

## Dual-Container Architecture

TrendRadar deploys as two independent Docker services that share storage via volume mounts but operate with distinct responsibilities:

1.  **`trendradar`**: News crawler service that runs scheduled data collection, filtering, and notification tasks [docker/docker-compose.yml:2-57]().
2.  **`trendradar-mcp`**: AI analysis service that provides a Model Context Protocol (MCP) server for conversational querying [docker/docker-compose.yml:58-72]().

Diagram 1 illustrates the dual-container architecture, bridging natural language descriptions with code entities and container execution paths.

```mermaid
graph TB
    subgraph "Host System"
        ConfigDir["./config/ (config.yaml, frequency_words.txt)"]
        OutputDir["./output/ (SQLite databases)"]
        EnvFile["./docker/.env"]
    end
    
    subgraph "trendradar Container"
        Supercronic["supercronic (PID 1)"]
        MainApp["python -m trendradar"]
        WebServer["manage.py start_webserver"]
        Port8080["Port 8080 (WEBSERVER_PORT)"]
        
        Supercronic --> MainApp
        WebServer -.optional.-> Port8080
    end
    
    subgraph "trendradar-mcp Container"
        MCPServer["python -m mcp_server.server"]
        Port3333["Port 3333 (MCP_PORT)"]
        
        MCPServer --> Port3333
    end
    
    ConfigDir -->|"ro mount"| trendradar
    ConfigDir -->|"ro mount"| trendradar-mcp
    OutputDir -->|"rw mount"| trendradar
    OutputDir -->|"ro mount"| trendradar-mcp
    EnvFile -.->|"compose reads"| trendradar
    EnvFile -.->|"compose reads"| trendradar-mcp
    
    trendradar -.->|"writes data"| OutputDir
    trendradar-mcp -.->|"reads data"| OutputDir
```

**Design Rationale**: The two-container split enables independent lifecycle management—the crawler can be stopped without affecting MCP queries, and the MCP server can scale independently for heavy AI workloads.

Sources: [docker/docker-compose.yml:1-72](), [docker/docker-compose-build.yml:1-76](), [docker/Dockerfile.mcp:1-33]()

---

## Service Definitions

### trendradar Service

The main crawler service definition in `docker-compose.yml`:

| Property | Value | Purpose |
| :--- | :--- | :--- |
| **Image** | `wantcat/trendradar:latest` | Pre-built image from Docker Hub [docker/docker-compose.yml:3]() |
| **Container Name** | `trendradar` | Fixed name for container management [docker/docker-compose.yml:4]() |
| **Restart Policy** | `unless-stopped` | Auto-restart except manual stop [docker/docker-compose.yml:5]() |
| **Port Binding** | `127.0.0.1:8080:8080` | Web server (localhost only by default) [docker/docker-compose.yml:8]() |
| **Config Volume** | `../config:/app/config:ro` | Read-only config mount [docker/docker-compose.yml:11]() |
| **Output Volume** | `../output:/app/output` | Read-write data storage [docker/docker-compose.yml:12]() |

Key environment variables passed through from `docker/.env`:

```yaml
environment:
  - TZ=Asia/Shanghai
  - WEBSERVER_PORT=${WEBSERVER_PORT:-8080}
  - CRON_SCHEDULE=${CRON_SCHEDULE:-*/30 * * * *}
  - RUN_MODE=${RUN_MODE:-cron}
  - IMMEDIATE_RUN=${IMMEDIATE_RUN:-true}
```

Sources: [docker/docker-compose.yml:2-56](), [docker/docker-compose-build.yml:2-58](), [docker/.env:92-97]()

### trendradar-mcp Service

The MCP server service definition:

| Property | Value | Purpose |
| :--- | :--- | :--- |
| **Image** | `wantcat/trendradar-mcp:latest` | Separate MCP-only image [docker/docker-compose.yml:59]() |
| **Container Name** | `trendradar-mcp` | Fixed name for client config [docker/docker-compose.yml:60]() |
| **Restart Policy** | `unless-stopped` | Always available for queries [docker/docker-compose.yml:61]() |
| **Port Binding** | `127.0.0.1:3333:3333` | MCP HTTP endpoint [docker/docker-compose.yml:64]() |
| **Config Volume** | `../config:/app/config:ro` | Read-only config access [docker/docker-compose.yml:67]() |
| **Output Volume** | `../output:/app/output` | Read-write/shared data access [docker/docker-compose.yml:68]() |

The MCP service configuration focuses on networking:

```yaml
environment:
  - TZ=Asia/Shanghai
  - MCP_PORT=${MCP_PORT:-3333}
```

**Design Note**: The MCP container operates on the shared output directory to allow `mcp_server.server` to query generated SQLite databases and reports.

Sources: [docker/docker-compose.yml:58-72](), [docker/docker-compose-build.yml:60-76](), [docker/.env:80-86]()

---

## Volume Mount Strategy

### Shared Volume Architecture

Both containers mount host directories to synchronize configurations and persist outputs, bridging host directories to container paths like `/app/config` and `/app/output`. Diagram 2 details this mapping.

```mermaid
graph LR
    subgraph "Host Filesystem"
        ConfigHost["../config/ (config.yaml, frequency_words.txt)"]
        OutputHost["../output/ (news/, rss/, html/, txt/)"]
    end
    
    subgraph "trendradar Container"
        ConfigRO1["/app/config (ro)"]
        OutputRW["/app/output (rw)"]
        CrawlerProc["python -m trendradar"]
    end
    
    subgraph "trendradar-mcp Container"
        ConfigRO2["/app/config (ro)"]
        OutputRO["/app/output (rw/ro)"]
        MCPProc["python -m mcp_server.server"]
    end
    
    ConfigHost -->|"bind mount"| ConfigRO1
    ConfigHost -->|"bind mount"| ConfigRO2
    OutputHost <-->|"bind mount"| OutputRW
    OutputHost <-->|"bind mount"| OutputRO
    
    CrawlerProc -->|"writes SQLite DB"| OutputRW
    MCPProc -->|"queries DB"| OutputRO
```

### Mount Details

**Config Mount (`/app/config:ro`)**:
*   **Host Path**: `../config` (relative to `docker/` directory) [docker/docker-compose.yml:11]()
*   **Container Path**: `/app/config` [docker/Dockerfile.mcp:25]()
*   **Mode**: Read-only (`:ro`) [docker/docker-compose.yml:11]()
*   **Contents**: `config.yaml`, `frequency_words.txt` [docker/Dockerfile.mcp:25-26]()
*   **Purpose**: Configuration immutability—containers cannot modify source config.

**Output Mount (`/app/output`)**:
*   **Host Path**: `../output` (relative to `docker/` directory) [docker/docker-compose.yml:12]()
*   **Container Path**: `/app/output` [docker/Dockerfile.mcp:22]()
*   **Contents**: Subdirectories `news/`, `rss/`, `html/`, `txt/`
*   **Purpose**: Persistent storage across container restarts and inter-container data sharing [docker/docker-compose.yml:10-12]()

Sources: [docker/docker-compose.yml:10-12, 66-68](), [docker/docker-compose-build.yml:12-14, 70-72](), [docker/Dockerfile.mcp:21-26]()

---

## Network Configuration

### Port Binding Strategy

Both services bind to addresses defined in `.env` (defaulting to localhost for security):

| Service | Port Binding (Host:Container) | Protocol | Client Access |
| :--- | :--- | :--- | :--- |
| `trendradar` | `127.0.0.1:8080:8080` | HTTP | Web browser via `http://localhost:8080` [docker/docker-compose.yml:8]() |
| `trendradar-mcp` | `127.0.0.1:3333:3333` | HTTP/JSON-RPC | AI clients via `http://127.0.0.1:3333` [docker/docker-compose.yml:64]() |

The port binding syntax ensures external interfaces are not exposed by default, and ports are configurable via `.env` [docker/.env:7, 86]().

Sources: [docker/docker-compose.yml:8, 64](), [docker/.env:7, 86]()

### Inter-Container Communication

The two services coordinate via the shared filesystem. SQLite's file-level locking handles concurrent reads from `mcp_server.server` and writes from `trendradar`.

Sources: [docker/docker-compose.yml:10-12, 66-68]()

---

## Environment Variable Propagation

### Configuration Priority System

Environment variables defined in `.env` are mapped into the container, where the application uses them to override configuration settings.

```mermaid
graph TB
    EnvFile[".env File (docker/.env)"]
    ComposeFile["docker-compose.yml environment"]
    Container["Container Runtime"]
    AppCode["trendradar AppContext"]
    YAMLConfig["config.yaml fallback"]
    
    EnvFile -->|"docker-compose reads"| ComposeFile
    ComposeFile -->|"sets container env"| Container
    Container -->|"os.getenv()"| AppCode
    YAMLConfig -.->|"default values"| AppCode
    
    AppCode -->|"PRIORITY: env > yaml"| FinalConfig["Final Execution Config"]
```

### Variable Mapping Example

| .env Variable | Compose Mapping | Container Env Var | Usage |
| :--- | :--- | :--- | :--- |
| `AI_MODEL=openai/gpt-4o` | `${AI_MODEL:-}` | `AI_MODEL=openai/gpt-4o` | AI Analysis & Translation [docker/docker-compose.yml:45]() |
| `RUN_MODE=cron` | `${RUN_MODE:-cron}` | `RUN_MODE=cron` | Execution mode logic [docker/docker-compose.yml:55]() |
| `CRON_SCHEDULE=*/30 * * * *` | `${CRON_SCHEDULE:-*/30 * * * *}` | `CRON_SCHEDULE=*/30 * * * *` | Crontab generation [docker/docker-compose.yml:54]() |

Sources: [docker/.env:65, 93-95](), [docker/docker-compose.yml:45, 54-55]()

---

## Compose File Variants

### docker-compose.yml (Standard)
Uses pre-built images from Docker Hub (`wantcat/trendradar:latest`). Recommended for most users [docker/docker-compose.yml:3, 59]().

### docker-compose-build.yml (Developer)
Uses local `Dockerfile` and `Dockerfile.mcp` to build images from source [docker/docker-compose-build.yml:3-5, 61-63]().

| Feature | Standard | Developer |
| :--- | :--- | :--- |
| **Image Source** | Docker Hub [docker/docker-compose.yml:3]() | Local Build [docker/docker-compose-build.yml:3]() |
| **Context** | N/A | `..` (Repository Root) [docker/docker-compose-build.yml:4]() |
| **Build Speed** | Instant (Pull) | Slower (Compile/Sync) |

Sources: [docker/docker-compose.yml:1-72](), [docker/docker-compose-build.yml:1-76]()

---

# Page: Container Lifecycle and Management

# Container Lifecycle and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docker/manage.py](docker/manage.py)

</details>



This page details the Docker container lifecycle management for the TrendRadar main service, covering entrypoint initialization (`docker/entrypoint.sh`), execution run modes (`cron` vs `once`), Supercronic scheduling, and container management utilities (`docker/manage.py`).

## Container Initialization Flow

The container initialization process is orchestrated by `docker/entrypoint.sh`, which performs mandatory configuration checks, validates cron expressions, optionally runs an immediate execution, starts the background web server, and launches Supercronic as PID 1 [docker/entrypoint.sh:1-52]().

### Entrypoint Initialization Sequence

```mermaid
graph TB
    Start["Container Start"] --> CheckConfig["Check Configuration Files<br/>/app/config/config.yaml<br/>/app/config/frequency_words.txt"]
    CheckConfig -->|Missing| Exit["Exit with Code 1"]
    CheckConfig -->|Present| CheckMode{"RUN_MODE<br/>Environment Variable"}
    
    CheckMode -->|"once"| OnceMode["Execute Once Mode<br/>exec python -m trendradar"]
    CheckMode -->|"cron" or default| GenCrontab["Generate Crontab<br/>/tmp/crontab<br/>CRON_SCHEDULE variable"]
    
    GenCrontab --> ValidateCron["Validate Crontab<br/>supercronic -test"]
    ValidateCron -->|Invalid| Exit
    ValidateCron -->|Valid| CheckImmediate{"IMMEDIATE_RUN<br/>= true?"}
    
    CheckImmediate -->|true| RunOnce["Execute Immediately<br/>python -m trendradar"]
    CheckImmediate -->|false| StartWebserver
    RunOnce --> StartWebserver["Start Web Server<br/>python manage.py start_webserver"]
    
    StartWebserver --> StartSupercronic["Launch supercronic as PID 1<br/>exec supercronic -passthrough-logs"]
    
    StartSupercronic --> Running["Container Running<br/>supercronic manages schedule"]
```

**Sources:** [docker/entrypoint.sh:1-52]()

### Configuration Validation

The entrypoint validates critical configuration files and cron syntax prior to startup:

| Validation Check | File Path | Failure Action |
|-----------------|-----------|----------------|
| Config file exists | `/app/config/config.yaml` | Exit with error code 1 [docker/entrypoint.sh:5-8]() |
| Frequency words exists | `/app/config/frequency_words.txt` | Exit with error code 1 [docker/entrypoint.sh:5-8]() |
| Crontab format valid | `/tmp/crontab` | Exit with error code 1 via `supercronic -test` [docker/entrypoint.sh:29-32]() |

**Sources:** [docker/entrypoint.sh:4-32]()

## Run Modes

TrendRadar containers support two operational run modes governed by the `RUN_MODE` environment variable.

### Mode Comparison

| Mode | Environment Variable | Execution Pattern | Use Case | PID 1 Process |
|------|---------------------|-------------------|----------|---------------|
| **once** | `RUN_MODE=once` | Single execution then exit | Testing, manual runs, ephemeral tasks | `python -m trendradar` [docker/entrypoint.sh:13]() |
| **cron** | `RUN_MODE=cron` (default) | Scheduled recurring execution | Production deployment | `supercronic` [docker/entrypoint.sh:47]() |

### Once Mode

```bash
RUN_MODE=once
```

In `once` mode, the container executes the TrendRadar crawler exactly once via Python and then terminates:

```bash
exec python -m trendradar
```

**Sources:** [docker/entrypoint.sh:10-14]()

### Cron Mode

```bash
RUN_MODE=cron
CRON_SCHEDULE="*/30 * * * *"
IMMEDIATE_RUN=false
```

When operating in `cron` mode, the container sets up a recurring task schedule using Supercronic.

#### Crontab Generation and Validation

The script checks `CRON_SCHEDULE` against a strict regular expression pattern (`^[0-9*/,[:space:]-]+$`) before writing to `/tmp/crontab` [docker/entrypoint.sh:16-24]().

```bash
echo "$CRON_EXPR cd /app && python -m trendradar" > /tmp/crontab
```

**Sources:** [docker/entrypoint.sh:15-32]()

#### Optional Immediate Execution

If `IMMEDIATE_RUN=true` is set, an initial crawl is triggered immediately before launching the web server and cron daemon [docker/entrypoint.sh:35-38]().

**Sources:** [docker/entrypoint.sh:35-38]()

## Supercronic Scheduler Integration

Supercronic serves as a cron daemon built specifically for containers, avoiding the process tracking limitations of standard Vixie cron. It runs as PID 1 to capture signals properly.

### Process Architecture

```mermaid
graph TB
    subgraph "Container Process Tree"
        PID1["supercronic<br/>PID 1<br/>/usr/local/bin/supercronic"]
        
        PID1 -->|spawns| Job1["python -m trendradar<br/>Scheduled Execution 1"]
        PID1 -->|spawns| Job2["python -m trendradar<br/>Scheduled Execution 2"]
        
        PID1 -.->|background| WebServer["python manage.py start_webserver<br/>Web Server Process"]
    end
    
    subgraph "Configuration"
        CronFile["/tmp/crontab<br/>Schedule Definition"]
    end
    
    CronFile --> PID1
```

**Sources:** [docker/entrypoint.sh:40-47](), [docker/manage.py:121-134]()

### Execution Command

The daemon is invoked with log passthrough enabled so that scheduled crawler outputs appear directly in container logs:

```bash
exec /usr/local/bin/supercronic -passthrough-logs /tmp/crontab
```

**Sources:** [docker/entrypoint.sh:47]()

## Management Utility (`manage.py`)

The `docker/manage.py` script provides administrative and monitoring capabilities inside the container environment.

### Command Reference

| Function Name | Description | Source Reference |
|---------------|-------------|------------------|
| `manual_run()` | Triggers a manual crawl execution via `subprocess.run` | [docker/manage.py:21-34]() |
| `parse_cron_schedule()` | Translates raw cron expressions into human-readable descriptions | [docker/manage.py:36-115]() |
| `show_status()` | Inspects PID 1, environment configurations, files, and uptime | [docker/manage.py:117-233]() |

### System Status Inspection

The `show_status()` routine performs a comprehensive container diagnostic check:
1. **PID 1 Verification**: Inspects `/proc/1/cmdline` to confirm `supercronic` is running as root process [docker/manage.py:124-134]().
2. **Environment & Cron Parsing**: Evaluates `CRON_SCHEDULE`, `RUN_MODE`, and invokes `parse_cron_schedule()` to print human-readable schedules [docker/manage.py:138-151]().
3. **File Checks**: Validates presence of `config.yaml`, `frequency_words.txt`, Supercronic binaries, and crontab files [docker/manage.py:153-184]().
4. **Uptime Calculation**: Computes container uptime using `/proc/1/stat` and `/proc/stat` [docker/manage.py:186-209]().

**Sources:** [docker/manage.py:1-209]()

---

# Page: Building Custom Images

# Building Custom Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.mcp](docker/Dockerfile.mcp)

</details>



This page provides a comprehensive guide to building TrendRadar Docker images from source code. It covers the `docker/Dockerfile` structure [docker/Dockerfile:1-81](), local build procedures using `uv` for dependency management, multi-architecture compilation for `linux/amd64` and `linux/arm64`, and CI/CD automation through GitHub Actions via [.github/workflows/docker.yml]().

---

## 1. Overview and Scope

TrendRadar produces two primary container images:
- **`wantcat/trendradar`**: The main application image containing the crawler engine, scheduler, analysis processor, and notification dispatcher [docker/Dockerfile:1-81]().
- **`wantcat/trendradar-mcp`**: The MCP (Model Context Protocol) server image designed for interactive AI analysis [docker/Dockerfile.mcp:1-33]().

Custom builds are required when you modify core components in `trendradar/`, introduce new dependencies in `pyproject.toml`, target unconventional hardware architectures, or deploy internal forks with custom configurations.

Sources: [docker/Dockerfile:1-81](), [docker/Dockerfile.mcp:1-33](), [.github/workflows/docker.yml:1-134]()

---

## 2. Dockerfile Architecture

### Main Application Dockerfile

The primary container image is defined in `docker/Dockerfile`. It uses a multi-stage layout centered around `python:3.12-slim-bookworm` [docker/Dockerfile:1](), integrating `uv` for fast dependency resolution [docker/Dockerfile:54]() and `supercronic` for task scheduling [docker/Dockerfile:9-48]().

```mermaid
graph TB
    subgraph "DockerBuildContext"
        BaseImage["python:3.12-slim-bookworm<br/>docker/Dockerfile:1"]
        UVBinary["ghcr.io/astral-sh/uv:latest<br/>docker/Dockerfile:54"]
        SupercronicInstall["supercronic-linux-<TARGETARCH><br/>docker/Dockerfile:9-51"]
        PythonDeps["pyproject.toml uv.lock<br/>docker/Dockerfile:57-59"]
        AppSource["trendrader/ docker/manage.py<br/>docker/Dockerfile:62-65"]
        Entrypoint["entrypoint.sh<br/>docker/Dockerfile:70-73"]
    end

    BaseImage --> SupercronicInstall
    UVBinary --> PythonDeps
    SupercronicInstall --> PythonDeps
    PythonDeps --> AppSource
    AppSource --> Entrypoint
```

Sources: [docker/Dockerfile:1-81]()

### Key Build Stages & Implementation Details

| Component | File & Line Range | Role in Build Process |
|-----------|------------------|-----------------------|
| Base Image | [docker/Dockerfile:1-3]() | Establishes `python:3.12-slim-bookworm` working environment in `/app`. |
| Supercronic Binaries | [docker/Dockerfile:6-51]() | Dynamically resolves `TARGETARCH` (`amd64` or `arm64`), downloads `supercronic`, verifies SHA1 sums (`c98bbf82...` or `5ef4ccc3...`), and links it to `/usr/local/bin/supercronic`. |
| Astral `uv` Integration | [docker/Dockerfile:54]() | Copies high-performance package manager binaries (`uv`, `uvx`) from the official Astral registry. |
| Layer Caching for Dependencies | [docker/Dockerfile:57-59]() | Copies `pyproject.toml` and `uv.lock` first, running `uv sync --locked --no-install-project --no-dev` with BuildKit cache mounts (`/root/.cache/uv`). |
| Project Installation | [docker/Dockerfile:62-65]() | Copies source files under `trendradar/` and `manage.py`, then finalizes project installation via `uv sync`. |
| Entrypoint Normalization | [docker/Dockerfile:70-75]() | Copies `entrypoint.sh`, applies `sed` to strip carriage returns (`\r`), sets execute flags, and provisions `/app/config` and `/app/output`. |

Sources: [docker/Dockerfile:1-81]()

---

## 3. MCP Server Dockerfile

The MCP server image `docker/Dockerfile.mcp` is tailored for running the Model Context Protocol service without task-scheduling overhead.

```mermaid
graph LR
    subgraph "MCPBuildPipeline"
        BaseMCP["python:3.12-slim<br/>docker/Dockerfile.mcp:1"]
        UVMCP["Copy uv binary<br/>docker/Dockerfile.mcp:6"]
        SyncDeps["uv sync --locked<br/>docker/Dockerfile.mcp:10-17"]
        CopyMCP["COPY mcp_server/ & trendradar/<br/>docker/Dockerfile.mcp:14-15"]
        ExposePort["EXPOSE 3333<br/>docker/Dockerfile.mcp:30"]
        CmdExec["CMD python -m mcp_server.server<br/>docker/Dockerfile.mcp:33"]
    end

    BaseMCP --> UVMCP
    UVMCP --> SyncDeps
    SyncDeps --> CopyMCP
    CopyMCP --> ExposePort
    ExposePort --> CmdExec
```

Sources: [docker/Dockerfile.mcp:1-33]()

---

## 4. CI/CD Pipeline via GitHub Actions

Automated image builds and publications are orchestrated via [.github/workflows/docker.yml](). The pipeline supports trigger conditions based on Git tags and manual dispatch inputs.

### Pipeline Workflow Logic

```mermaid
graph TB
    subgraph "GitHubActionsWorkflow"
        TriggerEvent["Workflow Trigger<br/>.github/workflows/docker.yml:3-19"]
        CheckTag{"Ref Match?"}
        BuildCrawlerJob["job: build-crawler<br/>.github/workflows/docker.yml:24-73"]
        BuildMCPJob["job: build-mcp<br/>.github/workflows/docker.yml:74-135"]
        QEMUSetup["docker/setup-qemu-action<br/>.github/workflows/docker.yml:35-36"]
        BuildxSetup["docker/setup-buildx-action<br/>.github/workflows/docker.yml:38-42"]
        DockerPush["docker/build-push-action<br/>.github/workflows/docker.yml:61-70"]
    end

    TriggerEvent --> CheckTag
    CheckTag -- "v* (crawler)" --> BuildCrawlerJob
    CheckTag -- "mcp-v* (mcp)" --> BuildMCPJob
    BuildCrawlerJob --> QEMUSetup
    BuildMCPJob --> QEMUSetup
    QEMUSetup --> BuildxSetup
    BuildxSetup --> DockerPush
```

Sources: [.github/workflows/docker.yml:1-134]()

### Build Parameters and Optimization

- **Multi-Platform Support**: Configured via `platforms: linux/amd64,linux/arm64` using `docker/setup-qemu-action` and `docker/setup-buildx-action` [.github/workflows/docker.yml:35-42]().
- **Caching Mechanism**: Uses GitHub Actions cache backend (`type=gha`) for both `cache-from` and `cache-to` with `mode=max` [.github/workflows/docker.yml:71-72]().
- **Tagging Strategy**: Metadata actions parse semantic versions (`type=semver`) for crawler images and custom tag-stripping scripts for MCP version prefixes [.github/workflows/docker.yml:52-59](), [.github/workflows/docker.yml:100-110]().

Sources: [.github/workflows/docker.yml:1-134]()

---

## 5. Multi-Architecture Support

TrendRadar builds native packages across multiple CPU architectures using BuildKit's `TARGETARCH` argument. 

| Architecture | Identifier | Supercronic Binary | Checksum Verification |
|--------------|------------|--------------------|-----------------------|
| Intel/AMD 64-bit | `amd64` | `supercronic-linux-amd64` | `c98bbf82c5f648aaac8708c182cc83046fe48423` [docker/Dockerfile:13-15]() |
| ARM 64-bit | `arm64` | `supercronic-linux-arm64` | `5ef4ccc3d43f12d0f6c3763758bc37cc4e5af76e` [docker/Dockerfile:18-20]() |

Sources: [docker/Dockerfile:6-27]()

---

## 6. Local Build and Customization Procedures

To build TrendRadar container images locally, ensure your build context is set to the repository root directory [.dockerignore:1-35]().

```bash
# Build main crawler image locally
docker build -t wantcat/trendradar:local -f docker/Dockerfile .

# Build MCP server image locally
docker build -t wantcat/trendradar-mcp:local -f docker/Dockerfile.mcp .
```

### Adding Custom Dependencies
1. Modify `pyproject.toml` to include your target library.
2. Run `uv lock` in your host environment to regenerate `uv.lock`.
3. Execute `docker build` to let the container layer rebuild the virtual environment via `uv sync` [docker/Dockerfile:58-65]().

Sources: [docker/Dockerfile:1-81](), [docker/Dockerfile.mcp:1-33](), [.dockerignore:1-35]()

---

# Page: MCP AI Analysis System

# MCP AI Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-MCP-FAQ-EN.md](README-MCP-FAQ-EN.md)
- [README-MCP-FAQ.md](README-MCP-FAQ.md)
- [mcp_server/__init__.py](mcp_server/__init__.py)
- [mcp_server/server.py](mcp_server/server.py)
- [mcp_server/tools/system.py](mcp_server/tools/system.py)
- [trendradar/core/loader.py](trendradar/core/loader.py)
- [version_mcp](version_mcp)

</details>



The MCP AI Analysis System provides conversational access to TrendRadar news data through the Model Context Protocol (MCP), enabling natural language queries, trend analysis, and data insights using AI clients. This system operates independently from the core crawling and notification pipeline, serving as an optional analytical layer that transforms stored news data into AI-accessible insights.

For a comprehensive guide, the system is organized into the following child topics:
- [MCP Server Overview and Setup](#8.1) — Introduce MCP protocol, server architecture, deployment modes (HTTP vs STDIO), services layer, and data access patterns
- [Analysis Tools Reference](#8.2) — Document all MCP tools including date resolution, news queries, trend analysis, storage sync, notifications, and system management
- [Client Integration Guide](#8.3) — Configure MCP clients (Cherry Studio, Claude Desktop, Cursor, Cline) to connect to TrendRadar MCP server

Sources: [mcp_server/__init__.py:1-8](), [version_mcp:1](), [mcp_server/server.py:1-27](), [README-MCP-FAQ.md:7-43]()

## System Architecture & Components

The MCP server is built using the **FastMCP 2.0** framework [mcp_server/server.py:27](). It acts as a bridge between AI clients and the underlying TrendRadar data services, supporting 21 specialized tools across multiple functional categories [mcp_server/__init__.py:8](), [README-MCP-FAQ.md:13-42]().

```mermaid
graph TB
    subgraph AIClients["AI Clients"]
        Claude["Claude Desktop<br/>(STDIO)"]
        Cherry["Cherry Studio<br/>(HTTP)"]
        Cursor["Cursor IDE<br/>(HTTP)"]
    end
    
    subgraph MCPServer["mcp_server/"]
        ServerPy["server.py<br/>FastMCP('trendradar-news')<br/>Resource & Tool Handlers"]
        DataService["services/data_service.py<br/>DataService Class<br/>Unified Query Logic"]
        ParserService["services/parser_service.py<br/>ParserService Class<br/>DB/Config Parsing"]
        
        ServerPy --> DataService
        DataService --> ParserService
    end
    
    subgraph StorageLayer["Data Layer"]
        SQLite["SQLite DBs<br/>output/news/*.db<br/>output/rss/*.db"]
        Config["config.yaml<br/>frequency_words.txt"]
        
        ParserService --> SQLite
        ParserService --> Config
    end
    
    AIClients <--> ServerPy
```

For detailed deployment modes, transport configurations, and server architecture internals, see [MCP Server Overview and Setup](#8.1).

Sources: [mcp_server/server.py:26-44](), [mcp_server/services/data_service.py:17-45]()

## Analysis Tools Overview

The server exposes a wide range of tools designed to let AI models query historical data, inspect system health, parse natural language dates, and execute targeted searches without directly parsing raw files.

For the full specification of all available tools, parameters, and invocation patterns, see [Analysis Tools Reference](#8.2).

Sources: [README-MCP-FAQ.md:13-42](), [mcp_server/server.py:118-240]()

## Client Integration

Connecting AI assistants to TrendRadar is supported via multiple popular desktop environments and editors using either STDIO or HTTP transport configurations.

For step-by-step setup guides for clients like Cherry Studio, Claude Desktop, Cursor, and Cline, see [Client Integration Guide](#8.3).

Sources: [mcp_server/server.py:1-12](), [README-MCP-FAQ.md:86-93]()

---

# Page: MCP Server Overview and Setup

# MCP Server Overview and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-MCP-FAQ-EN.md](README-MCP-FAQ-EN.md)
- [README-MCP-FAQ.md](README-MCP-FAQ.md)
- [mcp_server/server.py](mcp_server/server.py)
- [mcp_server/services/cache_service.py](mcp_server/services/cache_service.py)
- [mcp_server/services/data_service.py](mcp_server/services/data_service.py)
- [mcp_server/services/parser_service.py](mcp_server/services/parser_service.py)
- [mcp_server/utils/__init__.py](mcp_server/utils/__init__.py)
- [mcp_server/utils/validators.py](mcp_server/utils/validators.py)
- [tests/test_config_serialization.py](tests/test_config_serialization.py)

</details>



## Purpose and Scope

This document introduces the TrendRadar MCP (Model Context Protocol) Server, a standalone service that provides natural language access to TrendRadar's news aggregation data. The MCP Server enables AI assistants to query, analyze, and interact with collected news data through a suite of specialized tools.

This page covers the server's architecture, deployment modes (HTTP and STDIO), data access patterns, and setup procedures. For details on the available analysis tools and their usage, see [Analysis Tools Reference](#8.2). For configuring specific MCP clients to connect to the server, see [Client Integration Guide](#8.3).

**Note**: The MCP Server is an optional, independent component. The core TrendRadar news aggregation and notification system operates independently and does not require MCP to function.

**Sources**: [mcp_server/__init__.py:1-8](), [mcp_server/server.py:1-6]()

---

## What is Model Context Protocol?

Model Context Protocol (MCP) is an open standard that enables AI applications to securely access external data sources and tools through a standardized interface. MCP defines a client-server architecture where:

- **MCP Servers** expose resources (data) and tools (functions).
- **MCP Clients** (AI assistants like Claude Desktop, Cherry Studio, Cursor) connect to servers and invoke tools on behalf of users.
- Communication occurs via JSON-RPC 2.0 over either STDIO (stdin/stdout pipes) or HTTP/SSE (Server-Sent Events).

TrendRadar implements an MCP Server using the `FastMCP` framework [mcp_server/server.py:27](), exposing its SQLite news databases as queryable resources and providing tools for trend detection, sentiment analysis, and system management.

**Sources**: [mcp_server/server.py:1-27](), [README-MCP-FAQ.md:7-42]()

---

## TrendRadar MCP Server Architecture

The following diagram illustrates how the MCP Server integrates with TrendRadar's storage layer and external AI clients:

```mermaid
graph TB
    subgraph "External Clients"
        CherryStudio["CherryStudio (HTTP/SSE)"]
        ClaudeDesktop["ClaudeDesktop (STDIO)"]
        Cursor["CursorIDE (STDIO)"]
    end
    
    subgraph "MCP Server Process"
        MCPServer["mcp_server/server.py<br/>FastMCP('trendradar-news')"]
        
        subgraph "Tool Groups"
            DataQuery["DataQueryTools<br/>mcp_server/tools/data_query.py"]
            Analytics["AnalyticsTools<br/>mcp_server/tools/analytics.py"]
            Search["SearchTools<br/>mcp_server/tools/search_tools.py"]
            System["SystemManagementTools<br/>mcp_server/tools/system.py"]
        end
        
        subgraph "Service Layer"
            DataService["DataService<br/>mcp_server/services/data_service.py"]
            ParserService["ParserService<br/>mcp_server/services/parser_service.py"]
            CacheService["CacheService<br/>mcp_server/services/cache_service.py"]
        end
    end
    
    subgraph "Storage Layer"
        LocalDB[("SQLite Databases<br/>output/news/*.db<br/>output/rss/*.db")]
    end
    
    CherryStudio -->|"HTTP/SSE"| MCPServer
    ClaudeDesktop -->|"STDIO"| MCPServer
    Cursor -->|"STDIO"| MCPServer
    
    MCPServer --> DataQuery
    MCPServer --> Analytics
    MCPServer --> Search
    MCPServer --> System
    
    DataQuery --> DataService
    Analytics --> DataService
    Search --> DataService
    System --> DataService
    
    DataService --> ParserService
    ParserService --> LocalDB
    DataService --> CacheService
    
    style MCPServer fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: MCP Server Integration Architecture**

### Key Components

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| **FastMCP App** | `mcp_server/server.py` | The main entry point using `FastMCP` to register tools and resources [mcp_server/server.py:27](). |
| **Tool Registry** | `mcp_server/tools/` | Modules containing class-based tool implementations like `DataQueryTools` and `SystemManagementTools` [mcp_server/server.py:14-21](). |
| **Data Service** | `mcp_server/services/data_service.py` | Orchestrates data retrieval between tools and parsers [mcp_server/services/data_service.py:17-45](). |
| **Parser Service** | `mcp_server/services/parser_service.py` | Handles low-level SQLite queries for `news` and `rss` types [mcp_server/services/parser_service.py:20-123](). |
| **Cache Service** | `mcp_server/services/cache_service.py` | Provides TTL-based caching to optimize AI token usage and response times [mcp_server/services/cache_service.py:60-148](). |

**Sources**: [mcp_server/server.py:12-44](), [mcp_server/services/parser_service.py:1-7](), [mcp_server/services/cache_service.py:1-5](), [mcp_server/services/data_service.py:17-45]()

---

## Deployment Modes

The MCP Server supports two operational modes, selected based on how it is launched:

```mermaid
graph LR
    subgraph "HTTP Server Mode"
        HTTPEntry["python -m mcp_server"]
        FastMCP_HTTP["FastMCP HTTP Server"]
        Port3333["0.0.0.0:3333<br/>SSE Endpoint"]
        
        HTTPEntry --> FastMCP_HTTP
        FastMCP_HTTP --> Port3333
    end
    
    subgraph "STDIO Mode"
        STDIOEntry["MCP Client Process"]
        MCPProtocol["JSON-RPC over STDIO"]
        Pipes["stdin / stdout"]
        
        STDIOEntry --> MCPProtocol
        MCPProtocol --> Pipes
    end
    
    Port3333 -.connection.-> CherryStudio["CherryStudio"]
    Pipes -.connection.-> ClaudeDesktop["ClaudeDesktop"]
```

**Diagram: MCP Server Deployment Modes**

### HTTP Server Mode
**Use Case**: Docker deployment or centralized server accessible to web-based MCP clients.
- Runs as a persistent background process.
- Listens on `0.0.0.0:3333` by default.
- Uses Server-Sent Events (SSE) for streaming.

### STDIO Mode
**Use Case**: Local development and desktop AI assistants (Claude Desktop, Cursor, Cline).
- Launched as a child process by the MCP client.
- Communication via standard input/output pipes.
- Lifecycle is managed by the client application.

**Sources**: [mcp_server/server.py:1-6](), [README-MCP-FAQ.md:86-93]()

---

## Data Access and Resolution

The MCP server employs specific logic to ensure data consistency, particularly regarding time and storage.

### Date Resolution
AI models often struggle with relative time (e.g., "last week"). The server provides `resolve_date_range` [mcp_server/server.py:119-168]() to convert natural language into absolute ISO dates using the server's local clock via `DateParser` [mcp_server/server.py:170]().

### Storage Access Pattern
The `ParserService` constructs paths to SQLite databases based on the requested date and data type:
- **Path Template**: `output/{db_type}/{date_str}.db` [mcp_server/services/parser_service.py:77]()
- **News Queries**: Accesses `news_items`, `platforms`, and `rank_history` tables [mcp_server/services/parser_service.py:144-181]().
- **RSS Queries**: Accesses `rss_items` and `rss_feeds` tables [mcp_server/services/parser_service.py:225-230]().

### Caching
To prevent redundant database hits and reduce latency, the `CacheService` implements a TTL (Time-To-Live) mechanism, defaulting to 15 minutes (900 seconds) [mcp_server/services/cache_service.py:73-84]().

**Sources**: [mcp_server/server.py:119-171](), [mcp_server/services/parser_service.py:63-80](), [mcp_server/services/cache_service.py:69-89]()

---

## Setup Instructions

### Prerequisites
1. **Python 3.10+**: Recommended for `asyncio` and `fastmcp` compatibility.
2. **TrendRadar Data**: Ensure the core system has run at least once to generate `output/` databases.

### Docker Setup
The MCP server is typically run as a separate service in a containerized environment.

1. **Volume Mounts**: Ensure the `output` directory is shared between the main TrendRadar container and the MCP container.
2. **Environment**: Set `PYTHONPATH` to include the project root.

### Client Configuration (STDIO)
To configure a client like Claude Desktop, add the following to your configuration file:

```json
{
  "mcpServers": {
    "trendradar": {
      "command": "python",
      "args": ["-m", "mcp_server"],
      "cwd": "/path/to/TRENDRADAR",
      "env": {
        "PYTHONPATH": "/path/to/TRENDRADAR"
      }
    }
  }
}
```

### Manual Triggering
The MCP server allows manual triggering of the core crawler via the `trigger_crawl` tool [mcp_server/tools/system.py:201-240](). This tool:
1. Loads configuration from `config/config.yaml`.
2. Filters platforms based on user input.
3. Returns the status of the task, including success/failure and number of items fetched.

**Sources**: [mcp_server/tools/system.py:16-56](), [README-MCP-FAQ.md:77-93]()

---

# Page: Analysis Tools Reference

# Analysis Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_server/tools/__init__.py](mcp_server/tools/__init__.py)
- [mcp_server/tools/analytics.py](mcp_server/tools/analytics.py)
- [mcp_server/tools/article_reader.py](mcp_server/tools/article_reader.py)
- [mcp_server/tools/config_mgmt.py](mcp_server/tools/config_mgmt.py)
- [mcp_server/tools/data_query.py](mcp_server/tools/data_query.py)
- [mcp_server/tools/notification.py](mcp_server/tools/notification.py)
- [mcp_server/tools/search_tools.py](mcp_server/tools/search_tools.py)
- [mcp_server/tools/storage_sync.py](mcp_server/tools/storage_sync.py)
- [mcp_server/utils/errors.py](mcp_server/utils/errors.py)
- [tests/test_storage_sync.py](tests/test_storage_sync.py)

</details>



This page documents the full suite of MCP (Model Context Protocol) analysis tools available in TrendRadar. These tools enable AI models to perform conversational analysis, smart retrieval, data synchronization, notification pushes, and system management using aggregated news data.

For information about setting up the MCP server and transport modes, see [MCP Server Overview and Setup](). For integrating AI clients, see [Client Integration Guide]().

---

## Tool Architecture Overview

The MCP server acts as a bridge between AI clients and the TrendRadar core services. Tools are implemented as methods within specialized class entities that utilize `DataService` for persistence access and parsers for file and database handling.

### Code-to-System Mapping: Analysis Pipeline

The following diagram bridges natural language tool calls to the underlying code entities:

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Query[""Show me AI trends""]
        NL_Search[""Search for Tesla""]
    end

    subgraph "CodeEntitySpace"
        direction TB
        T_Query["DataQueryTools.get_trending_topics()"]
        T_Search["SearchTools.search_news_unified()"]
    end

    subgraph "ServiceLayer"
        DS["DataService"]
    end

    subgraph "DataLayer"
        DB[("SQLite: output/news/*.db")]
    end

    NL_Query --> T_Query
    NL_Search --> T_Search
    
    T_Query --> DS
    T_Search --> DS
    DS --> DB
```
**Sources:** [mcp_server/tools/data_query.py:23-33](), [mcp_server/tools/search_tools.py:18-28](), [mcp_server/services/data_service.py:17-44]()

---

## Parameter Validation and Resolution

TrendRadar employs a robust validation layer to handle natural language inputs from AI clients, particularly for dates, platform lists, keywords, and thresholds.

### Validation Flow Diagram

```mermaid
graph TD
    Input["MCPToolArgument"] --> Validator["validators.py"]
    
    subgraph "ValidationLogic"
        V_Date["validate_date_range()"]
        V_Platform["validate_platforms()"]
        V_Limit["validate_limit()"]
        V_Keyword["validate_keyword()"]
    end
    
    V_Platform --> ConfigCheck["Check config.yaml"]
    V_Date --> Resolve["Resolve ISO / Relative Dates"]
    
    ConfigCheck --> Output["ValidatedPythonObject"]
    Resolve --> Output
```
**Sources:** [mcp_server/utils/validators.py:1-254](), [mcp_server/tools/data_query.py:10-20]()

---

## Tool Reference: Data Query & Search

### get_latest_news
Retrieves the most recent batch of crawled news items.
*   **Implementation:** `DataQueryTools.get_latest_news` [mcp_server/tools/data_query.py:35-40]()
*   **Data Flow:** Calls `DataService.get_latest_news` which reads the latest SQLite databases under `output/` [mcp_server/services/data_service.py:46-118]().
*   **Key Parameters:** `platforms` (list), `limit` (default 50), `include_url` (bool).

### search_news_unified
Comprehensive search across hotlists and RSS feeds.
*   **Implementation:** `SearchTools.search_news_unified` [mcp_server/tools/search_tools.py:30-77]()
*   **Search Modes:**
    *   `keyword`: Exact matching.
    *   `fuzzy`: Similarity-based matching using `SequenceMatcher` [mcp_server/tools/search_tools.py:136-139]().
    *   `entity`: Weight-based entity search.
*   **Ranking:** Supports `relevance`, `weight` (rank/frequency/hotness), and `date` [mcp_server/tools/search_tools.py:184-192]().

### get_trending_topics
Analyzes frequency of keywords or extracts trending terms.
*   **Implementation:** `DataQueryTools.get_trending_topics` [mcp_server/tools/data_query.py:159-186]()
*   **Extract Modes:**
    *   `keywords`: Uses pre-configured `frequency_words.txt`.
    *   `auto_extract`: Extracts high-frequency terms from news titles dynamically using built-in stopwords [mcp_server/services/data_service.py:20-34]().

**Sources:** [mcp_server/tools/data_query.py:35-233](), [mcp_server/tools/search_tools.py:30-192]()

---

## Tool Reference: Advanced Analytics

### analyze_topic_trend_unified
Performs time-series analysis, lifecycle tracking, anomaly detection, and prediction on specific topics.
*   **Implementation:** `AnalyticsTools.analyze_topic_trend_unified` [mcp_server/tools/analytics.py:178-210]()
*   **Sub-modes:**
    *   `trend`: Tracks frequency over time with configurable granularity (`day`/`hour`).
    *   `lifecycle`: Analyzes a topic's emergence, peak, and fade stages.
    *   `viral`: Detects sudden hotness spikes exceeding a given `threshold` (default 3.0).
    *   `predict`: Predicts future trajectory based on past momentum.
*   **Weight Configuration:** Leverages `calculate_news_weight` which extracts weights from `config.yaml` (`advanced.weight`), defaulting to Rank (60%), Frequency (30%), and Hotness (10%) [mcp_server/tools/analytics.py:35-96]().

### analyze_data_insights_unified
Comparative insights across platforms and keywords.
*   **Implementation:** `AnalyticsTools.analyze_data_insights_unified` [mcp_server/tools/analytics.py:111-139]()
*   **Insight Types:**
    *   `platform_compare`: Compares focus on specific topics across platforms.
    *   `platform_activity`: Analyzes posting frequency and active hours.
    *   `keyword_cooccur`: Evaluates keyword co-occurrence patterns [mcp_server/tools/analytics.py:142-162]().

**Sources:** [mcp_server/tools/analytics.py:35-210]()

---

## Tool Reference: System, Storage, and Reading

### get_current_config
Retrieves system configuration sections.
*   **Implementation:** `ConfigManagementTools.get_current_config` [mcp_server/tools/config_mgmt.py:41-55]()
*   **Sections:** `all`, `crawler`, `push`, `keywords`, `weights` [mcp_server/tools/config_mgmt.py:46]().

### sync_from_remote
Synchronizes database files from S3-compatible storage backends.
*   **Implementation:** `StorageSyncTools.sync_from_remote` [mcp_server/tools/storage_sync.py:213-222]()
*   **Logic:** Uses `RemoteStorageBackend` and S3 client to pull missing `.db` files into the local `output/` structure [mcp_server/tools/storage_sync.py:88-102]().

### read_article & read_articles_batch
Converts web URLs into LLM-friendly Markdown format.
*   **Implementation:** `ArticleReaderTools.read_article` and `ArticleReaderTools.read_articles_batch` [mcp_server/tools/article_reader.py:58-62, 139-144]()
*   **Rate Control:** Interfaces with Jina AI Reader (`https://r.jina.ai`) enforcing a 5-second `BATCH_INTERVAL` and a maximum batch size of 5 pages [mcp_server/tools/article_reader.py:18-21, 161-162]().

**Sources:** [mcp_server/tools/config_mgmt.py:41-83](), [mcp_server/tools/storage_sync.py:88-102](), [mcp_server/tools/article_reader.py:18-62]()

---

## Notification and System Management Tools

### push_notification
Sends custom messages to configured channels with automatic formatting and batching.
*   **Implementation:** `NotificationTools.push_notification` [mcp_server/tools/notification.py:240-260]()
*   **Batching & Splitting:** Automatically splits long payloads based on channel byte limits (e.g., 4000 bytes for Telegram, Bark, Slack) [mcp_server/tools/notification.py:73-83]() using paragraph/line boundary rules [mcp_server/tools/notification.py:97-111]().
*   **Formatting:** Converts common Markdown to channel-specific syntax via `_format_for_channel()` [mcp_server/tools/notification.py:163-193]().

### Code-to-System Mapping: Notification & Push Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Push[""Push alert message to Telegram""]
    end

    subgraph "CodeEntitySpace"
        T_Notify["NotificationTools.push_notification()"]
        F_Format["_format_for_channel()"]
        F_Split["_split_text_into_batches()"]
    end

    subgraph "ExternalChannels"
        TG["Telegram API"]
        FS_Chan["Feishu Webhook"]
        SLK["Slack Webhook"]
    end

    NL_Push --> T_Notify
    T_Notify --> F_Format
    F_Format --> F_Split
    F_Split --> TG
    F_Split --> FS_Chan
    F_Split --> SLK
```
**Sources:** [mcp_server/tools/notification.py:73-193](), [tests/test_storage_sync.py:27-56]()

**Sources:** [mcp_server/tools/notification.py:39-225](), [mcp_server/tools/article_reader.py:9-57]()

---

# Page: Client Integration Guide

# Client Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-Cherry-Studio.md](README-Cherry-Studio.md)
- [README-MCP-FAQ-EN.md](README-MCP-FAQ-EN.md)
- [README-MCP-FAQ.md](README-MCP-FAQ.md)
- [mcp_server/server.py](mcp_server/server.py)
- [setup-windows.bat](setup-windows.bat)
- [tests/test_mcp_stdio.py](tests/test_mcp_stdio.py)

</details>



This page details how to configure Model Context Protocol (MCP) clients—such as Cherry Studio, Claude Desktop, Cursor, and Cline—to connect to the TrendRadar MCP server (`mcp_server/server.py`) for interactive AI-driven analysis of news data, RSS feeds, and trending topics.

For background on the server's architecture and setup, see [8.1 MCP Server Overview and Setup](). For a comprehensive reference of available analytics operations, see [8.2 Analysis Tools Reference]().

**Scope**: This guide targets v3.1.7 and assumes a functional local or remote TrendRadar MCP server instance.

---

## Connection Methods Overview

The TrendRadar MCP server supports two transport mechanisms: **STDIO** (standard input/output stream) and **HTTP** (Streamable HTTP protocol via FastMCP). 

| Protocol | Transport Class | Typical Client Location | Server Process Model | Configuration Complexity |
|----------|-----------------|-------------------------|----------------------|--------------------------|
| **STDIO** | `stdio` | Local machine | Subprocess spawned by client (`mcp_server.server`) | Low (managed process) |
| **HTTP** | `streamableHttp` | Local or remote | Long-running container or server on port `3333` | Medium (URL endpoint required) |

### Connection and Initialization Flow

The following diagram illustrates how clients bridge natural language prompts to code entities within `mcp_server/server.py` across both transport modes:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["User: 'Show latest news'"]
        NL2["User: 'Analyze trend for AI'"]
    end

    subgraph "ClientSpace"
        CS1["Cherry Studio (HTTP)"]
        CS2["Claude Desktop / Cursor (STDIO)"]
    end

    subgraph "CodeEntitySpace"
        SRV["mcp_server/server.py:mcp"]
        GT["mcp_server/server.py:_get_tools()"]
        DT["mcp_server/server.py:get_latest_news()"]
        DR["mcp_server/server.py:resolve_date_range()"]
    end

    NL1 --> CS1
    NL2 --> CS2
    CS1 -- "POST /mcp" --> SRV
    CS2 -- "stdin/stdout" --> SRV
    SRV --> GT
    GT --> DT
    GT --> DR
```

Sources: [mcp_server/server.py:1-44](), [tests/test_mcp_stdio.py:57-67]()

---

## Cherry Studio Configuration

Cherry Studio is a cross-platform desktop GUI client supporting MCP extensions via HTTP transport.

### Prerequisites
- TrendRadar server running in HTTP mode on port `3333`.
- Cherry Studio installed (`README-Cherry-Studio.md:8-19`).

### Configuration Steps
1. Open Cherry Studio and navigate to **Settings** → **MCP**.
2. Click **Add Server** and configure the fields:
   - **Name**: `TrendRadar`
   - **Type**: `streamableHttp` [README-Cherry-Studio.md:152]()
   - **URL**: `http://localhost:3333/mcp` [README-Cherry-Studio.md:153]()
3. Save the configuration and verify the connection indicator turns green.

Sources: [README-Cherry-Studio.md:81-99](), [README-Cherry-Studio.md:149-154]()

---

## Claude Desktop Configuration

Claude Desktop integrates local Python-based MCP servers using JSON configuration files combined with `uv` or Python interpreters.

### Configuration File Paths
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

### JSON Configuration Structure

Configure the server using the subprocess arguments generated by `setup-windows.bat`:

```json
{
  "mcpServers": {
    "trendradar": {
      "command": "uv",
      "args": [
        "--directory",
        "C:/path/to/TrendRadar",
        "run",
        "python",
        "-m",
        "mcp_server.server"
      ]
    }
  }
}
```

Sources: [setup-windows.bat:165-176]()

---

## Cursor and Cline Configuration

Cursor and Cline (VS Code extensions) accept custom environment parameters and working directories (`cwd`) to locate local Python modules.

### Configuration Snippet

```json
{
  "mcpServers": {
    "trendradar": {
      "command": "python",
      "args": ["-m", "mcp_server.server"],
      "cwd": "/absolute/path/to/TrendRadar",
      "env": {
        "PYTHONPATH": "/absolute/path/to/TrendRadar"
      }
    }
  }
}
```

**Implementation Details**:
- `cwd`: Must point to the repository root so `mcp_server/server.py` can initialize database handles inside `output/`.
- `PYTHONPATH`: Ensures `mcp_server` package resolution succeeds.

Sources: [mcp_server/server.py:33-44](), [tests/test_mcp_stdio.py:45-56]()

---

## Connection Testing and Debugging

To verify that tool schemas are correctly exposed and communication is functioning, you can trace tool execution.

### Tool Invocation Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        N1["'Analyze last 7 days'"]
    end

    subgraph "CodeEntitySpace"
        C1["mcp_server/server.py:resolve_date_range()"]
        C2["mcp_server/utils/date_parser.py:DateParser"]
        C3["mcp_server/server.py:search_news()"]
    end

    N1 --> C1
    C1 --> C2
    C2 -- "ISO date_range" --> C3
```

### Common Troubleshooting

| Symptom | Code / Root Cause | Resolution |
|---|---|---|
| `ModuleNotFoundError` | `PYTHONPATH` unset or incorrect | Set `PYTHONPATH` to project root in client config [tests/test_mcp_stdio.py:50]() |
| `Database not found` | Invalid `cwd` or missing output directory | Set `cwd` to TrendRadar root [mcp_server/server.py:36-43]() |
| High Token Usage | `include_url=True` requested by default | Server sets `include_url=False` by default [mcp_server/server.py:193]() |

Sources: [mcp_server/server.py:118-171](), [tests/test_mcp_stdio.py:45-67]()

---

# Page: Understanding Output and Reports

# Understanding Output and Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trendradar/report/__init__.py](trendradar/report/__init__.py)
- [trendradar/report/formatter.py](trendradar/report/formatter.py)
- [trendradar/report/html.py](trendradar/report/html.py)

</details>



This page provides a high-level overview of TrendRadar's output system, report generation mechanics, and access options. TrendRadar records crawled news data, aggregates hot topics, and compiles human-readable reports and raw data snapshots across local and remote storage backends.

For detailed technical documentation, please refer to the child pages:
- [File Organization and Formats](#9.1)
- [Report Content and Statistics](#9.2)
- [Web Interface and Viewing Options](#9.3)

---

## Output System & File Organization

TrendRadar organizes its persistent data and generated reports inside an `output/` directory structure [trendradar/context.py:211-215]() managed by storage backends. Data is split into SQLite databases for structured historical tracking, plain text snapshots for debugging, and HTML reports for visual browsing [trendradar/storage/sqlite_mixin.py:44-114]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        StorageManager["Storage Manager"]
        LocalStorage["Local File Storage"]
        RemoteStorage["Cloud S3 Storage"]
    end

    subgraph "Code Entity Space"
        StorageMgrClass["trendradar.storage.manager:StorageManager"]
        LocalBackend["trendradar.storage.local:LocalStorageBackend"]
        RemoteBackend["trendradar.storage.remote:RemoteStorageBackend"]
    end

    StorageManager --> StorageMgrClass
    LocalStorage --> LocalBackend
    RemoteStorage --> RemoteBackend

    LocalBackend --> OutDir["output/ directory"]
    RemoteBackend --> S3Bucket["Remote S3 Bucket"]

    Sources: trendradar/storage/manager.py:72-149, trendradar/storage/local.py:82-100, trendradar/storage/remote.py:41-662
```

For complete details on storage layouts, SQLite schema designs, and file retention policies, see [File Organization and Formats](#9.1).

**Sources:** [trendradar/storage/manager.py:72-149](), [trendradar/storage/local.py:82-100](), [trendradar/storage/remote.py:574-650]()

---

## Report Content and Statistics

Reports generated by TrendRadar compile frequency statistics, platform rankings, and AI-powered analytical insights [trendradar/report/generator.py:14-37](). The generation engine aggregates raw title appearances across multiple crawl rounds to compute keyword frequencies, rank trends, and new item flags [trendradar/report/formatter.py:13-46]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        ReportGenerator["Report Generation Engine"]
        DataAggregator["Data Aggregator"]
        AIFormatter["AI Analysis Formatter"]
    end

    subgraph "Code EntitySpace"
        GenModule["trendradar.report.generator:prepare_report_data"]
        HtmlRender["trendradar.report.html:render_html_content"]
        AiFmt["trendradar.ai.formatter:render_ai_analysis_html_rich"]
    end

    ReportGenerator --> GenModule
    DataAggregator --> HtmlRender
    AIFormatter --> AiFmt

    GenModule --> ReportData["Report Stats & New Titles"]
    HtmlRender --> HtmlOutput["Rendered HTML Report"]

    Sources: trendradar/report/generator.py:14-37, trendradar/report/html.py:16-53, trendradar/ai/formatter:1-20
```

For detailed breakdowns of how statistics are calculated, what regions are assembled, and how modes (`daily`, `current`, `incremental`) function, see [Report Content and Statistics](#9.2).

**Sources:** [trendradar/report/generator.py:14-37](), [trendradar/report/html.py:16-53](), [trendradar/report/formatter.py:13-46]()

---

## Web Interface and Viewing Options

Generated reports can be accessed through multiple viewing channels, ranging from local web servers and static site hosting on GitHub Pages or Cloudflare Pages, to direct push notifications and email attachments [trendradar/report/generator.py:142-182]().

For instructions on setting up web servers, static publishing pipelines, and CDN delivery, see [Web Interface and Viewing Options](#9.3).

**Sources:** [trendradar/report/generator.py:142-182](), [trendradar/context.py:35-40]()

---

# Page: File Organization and Formats

# File Organization and Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trendradar/report/helpers.py](trendradar/report/helpers.py)
- [trendradar/storage/local.py](trendradar/storage/local.py)
- [trendradar/storage/manager.py](trendradar/storage/manager.py)
- [trendradar/storage/remote.py](trendradar/storage/remote.py)
- [trendradar/storage/schema.sql](trendradar/storage/schema.sql)

</details>



This document details TrendRadar's output directory structure, file organization patterns, underlying SQLite schemas, TXT snapshots, HTML reports, and how generated files are coordinated across local and remote S3-compatible storage backends.

## Overview

TrendRadar uses a flattened storage structure that organizes data by type (`news`/`rss`) with date-based database files. The system generates structured output files in multiple formats (SQLite, TXT, HTML) under the `output/` directory, supporting both local filesystem and S3-compatible remote storage backends [trendradar/storage/local.py:36-55]().

**Storage Architecture**:
- **Primary storage**: SQLite databases (`output/news/{date}.db`, `output/rss/{date}.db`) [trendradar/storage/local.py:82-100]().
- **Backend implementations**: `LocalStorageBackend` (filesystem) [trendradar/storage/local.py:26-34]() and `RemoteStorageBackend` (S3-compatible) [trendradar/storage/remote.py:41-52]().
- **Orchestration**: `StorageManager` automatically detects the execution environment (GitHub Actions, Docker, or local) and configures the appropriate storage backend [trendradar/storage/manager.py:19-28]().

**Flattened Directory Structure**:
```
output/
├── news/
│   ├── 2025-01-15.db
│   └── 2025-01-16.db
├── rss/
│   └── 2025-01-15.db
├── txt/{date}/
│   └── snapshots.txt
└── html/{date}/
    └── reports.html
```

Sources: [trendradar/storage/local.py:36-100](), [trendradar/storage/remote.py:41-52](), [trendradar/storage/manager.py:19-28]()

---

## Directory Structure

### Flattened Type-Based Layout

The output directory organizes files by **data type** rather than nesting within date folders:

- **Database Files**: Named as `{date}.db` under specific type directories (`news/`, `rss/`) [trendradar/storage/local.py:82-100]().
- **Path Resolution**: `LocalStorageBackend._get_db_path(date, db_type)` constructs paths such as `output/{db_type}/{date}.db` [trendradar/storage/local.py:82-100]().
- **Remote Keys**: `RemoteStorageBackend._get_remote_db_key(date, db_type)` generates object keys formatted as `{db_type}/{date}.db` [trendradar/storage/remote.py:152-164]().

### Type-Based Organization Diagram

```mermaid
graph TB
    OutputDir["output/"]
    NewsDir["news/"]
    RSSDir["rss/"]
    TXTDir["txt/"]
    HTMLDir["html/"]
    
    NewsDB1["2025-01-15.db"]
    RSSDB1["2025-01-15.db"]
    
    TXTDate1["2025-01-15/"]
    HTMLDate1["2025-01-15/"]
    
    TXTFile["09-30.txt"]
    HTMLFile["index.html"]
    
    OutputDir --> NewsDir
    OutputDir --> RSSDir
    OutputDir --> TXTDir
    OutputDir --> HTMLDir
    
    NewsDir --> NewsDB1
    RSSDir --> RSSDB1
    
    TXTDir --> TXTDate1
    HTMLDir --> HTMLDate1
    
    TXTDate1 --> TXTFile
    HTMLDate1 --> HTMLFile
```

Sources: [trendradar/storage/local.py:82-100](), [trendradar/storage/remote.py:152-164]()

---

## Storage Backend Configuration

### Backend Selection Logic

The `StorageManager` class manages backend instantiation based on the `backend_type` configuration and environment detection [trendradar/storage/manager.py:19-69]():

| Backend Value | Selected Backend | Selection Criteria |
|---------------|------------------|-------------------|
| `"local"` | `LocalStorageBackend` | Uses local filesystem output directory [trendradar/storage/manager.py:163-171]() |
| `"remote"` | `RemoteStorageBackend` | Uses S3-compatible cloud storage [trendradar/storage/manager.py:155-159]() |
| `"auto"` | Automatic | In GitHub Actions with S3 configuration present → `remote`; otherwise → `local` [trendradar/storage/manager.py:96-106]() |

**Environment Detection**:
- `StorageManager.is_github_actions()` checks the `GITHUB_ACTIONS` environment variable [trendradar/storage/manager.py:73-75]().
- `StorageManager.is_docker()` inspects `/.dockerenv`, cgroups, or the `DOCKER_CONTAINER` environment variable [trendradar/storage/manager.py:78-93]().
- `StorageManager._has_remote_config()` validates that bucket name, access keys, and endpoint URL are configured [trendradar/storage/manager.py:108-125]().

Sources: [trendradar/storage/manager.py:19-125](), [trendradar/storage/manager.py:155-171]()

---

## SQLite Database Format

### Schema and Initialization

TrendRadar relies on relational tables defined in `schema.sql` to track platforms, news items, title changes, rank histories, crawl metrics, and execution checkpoints [trendradar/storage/schema.sql:1-122]().

**Core Tables in `schema.sql`**:
- `platforms`: Stores platform identifier (`id`) and mutable display name (`name`) [trendradar/storage/schema.sql:7-12]().
- `news_items`: Houses news articles indexed by URL and platform ID, recording ranks, titles, and timestamps [trendradar/storage/schema.sql:18-31]().
- `title_changes`: Tracks changes to article titles over time [trendradar/storage/schema.sql:37-44]().
- `rank_history`: Logs rank variations per crawl session [trendradar/storage/schema.sql:50-57]().
- `crawl_records` & `crawl_source_status`: Records crawl execution results and per-platform success/failure states [trendradar/storage/schema.sql:63-81]().
- `period_executions`: Tracks date, period keys, and actions (e.g., `analyze`, `push`) to support once-per-day scheduling rules [trendradar/storage/schema.sql:88-95]().

### Database Lifecycle and Connection

```mermaid
flowchart TB
    SaveData["StorageManager.get_backend()"]
    Resolve["_resolve_backend_type()"]
    
    subgraph Local["LocalStorageBackend"]
        LocalPath["_get_db_path()"]
        GetConn["_get_connection()"]
    end
    
    subgraph Remote["RemoteStorageBackend"]
        RemotePath["_get_local_db_path()"]
        CheckS3["_check_object_exists()"]
        Download["_download_sqlite()"]
    end
    
    InitSchema["_init_tables()"]
    SaveImpl["_save_news_data_impl()"]
    
    SaveData --> Resolve
    Resolve -->|Local| LocalPath
    Resolve -->|Remote| RemotePath
    
    LocalPath --> GetConn
    RemotePath --> CheckS3
    CheckS3 -->|Exists| Download --> GetConn
    CheckS3 -->|Not Found| GetConn
    
    GetConn --> InitSchema --> SaveImpl
```

Sources: [trendradar/storage/manager.py:150-174](), [trendradar/storage/local.py:102-121](), [trendradar/storage/remote.py:182-221](), [trendradar/storage/schema.sql:1-122]()

---

## Remote Storage Integration

### S3-Compatible Protocol

The `RemoteStorageBackend` utilizes `boto3` to interact with S3-compatible providers such as Cloudflare R2, AWS S3, Alibaba Cloud OSS, and Tencent Cloud COS [trendradar/storage/remote.py:41-52]().

**Download-Modify-Upload Pattern**:
1. **Check & Download**: Checks if the target database object exists remotely (`_check_object_exists`) [trendradar/storage/remote.py:182-210]() and downloads it into a local temporary folder (`_download_sqlite`) [trendradar/storage/remote.py:211-221]().
2. **Local Modification**: Executes SQLite operations locally against the temporary file.
3. **Upload**: Persists changes back to the remote object store.

**Compatibility Settings**:
- Automatically sets virtual-hosted style addressing [trendradar/storage/remote.py:102-105]().
- Applies `SigV2` signature versions for Tencent Cloud COS and Alibaba Cloud OSS endpoints to prevent chunked encoding errors [trendradar/storage/remote.py:99-100]().

Sources: [trendradar/storage/remote.py:41-120](), [trendradar/storage/remote.py:182-221]()

---

## Retention and Cleanup

Data lifecycle management is handled via dedicated retention sweeps across storage backends.

- **Local Storage**: Cleans old files and directories within `output/` based on configured retention policies [trendradar/storage/local.py:341-436]().
- **Remote Storage**: Lists S3 objects, evaluates timestamps against retention limits, and performs batch deletions using `s3_client.delete_objects()` [trendradar/storage/remote.py:574-650]().

Sources: [trendradar/storage/local.py:341-436](), [trendradar/storage/remote.py:574-650]()

---

# Page: Report Content and Statistics

# Report Content and Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_frequency.py](tests/test_frequency.py)
- [trendradar/core/frequency.py](trendradar/core/frequency.py)
- [trendradar/report/formatter.py](trendradar/report/formatter.py)
- [trendradar/report/html.py](trendradar/report/html.py)
- [trendradar/report/rss_html.py](trendradar/report/rss_html.py)

</details>



This page documents the statistical analysis output and report content structure generated by TrendRadar. Reports contain five configurable regions controlled by `display.region_order` in `config.yaml`: **Hot Topic Statistics** (`hotlist`), **RSS Subscription Updates** (`rss`), **New Items** (`new_items`), **Standalone Display** (`standalone`), and **AI Analysis** (`ai_analysis`) [trendradar/report/html.py:51-53]().

For information about file formats and directory organization, see page 9.1. For viewing reports in a browser, see page 9.3.

---

## Report Structure and Rendering Pipeline

TrendRadar constructs reports by assembling pre-aggregated data dictionaries into HTML or notification-specific string formats. The report generation process is driven by `prepare_report_data()` in `trendradar/report/generator.py` [trendradar/report/generator.py:14-140]() and rendered via `render_html_content()` in `trendradar/report/html.py` [trendradar/report/html.py:16-50]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        Scheduler["Job Scheduler"] --> Generator["prepare_report_data()<br/>trendradar/report/generator.py:14"]
        Generator --> HtmlRenderer["render_html_content()<br/>trendradar/report/html.py:16"]
        Generator --> RssRenderer["render_rss_html_content()<br/>trendradar/report/rss_html.py:14"]
        HtmlRenderer --> OutputHTML["HTML Report String"]
        RssRenderer --> OutputRSS["RSS HTML String"]
    end
```
Sources: [trendradar/report/html.py:16-50](), [trendradar/report/generator.py:14-140](), [trendradar/report/rss_html.py:14-20]()

Regions are ordered according to the `region_order` list defined in application context or configuration [trendradar/report/html.py:51-53]():
- `hotlist`: Groups matched hot topics either by keyword or by platform (`display_mode` parameter) [trendradar/report/html.py:42]().
- `rss`: Aggregates RSS subscription entries grouped by source feed [trendradar/report/rss_html.py:146-161]().
- `new_items`: Highlights newly discovered hot topics and RSS entries during the current execution window [trendradar/report/html.py:41]().
- `standalone`: Renders unfiltered platform and RSS feed dumps [trendradar/report/html.py:43]().
- `ai_analysis`: Injects LLM-powered insights via `render_ai_analysis_html_rich()` [trendradar/report/html.py:13]().

Sources: [trendradar/report/html.py:16-53](), [trendradar/report/rss_html.py:146-174]()

---

## Statistical Data Structure and Keyword Grouping

Data aggregation relies heavily on keyword matching rules loaded from `frequency_words.txt` via `load_frequency_words()` [trendradar/core/frequency.py:96-121](). Each keyword rule or regex pattern is processed to build hierarchical groups.

```mermaid
graph TB
    subgraph "Code Entity Space"
        ConfigLoader["load_frequency_words()<br/>trendradar/core/frequency.py:96"] --> Parser["_parse_word()<br/>trendradar/core/frequency.py:22"]
        Parser --> Groups["Processed Word Groups & Global Filters"]
        Groups --> Aggregator["prepare_report_data()<br/>trendradar/report/generator.py:14"]
        Aggregator --> StatsStruct["report_data['stats']: List[Dict]"]
    end
```
Sources: [trendradar/core/frequency.py:22-121](), [trendradar/report/generator.py:14-140]()

### Stats List Structure (`keyword` mode)

The `stats` list returned within `report_data` follows this structure:

```mermaid
graph TB
    subgraph "Data Structure"
        StatsList["stats: List[Dict]"] --> Entry["Dict Element"]
        Entry --> W["word: str<br/>Keyword or display_name"]
        Entry --> C["count: int<br/>Total matched items"]
        Entry --> P["percentage: float<br/>Ratio of total news"]
        Entry --> T["titles: List[Dict]<br/>Matched news items"]
        T --> Item["title item"]
        Item --> ITitle["title: str"]
        Item --> ISource["source_name: str"]
        Item --> IRanks["ranks: List[int]"]
        Item --> ITimeline["rank_timeline: List"]
    end
```
Sources: [trendradar/report/generator.py:101-130](), [trendradar/core/frequency.py:217-231]()

**Field Descriptions:**
- `word`: The resolved display name or keyword matching group [trendradar/core/frequency.py:217-231]().
- `count`: Cumulative number of matches across all news sources for this group [trendradar/report/generator.py:125]().
- `percentage`: Share of total crawled news items [trendradar/report/generator.py:126]().
- `titles`: Detailed list of item dictionaries containing raw titles, ranking history (`ranks`, `rank_timeline`), and publication metadata [trendradar/report/generator.py:127]().

Sources: [trendradar/report/generator.py:101-130](), [trendradar/core/frequency.py:217-231]()

---

## Formatting and Rank Trends

Once statistics are aggregated, individual news items undergo platform-specific formatting and trend calculation via `format_title_for_platform()` [trendradar/report/formatter.py:13-46]() and helper modules [trendradar/report/helpers.py:62-167]().

### Rank Trend Calculation

Trend direction (rising, falling, or stable) is evaluated by `calculate_rank_trend()` in `trendradar/report/helpers.py` by comparing adjacent ranking positions within `rank_timeline` [trendradar/report/helpers.py:62-89](). 

```python
# trendradar/report/helpers.py:62-89
def calculate_rank_trend(rank_timeline: List[int]) -> str:
    # Compares historical positions to establish directional markers
```

Threshold checking and visual styling are applied through `format_rank_display()`:
```python
# trendradar/report/helpers.py:153-162
if min_rank <= rank_threshold:
    if min_rank == max_rank:
        rank_str = f"{highlight_start}[{min_rank}]{highlight_end}"
    else:
        rank_str = f"{highlight_start}[{min_rank} - {max_rank}]{highlight_end}"
```

Sources: [trendradar/report/helpers.py:62-167](), [trendradar/report/formatter.py:47-50]()

---

## New Item Detection and Metadata Tracking

TrendRadar records historical crawl results in SQLite to distinguish between persistent hot topics and newly emerged stories during the current interval.

### Detection Implementation

The storage layer executes queries against `news_items` via SQLite helper methods to locate previously indexed URLs under specific platform identifiers [trendradar/storage/sqlite_mixin.py:158-170]().

```python
# trendradar/storage/sqlite_mixin.py:162-170
cursor.execute("""
    SELECT id, title FROM news_items
    WHERE url = ? AND platform_id = ?
""", (normalized_url, source_id))
existing = cursor.fetchone()
```

If a URL is absent from historical records for that platform, it is marked as `is_new = True` and surfaced in the `new_items` section [trendradar/report/generator.py:47-60](). Additionally, headline modifications over time are recorded in the `title_changes` table [trendradar/storage/sqlite_mixin.py:179-187]().

Sources: [trendradar/storage/sqlite_mixin.py:158-187](), [trendradar/report/generator.py:47-60]()

---

## RSS Statistics and Aggregation

RSS feeds are processed independently of standard social/news hotlists, maintaining their own item collections, authors, summaries, and publication timestamps [trendradar/report/rss_html.py:23-31]().

### RSS Data Model

RSS entries parsed during the crawl phase are organized by feed source identifiers (`feed_id`) and rendered through `render_rss_html_content()` [trendradar/report/rss_html.py:14-20](). Each entry retains:
- `guid`: Unique identifier for deduplication [trendradar/storage/sqlite_mixin.py:108-114]().
- `feed_id`: Foreign key reference to the parent feed definition [trendradar/storage/sqlite_mixin.py:112]().
- `published_at`: Original UTC publication timestamp [trendradar/storage/base.py:53]().

Sources: [trendradar/report/rss_html.py:14-38](), [trendradar/storage/sqlite_mixin.py:104-114](), [trendradar/storage/base.py:46-56]()

---

# Page: Web Interface and Viewing Options

# Web Interface and Viewing Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_image/feishu.jpg](_image/feishu.jpg)
- [_image/github-pages.png](_image/github-pages.png)
- [docs/assets/script.js](docs/assets/script.js)
- [docs/assets/style.css](docs/assets/style.css)
- [docs/assets/weixin.webp](docs/assets/weixin.webp)
- [docs/index.html](docs/index.html)
- [mcp_server/services/__init__.py](mcp_server/services/__init__.py)
- [trendradar/core/cdn.py](trendradar/core/cdn.py)

</details>



This page documents the methods for accessing and viewing TrendRadar's generated reports through various interfaces, covering the built-in web server, GitHub Pages, Cloudflare Pages, email attachments, the `docs/` static site, and CDN fallback handling.

For information about the report file structure and formats, see [File Organization and Formats](#9.1). For details on report content and data aggregation, see [Report Content and Statistics](#9.2).

---

## Overview of Viewing Methods

TrendRadar provides multiple primary methods for viewing generated HTML reports and documentation, depending on your deployment mode and interaction requirements:

| Method | Deployment Mode | Access Pattern | Code / File Reference | Use Case |
|--------|----------------|----------------|------------------------|----------|
| **Built-in Web Server** | Docker, Local | `http://localhost:8080` | `docker/manage.py:450-511` | Local development, NAS deployment |
| **GitHub Pages** | GitHub Actions | `https://{username}.github.io/{repo}` | `.github/workflows/crawler.yml` | Public sharing, mobile access |
| **Email Attachments** | All modes | HTML email body | `trendradar/report/html.py:13-62` | Email archiving, team distribution |
| **Direct File Access** | Docker, Local | `output/index.html` | `output/` directory structure | Manual inspection, backup |
| **Docs Static Site** | GitHub Pages / Local | `docs/index.html` | `docs/index.html:1-48`, `docs/assets/script.js` | Interactive configuration editor |
| **CDN Fallback** | Remote Fetching | Multi-source rotation | `trendradar/core/cdn.py:58-92` | Resilient fetching of remote assets |

Sources: [docker/.env:1-12](), [docker/manage.py:450-511](), [trendradar/core/cdn.py:58-91]()

---

## Built-in Web Server

### Architecture and Implementation

The built-in web server provides HTTP access to the `output/` directory using Python's standard library `http.server` module. It is orchestrated via `docker/manage.py` script functions [docker/manage.py:450-511]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        ManagePy["manage.py<br/>start_webserver()"]
        HTTPServer["http.server Module<br/>Python stdlib subprocess"]
        PIDFile["/tmp/webserver.pid<br/>Process Tracking"]
        OutputDir["output/ Directory<br/>WEBSERVER_DIR"]
    end
    
    subgraph "Runtime Environment"
        Bind["Bind Address<br/>0.0.0.0:WEBSERVER_PORT"]
        StaticHandler["Static File Handler<br/>Read-only GET requests"]
    end
    
    ManagePy -->|"subprocess.Popen"| HTTPServer
    ManagePy -->|"write pid"| PIDFile
    HTTPServer --> Bind
    HTTPServer --> StaticHandler
    StaticHandler --> OutputDir
```

**Diagram: Web Server Process Architecture (`manage.py`)**

The web server implementation uses a daemon process pattern with PID file tracking for lifecycle management. Security is enforced through working directory restriction (`cwd=WEBSERVER_DIR`) and localhost binding on the host side.

Sources: [docker/manage.py:14-17](), [docker/manage.py:450-511]()

### Starting and Stopping the Server via `manage.py`

#### Manual Start

```bash
# From host machine inside container
docker exec -it trendradar python manage.py start_webserver
```

This invokes the process manager in `docker/manage.py`, binding to the configured port and tracking its process ID.

#### Stop Server

```bash
docker exec -it trendradar python manage.py stop_webserver
```

This reads the PID from storage and terminates the `http.server` process cleanly.

#### Check Status

```bash
docker exec -it trendradar python manage.py webserver_status
```

Sources: [docker/manage.py:450-511](), [docker/manage.py:513-552](), [docker/manage.py:555-581]()

---

## GitHub Pages and Cloudflare Pages

### Workflow and Deployment

GitHub Actions deployments can publish reports to GitHub Pages for public web access. 

1. **Enable GitHub Pages** in repository settings (Source: Deploy from branch `main`, folder `/ (root)`).
2. **HTML Generation**: Actions generate `index.html` in the repository root using `render_html_content` [trendradar/report/html.py:16-54]().
3. **Access URL**: `https://{username}.github.io/{repository-name}/`

Cloudflare Pages can similarly be configured to point to the repository root or the `docs/` folder for static site hosting.

Sources: [trendradar/report/html.py:16-54]()

---

## Email HTML Attachments

Email notifications include HTML reports embedded directly in the email body using specialized formatters.

- **Mobile-Optimized Layout**: Responsive design adapts via embedded CSS in `trendradar/report/html.py:63-108]().
- **Rich AI Section**: Gradient blue card layout generated by `render_ai_analysis_html_rich` [trendradar/report/html.py:13]().
- **Platform Formatting**: Titles are formatted via `format_title_for_platform` [trendradar/report/formatter.py:13-46]().

Sources: [trendradar/report/html.py:13-108](), [trendradar/report/formatter.py:13-46]()

---

## Docs Static Site and CDN Handling

### The `docs/` Static Site

TrendRadar includes a fully static web interface under the `docs/` directory (`docs/index.html`) which serves as a Visual Configuration Editor for `config.yaml`, `frequency_words.txt`, and `timeline.yaml` [docs/index.html:1-48]().

- **UI Framework**: Built using Tailwind CSS and FontAwesome loaded via CDN [docs/index.html:7-10]().
- **YAML Parser**: Uses `js-yaml` for browser-side YAML parsing and serialization [docs/index.html:11]().
- **Core Script**: `docs/assets/script.js` manages syntax highlighting, local storage persistence, and remote configuration fetching with CDN fallback [docs/assets/script.js:124-156]().

### CDN Fallback Handling (`trendradar/core/cdn.py`)

When TrendRadar needs to fetch remote configurations, templates, or version data, it relies on `fetch_with_fallback` in `trendradar/core/cdn.py`. This module rotates through multiple CDN providers if the primary GitHub raw endpoint fails.

```mermaid
graph TB
    subgraph "Code Entity Space"
        FetchFunc["fetch_with_fallback()<br/>trendradar/core/cdn.py"]
        ExtractPath["_extract_path()<br/>Regex Pattern Matcher"]
        DoReq["_do_request()<br/>requests.get()"]
        StateTracker["_state['last_ok']<br/>Session Index Cache"]
    end
    
    subgraph "External CDN Sources"
        GitHubRaw["raw.githubusercontent.com<br/>Primary Source"]
        FastlyCDN["fastly.jsdelivr.net<br/>CDN Fallback 1"]
        CdnJsdelivr["cdn.jsdelivr.net<br/>CDN Fallback 2"]
        GcoreCDN["gcore.jsdelivr.net<br/>CDN Fallback 3"]
    end
    
    FetchFunc --> ExtractPath
    ExtractPath -->|"Valid GitHub Path"| StateTracker
    StateTracker -->|"Start at last_ok index"| DoReq
    
    DoReq -->|"Try Source"| GitHubRaw
    GitHubRaw -.->|"Fail/Timeout"| FastlyCDN
    FastlyCDN -.->|"Fail/Timeout"| CdnJsdelivr
    CdnJsdelivr -.->|"Fail/Timeout"| GcoreCDN
    
    DoReq -->|"Success"| UpdateState["Update _state['last_ok']"]
```

**Diagram: CDN Fallback Request Flow (`trendradar/core/cdn.py`)**

#### Key Functions in `cdn.py`

- `_extract_path(url: str)`: Matches raw GitHub URLs against `_GITHUB_RAW_PATTERN` [trendradar/core/cdn.py:18-20] to extract relative paths [trendradar/core/cdn.py:47-49]().
- `_do_request(url: str, proxies: Optional[dict])`: Executes an HTTP GET request with predefined headers (`_HEADERS`) and timeout (`_TIMEOUT`) [trendradar/core/cdn.py:36-55]().
- `fetch_with_fallback(url: str, proxy_url: Optional[str])`: Iterates through `_ALL_SOURCES` starting from the index stored in `_state["last_ok"]`, ensuring subsequent requests immediately target the fastest responding CDN mirror in the current session [trendradar/core/cdn.py:58-91]().

Sources: [trendradar/core/cdn.py:18-91](), [docs/index.html:1-48](), [docs/assets/script.js:124-156]()

---

# Page: Troubleshooting and Support

# Troubleshooting and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/01-bug-report.yml](.github/ISSUE_TEMPLATE/01-bug-report.yml)
- [.github/ISSUE_TEMPLATE/02-feature-request.yml](.github/ISSUE_TEMPLATE/02-feature-request.yml)
- [.github/ISSUE_TEMPLATE/03-ai-and-config.yml](.github/ISSUE_TEMPLATE/03-ai-and-config.yml)
- [_image/feishu.png](_image/feishu.png)
- [trendradar/commands/doctor.py](trendradar/commands/doctor.py)

</details>



This page provides a systematic approach to diagnosing and resolving issues in TrendRadar. It covers general troubleshooting strategies, common error patterns, diagnostic tools, and where to find help.

As a parent page, this section introduces high-level diagnostic workflows and tools. For specific configuration problems, see [Common Configuration Issues](#10.1). For deployment environment-specific issues (GitHub Actions, Docker, Local), see [Deployment-Specific Debugging](#10.2). For details on verification tests, see [Test Suite and Quality Checks](#10.3).

---

## Diagnostic Tools and Commands

TrendRadar includes built-in diagnostic tools to verify environment health and scheduling status.

### Environment Health Check (`doctor`)
The `run_doctor` function in `trendradar/commands/doctor.py` performs a comprehensive system check. It validates Python version, file existence, configuration loading, AI connectivity, storage permissions, and notification channels [trendradar/commands/doctor.py:59-125]().

**Key checks performed:**
*   **Python Version:** Ensures `>= 3.10` [trendradar/commands/doctor.py:69-74]().
*   **File Integrity:** Checks for `config.yaml` and `frequency_words.txt` [trendradar/commands/doctor.py:80-92]().
*   **Storage:** Verifies if the `output/` directory is writable [trendradar/commands/doctor.py:190-198]().
*   **AI Validation:** Uses `AIClient.validate_config()` to check API keys and models [trendradar/commands/doctor.py:145-157]().

Sources: [trendradar/commands/doctor.py:59-201]()

### Scheduling Status (`status`)
The status handler provides a real-time view of the scheduler's state, including the current period, active behavior flags (`collect`/`analyze`/`push`), and "once-per-day" execution tracking.

---

## Quick Diagnostic Workflow

Use this decision tree to identify which troubleshooting area to investigate first:

```mermaid
graph TD
    Start["TrendRadar Issue"]
    
    Start --> CheckRun{Does application<br/>start successfully?}
    
    CheckRun -->|No| CheckConfig["Check Configuration<br/>Loading Errors"]
    CheckRun -->|Yes| CheckData{Is data being<br/>collected?}
    
    CheckConfig --> ConfigError["See section 10.1:<br/>Configuration Issues"]
    
    CheckData -->|No| CheckFetch["Check Crawler/RSS<br/>Fetch Errors"]
    CheckData -->|Yes| CheckProcess{Are reports<br/>generated?}
    
    CheckFetch --> FetchError["Check:<br/>- Network connectivity<br/>- Proxy settings<br/>- API rate limits"]
    
    CheckProcess -->|No| CheckStorage["Check Storage<br/>Backend Errors"]
    CheckProcess -->|Yes| CheckNotif{Are notifications<br/>sent?}
    
    CheckStorage --> StorageError["See section 10.2:<br/>Storage Issues"]
    
    CheckNotif -->|No| CheckWebhook["Check Webhook<br/>Configuration"]
    CheckNotif -->|Yes| CheckAI{Is AI analysis<br/>working?}
    
    CheckWebhook --> WebhookError["See section 10.1:<br/>Notification Config"]
    
    CheckAI -->|No| CheckAIConfig["Check AI API<br/>Configuration"]
    CheckAI -->|Yes| CheckSchedule{Is scheduling<br/>working as expected?}
    
    CheckAIConfig --> AIError["See section 10.1:<br/>AI Configuration"]
    
    CheckSchedule -->|No| ScheduleError["See section 10.1:<br/>Schedule Configuration"]
    CheckSchedule -->|Yes| Success["System Healthy"]
```

Sources: [.github/ISSUE_TEMPLATE/01-bug-report.yml:46-57]()

---

## System Failure Points Map

This diagram associates code entities with common failure points across the system.

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigYAML["config.yaml"]
        FreqWords["frequency_words.txt"]
        
        ConfigYAML -.Error.-> LoadError["load_config() fails"]
        FreqWords -.Error.-> ParseError["Keyword regex error"]
    end
    
    subgraph "Core Logic"
        AppContext["AppContext"]
        Doctor["run_doctor()"]
        
        AppContext -.Error.-> InitError["Service init failure"]
        Doctor -.Diagnostics.-> Report["doctor_report.json"]
    end
    
    subgraph "AI Subsystem"
        AIClient["AIClient"]
        LiteLLM["LiteLLM Call"]
        
        AIClient -.Error.-> APIError["validate_config() fails"]
        LiteLLM -.Error.-> ModelError["Rate limit / Timeout"]
    end
    
    subgraph "Notification"
        Dispatcher["NotificationDispatcher"]
    end

    ConfigYAML --> AppContext
    FreqWords --> AppContext
    AppContext --> AIClient
    AppContext --> Dispatcher
    AppContext --> Doctor
```

Sources: [trendradar/commands/doctor.py:101-105]()

---

## Configuration Loading and Precedence

### Environment Variable Precedence
Environment variables frequently override values defined in `config.yaml`. This can cause confusion if values mismatch between files and runtime env vars.

| **Config Area** | **Environment Variable** | **Config Path** |
|-----------------|--------------------------|-----------------|
| AI API Key | `AI_API_KEY` | `ai.api_key` |
| AI Model | `AI_MODEL` | `ai.model` |
| S3 Endpoint | `S3_ENDPOINT_URL` | `storage.remote.endpoint_url` |
| Feishu Webhook | `FEISHU_WEBHOOK_URL` | `notification.channels.feishu.webhook_url` |

Sources: [trendradar/commands/doctor.py:78-83](), [trendradar/commands/doctor.py:165-174]()

### Multi-Account Validation
TrendRadar validates that paired notification configurations (like Telegram tokens and chat IDs) have matching counts using `validate_paired_configs` [trendradar/commands/doctor.py:13-14](). If mismatched, the system will log a validation warning or failure.

---

## Support Resources and Issue Reporting

### Before You Report
1.  **Check Version:** Verify your version via the `version` file or Docker logs [.github/ISSUE_TEMPLATE/01-bug-report.yml:18-25]().
2.  **Run Doctor:** Execute `trendradar doctor` and check `output/meta/doctor_report.json` [trendradar/commands/doctor.py:47-54]().
3.  **Check Logs:** Use `docker logs trendradar` for containerized deployments [.github/ISSUE_TEMPLATE/01-bug-report.yml:88]().

### Issue Templates
The project provides structured templates for different types of requests:
*   **Bug Report:** For errors, platform failures, or AI issues [.github/ISSUE_TEMPLATE/01-bug-report.yml:3-7]().
*   **AI/Config Help:** For sharing prompts or seeking setup assistance [.github/ISSUE_TEMPLATE/03-ai-and-config.yml:3-7]().
*   **Feature Request:** For new ideas or UX improvements [.github/ISSUE_TEMPLATE/02-feature-request.yml:3-6]().

Sources: [.github/ISSUE_TEMPLATE/01-bug-report.yml:1-122](), [.github/ISSUE_TEMPLATE/03-ai-and-config.yml:1-83](), [.github/ISSUE_TEMPLATE/02-feature-request.yml:1-39]()

---

## Next Steps
*   For configuration-specific issues, see [Common Configuration Issues](#10.1)
*   For deployment environment problems, see [Deployment-Specific Debugging](#10.2)
*   For test suites and validations, see [Test Suite and Quality Checks](#10.3)

---

# Page: Common Configuration Issues

# Common Configuration Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.yaml](config/config.yaml)
- [mcp_server/__init__.py](mcp_server/__init__.py)
- [mcp_server/tools/system.py](mcp_server/tools/system.py)
- [trendradar/commands/doctor.py](trendradar/commands/doctor.py)
- [trendradar/core/loader.py](trendradar/core/loader.py)
- [version_mcp](version_mcp)

</details>



This page documents frequent configuration mistakes, validation errors, and syntax problems encountered when setting up TrendRadar. It covers issues with `config.yaml`, `frequency_words.txt`, environment variables, and deployment-specific configurations.

For deployment-specific debugging (GitHub Actions trial mode, Docker volumes, networking), see [Deployment-Specific Debugging](). For initial configuration setup, see [Main Configuration (config.yaml)]() and [Keyword Configuration (frequency_words.txt)]().

---

## Configuration File Hierarchy and Validation

### Configuration Loading Order

TrendRadar uses a three-tier configuration hierarchy where later sources override earlier ones. The loading logic is primarily handled in `trendradar/core/loader.py`.

```mermaid
graph TB
    subgraph Natural Language Space
        Base["config.yaml Base Configuration"]
        Env["Environment Variables Override"]
        Runtime["Runtime Environment Detection"]
    end
    
    subgraph Code Entity Space
        Loader["trendradar/core/loader.py"]
        GetEnvBool["_get_env_bool()"]
        GetEnvInt["_get_env_int_or_none()"]
        LoadApp["_load_app_config()"]
        LoadReport["_load_report_config()"]
    end
    
    Base --> Loader
    Env --> GetEnvBool
    Env --> GetEnvInt
    GetEnvBool --> LoadApp
    GetEnvInt --> LoadReport
    LoadApp --> Final["Application Execution State"]
    LoadReport --> Final
```

**Implementation Details:**
- `_get_env_bool`, `_get_env_int_or_none`, and `_get_env_str` in `trendradar/core/loader.py` [18-40]() are used to fetch environment variables.
- Specific configuration blocks like `_load_report_config` [69-83]() explicitly prioritize environment variables over YAML values.

Sources: [trendradar/core/loader.py:18-83](), [config/config.yaml:1-196]()

### Environment Health Check (Doctor Command)

TrendRadar includes a built-in diagnostic tool to identify configuration issues before execution. Running `python manage.py doctor` executes `run_doctor()` in `trendradar/commands/doctor.py` [59-125]().

```mermaid
graph TB
    subgraph Natural Language Space
        CLI["Doctor Command Execution"]
        Checks["Health Checks & Validation"]
    end
    
    subgraph Code Entity Space
        Doc["trendradar/commands/doctor.py:run_doctor()"]
        SubCheck["_check_with_config()"]
        AppCtx["trendradar.context.AppContext"]
        AI["trendradar.ai.client.AIClient"]
    end
    
    CLI --> Doc
    Doc --> SubCheck
    SubCheck --> AppCtx
    SubCheck --> AI
```

**What it checks:**
1. **Python Version:** Ensures `>= 3.10` [69-74]().
2. **Critical Files:** Checks for `config.yaml`, `frequency_words.txt`, and `timeline.yaml` [80-98]().
3. **AI Connectivity:** Validates AI model configurations and API keys [144-158]().
4. **Storage:** Verifies S3 credentials if using remote storage [161-184]().
5. **Permissions:** Tests if the `output/` directory is writable [190-198]().

Sources: [trendradar/commands/doctor.py:59-198]()

---

## Keyword Configuration Errors

### Section Marker Confusion

The `frequency_words.txt` file has two distinct sections that users often confuse. The loader parses these to establish global filters and word groups.

```mermaid
graph TB
    File["frequency_words.txt"]
    
    File --> GlobalSection["[GLOBAL_FILTER] Section"]
    File --> WordSection["[WORD_GROUPS] Section"]
    
    GlobalSection --> GlobalItems["• Exclusion words only<br/>• No special syntax<br/>• Applied before matching"]
    
    WordSection --> Groups["Word Groups"]
    Groups --> GroupItems["• Normal words<br/>• +required words<br/>• !filter words<br/>• @max_count"]
```

Sources: [config/config.yaml:1-196]()

### Regex Pattern Errors

**Pattern:** `/pattern/[flags]`

| Issue | Example | Problem | Fix |
|-------|---------|---------|-----|
| **Missing Slashes** | `华为\|京东` | Treated as literal text | `/华为\|京东/` |
| **Invalid Regex** | `/[华为/` | Unclosed bracket | `/华为/` or `/[华为]/` |
| **Unescaped Special Chars** | `/ai./` | `.` matches any char | `/ai\./` or `/\bai\b/` |

**Validation logic:**
Parsing functions detect slashes and compile the regex patterns. If compilation fails, warnings are logged and patterns fall back to literal string matching.

Sources: [config/config.yaml:1-196]()

---

## Notification Channel Configuration

### Multi-Account Syntax

**Format:** `value1;value2;value3` (semicolon-separated)

TrendRadar supports multiple accounts per channel. The logic parses these strings and validates paired account tokens against corresponding chat IDs.

```mermaid
graph TD
    Input["Channel Config<br/>(bot_token, chat_id)"]
    
    Input --> Split["Split by semicolon"]
    Split --> CountTokens["Count tokens"]
    Split --> CountIDs["Count chat_ids"]
    
    CountTokens --> Compare{"Counts equal?"}
    CountIDs --> Compare
    
    Compare -->|Yes| Valid["Valid config<br/>Create pairs"]
    Compare -->|No| Error["Validation Error:<br/>Mismatched counts"]
```

Sources: [trendradar/core/loader.py:14-14](), [config/config.yaml:1-196]()

---

## AI Configuration Issues

### Model Format Syntax

**LiteLLM format:** `provider/model_name`

TrendRadar uses LiteLLM for universal AI integration. The model string must include the provider prefix.

| Old Config | New Config | Change |
|------------|-----------|--------|
| `provider: deepseek`<br/>`model: deepseek-chat` | `model: deepseek/deepseek-chat` | Merged into single field |
| `base_url: https://...` | `api_base: https://...` | Renamed field |

Sources: [trendradar/core/loader.py:240-260](), [config/config.yaml:1-196]()

### Version Mismatches

Configuration files often contain version headers. Version checks compare local files against remote metadata templates to warn users of outdated structures.

Sources: [mcp_server/__init__.py:1-8](), [version_mcp:1-1]()

---

## Storage and Timezone Issues

### Backend Auto-Selection Logic

The `storage.backend` setting defaults to `auto`. In `trendradar/commands/doctor.py` [161-184](), the system checks if the environment is GitHub Actions. If so, it mandates remote storage (S3) to prevent data loss across workflow runs.

Sources: [trendradar/commands/doctor.py:161-184](), [config/config.yaml:1-196]()

### Timezone Configuration

TrendRadar defaults to `Asia/Shanghai` if not specified. The `_load_app_config` function in `trendradar/core/loader.py` [42-52]() handles the fallback:
1. `TIMEZONE` environment variable.
2. `app.timezone` in `config.yaml`.
3. `DEFAULT_TIMEZONE` constant.

Sources: [trendradar/core/loader.py:42-52](), [trendradar/core/loader.py:15-15]()

---

## Configuration Entity Mapping

```mermaid
graph TB
    subgraph "Config Files"
        ConfigYAML["config/config.yaml"]
        TimelineYAML["config/timeline.yaml"]
    end
    
    subgraph "Core Loaders"
        Loader["trendradar/core/loader.py : _load_app_config()"]
        Doctor["trendradar/commands/doctor.py : run_doctor()"]
    end
    
    subgraph "Validation Logic"
        CheckAI["AIClient.validate_config()"]
        CheckStorage["AppContext.get_storage_manager()"]
        CheckSchedule["Scheduler.resolve()"]
    end
    
    ConfigYAML --> Loader
    Loader --> CheckSchedule
    
    ConfigYAML --> Doctor
    Doctor --> CheckAI
    Doctor --> CheckStorage
    Doctor --> CheckSchedule
```

Sources: [trendradar/core/loader.py:42-125](), [trendradar/commands/doctor.py:128-185]()

---

# Page: Deployment-Specific Debugging

# Deployment-Specific Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/crawler.yml](.github/workflows/crawler.yml)
- [.github/workflows/issue-guard.yml](.github/workflows/issue-guard.yml)
- [docker/.env](docker/.env)
- [docker/docker-compose-build.yml](docker/docker-compose-build.yml)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [docker/manage.py](docker/manage.py)

</details>



## Purpose and Scope

This document provides troubleshooting procedures specific to each of TrendRadar's three deployment methods: GitHub Actions, Docker, and Local Python. Each deployment environment features unique failure modes, logging mechanisms, and diagnostic workflows.

For general configuration issues (YAML formatting, webhook setup, keyword syntax), see [Common Configuration Issues](#10.1). For initial installation instructions, refer to the deployment guides: [GitHub Actions Deployment](#6.1), [Docker Deployment](#6.2), and [Local Python Deployment](#6.3).

---

## GitHub Actions Debugging Workflow

### Accessing Logs and Execution History

GitHub Actions provides execution logs through the repository's web interface. Workflow runs are accessible at `https://github.com/<username>/TrendRadar/actions/workflows/crawler.yml`.

**Log Access Path:**
```
Repository → Actions tab → "Get Hot News" workflow → Individual run → Job steps
```

**Critical Log Sections:**

| Step Name | What to Check | Common Issues |
|-----------|---------------|---------------|
| `Check Expiration` | Trial period validation | Workflow disabled after 7 days [.github/workflows/crawler.yml:62-95]() |
| `Verify required files` | Config file presence | Missing `config/config.yaml` [.github/workflows/crawler.yml:128-134]() |
| `Run crawler` | Main execution output | Python errors, API failures, notification issues [.github/workflows/crawler.yml:136-170]() |

Sources: [.github/workflows/crawler.yml:56-170]()

### GitHub Actions Failure Modes

Title: GitHub Actions Workflow Execution Flow
```mermaid
flowchart TD
    Start["Workflow Triggered<br/>cron or workflow_dispatch"] --> CheckExp["Check Expiration<br/>gh api workflow_runs"]
    CheckExp -->|"Pass"| Setup["Set up Python 3.12<br/>actions/setup-python@v6"]
    CheckExp -->|"DIFF_SECONDS > 604800"| ExpFail["gh workflow disable<br/>Trial Expired"]
    
    Setup --> Install["Install uv & uv sync<br/>astral-sh/setup-uv@v7"]
    Install --> Verify["Verify required files<br/>config/config.yaml"]
    Verify -->|"exists"| RunCrawler["Run crawler step"]
    Verify -->|"not found"| ConfigMissing["exit 1<br/>Error: Config missing"]
    
    RunCrawler --> EnvVars["Load GitHub Secrets<br/>${{ secrets.* }}"]
    EnvVars --> Execute["python -m trendradar<br/>trendradar/__main__.py"]
    
    Execute --> StorageCheck["StorageManager.auto_select()<br/>trendradar/storage/manager.py"]
    StorageCheck -->|"S3 secrets present"| RemoteStorage["RemoteStorage<br/>boto3 client"]
    StorageCheck -->|"No S3 secrets"| LocalStorage["LocalStorage<br/>ephemeral, lost"]
    
    RemoteStorage --> Success["Job Complete<br/>Data persisted"]
    LocalStorage --> Warning["Job Complete<br/>Data not persisted"]
    
    ExpFail --> Stop["Workflow disabled"]
    ConfigMissing --> Stop
```

Sources: [.github/workflows/crawler.yml:62-170]()

### Trial Mode and Expiration Mechanism

The GitHub Actions workflow includes a built-in trial period mechanism that automatically disables execution after 7 days:

- **Expiration Check Logic:** Evaluates the timestamp of the first workflow run via GitHub API (`gh api`), calculating the difference against current system time [.github/workflows/crawler.yml:69-82]().
- **Limit Threshold:** 604800 seconds (7 days) [.github/workflows/crawler.yml:82]().
- **Action on Expiration:** Disables the workflow using `gh workflow disable` and exits with an error code [.github/workflows/crawler.yml:87-88]().
- **Manual Renewal:** Users must run the "Check In" workflow action to reset the trial countdown [.github/workflows/crawler.yml:10-13]().

Sources: [.github/workflows/crawler.yml:62-95]()

### Environment Variable Issues

GitHub Actions loads secrets as environment variables during the `Run crawler` step [.github/workflows/crawler.yml:138-169](). Missing secrets result in disabled notifications or fallback local storage [docker/.env:10-78]().

**Required Secrets Mapping:**

| Secret Category | GitHub Secret Names | Code Reference / Target Module |
|----------------|---------------------|--------------------------------|
| Notifications | `FEISHU_WEBHOOK_URL`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, etc. | `trendradar/notification/` |
| AI Services | `AI_ANALYSIS_ENABLED`, `AI_API_KEY`, `AI_MODEL`, `AI_API_BASE` | `trendradar/ai/` |
| Remote Storage | `S3_BUCKET_NAME`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY`, `S3_ENDPOINT_URL`, `S3_REGION` | `trendradar/storage/` |

Sources: [.github/workflows/crawler.yml:138-169]()

---

## Docker Deployment Debugging

### Container Status Inspection

Docker deployments run two primary services: `trendradar` and `trendradar-mcp` [docker/docker-compose.yml:1-72]().

**Essential Diagnostic Commands:**
```bash
# List all containers and their health status
docker ps -a

# View main application container logs
docker logs trendradar

# View MCP server container logs
docker logs trendradar-mcp

# Execute internal status check via manage.py
docker exec -it trendradar python docker/manage.py status
```

**Container Management Script (`manage.py`):**
The container includes a diagnostic utility at [docker/manage.py:1-213]() that inspects PID 1 (`supercronic`), configuration variables, and file integrity [docker/manage.py:117-213]().

Sources: [docker/docker-compose.yml:1-72](), [docker/manage.py:117-213]()

### Docker Logging & Entrypoint Architecture

Title: Docker Container Execution Flow and Logging
```mermaid
flowchart TD
    subgraph Container_trendradar["Container: trendradar"]
        Entrypoint["entrypoint.sh<br/>docker/entrypoint.sh"]
        EnvCheck["Validate config files<br/>config.yaml & frequency_words.txt"]
        RunMode{"RUN_MODE<br/>env var check"}
        
        Once["RUN_MODE=once<br/>exec python -m trendradar"]
        
        CronMode["RUN_MODE=cron"]
        GenCrontab["Generate /tmp/crontab<br/>CRON_SCHEDULE cd /app && python -m trendradar"]
        TestCron["supercronic -test /tmp/crontab"]
        ImmediateCheck{"IMMEDIATE_RUN=true?"}
        StartWeb["python manage.py start_webserver"]
        StartCron["exec supercronic -passthrough-logs /tmp/crontab"]
    end
    
    subgraph Shared_Volumes["Shared Volumes"]
        ConfigVol["/app/config<br/>Bind: ../config"]
        OutputVol["/app/output<br/>Bind: ../output"]
    end
    
    Entrypoint --> EnvCheck
    EnvCheck -->|"exists"| RunMode
    EnvCheck -->|"missing"| Exit1["exit 1<br/>Config missing"]
    RunMode -->|"once"| Once
    RunMode -->|"cron"| CronMode
    
    CronMode --> GenCrontab
    GenCrontab --> TestCron
    TestCron -->|"valid"| ImmediateCheck
    
    ImmediateCheck -->|"yes"| RunNow["python -m trendradar"]
    ImmediateCheck -->|"no"| StartWeb
    RunNow --> StartWeb
    
    StartWeb --> StartCron
    
    Once --> OutputVol
    StartCron --> OutputVol
    ConfigVol -->|"read"| Once
    ConfigVol -->|"read"| StartCron
```

Sources: [docker/entrypoint.sh:1-52](), [docker/docker-compose.yml:1-72]()

### Volume Mount Verification

Docker deployments rely on bind mounts to persist configuration and SQLite output databases [docker/docker-compose.yml:10-13]().

| Host Path | Container Path | Purpose | Verification Command |
|-----------|----------------|---------|----------------------|
| `../config` | `/app/config` | Read-only configuration (`config.yaml`, `frequency_words.txt`) [docker/docker-compose.yml:11]() | `docker exec trendradar ls -la /app/config` |
| `../output` | `/app/output` | Read-write SQLite databases and report files [docker/docker-compose.yml:12]() | `docker exec trendradar ls -la /app/output` |

Sources: [docker/docker-compose.yml:10-13](), [docker/manage.py:153-161]()

---

## Local Python Debugging

### Module Import and Execution Errors

When running TrendRadar directly via Python or `uv`, incorrect execution commands lead to `ModuleNotFoundError`.

- **Correct Execution:** Always run as an installed module from the project root directory:
  ```bash
  uv run python -m trendradar
  ```
- **Incorrect Execution:** Executing script files directly breaks relative package references:
  ```bash
  python trendradar/__main__.py  # Fails due to relative imports
  ```

Sources: [.github/ISSUE_TEMPLATE/01-bug-report.yml:113-122]()

---

## Deployment-Specific Error Patterns

### GitHub Actions Errors
- **"Trial expired":** Occurs when 7 days have passed since the first workflow execution. Resolve by triggering the manual "Check In" action [.github/workflows/crawler.yml:62-94]().
- **"Config missing":** Occurs when `config/config.yaml` is absent from the repository workspace [.github/workflows/crawler.yml:131-134]().

### Docker Errors
- **"❌ 配置文件缺失":** Triggered when `/app/config/config.yaml` or `/app/config/frequency_words.txt` is missing inside the container [docker/entrypoint.sh:5-8]().
- **"❌ CRON_SCHEDULE 格式非法":** Triggered by invalid characters in the `CRON_SCHEDULE` environment variable [docker/entrypoint.sh:17-21]().
- **"❌ PID 1 不是 supercronic":** Indicates the container failed to initialize via `entrypoint.sh` in cron mode [docker/manage.py:121-137]().

Sources: [.github/workflows/crawler.yml:62-134](), [docker/entrypoint.sh:1-21](), [docker/manage.py:121-137]()

---

# Page: Test Suite and Quality Checks

# Test Suite and Quality Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_server/tools/storage_sync.py](mcp_server/tools/storage_sync.py)
- [tests/test_ai_analysis_response.py](tests/test_ai_analysis_response.py)
- [tests/test_frequency.py](tests/test_frequency.py)
- [tests/test_mcp_stdio.py](tests/test_mcp_stdio.py)
- [tests/test_rss_total_count.py](tests/test_rss_total_count.py)
- [tests/test_storage_sync.py](tests/test_storage_sync.py)
- [tests/test_time.py](tests/test_time.py)
- [trendradar/core/analyzer.py](trendradar/core/analyzer.py)
- [trendradar/core/frequency.py](trendradar/core/frequency.py)
- [trendradar/utils/__init__.py](trendradar/utils/__init__.py)
- [trendradar/utils/time.py](trendradar/utils/time.py)
- [trendradar/utils/url.py](trendradar/utils/url.py)

</details>



This section documents the test suite, quality assurance framework, and verification procedures for TrendRadar. The test infrastructure located in the `tests/` directory validates core functional components—including frequency matching, AI response normalization, time arithmetic, storage synchronization, MCP stdio communication, and RSS total item tracking—without requiring live network access or external credentials.

---

### 10.3.1 Test Suite Organization and Directory Structure

The test suite is structured to isolate specific functional domains of TrendRadar and the `mcp_server` service. Tests use standard Python unit testing (`unittest`, `unittest.mock`) and parameterization frameworks (`pytest`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["TestSuiteRunner"] --> B["TimeAndFreshnessTests"]
        A --> C["FrequencyConfigTests"]
        A --> D["AIResponseNormalization"]
        A --> E["StorageSyncWorkflow"]
        A --> F["MCPStdioTransport"]
        A --> G["RSSTotalCountTracking"]
    end

    subgraph "Code Entity Space"
        B --> B_CODE["tests/test_time.py\ntrendradar.utils.time"]
        C --> C_CODE["tests/test_frequency.py\ntrendradar.core.frequency"]
        D --> D_CODE["tests/test_ai_analysis_response.py\ntrendradar.ai.analyzer"]
        E --> E_CODE["tests/test_storage_sync.py\nmcp_server.tools.storage_sync.StorageSyncTools"]
        F --> F_CODE["tests/test_mcp_stdio.py\nmcp_server.server"]
        G --> G_CODE["tests/test_rss_total_count.py\ntrendradar.__main__.NewsAnalyzer"]
    end
```
Sources: `tests/test_time.py:1-38`[], `tests/test_frequency.py:1-42`[], `tests/test_ai_analysis_response.py:1-95`[], `tests/test_storage_sync.py:1-57`[], `tests/test_mcp_stdio.py:1-161`[], `tests/test_rss_total_count.py:1-134`[]

---

### 10.3.2 Frequency Matching and Global Filters

Keyword and regex matching are tested in `tests/test_frequency.py`, verifying that `load_frequency_words()` and `matches_word_groups()` correctly process custom syntax rules, including global filters (`[GLOBAL_FILTER]`), regex patterns, and negative exclusion rules [tests/test_frequency.py:8-38]().

```mermaid
graph LR
    Config["frequency_words.txt"] -->|load_frequency_words| Parser["trendradar.core.frequency"]
    Parser -->|Extracts| Global["Global Filters / Regex"]
    Parser -->|Extracts| Groups["Word Groups"]
    Title["News Title"] --> Matcher["matches_word_groups()"]
    Global --> Matcher
    Groups --> Matcher
    Matcher -->|Boolean Result| Verdict["Filter / Keep"]
```
Sources: `tests/test_frequency.py:8-38`[], `trendradar/core/frequency.py:96-171`[]

---

### 10.3.3 AI Analysis Response Normalization

Structured AI analysis sections (such as core trends, sentiments, and signals) returned by LiteLLM or provider models can sometimes produce unexpected scalar, list, or JSON types. `tests/test_ai_analysis_response.py` exercises `_coerce_analysis_text()` and `AIAnalyzer._parse_response()` to ensure robust handling of lists, nulls, and strings, and validates safe HTML escaping in `render_html_content()` [tests/test_ai_analysis_response.py:15-92]().

Sources: `tests/test_ai_analysis_response.py:15-92`[], `trendradar/ai/analyzer.py`[]

---

### 10.3.4 Time Utilities and Freshness Boundaries

Time parsing, timezones, and article freshness calculations are tested in `tests/test_time.py`. Functions such as `calculate_days_old()`, `is_within_days()`, and `format_iso_time_friendly()` are verified against fractional timestamps, negative offsets, and invalid input strings [tests/test_time.py:13-37]().

```mermaid
graph TD
    ISO["ISO 8601 Timestamp"] --> Parse["_parse_iso_time()"]
    Parse --> TZ["astimezone(target_tz)"]
    TZ --> Calc["calculate_days_old() / is_within_days()"]
    Calc -->|Freshness Decision| Output["Boolean / Friendly String"]
```
Sources: `tests/test_time.py:13-37`[], `trendradar/utils/time.py:96-191`[]

---

### 10.3.5 Remote Storage Synchronization

Storage synchronization tools are validated in `tests/test_storage_sync.py` using `StorageSyncTools` [tests/test_storage_sync.py:26-56](). The test mocks remote backend responses (`_FakeRemoteBackend`) and verifies that SQLite database files from remote S3 buckets are successfully downloaded to the local directory structure (`output/news/{date}.db`) [tests/test_storage_sync.py:10-56]().

Sources: `tests/test_storage_sync.py:26-57`[], `mcp_server/tools/storage_sync.py:19-109`[]

---

### 10.3.6 Model Context Protocol (MCP) Stdio Transport

The MCP server's stdio communication protocol is tested end-to-end in `tests/test_mcp_stdio.py` [tests/test_mcp_stdio.py:1-161](). 

```mermaid
graph TD
    Test["stdio_roundtrip()"] -->|Spawns Subprocess| Server["mcp_server.server --transport stdio"]
    Server -->|Reads JSON-RPC via stdin| Dispatch["FastMCP Dispatcher"]
    Dispatch -->|Calls Tool| Tool["get_current_config"]
    Tool -->|Returns JSON| Server
    Server -->|Writes JSON-RPC via stdout| Test
```
Sources: `tests/test_mcp_stdio.py:21-148`[]

This test launches `mcp_server.server` as a subprocess with a locked-down audit hook disabling external network access, performs a JSON-RPC `initialize` handshake, lists tools, calls `get_current_config`, and verifies that stdout contains valid JSON-RPC while debug logs correctly route to stderr [tests/test_mcp_stdio.py:21-160]().

Sources: `tests/test_mcp_stdio.py:21-160`[]

---

### 10.3.7 RSS Total Count and Mode Handlers

RSS aggregation totals across `incremental`, `current`, and `daily` modes are verified in `tests/test_rss_total_count.py` [tests/test_rss_total_count.py:53-130](). The test suite ensures that `_process_rss_data_by_mode()` correctly tracks `_rss_total_count` even when keyword matches are empty, when RSS display is disabled, or when items are filtered out by freshness boundaries [tests/test_rss_total_count.py:69-130]().

Sources: `tests/test_rss_total_count.py:53-130`[]

---

### 10.3.8 Running Tests Locally and in CI

To execute the full test suite locally, use `pytest` from the repository root:

```bash
# Run all unit tests with pytest
pytest

# Run a specific test module
pytest tests/test_mcp_stdio.py
pytest tests/test_rss_total_count.py
```

All test runs set `LITELLM_LOCAL_MODEL_COST_MAP="True"` to prevent remote network calls during LiteLLM initialization [tests/test_rss_total_count.py:8-9](). Continuous Integration workflows execute these tests automatically across multiple Python versions on every pull request and commit.

Sources: `tests/test_rss_total_count.py:8-9`[], `tests/test_mcp_stdio.py:45-56`[]

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [config/config.yaml](config/config.yaml)
- [trendradar/__main__.py](trendradar/__main__.py)
- [version_configs](version_configs)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within TrendRadar. It serves as a technical reference for onboarding engineers to understand the internal language and implementation details of the system.

## 1. Core Application Concepts

### AppContext
The central dependency injection and service orchestration container. It encapsulates the global configuration and provides access to singleton-like services (Storage, Scheduler, AI) to avoid global state.
*   **Implementation**: `AppContext` class in [trendradar/context.py:47-79]().
*   **Role**: Manages lifecycle, provides formatted time based on configured timezones [trendradar/context.py:160-175](), and initializes the storage backend [trendradar/context.py:183-209]().

Sources: [trendradar/context.py:47-79](), [trendradar/context.py:160-175](), [trendradar/context.py:183-209]()

### Report Modes
The strategy used to determine which news items are included in a notification or report batch.
*   **Daily**: A summary of all matching news collected since the start of the current day [trendradar/__main__.py:47-52]().
*   **Current**: A snapshot of news currently appearing on the hotlists of monitored platforms [trendradar/__main__.py:41-46]().
*   **Incremental**: A delta-only mode that only processes and notifies about news items that have appeared since the last crawl [trendradar/__main__.py:35-40]().

Sources: [trendradar/__main__.py:35-52]()

### NewsItem vs. RSSItem
The internal data structures representing the two primary types of data ingested by the system.
*   **NewsItem**: Represents a trending topic from a platform (e.g., Weibo, Baidu). Includes `rank` and `platform_id` [trendradar/storage/base.py:14-25]().
*   **RSSItem**: Represents a post from a standard RSS/Atom feed. Includes `guid` and `author` [trendradar/storage/base.py:40-52]().

Sources: [trendradar/storage/base.py:14-52]()

## 2. Filtering & Scoring Jargon

### Keyword Matching
The process of filtering news titles against a list of user-defined patterns in `frequency_words.txt`.
*   **Word Groups**: A syntax allowing logical AND matching (e.g., `AI+OpenAI`) [trendradar/core/analyzer.py:23-29]().
*   **Global Filters**: Negative keywords (prefixed with `-`) that exclude a title if matched [trendradar/core/analyzer.py:31-35]().

Sources: [trendradar/core/analyzer.py:23-35]()

### AI Interest Scoring
A semantic filtering mechanism that uses LLMs to score news relevance against a natural language description in `ai_interests.txt`.
*   **Implementation**: `AIFilterPipeline` [trendradar/ai/filter_pipeline.py:43-43]().
*   **Logic**: Titles are scored from 0.0 to 1.0. Only items exceeding `min_score` are retained [config/config.yaml:196-198]().

Sources: [config/config.yaml:196-198](), [trendradar/ai/filter_pipeline.py:43-55]()

### Hotspot Weight (Frequency)
A calculation of how "hot" a topic is based on its recurrence across different platforms or time intervals.
*   **Logic**: Handled by `count_word_frequency` [trendradar/core/analyzer.py:108-115]().

Sources: [trendradar/core/analyzer.py:108-115]()

## 3. Storage & Infrastructure

### Storage Backend
The abstraction layer for data persistence. TrendRadar supports local and remote storage.
*   **Local**: Uses SQLite databases partitioned by date (e.g., `output/db/2023-10-27/news.db`) [trendradar/storage/local.py:15-25]().
*   **Remote**: Syncs data to S3-compatible object storage [trendradar/storage/remote.py:18-30]().
*   **Schema**: Managed via `SQLiteStorageMixin` [trendradar/storage/sqlite_mixin.py:18-27]().

Sources: [trendradar/storage/local.py:15-25](), [trendradar/storage/remote.py:18-30](), [trendradar/storage/sqlite_mixin.py:18-27]()

### MCP (Model Context Protocol)
A protocol used to expose TrendRadar's data to AI agents (like Claude or Cursor).
*   **Server**: Implemented in the `mcp_server` package [mcp_server/__init__.py:1-8]().
*   **Tools**: Functions like `trigger_crawl` [mcp_server/tools/system.py:201-210]() and `query_news` that agents can call.

Sources: [mcp_server/__init__.py:1-8](), [mcp_server/tools/system.py:201-210]()

## 4. System Architecture Diagrams

### Data Flow: Crawl to Storage
The following diagram illustrates how the `DataFetcher` interacts with the `StorageManager` via the `NewsAnalyzer` (the main entry point).

**Diagram: Data Ingestion Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserConfig["config.yaml"]
    end

    subgraph "CodeEntitySpace"
        Fetcher["DataFetcher"]
        Analyzer["NewsAnalyzer"]
        Storage["StorageManager"]
        SQLite["sqlite_mixin.py"]
        
        Analyzer --> Fetcher
        Fetcher --> Analyzer
        Analyzer --> Storage
        Storage --> SQLite
    end

    UserConfig -.-> Analyzer
```
Sources: [trendradar/__main__.py:78-91](), [trendradar/storage/manager.py:44-55](), [trendradar/storage/sqlite_mixin.py:119-130]()

### Filtering Logic: Keyword vs AI
This diagram shows the decision path within `AppContext` for selecting a filtering strategy.

**Diagram: Filter Selection & Execution**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Method["filter.method"]
    end

    subgraph "CodeEntitySpace"
        Ctx["AppContext"]
        KMatch["matches_word_groups"]
        AIPipe["AIFilterPipeline"]
        
        Ctx --> KMatch
        Ctx --> AIPipe
    end
    
    Method -.-> Ctx
```
Sources: [trendradar/context.py:139-156](), [trendradar/core/analyzer.py:23-45](), [trendradar/ai/filter_pipeline.py:43-55]()

## 5. Technical Abbreviations Reference

| Abbreviation | Full Term | Context in Code |
| :--- | :--- | :--- |
| **UA** | User Agent | Used in `DataFetcher` to mimic browsers during crawling. |
| **GUID** | Globally Unique Identifier | Primary key for deduplicating `RSSItem` entries [trendradar/storage/sqlite_mixin.py:105-113](). |
| **Webhook** | HTTP Callback | Used by `NotificationDispatcher` for Feishu, DingTalk, and Slack [trendradar/notification/dispatcher.py:15-30](). |
| **LiteLLM** | Lightweight LLM Library | The underlying library for multi-provider AI support [config/config.yaml:230-245](). |

Sources: [trendradar/storage/sqlite_mixin.py:105-113](), [trendradar/notification/dispatcher.py:15-30](), [config/config.yaml:230-245]()