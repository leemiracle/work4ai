<!-- source: DeepWiki mcp.deepwiki.com · repo Thysrael/Horizon · page 1 Overview · fetched 2026-11-19 -->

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

