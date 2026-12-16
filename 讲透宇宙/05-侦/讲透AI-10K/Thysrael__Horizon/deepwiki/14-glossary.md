<!-- source: DeepWiki mcp.deepwiki.com · repo Thysrael/Horizon · page 14 Glossary · fetched 2026-11-19 -->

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