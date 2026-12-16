<!-- source: DeepWiki mcp.deepwiki.com · repo darkzOGx/youtube-automation-agent · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides a high-level introduction to the YouTube Automation Agent system, explaining its purpose, architecture, and core capabilities. The YouTube Automation Agent is a Node.js application that automates the complete YouTube content lifecycle using a pipeline of specialized AI agents.

For detailed information about individual components, see:
- System architecture details: [System Architecture](#1.1)
- Feature specifications: [Key Features and Capabilities](#1.2)
- Initial setup procedures: [Getting Started](#2)
- Individual agent implementations: [Agent System](#3)

---

## Purpose and Capabilities

The YouTube Automation Agent is a 24/7 automated content production and publishing system designed to manage YouTube channels with minimal human intervention. The system performs the following functions:

| Function | Description |
|----------|-------------|
| **Content Planning** | Analyzes YouTube trends and historical performance to identify optimal topics |
| **Script Generation** | Creates structured video scripts with hooks, main content, and calls-to-action |
| **Visual Asset Creation** | Generates thumbnails using AI image generation (DALL-E or alternatives) |
| **SEO Optimization** | Produces titles, descriptions, tags, and metadata optimized for discoverability |
| **Video Production** | Assembles scripts into videos with TTS narration, visuals, and captions |
| **Automated Publishing** | Uploads content to YouTube on an optimized schedule |
| **Performance Analytics** | Tracks video performance and feeds insights back into strategy |

The system operates as a closed feedback loop where analytics data continuously improves content strategy, creating a self-optimizing content engine.

**Sources:** [README.md:1-14](), [README.md:39-66]()

---

## System Architecture Overview

The system implements a multi-agent architecture where seven specialized agents collaborate in a sequential pipeline. Each agent has a specific responsibility and produces outputs consumed by downstream agents.

### Agent Pipeline Flow

```mermaid
graph TD
    Input["User Trigger<br/>(CLI/API/Schedule)"]
    
    CSA["Content Strategy Agent<br/>agents/content-strategy-agent.js"]
    SWA["Script Writer Agent<br/>agents/script-writer-agent.js"]
    TDA["Thumbnail Designer Agent<br/>agents/thumbnail-designer-agent.js"]
    SEOA["SEO Optimizer Agent<br/>agents/seo-optimizer-agent.js"]
    PMA["Production Management Agent<br/>agents/production-management-agent.js"]
    PSA["Publishing Scheduling Agent<br/>agents/publishing-scheduling-agent.js"]
    AOA["Analytics Optimization Agent<br/>agents/analytics-optimization-agent.js"]
    
    YT["YouTube Data API v3<br/>googleapis library"]
    DB[("Database<br/>analytics.db")]
    FS["File System<br/>data/ uploads/ temp/"]
    
    Input --> CSA
    CSA -->|"strategy object"| SWA
    CSA -->|"strategy object"| SEOA
    SWA -->|"script object"| TDA
    SWA -->|"script object"| SEOA
    SWA -->|"script object"| PMA
    TDA -->|"thumbnail assets"| PMA
    SEOA -->|"SEO metadata"| PMA
    PMA -->|"productionData"| PSA
    PSA -->|"upload"| YT
    YT -->|"performance data"| AOA
    AOA -->|"insights"| CSA
    
    CSA -.->|"read/write"| DB
    PMA -.->|"read/write"| DB
    PSA -.->|"read/write"| DB
    AOA -.->|"read/write"| DB
    
    PMA -.->|"store assets"| FS
    TDA -.->|"store images"| FS
```

**Agent Pipeline Sequence**

This diagram shows the actual file locations and data objects passed between agents in the content generation pipeline.

**Sources:** [README.md:276-288](), [README.md:39-66]()

---

## Technology Stack

The system is built on Node.js and integrates with external services via REST APIs. The following table lists the core technologies and their roles:

| Technology | Version/Service | Purpose | Configuration |
|------------|-----------------|---------|---------------|
| **Node.js** | 18+ | Runtime environment | `NODE_ENV`, `PORT` in [.env.example:8-9]() |
| **YouTube Data API** | v3 | Video upload and metadata | `credentials.json` in `config/` |
| **YouTube Analytics API** | v3 | Performance metrics | Same OAuth credentials |
| **OpenAI GPT-4** | Latest | Script and text generation | `OPENAI_API_KEY` in [.env.example:5]() |
| **OpenAI DALL-E 3** | Latest | Thumbnail image generation | Same API key |
| **OpenAI TTS** | Latest | Audio narration | Same API key |
| **Google Gemini** | Latest | Optional GPT alternative | `GEMINI_API_KEY` (optional) |
| **SQLite** | 3.x | Analytics and state storage | `ANALYTICS_DB_PATH` in [.env.example:42]() |
| **Express** | 4.x | HTTP server for dashboard | Serves on port 3456 |

**Sources:** [README.md:88-93](), [.env.example:1-51]()

---

## Directory Structure and Code Organization

The codebase is organized into functional directories that separate agents, configuration, data storage, and utility code.

### File System Layout

```mermaid
graph TB
    Root["youtube-automation-agent/"]
    
    Agents["agents/<br/>Agent Implementations"]
    Config["config/<br/>Credentials & Settings"]
    DB["database/<br/>DB Management"]
    Data["data/<br/>Generated Content"]
    Logs["logs/<br/>Application Logs"]
    Schedules["schedules/<br/>Automation Cron"]
    Utils["utils/<br/>Helper Functions"]
    Workflows["workflows/<br/>Content Pipelines"]
    Uploads["uploads/<br/>Temp Upload Files"]
    Dashboard["dashboard/<br/>Web UI"]
    
    Root --> Agents
    Root --> Config
    Root --> DB
    Root --> Data
    Root --> Logs
    Root --> Schedules
    Root --> Utils
    Root --> Workflows
    Root --> Uploads
    Root --> Dashboard
    
    Agents --> CSAFile["content-strategy-agent.js"]
    Agents --> SWAFile["script-writer-agent.js"]
    Agents --> TDAFile["thumbnail-designer-agent.js"]
    Agents --> SEOAFile["seo-optimizer-agent.js"]
    Agents --> PMAFile["production-management-agent.js"]
    Agents --> PSAFile["publishing-scheduling-agent.js"]
    Agents --> AOAFile["analytics-optimization-agent.js"]
    
    Config --> Creds["credentials.json<br/>YouTube OAuth"]
    Config --> EnvEx[".env.example<br/>Template"]
    
    Data --> Production["production/<br/>Metadata"]
    Data --> Assets["assets/<br/>Visual Assets"]
    Data --> Videos["videos/<br/>Final Videos"]
    Data --> Audio["audio/<br/>Narration"]
    Data --> Scripts["scripts/<br/>Script Files"]
    Data --> Thumbs["thumbnail-templates/"]
    
    Uploads --> ThumbUp["thumbnails/<br/>Generated Images"]
    
    Utils --> AIService["ai-service.js<br/>OpenAI/Gemini"]
    Utils --> YTClient["youtube-client.js<br/>API Wrapper"]
    
    Dashboard --> HTML["index.html<br/>Web Dashboard"]
```

**File System Organization**

This diagram maps the directory structure to actual paths in the repository, showing where each component type is located.

**Sources:** [README.md:290-302]()

---

## Configuration System

The system uses a dual-configuration approach with environment variables for secrets and a JSON file for OAuth credentials.

### Configuration Files

| File | Purpose | Contains |
|------|---------|----------|
| `.env` | Environment variables and API keys | OpenAI key, port, logging, rate limits |
| `config/credentials.json` | YouTube OAuth2 credentials | Client ID, client secret, redirect URIs |
| `.env.example` | Configuration template | Example values for all settings |

### Key Configuration Parameters

```mermaid
graph LR
    EnvFile[".env File"]
    CredFile["credentials.json"]
    
    EnvFile --> OpenAI["OPENAI_API_KEY<br/>AI Service Auth"]
    EnvFile --> NodeEnv["NODE_ENV<br/>production/development"]
    EnvFile --> Port["PORT<br/>Default: 3456"]
    EnvFile --> Channel["CHANNEL_NAME<br/>TARGET_AUDIENCE"]
    EnvFile --> YouTube["YOUTUBE_REGION<br/>DEFAULT_PRIVACY_STATUS"]
    EnvFile --> RateLimit["GLOBAL_RATE_LIMIT_PER_HOUR<br/>DEFAULT_DELAY_BETWEEN_POSTS"]
    EnvFile --> Analytics["ANALYTICS_DB_PATH<br/>./data/analytics.db"]
    
    CredFile --> ClientID["OAuth Client ID"]
    CredFile --> ClientSecret["OAuth Client Secret"]
    CredFile --> RedirectURI["Redirect URIs"]
```

**Configuration Loading Process**

This diagram shows the specific configuration keys used by the system and their source files.

For detailed configuration instructions, see [Configuration](#2.2) and [Environment Variables Reference](#2.2.1).

**Sources:** [.env.example:1-51]()

---

## Runtime Environment

The system runs as a single Node.js process that combines an HTTP server for the dashboard with background scheduling for automated tasks.

### Process Architecture

| Component | Description | Port/Schedule |
|-----------|-------------|---------------|
| **HTTP Server** | Express server serving dashboard and API | Port 3456 (configurable) |
| **Task Scheduler** | Internal cron-like scheduler | Runs at defined intervals |
| **Content Generator** | Daily content generation | 6:00 AM daily |
| **Analytics Collector** | Performance data retrieval | 9:00 AM daily |
| **Queue Processor** | Publishing queue management | Every 15 minutes |
| **Optimizer** | Strategy optimization tasks | 10:00 PM daily |

### Entry Points

```mermaid
graph TB
    Start["Application Start<br/>npm start"]
    
    Server["Express Server<br/>PORT 3456"]
    Scheduler["Task Scheduler<br/>schedules/"]
    
    Start --> Server
    Start --> Scheduler
    
    Server --> Health["GET /health<br/>System Status"]
    Server --> Generate["POST /generate<br/>Trigger Generation"]
    Server --> Schedule["GET /schedule<br/>View Queue"]
    Server --> Analytics["GET /analytics<br/>Performance Data"]
    Server --> Dashboard["Static Files<br/>dashboard/index.html"]
    
    Scheduler --> Morning["6:00 AM<br/>Content Generation"]
    Scheduler --> AnalyticsCron["9:00 AM<br/>Analytics Collection"]
    Scheduler --> QueueProc["Every 15 min<br/>Queue Processing"]
    Scheduler --> Evening["10:00 PM<br/>Optimization"]
    
    Morning --> CSA["Content Strategy Agent"]
    AnalyticsCron --> AOA["Analytics Agent"]
    QueueProc --> PSA["Publishing Agent"]
    Evening --> CSA
```

**Runtime Components and Scheduling**

This diagram shows how the application initializes and the scheduled tasks that run automatically.

For deployment options, see [Deployment and Operations](#8).

**Sources:** [README.md:212-221](), [.env.example:8-10]()

---

## External Service Integration

The system integrates with three primary external services through REST APIs.

### API Dependencies

```mermaid
graph TB
    App["YouTube Automation Agent<br/>Node.js Application"]
    
    subgraph "Google Services"
        YTData["YouTube Data API v3<br/>• Video Upload<br/>• Metadata Management<br/>• Channel Info"]
        YTAnalytics["YouTube Analytics API<br/>• View Metrics<br/>• Watch Time<br/>• CTR Data"]
    end
    
    subgraph "OpenAI Services"
        GPT["GPT-4 API<br/>• Script Generation<br/>• Text Optimization"]
        DALLE["DALL-E 3 API<br/>• Thumbnail Generation<br/>• Visual Assets"]
        TTS["TTS API<br/>• Audio Narration<br/>• Voice: alloy/nova"]
    end
    
    subgraph "Optional Services"
        Gemini["Google Gemini API<br/>• Alternative to GPT<br/>• Free Tier: 60 req/min"]
    end
    
    Auth["Authentication Layer"]
    
    Auth --> YTOAuth["OAuth2 Tokens<br/>credentials.json"]
    Auth --> OpenAIKey["API Key<br/>OPENAI_API_KEY"]
    Auth --> GeminiKey["API Key<br/>GEMINI_API_KEY"]
    
    YTOAuth --> YTData
    YTOAuth --> YTAnalytics
    OpenAIKey --> GPT
    OpenAIKey --> DALLE
    OpenAIKey --> TTS
    GeminiKey --> Gemini
    
    App --> YTData
    App --> YTAnalytics
    App --> GPT
    App --> DALLE
    App --> TTS
    App -.->|"Optional"| Gemini
```

**External Service Integration Architecture**

This diagram shows the actual API services used and their authentication methods.

### API Usage Summary

| Service | Quota/Limits | Cost Model | Usage |
|---------|--------------|------------|-------|
| YouTube Data API | 10,000 units/day | Free | Upload videos, set metadata |
| YouTube Analytics API | Shared quota | Free | Retrieve performance metrics |
| OpenAI GPT-4 | Rate limited by tier | ~$0.01/1K tokens | Generate scripts and text |
| OpenAI DALL-E 3 | Rate limited by tier | ~$0.04/image | Generate thumbnails |
| OpenAI TTS | Rate limited by tier | ~$0.015/1K chars | Generate narration audio |
| Google Gemini | 60 requests/min (free) | Free tier available | Alternative text generation |

For API credential setup, see [API Credentials Setup](#2.2.2).

**Sources:** [README.md:68-77](), [README.md:143-170](), [.env.example:5]()

---

## Data Persistence Model

The system uses a dual-storage architecture separating structured data (database) from binary assets (file system).

### Storage Architecture

```mermaid
graph TB
    AppLayer["Application Layer<br/>Agent System"]
    
    DBLayer[("Database Layer<br/>analytics.db")]
    FSLayer["File System Layer"]
    
    AppLayer --> DBLayer
    AppLayer --> FSLayer
    
    DBLayer --> ContentHistory["content_history table<br/>Past Performance"]
    DBLayer --> Keywords["keywords table<br/>SEO Data"]
    DBLayer --> AnalyticsTable["analytics table<br/>Video Metrics"]
    DBLayer --> Strategies["strategies table<br/>Generated Plans"]
    DBLayer --> ScriptsTable["scripts table<br/>Script Metadata"]
    DBLayer --> SEOTable["seo_metadata table<br/>Titles/Tags/Descriptions"]
    DBLayer --> ProdTable["production_records table<br/>Asset References"]
    DBLayer --> ScheduleTable["publish_schedule table<br/>Queue Management"]
    
    FSLayer --> DataDir["data/"]
    FSLayer --> UploadsDir["uploads/"]
    FSLayer --> TempDir["temp/"]
    
    DataDir --> ProdFiles["production/<br/>JSON Metadata"]
    DataDir --> VideoFiles["videos/<br/>MP4 Files"]
    DataDir --> AudioFiles["audio/<br/>TTS Audio"]
    DataDir --> ScriptFiles["scripts/<br/>Script Text"]
    DataDir --> AssetFiles["assets/<br/>Visual Assets"]
    
    UploadsDir --> ThumbFiles["thumbnails/<br/>PNG Images"]
    
    ProdTable -.->|"file_path reference"| VideoFiles
    ProdTable -.->|"file_path reference"| AudioFiles
    ScheduleTable -.->|"production_id FK"| ProdTable
```

**Data Persistence Architecture**

This diagram shows actual database tables and file system directories used for storage.

### Database vs File System Usage

| Data Type | Storage Location | Reason |
|-----------|------------------|--------|
| Video metadata | `analytics.db` tables | Queryable, relational |
| Performance metrics | `analytics.db` tables | Trend analysis, aggregation |
| Content strategies | `analytics.db` tables | Historical tracking |
| Publishing schedule | `analytics.db` tables | Queue management |
| Video files (MP4) | `data/videos/` | Large binary files |
| Audio files (MP3) | `data/audio/` | Large binary files |
| Thumbnail images (PNG) | `uploads/thumbnails/` | Staging for upload |
| Temporary processing files | `temp/` | Ephemeral, deleted after use |

For detailed database schema, see [Database Schema and Operations](#6.1).

**Sources:** [.env.example:42](), [README.md:290-302]()

---

## Operational Modes

The system supports multiple operational modes to accommodate different use cases.

### Execution Modes

| Mode | Trigger | Use Case |
|------|---------|----------|
| **Scheduled Automation** | Internal cron scheduler | 24/7 unattended operation |
| **API-Triggered** | HTTP POST to `/generate` endpoint | On-demand content generation |
| **CLI-Triggered** | `npm run generate` command | Manual testing and debugging |
| **Dashboard-Triggered** | Web UI button click | Interactive operation |

### Scheduling Configuration

The system runs four automated tasks by default:

```mermaid
gantt
    title Daily Automation Schedule
    dateFormat HH:mm
    axisFormat %H:%M
    
    section Content
    Content Generation :06:00, 1h
    
    section Analytics
    Analytics Collection :09:00, 30m
    
    section Publishing
    Queue Processing :milestone, 00:15, 0m
    Queue Processing :milestone, 00:30, 0m
    Queue Processing :milestone, 00:45, 0m
    Queue Processing :milestone, 01:00, 0m
    
    section Optimization
    Strategy Optimization :22:00, 1h
```

**Daily Automation Timeline**

For customizing schedules, see [Scheduling and Automation](#8.2).

**Sources:** [README.md:212-221]()

---

## System Health and Monitoring

The system exposes health check endpoints and maintains operational logs.

### Monitoring Endpoints

| Endpoint | Method | Returns | Purpose |
|----------|--------|---------|---------|
| `/health` | GET | System status JSON | Health monitoring |
| `/schedule` | GET | Publish queue | View pending uploads |
| `/analytics` | GET | Performance metrics | View video performance |
| `dashboard/index.html` | GET | HTML page | Visual monitoring UI |

### Dashboard Access

The web dashboard is accessible at `http://localhost:3456` (or configured port) and provides:

- System status indicators
- Upcoming publish schedule
- Agent activity status
- Performance metrics overview
- Manual trigger buttons

For dashboard details, see [Web Dashboard Interface](#7.1).

**Sources:** [README.md:126-127](), [.env.example:9]()

---

## Getting Started

To begin using the YouTube Automation Agent:

1. **Prerequisites**: Install Node.js 18+, obtain YouTube API credentials, and get OpenAI or Gemini API key
2. **Installation**: Clone repository and run `npm install`
3. **Configuration**: Copy `.env.example` to `.env` and `credentials.example.json` to `credentials.json`, then fill in credentials
4. **Authentication**: Run authentication script to obtain YouTube OAuth tokens
5. **Launch**: Execute `npm start` to begin automated operation

For detailed setup instructions, see [Getting Started](#2).

**Sources:** [README.md:86-127]()

---

