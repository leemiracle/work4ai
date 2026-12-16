<!-- source: DeepWiki mcp.deepwiki.com · repo Thysrael/Horizon · page 3 System Architecture · fetched 2026-11-19 -->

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

