<!-- source: DeepWiki mcp.deepwiki.com · repo sansan0/TrendRadar · page 3 Core Application Architecture · fetched 2026-11-13 -->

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

