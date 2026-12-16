# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)

</details>



This page describes what Horizon is, what problem it solves, and provides a map of its major components and their relationships. For installation and setup, see [Getting Started](). For detailed architecture, see [System Architecture](). For full configuration reference, see [Configuration Reference]().

---

## What Is Horizon?

Horizon is an AI-driven information aggregation system. It monitors multiple content sources — GitHub, Hacker News, RSS feeds, Reddit, Telegram, Twitter/X, and financial watchlists via OpenBB — collects new content published within a configurable time window, uses an AI model to score and filter items by relevance, enriches high-scoring items with web-sourced background context, and delivers structured reports via Markdown, Email, or Webhooks.

The primary use case is keeping up with academic peers, open-source projects, and technical trends without manually checking many sources.

Sources: [README.md:1-86](), [README_zh.md:1-86]()

---

## Key Features

| Feature | Description |
|---|---|
| **Multi-source aggregation** | Fetches from GitHub (events + releases), Hacker News, RSS, Reddit, Telegram, Twitter/X, GDELT, Google News, and OpenBB [README.md:75](). |
| **AI scoring** | Every item receives an `ai_score` (0–10) using a configurable AI provider (Claude, GPT, Gemini, DeepSeek, etc.) [README.md:76](). |
| **Deduplication** | Cross-source URL deduplication and semantic topic deduplication [README.md:77](). |
| **Content enrichment** | High-scoring items are supplemented with DuckDuckGo web search results and AI-generated background [README.md:78](). |
| **Multilingual summaries** | Generates Markdown reports in English and Chinese [README.md:80](). |
| **Delivery Channels** | Supports GitHub Pages, Email (SMTP/IMAP), and Webhooks (Feishu/Lark, DingTalk, Slack, Discord) [README.md:81-83](). |
| **MCP Integration** | Model Context Protocol server for integrating the pipeline with AI agents [README.md:152](). |

Sources: [README.md:73-86](), [pyproject.toml:8-23]()

---

## Repository Layout

```
horizon/
├── src/
│   ├── main.py               # CLI entry point [pyproject.toml:36]()
│   ├── orchestrator.py       # HorizonOrchestrator (pipeline coordinator)
│   ├── models.py             # Pydantic data models
│   ├── scrapers/             # Source-specific scrapers
│   │   ├── base.py           # BaseScraper abstract class
│   │   ├── github.py         # GitHubScraper
│   │   ├── hackernews.py     # HackerNewsScraper
│   │   ├── rss.py            # RSSScraper
│   │   ├── reddit.py         # RedditScraper
│   │   ├── telegram.py       # TelegramScraper
│   │   ├── twitter.py        # TwitterScraper (Apify/Playwright)
│   │   ├── openbb_scraper.py # OpenBB financial news
│   │   ├── gdelt.py          # GDELTScraper
│   │   ├── google_news.py    # GoogleNewsScraper
│   │   └── ossinsight.py     # OSSInsight trending repos
│   ├── ai/                   # AI processing pipeline
│   │   ├── client.py         # AIClient abstraction + provider implementations
│   │   ├── analyzer.py       # ContentAnalyzer (scoring)
│   │   ├── classifier.py     # ContentClassifier (profile matching)
│   │   ├── enricher.py       # ContentEnricher (web search + background)
│   │   ├── summarizer.py     # DailySummarizer (Markdown generation)
│   │   └── profiles/         # Processing Profiles system
│   ├── services/             # Delivery and notifications
│   │   ├── email_manager.py  # SMTP/IMAP service
│   │   ├── webhook.py        # Webhook delivery logic
│   │   └── webhook_cli.py    # Webhook CLI entry point [pyproject.toml:39]()
│   ├── mcp/                  # Model Context Protocol
│   │   └── server.py         # MCP Server implementation [pyproject.toml:37]()
│   ├── setup/
│   │   └── wizard.py         # Interactive setup tool [pyproject.toml:38]()
│   └── storage/
│       └── manager.py        # StorageManager (config load + file write)
├── data/
│   ├── config.json           # Runtime configuration
│   └── summaries/            # Generated Markdown output
├── docs/
│   └── _posts/               # Jekyll-formatted summaries for gh-pages
├── .env                      # API keys
└── scripts/
    └── daily-run.sh          # Local cron deployment script
```

Sources: [pyproject.toml:35-40](), [README.md:87-158]()

---

## Component Map

The following diagram maps every major component to its source file and shows the primary data flow from configuration to final delivery.

**Diagram: Horizon component map (code entities)**

```mermaid
flowchart TD
    CLI["src/main.py\nmain()"]
    CFG["data/config.json\n+ .env"]
    ORCH["src/orchestrator.py\nHorizonOrchestrator.run()"]
    STORE["src/storage/manager.py\nStorageManager"]

    subgraph SCRAPERS["src/scrapers/"]
        GH["github.py\nGitHubScraper"]
        HN["hackernews.py\nHackerNewsScraper"]
        RSS["rss.py\nRSSScraper"]
        RD["reddit.py\nRedditScraper"]
        TG["telegram.py\nTelegramScraper"]
        TW["twitter.py\nTwitterScraper"]
        OBB["openbb_scraper.py\nOpenBBScraper"]
        GNS["google_news.py\nGoogleNewsScraper"]
    end

    subgraph AI["src/ai/"]
        CLASS["classifier.py\nContentClassifier"]
        ANA["analyzer.py\nContentAnalyzer"]
        ENR["enricher.py\nContentEnricher"]
        SUM["summarizer.py\nDailySummarizer"]
        CLIENT["client.py\nAIClient / create_ai_client()"]
        PROF["profiles/\nProfileRegistry"]
    end

    subgraph DELIVERY["src/services/"]
        EMAIL["email_manager.py\nEmailManager"]
        WEBHOOK["webhook.py\nWebhookNotifier"]
    end

    subgraph OUTPUT["Output targets"]
        SUMFILE["data/summaries/\nhorizon-YYYY-MM-DD-lang.md"]
        JEKYLL["docs/_posts/\nJekyll Posts"]
        MCP["src/mcp/server.py\nhorizon-mcp"]
    end

    CFG --> CLI
    CLI --> ORCH
    ORCH --> SCRAPERS
    SCRAPERS -->|"List[ContentItem]"| ORCH
    ORCH --> CLASS
    CLASS --> ANA
    ANA --> ENR
    ENR --> SUM
    SUM -->|"Markdown str"| ORCH
    ORCH --> STORE
    ORCH --> EMAIL
    ORCH --> WEBHOOK
    STORE --> SUMFILE
    STORE --> JEKYLL
    CLIENT --> ANA
    CLIENT --> ENR
    PROF --> CLASS
    PROF --> ANA
    ORCH -.-> MCP
```

Sources: [README.md:89-158](), [pyproject.toml:35-40]()

---

## End-to-End Pipeline

Every invocation of the `horizon` CLI command runs a multi-stage sequential pipeline. The `HorizonOrchestrator` class in `src/orchestrator.py` coordinates all of them.

**Diagram: Content processing pipeline**

```mermaid
flowchart LR
    F["Stage 1\nFetch\nScrapers\nconcurrently"]
    D1["Stage 2\nCross-source\nDedup\n(by URL)"]
    CL["Stage 3\nClassification\nProfile\nMatching"]
    SC["Stage 4\nAI Scoring\nContentAnalyzer\nbatches"]
    FL["Stage 5\nScore Filter\nai_score >=\nthreshold"]
    D2["Stage 6\nTopic Dedup\nSemantic\nAnalysis"]
    EN["Stage 7\nEnrichment\nContentEnricher\n(Tool Use)"]
    SU["Stage 8\nSummary\nDailySummarizer\n(Markdown)"]
    DL["Stage 9\nDelivery\nEmail/Webhook/\nStorage"]

    F --> D1 --> CL --> SC --> FL --> D2 --> EN --> SU --> DL
```

| Stage | Key class / function | Output |
|---|---|---|
| Fetch | `BaseScraper.fetch(since)` | `List[ContentItem]` per source |
| Cross-source dedup | `HorizonOrchestrator` (internal) | Merged `ContentItem` list by URL |
| Classification | `ContentClassifier.resolve()` | `ClassificationResult` per item |
| AI scoring | `ContentAnalyzer.analyze_batch()` | `ai_score`, `ai_reason`, `ai_tags` |
| Score filter | `HorizonOrchestrator` (internal) | Items meeting profile `threshold` |
| Topic dedup | `HorizonOrchestrator` (internal) | Semantic merging via `topic_dedup` |
| Enrichment | `ContentEnricher.enrich_batch()` | Web context + bilingual artifacts |
| Summary | `DailySummarizer.generate_summary()` | Markdown string for website/email |
| Delivery | `StorageManager`, `EmailManager`, `WebhookNotifier` | Files, Emails, Chat messages |

Sources: [README.md:87-167]()

---

## AI Provider Abstraction

Horizon abstracts AI provider differences behind a single `AIClient` interface defined in `src/ai/client.py`. The `create_ai_client()` factory reads `AIConfig` from `data/config.json` and instantiates the correct concrete client.

**Diagram: AIClient provider abstraction**

```mermaid
flowchart TD
    FACTORY["create_ai_client(AIConfig)\nsrc/ai/client.py"]
    AC["AIClient\n.complete(system, user, temp, max_tokens)"]
    ANTC["AnthropicClient\n(Claude)"]
    OAIC["OpenAIClient\n(GPT, DeepSeek, Doubao, etc)"]
    GEMC["GeminiClient\n(Google GenAI)"]
    AZURE["AzureOpenAIClient\n(Azure OpenAI)"]
    CHAIN["ChainedAIClient\n(High Availability)"]

    FACTORY --> ANTC & OAIC & GEMC & AZURE & CHAIN
    ANTC & OAIC & GEMC & AZURE & CHAIN -.->|"implements"| AC

    AC --> ANA["ContentAnalyzer"]
    AC --> ENR["ContentEnricher"]
```

Sources: [pyproject.toml:11-13](), [README.md:16-23]()

---

## Core Data Model

All content flowing through the pipeline is represented as a `ContentItem` Pydantic model defined in `src/models.py`. Fields are added progressively as each pipeline stage runs.

| Field group | Fields | Set by |
|---|---|---|
| Identity | `id`, `source_type`, `url`, `title` | Scrapers |
| Raw content | `content`, `discussion`, `metadata` | Scrapers |
| Processing | `ProcessingResult` (score, reason, tags, artifacts) | `ContentAnalyzer`, `ContentEnricher` |
| Enrichment | `ProcessingResult.artifacts` (bilingual blocks) | `ContentEnricher` |

Sources: [README.md:73-86]()

---

## Dependencies

Key third-party libraries used by Horizon:

| Library | Role |
|---|---|
| `httpx` | Async HTTP client used by all scrapers [pyproject.toml:9]() |
| `feedparser` | RSS/Atom feed parsing [pyproject.toml:10]() |
| `anthropic`, `openai`, `google-genai` | AI provider SDKs [pyproject.toml:11-13]() |
| `pydantic` | Data validation and configuration models [pyproject.toml:14]() |
| `rich` | Terminal progress and logging output [pyproject.toml:16]() |
| `tenacity` | Retry / exponential backoff for AI calls [pyproject.toml:17]() |
| `ddgs` | DuckDuckGo search used by `ContentEnricher` [pyproject.toml:19]() |
| `mcp` | Model Context Protocol implementation [pyproject.toml:22]() |
| `trafilatura` | Web content extraction (optional extra) [pyproject.toml:32]() |
| `openbb` | Financial news (optional extra) [pyproject.toml:31]() |

Sources: [pyproject.toml:8-33]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/config.example.json](data/config.example.json)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page covers everything a new user needs to install Horizon, configure credentials, and execute their first run. It describes the setup process at a practical level — prerequisites, dependency installation, credential files, and the `config.json` bootstrap.

For a conceptual explanation of what Horizon does and how its components fit together, see [System Architecture](#3). For a complete field-by-field reference of every configuration option, see [Configuration Reference](#7).

---

## Prerequisites

| Requirement | Minimum Version | Notes |
|---|---|---|
| Python | 3.11 | Specified in [pyproject.toml:7]() |
| `uv` | any recent | Recommended package manager [README.md:12]() |
| An AI provider API key | — | At least one of Anthropic, OpenAI, Gemini, or DeepSeek |
| `git` | any | For cloning the repository |

You must supply at least one AI provider API key. The GitHub token is optional but strongly recommended to avoid rate limiting when using the GitHub scraper.

---

## Setup Flow

**Setup steps from clone to first run:**

```mermaid
flowchart TD
    A["git clone repository"] --> B["Install dependencies\nuv sync OR pip install -e ."]
    B --> C["Create .env\ncp .env.example .env"]
    C --> D["Add API keys to .env"]
    D --> E["Create data/config.json\ncp data/config.example.json data/config.json"]
    E --> F["Edit config.json\n(sources, AI provider)"]
    F --> G["Run: uv run horizon\nOR: horizon --hours 24"]
    G --> H["Output written to\ndata/summaries/horizon-DATE-LANG.md"]
```

Sources: [pyproject.toml:7](), [data/config.example.json:1-197]()

---

## Step 1: Clone and Install

```bash
git clone https://github.com/Thysrael/Horizon
cd Horizon
```

### Installing with `uv` (recommended)

```bash
uv sync
```

### Installing with `pip`

```bash
pip install -e .
```

Both methods install the `horizon` console script entry point defined in [pyproject.toml:40-44](), which maps to `src.main:main`.

### Key Dependencies

The following third-party libraries are installed automatically. Understanding them helps with troubleshooting:

| Package | Version | Role |
|---|---|---|
| `httpx` | ≥0.27.0 | Async HTTP client used by all scrapers |
| `feedparser` | ≥6.0.11 | RSS/Atom feed parsing |
| `anthropic` | ≥0.39.0 | Anthropic (Claude) API client |
| `openai` | ≥1.54.0 | OpenAI and OpenAI-compatible APIs (DeepSeek, etc.) |
| `google-genai` | ≥0.3.0 | Google Gemini API client |
| `pydantic` | ≥2.9.0 | Data model validation |
| `rich` | ≥13.9.0 | Terminal progress output |
| `tenacity` | ≥9.0.0 | Retry/backoff decorators |
| `python-dotenv` | ≥1.0.0 | `.env` file loading |
| `ddgs` | ≥7.0.0 | DuckDuckGo search (used by enricher) |
| `beautifulsoup4` | ≥4.12.0 | HTML parsing (Telegram scraper) |
| `mcp` | ≥1.0.0 | Model Context Protocol support |
| `trafilatura` | ≥2.1.0 | Content extraction from web pages |

Sources: [pyproject.toml:8-25]()

For detailed installation instructions, including Docker-based setup and optional extras (like `twitter` or `openbb`), see [Installation](#2.1).

---

## Step 2: Create `.env`

Copy the example and fill in your keys:

```bash
cp .env.example .env
```

### API Key Reference

| Variable | Required | Notes |
|---|---|---|
| `ANTHROPIC_API_KEY` | One of the AI keys is required | For Claude models |
| `OPENAI_API_KEY` | One of the AI keys is required | For GPT models; also used for DeepSeek/Ollama via `base_url` |
| `GOOGLE_API_KEY` | One of the AI keys is required | For Gemini models |
| `GITHUB_TOKEN` | Optional but recommended | Increases rate limits from 60 to 5000 req/hour |
| `APIFY_TOKEN` | Optional | Used by `TwitterScraper` if using Apify mode |

You only need to provide the key for the AI provider you intend to use in `config.json`.

---

## Step 3: Create `data/config.json`

```bash
cp data/config.example.json data/config.json
```

Then edit `data/config.json` to match your AI provider and desired sources.

### Minimal Working Configuration

The configuration uses a profile-based system to drive AI behavior. A minimal configuration looks like this:

```json
{
  "ai": {
    "provider": "openai",
    "model": "gpt-4",
    "api_key_env": "OPENAI_API_KEY"
  },
  "processing": {
    "profiles_dir": "profiles",
    "default_profile": "tech-news"
  },
  "sources": {
    "hackernews": {
      "enabled": true,
      "fetch_top_stories": 20,
      "min_score": 100,
      "profile": "tech-news"
    }
  }
}
```

### Configuration File Structure

**How config.json maps to system components:**

```mermaid
flowchart LR
    configjson["data/config.json"]

    configjson --> ai_block["ai block\n→ AIConfig"]
    configjson --> sources_block["sources block\n→ SourcesConfig"]
    configjson --> proc_block["processing block\n→ ProcessingConfig"]
    configjson --> digest_block["digest block\n→ DigestConfig"]

    ai_block --> provider["provider\n(anthropic / openai / gemini)"]
    
    sources_block --> github["github\n→ List[GitHubSourceConfig]"]
    sources_block --> rss["rss\n→ List[RSSSourceConfig]"]
    sources_block --> twitter["twitter\n→ TwitterConfig"]

    proc_block --> profiles["profiles_dir\n(points to YAML/MD prompts)"]
    proc_block --> settings["profile_settings\n(thresholds & dedup)"]
```

Sources: [data/config.example.json:1-197](), [pyproject.toml:40-44]()

For details on the `horizon-wizard` interactive setup tool, see [Initial Configuration](#2.2).

---

## Step 4: Run Horizon

Once both files are in place, run:

```bash
# Using uv (recommended)
uv run horizon

# Or if installed via pip
horizon

# Limit the lookback window to the past 24 hours
horizon --hours 24
```

The `--hours` flag controls how far back each scraper looks for new content. The entry point is defined in [pyproject.toml:41]() and resolves to the `main` function in `src/main.py`.

### What Happens on a Successful Run

```mermaid
sequenceDiagram
    participant "CLI (src/main.py)" as CLI
    participant "HorizonOrchestrator" as ORCH
    participant "Scrapers" as SCRAPERS
    participant "ContentAnalyzer" as ANA
    participant "ContentEnricher" as ENR
    participant "DailySummarizer" as SUM
    participant "StorageManager" as STORE

    CLI->>ORCH: "run()"
    ORCH->>SCRAPERS: "fetch(since)"
    SCRAPERS-->>ORCH: "List[ContentItem]"
    ORCH->>ANA: "analyze_batch(items)"
    ANA-->>ORCH: "items with ai_score & profile"
    ORCH->>ENR: "enrich high-scoring items"
    ENR-->>ORCH: "enriched ContentItems (artifacts)"
    ORCH->>SUM: "generate_summary(items)"
    SUM-->>ORCH: "Markdown string"
    ORCH->>STORE: "save_daily_summary()"
    STORE-->>CLI: "horizon-DATE-LANG.md"
```

Sources: [pyproject.toml:41](), [data/config.example.json:1-11]()

---

## Troubleshooting

| Symptom | Likely Cause | Fix |
|---|---|---|
| `FileNotFoundError: data/config.json` | Config file not created | Run `cp data/config.example.json data/config.json` |
| `AuthenticationError` from AI provider | API key missing or wrong in `.env` | Verify key in `.env` matches the provider set in `config.json` |
| GitHub scraper returns 403 | Missing or expired `GITHUB_TOKEN` | Add a valid token to `.env` |
| `horizon: command not found` | Package not installed globally | Use `uv run horizon` or `pip install -e .` |

Sources: [data/config.example.json:1-5](), [pyproject.toml:40-44]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [docs/extractors.md](docs/extractors.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page details the technical steps to clone the repository, install dependencies, and verify the console script entry points. It also covers the Docker-based installation as a containerized alternative.

---

## Prerequisites

| Requirement | Minimum Version | Notes |
|---|---|---|
| Python | 3.11 | Enforced by `requires-python` in `pyproject.toml` [pyproject.toml:7]() |
| `uv` | latest | Recommended for fast dependency management [Dockerfile:8]() |
| `pip` | any recent | Alternative for standard editable installs |
| Git | any | Required for cloning the repository |

The project uses `hatchling` as the build backend [pyproject.toml:47-48]().

Sources: [pyproject.toml:7-48](), [Dockerfile:1-8]()

---

## Cloning the Repository

```bash
git clone https://github.com/thysrael/horizon.git
cd horizon
```

All subsequent commands assume the working directory is the repository root.

---

## Installing Dependencies

Horizon supports two primary installation paths. Both install the `horizon` console script and its associated tools.

### Option A — `uv` (Recommended)

```bash
# Sync dependencies and create .venv
uv sync

# Install optional financial data support
uv sync --extra openbb

# Install optional Twitter/X scraping support (Playwright)
uv sync --extra twitter

# Install optional content extraction support
uv sync --extra trafilatura
```

`uv sync` reads `pyproject.toml` and `uv.lock` to create a deterministic environment [uv.lock:1-14](). The `--frozen` flag can be used in CI/CD to ensure no updates to the lockfile occur [Dockerfile:30]().

### Option B — `pip`

```bash
pip install -e .
```

This performs an editable install. To include optional dependencies:
```bash
pip install -e ".[openbb,twitter,trafilatura]"
```

Sources: [pyproject.toml:1-39](), [uv.lock:1-14](), [Dockerfile:17-30]()

---

## Console Script Entry Points

The project defines several entry points in `pyproject.toml` [pyproject.toml:40-44](). These allow the application to be invoked as standalone shell commands.

**Installation Entry Point Mapping**

```mermaid
flowchart TD
    subgraph ShellCommands["Shell Commands"]
        HZ["\"horizon\""]
        HZW["\"horizon-wizard\""]
        HZM["\"horizon-mcp\""]
        HZWH["\"horizon-webhook\""]
    end

    subgraph CodeEntities["Code Entity Space"]
        MAIN["\"src.main:main\""]
        WIZ["\"src.setup.wizard:main\""]
        MCP["\"src.mcp.server:main\""]
        WCLI["\"src.services.webhook_cli:main\""]
    end

    HZ -->|invokes| MAIN
    HZW -->|invokes| WIZ
    HZM -->|invokes| MCP
    HZWH -->|invokes| WCLI

    MAIN --> ORCH["\"HorizonOrchestrator\""]
    WIZ --> PRESETS["\"load_presets()\""]
    MCP --> FAST["\"FastMCP server\""]
```

| Command | Target Function | Purpose |
|---|---|---|
| `horizon` | `src.main:main` | Main pipeline execution [pyproject.toml:41]() |
| `horizon-mcp` | `src.mcp.server:main` | Model Context Protocol server [pyproject.toml:42]() |
| `horizon-wizard` | `src.setup.wizard:main` | Interactive configuration setup [pyproject.toml:43]() |
| `horizon-webhook` | `src.services.webhook_cli:main` | Manual webhook notification testing [pyproject.toml:44]() |

Sources: [pyproject.toml:40-44]()

---

## Key Dependencies

The project relies on several specialized libraries to handle diverse data sources and AI providers.

**Dependency-to-Subsystem Mapping**

```mermaid
flowchart TD
    subgraph SCRAPERS["Scraper & Enrichment Layer"]
        httpx["\"httpx (Async HTTP)\""]
        feedparser["\"feedparser (RSS)\""]
        bs4["\"beautifulsoup4 (Telegram)\""]
        ddgs["\"ddgs (Web Search)\""]
        openbb["\"openbb (Financial Data)\""]
        trafilatura["\"trafilatura (Full-text)\""]
    end

    subgraph AI_SDK["AI Provider Clients"]
        anthropic["\"anthropic\""]
        openai["\"openai (OpenAI/DeepSeek/Ollama)\""]
        google["\"google-genai\""]
    end

    subgraph CORE["System Core"]
        pydantic["\"pydantic (Data Models)\""]
        rich["\"rich (CLI UI)\""]
        tenacity["\"tenacity (Retries)\""]
        mcp["\"mcp (Model Context Protocol)\""]
    end

    httpx -.-> SCRAPERS
    anthropic -.-> AI_SDK
    pydantic -.-> CORE
```

| Package | Used By | Role |
|---|---|---|
| `httpx` | All Scrapers | Handles asynchronous HTTP requests [pyproject.toml:9]() |
| `feedparser` | `RSSScraper` | Parses RSS and Atom feeds [pyproject.toml:10]() |
| `beautifulsoup4`| `TelegramScraper` | Extracts data from public Telegram HTML [pyproject.toml:20]() |
| `ddgs` | `ContentEnricher` | Performs DuckDuckGo searches for background info [pyproject.toml:19]() |
| `anthropic` | `AnthropicClient` | SDK for Claude models [pyproject.toml:11]() |
| `openai` | `OpenAIClient` | SDK for OpenAI, DeepSeek, and local Ollama [pyproject.toml:12]() |
| `google-genai` | `GeminiClient` | SDK for Google Gemini models [pyproject.toml:13]() |
| `pydantic` | `src/models.py` | Validates configuration and internal data models [pyproject.toml:14]() |
| `mcp` | `src/mcp/` | Implements Model Context Protocol server [pyproject.toml:22]() |
| `trafilatura` | `TrafilaturaExtractor` | Full-text article extraction (optional) [pyproject.toml:24]() |

Sources: [pyproject.toml:8-25](), [pyproject.toml:32-39]()

---

## Docker Installation

For containerized environments, Horizon provides a `Dockerfile` and `docker-compose.yml`.

### Dockerfile Implementation
The Docker image is based on `python:3.11-slim` [Dockerfile:2](). It uses a multi-stage build pattern to acquire the `uv` binary [Dockerfile:8]() and performs a frozen dependency sync to ensure environment consistency [Dockerfile:30](). Users can pass the `EXTRAS` build argument to include optional dependencies like `trafilatura` [Dockerfile:18-30]().

### Running with Docker Compose
The `docker-compose.yml` defines the `horizon` service with volume mounts for persistent data and configuration:

```yaml
services:
  horizon:
    build:
      context: .
      # args:
      #   EXTRAS: trafilatura
    volumes:
      - ./data:/app/data
      - ./.env:/app/.env:ro
    environment:
      - TZ=UTC
    command: ["--hours", "24"]
```

**Key Commands:**
* **One-time run:** `docker compose run --rm horizon` [docker-compose.yml:15]()
* **Build with extras:** `docker compose build --build-arg EXTRAS=trafilatura horizon` [docs/extractors.md:57]()

The container uses a non-privileged `horizon` user for runtime security [Dockerfile:33-41]().

Sources: [Dockerfile:1-45](), [docker-compose.yml:1-17](), [.dockerignore:1-46](), [docs/extractors.md:56-58]()

---

# Page: Initial Configuration

# Initial Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [data/config.example.json](data/config.example.json)
- [docs/configuration.md](docs/configuration.md)
- [src/ai/analyzer.py](src/ai/analyzer.py)
- [src/ai/client.py](src/ai/client.py)
- [tests/test_minimax_client.py](tests/test_minimax_client.py)

</details>



This page covers the two configuration files Horizon requires before running: `.env` (API keys) and `data/config.json` (sources, AI provider, and processing profiles). It also introduces the `horizon-wizard` tool for interactive setup.

---

## Overview: Two Files, Two Purposes

Horizon separates secrets from settings to ensure security and portability:

| File | Purpose | Tracked in Git? |
|---|---|---|
| `.env` | API keys, tokens, and endpoints | No — excluded via `.gitignore` |
| `data/config.json` | AI provider, sources, and profile settings | Yes — safe to commit |

The separation allows `config.json` to be committed to a public repository without exposing credentials. URLs or fields that need a secret can reference an environment variable using the `${VAR_NAME}` substitution syntax [data/config.example.json:100](), which the `StorageManager` expands during the `load_config()` process [docs/configuration.md:254-255]().

**Configuration file flow:**

```mermaid
flowchart LR
    subgraph "Filespace"
    ENV[".env"]
    EXAMPLE_ENV[".env.example"]
    CFG["data/config.json"]
    EXAMPLE_CFG["data/config.example.json"]
    end

    subgraph "Code Entity Space"
    SM["StorageManager.load_config()"]
    ORCH["HorizonOrchestrator"]
    SCRAPERS["BaseScraper Implementations"]
    AI["AI Subsystem\n(AIClient, ContentAnalyzer)"]
    end

    EXAMPLE_ENV -->|"copy and fill"| ENV
    EXAMPLE_CFG -->|"copy and edit"| CFG
    ENV -->|"os.environ"| SM
    CFG -->|"parsed & expanded by"| SM
    SM -->|"Config Pydantic Model"| ORCH
    ORCH --> SCRAPERS
    ORCH --> AI
```

Sources: [.env.example:1-25](), [data/config.example.json:1-254](), [docs/configuration.md:8-12]()

---

## Step 1: Create `.env`

Copy the provided example and fill in the relevant keys:

```bash
cp .env.example .env
```

The recognized variables include:

| Variable | Required? | Used By |
|---|---|---|
| `OPENAI_API_KEY` | Required if `provider` is `openai` | `OpenAIClient` [src/ai/client.py:32]() |
| `ANTHROPIC_API_KEY` | Required if `provider` is `anthropic` | `AnthropicClient` [src/ai/client.py:31]() |
| `GOOGLE_API_KEY` | Required if `provider` is `gemini` | `GeminiClient` [src/ai/client.py:35]() |
| `AZURE_OPENAI_API_KEY`| Required if `provider` is `azure` | `AsyncAzureOpenAI` [src/ai/client.py:33]() |
| `GITHUB_TOKEN` | Optional (Increases rate limits) | `GitHubScraper` [.env.example:20]() |
| `APIFY_TOKEN` | Required for Twitter (Apify mode) | `TwitterScraper` [.env.example:24]() |

> **Security Note:** `ai.api_key_env` in `config.json` must contain the **name** of the environment variable (e.g., `"OPENAI_API_KEY"`), not the literal key [src/ai/client.py:64-68]().

Sources: [.env.example:1-25](), [src/ai/client.py:21-40]()

---

## Step 2: Interactive Setup with `horizon-wizard`

The `horizon-wizard` tool automates the creation of `data/config.json`. It guides you through AI configuration, interest discovery, and source selection.

### Wizard Workflow
1.  **AI Configuration**: Selects provider (e.g., OpenAI, DeepSeek, Anthropic) and validates that the corresponding environment variable exists [docs/configuration.md:34-40]().
2.  **Interest Discovery**: Accepts free-form text to determine user preferences.
3.  **Source Matching**: Matches interests against a library of presets fetched from a remote API or local fallback, using a scoring algorithm to suggest relevant sources [docs/configuration.md:36]().
4.  **Generation**: Produces a validated configuration and saves it to the data directory [docs/configuration.md:44-45]().

Sources: [docs/configuration.md:34-47]()

---

## High-Level Configuration Blocks

The `config.json` is structured into functional blocks:

### The `ai` Block
Controls the LLM client behavior.
*   `provider`: The AI service (e.g., `openai`, `anthropic`, `gemini`, `azure`, `ali`, `deepseek`, `minimax`, `ollama`) [docs/configuration.md:125-134]().
*   `model`: The specific model ID [data/config.example.json:4]().
*   `analysis_concurrency`: Maximum parallel requests during the scoring phase [data/config.example.json:9]().
*   `throttle_sec`: Delay between requests to avoid rate limits [src/ai/analyzer.py:45-49]().

### The `processing` Block
Controls how items are evaluated and filtered.
*   `profiles_dir`: Path to the directory containing processing profiles (default: `profiles`) [docs/configuration.md:79]().
*   `default_profile`: The profile used if no specific match is found [docs/configuration.md:80]().
*   `profile_settings`: Per-profile overrides for `threshold` (minimum score to keep) and `topic_dedup` [docs/configuration.md:81-91]().

Sources: [docs/configuration.md:71-106](), [data/config.example.json:2-29](), [src/ai/analyzer.py:51-56]()

---

## Minimal Working Configuration

A minimal `data/config.json` using OpenAI and one RSS feed:

```json
{
  "ai": {
    "provider": "openai",
    "model": "gpt-4",
    "api_key_env": "OPENAI_API_KEY",
    "analysis_concurrency": 2
  },
  "processing": {
    "profiles_dir": "profiles",
    "default_profile": "tech-news",
    "profile_settings": {
      "tech-news": {
        "threshold": 6.0
      }
    }
  },
  "sources": {
    "rss": [
      {
        "name": "Simon Willison",
        "url": "https://simonwillison.net/atom/everything/",
        "enabled": true,
        "profile": "tech-news"
      }
    ]
  }
}
```

Sources: [data/config.example.json:1-105](), [docs/configuration.md:76-93]()

---

## Data Flow: Config to Runtime

The diagram below maps how configuration values are transformed into runtime code entities.

```mermaid
flowchart TD
    subgraph "Input Space"
    CFG_FILE["data/config.json"]
    ENV_FILE[".env"]
    end

    subgraph "Code Entity Space"
    SM["StorageManager\n(src/storage/manager.py)"]
    MODELS["Pydantic Models\n(src/models.py)"]
    AICLIENT["AIClient Factory\n(src/ai/client.py)"]
    ANALYZER["ContentAnalyzer\n(src/ai/analyzer.py)"]
    ORCH["HorizonOrchestrator\n(src/orchestrator.py)"]
    end

    CFG_FILE --> SM
    ENV_FILE -->|"os.getenv()"| SM
    SM -->|"validate & instantiate"| MODELS
    MODELS -->|"AIConfig"| AICLIENT
    MODELS -->|"ProcessingConfig"| ANALYZER
    MODELS -->|"SourcesConfig"| ORCH
    AICLIENT -->|"client instance"| ANALYZER
    ANALYZER -->|"analyze_batch()"| ORCH
```

Sources: [src/storage/manager.py:21-40](), [src/ai/client.py:15-18](), [src/ai/analyzer.py:26-35](), [docs/configuration.md:110-122]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/_cli.py](src/_cli.py)
- [src/main.py](src/main.py)
- [src/models.py](src/models.py)
- [src/orchestrator.py](src/orchestrator.py)
- [tests/test_mcp_server.py](tests/test_mcp_server.py)

</details>



This page provides a technical overview of how all major subsystems in Horizon fit together: the CLI entry point, the central orchestrator, the scraper layer, the processing profiles system, the three-stage AI pipeline, storage, notification services, the MCP server, and the Jekyll output site. It focuses on component responsibilities and data flow at a structural level.

For a step-by-step description of what happens during each pipeline stage, see the [Content Pipeline](#4) page. For deep dives into individual components, see [Source Scrapers](#5), [AI Processing Pipeline](#6), and [Storage](#8).

---

## Top-Level Component Overview

Horizon is structured as a linear pipeline driven by a single orchestrator class. All configuration is loaded at startup via a file-based storage manager; no database is used. The diagram below maps system-level concepts to their concrete code locations.

**Diagram: Component Map**

```mermaid
flowchart TD
    CLI["src/main.py\nmain()"]
    ENV[".env\nAPI keys loaded via dotenv"]
    CFG["data/config.json\nParsed into Config (src/models.py)"]

    STORAGE["src/storage/manager.py\nStorageManager"]
    ORCH["src/orchestrator.py\nHorizonOrchestrator"]
    PROFILES["src/processing/registry.py\nProfileRegistry"]

    subgraph SCRAPERS["src/scrapers/"]
        GH["github.py\nGitHubScraper"]
        HN["hackernews.py\nHackerNewsScraper"]
        RSS["rss.py\nRSSScraper"]
        RD["reddit.py\nRedditScraper"]
        TG["telegram.py\nTelegramScraper"]
        TW["twitter.py\nTwitterScraper"]
        OBB["openbb.py\nOpenBBScraper"]
        GNEWS["google_news.py\nGoogleNewsScraper"]
    end

    subgraph AI["src/ai/"]
        CLIENT["client.py\ncreate_ai_client() → AIClient"]
        ANA["analyzer.py\nContentAnalyzer"]
        ENR["enricher.py\nContentEnricher"]
        SUM["summarizer.py\nDailySummarizer"]
    end

    subgraph NOTIFY["Services"]
        WEB["src/services/webhook.py\nWebhookNotifier"]
        EML["src/services/email.py\nEmailManager"]
    end

    subgraph OUTPUT["Output"]
        SUMMARIES["data/summaries/\nhorizon-YYYY-MM-DD-{lang}.md"]
        JEKYLL["docs/_posts/\n{date}-summary-{lang}.md"]
    end

    CLI --> STORAGE
    CLI --> ORCH
    ENV --> CLI
    CFG --> STORAGE
    STORAGE --> ORCH

    ORCH --> PROFILES
    ORCH --> SCRAPERS
    SCRAPERS -->|"List[ContentItem]"| ORCH

    ORCH --> ANA
    ANA --> ENR
    ENR --> SUM
    SUM -->|"Markdown str"| ORCH

    ORCH --> NOTIFY
    ORCH --> STORAGE
    STORAGE --> SUMMARIES
    ORCH --> JEKYLL
```

Sources: [src/main.py:38-113](), [src/orchestrator.py:168-210](), [src/models.py:103-120]()

---

## Subsystem Responsibilities

The following table maps each major component to its source file, primary class or function, and its role in the system.

| Subsystem | File | Primary Symbol | Responsibility |
|---|---|---|---|
| CLI Entry Point | `src/main.py` | `main()` | Parse `--hours`, load `.env`, bootstrap `StorageManager`, create and run `HorizonOrchestrator`. [src/main.py:38-105]() |
| Configuration | `src/models.py` | `Config`, `AIConfig`, `SourcesConfig` | Pydantic models representing the parsed `data/config.json`. [src/models.py:187-226]() |
| Orchestrator | `src/orchestrator.py` | `HorizonOrchestrator` | Sequence all pipeline stages; own the `run()` method. [src/orchestrator.py:168-189]() |
| Processing Profiles | `src/processing/` | `ProfileRegistry` | Load profile-specific prompts (analysis, enrichment) and scoring rubrics. [src/orchestrator.py:191-198]() |
| Storage | `src/storage/manager.py` | `StorageManager` | Load `config.json` with env expansion, write summaries, manage email subscribers. [src/storage/manager.py:53-151]() |
| Notification | `src/services/` | `WebhookNotifier`, `EmailManager` | Deliver summaries to chat platforms (Slack/Discord/Lark) and SMTP/IMAP subscribers. [src/orchestrator.py:16-17]() |
| AI Client | `src/ai/client.py` | `AIClient`, `create_ai_client()` | Provider abstraction over Anthropic, OpenAI, Azure, Gemini, etc. [src/ai/client.py:29-29]() |
| Content Analyzer | `src/ai/analyzer.py` | `ContentAnalyzer` | Assign `score`, `reason`, `summary`, `tags` to each `ContentItem` based on profile. [src/orchestrator.py:30-30]() |
| Content Enricher | `src/ai/enricher.py` | `ContentEnricher` | Multi-step pass: Tool planning → Web search → Bilingual artifact generation. [src/orchestrator.py:32-32]() |
| Daily Summarizer | `src/ai/summarizer.py` | `DailySummarizer` | Produce final Markdown output for each configured language. [src/orchestrator.py:31-31]() |
| MCP Server | `src/mcp/` | `FastMCP` | Expose the pipeline as Model Context Protocol tools for AI agents. [src/mcp/server.py:1-150]() |

Sources: [src/main.py:38-113](), [src/orchestrator.py:168-210](), [src/storage/manager.py:53-151]()

---

## Data Flow: `ContentItem` Through the Pipeline

Every piece of fetched content is represented as a `ContentItem` ([src/models.py:103-120]()). The object is created by a scraper, classified into a profile, mutated by AI stages, and finally consumed by the summarizer.

**Diagram: ContentItem State Transitions**

```mermaid
stateDiagram-v2
    [*] --> "Scraped": "Scraper.fetch(since)"
    "Scraped": "ContentItem\nid, source_type, title, url\ncontent, author, published_at\nmetadata\nprocessing=None"

    "Scraped" --> "Classified": "ContentClassifier.resolve()"
    "Classified": "ContentItem\n+ processing.classification\n(profile, method)"

    "Classified" --> "Analyzed": "ContentAnalyzer.analyze_batch()"
    "Analyzed": "ContentItem\n+ processing.analysis\n(score, reason, summary, tags)"

    "Analyzed" --> "Filtered": "score >= threshold"
    "Filtered": "ContentItem\n(subset, sorted by score desc)"

    "Filtered" --> "Enriched": "ContentEnricher.enrich_batch()"
    "Enriched": "ContentItem\n+ processing.artifacts\n(localized blocks & sources)"

    "Enriched" --> "Summarized": "DailySummarizer.generate_summary()"
    "Summarized": "Markdown string\nwritten to disk & sent to webhooks"
```

Sources: [src/models.py:95-120](), [src/orchestrator.py:168-210]()

---

## Orchestrator: Central Coordinator

`HorizonOrchestrator` ([src/orchestrator.py:168-210]()) owns the entire execution sequence. It is constructed with a `Config`, `StorageManager`, and a `ProfileRegistry`.

**Diagram: HorizonOrchestrator.run() Sequence**

```mermaid
sequenceDiagram
    participant CLI as "main() in src/main.py"
    participant ORCH as "HorizonOrchestrator.run()"
    participant SCRAPERS as "All Scrapers (asyncio.gather)"
    participant ANA as "ContentAnalyzer"
    participant ENR as "ContentEnricher"
    participant SUM as "DailySummarizer"
    participant NOTIFY as "Webhook/Email Services"

    CLI->>ORCH: "run(force_hours=N)"
    ORCH->>ORCH: "check_subscriptions()"
    ORCH->>SCRAPERS: "fetch_all_sources(since)"
    SCRAPERS-->>ORCH: "List[ContentItem]"
    ORCH->>ORCH: "merge_cross_source_duplicates()"
    ORCH->>ORCH: "classify_items(merged_items)"
    ORCH->>ANA: "_analyze_content(classified_items)"
    ANA-->>ORCH: "items with ProcessingResult.analysis"
    ORCH->>ORCH: "merge_topic_duplicates()"
    ORCH->>ENR: "_enrich_important_items()"
    ENR-->>ORCH: "items with ProcessingResult.artifacts"
    loop "for lang in config.ai.languages"
        ORCH->>SUM: "generate_summary(items, lang)"
        SUM-->>ORCH: "Markdown string"
        ORCH->>NOTIFY: "send_daily_summary() / notify()"
    end
```

Sources: [src/orchestrator.py:168-210](), [src/main.py:103-105]()

---

## Storage and Configuration Startup

The `StorageManager` handles the critical task of environment variable expansion during configuration loading.

1. **Env Expansion**: Before Pydantic validation, `load_config` triggers environment variable expansion to resolve `${VAR_NAME}` patterns. [src/storage/manager.py:63-90]()
2. **Validation**: The expanded dictionary is validated against the `Config` model in `src/models.py`. [src/storage/manager.py:84-90]()
3. **Persistence**: `StorageManager` handles writing the final Markdown to `data/summaries/` using `save_daily_summary` and managing the `subscribers.json` list. [src/storage/manager.py:111-151]()

Sources: [src/storage/manager.py:53-151](), [src/main.py:59-99]()

---

## Notification and Output Site

Horizon supports multi-channel delivery:

*   **Jekyll Integration**: The orchestrator is designed to facilitate publishing to a Jekyll site (typically in `docs/`). Summaries are generated with metadata suitable for static site generation. [src/orchestrator.py:31-31]()
*   **Webhook Notifier**: `WebhookNotifier` supports platform-specific formatting (e.g., Lark Card 2.0, Slack, Discord) and uses the `url_env` pattern for secure configuration. [src/orchestrator.py:17-17]()
*   **Email Manager**: `EmailManager` handles IMAP-based subscription polling and SMTP-based delivery of the daily summary to the `subscribers.json` list. [src/orchestrator.py:16-16]()

Sources: [src/orchestrator.py:16-17](), [src/storage/manager.py:129-151]()

---

# Page: Content Pipeline

# Content Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/models.py](src/models.py)
- [src/orchestrator.py](src/orchestrator.py)

</details>



This page describes the end-to-end pipeline that runs each time `horizon` is invoked: how raw content items are fetched, filtered, analyzed, and turned into Markdown summaries. The central coordinator is `HorizonOrchestrator` in [src/orchestrator.py:168]().

For details on the orchestrator's constructor, progress reporting, and storage interaction, see [Orchestrator](#4.1). For the AI processing stages (scoring, enrichment, summarization) specifically, see [AI Processing Pipeline](#6). For the data structures flowing between stages, see [Data Models](#4.2).

---

## Pipeline Overview

Every run of `horizon` passes all content through the same sequential stages. The orchestrator's `run()` method in [src/orchestrator.py:465-748]() directly sequences each stage, passing the output of one as the input to the next.

**Pipeline Stage Diagram**

```mermaid
flowchart LR
    A["Stage 1\nTime Window"] --> B["Stage 2\nFetch"]
    B --> C["Stage 3\nCross-Source\nDedup"]
    C --> D["Stage 4\nClassification"]
    D --> E["Stage 5\nAI Scoring"]
    E --> F["Stage 6\nThreshold\nFilter"]
    F --> G["Stage 7\nTopic Dedup"]
    G --> H["Stage 8\nEnrichment"]
    H --> I["Stage 9\nSummary +\nPersist"]
```

Sources: [src/orchestrator.py:465-748]()

---

## Stage 1: Time Window Determination

The orchestrator calls `_determine_time_window()` [src/orchestrator.py:843-855]() to compute the `since` timestamp. This is a `datetime` value representing the earliest acceptable publication time for any fetched item.

| Parameter | Source | Default |
|---|---|---|
| `force_hours` | CLI argument (`--hours N`) | `None` |
| `time_window_hours` | `FilteringConfig.time_window_hours` in `config.json` | `24` |

If `force_hours` is provided, it overrides the config value. All subsequent scraper calls receive this `since` value and skip items published before it [src/orchestrator.py:846-852]().

Sources: [src/orchestrator.py:843-855](), [src/models.py:466-470]()

---

## Stage 2: Fetch

`fetch_all_sources(since)` [src/orchestrator.py:857-945]() instantiates all enabled scrapers and runs them concurrently using `asyncio.gather`. A single shared `httpx.AsyncClient` (timeout 30 seconds) is passed to every scraper.

**Scraper instantiation and concurrent dispatch**

```mermaid
flowchart TD
    ORC["HorizonOrchestrator\n.fetch_all_sources()"]
    CL["httpx.AsyncClient\ntimeout=30.0"]
    
    ORC --> CL
    ORC --> T1["_fetch_with_progress\n('GitHub', GitHubScraper)"]
    ORC --> T2["_fetch_with_progress\n('Hacker News', HackerNewsScraper)"]
    ORC --> T3["_fetch_with_progress\n('RSS Feeds', RSSScraper)"]
    ORC --> T4["_fetch_with_progress\n('Reddit', RedditScraper)"]
    ORC --> T5["_fetch_with_progress\n('Twitter', TwitterScraper)"]

    AG["asyncio.gather(*tasks)"]
    T1 & T2 & T3 & T4 & T5 --> AG
    AG -->|"List[ContentItem]"| RES["Flattened result list"]
```

Each scraper is only instantiated if its source is enabled in `SourcesConfig` [src/orchestrator.py:875-927](). A scraper that raises an exception is caught by `asyncio.gather(return_exceptions=True)` and reported; the remaining results are still used [src/orchestrator.py:935-944]().

The helper `_fetch_with_progress` [src/orchestrator.py:947-975]() wraps each scraper call and prints a per-sub-source item count breakdown using `rich.console`.

Sources: [src/orchestrator.py:857-975](), [src/models.py:348-433]()

---

## Stage 3: Cross-Source Deduplication

`merge_cross_source_duplicates(items)` [src/orchestrator.py:53-79]() groups all fetched `ContentItem` [src/models.py:103]() objects by a normalized form of their URL, then merges groups with more than one member.

**URL normalization** via `_deduplication_url_key` [src/orchestrator.py:53-79]() strips `www.` prefixes, trailing slashes, and tracking parameters (like `utm_` or `fbclid`) to produce a stable identity key.

**Merge rules:**

| Aspect | Behavior |
|---|---|
| Primary item | The item with the longest `content` string in the group [src/orchestrator.py:1016]() |
| Metadata | Fields from secondary items are merged into primary metadata [src/orchestrator.py:1026]() |
| Content | Secondary item content is appended to primary content with a `--- From {source_type} ---` separator [src/orchestrator.py:1029-1031]() |
| `merged_sources` | A list of all contributing `source_type` values is added to `primary.metadata` [src/orchestrator.py:1034]() |

Sources: [src/orchestrator.py:53-79](), [src/orchestrator.py:986-1038]()

---

## Stage 4: Classification

`_classify_content(items)` [src/orchestrator.py:1134-1148]() assigns a processing profile to each item. It uses the `ContentClassifier` to resolve profiles based on:
1. **Source Overrides**: If a source config defines a `profile` field [src/models.py:225]().
2. **AI Match**: If no override exists, an AI model selects the best matching profile from the `ProfileRegistry` [src/processing/__init__.py:126]().

Sources: [src/orchestrator.py:1134-1148](), [src/ai/classifier.py:15]()

---

## Stage 5: AI Scoring

`_analyze_content(items)` [src/orchestrator.py:1150-1164]() calls `ContentAnalyzer.analyze_batch(items)`. The analyzer uses the profile-specific `analysis.md` prompt to write back a `ContentAnalysis` object [src/models.py:58]() to the item's `processing` field:

- `score` — float 0–10
- `reason` — brief explanation
- `summary` — short summary
- `tags` — list of topic tags

For details on prompt templates and batch mechanics, see [Content Analyzer and Classifier](#6.1).

Sources: [src/orchestrator.py:1150-1164](), [src/models.py:95-101]()

---

## Stage 6: Threshold Filtering

After scoring, the orchestrator applies a filter in the `run()` method [src/orchestrator.py:549-565](). It checks the `threshold` defined in `profile_settings` for the item's assigned profile.

```python
settings = self.config.processing.profile_settings.get(profile_id)
threshold = settings.threshold if settings else 7.0
if item.processing.analysis.score >= threshold:
    important_items.append(item)
```

Items are then sorted descending by `score` [src/orchestrator.py:575]().

Sources: [src/orchestrator.py:549-575](), [src/models.py:521-525]()

---

## Stage 7: Topic Deduplication

`merge_topic_duplicates(items)` [src/orchestrator.py:1079-1114]() removes semantically redundant items. It iterates over the score-sorted list and compares each candidate against already-accepted items.

**Duplicate detection criteria:**
- **Jaccard similarity** of title tokens ≥ `topic_dedup` threshold (default 0.33) [src/orchestrator.py:1099]().
- **Tag overlap**: ≥ 2 shared `tags` AND title Jaccard ≥ 0.15 [src/orchestrator.py:1102-1104]().

When a duplicate is detected, `_merge_item_content` [src/orchestrator.py:1069-1077]() appends the lower-scored item's content into the higher-scored item to preserve context.

Sources: [src/orchestrator.py:1039-1114]()

---

## Stage 8: Enrichment

`_enrich_important_items(items)` [src/orchestrator.py:1116-1132]() runs a deep analysis pass on items that survived filtering.

This stage creates a `ContentEnricher` [src/ai/enricher.py:116]() and calls `enrich_batch(items)`. Per item, enrichment performs:
1. **Tool Planning**: AI identifies what information is missing.
2. **Execution**: `WebSearchTool` fetches context from DuckDuckGo [src/ai/enricher.py:37]().
3. **Generation**: AI generates localized `ContentArtifact` blocks (e.g., "Background", "Technical Analysis") [src/models.py:86]().

For full details, see [Content Enricher](#6.2).

Sources: [src/orchestrator.py:1116-1132](), [src/ai/enricher.py:116-248]()

---

## Stage 9: Summary Generation and Persistence

For each language in `config.ai.languages`, the orchestrator:

1. Calls `DailySummarizer.generate_summary()` [src/orchestrator.py:614](), returning a Markdown string.
2. Calls `StorageManager.save_daily_summary()` to write to `data/summaries/` [src/orchestrator.py:618]().
3. Writes to `docs/_posts/{date}-summary-{lang}.md` with Jekyll front matter [src/orchestrator.py:625-650]().

**Output flow per language**

```mermaid
flowchart LR
    SUM["DailySummarizer\n.generate_summary()"]
    SUMMD["Markdown string"]
    SM["StorageManager\n.save_daily_summary()"]
    DS["data/summaries/\nhorizon-DATE-LANG.md"]
    JEKYLL["docs/_posts/\nDATE-summary-LANG.md"]
    FM["Jekyll front matter\n(layout, title, date, lang)"]

    SUM --> SUMMD
    SUMMD --> SM --> DS
    SUMMD --> FM --> JEKYLL
```

Sources: [src/orchestrator.py:611-650](), [src/storage/manager.py:84-106]()

---

# Page: Orchestrator

# Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/orchestrator.py](src/orchestrator.py)

</details>



This page documents `HorizonOrchestrator` in [src/orchestrator.py](), the central coordinator that sequences every stage of the Horizon pipeline. It covers construction, the `run()` method, each private stage method, progress reporting via `rich.console`, error handling, and how output is persisted.

---

## Role in the System

`HorizonOrchestrator` owns the top-level `run()` method and is the single point that connects all subsystems together. It is instantiated in `src/main.py` after configuration is loaded, and the entire pipeline executes inside one `asyncio.run()` call.

**Constructor signature** ([src/orchestrator.py:173-179]()):

```python
HorizonOrchestrator(
    config: Config,
    storage: StorageManager,
    console: Optional[Console] = None,
    profiles: Optional[ProfileRegistry] = None,
)
```

| Parameter | Type | Purpose |
|-----------|------|---------|
| `config` | `Config` | Full application configuration (AI, sources, processing) |
| `storage` | `StorageManager` | Used to save summaries and manage subscribers |
| `console` | `Console` | Shared Rich Console instance for progress reporting |
| `profiles` | `ProfileRegistry` | Registry for processing profiles (loaded from `config.processing.profiles_dir`) |

On construction, it also initializes `EmailManager` and `WebhookNotifier` if their respective blocks are enabled in the configuration [src/orchestrator.py:221-224](). It validates that all profiles referenced in the config exist and that source references within profiles are valid [src/orchestrator.py:194-198]().

Sources: [src/orchestrator.py:173-228](), [src/main.py:101-103]()

---

## Pipeline Overview

The `run()` method ([src/orchestrator.py:230-410]()) executes sequential stages. Each stage is either a direct method call or an `await` on a private async helper.

**Diagram: `run()` Stages and Their Corresponding Methods**

```mermaid
flowchart TD
    A["run(force_hours)"]
    B["_determine_time_window(force_hours)\n→ since: datetime"]
    C["fetch_all_sources(since)\n→ FetchReport"]
    D["merge_cross_source_duplicates(items)\n→ merged_items: List[ContentItem]"]
    E["_analyze_content(merged_items)\n→ analyzed_items: List[ContentItem]"]
    F["_filter_and_dedup(analyzed_items)\n(Score/Topic/Digest Filtering)"]
    G["_expand_twitter_discussion(items)\n(Twitter re-analysis)"]
    H["_enrich_important_items(items)\n(modifies in-place)"]
    I["DailySummarizer.generate_summary(...)\n→ summary: str"]
    J["storage.save_daily_summary(...)\n→ summary_path: Path"]
    K["Webhook/Email Delivery\n(Post-processing)"]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K
```

Sources: [src/orchestrator.py:230-410]()

---

## Stage 1: Time Window Determination

**Method:** `_determine_time_window(force_hours)` ([src/orchestrator.py:644-655]())

If `force_hours` is provided (from the `--hours` CLI flag), the `since` timestamp is computed as `now - force_hours`. Otherwise, `config.processing.time_window_hours` is used [src/orchestrator.py:651-653](). The result is a timezone-aware UTC `datetime` passed to all scrapers.

Sources: [src/orchestrator.py:644-655](), [src/main.py:53-54]()

---

## Stage 2: Fetching and Diagnostics

**Method:** `fetch_all_sources(since)` ([src/orchestrator.py:657-732]())

All enabled scrapers are instantiated and run concurrently via `asyncio.gather(*tasks, return_exceptions=True)` [src/orchestrator.py:711](). The orchestrator uses `SourceFetchOutcome` and `FetchReport` to track success/failure per source.

**Diagram: Scraper Instantiation and Concurrency**

```mermaid
flowchart LR
    FAS["fetch_all_sources(since)"]

    subgraph CLIENT["httpx.AsyncClient (shared)"]
        GH["GitHubScraper"]
        HN["HackerNewsScraper"]
        RSS["RSSScraper"]
        RD["RedditScraper"]
        TG["TelegramScraper"]
        TW["TwitterScraper"]
        TWP["TwitterPlaywrightScraper"]
        OBB["OpenBBScraper"]
        OSS["OSSInsightScraper"]
        GD["GDELTScraper"]
        GN["GoogleNewsScraper"]
    end

    FAS --> GH & HN & RSS & RD & TG & TW & TWP & OBB & OSS & GD & GN
    GH & HN & RSS & RD & TG & TW & TWP & OBB & OSS & GD & GN -->|"asyncio.gather"| FR["FetchReport"]
```

Each scraper is wrapped in `_fetch_with_progress()` ([src/orchestrator.py:734-762]()), which reports status to the console. If a source fails, the error is captured in a `SourceFetchOutcome` [src/orchestrator.py:756-760]().

Sources: [src/orchestrator.py:105-166](), [src/orchestrator.py:657-762]()

---

## Stage 3: Cross-Source Deduplication

**Method:** `merge_cross_source_duplicates(items)` ([src/orchestrator.py:780-834]())

Items pointing to the same URL (from different scrapers) are merged. The identity key is generated by `_deduplication_url_key` [src/orchestrator.py:53-79](), which normalizes the scheme, host, and path, and strips common tracking parameters like `utm_*`, `fbclid`, and `gclid` [src/orchestrator.py:37-50]().

Within each group:
- The item with the **longest `content`** is chosen as the primary [src/orchestrator.py:811-814]().
- Metadata is merged, and source types are tracked in `merged_sources` [src/orchestrator.py:821-832]().

Sources: [src/orchestrator.py:37-79](), [src/orchestrator.py:780-834]()

---

## Stage 4: AI Analysis and Classification

**Method:** `_analyze_content(items)` ([src/orchestrator.py:954-972]())

The orchestrator creates a `ContentAnalyzer` and `ContentClassifier` [src/orchestrator.py:959-960]().
1. **Classification:** Items are assigned to processing profiles based on source overrides or AI matching.
2. **Analysis:** The `ContentAnalyzer` scores items and generates summaries based on the assigned profile's rubric [src/orchestrator.py:968]().

Sources: [src/orchestrator.py:954-972]()

---

## Stage 5: Filtering Pipeline

**Method:** `_filter_and_dedup(items)` ([src/orchestrator.py:836-952]())

This stage applies three sequential filters:
1. **Score Threshold:** Items falling below their profile's `threshold` are removed [src/orchestrator.py:843-847]().
2. **Topic Deduplication:** `merge_topic_duplicates` ([src/orchestrator.py:885-924]()) uses title token overlap to group items covering the same event, keeping only the highest-scoring one.
3. **Balanced Digest:** If `config.digest` is configured, it limits the number of items per category or profile to prevent one source from dominating the output [src/orchestrator.py:926-950]().

Sources: [src/orchestrator.py:836-952]()

---

## Stage 6: Twitter Expansion and Enrichment

### Twitter Second-Stage Re-analysis
**Method:** `_expand_twitter_discussion(items)` ([src/orchestrator.py:926-952]())

For Twitter items, the orchestrator attempts to fetch the full thread or replies via `scraper.fetch_reply_text(item.url)` [src/orchestrator.py:941](). If new content is found, the item is re-analyzed by the AI to incorporate the discussion context [src/orchestrator.py:946-950]().

### Content Enrichment
**Method:** `_enrich_important_items(items)` ([src/orchestrator.py:974-990]())

Uses `ContentEnricher` to execute tool-augmented generation (e.g., web searches) for high-scoring items, populating the `processing.artifacts` field with deep background information [src/orchestrator.py:984]().

Sources: [src/orchestrator.py:926-990]()

---

## Stage 7 & 8: Summary Generation and Delivery

The orchestrator generates summaries for each configured language [src/orchestrator.py:363-408]().

1. **Markdown Generation:** `DailySummarizer.generate_summary` creates the final report [src/orchestrator.py:365]().
2. **Storage:** The summary is saved to the local data directory and the Jekyll `_posts` directory [src/orchestrator.py:368-380]().
3. **Notification:** If successful, `WebhookNotifier` and `EmailManager` deliver the summary to subscribers [src/orchestrator.py:397-408]().

**Diagram: HorizonOrchestrator Class Relationships**

```mermaid
classDiagram
    class HorizonOrchestrator {
        +config: Config
        +storage: StorageManager
        +profiles: ProfileRegistry
        +run(force_hours)
        -fetch_all_sources(since)
        -_analyze_content(items)
        -_filter_and_dedup(items)
        -_enrich_important_items(items)
    }

    class ContentAnalyzer {
        +analyze_batch(items)
    }

    class ContentEnricher {
        +enrich_batch(items)
    }

    class DailySummarizer {
        +generate_summary(items, date, total, lang)
    }

    HorizonOrchestrator --> ContentAnalyzer : "AI Analysis"
    HorizonOrchestrator --> ContentEnricher : "AI Enrichment"
    HorizonOrchestrator --> DailySummarizer : "Markdown Generation"
    HorizonOrchestrator --> StorageManager : "Persistence"
    HorizonOrchestrator --> WebhookNotifier : "Delivery"
```

Sources: [src/orchestrator.py:168-410](), [src/storage/manager.py:102-120]()

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/models.py](src/models.py)
- [src/scrapers/gdelt.py](src/scrapers/gdelt.py)
- [src/scrapers/google_news.py](src/scrapers/google_news.py)
- [tests/test_gdelt.py](tests/test_gdelt.py)
- [tests/test_google_news.py](tests/test_google_news.py)

</details>



This page documents all Pydantic models defined in [src/models.py:1-262](). These models are the shared data contract used across every subsystem: scrapers produce `ContentItem` objects, the AI pipeline annotates them via `ProcessingResult`, and the summarizer reads from them. Configuration models are parsed from `data/config.json` at startup by `StorageManager`.

For how these models flow through the pipeline stages, see [4 - Content Pipeline](). For the configuration file format that maps onto these models field-by-field, see [7 - Configuration Reference](). For how `StorageManager` deserializes `config.json` into `Config`, see [8 - Storage]().

---

## Model Hierarchy

The following diagram shows how all models in `src/models.py` relate to each other, including the expanded source configurations and the unified `ProcessingResult` container.

**Figure: Model Class Relationships**

```mermaid
classDiagram
    class Config {
        +str version
        +AIConfig ai
        +SourcesConfig sources
        +ProcessingConfig processing
        +Optional~WebhookConfig~ webhook
        +Optional~EmailConfig~ email
    }

    class AIConfig {
        +AIProvider provider
        +Optional~str~ provider_chain
        +str model
        +Optional~str~ base_url
        +str api_key_env
        +float temperature
        +int max_tokens
        +int analysis_concurrency
        +int enrichment_concurrency
        +List~str~ languages
    }

    class SourcesConfig {
        +List~GitHubSourceConfig~ github
        +HackerNewsConfig hackernews
        +List~RSSSourceConfig~ rss
        +RedditConfig reddit
        +TelegramConfig telegram
        +Optional~TwitterConfig~ twitter
        +Optional~GDELTConfig~ gdelt
        +Optional~GoogleNewsConfig~ google_news
    }

    class ContentItem {
        +str id
        +SourceType source_type
        +str title
        +HttpUrl url
        +Optional~str~ content
        +datetime published_at
        +Dict~str,Any~ metadata
        +ProfileRoute profile
        +Optional~ProcessingResult~ processing
    }

    class ProcessingResult {
        +ClassificationResult classification
        +Optional~ContentAnalysis~ analysis
        +Dict~str,ContentArtifact~ artifacts
    }

    class SourceType {
        <<enumeration>>
        GITHUB
        HACKERNEWS
        RSS
        REDDIT
        TELEGRAM
        TWITTER
        GDELT
        GOOGLE_NEWS
    }

    Config --> AIConfig
    Config --> SourcesConfig
    Config --> ProcessingConfig
    AIConfig --> AIProvider
    SourcesConfig --> GitHubSourceConfig
    SourcesConfig --> TwitterConfig
    SourcesConfig --> GDELTConfig
    SourcesConfig --> GoogleNewsConfig
    ContentItem --> SourceType
    ContentItem --> ProcessingResult
    ProcessingResult --> ClassificationResult
    ProcessingResult --> ContentAnalysis
```

Sources: [src/models.py:10-23](), [src/models.py:95-120](), [src/models.py:187-215]()

---

## ContentItem

`ContentItem` is the central data model in Horizon. Every scraper produces a `List[ContentItem]`, and each subsequent pipeline stage reads from or writes to these objects. It is defined at [src/models.py:103-120]().

### Core Fields

| Field | Type | Description |
|---|---|---|
| `id` | `str` | Unique identifier. Format: `{source}:{subtype}:{native_id}` |
| `source_type` | `SourceType` | Enum identifying which scraper produced this item |
| `title` | `str` | Article or post title |
| `url` | `HttpUrl` | Canonical URL of the content |
| `content` | `Optional[str]` | Full body text, comments, or description |
| `published_at` | `datetime` | Publication timestamp, used for since-filtering |
| `metadata` | `Dict[str, Any]` | Source-specific extra data (e.g., upvotes, domain, query) |
| `profile` | `ProfileRoute` | Pre-assigned or AI-assigned processing profile name(s) |
| `processing` | `ProcessingResult` | Container for all AI-generated data |

### ProcessingResult and AI Fields

AI data is no longer stored directly on the `ContentItem` root. Instead, it is encapsulated in the `ProcessingResult` [src/models.py:95-101]():

*   **`classification`**: A `ClassificationResult` [src/models.py:49-56]() containing the resolved `profile`, the `method` used (AI match or source override), and a `confidence` score.
*   **`analysis`**: A `ContentAnalysis` [src/models.py:58-65]() containing the 0–10 `score`, the `reason` for the score, a short `summary`, and a list of `tags`.
*   **`artifacts`**: A dictionary mapping language codes (e.g., "en", "zh") to `ContentArtifact` [src/models.py:86-93](). Each artifact contains a list of `ContentBlock` objects (the enriched content sections) and `ArtifactSource` citations.

### The `id` Format

The `id` field follows the convention `{source}:{subtype}:{native_id}` [src/models.py:108]().

| Source | Example ID |
|---|---|
| GitHub user events | `github:event:28391029301` |
| RSS | `rss:article:670e28...` (hashed URL) |
| GDELT | `gdelt:article:20260628T120000Z::https://...` |
| Google News | `google_news:article:8f2a1b...` (hashed entry ID) |

### The `metadata` Dictionary

The `metadata` field is an untyped `Dict[str, Any]` [src/models.py:116](). Each scraper writes its own keys into it:
*   **GDELT**: Stores `domain`, `sourcecountry`, and `language` [src/scrapers/gdelt.py:146-152]().
*   **Google News**: Stores `gn_query` and `source_name` [src/scrapers/google_news.py:154-158]().
*   **RSS**: Stores `feed_name` and `categories`.

Sources: [src/models.py:49-120](), [src/scrapers/gdelt.py:146-165](), [src/scrapers/google_news.py:154-170]()

---

## Enumerations

### SourceType
Defined at [src/models.py:10-23](). Includes new types for `GDELT` and `GOOGLE_NEWS`.

### AIProvider
Defined at [src/models.py:121-133](). Used in `AIConfig.provider`. The `create_ai_client` factory in `src/ai/client.py` switches on this value. It supports standard providers like `ANTHROPIC` and `OPENAI`, as well as regional or local providers like `DOUBAO`, `DEEPSEEK`, and `OLLAMA`.

Sources: [src/models.py:10-23](), [src/models.py:121-133]()

---

## Configuration Models

### AIConfig
[src/models.py:187-215]() — Controls AI client behavior.
*   **`provider_chain`**: A string (e.g., `"anthropic,openai"`) allowing for automatic failover between providers [src/models.py:191]().
*   **`languages`**: List of target languages for artifacts and summaries [src/models.py:200]().

### SourcesConfig
[src/models.py:381-394]() — Aggregates all source configurations.

#### TwitterConfig
[src/models.py:302-316]() — Supports two modes: `apify` (cloud actor) and `playwright` (local browser automation).
*   **`mode`**: Literal `"apify"` or `"playwright"`.
*   **`playwright`**: A `TwitterPlaywrightConfig` [src/models.py:286-299]() defining `cookie_dir` and `cookie_file_pattern` for session management.

#### GDELTConfig
[src/models.py:333-345]() — Configures the GDELT 2.0 DOC API scraper.
*   **`query`**: The search term.
*   **`timespan`**: Relative window (e.g., `"24h"`) which takes precedence over the `since` timestamp.

#### GoogleNewsConfig
[src/models.py:348-361]() — Configures the Google News RSS search scraper.
*   **`language` / `country`**: Used to build the `ceid` localization parameter (e.g., `hl=en&gl=US&ceid=US:en`).

### Delivery & Collection Configs

#### WebhookConfig
[src/models.py:397-410]()
*   **`url_env`**: Environment variable name containing the target URL.
*   **`delivery`**: `"summary"` or `"summary_and_items"`.

#### CollectionConfig
[src/models.py:431-435]() — Configures the Jekyll-based static site output.
*   **`enabled`**: If `True`, the orchestrator writes Markdown files to the `docs/_posts` directory.

Sources: [src/models.py:187-435]()

---

## ContentItem Lifecycle

The diagram below maps how a `ContentItem` is initialized and mutated by the AI pipeline.

**Figure: ContentItem Entity Evolution**

```mermaid
flowchart TD
    SCR["Scrapers\n(src/scrapers/*.py)"]
    SCR -->|"init"| CI["ContentItem\n(src/models.py)"]

    CI --> CLASS["ContentClassifier\n(src/ai/classifier.py)"]
    CLASS -->|"sets processing.classification"| CI

    CI --> ANA["ContentAnalyzer\n(src/ai/analyzer.py)"]
    ANA -->|"sets processing.analysis"| CI

    CI --> ENR["ContentEnricher\n(src/ai/enricher.py)"]
    ENR -->|"populates processing.artifacts"| CI

    CI --> SUM["DailySummarizer\n(src/ai/summarizer.py)"]
    SUM -->|"reads all fields"| OUT["Final Markdown/Webhook"]
```

Sources: [src/models.py:95-120](), [src/orchestrator.py:60-120]()

---

# Page: Deduplication

# Deduplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ai/prompting/deduplication.py](src/ai/prompting/deduplication.py)
- [src/orchestrator.py](src/orchestrator.py)
- [tests/test_cross_source_duplicates.py](tests/test_cross_source_duplicates.py)

</details>



This page covers the two distinct deduplication strategies that `HorizonOrchestrator` applies to `ContentItem` lists during a pipeline run. The first pass removes items that share the same normalized URL (cross-source duplicates). The second pass is an AI-driven semantic deduplication that identifies items covering the same real-world event, even if their URLs differ.

For context on how these passes fit into the overall pipeline sequence, see the Content Pipeline overview at [4](). For details on the `ContentItem` data model manipulated by these methods, see [4.2]().

---

## Where Deduplication Sits in the Pipeline

Both passes are managed by the `HorizonOrchestrator` class in [src/orchestrator.py](). They run at different logical stages of the pipeline to balance efficiency (saving tokens) and quality (clean summaries).

**Pipeline sequence (relevant stages only):**

```mermaid
graph TD
    FETCH["Stage 1: fetch_all_sources()"]
    DEDUP1["Stage 2: merge_cross_source_duplicates()"]
    SCORE["Stage 3: _analyze_content() (AI Scoring)"]
    FILTER["Stage 4: Score threshold filter"]
    DEDUP2["Stage 5: merge_topic_duplicates() (AI Semantic)"]
    ENRICH["Stage 6: _enrich_important_items()"]

    FETCH --> DEDUP1
    DEDUP1 --> SCORE
    SCORE --> FILTER
    FILTER --> DEDUP2
    DEDUP2 --> ENRICH
```

Sources: [src/orchestrator.py:82-112]()

---

## Cross-Source Deduplication

### Purpose
Multiple scrapers can independently discover the same article. For example, a HackerNews story and a Reddit post might both point to the same GitHub repository URL. This pass collapses those into a single `ContentItem` before AI resources are spent analyzing them.

### URL Identity Key: `_deduplication_url_key`
[src/orchestrator.py:53-78]()

Unlike simple string comparison, Horizon uses a conservative normalization function to generate a URL identity key. This function:
1.  **Normalizes Host**: Converts hostname to lowercase [src/orchestrator.py:57]().
2.  **Port Normalization**: Removes default ports (80 for http, 443 for https) [src/orchestrator.py:59-60]().
3.  **Path Normalization**: Strips trailing slashes [src/orchestrator.py:62]().
4.  **Tracking Parameter Stripping**: Iterates through query parameters and removes common tracking IDs (like `utm_*`, `fbclid`, `gclid`, etc.) defined in `_TRACKING_QUERY_PARAMETERS` [src/orchestrator.py:37-50](), [src/orchestrator.py:65-67]().
5.  **Order Preservation**: Maintains the order of meaningful query parameters to ensure identity consistency [src/orchestrator.py:77]().

### Method: `merge_cross_source_duplicates`
[src/orchestrator.py:284-336]()

The algorithm:
1.  **Group by Identity**: Groups items by the key generated by `_deduplication_url_key`.
2.  **Pick Primary**: Within each group, the item with the longest `content` string is selected as the primary item [src/orchestrator.py:321](). This heuristic selects the richest scraped representation (e.g., the one that successfully extracted the full article body vs just a snippet).
3.  **Merge Metadata**: Metadata from secondary items is merged into the primary. Non-existent keys are added; existing keys are preserved [src/orchestrator.py:325-328]().
4.  **Append Content**: Secondary content is appended to the primary using the `_merge_item_content` helper [src/orchestrator.py:330-333]().
5.  **Traceability**: A `merged_sources` list is added to the primary item's metadata to track which scrapers contributed [src/orchestrator.py:335]().

### Cross-Source Logic Flow

```mermaid
flowchart TD
    INPUT["List[ContentItem]"]
    KEY_GEN["_deduplication_url_key(url)"]
    MAP["dict[key, List[ContentItem]]"]
    LOOP["For each group in map"]
    WINNER["Primary = max(content length)"]
    MERGE["_merge_item_content()"]
    OUTPUT["Deduplicated List[ContentItem]"]

    INPUT --> KEY_GEN
    KEY_GEN --> MAP
    MAP --> LOOP
    LOOP --> WINNER
    WINNER --> MERGE
    MERGE --> OUTPUT
```

Sources: [src/orchestrator.py:53-78](), [src/orchestrator.py:284-336]()

---

## Topic Deduplication (AI-Driven)

### Purpose
After AI scoring, remaining items are high-quality but may cover the same real-world event (e.g., "Apple releases M4" reported by both The Verge and TechCrunch). This pass uses AI to identify these semantic duplicates.

### Method: `merge_topic_duplicates`
[src/orchestrator.py:338-385]()

The algorithm uses a greedy "keep the best" approach:
1.  **Pre-sort**: The list is sorted by `ai_score` descending [src/orchestrator.py:99](). This ensures the highest-rated item in a duplicate group is kept as the primary.
2.  **AI Prompting**: Formats items into a numbered list (Title, URL, Summary) and sends them to the AI using `TOPIC_DEDUP_SYSTEM` and `TOPIC_DEDUP_USER` prompts [src/orchestrator.py:353-365]().
3.  **Semantic Rules**: The AI is instructed via `TOPIC_DEDUP_SYSTEM` to group items ONLY if they report on the **identical event** (e.g., same product release) and to err on the side of keeping items separate [src/ai/prompting/deduplication.py:3-8]().
4.  **JSON Response**: The AI returns a JSON object mapping primary indices to duplicate indices: `{"duplicates": [[primary_idx, dup_idx1, ...]]}` [src/ai/prompting/deduplication.py:17-19]().
5.  **Final Merge**: The orchestrator iterates through the groups, merges secondary content into the primary items, and removes the duplicates [src/orchestrator.py:372-383]().

### Semantic Analysis Flow

```mermaid
flowchart TD
    LIST["Scored & Filtered Items\n(Sorted by Score DESC)"]
    PROMPT["Format items for AI\n(Title + URL + Summary)"]
    AICLIENT["AIClient.complete()\n(TOPIC_DEDUP_SYSTEM)"]
    PARSE["Parse JSON Response\n'duplicates': [[0, 2], [1, 5]]"]
    MERGE["_merge_item_content()\nMerge 2 into 0, 5 into 1"]
    RESULT["Final Unique Items"]

    LIST --> PROMPT
    PROMPT --> AICLIENT
    AICLIENT --> PARSE
    PARSE --> MERGE
    MERGE --> RESULT
```

Sources: [src/orchestrator.py:338-385](), [src/ai/prompting/deduplication.py:1-21]()

---

## Helper: `_merge_item_content`

[src/orchestrator.py:387-401]()

This utility function is used by both deduplication passes to combine text data.
- **Visual Separator**: Appends content with a clear header: `\n\n--- From {source_type} ---\n{content}`.
- **Redundancy Check**: It performs a substring check to ensure the secondary content isn't already present in the primary item before appending [src/orchestrator.py:397]().

---

## Comparison of Strategies

| Feature | Cross-Source Dedup | Topic Dedup |
| :--- | :--- | :--- |
| **Code Entity** | `merge_cross_source_duplicates` | `merge_topic_duplicates` |
| **Mechanism** | Deterministic URL Normalization | AI Semantic Analysis |
| **Primary Selection** | Longest `content` string | Highest `ai_score` |
| **Prompt File** | N/A | `src/ai/prompting/deduplication.py` |
| **Token Cost** | Zero | High (requires LLM call) |
| **Goal** | Eliminate technical duplicates | Eliminate information redundancy |

Sources: [src/orchestrator.py:284-385](), [src/ai/prompting/deduplication.py:1-21]()

---

# Page: Source Scrapers

# Source Scrapers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration.md](docs/configuration.md)
- [src/scrapers/__init__.py](src/scrapers/__init__.py)
- [src/scrapers/base.py](src/scrapers/base.py)

</details>



This page documents the scraper subsystem: the `BaseScraper` abstract interface, the concrete scraper implementations for each supported source, how scrapers are concurrently invoked by the orchestrator, and the configuration fields each scraper reads.

For how scraped `ContentItem` objects flow through AI scoring and deduplication after this stage, see the Content Pipeline ([Content Pipeline](#4)). For the `ContentItem` data model itself, see Data Models ([Data Models](#4.2)).

---

## Overview

All scrapers live in `src/scrapers/` and share a common interface: each scraper implements an async `fetch(since)` method that accepts a `datetime` cutoff and returns a `List[ContentItem]`. The `HorizonOrchestrator` instantiates all enabled scrapers, invokes them concurrently using `asyncio.gather`, and collects their results for downstream processing.

Sources: [src/scrapers/base.py:11-34](), [src/scrapers/github.py:15-28](), [src/scrapers/rss.py:19-30](), [src/scrapers/reddit.py:20-26](), [src/scrapers/telegram.py:21-27](), [docs/configuration.md:106-112]()

---

## Class Hierarchy

**Scraper class hierarchy and shared interface**

```mermaid
classDiagram
    class BaseScraper {
        <<abstract>>
        +config: dict
        +client: AsyncClient
        +fetch(since: datetime) "List[ContentItem]"
        +_generate_id(source, subtype, id) str
    }
    class GitHubScraper {
        +token: str
        +_fetch_user_events(username, since)
        +_fetch_repo_releases(owner, repo, since)
    }
    class HackerNewsScraper {
        +_fetch_story(story_id)
        +_fetch_comments(comment_ids)
    }
    class RSSScraper {
        +_fetch_feed(source, since)
        +_extract_content(entry) str
    }
    class RedditScraper {
        +_fetch_subreddit(cfg, since)
        +_fetch_user(cfg, since)
    }
    class TelegramScraper {
        +_fetch_channel(cfg, since)
        +_parse_channel_html(html, cfg, since)
    }
    class TwitterScraper {
        +apify_token: str
        +_run_apify_actor(actor_id, input_data)
    }
    class TwitterPlaywrightScraper {
        +cookie_manager: CookieManager
        +_fetch_tweets_with_retry(account, query, since)
    }
    class GDELTScraper {
        +_fetch_gdelt(query, since)
    }
    class GoogleNewsScraper {
        +_fetch_google_news(query, since)
    }

    BaseScraper <|-- GitHubScraper
    BaseScraper <|-- HackerNewsScraper
    BaseScraper <|-- RSSScraper
    BaseScraper <|-- RedditScraper
    BaseScraper <|-- TelegramScraper
    BaseScraper <|-- TwitterScraper
    BaseScraper <|-- TwitterPlaywrightScraper
    BaseScraper <|-- GDELTScraper
    BaseScraper <|-- GoogleNewsScraper
```

Sources: [src/scrapers/base.py:11-47](), [src/scrapers/github.py:15-28](), [src/scrapers/rss.py:19-30](), [src/scrapers/reddit.py:20-26](), [src/scrapers/telegram.py:21-27]()

---

## BaseScraper

`BaseScraper` is defined in `src/scrapers/base.py`. All scrapers inherit from it. It provides:

- `self.config` — the scraper's configuration dict (passed by the subclass constructor) [src/scrapers/base.py:21-21]()
- `self.client` — a shared `httpx.AsyncClient` instance injected at construction time [src/scrapers/base.py:22-22]()
- `_generate_id(source, subtype, id)` — generates a deterministic `ContentItem.id` string of the form `{source}:{subtype}:{id}` [src/scrapers/base.py:36-47]()
- Abstract method `fetch(since: datetime) -> List[ContentItem]` [src/scrapers/base.py:24-34]()

The shared `httpx.AsyncClient` is created once by the orchestrator and passed to every scraper, avoiding per-request connection overhead.

---

## Concurrent Invocation by the Orchestrator

**Orchestrator concurrent scraper dispatch**

```mermaid
flowchart TD
    ORCH["HorizonOrchestrator.run()"]
    GATHER["asyncio.gather(*scraper_tasks)"]
    GH["GitHubScraper.fetch(since)"]
    HN["HackerNewsScraper.fetch(since)"]
    RSS["RSSScraper.fetch(since)"]
    RD["RedditScraper.fetch(since)"]
    TG["TelegramScraper.fetch(since)"]
    GNEWS["GoogleNewsScraper.fetch(since)"]
    GDELT["GDELTScraper.fetch(since)"]
    MERGE["Merge List[ContentItem] results"]

    ORCH --> GATHER
    GATHER --> GH
    GATHER --> HN
    GATHER --> RSS
    GATHER --> RD
    GATHER --> TG
    GATHER --> GNEWS
    GATHER --> GDELT
    GH --> MERGE
    HN --> MERGE
    RSS --> MERGE
    RD --> MERGE
    TG --> MERGE
    GNEWS --> MERGE
    GDELT --> MERGE
```

Sources: [src/scrapers/base.py:25-25](), [docs/configuration.md:71-104]()

The `since` timestamp is computed from the CLI `--hours` flag. Each scraper independently filters items older than this cutoff during parsing.

---

## Scrapers at a Glance

| Scraper | Config Model | External API | Auth Requirement |
|---|---|---|---|
| `GitHubScraper` | `GitHubSourceConfig` | GitHub REST API | `GITHUB_TOKEN` (optional) |
| `HackerNewsScraper` | `HackerNewsSourceConfig` | Firebase HN API | None |
| `RSSScraper` | `RSSSourceConfig` | Any RSS/Atom feed | Per-feed (env var support) |
| `RedditScraper` | `RedditConfig` | Reddit public JSON API | None (User-Agent required) |
| `TelegramScraper` | `TelegramConfig` | `t.me/s/{channel}` HTML | None |
| `TwitterScraper` | `TwitterSourceConfig` | Apify (altimis/scweet) | `APIFY_TOKEN` |
| `TwitterPlaywrightScraper` | `TwitterConfig` | Twitter Web (Playwright) | Account Cookies |
| `GDELTScraper` | `GDELTConfig` | GDELT 2.0 DOC API | None |
| `GoogleNewsScraper` | `GoogleNewsConfig` | Google News RSS | None |

---

## GitHub Scraper
For details, see [GitHub Scraper](#5.1).

`GitHubScraper` supports two source subtypes: **`user_events`** (tracking push, release, watch, etc.) and **`repo_releases`** (tracking specific repo tags). It uses the GitHub REST API and supports `GITHUB_TOKEN` for higher rate limits.

---

## HackerNews Scraper
For details, see [HackerNews Scraper](#5.2).

Uses the Firebase HN API to retrieve top story IDs and their details. It fetches the top 5 comments per story to provide context for AI scoring.

---

## RSS Scraper
For details, see [RSS Scraper](#5.3).

Fetches Atom/RSS feeds using `feedparser`. It supports environment variable substitution in URLs and integrates with the **Extractors** subsystem via the `content_extractor` field for full-text retrieval.

---

## Reddit Scraper
For details, see [Reddit Scraper](#5.4).

Uses the public JSON API to fetch posts from subreddits or specific users. It includes engagement metrics like upvote ratio and handles rate limiting with `Retry-After` headers.

---

## Telegram Scraper
For details, see [Telegram Scraper](#5.5).

Scrapes public channel web previews (`t.me/s/{channel}`). It parses HTML with BeautifulSoup to extract messages and prefers external links found in message text over the Telegram permalink.

---

## Additional Scrapers
For details, see [Twitter, OpenBB, OSSInsight, GDELT, and Google News Scrapers](#5.6).

- **Twitter**: Supports two modes: `apify` (cloud-based) and `playwright` (local browser with cookie rotation).
- **GDELT**: Accesses the GDELT 2.0 DOC API for global news monitoring without API keys.
- **Google News**: Uses RSS search queries with localized parameters (`hl`, `gl`, `ceid`).
- **OpenBB**: Optional integration for financial data and SEC filings.
- **OSSInsight**: Fetches trending GitHub repositories based on language and keyword filters.

---

## ContentItem ID Generation

All scrapers use `BaseScraper._generate_id()` to produce the `ContentItem.id` field. The pattern used by each scraper is:

| Scraper | Call pattern |
|---|---|
| `GitHubScraper` (event) | `_generate_id("github", "event", event_id)` |
| `GitHubScraper` (release) | `_generate_id("github", "release", str(release["id"]))` |
| `RSSScraper` | `_generate_id("rss", feed_id, str(hash(entry_id)))` |
| `RedditScraper` | `_generate_id("reddit", subtype, post_id)` |
| `TelegramScraper` | `_generate_id("telegram", channel, msg_id)` |
| `TwitterScraper` | `_generate_id("twitter", "tweet", tweet_id)` |

Sources: [src/scrapers/base.py:36-47]()

---

## Data Flow: External APIs to ContentItem

**Per-scraper external endpoints and ContentItem field mapping**

```mermaid
flowchart LR
    subgraph "External Sources"
        GH["GitHub API"]
        HN["HN Firebase"]
        RSS["RSS/Atom Feeds"]
        RD["Reddit JSON"]
        TG["Telegram Web"]
        GNEWS["Google News RSS"]
        GDELT["GDELT DOC API"]
    end
    
    subgraph "ContentItem fields"
        CI["id\nsource_type\ntitle\nurl\ncontent\nauthor\npublished_at\nmetadata"]
    end

    GH --> CI
    HN --> CI
    RSS --> CI
    RD --> CI
    TG --> CI
    GNEWS --> CI
    GDELT --> CI
```

Sources: [src/scrapers/base.py:8-8](), [docs/configuration.md:106-112]()

---

# Page: GitHub Scraper

# GitHub Scraper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/scrapers/github.py](src/scrapers/github.py)
- [src/scrapers/twitter.py](src/scrapers/twitter.py)

</details>



This page documents `GitHubScraper` in `src/scrapers/github.py`: how it is configured, what API endpoints it calls, how raw API payloads are mapped to `ContentItem` objects, and how authentication affects rate limits. For a general overview of all scrapers and the `BaseScraper` base class, see [Source Scrapers](#5). For how `ContentItem` fields are defined, see [Data Models](#4.2).

---

## Purpose

`GitHubScraper` pulls two distinct categories of GitHub activity into the pipeline:

- **User events** — public activity (pushes, creates, releases, starring) for a specific GitHub user.
- **Repository releases** — new release tags for a specific `owner/repo`.

Each entry in `config.json` under `sources.github` defines one source of either type, and the scraper processes all enabled entries on each run.

Sources: [src/scrapers/github.py:1-28]()

---

## Configuration

The `sources.github` key in `data/config.json` is a **list** of `GitHubSourceConfig` objects. Each object has a `type` field that determines which fetch path is used.

### `user_events` source

```json
{
  "type": "user_events",
  "username": "karpathy",
  "enabled": true,
  "profile": "tech-news"
}
```

### `repo_releases` source

```json
{
  "type": "repo_releases",
  "owner": "vllm-project",
  "repo": "vllm",
  "enabled": true,
  "profile": "tech-news"
}
```

### Configuration field reference

| Field | Type | Required for | Description |
|---|---|---|---|
| `type` | string | both | `"user_events"` or `"repo_releases"` |
| `enabled` | boolean | both | Skip this source when `false` |
| `username` | string | `user_events` | GitHub username to watch |
| `owner` | string | `repo_releases` | Repository owner (org or user) |
| `repo` | string | `repo_releases` | Repository name |
| `profile` | string | both | Processing profile to apply (e.g., `tech-news`) |
| `category` | string | both | Custom category tag for metadata |

Sources: [src/scrapers/github.py:18-26](), [src/models.py:112-118](), [src/scrapers/github.py:53-65]()

---

## Authentication and Rate Limits

`GitHubScraper.__init__` reads `GITHUB_TOKEN` from the environment via `os.getenv("GITHUB_TOKEN")`. If present, it is sent in the `Authorization: token <GITHUB_TOKEN>` header on every request via the `_get_headers` method.

| State | Rate Limit |
|---|---|
| Unauthenticated | 60 requests/hour |
| Authenticated (token) | 5,000 requests/hour |

The `_get_headers` method also sets `Accept: application/vnd.github.v3+json` and `User-Agent: Horizon-Aggregator` on all requests.

Sources: [src/scrapers/github.py:26-41]()

---

## Fetch Flow

The `fetch(since)` method iterates all configured sources and dispatches to the appropriate private method based on `source.type`.

**GitHubScraper fetch dispatch**

```mermaid
flowchart TD
    F["GitHubScraper.fetch(since)"]
    F --> LOOP["for source in sources"]
    LOOP --> CHECK_EN{"source.enabled?"}
    CHECK_EN -- "No" --> SKIP["skip"]
    CHECK_EN -- "Yes" --> TYPE{"source.type"}
    TYPE -- "user_events" --> UE["GitHubScraper._fetch_user_events(source, since)"]
    TYPE -- "repo_releases" --> RR["GitHubScraper._fetch_repo_releases(source, since)"]
    UE --> PE["GitHubScraper._parse_event(event, source)"]
    PE --> CI1["ContentItem"]
    RR --> CI2["ContentItem"]
    CI1 & CI2 --> OUT["List[ContentItem]"]
```

Sources: [src/scrapers/github.py:43-68]()

---

## User Events (`user_events`)

Calls `GET /users/{username}/events/public` on the GitHub REST API. The response is a list of event objects. Events are filtered by two criteria:

1. **Time**: `created_at` must be ≥ the `since` timestamp.
2. **Type**: Only the following event types are processed:

| `event_type` | Meaning |
|---|---|
| `PushEvent` | One or more commits pushed |
| `CreateEvent` | A branch, tag, or repository was created |
| `ReleaseEvent` | A release was published |
| `PublicEvent` | A private repo was made public |
| `WatchEvent` | The user starred a repository |

All other event types are silently dropped. `httpx.HTTPError` exceptions are caught and logged as warnings without stopping the overall fetch.

Sources: [src/scrapers/github.py:70-115]()

---

## Event-to-ContentItem Mapping

`_parse_event` converts a single raw GitHub event dict into a `ContentItem`. The mapping is event-type-specific:

**Event type to ContentItem field mapping**

```mermaid
flowchart LR
    subgraph "PushEvent"
        PE_T["title: '{username} pushed N commit(s) to {repo}'"]
        PE_C["content: first 3 commit messages joined by newline"]
        PE_U["url: 'https://github.com/{repo}'"]
    end

    subgraph "CreateEvent"
        CE_T["title: '{username} created {ref_type} in {repo}'"]
        CE_C["content: payload.description"]
        CE_U["url: 'https://github.com/{repo}'"]
    end

    subgraph "ReleaseEvent"
        RE_T["title: '{username} released {tag_name} in {repo}'"]
        RE_C["content: release.body"]
        RE_U["url: release.html_url"]
    end

    subgraph "PublicEvent"
        PBE_T["title: '{username} made {repo} public'"]
        PBE_C["content: (empty)"]
        PBE_U["url: 'https://github.com/{repo}'"]
    end

    subgraph "WatchEvent"
        WE_T["title: '{username} starred {repo}'"]
        WE_C["content: (empty)"]
        WE_U["url: 'https://github.com/{repo}'"]
    end
```

The resulting `ContentItem` always has:

| `ContentItem` field | Value |
|---|---|
| `id` | `_generate_id("github", "event", event_id)` |
| `source_type` | `SourceType.GITHUB` |
| `author` | the watched `username` |
| `published_at` | `event["created_at"]` parsed as UTC |
| `profile` | `source.profile` |
| `metadata["event_type"]` | the raw GitHub event type string |
| `metadata["repo"]` | `repo_name` |
| `metadata["category"]` | `source.category` |

Sources: [src/scrapers/github.py:117-170]()

---

## Repository Releases (`repo_releases`)

Calls `GET /repos/{owner}/{repo}/releases` on the GitHub REST API. Each release in the response is filtered by `published_at >= since`. Releases that pass the time filter are mapped directly to `ContentItem` objects.

**Release-to-ContentItem field mapping**

| `ContentItem` field | Source in API response |
|---|---|
| `id` | `_generate_id("github", "release", str(release["id"]))` |
| `source_type` | `SourceType.GITHUB` |
| `title` | `"{owner}/{repo} released {tag_name}"` |
| `url` | `release["html_url"]` |
| `content` | `release["body"]` (release notes Markdown) |
| `author` | `release["author"]["login"]` |
| `published_at` | `release["published_at"]` parsed as UTC |
| `profile` | `source.profile` |
| `metadata["repo"]` | `"{owner}/{repo}"` |
| `metadata["tag"]` | `release["tag_name"]` |
| `metadata["category"]` | `source.category` |

`httpx.HTTPError` exceptions are caught and logged as warnings.

Sources: [src/scrapers/github.py:172-222]()

---

## Data Flow Summary

**GitHubScraper: API endpoints to ContentItem fields**

```mermaid
flowchart TD
    subgraph "GitHub_REST_API"
        EP1["/users/{username}/events/public"]
        EP2["/repos/{owner}/{repo}/releases"]
    end

    subgraph "GitHubScraper_src/scrapers/github.py"
        FUE["GitHubScraper._fetch_user_events()"]
        FRR["GitHubScraper._fetch_repo_releases()"]
        PE["GitHubScraper._parse_event()"]
    end

    subgraph "ContentItem_Entity"
        ID["id: github:event:id or github:release:id"]
        ST["source_type: SourceType.GITHUB"]
        TITLE["title: event-specific or release-specific"]
        URL["url: repo or release link"]
        CONTENT["content: commits, desc, or body"]
        AUTHOR["author: user or release creator"]
        PUB["published_at: event/release timestamp"]
        META["metadata: {event_type, repo, tag, category}"]
    end

    EP1 --> FUE --> PE
    EP2 --> FRR
    PE --> ID & ST & TITLE & URL & CONTENT & AUTHOR & PUB & META
    FRR --> ID & ST & TITLE & URL & CONTENT & AUTHOR & PUB & META
```

Sources: [src/scrapers/github.py:43-222]()

---

## Error Handling

Both `_fetch_user_events` and `_fetch_repo_releases` catch `httpx.HTTPError` and log a warning without raising. This means a single failing GitHub source does not abort the overall pipeline run; other sources continue to be fetched normally.

Sources: [src/scrapers/github.py:110-113](), [src/scrapers/github.py:219-221]()

---

# Page: HackerNews Scraper

# HackerNews Scraper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/scrapers/hackernews.py](src/scrapers/hackernews.py)
- [src/scrapers/ossinsight.py](src/scrapers/ossinsight.py)
- [src/scrapers/twitter_playwright.py](src/scrapers/twitter_playwright.py)
- [tests/test_category_wiring.py](tests/test_category_wiring.py)

</details>



This page documents the `HackerNewsScraper` class in `src/scrapers/hackernews.py`: its external API calls, filtering logic, comment assembly, and the mapping from raw HN story data to `ContentItem` objects.

---

## Purpose and Placement

`HackerNewsScraper` retrieves trending stories from Hacker News using the public Firebase REST API [src/scrapers/hackernews.py:24](). It is instantiated and invoked by `HorizonOrchestrator` when `sources.hackernews.enabled` is `true` in the system configuration. Like all scrapers, it inherits from `BaseScraper` [src/scrapers/hackernews.py:19]() and implements the `async def fetch(self, since: datetime)` interface [src/scrapers/hackernews.py:26]().

### Code Entity Map: Scraper Orchestration
The following diagram illustrates how the `HackerNewsScraper` is integrated into the orchestrator's execution flow.

```mermaid
flowchart TD
    subgraph OrchestratorSpace ["src/orchestrator.py"]
        ORCH["HorizonOrchestrator"]
        FETCH_ALL["_fetch_all_sources()"]
    end

    subgraph HackerNewsSpace ["src/scrapers/hackernews.py"]
        HNS["HackerNewsScraper"]
        FETCH["fetch(since)"]
        PARSE["_parse_story()"]
    end

    subgraph ModelSpace ["src/models.py"]
        CI["ContentItem"]
        HN_CFG["HackerNewsConfig"]
    end

    ORCH -- "calls" --> FETCH_ALL
    FETCH_ALL -- "instantiates with" --> HN_CFG
    FETCH_ALL -- "executes" --> HNS
    HNS -- "implements" --> FETCH
    FETCH -- "calls" --> PARSE
    PARSE -- "returns" --> CI
```
Sources: [src/scrapers/hackernews.py:19-26](), [src/models.py:12-12]()

---

## External API

The scraper exclusively uses the public Firebase HN REST API. No authentication is required.

**Base URL**: `https://hacker-news.firebaseio.com/v0` [src/scrapers/hackernews.py:24]()

| Endpoint | Method | Purpose |
|---|---|---|
| `/topstories.json` | GET | Returns an ordered list of the top story IDs [src/scrapers/hackernews.py:31]() |
| `/item/{id}.json` | GET | Returns details for a single story or comment by its numeric ID [src/scrapers/hackernews.py:80]() |

Stories and their child comments are fetched concurrently using `asyncio.gather` and the shared `httpx.AsyncClient` [src/scrapers/hackernews.py:40, 63, 92]().

Sources: [src/scrapers/hackernews.py:24-92]()

---

## Fetch Flow

The fetch process follows a multi-stage concurrent pattern to minimize latency while adhering to the `since` time window and `min_score` constraints.

**Diagram: HackerNewsScraper Internal Logic**

```mermaid
sequenceDiagram
    participant HNS as HackerNewsScraper
    participant API as Firebase HN API

    HNS->>API: GET /topstories.json
    API-->>HNS: List of Story IDs
    Note over HNS: Slice to fetch_top_stories (default 30)
    
    HNS->>API: GET /item/{id}.json (Concurrent for all IDs)
    API-->>HNS: Story Dicts
    
    Note over HNS: Filter: score >= min_score<br/>AND time >= since
    
    HNS->>API: GET /item/{comment_id}.json (Concurrent top 5 per story)
    API-->>HNS: Comment Dicts
    
    HNS->>HNS: _parse_story(story, comments)
    HNS-->>HNS: Return List[ContentItem]
```
Sources: [src/scrapers/hackernews.py:26-72]()

---

## Filtering and Configuration

The scraper behavior is governed by `HackerNewsConfig` parameters [src/scrapers/hackernews.py:22]().

| Parameter | Default | Description |
|---|---|---|
| `fetch_top_stories` | `30` | The number of top IDs to pull from the initial list [src/scrapers/hackernews.py:35](). |
| `min_score` | `100` | Minimum score (points) required for a story to be processed [src/scrapers/hackernews.py:44](). |
| `enabled` | `True` | Whether the scraper is active [src/scrapers/hackernews.py:27](). |
| `category` | `None` | Optional tag mapped to metadata for downstream filtering [src/scrapers/hackernews.py:142](). |
| `profile` | `None` | Processing profile assigned to all items from this source [src/scrapers/hackernews.py:135](). |

The `since` parameter (passed from the orchestrator) is used to filter out stories based on their Unix timestamp converted to UTC `datetime` [src/scrapers/hackernews.py:54-56]().

Sources: [src/scrapers/hackernews.py:35-56](), [src/scrapers/hackernews.py:135-142]()

---

## Comment Assembly

For stories that pass the initial filters, the scraper fetches up to **5 top-level comments** (defined by `TOP_COMMENTS_LIMIT`) [src/scrapers/hackernews.py:16, 59]().

**Processing Rules:**
1. **Concurrent Fetching**: Comments are fetched in parallel using `_fetch_comments` [src/scrapers/hackernews.py:86-98]().
2. **Validation**: Comments that are `deleted`, `dead`, or lack `text` are discarded [src/scrapers/hackernews.py:96]().
3. **Sanitization**: HTML tags are stripped using regex [src/scrapers/hackernews.py:118]().
4. **Truncation**: Comments longer than 500 characters are truncated to fit within AI prompt token limits [src/scrapers/hackernews.py:120-121]().

The final `content` field of the `ContentItem` consists of the story's own text (if present) followed by these processed comments [src/scrapers/hackernews.py:108-124]().

Sources: [src/scrapers/hackernews.py:16-124]()

---

## ContentItem Field Mapping

The scraper maps the HN JSON structure to the unified `ContentItem` model.

**Diagram: Data Mapping to Code Entity**

```mermaid
map
    "HN API: id" --> "ContentItem: id (via _generate_id)"
    "HN API: title" --> "ContentItem: title"
    "HN API: url (or fallback)" --> "ContentItem: url"
    "HN API: by" --> "ContentItem: author"
    "HN API: time" --> "ContentItem: published_at"
    "HN API: score" --> "ContentItem: metadata['score']"
    "HN API: descendants" --> "ContentItem: metadata['descendants']"
    "HN API: category" --> "ContentItem: metadata['category']"
```

### Metadata Dictionary
The `metadata` field is populated with HN-specific signals used by the `ContentAnalyzer` for scoring and the `DailySummarizer` for display [src/scrapers/hackernews.py:136-143]():
- `score`: Total points (upvotes).
- `descendants`: Total comment count (reported by HN API).
- `type`: The item type (e.g., "story").
- `discussion_url`: Permanent link to the HN thread (`https://news.ycombinator.com/item?id={id}`).
- `comment_count`: Number of top-level comments actually fetched and included in the `content` field.
- `category`: The category label defined in `HackerNewsConfig` [tests/test_category_wiring.py:36-52]().

Sources: [src/scrapers/hackernews.py:100-144](), [tests/test_category_wiring.py:36-52]()

---

# Page: RSS Scraper

# RSS Scraper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/scrapers/rss.py](src/scrapers/rss.py)
- [tests/test_rss.py](tests/test_rss.py)

</details>



This page documents `RSSScraper`, the Horizon component responsible for fetching and parsing RSS and Atom feeds. It covers feed configuration, environment-variable substitution in URLs, the fetch and parse flow, date normalization, content extraction, and the `ContentItem` fields the scraper populates, including integration with the `Extractors` subsystem.

For the base scraper interface shared by all scrapers, see the Source Scrapers overview at [src/scrapers/base.py:1-68](). For configuration field reference, see [src/models.py:120-131]().

---

## Overview

`RSSScraper` polls a configurable list of RSS/Atom feeds, filters entries by publication time, and converts each entry into a `ContentItem`. It is one of the scrapers instantiated and run concurrently by the orchestrator during the Fetch stage of the content pipeline. It utilizes the `feedparser` library to handle the complexities of different feed formats (RSS 0.9x, 1.0, 2.0, and Atom).

Sources: [src/scrapers/rss.py:1-22]()

---

## Configuration

Each RSS feed is described by an `RSSSourceConfig` entry in the `rss` array inside `data/config.json`.

| Field | Type | Required | Description |
|---|---|---|---|
| `name` | string | Yes | Human-readable feed name; used as fallback author value |
| `url` | string | Yes | Feed URL; supports `${ENV_VAR}` substitution |
| `enabled` | bool | Yes | Whether this feed is active |
| `category` | string | No | Category string stored in `ContentItem.metadata` |
| `content_extractor` | string | No | Name of the extractor to use for full article fetching |

The `${VAR}` syntax is resolved at fetch time by substituting the matching environment variable. If the variable is not set, the literal placeholder is preserved unchanged.

Sources: [src/scrapers/rss.py:75-82](), [src/models.py:120-131]()

---

## Class Structure

**Diagram: RSSScraper class and its dependencies**

```mermaid
classDiagram
    class BaseScraper {
        +config dict
        +client AsyncClient
        +fetch(since) List~ContentItem~
        +_generate_id(prefix, *parts) str
    }

    class RSSScraper {
        -_extractors ExtractorRegistry
        +__init__(sources, http_client, extractors)
        +fetch(since) List~ContentItem~
        -_fetch_feed(source, since) List~ContentItem~
        -_parse_date(entry) datetime
        -_extract_content(entry) str
    }

    class RSSSourceConfig {
        +name str
        +url AnyUrl
        +enabled bool
        +category str
        +content_extractor str
    }

    class ContentItem {
        +id str
        +source_type SourceType
        +title str
        +url str
        +content str
        +author str
        +published_at datetime
        +metadata dict
    }

    class ExtractorRegistry {
        +get(name) BaseExtractor
    }

    BaseScraper <|-- RSSScraper
    RSSScraper --> RSSSourceConfig : "reads"
    RSSScraper --> ContentItem : "produces"
    RSSScraper --> ExtractorRegistry : "uses for full content"
```

Sources: [src/scrapers/rss.py:21-39](), [src/models.py:120-131](), [src/models.py:207-228]()

---

## Fetch Flow

The `fetch(since)` method iterates over all configured `RSSSourceConfig` entries, skipping disabled ones, and delegates to `_fetch_feed` for each.

**Diagram: RSSScraper.fetch execution flow**

```mermaid
flowchart TD
    A["RSSScraper.fetch(since)"] --> B{"source.enabled?"}
    B -- "No" --> C["skip"]
    B -- "Yes" --> D["_fetch_feed(source, since)"]

    D --> E["Expand env vars in URL\nre.sub r'\\$\\{\\w+\\}'"]
    E --> F["self.client.get(feed_url)\nfollow_redirects=True"]
    F --> G["feedparser.parse(response.text)"]
    G --> H["for entry in feed.entries"]

    H --> I["_parse_date(entry)"]
    I --> J{"published_at >= since?"}
    J -- "No" --> H
    J -- "Yes" --> K["_extract_content(entry)"]
    K --> L{"source.content_extractor\n& self._extractors?"}
    L -- "Yes" --> M["extractor.extract(url)"]
    M -- "Success" --> N["Update content with full text"]
    M -- "Failure" --> O["Keep feed summary"]
    L -- "No" --> P["Keep feed summary"]
    
    N --> Q["build ContentItem"]
    O --> Q
    P --> Q
    Q --> H

    D --> R["httpx.HTTPError → warning, return []"]
    D --> S["Exception → warning, return []"]
```

Sources: [src/scrapers/rss.py:40-137]()

---

## Full Content Extraction

If a source specifies a `content_extractor` and the `ExtractorRegistry` is provided during initialization, the scraper attempts to fetch the full article text from the linked URL instead of relying solely on the RSS feed's summary.

```python
if source.content_extractor and self._extractors:
    extractor = self._extractors.get(source.content_extractor)
    if extractor:
        url = entry.get("link", "")
        if url:
            full = await extractor.extract(url, self.client)
            if full:
                content = full
```

If the extractor fails (returns `None`) or is not found in the registry, the scraper falls back to the content found within the RSS entry (summary or description).

Sources: [src/scrapers/rss.py:106-113](), [tests/test_rss.py:56-97]()

---

## Date Normalization

`_parse_date(entry)` resolves the publication date from a feed entry. It tries fields in order: `published`, `updated`, `created`. For each field, it first checks for a pre-parsed `{field}_parsed` time-tuple provided by `feedparser`, and converts it using `calendar.timegm` to a UTC-aware `datetime`. If the pre-parsed form is absent, it falls back to calling `email.utils.parsedate_to_datetime` on the raw string.

**Diagram: _parse_date resolution logic**

```mermaid
flowchart LR
    A["entry"] --> B["try 'published'"]
    B --> C{"entry['published_parsed'] present?"}
    C -- "Yes" --> D["datetime.fromtimestamp(\ncalendar.timegm(...), UTC)"]
    C -- "No" --> E["parsedate_to_datetime(\nentry['published'])"]
    B -- "field missing" --> F["try 'updated'"]
    F -- "field missing" --> G["try 'created'"]
    G -- "field missing" --> H["return None\n(entry skipped)"]
```

Entries where `_parse_date` returns `None` or a datetime earlier than `since` are discarded without creating a `ContentItem`.

Sources: [src/scrapers/rss.py:139-163]()

---

## Content Extraction (Feed-based)

`_extract_content(entry)` pulls the body text from a feed entry, probing fields in priority order:

| Priority | Field | Notes |
|---|---|---|
| 1 | `entry.summary` | Present in most RSS 2.0 feeds |
| 2 | `entry.description` | Alternate summary field |
| 3 | `entry.content[0]["value"]` | Used in full-content Atom feeds; `content` is usually a list |
| — | (none found) | Returns empty string `""` |

Sources: [src/scrapers/rss.py:165-183]()

---

## ContentItem Mapping

The table below shows exactly how each `ContentItem` field is populated for an RSS entry.

| `ContentItem` field | Source expression | Notes |
|---|---|---|
| `id` | `self._generate_id("rss", feed_id, entry_hash)` | `entry_hash` is the first 16 chars of SHA256 of the entry ID |
| `source_type` | `SourceType.RSS` | Enum constant |
| `title` | `entry.get("title", "Untitled")` | |
| `url` | `entry.get("link", str(source.url))` | Falls back to feed URL if entry has no link |
| `content` | `content` | Extracted from feed or via `content_extractor` |
| `author` | `entry.get("author", source.name)` | Falls back to `RSSSourceConfig.name` |
| `published_at` | `published_at` | UTC-normalized datetime |
| `profile` | `source.profile` | Processing profile assigned to this feed |
| `metadata["feed_name"]` | `source.name` | |
| `metadata["category"]` | `source.category` | Set per-feed in config |
| `metadata["tags"]` | `[tag.term for tag in entry.get("tags", [])]` | Inline feed tags, if any |

Sources: [src/scrapers/rss.py:96-129]()

### ID Generation and Determinism

The ID is constructed to be deterministic so that duplicate items fetched in different runs can be identified.

```python
feed_id = str(source.url).split("//")[1].replace("/", "_")
entry_id = entry.get("id", entry.get("link", ""))
entry_hash = hashlib.sha256(str(entry_id).encode("utf-8")).hexdigest()[:16]
item_id = self._generate_id("rss", feed_id, entry_hash)
```

The `feed_id` is derived by stripping the scheme from the URL and replacing path separators with underscores (e.g., `example.com/feed.xml` → `example.com_feed.xml`). This logic ensures that if the same feed and entry ID are processed twice, the resulting `ContentItem.id` remains identical.

Sources: [src/scrapers/rss.py:96-101](), [tests/test_rss.py:34-48]()

---

## Environment Variable Substitution in URLs

Feed URLs may embed environment variable references using the syntax `${VARIABLE_NAME}`. The substitution is applied in `_fetch_feed` before the HTTP request is made using a regular expression:

```python
feed_url = re.sub(
    r"\$\{(\w+)\}",
    lambda m: os.environ.get(m.group(1), m.group(0)).strip(),
    str(source.url),
)
```

- If the named variable exists in the environment, its value is inserted.
- If it does not exist, the original placeholder (e.g., `${LWN_TOKEN}`) is left intact.

This mechanism allows sensitive tokens or keys required by private feeds to be managed via `.env` files rather than hardcoded in `config.json`.

Sources: [src/scrapers/rss.py:76-81]()

---

## Error Handling

`_fetch_feed` wraps the network request and parsing block in two `except` clauses to prevent a single failing feed from crashing the entire scraper:

| Exception | Behavior |
|---|---|
| `httpx.HTTPError` | Logs a warning with the feed name and the error message; returns `[]` for that specific feed. |
| `Exception` | Catch-all for parsing or logic errors; logs a warning and returns `[]`. |

Individual entry parse errors (e.g., malformed dates) are caught locally within `_parse_date` and result in that specific entry being skipped.

Sources: [src/scrapers/rss.py:132-135](), [src/scrapers/rss.py:160-161]()

---

# Page: Reddit Scraper

# Reddit Scraper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/scrapers.md](docs/scrapers.md)
- [src/scrapers/reddit.py](src/scrapers/reddit.py)
- [tests/test_reddit.py](tests/test_reddit.py)

</details>



This page documents `RedditScraper`, the scraper responsible for fetching posts and comments from Reddit subreddits and user submission feeds. It covers the Reddit JSON API access pattern, the **Old Reddit HTML** primary fetching strategy, the RSS fallback mechanism, rate-limit handling, filtering logic, comment assembly, and how posts are mapped to `ContentItem` objects.

For a general overview of the scraper subsystem and how scrapers are invoked by the orchestrator, see [Source Scrapers](#5). For the data model that `RedditScraper` produces, see [Data Models](#4.2).

---

## Overview

`RedditScraper` (defined in [src/scrapers/reddit.py:47-417]()) uses Reddit's **public endpoints** — no OAuth or application credentials are required. To maximize reliability against bot detection, the scraper employs a tiered fetching strategy:
1. **Old Reddit HTML**: Primary method for subreddits [src/scrapers/reddit.py:79-81]().
2. **JSON API**: Fallback for subreddits [src/scrapers/reddit.py:91-93](); primary for user feeds [src/scrapers/reddit.py:228-230]().
3. **RSS/Atom**: Last-resort fallback for subreddits when JSON is blocked [src/scrapers/reddit.py:99-116]().

---

## Configuration

Reddit is configured under the `sources.reddit` key in `data/config.json`.

**Top-level `reddit` block:**

| Field | Type | Description |
|---|---|---|
| `enabled` | `bool` | Master on/off switch for the entire scraper |
| `subreddits` | `list` | Array of `RedditSubredditConfig` objects |
| `users` | `list` | Array of `RedditUserConfig` objects |
| `fetch_comments` | `int` | Number of top-sorted comments to fetch per post; `0` disables comment fetching |

**Per-subreddit fields (`subreddits[]`):**

| Field | Type | Description |
|---|---|---|
| `subreddit` | `str` | Subreddit name (without `r/`) |
| `enabled` | `bool` | Per-subreddit on/off switch |
| `sort` | `str` | Listing sort: `hot`, `new`, `top`, `controversial`, `rising` |
| `time_filter` | `str` | Time window for `top`/`controversial`: `hour`, `day`, `week`, `month`, `year`, `all` |
| `fetch_limit` | `int` | Maximum posts to request (capped at `100` by the scraper) [src/scrapers/reddit.py:87]() |
| `min_score` | `int` | Minimum Reddit score; posts below this are dropped |
| `profile` | `str` | Optional profile override for items from this subreddit |

Sources: [src/scrapers/reddit.py:16-23](), [src/scrapers/reddit.py:50-53](), [src/scrapers/reddit.py:87]()

---

## Architecture

The following diagram shows the internal structure of `RedditScraper` and how it handles different fetch strategies.

**Diagram: RedditScraper internal call graph**

```mermaid
flowchart TD
    fetch["RedditScraper.fetch(since)"]
    gather1["asyncio.gather\n(subreddit + user tasks)"]
    fetchSub["_fetch_subreddit(cfg, since)"]
    fetchSubHTML["_fetch_subreddit_html(cfg, since)"]
    fetchSubRSS["_fetch_subreddit_rss(cfg, since)"]
    fetchUser["_fetch_user(cfg, since)"]
    redditGet["_reddit_get(url, params)\nGET with User-Agent\n429 retry logic"]
    processPosts["_process_posts(posts, since,\nsubtype, source_name, min_score)"]
    gather2["asyncio.gather\n(comment tasks)"]
    fetchComments["_fetch_comments(subreddit, post_id)"]
    parsePost["_parse_post(post, comments, subtype)"]
    contentItem["ContentItem"]

    fetch --> gather1
    gather1 --> fetchSub
    gather1 --> fetchUser
    fetchSub --> fetchSubHTML
    fetchSubHTML -- "If no items" --> redditGet
    redditGet -- "On RedditBlockedError" --> fetchSubRSS
    fetchUser --> redditGet
    fetchSub --> processPosts
    fetchUser --> processPosts
    processPosts --> gather2
    gather2 --> fetchComments
    gather2 --> parsePost
    parsePost --> contentItem
```

Sources: [src/scrapers/reddit.py:55-74](), [src/scrapers/reddit.py:76-116](), [src/scrapers/reddit.py:176-210]()

---

## Fetch Flow

### Stage 1: Old Reddit HTML (Primary)
The scraper first attempts to fetch subreddit listings via `old.reddit.com` [src/scrapers/reddit.py:179]().
- `_fetch_subreddit_html` uses `BeautifulSoup` to parse the `thing` elements [src/scrapers/reddit.py:343-345]().
- It extracts metadata from data attributes like `data-score`, `data-author`, and `data-timestamp` [src/scrapers/reddit.py:350-362]().

### Stage 2: JSON and RSS Fallbacks
If the HTML fetch returns no posts, it falls back to the JSON API [src/scrapers/reddit.py:83-91](). If the JSON API returns a `RedditBlockedError` (HTTP 403), it falls back to the `.rss` endpoint [src/scrapers/reddit.py:94-99]().

### Stage 3: Post Filtering
`_process_posts` [src/scrapers/reddit.py:252-282]() applies filters:
1. **Timestamp filter**: `created_utc` must be `>= since` [src/scrapers/reddit.py:268-269]().
2. **Score filter**: `score` must be `>= min_score` [src/scrapers/reddit.py:270-271]().

### Stage 4: Comment Fetching
Surviving posts have their comments fetched concurrently.
- **Concurrency Control**: A semaphore `_comment_semaphore` limits active comment requests to `MAX_COMMENT_CONCURRENCY` (2) to avoid rate limits [src/scrapers/reddit.py:40](), [src/scrapers/reddit.py:53]().
- **Source Preference**: It first tries fetching comments from `old.reddit.com` HTML [src/scrapers/reddit.py:297](), falling back to JSON if that fails [src/scrapers/reddit.py:302]().
- **Moderator Filter**: Comments from "AutoModerator" or distinguished as moderator are excluded [src/scrapers/reddit.py:320]().

---

## API Access and Rate Limiting

All JSON and HTML HTTP requests use browser-like headers [src/scrapers/reddit.py:34-39]().

**HTTP 429 handling**: `_reddit_get` [src/scrapers/reddit.py:392-417]() detects rate limits. It reads the `Retry-After` header, waits, and performs a single retry [src/scrapers/reddit.py:405-410]().

**Diagram: Request and Retry Logic**

```mermaid
sequenceDiagram
    participant S as "RedditScraper"
    participant R as "Reddit API / Web"

    S->>R: "GET (with User-Agent)"
    alt "Status 200"
        R-->>S: "Data (HTML/JSON)"
    else "Status 429"
        R-->>S: "Retry-After: N"
        S->>S: "asyncio.sleep(N)"
        S->>R: "GET (Retry)"
        R-->>S: "Data"
    else "Status 403"
        R-->>S: "Forbidden"
        S->>S: "Raise RedditBlockedError"
    end
```

Sources: [src/scrapers/reddit.py:392-417](), [src/scrapers/reddit.py:34-39]()

---

## ContentItem Assembly

`_parse_post` [src/scrapers/reddit.py:419-472]() converts the collected data into a `ContentItem`.

| Field | Mapping / Logic |
|---|---|
| `id` | `_generate_id("reddit", subtype, post_id)` [src/scrapers/reddit.py:435]() |
| `url` | External URL for links; Reddit permalink for self-posts [src/scrapers/reddit.py:438-442]() |
| `content` | Self-text (max 1500 chars) + Top Comments (max 500 chars each) [src/scrapers/reddit.py:445-455]() |
| `metadata` | Includes `score`, `upvote_ratio`, `num_comments`, `flair`, and `subreddit` [src/scrapers/reddit.py:461-471]() |

Sources: [src/scrapers/reddit.py:419-472]()

---

# Page: Telegram Scraper

# Telegram Scraper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/scrapers/telegram.py](src/scrapers/telegram.py)
- [tests/test_telegram.py](tests/test_telegram.py)

</details>



This page documents the `TelegramScraper` class in [src/scrapers/telegram.py](), which collects posts from public Telegram channels by scraping the Telegram web preview interface. It does **not** use the Telegram Bot API or MTProto; it works entirely through public HTTP. For background on how all scrapers are invoked and their output consumed, see the Source Scrapers overview (page [5]()) and the Content Pipeline (page [4]()).

---

## Overview

`TelegramScraper` fetches the public web preview page at `https://t.me/s/{channel}` for each configured channel, parses the HTML with BeautifulSoup, and converts qualifying messages into `ContentItem` objects. No API key or authentication token is required—only publicly accessible channels are supported. To improve reliability, the scraper rotates through multiple known Telegram web mirrors.

**Key characteristics:**

| Property | Value |
|---|---|
| Source type enum | `SourceType.TELEGRAM` |
| Web Base URLs | `t.me/s`, `telegram.me/s`, `telegram.dog/s` |
| HTTP library | `httpx.AsyncClient` |
| HTML parser | `BeautifulSoup` (`html.parser`) |
| Authentication required | No |
| Rate-limit handling | `Retry-After` header on HTTP 429 |
| Config model | `TelegramConfig` / `TelegramChannelConfig` |

Sources: [src/scrapers/telegram.py:17-23](), [src/scrapers/telegram.py:26-31]()

---

## Configuration

The scraper is driven entirely by the `telegram` block in `data/config.json`. The relevant Pydantic models are `TelegramConfig` (top-level) and `TelegramChannelConfig` (per-channel).

```json
"telegram": {
  "enabled": true,
  "channels": [
    {
      "channel": "zaihuapd",
      "enabled": true,
      "fetch_limit": 20,
      "category": "tech",
      "profile": "tech-news"
    }
  ]
}
```

| Field | Level | Type | Description |
|---|---|---|---|
| `enabled` | top-level | bool | Enables or disables the entire Telegram source |
| `channels` | top-level | list | List of `TelegramChannelConfig` objects |
| `channel` | per-channel | str | Channel username (the part after `t.me/`) |
| `enabled` | per-channel | bool | Enables or disables this specific channel |
| `fetch_limit` | per-channel | int | Maximum number of messages to consider from the page tail |
| `category` | per-channel | str | Metadata tag applied to items from this channel |
| `profile` | per-channel | str | The processing profile to use for AI analysis |

Sources: [src/models.py:126-146](), [src/scrapers/telegram.py:33-40]()

---

## Class Structure

**Diagram: TelegramScraper class hierarchy and method map**

```mermaid
classDiagram
    class BaseScraper {
        +config dict
        +client httpx.AsyncClient
        +fetch(since datetime) List
        +_generate_id(source, *parts) str
    }

    class TelegramScraper {
        +telegram_config TelegramConfig
        +fetch(since datetime) List~ContentItem~
        -_fetch_channel(cfg TelegramChannelConfig, since datetime) List~ContentItem~
        -_parse_channel_html(html str, cfg TelegramChannelConfig, since datetime) List~ContentItem~
        -_parse_message(msg_el, cfg TelegramChannelConfig, since datetime) Optional~ContentItem~
        -_make_title(text str) str
    }

    class TelegramConfig {
        +enabled bool
        +channels List~TelegramChannelConfig~
    }

    class TelegramChannelConfig {
        +channel str
        +enabled bool
        +fetch_limit int
        +category str
        +profile str
    }

    class ContentItem {
        +id str
        +source_type SourceType
        +title str
        +url str
        +content str
        +author str
        +published_at datetime
        +metadata dict
    }

    BaseScraper <|-- TelegramScraper
    TelegramScraper --> TelegramConfig
    TelegramConfig --> TelegramChannelConfig
    TelegramScraper ..> ContentItem : "produces"
```

Sources: [src/scrapers/telegram.py:26-31](), [src/models.py:126-146](), [src/models.py:192-218]()

---

## Fetch Flow

**Diagram: Execution flow from `fetch()` to `ContentItem` list**

```mermaid
flowchart TD
    A["fetch(since)"] --> B{"enabled?"}
    B -- "No" --> C["return []"]
    B -- "Yes" --> D["for each channel_cfg\nwhere enabled == True"]
    D --> E["asyncio.gather(\n_fetch_channel(cfg, since)\n)"]
    E --> F["Iterate TELEGRAM_WEB_BASES"]
    F --> G["GET base_url/{channel}\nUser-Agent header\ntimeout=120s"]
    G --> H{"HTTP 429?"}
    H -- "Yes" --> I["sleep(Retry-After)\nretry GET once"]
    H -- "No" --> J{"Success?"}
    I --> J
    J -- "No" --> K["Try next web base"]
    J -- "Yes" --> L["_parse_channel_html(html, cfg, since)"]
    K -- "All Failed" --> M["Raise RuntimeError"]
    L --> N["BeautifulSoup\nselect div.tgme_widget_message[data-post]"]
    N --> O["take last fetch_limit messages"]
    O --> P["for each msg:\n_parse_message(msg_el, cfg, since)"]
    P --> Q{"published_at < since?"}
    Q -- "Yes" --> R["skip (return None)"]
    Q -- "No" --> S["build ContentItem"]
    S --> T["return List[ContentItem]"]
```

Sources: [src/scrapers/telegram.py:33-88]()

---

## HTML Parsing

The web preview page at `t.me/s/{channel}` renders messages as `<div class="tgme_widget_message" data-post="channel/ID">` elements. The scraper targets this structure specifically, ignoring reply preview text to ensure content purity.

**Diagram: HTML element → ContentItem field mapping**

```mermaid
flowchart LR
    subgraph "HTML Elements"
        A["div.tgme_widget_message\n[data-post='channel/ID']"]
        B["time[datetime]"]
        C["div.tgme_widget_message_text.js-message_text"]
        D["a[href] inside text_el\n(external, not t.me)"]
        E["t.me/{channel}/{msg_id}\n(fallback URL)"]
    end

    subgraph "ContentItem Fields"
        F["id = _generate_id('telegram', channel, msg_id)"]
        G["published_at"]
        H["content (text)"]
        I["title = _make_title(text)"]
        J["url = canonical_url"]
        K["author = channel"]
        L["metadata = {msg_url, channel, category}"]
    end

    A --> F
    B --> G
    C --> H
    C --> I
    D -->|"preferred"| J
    E -->|"fallback"| J
    A --> K
    A --> L
```

Sources: [src/scrapers/telegram.py:90-161](), [tests/test_telegram.py:16-52]()

### Field-by-Field Extraction

| `ContentItem` field | Source in HTML | Notes |
|---|---|---|
| `id` | `data-post` attribute → `msg_id` | Passed through `_generate_id("telegram", channel, msg_id)` |
| `published_at` | `<time datetime="...">` | Parsed with `datetime.fromisoformat`; `Z` replaced with `+00:00` |
| `content` | `div.tgme_widget_message_text` | `<br>` tags converted to `\n`, then stripped of all other tags |
| `title` | Derived from `content` | See [Title Generation](#title-generation) below |
| `url` | First external `<a href>` in message text | Falls back to `https://telegram.me/{channel}/{msg_id}` |
| `author` | Channel username string | Set directly from `cfg.channel` |
| `metadata["msg_url"]` | Always `https://telegram.me/{channel}/{msg_id}` | Preserved even when `url` is external |
| `metadata["category"]` | Config value | Passed from `TelegramChannelConfig` |
| `source_type` | Constant | `SourceType.TELEGRAM` |

Sources: [src/scrapers/telegram.py:103-161]()

---

## URL Extraction Logic

The scraper distinguishes between the Telegram message URL and an external URL that the message may link to. It prioritizes external links to facilitate cross-source deduplication.

```python
msg_url = f"{TELEGRAM_LINK_BASE}/{channel}/{msg_id}"
canonical_url = msg_url
for a in text_el.find_all("a", href=True):
    href = a["href"]
    if href.startswith("http") and "t.me" not in href:
        canonical_url = href
        break
```

- **External link found:** `url` is set to the first non-`t.me` HTTP link found in the message body.
- **No external link:** `url` falls back to the Telegram message link (`telegram.me/{channel}/{msg_id}`).

Sources: [src/scrapers/telegram.py:142-149]()

---

## `fetch_limit` Behavior

Unlike some scrapers that filter during iteration, `TelegramScraper` applies `fetch_limit` as a list slice **before** per-message parsing. The HTML page contains all visible messages for the channel; the scraper takes only the last `fetch_limit` of them:

```python
for msg in messages[-cfg.fetch_limit:]:
    item = self._parse_message(msg, cfg, since)
```

Even within those messages, any message with `published_at < since` or missing text content is skipped.

Sources: [src/scrapers/telegram.py:94-101]()

---

## Title Generation

Because Telegram messages have no dedicated title field, `_make_title` derives one from the message body.

**Logic:**

1. Split text on `\n\n` to get the first paragraph; collapse internal newlines to spaces.
2. If the first paragraph is ≤ 80 characters, return it as-is.
3. Search for the first Chinese sentence-ending punctuation (`。！？`) within the first 80 characters; if found, truncate there.
4. Otherwise, hard-truncate at 80 characters.

Sources: [src/scrapers/telegram.py:164-177]()

---

## Rate-Limit and Retry Handling

`TelegramScraper` implements a robust multi-tier strategy for handling failures:

1. **HTTP 429:** On a 429 response, it reads the `Retry-After` header (defaulting to 5 seconds), sleeps, and retries the request once.
2. **Endpoint Rotation:** The scraper iterates through `TELEGRAM_WEB_BASES` (`t.me/s`, `telegram.me/s`, `telegram.dog/s`). If one host fails (e.g., DNS issues or connection errors), it immediately attempts the next.
3. **Channel Isolation:** `fetch()` uses `asyncio.gather(..., return_exceptions=True)`. A failure in one channel does not prevent others from being processed.
4. **Fatal Failure:** If all endpoints fail for a specific channel, a `RuntimeError` is raised for that task. If *all* tasks in the gather fail, `fetch()` raises a `RuntimeError`.

Sources: [src/scrapers/telegram.py:45-57](), [src/scrapers/telegram.py:63-88](), [tests/test_telegram.py:73-120]()

---

## Produced `ContentItem` Example

For a message from channel `zaihuapd` with post ID `42385` that links to Hugging Face:

| Field | Example Value |
|---|---|
| `id` | `"telegram-zaihuapd-42385"` |
| `source_type` | `SourceType.TELEGRAM` |
| `title` | `"腾讯混元 Hy3 正式发布：幻觉率减半，任务解决率升至 90%"` |
| `url` | `"https://huggingface.co/tencent/Hunyuan-Hy3"` |
| `content` | Full message text (excluding reply previews) |
| `author` | `"zaihuapd"` |
| `published_at` | `2026-07-06T10:09:00+00:00` |
| `metadata["msg_url"]` | `"https://telegram.me/zaihuapd/42385"` |
| `metadata["category"]` | `"tech"` (if configured) |

Sources: [src/scrapers/telegram.py:151-161](), [tests/test_telegram.py:16-52]()

---

# Page: Twitter, OpenBB, OSSInsight, GDELT, and Google News Scrapers

# Twitter, OpenBB, OSSInsight, GDELT, and Google News Scrapers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/twitter-cookies.md](docs/twitter-cookies.md)
- [src/scrapers/gdelt.py](src/scrapers/gdelt.py)
- [src/scrapers/github.py](src/scrapers/github.py)
- [src/scrapers/google_news.py](src/scrapers/google_news.py)
- [src/scrapers/hackernews.py](src/scrapers/hackernews.py)
- [src/scrapers/openbb.py](src/scrapers/openbb.py)
- [src/scrapers/ossinsight.py](src/scrapers/ossinsight.py)
- [src/scrapers/twitter.py](src/scrapers/twitter.py)
- [src/scrapers/twitter_playwright.py](src/scrapers/twitter_playwright.py)
- [tests/test_category_wiring.py](tests/test_category_wiring.py)
- [tests/test_gdelt.py](tests/test_gdelt.py)
- [tests/test_google_news.py](tests/test_google_news.py)
- [tests/test_openbb_scraper.py](tests/test_openbb_scraper.py)

</details>



This page documents the specialized scrapers in Horizon used for social media monitoring, financial data extraction, open-source trend tracking, and global news aggregation. These scrapers utilize external APIs, SDKs, and browser automation to ingest high-signal content into the unified `ContentItem` pipeline.

## Twitter Scrapers

Horizon provides two distinct methods for scraping Twitter (X) content, allowing users to choose between a managed API service (Apify) or a local browser-based solution.

### 1. TwitterScraper (Apify)
The `TwitterScraper` uses the **Apify** platform, specifically the `altimis/scweet` actor, to ingest tweets from a curated list of users [src/scrapers/twitter.py:23-24]().

*   **Implementation**: It initiates an asynchronous run via the Apify API, polls for completion every 3 seconds, and retrieves the resulting dataset [src/scrapers/twitter.py:68-118]().
*   **Reply Re-analysis**: If `fetch_reply_text` is enabled, the orchestrator triggers a second-stage fetch. This scraper performs a specific search for the `conversation_id` to retrieve and rank replies by engagement (`likes * 2 + replies`) [src/scrapers/twitter.py:120-198]().

### 2. TwitterPlaywrightScraper (Cookie-based)
The `TwitterPlaywrightScraper` is a free alternative that uses **Playwright** and authenticated browser cookies to intercept Twitter's internal GraphQL responses [src/scrapers/twitter_playwright.py:64-65]().

*   **Cookie Management**: It requires exported JSON cookies (e.g., from "EditThisCookie") placed in the directory specified by `cookie_dir` [src/scrapers/twitter_playwright.py:86-88]().
*   **Rotation and Stealth**: It supports multi-account rotation by loading multiple cookie files and round-robin assigning users to different browser contexts [src/scrapers/twitter_playwright.py:109-173](). It also integrates `playwright_stealth` and proxy support via the `PROXY` environment variable [src/scrapers/twitter_playwright.py:30-39]().
*   **Setup**: Users should refer to `docs/twitter-cookies.md` for instructions on capturing session cookies.

### Twitter Entity Map
"Twitter Scraping Logic and Code Entities"
```mermaid
graph TD
    subgraph "Configuration (src/models.py)"
        TC["TwitterConfig"]
    end

    subgraph "Scraper Implementations"
        TS["TwitterScraper (Apify)"]
        TPS["TwitterPlaywrightScraper"]
    end

    subgraph "Execution"
        PW["Playwright + Stealth"]
        API["Apify API"]
    end

    TC -- "mode: apify" --> TS
    TC -- "mode: playwright" --> TPS
    TPS -- "loads x_cookies_*.json" --> PW
    TS -- "uses APIFY_TOKEN" --> API
    PW -- "intercepts GraphQL" --> CI["ContentItem"]
    API -- "fetches dataset" --> CI
```
Sources: [src/scrapers/twitter.py:23-44](), [src/scrapers/twitter_playwright.py:64-124](), [src/models.py:110-129]()

---

## OpenBB Scraper

The `OpenBBScraper` integrates the **OpenBB Platform SDK** to fetch financial news and SEC filings [src/scrapers/openbb.py:33-35]().

*   **Optional Dependency**: The `openbb` package is optional. The scraper checks for the SDK's presence at runtime; if missing, it gracefully skips fetching [src/scrapers/openbb.py:60-89]().
*   **Watchlists**: Fetching is organized by `OpenBBWatchlist` objects, which define a set of symbols, a provider (e.g., `yfinance`, `fmp`), and a `fetch_limit` [src/models.py:91-99]().
*   **Concurrency**: SDK calls are wrapped in `asyncio.to_thread` to prevent blocking the async event loop during synchronous network I/O [src/scrapers/openbb.py:123-128]().

Sources: [src/scrapers/openbb.py:33-128](), [src/models.py:84-100]()

---

## OSSInsight Scraper

The `OSSInsightScraper` tracks trending GitHub repositories via the `api.ossinsight.io` endpoint [src/scrapers/ossinsight.py:19-22]().

*   **Filtering**: It applies language filtering and optional keyword matching against repository names, descriptions, and "collection" tags [src/scrapers/ossinsight.py:43-56]().
*   **Period Options**: Supports `past_24h`, `past_week`, and `past_month` trends [src/models.py:104]().
*   **Data Mapping**: Captures detailed metrics like `stars_gained`, `forks`, and `pull_requests` into the item's metadata [src/scrapers/ossinsight.py:118-128]().

Sources: [src/scrapers/ossinsight.py:19-59](), [src/models.py:101-108]()

---

## GDELT Scraper

The `GDELTScraper` leverages the **GDELT 2.0 DOC API** to monitor global news across 100+ languages without requiring an API key [src/scrapers/gdelt.py:3-12]().

*   **Query Operators**: It translates configuration fields like `language` and `country` into GDELT-native query operators (`sourcelang:` and `sourcecountry:`) [src/scrapers/gdelt.py:69-74]().
*   **Time Windows**: It uses the `since` parameter to calculate a `startdatetime` in `YYYYMMDDHHMMSS` format, or uses a relative `timespan` (e.g., `24h`) if configured [src/scrapers/gdelt.py:83-90]().

Sources: [src/scrapers/gdelt.py:36-116](), [src/models.py:131-140]()

---

## Google News Scraper

The `GoogleNewsScraper` utilizes the key-less Google News RSS search endpoint [src/scrapers/google_news.py:3-7]().

*   **Localization**: Configured via `hl` (interface language), `gl` (geolocation), and `ceid` (search context) parameters [src/scrapers/google_news.py:81-87]().
*   **Time Operators**: For windows under 100 hours, it appends the `when:Nh` operator to the query. For longer windows, it falls back to the `after:YYYY-MM-DD` operator [src/scrapers/google_news.py:113-127]().
*   **Data Extraction**: It parses the RSS feed using `feedparser` and extracts the publisher name from the `source` attribute [src/scrapers/google_news.py:149-187]().

### News Scraper Data Flow
"GDELT and Google News to ContentItem Flow"
```mermaid
graph LR
    subgraph "External Sources"
        G_RSS["Google News RSS"]
        GD_API["GDELT DOC API"]
    end

    subgraph "Horizon Scrapers"
        GNS["GoogleNewsScraper"]
        GDS["GDELTScraper"]
    end

    subgraph "Data Normalization"
        CI["ContentItem"]
    end

    G_RSS -- "RSS XML" --> GNS
    GD_API -- "JSON Articles" --> GDS
    GNS -- "_entry_to_item()" --> CI
    GDS -- "_raw_to_item()" --> CI
    CI -- "published_at" --> ST["UTC Normalization"]
```
Sources: [src/scrapers/google_news.py:62-104](), [src/scrapers/gdelt.py:52-116]()

---

# Page: AI Processing Pipeline

# AI Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [src/ai/analyzer.py](src/ai/analyzer.py)
- [src/ai/client.py](src/ai/client.py)
- [src/ai/enricher.py](src/ai/enricher.py)
- [src/ai/prompting/enrichment.py](src/ai/prompting/enrichment.py)
- [src/ai/summarizer.py](src/ai/summarizer.py)
- [tests/test_enricher.py](tests/test_enricher.py)
- [tests/test_minimax_client.py](tests/test_minimax_client.py)

</details>



This page describes the three sequential AI stages that transform scraped `ContentItem` objects into a high-quality daily digest: **Content Analysis**, **Content Enrichment**, and **Daily Summary Generation**. It also explains the `AIClient` abstraction that decouples these stages from provider-specific SDKs and the **Processing Profiles** that drive all AI behavior.

For the broader pipeline context (fetching, deduplication, threshold filtering) see the [Content Pipeline](#4) page. For detailed coverage of each stage, see the child pages: [Content Analyzer and Classifier](#6.1), [Content Enricher](#6.2), [Daily Summarizer](#6.3), [AI Client and Providers](#6.4), [Processing Profiles](#6.5), and [Content Extractors](#6.6).

---

## How the AI Stages Fit In

The AI stages operate on `ContentItem` objects that have already passed through scraping and deduplication. Each stage reads from and writes back to the `ContentItem.processing` field, which holds a `ProcessingResult` object. The orchestrator sequences these stages.

**AI Stage Sequence Diagram**

```mermaid
flowchart LR
    subgraph INPUT["Input (from HorizonOrchestrator)"]
        ITEMS["List[ContentItem]\n(deduplicated,\nunfiltered)"]
    end

    subgraph STAGE1["Stage 1 · src/ai/analyzer.py"]
        ANA["ContentAnalyzer\n.analyze_batch()"]
        ANA_OUT["Populates item.processing.analysis\n(score, reason, summary, tags)"]
    end

    subgraph FILTER["Threshold Filter (orchestrator)"]
        FILT["Keep items where\nscore >= profile.threshold"]
    end

    subgraph STAGE2["Stage 2 · src/ai/enricher.py"]
        ENR["ContentEnricher\n.enrich_batch()"]
        ENR_OUT["Populates item.processing.artifacts\n(localized titles and blocks)"]
    end

    subgraph STAGE3["Stage 3 · src/ai/summarizer.py"]
        SUM["DailySummarizer\n.generate_summary()"]
        SUM_OUT["Returns: str\n(Markdown document)"]
    end

    ITEMS --> ANA --> ANA_OUT --> FILTER --> ENR --> ENR_OUT --> SUM --> SUM_OUT
```

Sources: [src/ai/analyzer.py:57-93](), [src/ai/enricher.py:181-215](), [src/ai/summarizer.py:210-245]()

---

## AIClient Abstraction

All AI stages use a shared `AIClient` interface defined in `src/ai/client.py`. This decouples pipeline logic from provider-specific SDKs. The factory function `create_ai_client` selects the correct concrete implementation at startup based on `AIConfig.provider`.

**AIClient Class Hierarchy**

```mermaid
classDiagram
    class AIClient {
        <<abstract>>
        +complete(system, user, temperature, max_tokens) str
    }
    class AnthropicClient {
        -client: AsyncAnthropic
        +complete(...) str
    }
    class OpenAIClient {
        -client: AsyncOpenAI
        +complete(...) str
    }
    class GeminiClient {
        -client: genai.Client
        +complete(...) str
    }
    class AzureOpenAIClient {
        -client: AsyncAzureOpenAI
        +complete(...) str
    }
    class ChainedAIClient {
        -clients: List[AIClient]
        +complete(...) str
    }

    AIClient <|-- AnthropicClient
    AIClient <|-- OpenAIClient
    AIClient <|-- GeminiClient
    AIClient <|-- AzureOpenAIClient
    AIClient <|-- ChainedAIClient
```

| Concrete Class | Provider(s) | SDK Used |
|---|---|---|
| `AnthropicClient` | `ANTHROPIC` | `anthropic.AsyncAnthropic` [src/ai/client.py:117-134]() |
| `OpenAIClient` | `OPENAI`, `DOUBAO`, `DEEPSEEK`, `ALI`, `MINIMAX`, `OLLAMA` | `openai.AsyncOpenAI` [src/ai/client.py:177-214]() |
| `GeminiClient` | `GEMINI` | `google.genai` [src/ai/client.py:410-427]() |
| `AzureOpenAIClient` | `AZURE` | `openai.AsyncAzureOpenAI` [src/ai/client.py:361-383]() |

The `ChainedAIClient` provides high availability by falling back to secondary providers if the primary one fails. `OpenAIClient` handles multiple Chinese providers by mapping them to their respective base URLs and managing specific model requirements like `max_completion_tokens` [src/ai/client.py:194-196]().

For details, see [AI Client and Providers](#6.4).

Sources: [src/ai/client.py:92-427]()

---

## Stage 1: Content Analysis and Classification

**Class**: `ContentAnalyzer` in `src/ai/analyzer.py`  
**Entry point**: `analyze_batch(items)`

Every `ContentItem` collected from scrapers passes through this stage. The analyzer processes items concurrently using an `asyncio.Semaphore` based on `analysis_concurrency` [src/ai/analyzer.py:59-60]().

1. **Classification**: `ContentClassifier` resolves which `LoadedProfile` should handle the item [src/ai/analyzer.py:105]().
2. **Content Sampling**: The content is split into main and comment sections and sampled to fit within the profile's `analysis_max_chars` limit [src/ai/analyzer.py:109-114]().
3. **Scoring**: The AI evaluates the item against the profile's specific scoring rubric [src/ai/analyzer.py:155-158]().
4. **Populating**: Results are stored in `item.processing.analysis` [src/ai/analyzer.py:180-185]().

For details, see [Content Analyzer and Classifier](#6.1).

Sources: [src/ai/analyzer.py:23-93](), [src/ai/classifier.py:16-40]()

---

## Stage 2: Content Enrichment

**Class**: `ContentEnricher` in `src/ai/enricher.py`  
**Entry point**: `enrich_batch(items)`

Only items meeting the profile's threshold reach this stage. It follows a tool-augmented generation (TAG) pattern:

1. **Tool Planning**: AI determines if external info (e.g., via `WebSearchTool`) is needed for specific profile blocks [src/ai/enricher.py:236-241]().
2. **Tool Execution**: The `ToolRegistry` executes requested searches [src/ai/enricher.py:245-246]().
3. **Segmented Generation**: AI generates bilingual `ContentArtifact` objects containing `ContentBlock` segments (e.g., "Summary", "Background") [src/ai/enricher.py:255-263]().

The results are stored in `item.processing.artifacts` keyed by language code [src/ai/enricher.py:277-280]().

For details, see [Content Enricher](#6.2).

Sources: [src/ai/enricher.py:113-280](), [src/ai/prompting/enrichment.py:25-50]()

---

## Stage 3: Daily Summary Generation

**Class**: `DailySummarizer` in `src/ai/summarizer.py`  
**Entry point**: `generate_summary(items, ...)`

The summarizer is a programmatic renderer that converts processed items into localized Markdown.

- **Grouping**: Items are grouped by their resolved profile [src/ai/summarizer.py:150-152]().
- **Formatting**: It applies **Pangu spacing** (inserting spaces between CJK and Latin characters) for readability [src/ai/summarizer.py:43-47]().
- **Artifact Resolution**: It selects the correct localized `ContentArtifact` generated during enrichment [src/ai/summarizer.py:170-174]().
- **Output**: Produces a full Markdown report with TOC, anchor links, and collapsible reference sections [src/ai/summarizer.py:258-295]().

For details, see [Daily Summarizer](#6.3).

Sources: [src/ai/summarizer.py:118-245]()

---

## Processing Profiles

The entire AI behavior is governed by **Processing Profiles** stored in `profiles/`. Each profile consists of:
- `profile.json`: Metadata, threshold, and block definitions [src/processing/profiles.py:22-42]().
- `match.md`: Rules for the `ContentClassifier`.
- `analysis.md`: Scoring rubric and system instructions for the `ContentAnalyzer`.
- `enrichment.md`: Instructions for the `ContentEnricher`.

The `ProfileRegistry` manages these at runtime, ensuring every item is processed according to its specific domain (e.g., `tech-news` vs `finance-news`) [src/processing/profiles.py:90-110]().

For details, see [Processing Profiles](#6.5).

Sources: [src/processing/profiles.py:12-140]()

---

## End-to-End Data Flow Through ContentItem

The diagram below maps which code entities populate specific fields within the `ContentItem` model.

```mermaid
flowchart LR
    subgraph SCRAPER["Scrapers (src/scrapers/)"]
        RAW["ContentItem\n.id, .title, .url\n.content, .source_type"]
    end

    subgraph ANA["ContentAnalyzer\n(src/ai/analyzer.py)"]
        PR["item.processing: ProcessingResult"]
        A1["PR.analysis: ContentAnalysis\n(score, summary, tags)"]
        A2["PR.classification: ClassificationResult\n(profile, method)"]
    end

    subgraph ENR["ContentEnricher\n(src/ai/enricher.py)"]
        E1["PR.artifacts: Dict[str, ContentArtifact]\n(title, blocks)"]
    end

    subgraph SUM["DailySummarizer\n(src/ai/summarizer.py)"]
        S1["generate_summary()\n→ Markdown String"]
    end

    RAW --> ANA
    ANA --> ENR
    ENR --> SUM
```

Sources: [src/models.py:225-265](), [src/ai/analyzer.py:179-185](), [src/ai/enricher.py:277-280]()

---

# Page: Content Analyzer and Classifier

# Content Analyzer and Classifier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [src/ai/analyzer.py](src/ai/analyzer.py)
- [src/ai/classifier.py](src/ai/classifier.py)
- [src/ai/client.py](src/ai/client.py)
- [src/ai/prompting/classification.py](src/ai/prompting/classification.py)
- [src/processing/content.py](src/processing/content.py)
- [tests/test_analyzer.py](tests/test_analyzer.py)
- [tests/test_classifier.py](tests/test_classifier.py)
- [tests/test_minimax_client.py](tests/test_minimax_client.py)

</details>



This page documents the `ContentAnalyzer` class ([src/ai/analyzer.py:23-223]()) and the `ContentClassifier` class ([src/ai/classifier.py:25-135]()). These components form the core of the AI-driven evaluation pipeline, responsible for routing content to appropriate profiles and performing detailed qualitative analysis.

---

## Content Classifier

The `ContentClassifier` is responsible for mapping a `ContentItem` to a `LoadedProfile`. It supports both explicit overrides and AI-driven classification.

### Resolution Logic

The `resolve()` method ([src/ai/classifier.py:32-98]()) determines the profile using the following priority:

1.  **Source Override:** If `item.profile` is a string and not `"auto"`, it fetches that specific profile. The method is recorded as `source_override` ([src/ai/classifier.py:51-56]()).
2.  **AI Match:** If `item.profile` is `"auto"` or a list of candidate IDs, it invokes the AI to choose the best fit. The method is recorded as `ai_match` ([src/ai/classifier.py:68-75]()).
3.  **Fallback:** If classification fails, it defaults to the `default_profile` specified in the registry ([src/ai/classifier.py:77-95]()).

### Profile Candidate Restriction
If `item.profile` is a list (e.g., `["tech-news", "finance-news"]`), the AI's choices are restricted to that subset ([src/ai/classifier.py:100-112]()). The `_classify` method then filters the profile catalog in the prompt to only show these candidates ([src/ai/prompting/classification.py:17-28]()).

### Classification Storage
Results are stored in `item.processing.classification`, a `ClassificationResult` model ([src/ai/classifier.py:97-98]()). If a profile change is detected during a re-run, existing analysis and artifacts are cleared to ensure consistency ([src/ai/classifier.py:60-64]()).

Sources: [src/ai/classifier.py:25-135](), [src/ai/prompting/classification.py:8-46]()

---

## Content Analyzer

`ContentAnalyzer` operates at **Stage 3** of the pipeline. It scores items, generates summaries, and extracts tags based on the rubric defined in the item's assigned profile.

### Batch Processing with Concurrency
The `analyze_batch` method ([src/ai/analyzer.py:57-93]()) manages high-throughput processing:
- **asyncio.Semaphore:** Limits active AI requests based on `analysis_concurrency` ([src/ai/analyzer.py:60-63]()).
- **Throttling:** Introduces an optional `throttle_sec` delay between items to respect provider rate limits ([src/ai/analyzer.py:74-75]()).
- **Progress Tracking:** Uses `rich.progress.Progress` to display a real-time status bar ([src/ai/analyzer.py:79-91]()).

### Content Sampling and Splitting
To stay within context window limits while preserving information density, the analyzer uses `split_content` and `select_content` ([src/processing/content.py:16-60]()):

- **Splitting:** Separates the main article body from community comments using the `--- Top Comments ---` marker ([src/processing/content.py:22]()).
- **Sampling:** Profiles can specify `prefix` (simple truncation) or `head-middle-tail` sampling. The latter extracts the beginning, middle, and end of long articles to capture conclusions ([src/processing/content.py:35-60]()).

### Input Sections
The analyzer assembles two primary sections for the prompt ([src/ai/analyzer.py:109-152]()):
1.  **Content Section:** The sampled article text.
2.  **Discussion Section:** Combines community comments (up to 1500 chars) and engagement metrics (likes, retweets, views, etc.) from `item.metadata`.

Sources: [src/ai/analyzer.py:57-152](), [src/processing/content.py:1-61]()

---

## Data Flow and Entity Mapping

The following diagrams illustrate the transition from raw fetched data to structured AI analysis results.

**Processing Logic Flow:**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        P1["System Prompt\n(from profile.analysis_prompt)"]
        P2["User Prompt\n(Title + Sampled Content + Metadata)"]
    end

    subgraph "Code Entity Space"
        CI["ContentItem"]
        CA["ContentAnalyzer._analyze_item"]
        CCL["ContentClassifier.resolve"]
        PR["ProcessingResult"]
        CAN["ContentAnalysis"]
    end

    CI --> CCL
    CCL --> CA
    P1 & P2 --> CA
    CA -->|parse_json_response| CAN
    CAN --> PR
    PR -->|updates| CI
```
Sources: [src/ai/analyzer.py:99-163](), [src/ai/classifier.py:32-98]()

**Internal Analysis Pipeline:**
```mermaid
flowchart LR
    Item["ContentItem"] --> Split["split_content\n(src/processing/content.py)"]
    Split --> Sample["select_content\n(Sampling: head-middle-tail)"]
    Sample --> AI["AIClient.complete\n(src/ai/client.py)"]
    AI --> Parse["parse_json_response\n(src/ai/utils.py)"]
    Parse --> Validate["_validate_analysis_response\n(src/ai/analyzer.py)"]
    Validate -->|Success| Save["Populate item.processing.analysis"]
    Validate -->|Failure| Repair["Repair Attempt\n(temp=0)"]
```
Sources: [src/ai/analyzer.py:155-171](), [src/processing/content.py:26-60]()

---

## Response Parsing and Repair

The analyzer expects a JSON response matching the `ContentAnalysis` schema.

### JSON Parsing
It uses `parse_json_response` to extract JSON even if the AI includes conversational filler ([src/ai/analyzer.py:38-43]()). 

### Repair Mechanism
If the initial response fails validation (e.g., score out of range or invalid JSON), the analyzer performs **one repair attempt** ([src/ai/analyzer.py:161-171]()). It sends the previous failure back to the AI with `temperature=0` and an explicit instruction to fix the output contract.

### Retry Decorator
The `_analyze_item` method is protected by a `tenacity` retry strategy to handle transient network or API errors:
- **Attempts:** 3
- **Wait:** Exponential backoff (2s to 10s)

Sources: [src/ai/analyzer.py:95-98](), [src/ai/analyzer.py:161-182]()

---

## Key Fields Mapping

| AI JSON Key | `ContentItem.processing.analysis` Field | Purpose |
| :--- | :--- | :--- |
| `score` | `score` | Numerical importance (0-10) for filtering. |
| `reason` | `reason` | Brief justification for the assigned score. |
| `summary` | `summary` | A concise, one-sentence summary of the item. |
| `tags` | `tags` | Categorical labels for grouping and search. |

Sources: [src/ai/analyzer.py:149-162](), [src/models.py:100-110]()

---

# Page: Content Enricher

# Content Enricher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ai/enricher.py](src/ai/enricher.py)
- [src/ai/prompting/enrichment.py](src/ai/prompting/enrichment.py)
- [src/processing/tools.py](src/processing/tools.py)
- [tests/test_enricher.py](tests/test_enricher.py)

</details>



The `ContentEnricher` in [src/ai/enricher.py]() is the most complex stage of the AI pipeline. It transforms high-scoring `ContentItem` objects into deep, multi-section reports by executing a three-step tool-augmented generation (TAG) loop. It uses profile-specific instructions to plan tool usage, execute external searches via the `ToolRegistry`, and synthesize bilingual artifacts with verified source citations.

---

## Architecture and Data Flow

The enricher bridges the gap between raw scraped content and the final structured summary. It uses `Processing Profiles` (see [6.5]()) to determine which sections (blocks) to generate and which tools are permitted for each section.

**System Entity Mapping: Natural Language Space to Code Space**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        P["Processing Profile"]
        T["External Tools"]
        B["Content Blocks"]
        A["Bilingual Artifact"]
    end

    subgraph "Code Entity Space (src/ai/enricher.py)"
        LP["LoadedProfile [src/processing/profiles.py]"]
        TR["ToolRegistry [src/processing/tools.py]"]
        GB["GeneratedBlock (Pydantic)"]
        GA["GeneratedArtifact (Pydantic)"]
        CE["ContentEnricher class"]
    end

    P -.-> LP
    T -.-> TR
    B -.-> GB
    A -.-> GA
    CE --> LP
    CE --> TR
```
Sources: [src/ai/enricher.py:113-128](), [src/processing/profiles.py:25-40](), [src/processing/tools.py:44-48]()

---

## The Enrichment Pipeline

For each `ContentItem`, the `ContentEnricher` executes a sequential three-step process. This process is managed by `_enrich_item` [src/ai/enricher.py:221-231]().

### Step 1: Tool Planning
The AI analyzes the item content and the profile's block definitions to decide if external information is needed. It uses `tool_planning_prompt` [src/ai/prompting/enrichment.py:25-50]() to request specific tools (e.g., `web_search`) for specific blocks (e.g., `background`).
- **Constraint**: Maximum of 3 tool requests per item [src/ai/prompting/enrichment.py:9]().
- **Constraint**: Tools must be allowlisted for the specific block in the profile [src/ai/enricher.py:131-140]().

### Step 2: Tool Execution
The `ToolRegistry` [src/processing/tools.py:44-71]() executes the requested tools. Currently, the primary tool is `WebSearchTool`, which uses `ddgs` (DuckDuckGo Search) [src/processing/tools.py:21-41](). Results are returned as `ToolResult` objects containing snippets and URLs [src/processing/tools.py:13-19]().

### Step 3: Segmented Generation
The enricher generates content in two phases to ensure grounding:
1.  **Base Blocks**: Blocks that do not use tools (e.g., "Summary") are generated using the source item content [src/ai/enricher.py:265-274]().
2.  **Enriched Blocks**: Blocks that requested tools are generated one-by-one, with the specific `ToolResult` context injected into the prompt [src/ai/enricher.py:281-300]().

**Data Flow: Per-Item Enrichment Loop**

```mermaid
sequenceDiagram
    participant CE as ContentEnricher
    participant AI as AIClient
    participant TR as ToolRegistry
    participant CI as ContentItem.processing

    CE->>AI: tool_planning_prompt (item + profile)
    AI-->>CE: ToolPlan (List[ToolRequest])
    
    loop for each ToolRequest
        CE->>TR: execute(tool, arguments)
        TR-->>CE: ToolResult (list of web snippets)
    end

    CE->>AI: artifact_prompt (Base Blocks)
    AI-->>CE: GeneratedArtifact (Title + Blocks)
    
    loop for each Enriched Block
        CE->>AI: block_prompt (ToolResult context)
        AI-->>CE: GeneratedBlock
    end

    CE->>CI: Save to artifacts[lang]
```
Sources: [src/ai/enricher.py:221-320](), [src/ai/prompting/enrichment.py:53-138]()

---

## Data Contracts and Validation

The enricher uses Pydantic models to strictly enforce the structure of AI responses.

### GeneratedArtifact & GeneratedBlock
These models ensure that the AI provides non-empty titles and content [src/ai/enricher.py:51-75]().
- **Bilingual Support**: The `enrich_batch` method iterates over all configured `languages` (e.g., `["en", "zh"]`), generating a separate `ContentArtifact` for each [src/ai/enricher.py:222-226]().
- **Storage**: Results are stored in `item.processing.artifacts`, keyed by language code [src/ai/enricher.py:317-318]().

### Source Reference Expansion
The AI cites tool results using temporary IDs like `tool-1-1`. The enricher validates these citations against the actual `ToolResult` data and expands them into full `ArtifactSource` objects (containing `url` and `title`) [src/ai/enricher.py:335-360]().

### Grounding Rules
The `GROUNDING_RULES` constant [src/ai/prompting/enrichment.py:11-16]() is injected into every generation prompt to ensure the AI:
- Treats the source item as the primary account.
- Uses tool results only as supporting context.
- Cites only the supplied tool result IDs.

---

## Technical Implementation Details

### Concurrency and Retries
- **Concurrency**: Managed via `asyncio.Semaphore`. The limit is defined by `enrichment_concurrency` in the AI config (default 1) [src/ai/enricher.py:142-144, 182]().
- **Retries**: The `_complete` method uses `tenacity` to retry AI calls up to 3 times with exponential backoff [src/ai/enricher.py:146-148]().
- **Self-Correction**: If an AI response fails Pydantic validation, the `_complete_model` method automatically retries once, appending the validation error to the prompt to guide the AI [src/ai/enricher.py:150-179]().

### Tool Registry and Web Search
The `ToolRegistry` provides an extensible interface for tools. The `WebSearchTool` performs asynchronous DuckDuckGo searches [src/processing/tools.py:21-41]().

| Tool Name | Implementation Class | External Dependency | Purpose |
| :--- | :--- | :--- | :--- |
| `web_search` | `WebSearchTool` | `ddgs` (DuckDuckGo) | Fetching background context for entities. |

Sources: [src/processing/tools.py:21-48]()

### Batch Execution
The `enrich_batch` method [src/ai/enricher.py:181-218]() processes a list of items. It provides a `rich.progress` bar to track status and returns an `EnrichmentBatchResult` summarizing successes and failures [src/ai/enricher.py:87-111]().

Sources: [src/ai/enricher.py:181-218](), [src/ai/enricher.py:87-111]()

---

# Page: Daily Summarizer

# Daily Summarizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ai/summarizer.py](src/ai/summarizer.py)
- [tests/test_summarizer.py](tests/test_summarizer.py)

</details>



The `DailySummarizer` in [src/ai/summarizer.py:118]() represents the final stage of the AI processing pipeline. Its responsibility is to take a list of already-scored and already-enriched `ContentItem` objects and render them into structured Markdown strings. It also provides specialized methods for webhook-compatible content formatting. It does **not** call any AI provider; all AI analysis is completed before this stage runs.

For the preceding stages that produce the inputs to this component, see [Content Analyzer](6.1) and [Content Enricher](6.2). For how `DailySummarizer` is invoked within the broader pipeline, see [Orchestrator](4.1).

---

## Internal Data Models (Views)

To facilitate clean rendering, `DailySummarizer` uses three internal frozen dataclasses to organize items before string construction:

| Class | Description |
|---|---|
| `SummaryItemView` | A wrapper for `ContentItem` containing its display index, global index, anchor ID, and localized title [src/ai/summarizer.py:94-103](). |
| `SummaryGroupView` | Groups `SummaryItemView` objects by their assigned profile (e.g., "tech-news") [src/ai/summarizer.py:105-110](). |
| `DailySummaryView` | The top-level container holding all groups and the total item count [src/ai/summarizer.py:112-116](). |

Sources: [src/ai/summarizer.py:94-116]()

---

## `generate_summary` — Method Signature and Parameters

[src/ai/summarizer.py:210-255]()

```python
async def generate_summary(
    self,
    items: List[ContentItem],
    date: str,
    total_fetched: int,
    language: str = "en",
) -> str:
```

| Parameter | Type | Notes |
|---|---|---|
| `items` | `List[ContentItem]` | Already filtered, enriched, and sorted items. |
| `date` | `str` | Injected by the orchestrator; format `YYYY-MM-DD`. |
| `total_fetched` | `int` | Total count before filtering; used for the subtitle [src/ai/summarizer.py:214](). |
| `language` | `str` | Selects the `LABELS` locale and localized artifacts [src/ai/summarizer.py:215](). |

The method is `async` for consistency with the pipeline, though it performs synchronous string manipulation internally. It first calls `build_view` to group items by profile [src/ai/summarizer.py:217]().

Sources: [src/ai/summarizer.py:210-255]()

---

## Markdown Output Structure

The output document follows a strict Markdown hierarchy, now organized by **Processing Profiles**.

**Diagram: Output Document Structure**

```mermaid
flowchart TD
    DS["DailySummarizer.generate_summary()"]
    BV["build_view()"]
    
    subgraph "Markdown Document"
        H["Header block\n# Horizon Daily - {date}\n> {labels.selected_items}"]
        SEP1["--- separator"]
        TOC["Table of Contents\n(Grouped by Profile)\n1. [Title](#anchor) ⭐️ score"]
        SEP2["--- separator"]
        G1["## Profile Name (e.g. Tech News)"]
        ITEMS["Item sections\n(Produced by _format_item() calls)"]
    end

    DS --> BV
    BV --> H
    H --> SEP1
    SEP1 --> TOC
    TOC --> SEP2
    SEP2 --> G1
    G1 --> ITEMS

    EMPTY["_generate_empty_summary()\n(Fallback diagnostic text)"]
    DS -->|"items is empty"| EMPTY
```

Sources: [src/ai/summarizer.py:217-255](), [src/ai/summarizer.py:145-203]()

### Profile Grouping and Ordering
Items are grouped by their `classification.profile` [src/ai/summarizer.py:130-134](). If a `profile_order` is provided in the constructor, groups are sorted accordingly [src/ai/summarizer.py:155-163](). Profile names are resolved via `profile_names` mapping or fallback to a titled version of the ID [src/ai/summarizer.py:135-143]().

---

## `_format_item` — Detailed Rendering

[src/ai/summarizer.py:311-385]()

This method assembles a single `ContentItem` into a Markdown section, resolving localized artifacts produced by the [Content Enricher](6.2).

**Diagram: Field Resolution and Output Sequence**

```mermaid
flowchart TD
    CI["ContentItem (src/models.py)"]
    CA["ContentArtifact (localized)"]

    subgraph "Field Resolution Logic"
        T["title: Artifact.title -> item.title"]
        PB["Primary Block: The 'Summary' block"]
        EB["Enriched Blocks: Background, Discussion, etc."]
        SRC["references: Artifact.sources (validated citations)"]
    end

    subgraph "Markdown Section Output"
        A1["<a id='item-profile-N'></a> Anchor"]
        A2["### [title](url) ⭐️ score/10"]
        A3["Primary Block Content"]
        A4["Source Line (Source · Author · Date)"]
        A5["Enriched Blocks (## Heading + Content)"]
        A6["<details> References (HTML)"]
        A7["**Tags**: #tag1, #tag2"]
        A8["--- separator"]
    end

    CI --> CA
    CA --> T & PB & EB & SRC
    T --> A2
    PB --> A3
    EB --> A5
    SRC --> A6
```

Sources: [src/ai/summarizer.py:311-385](), [src/models.py:108-124]()

### Localized Artifact Resolution
The summarizer attempts to find a `ContentArtifact` matching the requested `language` [src/ai/summarizer.py:316-321](). If found, it uses the artifact's title and blocks; otherwise, it falls back to raw item fields [src/ai/summarizer.py:323-328]().

### Pangu CJK Spacing
If `language == "zh"`, the `_pangu` function is applied to the title and all block content [src/ai/summarizer.py:330-332](). This module-level utility inserts spaces between CJK characters and ASCII letters/digits [src/ai/summarizer.py:43-47]().

### Source Line and References
- **Source Line**: Parts are joined by ` · ` [src/ai/summarizer.py:344-365](). It includes the source type, author (or feed name/subreddit), and a localized timestamp. If a `discussion_url` exists and is distinct from the main URL, a `[Discussion]` link is appended [src/ai/summarizer.py:361-364]().
- **HTML Details**: If the artifact contains sources, they are rendered inside an HTML `<details>` element with a localized "References" summary [src/ai/summarizer.py:372-378]().
- **Tags**: AI-generated tags are formatted as a comma-separated list of inline code blocks prefixed with `#` [src/ai/summarizer.py:380-384]().

---

## Webhook-Oriented Methods

`DailySummarizer` provides methods tailored for delivery via chat platforms where message size is limited.

### `generate_webhook_overview`
Generates a compact list of titles and URLs with scores [src/ai/summarizer.py:257-290]().
- Used for "Summary" mode webhooks.
- Items are still grouped by profile [src/ai/summarizer.py:269]().
- Titles are cleaned of square brackets to prevent Markdown link corruption [src/ai/summarizer.py:284]().

### `generate_webhook_item`
Renders a single `ContentItem` as a standalone message [src/ai/summarizer.py:292-309]().
- Adds an "Item X/Y" prefix [src/ai/summarizer.py:304]().
- Used in `summary_and_items` webhook delivery modes.

Sources: [src/ai/summarizer.py:257-309](), [tests/test_summarizer.py:63-140]()

---

## Empty Summary Fallback

[src/ai/summarizer.py:387-393]()

If no items are provided (e.g., all items scored below the threshold), `_generate_empty_summary` is triggered.
- It provides a diagnostic block suggesting the user check their threshold or source expansion [src/ai/summarizer.py:58-69]().
- It preserves the header so the user knows the system ran successfully but found no "important" news [src/ai/summarizer.py:389]().

Sources: [src/ai/summarizer.py:50-91](), [src/ai/summarizer.py:387-393]()

---

# Page: AI Client and Providers

# AI Client and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [src/_file_utils.py](src/_file_utils.py)
- [src/ai/analyzer.py](src/ai/analyzer.py)
- [src/ai/client.py](src/ai/client.py)
- [tests/test_azure_client.py](tests/test_azure_client.py)
- [tests/test_chained_client.py](tests/test_chained_client.py)
- [tests/test_fetch_reporting.py](tests/test_fetch_reporting.py)
- [tests/test_minimax_client.py](tests/test_minimax_client.py)

</details>



This page documents the provider abstraction layer in `src/ai/client.py`: the `AIClient` abstract interface, the `create_ai_client` factory function, and the concrete client implementations. This layer is shared by all three AI pipeline stages — for details on how each stage uses the client, see the [Content Analyzer](6.1), [Content Enricher](6.2), and [Daily Summarizer](6.3) pages.

---

## Overview

All AI calls in Horizon flow through a single abstract interface, `AIClient`. This isolates the three pipeline components (`ContentAnalyzer`, `ContentEnricher`, `DailySummarizer`) from provider-specific SDK differences. The active provider is selected once at startup by `create_ai_client`, which reads the `ai` block from `config.json`.

**Component diagram: client abstraction**

```mermaid
flowchart TD
    CONFIG["\"data/config.json\n(ai.provider field)\""]
    FACTORY["\"create_ai_client(config: AIConfig)\nsrc/ai/client.py:446\""]
    ABC["\"AIClient (ABC)\n.complete(system, user, ...) -> str\nsrc/ai/client.py:92\""]

    ANTC["\"AnthropicClient\nsrc/ai/client.py:117\""]
    OAIC["\"OpenAIClient\nsrc/ai/client.py:177\""]
    AZC["\"AzureOpenAIClient\nsrc/ai/client.py:328\""]
    GEMC["\"GeminiClient\nsrc/ai/client.py:483\""]
    CHAIN["\"ChainedAIClient\nsrc/ai/client.py:382\""]

    ANT["\"Anthropic API\n(AsyncAnthropic)\""]
    OAI["\"OpenAI-compatible API\n(AsyncOpenAI)\""]
    AZ["\"Azure OpenAI API\n(AsyncAzureOpenAI)\""]
    GEM["\"Google Gemini API\n(genai.Client)\""]

    CONFIG --> FACTORY
    FACTORY -->|"provider_chain exists"| CHAIN
    FACTORY -->|"AIProvider.ANTHROPIC"| ANTC
    FACTORY -->|"AIProvider.OPENAI\nor AIProvider.DEEPSEEK\nor AIProvider.OLLAMA"| OAIC
    FACTORY -->|"AIProvider.AZURE"| AZC
    FACTORY -->|"AIProvider.GEMINI"| GEMC

    ANTC -.->|"implements"| ABC
    OAIC -.->|"implements"| ABC
    AZC -.->|"implements"| ABC
    GEMC -.->|"implements"| ABC
    CHAIN -.->|"implements"| ABC

    ANTC --> ANT
    OAIC --> OAI
    AZC --> AZ
    GEMC --> GEM
```

Sources: [src/ai/client.py:92-525]()

---

## AIClient Abstract Interface

`AIClient` is defined in [src/ai/client.py:92-114]() as an abstract base class with a single abstract method:

```python
@abstractmethod
async def complete(
    self,
    system: str,
    user: str,
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
) -> str:
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `system` | `str` | System prompt defining model behavior |
| `user` | `str` | User prompt containing content to process |
| `temperature` | `Optional[float]` | Sampling temperature override (defaults to config) |
| `max_tokens` | `Optional[int]` | Maximum tokens override (defaults to config) |

Sources: [src/ai/client.py:92-114]()

---

## Factory Function: `create_ai_client`

`create_ai_client` ([src/ai/client.py:446-480]()) takes an `AIConfig` instance and returns the correct `AIClient` subclass. 

### High Availability with `provider_chain`
If the `provider_chain` string is present in the configuration (e.g., `"openai,anthropic,ollama"`), the factory invokes `_create_chained_client` [src/ai/client.py:448-450](), which returns a `ChainedAIClient`. This client manages automatic failover between providers if the primary one fails.

### Provider Selection
Provider selection uses the `AIProvider` enum:

| `AIProvider` enum value | Concrete class returned |
|------------------------|------------------------|
| `AIProvider.ANTHROPIC` | `AnthropicClient` |
| `AIProvider.OPENAI`, `DEEPSEEK`, `DOUBAO`, `MINIMAX`, `ALI`, `OLLAMA` | `OpenAIClient` |
| `AIProvider.AZURE` | `AzureOpenAIClient` |
| `AIProvider.GEMINI` | `GeminiClient` |

Sources: [src/ai/client.py:446-480](), [src/ai/client.py:452-474]()

---

## Concrete Implementations

### AnthropicClient
Wraps `anthropic.AsyncAnthropic` [src/ai/client.py:134](). It passes the `system` prompt as a top-level parameter to `client.messages.create()` [src/ai/client.py:164](). Token usage is tracked via `record_usage` [src/ai/client.py:169-173]().

### OpenAIClient
Handles multiple providers including DeepSeek, MiniMax, and Ollama [src/ai/client.py:177](). 
- **Ollama Support**: If the provider is `ollama`, it defaults to `http://localhost:11434/v1` and uses a dummy API key `"no_key"` if none is provided [src/ai/client.py:206-214](). Base URLs are normalized via `_normalize_ollama_base_url` [src/ai/client.py:83-89]().
- **Temperature Fallback**: Some models reject the `temperature` parameter. The client catches 400 errors, detects if temperature is unsupported, and retries without it [src/ai/client.py:314-325]().
- **MiniMax Specifics**: Clamps temperature to `(0, 1]` [src/ai/client.py:192](), [src/ai/client.py:284-285]() and disables `response_format` [src/ai/client.py:189]().

### AzureOpenAIClient
Extends `OpenAIClient` but uses `AsyncAzureOpenAI` [src/ai/client.py:328](). 
- **Token Parameter Negotiation**: Newer models (o1, o3, o4, gpt-5) require `max_completion_tokens` instead of `max_tokens` [src/ai/client.py:196](). The client detects these by model prefix [src/ai/client.py:222-225]() or by catching a specific `RuntimeError` during completion and retrying [src/ai/client.py:301-312]().

### GeminiClient
Wraps `google.genai.Client` [src/ai/client.py:483](). It uses the `aio` (async) namespace for generation [src/ai/client.py:517](). It maps generic `max_tokens` to Gemini's `max_output_tokens` [src/ai/client.py:521]().

Sources: [src/ai/client.py:117-525](), [tests/test_azure_client.py:62-98]()

---

## ChainedAIClient and Fallback Mechanism

The `ChainedAIClient` [src/ai/client.py:382]() implements a sequential fallback strategy for high availability.

### Data Flow: Provider Fallback

```mermaid
sequenceDiagram
    participant ORCH as "HorizonOrchestrator"
    participant CHAIN as "ChainedAIClient"
    participant C1 as "Primary Client (e.g. OpenAI)"
    participant C2 as "Secondary Client (e.g. Anthropic)"

    ORCH->>CHAIN: "complete(system, user)"
    CHAIN->>C1: "complete(...)"
    alt "C1 Success"
        C1-->>CHAIN: "Result text"
        CHAIN-->>ORCH: "Result text"
    else "C1 Retryable Error (429, 503, Quota)"
        CHAIN->>CHAIN: "_should_fallback(error)"
        CHAIN->>C2: "Lazy instantiate & complete(...)"
        C2-->>CHAIN: "Result text"
        CHAIN-->>ORCH: "Result text"
    end
```

### Fallback Logic
- **Lazy Initialization**: Downstream clients in the chain are only instantiated if a fallback is actually triggered [src/ai/client.py:408]().
- **Retryable Errors**: Fallback is triggered by rate limits (429), quota exhaustion (403), server errors (502, 503, 504), or empty responses [src/ai/client.py:430-444]().
- **Non-Retryable Errors**: Validation errors (e.g., JSON schema mismatch) do not trigger fallback and are raised immediately [src/ai/client.py:414-415]().

Sources: [src/ai/client.py:382-444](), [tests/test_chained_client.py:50-160]()

---

## Token Usage Tracking

All clients call `record_usage()` from `src/ai/tokens.py` to track operational costs.

| Client | Implementation | Source |
|--------|----------------|--------|
| **Anthropic** | `input_tokens`, `output_tokens` | [src/ai/client.py:169-173]() |
| **OpenAI/Azure** | `prompt_tokens`, `completion_tokens` | [src/ai/client.py:274-278]() |
| **Gemini** | `prompt_token_count`, `candidates_token_count` | [src/ai/client.py:522-525]() |

---

## API Key Loading and Runtime Configuration

Every client constructor calls `_resolve_api_key` to fetch credentials from the environment [src/ai/client.py:42-48]().

| Feature | Implementation Detail |
|---------|-----------------------|
| **API Key Indirection** | Config stores the *name* of the env var (e.g., `OPENAI_API_KEY`), not the key itself [src/ai/client.py:43](). |
| **Safety Checks** | `_looks_like_api_key_value` prevents users from accidentally putting raw keys in `config.json` [src/ai/client.py:77-81](). |
| **Default Env Vars** | Default mappings exist for all major providers (e.g., `ANTHROPIC_API_KEY`) [src/ai/client.py:30-39](). |

Sources: [src/ai/client.py:42-81](), [src/ai/client.py:128](), [src/ai/client.py:207]()

---

# Page: Processing Profiles

# Processing Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/config.github.json](data/config.github.json)
- [docs/profiles.md](docs/profiles.md)
- [docs/scoring.md](docs/scoring.md)
- [profiles/finance-news/analysis.md](profiles/finance-news/analysis.md)
- [profiles/finance-news/enrichment.md](profiles/finance-news/enrichment.md)
- [profiles/finance-news/match.md](profiles/finance-news/match.md)
- [profiles/finance-news/profile.json](profiles/finance-news/profile.json)
- [profiles/tech-blog/profile.json](profiles/tech-blog/profile.json)
- [profiles/tech-news/enrichment.md](profiles/tech-news/enrichment.md)
- [profiles/tech-news/profile.json](profiles/tech-news/profile.json)
- [src/ai/classifier.py](src/ai/classifier.py)
- [src/ai/prompting/analysis.py](src/ai/prompting/analysis.py)
- [src/ai/prompting/classification.py](src/ai/prompting/classification.py)
- [src/processing/profiles.py](src/processing/profiles.py)
- [tests/test_classifier.py](tests/test_classifier.py)
- [tests/test_profiles.py](tests/test_profiles.py)

</details>



Processing profiles are the core editorial mechanism of Horizon. They define how different domains of content—such as technical news, long-form engineering blogs, or financial reports—are matched, analyzed, enriched, and rendered. By separating editorial logic (profiles) from runtime preferences (thresholds, deduplication), Horizon allows for stable, reusable content policies.

## Profile Architecture

A profile is defined by a four-file layout stored in a directory named after the profile ID (e.g., `profiles/tech-news/`).

### Directory Layout
- `profile.json`: The technical contract defining the profile schema, input budgets, and output blocks [docs/profiles.md:35-35]().
- `match.md`: Natural language instructions for the `ContentClassifier` to determine if an item belongs to this profile [docs/profiles.md:36-36]().
- `analysis.md`: The scoring rubric and first-pass analysis instructions used by the `ContentAnalyzer` [docs/profiles.md:37-37]().
- `enrichment.md`: Writing guidelines and role definitions for the `ContentEnricher` to produce final localized content [docs/profiles.md:38-38]().

### Data Flow and Schema
The system uses Pydantic models to enforce the profile structure. The `ProfileRegistry` loads these into `LoadedProfile` objects.

```mermaid
classDiagram
    class ProfileDefinition {
        +str id
        +str name
        +dict display_names
        +str match
        +str analysis
        +ProfileContent content
        +ProfileEnrichment enrichment
    }
    class ProfileBlock {
        +str id
        +str type
        +list~str~ tools
        +bool optional
        +bool primary
    }
    class ProfileContent {
        +int analysis_max_chars
        +int enrichment_max_chars
        +str sampling
    }
    class LoadedProfile {
        +ProfileDefinition definition
        +str match_prompt
        +str analysis_prompt
        +str enrichment_prompt
    }
    ProfileDefinition *-- ProfileContent
    ProfileDefinition *-- ProfileEnrichment
    ProfileEnrichment *-- ProfileBlock
    LoadedProfile o-- ProfileDefinition
```
Sources: [src/processing/profiles.py:13-73](), [docs/profiles.md:119-158]()

## Profile Registry and Discovery

The `ProfileRegistry` class manages the lifecycle of profiles. It discovers profiles by scanning the `profiles_dir` (configured in `config.json`) for `profile.json` files [src/processing/profiles.py:102-105]().

### Key Logic
- **Discovery**: Profiles are loaded from the configured directory. If the directory is the default `profiles` and is empty, the system falls back to internal `BUILTIN_PROFILES_DIR` [src/processing/profiles.py:95-100]().
- **Validation**: The registry ensures all prompt paths remain within the profile's directory [src/processing/profiles.py:123-125]() and that the `default_profile` exists [src/processing/profiles.py:78-79]().
- **Source Routing**: `validate_source_references` checks that any explicit profile IDs in the source configuration are valid [src/processing/profiles.py:134-159]().

Sources: [src/processing/profiles.py:74-120](), [docs/profiles.md:95-117]()

## Built-in Profiles

Horizon includes three standard profiles designed for high-signal technical and financial monitoring.

| Profile | Purpose | Scoring Focus | Enrichment Blocks |
| :--- | :--- | :--- | :--- |
| `tech-news` | Industry developments, releases, and incidents | Novelty, technical depth, and impact | `summary` (primary), `background`, `impact`, `community_discussion` |
| `tech-blog` | Engineering deep-dives and tutorials | Educational value and technical rigor | `background`, `solution`, `takeaway` |
| `finance-news` | Macroeconomics and market-moving news | Materiality and decision-relevance | `summary` (primary), `background`, `impact` |

Sources: [docs/profiles.md:40-59](), [profiles/tech-news/profile.json:1-37](), [profiles/tech-blog/profile.json:1-35](), [profiles/finance-news/profile.json:1-36]()

## Runtime Configuration (`profile_settings`)

While profiles define *how* to process, `profile_settings` in `config.json` defines *user-specific* constraints for those profiles.

- `threshold`: A 0-10 float. Items scoring below this are filtered out [docs/scoring.md:58-66]().
- `topic_dedup`: A boolean determining if semantic topic deduplication should be applied to items in this profile [data/config.github.json:20-33]().

Sources: [data/config.github.json:20-33](), [docs/scoring.md:52-86]()

## Prompting System

The system uses specific prompting modules to bridge the gap between profile Markdown files and AI requests.

### Classification Prompts
- `classification_system_prompt()`: Sets the role of a router [src/ai/prompting/classification.py:8-11]().
- `classification_user_prompt()`: Injects the profile catalog (ID + `match.md`) and item metadata for the model to choose the best fit [src/ai/prompting/classification.py:14-46]().

### Analysis and Enrichment Prompts
- **Analysis**: Uses `analysis_system_prompt` and `analysis_user_prompt` to apply the profile's scoring rubric [src/ai/prompting/analysis.py]().
- **Enrichment**: 
    - `tool_planning_prompt`: Determines if tools like `web_search` are needed based on the profile's block definitions [src/ai/enricher.py:111-129]().
    - `block_prompt`: Generates the specific content for a single profile block (e.g., the "impact" section) [docs/profiles.md:135-156]().
    - `artifact_prompt`: Orchestrates the final bilingual generation of the `GeneratedArtifact` [src/ai/enricher.py:175-212]().

### Implementation Mapping

```mermaid
flowchart TD
    subgraph "Natural Language Space (Markdown)"
        M_MATCH["match.md"]
        M_ANALYSIS["analysis.md"]
        M_ENRICH["enrichment.md"]
    end

    subgraph "Code Entity Space (Python)"
        C_CLASS["ContentClassifier.resolve()"]
        C_ANAL["ContentAnalyzer.analyze_batch()"]
        C_ENRI["ContentEnricher.enrich_item()"]
        
        P_CLASS["classification_user_prompt()"]
        P_ANAL["analysis_user_prompt()"]
        P_ENRI["block_prompt()"]
    end

    M_MATCH -.-> P_CLASS
    P_CLASS --> C_CLASS
    
    M_ANALYSIS -.-> P_ANAL
    P_ANAL --> C_ANAL
    
    M_ENRICH -.-> P_ENRI
    P_ENRI --> C_ENRI
```
Sources: [src/ai/classifier.py:32-98](), [src/ai/prompting/classification.py:1-46](), [src/processing/profiles.py:62-67]()

## Contributing a New Profile

To add a profile, create a new directory in `profiles/` with the four required files. Profiles should represent a distinct content domain (e.g., `legal-news` or `medical-research`) rather than a specific user's interest list [docs/profiles.md:65-76]().

**Requirements for Submission:**
1. Define a clear 0-10 rubric in `analysis.md` [docs/profiles.md:84-84]().
2. Ensure blocks in `profile.json` are non-overlapping [docs/profiles.md:87-87]().
3. Pass profile tests: `uv run pytest tests/test_profiles.py` [docs/profiles.md:89-89]().

Sources: [docs/profiles.md:65-94](), [tests/test_profiles.py:1-136]()

---

# Page: Content Extractors

# Content Extractors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [docs/extractors.md](docs/extractors.md)
- [src/extractors/__init__.py](src/extractors/__init__.py)
- [src/extractors/base.py](src/extractors/base.py)
- [src/extractors/registry.py](src/extractors/registry.py)
- [src/extractors/trafilatura.py](src/extractors/trafilatura.py)
- [tests/test_extractors_registry.py](tests/test_extractors_registry.py)
- [tests/test_extractors_trafilatura.py](tests/test_extractors_trafilatura.py)

</details>



Content Extractors are responsible for fetching and parsing the full text of linked articles, replacing the brief excerpts typically provided by RSS feeds. This enrichment allows the AI pipeline to analyze the complete content of an article rather than just its metadata or summary [docs/extractors.md:6-8]().

## Architecture and Registry

The extraction subsystem is built around an abstract interface and a central registry that manages the lifecycle of specific extractor implementations.

### BaseExtractor
The `BaseExtractor` is an abstract base class (ABC) that defines the contract for all extractors. It requires the implementation of a single asynchronous method:
*   `extract(url, client)`: Fetches and extracts article text from a given URL using a shared `httpx.AsyncClient` [src/extractors/base.py:9-13]().

### ExtractorRegistry
The `ExtractorRegistry` handles the instantiation and lookup of extractors based on the system configuration.
*   **Default Registration**: Every supported extractor type (e.g., `trafilatura`) is pre-registered with default settings in `_DEFAULTS` [src/extractors/registry.py:9-11]().
*   **Named Lookups**: Users can define named extractor configurations in `config.json`. The registry merges these with defaults, allowing sources to reference them by name [src/extractors/registry.py:23-33]().
*   **Implementation Mapping**: The internal `_build` function uses Python's `match` statement to map Pydantic configuration models to their corresponding class implementations [src/extractors/registry.py:14-20]().

### Data Flow: RSS to Extractor
The following diagram illustrates how an RSS source triggers the extraction process.

**Extractor Invocation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        RSS["RSS Feed Entry"]
        FullText["Full Article Text"]
    end

    subgraph "Code Entity Space"
        RSSScraper["RSSScraper"]
        Registry["ExtractorRegistry"]
        BaseExt["BaseExtractor"]
        Trafilatura["TrafilaturaExtractor"]
        Config["ExtractorConfig"]
    end

    RSSScraper -- "looks up name" --> Registry
    Registry -- "returns instance" --> BaseExt
    BaseExt <|-- Trafilatura
    RSSScraper -- "extract(url, client)" --> Trafilatura
    Trafilatura -- "parses HTML" --> FullText
    Config -- "defines type" --> Registry
```
Sources: [src/extractors/registry.py:22-33](), [src/extractors/base.py:9-13](), [docs/extractors.md:10-15]()

## Trafilatura Extractor

The primary implementation provided is the `TrafilaturaExtractor`, which utilizes the `trafilatura` library to strip boilerplate (ads, navbars) and extract the main body text [src/extractors/trafilatura.py:25-52]().

### Configuration Parameters
The extractor can be tuned via `TrafilaturaExtractorConfig` [src/extractors/trafilatura.py:26-27]():
*   `favor_precision`: If `true`, the extractor prefers fewer but more relevant results (less noise) [docs/extractors.md:65]().
*   `favor_recall`: If `true`, the extractor prefers more results, accepting potential noise [docs/extractors.md:66]().
*   **Headers**: The extractor uses a browser-like `User-Agent` and specific `Accept` headers to minimize blocks from web servers [src/extractors/trafilatura.py:14-22]().

### Dependency Management
`trafilatura` is an optional dependency. If it is not installed, the extractor logs a warning and returns `None`, causing the system to fall back to the original feed content [src/extractors/trafilatura.py:30-34]().

**Installation:**
*   **Local**: `uv sync --extra trafilatura` [docs/extractors.md:54]().
*   **Docker**: Use the `EXTRAS` build argument: `--build-arg EXTRAS=trafilatura` [Dockerfile:17-30]().
*   **Docker Compose**: Uncomment the `args` block in `docker-compose.yml` [docker-compose.yml:3-6]().

## Configuration in config.json

Extractors are configured in a top-level `extractors` block and referenced within the `sources` block.

| Field | Description |
| :--- | :--- |
| `extractors` | A dictionary where keys are unique names and values are extractor configurations (including `type`) [docs/extractors.md:22-27](). |
| `content_extractor` | Used within an RSS source to reference a named extractor or a default type name [docs/extractors.md:33](). |

### Example Configuration
```json
{
  "extractors": {
    "high-precision-web": {
      "type": "trafilatura",
      "favor_precision": true
    }
  },
  "sources": {
    "rss": [
      {
        "name": "Tech Blog",
        "url": "https://example.com/feed",
        "content_extractor": "high-precision-web"
      }
    ]
  }
}
```
Sources: [docs/extractors.md:20-38]()

## Error Handling and Fallbacks

The system is designed to be resilient to extraction failures:
1.  **Network Errors**: If `safe_request` fails or returns an HTTP error status (e.g., 404), the extractor returns `None` [src/extractors/trafilatura.py:36-41]().
2.  **Parsing Errors**: If the underlying library raises an exception during extraction, it is caught and logged, returning `None` [src/extractors/trafilatura.py:43-51]().
3.  **Graceful Fallback**: When an extractor returns `None`, the RSS scraper defaults to the content or summary already present in the RSS entry [docs/extractors.md:14]().
4.  **Security**: All requests are routed through `safe_request` to prevent SSRF (Server-Side Request Forgery) and other URL-based vulnerabilities [src/extractors/trafilatura.py:37]().

## Adding a New Extractor Type

To implement a custom extraction logic, follow these steps:

1.  **Define Type**: Add a new member to the `ExtractorType` enum in `src/models.py` [docs/extractors.md:74]().
2.  **Create Config**: Add a Pydantic config class (e.g., `MyExtractorConfig`) and include it in the `ExtractorConfig` union in `src/models.py` [docs/extractors.md:75-76]().
3.  **Implement Logic**: Create `src/extractors/my_extractor.py`, subclassing `BaseExtractor`, and implement the `extract` method [docs/extractors.md:77]().
4.  **Export**: Add the class to `src/extractors/__init__.py` [docs/extractors.md:78]().
5.  **Register**: Update `_build` and `_DEFAULTS` in `src/extractors/registry.py` to recognize the new type and its default configuration [docs/extractors.md:79-80]().

**Entity Mapping for Custom Extractors**
```mermaid
graph LR
    subgraph "Configuration Space"
        Json["config.json: type: 'my-type'"]
        M_Type["models.py: ExtractorType.MY_TYPE"]
    end

    subgraph "Implementation Space"
        R_Build["registry.py: _build()"]
        CustomClass["my_extractor.py: MyExtractor"]
    end

    Json --> M_Type
    M_Type --> R_Build
    R_Build --> CustomClass
```
Sources: [docs/extractors.md:72-81](), [src/extractors/registry.py:14-20]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/config.example.json](data/config.example.json)
- [data/config.github.json](data/config.github.json)
- [docs/configuration.md](docs/configuration.md)
- [profiles/finance-news/enrichment.md](profiles/finance-news/enrichment.md)
- [profiles/finance-news/profile.json](profiles/finance-news/profile.json)
- [src/models.py](src/models.py)

</details>



This page is a comprehensive technical reference for Horizon's configuration system. It details every field in `data/config.json` (source, AI, and processing settings) and `.env` (API keys and secrets), including types, defaults, and implementation notes.

---

## Configuration File Overview

Horizon uses a hierarchical configuration structure defined by Pydantic models in `src/models.py`. The `StorageManager.load_config()` method handles loading, environment variable expansion, and validation.

**Configuration object model:**

```mermaid
graph TD
    Config["Config [src/models.py]"]
    Config --> version["version: str"]
    Config --> ai["ai: AIConfig"]
    Config --> display["display: DisplayConfig"]
    Config --> sources["sources: SourcesConfig"]
    Config --> processing["processing: ProcessingConfig"]
    Config --> collection["collection: CollectionConfig"]
    Config --> digest["digest: DigestConfig"]
    Config --> webhook["webhook: WebhookConfig"]
    Config --> email["email: EmailConfig"]
    Config --> extractors["extractors: ExtractorConfig"]

    ai --> p_chain["provider_chain: str"]
    ai --> throttle["throttle_sec: float"]
    ai --> con_a["analysis_concurrency: int"]
    ai --> con_e["enrichment_concurrency: int"]

    sources --> twitter["twitter: TwitterConfig"]
    sources --> gdelt["gdelt: GDELTConfig"]
    sources --> gnews["google_news: GoogleNewsConfig"]

    processing --> p_settings["profile_settings: Dict[str, ProfileSetting]"]
```

Sources: [src/models.py:187-203](), [src/models.py:417-434](), [src/storage.py:34-60]()

---

## Top-Level Fields

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `version` | `str` | No | `"1.0"` | Schema version identifier. |
| `ai` | object | **Yes** | — | AI provider settings. |
| `display` | object | No | — | Terminal UI settings. |
| `sources` | object | **Yes** | — | Scraper configurations. |
| `processing` | object | **Yes** | — | Profile discovery and settings. |
| `collection` | object | No | — | Global fetch windows. |
| `digest` | object | No | — | Summary formatting and ordering. |
| `extractors` | object | No | — | Content extraction engine settings. |

Sources: [src/models.py:417-434](), [data/config.example.json:1-43]()

---

## AI Block

Defined by `AIConfig` in `src/models.py`.

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `provider` | `AIProvider` | **Yes** | — | Primary provider (e.g., `anthropic`, `openai`). |
| `provider_chain` | `str` | No | `None` | Chain of fallback providers (e.g., `"anthropic,openai"`). |
| `model` | `str` | **Yes** | — | Specific model name. |
| `api_key_env` | `str` | **Yes** | — | Env var name for the API key. |
| `throttle_sec` | `float` | No | `0.0` | Delay between requests. |
| `analysis_concurrency`| `int` | No | `1` | Concurrent scoring/analysis jobs. |
| `enrichment_concurrency`| `int` | No | `1` | Concurrent enrichment/tool-use jobs. |
| `languages` | `List[str]` | No | `["en"]` | Output languages for artifacts. |

**Implementation Detail:** `analysis_concurrency` and `enrichment_concurrency` are enforced via `asyncio.Semaphore` in the `ContentAnalyzer` and `ContentEnricher` classes to prevent rate-limit exhaustion [src/ai/analyzer.py:53-56](), [src/ai/enricher.py:100-105]().

Sources: [src/models.py:187-204](), [docs/configuration.md:106-135]()

---

## Processing Block

Controls the logic for [Processing Profiles](6.5.-Processing-Profiles).

| Field | Type | Default | Description |
|---|---|---|---|
| `profiles_dir` | `str` | `"profiles"` | Directory to scan for profile subfolders. |
| `default_profile` | `str` | `"tech-news"` | Fallback profile if no match is found. |
| `profile_settings` | `dict` | `{}` | Map of profile IDs to `ProfileSetting` objects. |

**ProfileSetting fields:**
- `threshold`: `float` (0-10). Items below this score are filtered out.
- `topic_dedup`: `bool`. Enables/disables semantic deduplication for this profile.

Sources: [src/models.py:408-415](), [docs/configuration.md:71-99]()

---

## Sources Block Reference

### Twitter (`sources.twitter`)
Supports two modes: `apify` (requires API token) or `playwright` (headless browser).

| Field | Type | Default | Description |
|---|---|---|---|
| `mode` | `str` | `"apify"` | `"apify"` or `"playwright"`. |
| `users` | `List[str]` | `[]` | Handles to track. |
| `fetch_reply_text` | `bool` | `false` | Enable second-stage deep comment analysis. |
| `apify` | `object` | — | `api_token_env`, `actor_id` (`altimis/scweet`). |
| `playwright` | `object` | — | `cookie_dir`, `proxy` (server/username/password). |

Sources: [src/models.py:317-347](), [docs/configuration.md:253-300]()

### Google News (`sources.google_news`)
| Field | Type | Default | Description |
|---|---|---|---|
| `query` | `str` | — | Search keywords. |
| `hl` | `str` | `"en-US"` | Language/Host Language code. |
| `gl` | `str` | `"US"` | Geolocation/Country code. |
| `ceid` | `str` | `None` | Custom Search Engine ID. |

Sources: [src/models.py:397-406]()

### GDELT (`sources.gdelt`)
| Field | Type | Default | Description |
|---|---|---|---|
| `query` | `str` | — | GDELT 2.0 DOC API query string. |
| `mode` | `str` | `"ArtList"` | API output mode. |
| `sourcelang` | `str` | `None` | Filter by source language. |
| `sourcecountry`| `str` | `None` | Filter by source country. |

Sources: [src/models.py:385-395]()

---

## Digest and Display

### Display Block
- `icon_style`: `"emoji"`, `"nerd"`, or `"ascii"`. Controls terminal progress bars and logs [docs/configuration.md:48-70]().

### Digest Block
| Field | Type | Default | Description |
|---|---|---|---|
| `max_items` | `int` | `None` | Cap on total items in the final summary. |
| `profile_order` | `List[str]` | `[]` | Section priority in the Markdown output. |
| `category_groups` | `dict` | `{}` | Groups multiple categories under one heading. |

Sources: [src/models.py:270-278](), [data/config.example.json:201-211]()

---

## Notification Blocks

### Webhook
| Field | Type | Description |
|---|---|---|
| `delivery` | `str` | `"summary"` (one post) or `"summary_and_items"` (feed style). |
| `platform` | `str` | `"feishu"`, `"dingtalk"`, `"slack"`, `"discord"`, `"generic"`. |
| `request_body` | `dict` | Template with `#{key}` placeholders. |

**Placeholder Syntax:**
- `#{summary}`: The generated AI summary.
- `#{summary?limit=500}`: Truncated summary.
- `#{message_title}`: Localized date/title.

Sources: [src/notifiers/webhook.py:115-135](), [src/models.py:280-302]()

---

## Environment Variables and Secrets

Horizon resolves configuration dynamically via `StorageManager`.

1.  **Direct Mapping:** Fields like `api_key_env` point to an environment variable name (e.g., `"OPENAI_API_KEY"`) [src/models.py:194]().
2.  **Expansion:** String fields (notably RSS URLs) support `${VAR_NAME}` syntax, expanded at runtime using `os.path.expandvars` [src/storage.py:53-56]().

**Required `.env` variables:**
- `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, etc. (based on `ai.provider`).
- `HORIZON_WEBHOOK_URL` (if webhook is enabled).
- `GITHUB_TOKEN` (optional, for higher rate limits).

Sources: [src/storage.py:53-60](), [docs/configuration.md:110-135]()

---

# Page: Storage

# Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/storage/manager.py](src/storage/manager.py)
- [tests/test_storage.py](tests/test_storage.py)

</details>



The `StorageManager` class, located in `src/storage/manager.py`, is the central authority for file-based persistence in Horizon. It handles the lifecycle of the application's configuration, generated Markdown summaries, and email subscriber state.

---

## Role in the System

`StorageManager` is typically instantiated early in the application lifecycle (e.g., within `src/main.py`) and passed as a dependency to the `HorizonOrchestrator`. It ensures that all data-related operations follow consistent pathing and safety rules.

**Diagram: StorageManager in the Horizon lifecycle**

```mermaid
sequenceDiagram
    participant CLI as "src/main.py"
    participant SM as "StorageManager"
    participant ORCH as "HorizonOrchestrator"
    participant SUM as "DailySummarizer"
    participant EMAIL as "EmailManager"

    CLI->>SM: "StorageManager(data_dir='data')"
    Note over SM: creates data/ and data/summaries/
    CLI->>SM: "load_config()"
    SM-->>CLI: "Config (Pydantic model + Env expansion)"
    CLI->>ORCH: "HorizonOrchestrator(config, storage)"
    ORCH->>SUM: "generate_summary(items, date, lang)"
    SUM-->>ORCH: "markdown: str"
    ORCH->>SM: "save_daily_summary(date, markdown, language)"
    SM-->>ORCH: "filepath: Path"
    ORCH->>EMAIL: "send_daily_summary(...)"
    EMAIL->>SM: "load_subscribers()"
    SM-->>EMAIL: "list[str]"
```

Sources: [src/storage/manager.py:63-72](), [src/storage/manager.py:74-100](), [src/storage/manager.py:124-130]()

---

## Constructor and Initialization

The `StorageManager` constructor establishes the base directories required for operation.

- **`data_dir`**: Defaults to `"data"`. This is the root for all persistent state [src/storage/manager.py:66-67]().
- **`config_path`**: Defaults to `data/config.json` unless explicitly overridden [src/storage/manager.py:68-68]().
- **Directory Creation**: It automatically creates `data/` and `data/summaries/` using `mkdir(parents=True, exist_ok=True)` [src/storage/manager.py:71-72]().

Sources: [src/storage/manager.py:66-72]()

---

## Configuration Management

### Environment Variable Expansion
Before the configuration is validated by Pydantic, `StorageManager` performs a recursive expansion of environment variables using the internal `_expand_env_vars` helper [src/storage/manager.py:92-92]().

- **Pattern**: It identifies variables using the `${VAR_NAME}` syntax via the `_ENV_VAR_PATTERN` regex [src/storage/manager.py:18-18]().
- **Recursion**: The function traverses nested dictionaries, lists, and tuples to find string leaves [src/storage/manager.py:43-53]().
- **Safety**: If a variable is not found in the environment, the placeholder is left unchanged (e.g., `${MISSING}`) to ensure clear error messages during downstream validation rather than silent failures [src/storage/manager.py:35-37]().

### `load_config()`
1. **File Loading**: Reads the JSON file from `self.config_path` [src/storage/manager.py:82-83]().
2. **Expansion**: Applies `_expand_env_vars` to the raw dictionary [src/storage/manager.py:92-92]().
3. **Validation**: Uses `Config.model_validate(data)` to convert the dictionary into a type-safe Pydantic model [src/storage/manager.py:95-95]().
4. **Error Handling**: Raises `ConfigError` for both `JSONDecodeError` and Pydantic `ValidationError` [src/storage/manager.py:85-87](), [src/storage/manager.py:97-100]().

### `save_config()`
Persists a `Config` object back to disk, primarily used by the `horizon-wizard`.
- **Backup**: If `backup=True` and the file exists, it creates a `config.json.bak` copy using `shutil.copy2` [src/storage/manager.py:114-115]().
- **Atomic Write**: Uses `_atomic_write_text` to prevent file corruption during power failures or crashes [src/storage/manager.py:120-120]().

Sources: [src/storage/manager.py:18-54](), [src/storage/manager.py:74-122]()

---

## Summary and Subscriber Persistence

### Daily Summaries
The `save_daily_summary()` method enforces a strict naming convention for output files.
- **Filename**: `horizon-{date}-{language}.md` [src/storage/manager.py:125-125]().
- **Path Security**: It uses `safe_output_path()` to ensure that the provided filename does not use directory traversal (e.g., `../../`) to escape the `summaries/` directory [src/storage/manager.py:21-27](), [src/storage/manager.py:126-126]().

### Subscriber Management
Used by the `EmailManager` to track subscription requests received via IMAP.
- **Data Format**: Subscribers are stored as a simple JSON list of email strings in `data/subscribers.json` [src/storage/manager.py:134-134]().
- **`load_subscribers()`**: Returns the list or an empty list if the file is missing or corrupted [src/storage/manager.py:132-142]().
- **`add_subscriber()` / `remove_subscriber()`**: Idempotent operations that modify the list and trigger an atomic save via `_save_subscribers()` [src/storage/manager.py:144-156]().

Sources: [src/storage/manager.py:21-27](), [src/storage/manager.py:124-130](), [src/storage/manager.py:132-161]()

---

## Data Entity Mapping

**Diagram: Mapping Storage entities to Code symbols**

```mermaid
graph TD
    subgraph "File System (Natural Space)"
        D_DIR["data/"]
        S_DIR["data/summaries/"]
        C_FILE["config.json"]
        SUB_FILE["subscribers.json"]
    end

    subgraph "Code Entities (Logic Space)"
        SM["StorageManager Class"]
        CONF_MOD["Config Pydantic Model"]
        EXP_FN["_expand_env_vars()"]
        SAVE_SUM["save_daily_summary()"]
        SUB_MGT["add_subscriber() / remove_subscriber()"]
        SAFE_P["safe_output_path()"]
    end

    SM -- "initializes" --> D_DIR
    SM -- "initializes" --> S_DIR
    SM -- "invokes" --> EXP_FN
    EXP_FN -- "populates" --> CONF_MOD
    CONF_MOD -- "serializes to" --> C_FILE
    SAVE_SUM -- "uses" --> SAFE_P
    SAFE_P -- "writes to" --> S_DIR
    SUB_MGT -- "manages" --> SUB_FILE
```

Sources: [src/storage/manager.py:63-72](), [src/storage/manager.py:124-130](), [src/storage/manager.py:144-161]()

---

## Public API Summary

| Method | Parameters | Return | Description |
|:---|:---|:---|:---|
| `load_config` | None | `Config` | Loads, expands `${VAR}`, and validates `config.json` [src/storage/manager.py:74-100](). |
| `save_config` | `config, backup=True` | `Path` | Saves config with optional `.bak` creation [src/storage/manager.py:102-122](). |
| `save_daily_summary` | `date, markdown, language` | `Path` | Saves MD file with standardized naming [src/storage/manager.py:124-130](). |
| `load_subscribers` | None | `list[str]` | Loads email list from `subscribers.json` [src/storage/manager.py:132-142](). |
| `add_subscriber` | `email_addr` | None | Idempotently adds email to persistence [src/storage/manager.py:144-150](). |
| `remove_subscriber` | `email_addr` | None | Removes email from persistence [src/storage/manager.py:151-157](). |

Sources: [src/storage/manager.py:74-161]()

---

# Page: Notification Services

# Notification Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ai/markdown_utils.py](src/ai/markdown_utils.py)
- [src/services/email.py](src/services/email.py)
- [src/services/webhook.py](src/services/webhook.py)
- [src/services/webhook_cli.py](src/services/webhook_cli.py)
- [tests/test_email.py](tests/test_email.py)
- [tests/test_webhook.py](tests/test_webhook.py)

</details>



Horizon provides two primary channels for automated notification delivery: the **Webhook Notifier** and the **Email Service**. These services allow the system to push generated AI summaries directly to users' chat platforms or inboxes, ensuring that important updates are delivered immediately after the pipeline completes.

The `HorizonOrchestrator` coordinates these services at specific points in the execution lifecycle. It first checks for new email subscriptions via IMAP before fetching content [src/orchestrator.py:58-66](), and then triggers delivery to both webhooks and email subscribers after the final Markdown summaries are generated and saved [src/orchestrator.py:180-205]().

### Delivery Architecture

The following diagram illustrates how the `HorizonOrchestrator` interacts with the notification entities defined in the codebase.

**Notification Flow and Code Entities**
```mermaid
graph TD
    subgraph "Orchestrator Logic"
        ORCH["HorizonOrchestrator"]
        RUN["run()"]
    end

    subgraph "Notification Services"
        WN["WebhookNotifier"]
        EM["EmailManager"]
    end

    subgraph "Configuration & Storage"
        WC["WebhookConfig"]
        EC["EmailConfig"]
        SM["StorageManager"]
        SUB["subscribers.json"]
    end

    ORCH -->|instantiates| WN
    ORCH -->|instantiates| EM
    ORCH -->|calls| RUN
    
    RUN -->|1. check_subscriptions| EM
    EM -->|loads/saves| SM
    SM -->|persists| SUB
    
    RUN -->|2. send_daily_summary| EM
    RUN -->|3. notify| WN
    
    WN -.->|reads| WC
    EM -.->|reads| EC
```
Sources: [src/orchestrator.py:30-48](), [src/orchestrator.py:58-67](), [src/orchestrator.py:180-205](), [src/services/email.py:28-43](), [src/services/webhook.py:218-235]()

---

### Webhook Notifier
The `WebhookNotifier` is a flexible service designed to push summaries to various chat platforms (e.g., Feishu/Lark, DingTalk, Slack, Discord). It supports a sophisticated templating system and platform-specific rendering optimizations.

Key features include:
*   **Environment Variable Substitution**: Webhook URLs can be stored in environment variables using the `url_env` pattern to keep secrets out of `config.json` [src/services/webhook.py:228-233]().
*   **Placeholder Engine**: Supports a custom syntax `#{key?limit=N&split=DELIM}` for dynamic content insertion and truncation, ensuring messages fit within platform character limits [src/services/webhook.py:52-143]().
*   **Platform-Specific Layouts**: Automatically generates Card 2.0 collapsible panels for Feishu/Lark to handle long summaries gracefully [src/services/webhook.py:184-201]().
*   **Error Reporting**: Includes a `send_failure` method used by the orchestrator to notify administrators if the pipeline crashes [src/services/webhook.py:448-466]().
*   **CLI Testing**: A dedicated `webhook_cli.py` entry point allows for dry-runs and variable rendering previews without sending real network requests [src/services/webhook_cli.py:156-196]().

For details, see [Webhook Notifier](#9.1).

---

### Email Service
The `EmailManager` provides a complete loop for managing a mailing list and delivering summaries via SMTP. It also handles inbound subscription requests via IMAP.

Key features include:
*   **Subscription Management**: Polls a configured IMAP inbox for messages with specific subjects (e.g., `subscribe_keyword` or `unsubscribe_keyword`) and updates a local `subscribers.json` file [src/services/email.py:44-143]().
*   **Secure Delivery**: Sends multi-part (MIME) emails containing both plain text and HTML versions of the summary using `MIMEMultipart` [src/services/email.py:162-206]().
*   **Content Sanitization**: Uses `clean_app_summary_markdown` to strip internal HTML anchors and details tags that are incompatible with most email clients [src/services/email.py:167-168](), [src/ai/markdown_utils.py:96-103]().
*   **Safety**: Automatically escapes raw HTML to prevent injection and filters out "noreply" addresses to prevent mail loops [src/services/email.py:78-82](), [tests/test_email.py:125-141]().

For details, see [Email Service](#9.2).

---

### Integration in Orchestrator

The orchestrator ensures that notifications are sent for every language version generated. If multiple languages are configured in `config.ai.languages`, the `EmailManager` and `WebhookNotifier` are invoked for each one, allowing for localized delivery to different channels.

**Summary Delivery Logic**
| Stage | Action | Code Reference |
| :--- | :--- | :--- |
| **Pre-run** | Poll IMAP for new subscribers | [src/orchestrator.py:59-66]() |
| **Post-Summary** | Send email to all subscribers | [src/orchestrator.py:182-187]() |
| **Post-Summary** | Push to all configured webhooks | [src/orchestrator.py:189-191]() |
| **On Error** | Push failure alert to webhooks | [src/orchestrator.py:210-213]() |

**Data Flow from Summary to Delivery**
```mermaid
graph LR
    SUMM["DailySummarizer"] -->|Markdown| MD["summary_md"]
    MD -->|clean_app_summary_markdown| CLEAN["Sanitized Content"]
    CLEAN -->|SMTP| EMAIL["Email Subscribers"]
    CLEAN -->|_render| WEB["Webhook Payload"]
    WEB -->|HTTP POST| CHAT["Chat Platforms"]
```
Sources: [src/orchestrator.py:130-191](), [src/services/email.py:167-168](), [src/services/webhook.py:88-143](), [src/ai/markdown_utils.py:96-103]()

---

# Page: Webhook Notifier

# Webhook Notifier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/services/webhook.py](src/services/webhook.py)
- [src/services/webhook_cli.py](src/services/webhook_cli.py)
- [src/url_security.py](src/url_security.py)
- [tests/test_webhook.py](tests/test_webhook.py)
- [tests/test_webhook_cli.py](tests/test_webhook_cli.py)

</details>



The `WebhookNotifier` is a dedicated service for delivering summarized content and system alerts to external chat platforms and API endpoints. It features a flexible template engine, platform-specific optimizations for rich message formats (like Feishu Card 2.0), and robust security and error detection mechanisms.

## System Overview

The `WebhookNotifier` operates at the end of the content pipeline. Once the `DailySummarizer` has generated the Markdown summary, the `HorizonOrchestrator` invokes the notifier to push data to configured endpoints.

### Data Flow and Component Association

The following diagram illustrates how natural language configuration concepts map to specific code entities and the flow of data from the pipeline to the webhook endpoint.

**Webhook Delivery Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Configuration (config.json)"]
        B["Template Strings"]
        C["Environment Variables"]
        D["Chat Platform (Slack/Lark/etc)"]
    end

    subgraph "Code Entity Space"
        E["src/models.py:WebhookConfig"]
        F["src/services/webhook.py:WebhookNotifier"]
        G["src/services/webhook.py:_render()"]
        H["src/ai/summarizer.py:DailySummarizer"]
        I["httpx.AsyncClient"]
        J["src/url_security.py:safe_request()"]
    end

    A -->|"loads into"| E
    C -->|"provides URL to"| F
    H -->|"provides summary/items to"| F
    F -->|"uses"| G
    G -->|"interpolates"| B
    F -->|"sends via"| J
    J -->|"wraps"| I
    I -->|"POST request"| D
```
Sources: [src/services/webhook.py:251-265](), [src/models.py:214-245](), [src/url_security.py:86-123]()

---

## Configuration and Template Engine

### URL Security and Resolution
To prevent leaking sensitive webhook URLs in `config.json`, the system uses a `url_env` pattern. The `WebhookConfig` specifies the name of an environment variable (e.g., `WEBHOOK_URL`) which the `WebhookNotifier` resolves at runtime.
*   **Resolution**: `os.environ.get(self.config.url_env)` is used to retrieve the actual target. [src/services/webhook.py:270-275]()
*   **SSRF Prevention**: All outgoing requests are passed through `validate_http_url` and `safe_request`. These utilities ensure the URL is a valid HTTP(S) scheme, contains no embedded credentials, and does not resolve to private or loopback IP addresses (SSRF protection). [src/url_security.py:17-37](), [src/url_security.py:86-123]()

### Placeholder Engine (`_render`)
The notifier implements a custom template engine using a regex-based replacement strategy. It supports a specific syntax for variable interpolation and content manipulation: `#{key?limit=N&split=DELIM}`.

| Feature | Syntax | Description |
| :--- | :--- | :--- |
| **Simple Replacement** | `#{summary}` | Direct string interpolation of the variable. |
| **Truncation** | `limit=N` | Maximum character length allowed for the output. |
| **Segment Splitting** | `split=DELIM` | Used with `limit`; the engine splits the string by `DELIM` and accumulates segments until the limit is reached to avoid cutting mid-word/sentence. |

Sources: [src/services/webhook.py:52-53](), [src/services/webhook.py:88-143]()

---

## Delivery Modes and Layouts

The `WebhookNotifier` supports different strategies for presenting content, controlled by the `delivery` and `overview_position` configuration fields.

### Delivery Modes
1.  **`summary`**: Sends a single message containing the full Markdown summary. [src/services/webhook.py:382-384]()
2.  **`summary_and_items`**: Sends the summary followed by individual messages for each high-scoring `ContentItem`. This is useful for platforms with strict character limits per message. [src/services/webhook.py:385-408]()

### Layout Control
The `overview_position` (defined in `WebhookConfig`) determines where the aggregate statistics (total items fetched, date, etc.) appear relative to the content. [src/services/webhook.py:363-379]()

---

## Platform-Specific Handling

The service detects the target platform via the `platform` field in `WebhookConfig` and applies specialized formatting.

### Feishu / Lark Card 2.0
For Feishu, the notifier utilizes the "Card 2.0" schema. It automatically wraps detailed summaries and background information in `collapsible_panel` components.
*   **Implementation**: `_collapsible_panel(title, content)` builds the JSON structure with standard icons and border radii. [src/services/webhook.py:184-202]()
*   **Markdown Sanitization**: `_format_markdown_for_webhook` uses `clean_app_summary_markdown` to strip HTML tags that chat clients cannot render. [src/services/webhook.py:146-148]()

### DingTalk, Slack, and Discord
These platforms generally receive standard Markdown or JSON payloads. The `WebhookNotifier` ensures that the `Content-Type` header is set appropriately and that the body is correctly serialized. [src/services/webhook.py:163-167](), [src/services/webhook.py:465-475]()

---

## Error Handling and Safety

### Application-Level Error Detection
Many webhook APIs return an HTTP 200 OK even if the message delivery failed (e.g., invalid token in the JSON body). The `_check_body_error_code` function inspects the response body for platform-specific error keys:
*   **Feishu/Lark**: Checks for `code != 0`. [src/services/webhook.py:596-597]()
*   **DingTalk**: Checks for `errcode != 0`. [src/services/webhook.py:598-599]()

### Log Safety
To prevent leaking credentials in logs, the service provides:
*   **`redact_url`**: Strips query parameters from the URL. [src/services/webhook.py:241-248]()
*   **`redact_headers`**: Masks sensitive headers like `Authorization`, `Token`, or `Secret` using a regex pattern. [src/services/webhook.py:218-238]()

### Pipeline Failure Reporting (`send_failure`)
The orchestrator can invoke `send_failure(error_message)` to notify the user if the scraping or AI stages fail. This uses a dedicated template or simple text fallback. [src/services/webhook.py:566-588]()

---

## Technical Implementation Details

### Class Structure: `WebhookNotifier`

**WebhookNotifier Methods and Logic**
```mermaid
classDiagram
    class WebhookNotifier {
        +config: WebhookConfig
        +send_daily_summary(summary, items, ...)
        +send_failure(error_message)
        +build_daily_summary_messages(...)
        +build_preview(variables)
        -_send_request(url, body, headers)
        -_check_body_error_code(response_dict)
    }

    class RenderEngine {
        <<Utility>>
        +_render(template, variables)
        +_truncate(value, limit, split)
    }

    class URLSecurity {
        <<Utility>>
        +safe_request(client, method, url)
        +validate_http_url(url)
    }

    WebhookNotifier ..> RenderEngine : uses for payload
    WebhookNotifier ..> URLSecurity : uses for delivery
```

### Key Functions
*   **`_truncate`**: Splits text into segments by a delimiter and rejoins them up to a character limit. It ensures that the first segment is always kept, even if it exceeds the limit, to prevent empty messages. [src/services/webhook.py:59-85]()
*   **`_prepare_variables_for_body`**: Pre-processes the `summary` variable to ensure it is safe for webhook delivery by flattening HTML constructs. [src/services/webhook.py:151-160]()

---

## Webhook CLI Entrypoint

The `horizon-webhook` entrypoint (mapped to `src/services/webhook_cli.py`) allows testing webhook configuration without running the entire pipeline.

**Features of the CLI:**
1.  **Dry Run**: Uses `--dry-run` to print the rendered JSON payload and headers to the console without sending them. [src/services/webhook_cli.py:156-196]()
2.  **Language Testing**: Supports `--lang` to test specific localization (e.g., `zh` or `en`). [src/services/webhook_cli.py:133-142]()
3.  **Delivery Flag**: Supports `--delivery` to override the mode (e.g., `summary` vs `summary_and_items`). [src/services/webhook_cli.py:145-149]()
4.  **Mock Data**: Generates sample `ContentItem` objects with realistic AI scores and tags to simulate a real production run. [src/services/webhook_cli.py:33-72]()

Sources: [src/services/webhook_cli.py:131-196](), [src/services/webhook.py:1-248](), [src/url_security.py:1-123]()

---

# Page: Email Service

# Email Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ai/markdown_utils.py](src/ai/markdown_utils.py)
- [src/services/email.py](src/services/email.py)
- [tests/test_email.py](tests/test_email.py)

</details>



The `EmailManager` class provides a comprehensive system for managing user subscriptions and delivering daily summaries via email. It supports bidirectional communication: users can subscribe or unsubscribe by sending emails with specific keywords to a monitored inbox (IMAP), and the service delivers formatted Markdown summaries via SMTP.

## EmailManager Implementation

The `EmailManager` is initialized with an `EmailConfig` object [src/services/email.py:31-31]() and retrieves its credentials from environment variables to ensure security.

### Initialization and Security
The class constructor [src/services/email.py:31-43]() performs the following:
*   Loads the password from the environment variable specified in `config.password_env` [src/services/email.py:33-33]().
*   Sets up a console for logging, defaulting to a `rich.console.Console` [src/services/email.py:34-34]().
*   Validates the presence of the password if the service is enabled, issuing a warning if it is missing [src/services/email.py:36-42]().

### Subscription Polling (IMAP)
The `check_subscriptions` method [src/services/email.py:44-143]() automates list management by polling an IMAP server for unread messages.

1.  **Keyword Matching**: It searches for "UNSEEN" messages where the subject matches the `subscribe_keyword` or `unsubscribe_keyword` defined in the configuration [src/services/email.py:54-57, 96-99]().
2.  **Sender Validation**: It parses the `From` header to extract the email address using `email.utils.parseaddr` [src/services/email.py:76-76, 118-118]().
3.  **Noreply Filtering**: It explicitly ignores senders containing "noreply" or "no-reply" to prevent automated loops [src/services/email.py:79-82, 121-124]().
4.  **Persistence**: Subscriptions are updated via the `StorageManager` methods `add_subscriber` or `remove_subscriber` [src/services/email.py:85-86, 127-128]().
5.  **Confirmation**: A reply is sent back to the user confirming their subscription status change via `_send_reply` [src/services/email.py:87-91, 129-133]().

### Summary Delivery (SMTP)
The `send_daily_summary` method [src/services/email.py:162-230]() handles the distribution of generated summaries to the subscriber list.

*   **Markdown Sanitization**: It uses `clean_app_summary_markdown` to transform complex Markdown/HTML structures (like `<details>` tags used in the web UI) into email-friendly formats [src/services/email.py:167-167]().
*   **HTML Injection Safety**: Raw summary content is escaped using `html.escape` [src/services/email.py:168-168]() before being converted to HTML via the `markdown` library [src/services/email.py:170-170]().
*   **MIMEMultipart Construction**: It constructs `multipart/alternative` messages [src/services/email.py:177-177]() containing both a plain-text version (`text/plain`) [src/services/email.py:192-192]() and a styled HTML version (`text/html`) [src/services/email.py:193-193]().
*   **Connection Handling**: The `_open_smtp` helper [src/services/email.py:144-160]() manages the connection, supporting both implicit TLS (port 465) and STARTTLS (port 587) [src/services/email.py:147-156]().

**Subscription Workflow Diagram**
```mermaid
sequenceDiagram
    participant U as User Email
    participant I as IMAP Server (imaplib)
    participant EM as EmailManager
    participant SM as StorageManager
    participant S as subscribers.json

    U->>I: Send Email (Subject: "SUBSCRIBE")
    EM->>I: check_subscriptions() (search "UNSEEN")
    I-->>EM: Return Message List (RFC822)
    EM->>EM: parseaddr(sender) & filter "noreply"
    EM->>SM: add_subscriber(email_addr)
    SM->>S: Write updated list
    EM->>U: _send_reply("Subscribed to Horizon")
```
Sources: [src/services/email.py:44-143](), [src/services/email.py:162-230]()

## Content Processing and Sanitization

Because the Horizon pipeline generates summaries intended for both static sites (Jekyll) and emails, the `EmailManager` must bridge the gap between complex web Markdown and email client limitations.

### Markdown Transformation
The service relies on `clean_app_summary_markdown` from `src.ai.markdown_utils` to ensure compatibility.
*   **HTML Details**: Converts `<details><summary>...</summary>...</details>` blocks into standard bold headers and lists [src/ai/markdown_utils.py:62-93]().
*   **Link Safety**: It verifies URLs against `_SAFE_URL_SCHEMES` (http, https, mailto) and strips unsafe characters [src/ai/markdown_utils.py:38-60]().
*   **Plain Text Fallback**: If the `markdown` library is not installed, it wraps the safe summary in `<pre>` tags to maintain readability [src/services/email.py:172-172]().

### Email Construction Logic
The system supports flexible authentication for SMTP. If a specific `smtp_username` is provided in `EmailConfig`, it is used for login; otherwise, it falls back to the primary `email_address` [src/services/email.py:202-205]().

**Entity Mapping: Notification Logic to Code**
```mermaid
graph TD
    subgraph "Email Service Components"
        EM["EmailManager (src/services/email.py)"]
        EC["EmailConfig (src/models.py)"]
        SM["StorageManager (src/storage.py)"]
        MU["markdown_utils (src/ai/markdown_utils.py)"]
    end

    subgraph "Methods & Actions"
        CS["check_subscriptions()"]
        SDS["send_daily_summary()"]
        CASM["clean_app_summary_markdown()"]
        OSMTP["_open_smtp()"]
    end

    EC -->|Configuration| EM
    EM --> CS
    EM --> SDS
    CS -->|Update List| SM
    SDS -->|Sanitize Content| CASM
    CASM -->|Logic| MU
    SDS -->|Connect| OSMTP
    OSMTP -->|SMTP Delivery| SMTP["smtplib.SMTP_SSL / SMTP"]
    CS -->|IMAP Polling| IMAP["imaplib.IMAP4_SSL"]
```
Sources: [src/services/email.py:28-31](), [src/services/email.py:44-47](), [src/services/email.py:162-167](), [src/ai/markdown_utils.py:96-103]()

## Data Persistence

The list of active subscribers is managed through the `StorageManager` to ensure persistence across application runs. The `subscribers.json` file is the source of truth for delivery.

| Method | File Reference | Description |
| :--- | :--- | :--- |
| `load_subscribers` | [src/services/email.py:61]() | Reads the current list of email addresses from storage. |
| `add_subscriber` | [src/services/email.py:85]() | Appends a new validated email address to the list. |
| `remove_subscriber` | [src/services/email.py:127]() | Removes an email address upon receiving an unsubscribe request. |

Sources: [src/services/email.py:44-143]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check_mcp.py](scripts/check_mcp.py)
- [src/logging_config.py](src/logging_config.py)
- [src/mcp/README.md](src/mcp/README.md)
- [src/mcp/__init__.py](src/mcp/__init__.py)
- [src/mcp/errors.py](src/mcp/errors.py)
- [src/mcp/horizon_adapter.py](src/mcp/horizon_adapter.py)
- [src/mcp/integration.md](src/mcp/integration.md)
- [src/mcp/run_store.py](src/mcp/run_store.py)
- [src/mcp/server.py](src/mcp/server.py)
- [src/mcp/service.py](src/mcp/service.py)
- [tests/test_balanced_digest.py](tests/test_balanced_digest.py)
- [tests/test_mcp_adapter.py](tests/test_mcp_adapter.py)
- [tests/test_mcp_run_store.py](tests/test_mcp_run_store.py)
- [tests/test_mcp_service_smoke.py](tests/test_mcp_service_smoke.py)

</details>



Horizon integrates the **Model Context Protocol (MCP)** to expose its content pipeline as a set of interoperable tools and resources. This allows LLM-based clients (like Cursor, Claude Desktop, or custom agents) to programmatically trigger fetches, inspect AI-scored items, and generate summaries using Horizon's native logic.

The MCP implementation resides in `src/mcp/` and follows a "staged execution" philosophy, where each pipeline step persists its output to a `RunStore` before the next step begins [src/mcp/README.md:3-5](), [src/mcp/README.md:58-62]().

## Architecture and Data Flow

The MCP server acts as a bridge between the MCP protocol and the native Horizon core. It uses a dynamic adapter layer to load Horizon modules without requiring the server to be installed as a global package.

### Component Relationship
The following diagram maps the MCP entities to the core Horizon codebase.

**MCP to Code Entity Mapping**
```mermaid
graph TD
    subgraph "MCP Server Layer (src/mcp/server.py)"
        [FastMCP_mcp] -- "calls" --> [HorizonPipelineService]
        [FastMCP_mcp] -- "registers" --> [hz_tools]
        [FastMCP_mcp] -- "serves" --> [horizon_resources]
    end

    subgraph "Service Layer (src/mcp/service.py)"
        [HorizonPipelineService] -- "uses" --> [RunStore]
        [HorizonPipelineService] -- "orchestrates" --> [HorizonRuntime]
        [HorizonPipelineService] -- "uses" --> [horizon_adapter_utilities]
    end

    subgraph "Horizon Core (src/)"
        [HorizonRuntime] -- "imports" --> [HorizonOrchestrator]
        [HorizonRuntime] -- "imports" --> [ContentAnalyzer]
        [HorizonRuntime] -- "imports" --> [ContentEnricher]
        [HorizonRuntime] -- "imports" --> [DailySummarizer]
    end

    [RunStore] -- "writes to" --> [mcp_runs_root]
```
**Sources:** [src/mcp/server.py:20-21](), [src/mcp/service.py:114-124](), [src/mcp/horizon_adapter.py:24-38](), [src/mcp/run_store.py:34-40]()

### Staged Execution Model
Unlike the standard CLI which runs the pipeline end-to-end, the MCP server breaks the process into discrete stages. Each stage reads from the previous stage's JSON artifact and writes its own results.

| Stage | Artifact File | Tool | Logic Entity |
| :--- | :--- | :--- | :--- |
| **Raw** | `raw_items.json` | `hz_fetch_items` | `HorizonOrchestrator.fetch_all_sources` |
| **Scored** | `scored_items.json` | `hz_score_items` | `ContentAnalyzer.analyze_batch` |
| **Filtered** | `filtered_items.json` | `hz_filter_items` | `HorizonOrchestrator.merge_topic_duplicates` |
| **Enriched** | `enriched_items.json` | `hz_enrich_items` | `ContentEnricher.enrich_item` |

**Sources:** [src/mcp/run_store.py:16-21](), [src/mcp/service.py:140-141](), [src/mcp/README.md:49-56]()

## Key Components

### HorizonPipelineService
The `HorizonPipelineService` is the high-level coordinator for MCP operations. It manages the `RunStore` and uses the `horizon_adapter` to instantiate core classes like `HorizonOrchestrator` with the correct configuration [src/mcp/service.py:114-130]().

Key methods include:
* `validate_config()`: Checks for required environment variables and validates `config.json` [src/mcp/service.py:326-361]().
* `fetch_items()`: Triggers multi-source scraping and performs cross-source deduplication [src/mcp/service.py:393-432]().
* `score_items()`: Batch-processes items through the AI analyzer [src/mcp/service.py:461-502]().
* `get_effective_config()`: Returns the configuration with secrets redacted via `_redact_config` [src/mcp/service.py:363-391](), [src/mcp/service.py:41-79]().

### RunStore
The `RunStore` manages persistence for intermediate artifacts. Every run is assigned a unique `run_id` and stored in `data/mcp-runs/` [src/mcp/run_store.py:42-51]().

It provides atomic operations for:
* `save_items()`: Handles JSON serialization and invalidates downstream artifacts to maintain consistency [src/mcp/run_store.py:62-65](), [src/mcp/run_store.py:67-78]().
* `update_meta()`: Updates `meta.json` with timestamps and custom metadata [src/mcp/run_store.py:123-128]().
* `save_summary()`: Stores the final Markdown output for a specific language [src/mcp/run_store.py:111-115]().

### horizon_adapter
The adapter utility dynamically loads the Horizon codebase. It adds `horizon_path` to `sys.path` and imports core modules like `src.orchestrator` and `src.ai.analyzer` [src/mcp/horizon_adapter.py:102-145](). It also includes `_load_mcp_secrets` to load API keys from `mcp.secrets.json` files [src/mcp/horizon_adapter.py:113]().

## MCP Interface

### Tools
The server uses `FastMCP` to register tools prefixed with `hz_`.

| Function | Parameters | Description |
| :--- | :--- | :--- |
| `hz_validate_config` | `horizon_path`, `config_path`, `sources`, `check_env` | Verifies environment and configuration [src/mcp/server.py:136-153](). |
| `hz_fetch_items` | `hours`, `run_id`, `sources` | Fetches new content from scrapers [src/mcp/server.py:157-175](). |
| `hz_score_items` | `run_id`, `source_stage` | Scores items in a run [src/mcp/server.py:179-196](). |
| `hz_filter_items` | `run_id`, `threshold`, `topic_dedup` | Filters scored items [src/mcp/server.py:199-220](). |
| `hz_enrich_items` | `run_id`, `source_stage` | Enriches filtered items [src/mcp/server.py:223-240](). |
| `hz_run_pipeline` | `hours`, `language`, `sources` | Executes full pipeline [src/mcp/server.py:265-288](). |
| `hz_get_metrics` | None | Returns in-memory server metrics [src/mcp/server.py:327-331](). |

### Resources
Resources provide a URI-based way to read data from the server.

* `horizon://runs`: List of all runs [src/mcp/server.py:364-367]().
* `horizon://runs/{run_id}/meta`: Metadata for a specific run [src/mcp/server.py:370-373]().
* `horizon://runs/{run_id}/items/{stage}`: The item list for a stage [src/mcp/server.py:376-380]().
* `horizon://runs/{run_id}/summary/{language}`: The generated Markdown summary [src/mcp/server.py:383-387]().
* `horizon://config/effective`: The current redacted configuration [src/mcp/server.py:390-394]().

## Data Flow: Tool Execution
The following diagram illustrates how a tool call flows from the MCP client through the service to the storage layer.

**Tool Execution Sequence**
```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Server as src/mcp/server.py
    participant Service as src/mcp/service.py
    participant Adapter as src/mcp/horizon_adapter.py
    participant Store as src/mcp/run_store.py
    participant Core as src/orchestrator.py

    Client->>Server: call hz_fetch_items(hours=24)
    Server->>Server: _run_tool("hz_fetch_items", runner)
    Server->>Service: fetch_items(hours=24)
    Service->>Adapter: load_runtime(horizon_path)
    Adapter-->>Service: HorizonRuntime
    Service->>Store: create_run()
    Store-->>Service: run_id
    Service->>Core: HorizonOrchestrator.fetch_all_sources(since)
    Core-->>Service: List[ContentItem]
    Service->>Store: save_items(run_id, "raw", items)
    Service-->>Server: Run Summary (run_id, count)
    Server->>Server: _record_metrics(tool, ok=True, duration)
    Server-->>Client: JSON Response
```
**Sources:** [src/mcp/server.py:99-111](), [src/mcp/service.py:393-432](), [src/mcp/run_store.py:42-51](), [src/mcp/horizon_adapter.py:102-145]()

## Metrics and Error Handling
The server tracks internal metrics in a global `METRICS` dictionary [src/mcp/server.py:24-33](). This includes:
* `tool_calls_total`, `tool_calls_success`, `tool_calls_failed` [src/mcp/server.py:78-82]().
* `tool_last_duration_ms`: Execution time for the last call of each tool [src/mcp/server.py:87]().
* `tool_errors_by_code`: Frequency of specific error codes like `HZ_RUN_NOT_FOUND` [src/mcp/server.py:90-91]().

Errors are returned as structured JSON objects via `_err()` containing a stable `code`, a human-readable `message`, and optional `details` [src/mcp/server.py:50-74]().

**Sources:** [src/mcp/server.py:24-33](), [src/mcp/server.py:77-97](), [src/mcp/errors.py:9-15]()

---

# Page: Setup Wizard

# Setup Wizard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/presets.json](data/presets.json)
- [src/ai/utils.py](src/ai/utils.py)
- [src/setup/__init__.py](src/setup/__init__.py)
- [src/setup/ai_recommend.py](src/setup/ai_recommend.py)
- [src/setup/presets.py](src/setup/presets.py)
- [src/setup/tag_aliases.py](src/setup/tag_aliases.py)
- [src/setup/wizard.py](src/setup/wizard.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_setup_wizard.py](tests/test_setup_wizard.py)

</details>



The `horizon-wizard` is an interactive command-line tool designed to bootstrap the system configuration. It guides users through selecting an AI provider, defining interests, and matching those interests against a curated library of information sources or AI-generated suggestions.

## Execution Flow

The wizard follows a linear progression to build a `Config` object, which is then persisted to the filesystem.

### Main Execution Path
The entry point in `src/setup/wizard.py` coordinates several distinct phases:
1.  **AI Configuration**: Invokes `configure_ai()` to establish the primary LLM provider and API keys [src/setup/wizard.py:61-128]().
2.  **Interest Gathering**: Collects free-form text from the user via `get_interests()` [src/setup/wizard.py:137-151]().
3.  **Source Discovery**: 
    *   Loads local and remote presets using `load_presets()` [src/setup/presets.py:101-134]().
    *   Performs keyword matching with `match_domains()` [src/setup/presets.py:137-178]().
    *   (Optional) Requests AI-driven recommendations via `get_ai_recommendations()` [src/setup/ai_recommend.py:12-61]().
4.  **Selection & Assembly**: Users toggle sources in a `rich.table.Table` via `select_sources()` [src/setup/wizard.py:154-213]().
5.  **Persistence**: The `build_config()` factory creates the `Config` model [src/setup/wizard.py:216-248](), which is merged into the existing `config.json` via `merge_configs()` [src/setup/wizard.py:251-285]().

### Setup Wizard Component Interaction
This diagram maps the logical wizard steps to the internal code entities and data flow.

"Setup Wizard Logic Flow"
```mermaid
graph TD
    subgraph "User Interaction Space"
        Input["User Interests (String)"]
        Selection["Source Selection (UI Table)"]
    end

    subgraph "Code Entity Space: src/setup/"
        Wizard["wizard.py: main()"]
        AI_Config["configure_ai()"]
        Presets["presets.py: load_presets()"]
        Matcher["presets.py: match_domains()"]
        AI_Rec["ai_recommend.py: get_ai_recommendations()"]
        Builder["wizard.py: build_config()"]
    end

    subgraph "External/Storage Space"
        API["Horizon API (Presets)"]
        LocalFile["data/presets.json"]
        FinalConfig["data/config.json"]
    end

    Wizard --> AI_Config
    AI_Config -.-> Wizard
    Wizard --> Input
    Input --> Matcher
    Presets --> API
    Presets --> LocalFile
    Presets --> Matcher
    Matcher --> Selection
    AI_Rec -- "origin='ai'" --> Selection
    Selection --> Builder
    Builder --> FinalConfig
```
Sources: `[src/setup/wizard.py:1-285]()`, `[src/setup/presets.py:1-178]()`, `[src/setup/ai_recommend.py:1-61]()`

## AI Configuration (`configure_ai`)

This function handles the setup of the `AIConfig` model. It supports multiple providers defined in the `AIProvider` enum [src/models.py:21]().

*   **Provider Selection**: Users choose from `openai`, `anthropic`, `gemini`, `deepseek`, and others [src/setup/wizard.py:72-80]().
*   **Environment Mapping**: It suggests standard environment variable names (e.g., `OPENAI_API_KEY`) based on `AI_PROVIDER_DEFAULTS` and checks if they are currently set in the environment or `.env` file [src/setup/wizard.py:82-111]().
*   **Ollama Support**: Special handling for local Ollama instances, allowing an empty API key and custom `base_url` [src/setup/wizard.py:87-92]().
*   **Multilingual Support**: Users specify a comma-separated list of output languages (defaulting to `zh,en`), which is stored in `AIConfig.languages` [src/setup/wizard.py:113-127]().

Sources: `[src/setup/wizard.py:61-128]()`, `[src/models.py:21-22]()`

## The Presets System

The presets system provides a curated library of domains (e.g., "AI/ML", "Systems") containing pre-configured scrapers.

### Data Sourcing
The wizard uses `load_presets()` which implements a tiered loading strategy:
1.  **Remote API**: Attempts to fetch from `HORIZON_API_URL` (default: `https://horizon1123.top`) [src/setup/presets.py:18-31]().
2.  **Transformation**: The remote response is transformed from the site's format to the internal `domain` format via `_transform_api_response()` [src/setup/presets.py:50-98](). This includes converting enum IDs like `AI_ML` to kebab-case `ai-ml`.
3.  **Local Fallback**: If the API is unreachable or `HORIZON_OFFLINE` is set, it loads from `data/presets.json` [src/setup/presets.py:118-134]().

### Matching Algorithm (`match_domains`)
Matching is performed using a weighted keyword scoring system:
*   **Domain Keywords**: If a keyword from `domain["keywords"]` is found in the user's input, the score increases by `1.0` [src/setup/presets.py:164-166]().
*   **Source Tags**: If a tag from a specific source within a domain matches, the score increases by `0.3` [src/setup/presets.py:168-171]().
*   **Normalization**: The final score is normalized by the total number of keywords. Domains exceeding a `threshold` (default 0.1) are returned [src/setup/presets.py:173-175]().

### Multilingual Tag Aliases
To support cross-lingual matching (e.g., matching "人工智能" when the preset tag is "ai"), the wizard utilizes `src/setup/tag_aliases.py`. 
*   **`TAG_ALIASES`**: A dictionary mapping canonical tags to lists of variations and translations [src/setup/tag_aliases.py:7-101]().
*   **`_tag_matches_input`**: Checks both the tag and its aliases against user tokens using `get_tag_aliases()` [src/setup/presets.py:205-214]().

Sources: `[src/setup/presets.py:1-214]()`, `[src/setup/tag_aliases.py:1-121]()`, `[data/presets.json:1-164]()`

## AI-Driven Recommendations

If an AI provider is configured and an API key is available (or using Ollama), the wizard invokes the `ai_recommend` module [src/setup/wizard.py:131-134]().

*   **Context Injection**: The prompt includes the user's interests and the list of already selected preset sources to ensure variety and avoid redundancy [src/setup/ai_recommend.py:33-42]().
*   **Prompting**: Uses `RECOMMEND_SYSTEM` and `RECOMMEND_USER` templates to request a JSON response containing source types and configurations [src/setup/ai_recommend.py:44-48]().
*   **Parsing**: Uses `parse_json_response()` from `src/ai/utils.py` to robustly extract the JSON payload from the LLM's output [src/setup/ai_recommend.py:52-56]().

Sources: `[src/setup/ai_recommend.py:1-71]()`, `[src/ai/utils.py:8-60]()`, `[src/setup/wizard.py:131-134]()`

## Configuration Factory and Merging

Once the user confirms the selection, the system converts the raw dictionary data into structured Pydantic models.

### `build_config`
This function maps source types (e.g., `github_user`, `rss`, `reddit_subreddit`) to their respective configuration classes:
*   `GitHubSourceConfig` [src/setup/wizard.py:240-241]()
*   `RSSSourceConfig` [src/setup/wizard.py:242-243]()
*   `RedditSubredditConfig` / `RedditUserConfig` [src/setup/wizard.py:244-245]()
*   `TelegramChannelConfig` [src/setup/wizard.py:246-247]()

It returns a complete `Config` object containing the `AIConfig` and a `SourcesConfig` populated with the chosen items [src/setup/wizard.py:216-248]().

### `merge_configs`
To ensure the wizard is idempotent and does not overwrite existing manual configurations, `merge_configs()` is used:
*   **AI Merging**: Updates the `ai` block with the new configuration [src/setup/wizard.py:261-262]().
*   **Source Deduplication**: For list-based sources (RSS, GitHub, Reddit, Telegram), it appends new sources only if they don't already exist. It identifies duplicates by comparing URLs for RSS or usernames/repos for social sources [src/setup/wizard.py:266-282]().
*   **Preservation**: Non-conflicting settings in `collection`, `digest`, `email`, and `webhook` are preserved from the existing configuration [src/setup/wizard.py:263-264]().

### Configuration Assembly Data Flow
This diagram illustrates how disparate source data is unified into the final `Config` structure.

"Config Assembly and Merging"
```mermaid
graph LR
    subgraph "Input Sources"
        P_Src["Preset Sources (Dict)"]
        A_Src["AI Sources (Dict)"]
    end

    subgraph "Factory: build_config()"
        Map["Type Mapper"]
        GH["GitHubSourceConfig"]
        RSS["RSSSourceConfig"]
        RED["RedditConfig"]
    end

    subgraph "Persistence: merge_configs()"
        Existing["Existing config.json"]
        Merge["Deduplication Logic"]
        Save["StorageManager.save_config()"]
    end

    P_Src --> Map
    A_Src --> Map
    Map --> GH
    Map --> RSS
    Map --> RED
    GH --> Merge
    RSS --> Merge
    RED --> Merge
    Existing --> Merge
    Merge --> Save
```
Sources: `[src/setup/wizard.py:216-285]()`, `[tests/test_setup_wizard.py:111-180]()`

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/daily-summary.yml.disabled](.github/workflows/daily-summary.yml.disabled)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [docs/extractors.md](docs/extractors.md)
- [scripts/daily-run.sh](scripts/daily-run.sh)

</details>



This page provides an overview of the mechanisms available for running Horizon on a schedule and publishing its output. Horizon supports three primary deployment modes: a **GitHub Actions workflow** for cloud-hosted execution, a **local shell script** for cron-based self-hosting, and a **Docker-based** containerized execution.

The `docs/` directory serves as the handoff point between the application layer and the static site. When the orchestrator runs, it writes summary files into `docs/`. The deployment mechanisms then publish the entire `docs/` tree to the `gh-pages` branch, which GitHub Pages renders as a Jekyll site.

---

## Deployment Architecture

The following diagram illustrates how different deployment drivers interact with the core Horizon application and the final hosting environment.

**Diagram: Deployment Drivers and the docs/ Handoff Point**

```mermaid
flowchart TD
    subgraph "Application Layer [Code Entity Space]"
        H["horizon CLI\n(src/main.py)"]
        SM["StorageManager\n(src/storage/manager.py)"]
        DOCS["docs/\nhorizon-DATE-LANG.md"]
        H --> SM
        SM -->|save_daily_summary| DOCS
    end

    subgraph "Cloud Deployment [.github/workflows/]"
        GHA["daily-summary.yml.disabled"]
        GHA -->|uv run horizon --hours 24| H
    end

    subgraph "Self-Hosted [scripts/]"
        SH["daily-run.sh"]
        SH -->|uv run horizon --hours 24| H
    end

    subgraph "Containerized [Docker]"
        DF["Dockerfile"]
        DC["docker-compose.yml"]
        DC --> DF
        DF -->|ENTRYPOINT| H
    end

    subgraph "Hosting [GitHub Pages]"
        GP["gh-pages branch"]
        SITE["https://thysrael.github.io/Horizon"]
        DOCS -.->|peaceiris/actions-gh-pages| GP
        DOCS -.->|git worktree push| GP
        GP --> SITE
    end
```

Sources: [.github/workflows/daily-summary.yml.disabled:1-60](), [scripts/daily-run.sh:1-48](), [Dockerfile:1-46](), [docker-compose.yml:1-17]()

---

## Comparison of Deployment Methods

| Attribute | GitHub Actions | Local Shell Script | Docker / Compose |
|---|---|---|---|
| **Primary File** | `daily-summary.yml.disabled` | `daily-run.sh` | `docker-compose.yml` |
| **Trigger** | `workflow_dispatch` / Cron | Host `cron` | `restart: "no"` (Manual/Cron) |
| **Default Window** | 24 Hours | 24 Hours | 24 Hours |
| **Dependency Tool** | `uv sync` | `uv sync --quiet` | `uv sync --frozen` |
| **Environment** | GitHub Ubuntu Runner | Local Linux/macOS | `python:3.11-slim` |
| **Publishing** | `peaceiris/actions-gh-pages` | `git worktree` | Manual/Volume Mount |

---

## GitHub Actions Workflow

The workflow in `.github/workflows/daily-summary.yml.disabled` is designed for zero-infrastructure deployment. It uses `astral-sh/setup-uv` to manage the environment [ .github/workflows/daily-summary.yml.disabled:25-29]() and `peaceiris/actions-gh-pages` to handle the publication of the `docs/` folder [ .github/workflows/daily-summary.yml.disabled:51-60]().

The workflow includes a `schedule` trigger (UTC based) and a `workflow_dispatch` for manual runs [ .github/workflows/daily-summary.yml.disabled:3-9](). It maps GitHub Secrets (e.g., `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `HORIZON_WEBHOOK_URL`) to environment variables required by the application [ .github/workflows/daily-summary.yml.disabled:37-46]().

For details, see [GitHub Actions Workflow](#12.1).

Sources: [.github/workflows/daily-summary.yml.disabled:1-60]()

---

## Local Daily Script

The `scripts/daily-run.sh` script is intended for users running Horizon on their own servers via `cron` [ scripts/daily-run.sh:4](). It automates a four-phase pipeline:
1. **Sync**: Updates the local repository via `git pull --quiet origin main` [ scripts/daily-run.sh:17]().
2. **Environment**: Ensures dependencies are current via `uv sync --quiet` [ scripts/daily-run.sh:20]().
3. **Execution**: Runs `uv run horizon --hours 24` [ scripts/daily-run.sh:23]().
4. **Deployment**: Uses a temporary `git worktree` to push the contents of `docs/*` to the `gh-pages` branch without disrupting the current working directory [ scripts/daily-run.sh:28-45]().

For details, see [Local Daily Script](#12.2).

Sources: [scripts/daily-run.sh:1-48]()

---

## Docker Deployment

For containerized environments, Horizon provides a `Dockerfile` and a `docker-compose.yml` file. The `Dockerfile` uses `python:3.11-slim` and acquires the `uv` binary via a multi-stage copy [ Dockerfile:2-8](). It supports an `EXTRAS` build argument to install optional dependencies like `trafilatura` or `openbb` [ Dockerfile:18-30]().

The `docker-compose.yml` service mounts local `data` and `.env` files into the container [ docker-compose.yml:8-10](). It defaults to a 24-hour lookback window [ docker-compose.yml:16]().

For details, see [Docker Deployment](#12.3).

Sources: [Dockerfile:1-46](), [docker-compose.yml:1-17](), [.dockerignore:1-46]()

---

## The Handoff: `docs/` and Static Hosting

Regardless of the deployment method, the final output is written to the `docs/` directory. This directory is structured to be compatible with GitHub Pages:
* **Generated Summaries**: Markdown files are saved to `docs/` (e.g., `horizon-2023-10-27-en.md`).
* **Deployment Sync**: The `daily-run.sh` script copies `docs/*` to the `gh-pages` branch [ scripts/daily-run.sh:40]().
* **Persistence**: The GitHub Action uses `keep_files: true` to ensure historical summaries are not deleted during new deployments [ .github/workflows/daily-summary.yml.disabled:56]().

Sources: [.github/workflows/daily-summary.yml.disabled:51-60](), [scripts/daily-run.sh:39-45]()

---

# Page: GitHub Actions Workflow

# GitHub Actions Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/daily-summary.yml.disabled](.github/workflows/daily-summary.yml.disabled)

</details>



This page documents the `.github/workflows/daily-summary.yml` workflow file, which automates running Horizon in a GitHub-hosted cloud environment and publishing the generated summaries to GitHub Pages. It covers the trigger mechanism, each workflow step, required secrets, and branch management behavior.

For the local alternative that performs equivalent steps via a shell script and cron, see [Local Daily Script](12.2). For the Jekyll site that consumes the published output, see [Published Documentation Site](13).

---

## Overview

The workflow, named `Daily Horizon Summary`, runs on `ubuntu-latest` and performs two top-level functions:

1. Execute the `horizon` CLI to fetch, analyze, and generate Markdown summaries into `docs/`.
2. Push the contents of `docs/` to the `gh-pages` branch for Jekyll rendering via GitHub Pages.

**Workflow file:** [.github/workflows/daily-summary.yml.disabled:1-60]()

---

## Trigger Configuration

[.github/workflows/daily-summary.yml.disabled:3-8]()

The `on:` block defines how the automation is kicked off:

| Trigger | State | Description |
|---|---|---|
| `schedule` (cron) | **Active** | Runs daily at 23:00 UTC (`0 23 * * *`) to offset observed schedule delays. |
| `workflow_dispatch` | **Active** | Enables manual runs from the GitHub Actions UI. |

Sources: [.github/workflows/daily-summary.yml.disabled:3-8]()

---

## Permissions

[.github/workflows/daily-summary.yml.disabled:13-14]()

```yaml
permissions:
  contents: write
```

The `contents: write` permission is set at the job level. It is required for the `peaceiris/actions-gh-pages` action to commit and push to the `gh-pages` branch. Without it, the push would be rejected by GitHub's default read-only token policy for workflow runs.

Sources: [.github/workflows/daily-summary.yml.disabled:13-14]()

---

## Step-by-Step Breakdown

**Workflow step sequence diagram:**

```mermaid
flowchart TD
    T["workflow_dispatch or schedule trigger"]
    S1["actions/checkout@v6\nCheckout repository"]
    S2["actions/setup-python@v5\nPython 3.12"]
    S3["astral-sh/setup-uv@v6\nInstall uv 0.11.26"]
    S4["uv sync\nInstall dependencies"]
    S4b["Prepare Config\ncp data/config.github.json data/config.json"]
    S5["uv run horizon --hours 24\nExecute pipeline\n(secrets injected as env vars)"]
    S5b["Set DATE env var\ndate +'%Y-%m-%d'"]
    S6["peaceiris/actions-gh-pages@v4\nPush ./docs to gh-pages branch"]

    T --> S1 --> S2 --> S3 --> S4 --> S4b --> S5 --> S5b --> S6
```

Sources: [.github/workflows/daily-summary.yml.disabled:16-60]()

### Step 1 — Checkout Code
Checks out the repository at the default branch using `actions/checkout@v6`. This makes the full source tree available, including `data/config.github.json` and the `src/` package.

### Step 2 — Set Up Python
Installs CPython 3.12 on the runner using `actions/setup-python@v5`. The project targets Python 3.12 for modern async features.

### Step 3 — Install uv
Installs the [uv](https://github.com/astral-sh/uv) package manager (version `0.11.26`) using `astral-sh/setup-uv@v6`. Subsequent steps use `uv sync` and `uv run` rather than `pip`.

### Step 4 — Install Dependencies
Executes `uv sync` to resolve and install all project dependencies from `pyproject.toml` into the uv-managed virtual environment.

### Step 5 — Prepare Configuration
[.github/workflows/daily-summary.yml.disabled:33-34]()
Copies `data/config.github.json` to `data/config.json`. This ensures the workflow uses a configuration file specifically tailored for the GitHub Actions environment while keeping the local `config.json` git-ignored.

### Step 6 — Run Horizon
[.github/workflows/daily-summary.yml.disabled:36-46]()
Executes `uv run horizon --hours 24`. The `--hours 24` argument instructs the `HorizonOrchestrator` to fetch content from the last day.

Secrets are injected into the process environment at this step:

| Environment Variable | Secret Name | Purpose |
|---|---|---|
| `OPENAI_API_KEY` | `secrets.OPENAI_API_KEY` | OpenAI provider key |
| `ANTHROPIC_API_KEY` | `secrets.ANTHROPIC_API_KEY` | Anthropic provider key |
| `GOOGLE_API_KEY` | `secrets.GOOGLE_API_KEY` | Google Gemini provider key |
| `DEEPSEEK_API_KEY` | `secrets.DEEPSEEK_API_KEY` | DeepSeek provider key |
| `LWN_KEY` | `secrets.LWN_KEY` | LWN RSS feed authentication |
| `HORIZON_WEBHOOK_URL` | `secrets.HORIZON_WEBHOOK_URL` | Notification target |

### Step 7 — Deploy to GitHub Pages
[.github/workflows/daily-summary.yml.disabled:51-60]()
Uses `peaceiris/actions-gh-pages@v4` to publish the results.

| Parameter | Value | Effect |
|---|---|---|
| `publish_dir` | `./docs` | The source directory containing generated Markdown posts. |
| `publish_branch` | `gh-pages` | Target branch served by GitHub Pages. |
| `keep_files` | `true` | **Critical:** Retains existing summaries on the branch instead of wiping them. |
| `enable_jekyll` | `true` | Allows GitHub Pages to process the `docs/` folder via Jekyll. |

Sources: [.github/workflows/daily-summary.yml.disabled:33-60]()

---

## Data Flow Through the Workflow

This diagram maps the workflow steps to the code entities they invoke:

```mermaid
flowchart LR
    subgraph "Runner Environment"
        ENV_VARS["Secrets:\nOPENAI_API_KEY\nANTHROPIC_API_KEY\nDEEPSEEK_API_KEY\nHORIZON_WEBHOOK_URL"]
        CONF["data/config.github.json"]
        CLI["src/main.py\nhorizon --hours 24"]
        ORCH["src/orchestrator.py\nHorizonOrchestrator.run()"]
        STORE["src/storage/manager.py\nStorageManager.save_daily_summary()"]
        DOCS["./docs/_posts/\nhorizon-DATE-LANG.md"]
    end

    subgraph "GitHub Infrastructure"
        GHPAGES["gh-pages branch"]
        PAGES_SITE["GitHub Pages\nJekyll build"]
    end

    ENV_VARS --> CLI
    CONF -->|cp| CLI
    CLI --> ORCH
    ORCH --> STORE
    STORE --> DOCS
    DOCS -->|"peaceiris/actions-gh-pages\nkeep_files: true"| GHPAGES
    GHPAGES --> PAGES_SITE
```

Sources: [.github/workflows/daily-summary.yml.disabled:1-60]()

---

## Required GitHub Secrets

Navigate to **Settings → Secrets and variables → Actions** in the repository to configure these:

| Secret | Required? | Notes |
|---|---|---|
| `OPENAI_API_KEY` | Conditional | Required if using OpenAI-compatible providers. |
| `ANTHROPIC_API_KEY` | Conditional | Required if using Anthropic. |
| `GOOGLE_API_KEY` | Conditional | Required if using Gemini. |
| `DEEPSEEK_API_KEY` | Conditional | Required if using DeepSeek. |
| `HORIZON_WEBHOOK_URL` | Optional | Required for Webhook notifications. |
| `GITHUB_TOKEN` | Automatic | Provided by GitHub for branch deployment. |

Sources: [.github/workflows/daily-summary.yml.disabled:37-45]()

---

# Page: Local Daily Script

# Local Daily Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/daily-run.sh](scripts/daily-run.sh)

</details>



`scripts/daily-run.sh` is a self-contained Bash script designed for self-hosted, cron-scheduled execution of the Horizon pipeline. It handles the full daily cycle: updating the local repository, installing dependencies, running the content pipeline, and pushing the generated Jekyll site to the `gh-pages` branch.

This page covers only the local shell-based deployment path. For the cloud-based equivalent that runs on GitHub-hosted runners, see [GitHub Actions Workflow](#12.1). For details on what Horizon actually produces during the run step, see [Content Pipeline](#4). For the Jekyll site that is published by the deploy step, see [Published Documentation Site](#13).

---

## Invocation

The script is designed to be called either manually or via a system `cron` job.

**Manual:**
```bash
./scripts/daily-run.sh
```

**Cron (example — runs daily at 08:00):**
```bash
0 8 * * * /path/to/horizon/scripts/daily-run.sh >> /path/to/horizon/logs/cron.log 2>&1
```

The recommended cron form redirects both stdout and stderr to a log file, capturing all timestamped output from the script.

Sources: [scripts/daily-run.sh:1-5]()

---

## Error Handling and Shell Settings

The script opens with:

```bash
set -euo pipefail
```

| Flag | Meaning |
|------|---------|
| `-e` | Exit immediately if any command returns a non-zero status |
| `-u` | Treat any reference to an unset variable as an error |
| `-o pipefail` | A pipeline fails if any command in it fails (not just the last) |

Together these flags mean that any unexpected failure in any of the four phases aborts the script immediately, preventing partial or corrupted state from being silently ignored.

Sources: [scripts/daily-run.sh:6]()

---

## Directory Resolution

Before executing any phase, the script anchors itself to the project root regardless of the working directory from which `cron` invokes it:

```bash
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"
```

`SCRIPT_DIR` resolves to the `scripts/` directory [scripts/daily-run.sh:8-8](). `PROJECT_DIR` is its parent — the repository root [scripts/daily-run.sh:9-9](). All subsequent commands run relative to `PROJECT_DIR` [scripts/daily-run.sh:12-12]().

Sources: [scripts/daily-run.sh:8-12]()

---

## Four Sequential Phases

**Phase diagram — sequential execution flow:**

```mermaid
flowchart TD
    START["scripts/daily-run.sh starts"]
    P1["Phase 1: git pull --quiet origin main"]
    P2["Phase 2: uv sync --quiet"]
    P3["Phase 3: uv run horizon --hours 24"]
    P4["Phase 4: Deploy docs/ to gh-pages branch"]
    DONE["Done"]

    START --> P1 --> P2 --> P3 --> P4 --> DONE
```

Sources: [scripts/daily-run.sh:16-47]()

### Phase 1 — Pull Latest Code

```bash
git pull --quiet origin main
```

Fetches and merges the latest commits from `origin/main` into the local working copy [scripts/daily-run.sh:17-17](). The `--quiet` flag suppresses routine output; errors still propagate.

Sources: [scripts/daily-run.sh:16-17]()

### Phase 2 — Sync Dependencies

```bash
uv sync --quiet
```

Uses `uv` to install or update all Python dependencies declared in the project's lockfile [scripts/daily-run.sh:20-20](). This ensures the environment is consistent with the latest pulled code before running Horizon.

Sources: [scripts/daily-run.sh:19-20]()

### Phase 3 — Run Horizon

```bash
uv run horizon --hours 24
```

Invokes the `horizon` CLI entry point via `uv run`, passing `--hours 24` to fetch content from the past 24 hours [scripts/daily-run.sh:23-23](). This executes the full content pipeline: scraping, deduplication, AI scoring, enrichment, summary generation, and writing output files into `data/summaries/` and `docs/_posts/`.

Sources: [scripts/daily-run.sh:22-23]()

### Phase 4 — Deploy to `gh-pages`

This phase copies the contents of `docs/` into the `gh-pages` branch using a Git worktree, so the main branch checkout is never disturbed.

**Worktree-based deploy flow:**

```mermaid
sequenceDiagram
    participant "daily-run.sh" as SCRIPT
    participant "git (local)" as GIT
    participant "origin" as REMOTE
    participant "$TMPDIR (worktree)" as WORKTREE

    SCRIPT->>GIT: "mktemp -d → $TMPDIR"
    SCRIPT->>GIT: "trap cleanup EXIT"
    GIT->>GIT: "git worktree prune"
    SCRIPT->>REMOTE: "git fetch --quiet origin gh-pages"
    SCRIPT->>GIT: "git worktree add --detach $TMPDIR origin/gh-pages"
    GIT->>WORKTREE: "checks out gh-pages into $TMPDIR"
    SCRIPT->>WORKTREE: "cp -r docs/* $TMPDIR/"
    SCRIPT->>WORKTREE: "git add -A"
    SCRIPT->>WORKTREE: "git commit -m 'Daily Summary: YYYY-MM-DD'"
    WORKTREE->>REMOTE: "git push origin HEAD:gh-pages"
    SCRIPT->>GIT: "cleanup (git worktree remove --force $TMPDIR)"
```

Sources: [scripts/daily-run.sh:25-47]()

#### Temporary Directory and Cleanup Guarantee

```bash
TMPDIR=$(mktemp -d)
cleanup() {
    cd "$PROJECT_DIR"
    git worktree remove --force "$TMPDIR" 2>/dev/null || rm -rf "$TMPDIR"
}
trap cleanup EXIT
```

`mktemp -d` creates an isolated temporary directory [scripts/daily-run.sh:29-29](). The `trap cleanup EXIT` line registers a handler that attempts to remove the git worktree and delete `$TMPDIR` whenever the script exits [scripts/daily-run.sh:30-34](). This ensures the worktree is never left behind as orphaned disk state.

Sources: [scripts/daily-run.sh:29-34]()

#### Worktree Commit and Push

```bash
git worktree prune
git fetch --quiet origin gh-pages
git worktree add --detach "$TMPDIR" origin/gh-pages
cp -r docs/* "$TMPDIR/"
cd "$TMPDIR"
git add -A
git commit -m "Daily Summary: $(date '+%Y-%m-%d')" || { echo "$LOG_PREFIX Nothing to commit."; exit 0; }
git push origin HEAD:gh-pages
```

The script fetches the remote `gh-pages` branch [scripts/daily-run.sh:37-37]() and adds it as a detached worktree in the temporary directory [scripts/daily-run.sh:39-39](). It then copies the generated site content from `docs/` into the worktree [scripts/daily-run.sh:40-40](). 

If there are no changes to `docs/` since the last run, `git commit` exits non-zero. The `|| { ...; exit 0; }` guard catches this specific case and exits cleanly rather than letting `set -e` treat it as a fatal error [scripts/daily-run.sh:44-44](). Finally, it pushes the commit back to the remote `gh-pages` branch [scripts/daily-run.sh:45-45]().

Sources: [scripts/daily-run.sh:36-45]()

---

## Logging

All output is prefixed with a timestamp using:

```bash
LOG_PREFIX="[$(date '+%Y-%m-%d %H:%M:%S')]"
```

Explicit log lines are emitted at the start of the script [scripts/daily-run.sh:14-14](), at the start of the deploy phase [scripts/daily-run.sh:26-26](), and at completion [scripts/daily-run.sh:47-47](). When redirected to a file via cron, these prefix all log entries with wall-clock time for easy diagnosis.

Sources: [scripts/daily-run.sh:10, 14, 26, 47]()

---

## Full Script Execution Map

**Code-entity-level diagram of all operations:**

```mermaid
flowchart TD
    CRON["cron: 0 8 * * *"]
    ENTRY["scripts/daily-run.sh"]

    subgraph "Setup"
        DIRS["SCRIPT_DIR / PROJECT_DIR resolution"]
        SHELL["set -euo pipefail"]
        LOG["LOG_PREFIX timestamp"]
    end

    subgraph "Phase1 [git pull]"
        PULL["git pull --quiet origin main"]
    end

    subgraph "Phase2 [uv sync]"
        SYNC["uv sync --quiet"]
    end

    subgraph "Phase3 [horizon run]"
        HORIZON["uv run horizon --hours 24"]
        DOCS["docs/ files updated"]
    end

    subgraph "Phase4 [deploy]"
        PRUNE["git worktree prune"]
        FETCH["git fetch --quiet origin gh-pages"]
        MKTEMP["mktemp -d -> TMPDIR"]
        TRAP["trap cleanup EXIT"]
        WORKTREE["git worktree add --detach TMPDIR origin/gh-pages"]
        CP["cp -r docs/* TMPDIR/"]
        COMMIT["git commit -m Daily Summary: DATE"]
        PUSH["git push origin HEAD:gh-pages"]
        CLEANUP["cleanup: git worktree remove --force TMPDIR"]
    end

    CRON --> ENTRY
    ENTRY --> SHELL
    ENTRY --> DIRS
    ENTRY --> LOG
    LOG --> PULL
    PULL --> SYNC
    SYNC --> HORIZON
    HORIZON --> DOCS
    DOCS --> PRUNE
    PRUNE --> FETCH
    FETCH --> MKTEMP
    MKTEMP --> TRAP
    TRAP --> WORKTREE
    WORKTREE --> CP
    CP --> COMMIT
    COMMIT --> PUSH
    PUSH --> CLEANUP
```

Sources: [scripts/daily-run.sh:1-47]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [docs/extractors.md](docs/extractors.md)

</details>



The Horizon system supports containerized execution via Docker, providing a consistent environment for the content aggregation and AI pipeline. This deployment method leverages the `uv` package manager for high-performance dependency resolution and ensures that the local data state is persisted across container restarts through volume mounting.

## Dockerfile Build Pipeline

The `Dockerfile` is optimized for size and speed, using a multi-stage approach to acquire the `uv` binary and a slim Python base.

### Build Stages and Environment
1.  **Base Image**: The image uses `python:3.11-slim` to minimize the attack surface and final image size [Dockerfile:2-2]().
2.  **Binary Acquisition**: The `uv` binary is copied directly from the official Astral `uv` image [Dockerfile:8-8]().
3.  **Project Assembly**: Essential files (`pyproject.toml`, `uv.lock`, `README.md`) and the source code directory (`src`) are copied into the `/app` working directory [Dockerfile:11-14]().
4.  **Optional Extras**: The build supports an `EXTRAS` build argument (e.g., `trafilatura`, `openbb`). A shell script within the `RUN` command parses this comma-separated list to append `--extra` flags to the installation command [Dockerfile:18-29](). This is particularly useful for including the `trafilatura` content extractor [docs/extractors.md:56-57]().
5.  **Dependency Installation**: The `uv sync --frozen --no-dev` command is used to install dependencies. The `--frozen` flag ensures that the `uv.lock` file is strictly followed [Dockerfile:30-30]().
6.  **Security**: A non-privileged user `horizon` (UID 10001) is created to own the `/app` directory and run the process, following security best practices [Dockerfile:33-41]().
7.  **Execution Model**: The container uses `uv run horizon` as its `ENTRYPOINT`. This allows the container to act as an executable, where any arguments passed to the container (like `--hours`) are appended to the `horizon` CLI command [Dockerfile:44-44]().

### Build Context Management
To keep the build context clean and the image size small, the `.dockerignore` file excludes local virtual environments, Git history, and existing data artifacts [ .dockerignore:1-46](). Specifically, it ignores:
*   Local `data/*` except for `config.example.json` and `presets.json` [ .dockerignore:32-34]().
*   Sensitive `.env` files [ .dockerignore:31-31]().
*   The `docs/` directory and most Markdown files [ .dockerignore:25-26]().

**Sources:** [Dockerfile:1-46](), [.dockerignore:1-46](), [docs/extractors.md:46-58]()

## Service Definition (docker-compose.yml)

The `docker-compose.yml` file defines the `horizon` service, orchestrating the interaction between the containerized application and the host filesystem.

### Volume Mounts and Persistence
Persistence is handled via two critical bind mounts:
*   **`/app/data`**: Maps the local `./data` directory to the container. This ensures that `config.json`, generated summaries, and `subscribers.json` persist between container runs [docker-compose.yml:9-9]().
*   **`/app/.env`**: Maps the local environment file as a read-only volume [docker-compose.yml:10-10]().

### Runtime Configuration
*   **Timezone**: The `TZ` environment variable is set to `UTC` by default to ensure consistent scheduling [docker-compose.yml:12-12]().
*   **Restart Policy**: Set to `"no"` by default in the provided configuration, as it is often used for scheduled cron-like tasks rather than a long-running daemon [docker-compose.yml:13-13]().
*   **Default Command**: The service is configured with `command: ["--hours", "24"]`, instructing Horizon to process the last 24 hours of content upon startup [docker-compose.yml:16-16]().

**Sources:** [docker-compose.yml:1-17]()

## Deployment Workflows

The Docker setup supports both automated background execution and manual one-time tasks.

### Manual One-Time Run
To trigger a manual fetch and analysis (e.g., for testing), users can use:
`docker compose run --rm horizon`
The `--rm` flag ensures the temporary container is removed after the execution completes [docker-compose.yml:15-15]().

### Deployment Data Flow
The following diagram illustrates how the Docker container interacts with the host and external APIs:

**Docker Component Interaction**
```mermaid
graph TD
    subgraph "Host Filesystem"
        ENV[".env file"]
        DATA["./data/ (Config & Summaries)"]
    end

    subgraph "Docker Container: horizon"
        direction TB
        ENTRY["ENTRYPOINT: uv run horizon"]
        APP["HorizonOrchestrator"]
        UV["uv sync (Runtime)"]
    end

    subgraph "External"
        APIs["Content Sources & AI Providers"]
    end

    ENV -.->|Read-Only Mount| APP
    DATA <-->|Read/Write Volume| APP
    ENTRY --> APP
    APP <--> APIs
```

**Docker Build Pipeline**
```mermaid
graph LR
    subgraph "Build Time (Dockerfile)"
        BASE["python:3.11-slim"] --> UV_BIN["Install uv binary"]
        UV_BIN --> COPY_SRC["Copy src/ & profiles/"]
        COPY_SRC --> SYNC["uv sync --frozen"]
        ARG["EXTRAS build-arg"] --> SYNC
    end
    
    SYNC --> IMAGE["Horizon Image"]
    
    subgraph "Runtime (docker-compose)"
        IMAGE --> RUN["uv run horizon --hours 24"]
    end
```

**Sources:** [Dockerfile:1-46](), [docker-compose.yml:1-17]()

### Implementation Details Table

| Feature | Implementation | File Reference |
| :--- | :--- | :--- |
| **Base OS** | `python:3.11-slim` | [Dockerfile:2]() |
| **Package Manager** | `uv` (binary from `ghcr.io/astral-sh/uv`) | [Dockerfile:8]() |
| **Entry Point** | `uv run horizon` | [Dockerfile:44]() |
| **Optional Features** | `EXTRAS` build-arg for `trafilatura`, etc. | [Dockerfile:18-30]() |
| **Persistence** | Bind mount `./data` to `/app/data` | [docker-compose.yml:9]() |
| **Secrets** | Bind mount `.env` to `/app/.env` | [docker-compose.yml:10]() |
| **Default Window** | `--hours 24` | [docker-compose.yml:16]() |
| **Environment** | `PYTHONUNBUFFERED=1` | [Dockerfile:40]() |

**Sources:** [Dockerfile:1-46](), [docker-compose.yml:1-17]()

---

# Page: Published Documentation Site

# Published Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [docs/_config.yml](docs/_config.yml)
- [docs/_includes/head-custom.html](docs/_includes/head-custom.html)
- [docs/assets/css/horizon.css](docs/assets/css/horizon.css)
- [docs/assets/js/horizon.js](docs/assets/js/horizon.js)
- [docs/assets/one_news_en.png](docs/assets/one_news_en.png)
- [docs/assets/one_news_zh.png](docs/assets/one_news_zh.png)
- [docs/assets/overview_en.png](docs/assets/overview_en.png)
- [docs/assets/overview_zh.png](docs/assets/overview_zh.png)
- [docs/assets/terminal_log.png](docs/assets/terminal_log.png)
- [docs/feed-en.xml](docs/feed-en.xml)
- [docs/feed-zh.xml](docs/feed-zh.xml)
- [docs/index.md](docs/index.md)

</details>



This page describes the static site hosted under the `docs/` directory. It covers the Jekyll configuration, the `index.md` homepage layout, Liquid template loops for multilingual content, custom CSS/JS assets for enhanced UI, and RSS feed generation.

---

## Overview

Horizon publishes its generated summaries as a Jekyll static site served from the `gh-pages` branch. The site root is `docs/`. When the pipeline runs, it writes daily summary Markdown files (with Jekyll front matter) into `docs/_posts/`. GitHub Pages then builds and serves the site at:

```
https://thysrael.github.io/Horizon
```

---

## Jekyll Configuration

The site is configured in [docs/_config.yml:1-24]().

| Field | Value | Purpose |
|---|---|---|
| `theme` | `jekyll-theme-cayman` | Base visual theme [docs/_config.yml:1]() |
| `title` | `Horizon Daily` | Site-wide title [docs/_config.yml:2]() |
| `description` | `AI-curated daily digest...` | Site subtitle [docs/_config.yml:3]() |
| `baseurl` | `/Horizon` | Subpath for all relative URLs [docs/_config.yml:4]() |
| `url` | `https://thysrael.github.io` | Root hostname [docs/_config.yml:5]() |
| `markdown` | `kramdown` | Markdown renderer [docs/_config.yml:8]() |
| `future` | `true` | Allows posts dated in the future to be published [docs/_config.yml:9]() |
| `plugins` | `jekyll-feed` | Enables RSS feed generation [docs/_config.yml:11]() |

The `defaults` block in [docs/_config.yml:18-24]() applies `layout: default` to all posts, ensuring every file in `_posts/` inherits the Cayman theme layout automatically.

Sources: [docs/_config.yml:1-24]()

---

## Directory Structure

The following diagram maps out the key files and directories in `docs/` and how they relate to the site build.

**`docs/` Directory Layout**

```mermaid
flowchart TD
    docs["docs/"]
    config["_config.yml\n(site settings)"]
    index["index.md\n(homepage)"]
    posts["_posts/\nhorizon-YYYY-MM-DD-{lang}.md"]
    feeds["feed-zh.xml / feed-en.xml\n(RSS Feeds)"]
    includes["_includes/"]
    headcustom["head-custom.html\n(favicon & asset injection)"]
    assets["assets/"]
    css["css/horizon.css\n(Custom Styles)"]
    js["js/horizon.js\n(Dynamic UI)"]

    docs --> config
    docs --> index
    docs --> posts
    docs --> feeds
    docs --> includes
    docs --> assets
    includes --> headcustom
    assets --> css
    assets --> js
```

Sources: [docs/_config.yml:1-24](), [docs/index.md:1-57](), [docs/_includes/head-custom.html:1-15](), [docs/assets/css/horizon.css:1-192](), [docs/assets/js/horizon.js:1-132]()

---

## Homepage (`index.md`)

The homepage at [docs/index.md:1-57]() uses the `default` Jekyll layout and contains two post-listing sections: one for Chinese digests (`#lang-zh`) and one for English digests (`#lang-en`).

### Liquid Template Post Loops

Each section uses a Liquid `where` filter to select posts by the `lang` front matter field, then iterates up to 20 posts.

**Post Listing Logic**

```mermaid
flowchart LR
    siteposts["site.posts\n(all _posts/ files)"]
    zhfilter["where: lang, zh\n→ zh_posts"]
    enfilter["where: lang, en\n→ en_posts"]
    zhlimit["limit: 20\nrender as list items"]
    enlimit["limit: 20\nrender as list items"]
    zhelse["else: 暂无内容"]
    enelse["else: No posts yet"]

    siteposts --> zhfilter --> zhlimit
    siteposts --> enfilter --> enlimit
    zhlimit -.-> zhelse
    enlimit -.-> enelse
```

The loop outputs each post as a `<li>` with an anchor whose text is the post date formatted as `YYYY-MM-DD` [docs/index.md:21-29]()[docs/index.md:46-54]().

Sources: [docs/index.md:1-57]()

---

## Custom Assets (CSS/JS)

Horizon enhances the default Cayman theme with custom styles and scripts to handle scoring visualization and language toggling.

### Custom Styles (`horizon.css`)
Located at [docs/assets/css/horizon.css:1-192](), this file defines:
- **Dark Mode Support**: Uses `@media (prefers-color-scheme: dark)` to override background and text colors using variables like `--hz-bg` [docs/assets/css/horizon.css:18-29]().
- **Score Badges**: Classes like `.score-badge[data-tier="high"]` provide colored backgrounds (rose, orange, gold, lavender) for AI scores [docs/assets/css/horizon.css:75-91]().
- **Semantic Overrides**: Custom styling for `.source-line` (with a left border) and `.tag-line` (pill-style tags) [docs/assets/css/horizon.css:93-114]().
- **Language Toggle**: Styles for the fixed top-right language switcher `lang-toggle` [docs/assets/css/horizon.css:155-192]().

### Dynamic UI (`horizon.js`)
Located at [docs/assets/js/horizon.js:1-132](), this script executes on `DOMContentLoaded`:
- **`processScoreBadges()`**: Scans for the pattern `⭐️ N/10` in headers or list items and replaces them with HTML `<span class="score-badge">` elements [docs/assets/js/horizon.js:5-22]().
- **`markSemanticElements()`**: Identifies paragraphs starting with "Tags:" or source identifiers (e.g., `rss`, `reddit`, `github`) and applies appropriate CSS classes [docs/assets/js/horizon.js:25-42]().
- **`setupLanguageToggle()`**: Creates the EN/中文 toggle buttons, manages `localStorage` for preferences, and toggles visibility of `#lang-zh` and `#lang-en` sections on the index page [docs/assets/js/horizon.js:45-125]().

Sources: [docs/assets/css/horizon.css:1-192](), [docs/assets/js/horizon.js:1-132]()

---

## RSS Feeds

Horizon provides language-specific Atom feeds:
- **`feed-zh.xml`**: Filters for `lang: "zh"` and limits to the 7 most recent entries [docs/feed-zh.xml:12-21]().
- **`feed-en.xml`**: Filters for `lang: "en"` and limits to the 7 most recent entries [docs/feed-en.xml:12-21]().

Both feeds are linked in the `head-custom.html` as alternate links [docs/_includes/head-custom.html:5-6]() and displayed as icons on the homepage [docs/index.md:18]()[docs/index.md:43]().

Sources: [docs/feed-zh.xml:1-22](), [docs/feed-en.xml:1-22](), [docs/_includes/head-custom.html:5-6]()

---

## Custom Favicon

The favicon is injected via [docs/_includes/head-custom.html:1-3](). It uses an inline SVG data URI of a sunrise emoji (`🌅`):

```html
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>🌅</text></svg>">
```

This ensures the icon works without hosting external `.ico` or `.png` files and adapts to the `/Horizon` subpath.

Sources: [docs/_includes/head-custom.html:1-3]()

---

## Deployment Flow

The site is updated by two distinct processes:
1. **Content Updates**: The `horizon` pipeline (running via `daily-summary.yml`) writes new posts to `docs/_posts/`.
2. **Site Structure Updates**: The `deploy-docs.yml` workflow triggers on pushes to the `main` branch that modify the `docs/` directory [.github/workflows/deploy-docs.yml:1-28](). It uses `peaceiris/actions-gh-pages` to publish the directory to the `gh-pages` branch with `enable_jekyll: true` [.github/workflows/deploy-docs.yml:21-27]().

**Site Update Architecture**

```mermaid
flowchart TD
    pipeline["Daily Pipeline\n(daily-summary.yml)"]
    manual["Manual Docs Edit\n(main branch)"]
    docsdir["docs/ folder"]
    action["peaceiris/actions-gh-pages\n(deploy-docs.yml)"]
    ghp["GitHub Pages\n(gh-pages branch)"]

    pipeline -- "Writes _posts/" --> docsdir
    manual -- "Updates assets/config" --> docsdir
    docsdir --> action --> ghp
```

Sources: [.github/workflows/deploy-docs.yml:1-28]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/configuration.md](docs/configuration.md)
- [src/ai/enricher.py](src/ai/enricher.py)
- [src/ai/prompting/enrichment.py](src/ai/prompting/enrichment.py)
- [src/models.py](src/models.py)
- [src/orchestrator.py](src/orchestrator.py)
- [src/processing/profiles.py](src/processing/profiles.py)
- [tests/test_enricher.py](tests/test_enricher.py)

</details>



This glossary defines the technical terms, architectural concepts, and domain-specific jargon used within the Horizon codebase. It serves as a reference for onboarding engineers to understand the relationships between system components and their underlying code representations.

## Core Concepts & AI Pipeline

The Horizon pipeline is structured into distinct stages, transitioning from raw data fetching to AI-driven enrichment and summary generation.

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **ContentItem** | The universal data model representing a single piece of information (article, tweet, release) regardless of its origin. Includes a `processing` field for AI results. | [src/models.py:103-119]() |
| **Orchestrator** | The central coordinator (`HorizonOrchestrator`) that sequences the pipeline stages and manages service initialization. | [src/orchestrator.py:168-210]() |
| **Processing Profile** | A set of prompts and configurations (analysis, match, enrichment) that define how specific types of content are handled. | [src/processing/profiles.py:62-73]() |
| **Content Analysis** | The first AI pass where items are scored (0-10) and categorized using profile-driven prompts. | [src/ai/analyzer.py:30-45]() |
| **Content Enrichment** | The second AI pass for high-scoring items involving tool-augmented generation (e.g., web search) and bilingual background generation. | [src/ai/enricher.py:113-130]() |
| **Topic Deduplication** | Semantic analysis using AI to identify and group items that cover the same real-world event, even if URLs differ. | [src/orchestrator.py:535-570]() |
| **Cross-Source Dedup** | Merging items from different scrapers that share the same normalized URL (stripping tracking params like `utm_`). | [src/orchestrator.py:53-79]() |
| **Content Extractor** | A subsystem for pulling full text from URLs, primarily used by the RSS scraper to move beyond feed snippets. | [src/extractors/base.py:10-25]() |

### AI Pipeline Data Flow
This diagram illustrates the transition of a `ContentItem` through the system, mapping natural language stages to the class methods that handle them.

**Pipeline Stage Transitions**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Aggregation"] --> B["Filtering"]
        B --> C["Deep Analysis"]
        C --> D["Reporting"]
    end

    subgraph "Code Entity Space"
        direction LR
        S["BaseScraper.fetch()"] -- "List[ContentItem]" --> O["HorizonOrchestrator.run()"]
        O -- "batch" --> CA["ContentAnalyzer.analyze_batch()"]
        CA -- "score >= threshold" --> CE["ContentEnricher.enrich_batch()"]
        CE -- "enriched items" --> DS["DailySummarizer.generate_summary()"]
    end

    A -.-> S
    B -.-> CA
    C -.-> CE
    D -.-> DS
```
**Sources:** [src/orchestrator.py:326-480](), [src/ai/analyzer.py:75-100](), [src/ai/enricher.py:181-215](), [src/models.py:95-101]()

---

## Configuration & Models

Horizon uses Pydantic for strict configuration validation and environment variable expansion.

*   **`Config`**: The root configuration object encompassing AI, Sources, Processing, and Notification settings [src/models.py:465-485]().
*   **`AIProvider`**: An Enum defining supported backends like `OPENAI`, `ANTHROPIC`, `GEMINI`, `DEEPSEEK`, and `OLLAMA` [src/models.py:121-132]().
*   **`SourceType`**: An Enum for supported scrapers (e.g., `GITHUB`, `GDELT`, `GOOGLE_NEWS`) [src/models.py:10-23]().
*   **`StorageManager`**: Handles persistence of daily summaries, config backups, and subscriber lists [src/storage/manager.py:22-50]().

### Configuration Structure
**Config Entity Mapping**
```mermaid
classDiagram
    class Config {
        +AIConfig ai
        +SourcesConfig sources
        +ProcessingConfig processing
        +WebhookConfig webhook
    }
    class AIConfig {
        +AIProvider provider
        +str provider_chain
        +float temperature
        +List[str] languages
    }
    class SourcesConfig {
        +List[GitHubSourceConfig] github
        +GDELTConfig gdelt
        +GoogleNewsConfig google_news
        +TwitterPlaywrightConfig twitter
    }
    Config *-- AIConfig
    Config *-- SourcesConfig
```
**Sources:** [src/models.py:187-215](), [src/models.py:408-435](), [src/models.py:465-485]()

---

## Scraper Subsystem

Scrapers are the entry points for data. Every scraper inherits from a base interface and is invoked concurrently by the Orchestrator.

*   **`BaseScraper`**: Abstract base class requiring an `async fetch(since: datetime)` implementation.
*   **`TwitterPlaywrightScraper`**: A cookie-based scraper using Playwright to fetch tweets without official API keys [src/scrapers/twitter_playwright.py:35-60]().
*   **`GDELTScraper`**: Queries the GDELT 2.0 DOC API for global news events using language and country filters [src/scrapers/gdelt.py:15-40]().
*   **`GoogleNewsScraper`**: Fetches localized news via Google News RSS search queries [src/scrapers/google_news.py:12-35]().
*   **`TelegramScraper`**: Parses public `t.me/s/` HTML pages using BeautifulSoup [src/scrapers/telegram.py:20-50]().

---

## Delivery & Integration

Horizon supports multiple delivery channels and a programmatic interface via MCP.

### Webhook Notifier
A service that sends formatted payloads to chat platforms. It uses a custom placeholder engine (`_render`) to inject content into templates [src/services/webhook.py:115-180]().
*   **Feishu/Lark Card 2.0**: Specialized rendering using `collapsible_panel` for high-density information [src/services/webhook.py:220-250]().
*   **Placeholder Syntax**: Supports modifiers like `#{summary?limit=500&split=---}` for content truncation [src/services/webhook.py:48-80]().

### MCP (Model Context Protocol)
The MCP server allows LLMs to interact with the Horizon pipeline as a set of tools.
*   **`HorizonPipelineService`**: A staged execution model that allows running the pipeline in parts: `raw` → `scored` → `filtered` → `enriched` [src/mcp/service.py:55-70]().
*   **`RunStore`**: A specialized storage layer for MCP that persists the state of intermediate pipeline stages [src/mcp/service.py:72-85]().

**MCP Service Architecture**
```mermaid
graph LR
    subgraph "MCP Interface"
        T1["hz_fetch_items"]
        T2["hz_score_items"]
        T3["hz_filter_items"]
    end

    subgraph "Internal Logic"
        HPS["HorizonPipelineService"]
        RS["RunStore"]
        ORC["HorizonOrchestrator"]
    end

    T1 --> HPS
    T2 --> HPS
    T3 --> HPS
    HPS --> ORC
    HPS --> RS
```
**Sources:** [src/mcp/server.py:30-100](), [src/mcp/service.py:120-200]()

---

## AI & Processing Terminology

*   **Provider Chain**: A configuration string (e.g., `anthropic,openai`) that allows the `ChainedAIClient` to fall back to a secondary provider if the primary fails [src/ai/client.py:265-290]().
*   **Grounding Rules**: The `GROUNDING_RULES` constant in the enricher ensures the AI prioritizes the source item over external tool results [src/ai/prompting/enricher.py:11-16]().
*   **Tool Planning**: The stage where the AI decides which external tools (like `web_search`) are needed for a specific enrichment block [src/ai/enricher.py:230-260]().
*   **Primary Block**: A designated enrichment block that serves as the main summary/lead for an artifact [src/processing/profiles.py:42-46]().

**Sources:** [src/ai/client.py:265-290](), [src/ai/enricher.py:230-260](), [src/ai/prompting/enricher.py:11-16](), [src/processing/profiles.py:42-46]()