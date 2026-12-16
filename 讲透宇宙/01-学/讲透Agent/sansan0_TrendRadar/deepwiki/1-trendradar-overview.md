<!-- source: DeepWiki mcp.deepwiki.com · repo sansan0/TrendRadar · page 1 TrendRadar Overview · fetched 2026-11-13 -->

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

