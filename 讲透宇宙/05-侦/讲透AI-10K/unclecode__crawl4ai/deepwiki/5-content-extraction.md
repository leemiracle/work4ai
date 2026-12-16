<!-- source: DeepWiki mcp.deepwiki.com · repo unclecode/crawl4ai · page 5 Content Extraction · fetched 2026-11-19 -->

# Content Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/chunking_strategy.py](crawl4ai/chunking_strategy.py)
- [crawl4ai/config.py](crawl4ai/config.py)
- [crawl4ai/extraction_strategy.py](crawl4ai/extraction_strategy.py)
- [crawl4ai/model_loader.py](crawl4ai/model_loader.py)
- [crawl4ai/prompts.py](crawl4ai/prompts.py)
- [crawl4ai/utils.py](crawl4ai/utils.py)
- [docs/examples/quickstart.py](docs/examples/quickstart.py)
- [docs/md_v2/advanced/adaptive-strategies.md](docs/md_v2/advanced/adaptive-strategies.md)
- [docs/md_v2/api/strategies.md](docs/md_v2/api/strategies.md)
- [docs/md_v2/core/quickstart.md](docs/md_v2/core/quickstart.md)
- [docs/md_v2/extraction/llm-strategies.md](docs/md_v2/extraction/llm-strategies.md)
- [docs/md_v2/extraction/no-llm-strategies.md](docs/md_v2/extraction/no-llm-strategies.md)
- [tests/general/test_generate_schema_usage.py](tests/general/test_generate_schema_usage.py)
- [tests/test_source_sibling_selector.py](tests/test_source_sibling_selector.py)

</details>



## Purpose and Scope

Content extraction strategies in Crawl4AI transform processed web content (HTML or markdown) into structured JSON data. These strategies are implemented as classes inheriting from the abstract `ExtractionStrategy` base class defined in [crawl4ai/extraction_strategy.py:86-104]().

The extraction layer sits after content processing in the crawl pipeline:
1. Browser fetches and renders HTML via `AsyncPlaywrightCrawlerStrategy`.
2. `LXMLWebScrapingStrategy` cleans HTML ([Content Scraping Strategies](#4.1)).
3. Optional content filters reduce noise ([Content Filtering Strategies](#4.3)).
4. `ExtractionStrategy` transforms content into structured data.
5. Result is returned in `CrawlResult.extracted_content` as a JSON string.

Extraction strategies receive one of three content formats based on the `input_format` parameter [crawl4ai/extraction_strategy.py:91-103]():
- `"markdown"`: `result.markdown.raw_markdown` (default).
- `"fit_markdown"`: Filtered markdown after `BM25ContentFilter` or `PruningContentFilter`.
- `"html"`: `result.cleaned_html` from the scraping strategy.

This page covers the strategy pattern architecture and common behaviors. For implementation details:
- LLM-powered extraction: [LLM-Powered Extraction](#5.1) — Covers `LLMExtractionStrategy`, Pydantic schemas, and multi-provider support.
- CSS and XPath extraction: [CSS and XPath Extraction](#5.2) — Explains `JsonCssExtractionStrategy` and `JsonXPathExtractionStrategy` for fast, local extraction.
- Semantic extraction: [Semantic Extraction](#5.3) — Documents `CosineStrategy` for clustering content based on vector embeddings.
- Table extraction: [Table Extraction](#5.4) — Explains specialized logic for tabular data retrieval.

**Sources:** [crawl4ai/extraction_strategy.py:86-115](), [crawl4ai/models.py:1-50]()

## Strategy Pattern Architecture

The extraction strategy system implements the Strategy pattern with `ExtractionStrategy` as the abstract base class. All concrete strategies implement the same interface, allowing runtime selection via `CrawlerRunConfig.extraction_strategy`.

### ExtractionStrategy Class Hierarchy

```mermaid
classDiagram
    class ExtractionStrategy {
        <<abstract>>
        +input_format: str
        +verbose: bool
        +extract(url: str, html: str, **kwargs)* List~Dict~
        +run(url: str, sections: List~str~, **kwargs) List~Dict~
        +arun(url: str, sections: List~str~, **kwargs) List~Dict~
    }
    
    class NoExtractionStrategy {
        +extract(url: str, html: str, **kwargs) List~Dict~
    }
    
    class LLMExtractionStrategy {
        +llm_config: LLMConfig
        +schema: Dict
        +extraction_type: str
        +apply_chunking: bool
        +extract(url: str, html: str, **kwargs) List~Dict~
    }
    
    class CosineStrategy {
        +semantic_filter: str
        +word_count_threshold: int
        +model_name: str
        +extract(url: str, html: str, **kwargs) List~Dict~
    }
    
    class JsonCssExtractionStrategy {
        +schema: Dict
        +extract(url: str, html: str, **kwargs) List~Dict~
    }
    
    class JsonXPathExtractionStrategy {
        +schema: Dict
        +extract(url: str, html: str, **kwargs) List~Dict~
    }
    
    ExtractionStrategy <|-- NoExtractionStrategy
    ExtractionStrategy <|-- LLMExtractionStrategy
    ExtractionStrategy <|-- CosineStrategy
    ExtractionStrategy <|-- JsonCssExtractionStrategy
    ExtractionStrategy <|-- JsonXPathExtractionStrategy
```

**Sources:** [crawl4ai/extraction_strategy.py:86-115](), [crawl4ai/extraction_strategy.py:149-158](), [crawl4ai/extraction_strategy.py:172-203]()

### Core Methods and Invocation Flow

`ExtractionStrategy` defines three processing methods [crawl4ai/extraction_strategy.py:106-147]():

| Method | Signature | Implementation | Purpose |
|--------|-----------|----------------|---------|
| `extract()` | `extract(url, html, **kwargs)` | Abstract | Process single content block into structured data. |
| `run()` | `run(url, sections, **kwargs)` | Sync | Process multiple sections in parallel using `ThreadPoolExecutor`. |
| `arun()` | `arun(url, sections, **kwargs)` | Async | Async version that runs `run()` in a thread pool via `asyncio.to_thread`. |

**Code Entity Mapping Sequence:**

```mermaid
sequenceDiagram
    participant User
    participant AWC as "AsyncWebCrawler"
    participant CRC as "CrawlerRunConfig"
    participant Strat as "ExtractionStrategy"
    participant Concrete as "LLMExtractionStrategy"

    User->>CRC: Set extraction_strategy
    User->>AWC: arun(url, config=CRC)
    AWC->>Strat: arun(url, sections=[content])
    Note over Strat: calls asyncio.to_thread(self.run) [crawl4ai/extraction_strategy.py:146]
    Strat->>Strat: run(url, sections) [crawl4ai/extraction_strategy.py:116]
    Note over Strat: uses ThreadPoolExecutor [crawl4ai/extraction_strategy.py:125]
    Strat->>Concrete: extract(url, section) [crawl4ai/extraction_strategy.py:128]
    Concrete-->>AWC: List[Dict[str, Any]]
```

**Sources:** [crawl4ai/extraction_strategy.py:106-147](), [crawl4ai/models.py:1-50]()

## Available Strategies Overview

Crawl4AI provides several built-in strategies optimized for different data structures.

### Strategy Performance and Cost Comparison

| Strategy Class | Execution Time | API Cost | LLM Required | Primary Use Case |
|----------------|----------------|----------|--------------|------------------|
| `NoExtractionStrategy` | ~1ms | $0 | No | Pass-through raw content [crawl4ai/extraction_strategy.py:149-166](). |
| `JsonCssExtractionStrategy` | 10-100ms | $0 | No | Predictable HTML patterns (lists, cards) [docs/md_v2/extraction/no-llm-strategies.md:33-60](). |
| `JsonXPathExtractionStrategy` | 10-100ms | $0 | No | Complex nesting or XML-like structures [docs/md_v2/extraction/no-llm-strategies.md:104-147](). |
| `CosineStrategy` | 200ms-2s | $0 | No | Semantic clustering and topic grouping [crawl4ai/extraction_strategy.py:172-203](). |
| `LLMExtractionStrategy` | 1-30s | Variable | Yes | Natural language understanding, variable layouts [docs/md_v2/extraction/llm-strategies.md:1-17](). |

**Sources:** [crawl4ai/extraction_strategy.py:149-1200](), [crawl4ai/config.py:7-31]()

## Integration with Crawling Pipeline

Extraction strategies integrate via the `CrawlerRunConfig.extraction_strategy` parameter. The crawler invokes the strategy after content cleaning and markdown generation.

### Pipeline Execution Flow

```mermaid
graph TD
    A["AsyncWebCrawler.arun()"] --> B["AsyncCrawlerStrategy"]
    B --> C["LXMLWebScrapingStrategy (Scraping)"]
    C --> D["DefaultMarkdownGenerator"]
    D --> E{"Extraction Strategy Set?"}
    E -->|Yes| F["ExtractionStrategy.arun()"]
    F --> G["CrawlResult.extracted_content (JSON)"]
    E -->|No| H["CrawlResult.extracted_content = None"]
```

**Sources:** [crawl4ai/extraction_strategy.py:134-147](), [docs/examples/quickstart.py:194-222]()

## Token Usage and Chunking

For LLM-based strategies, Crawl4AI manages token limits and costs automatically.

### Token Usage Tracking
`LLMExtractionStrategy` tracks consumption via `TokenUsage` objects [crawl4ai/extraction_strategy.py:31]().
- Strategies can call `show_usage()` to print accumulated token metrics [docs/md_v2/extraction/llm-strategies.md:73]().

### Chunking for Large Content
If content exceeds `CHUNK_TOKEN_THRESHOLD` (default 2048 [crawl4ai/config.py:43]()), `LLMExtractionStrategy` uses `chunk_documents` from `utils.py` [crawl4ai/utils.py:76-161]() to split content with an `OVERLAP_RATE` [crawl4ai/config.py:44]().

```mermaid
graph LR
    Input["Large Content"] --> Chunk["chunk_documents() [crawl4ai/utils.py:76]"]
    Chunk --> C1["Chunk 1"]
    Chunk --> C2["Chunk 2"]
    C1 --> Ext["LLMExtractionStrategy.extract()"]
    C2 --> Ext
    Ext --> Merge["merge_chunks() [crawl4ai/utils.py:162]"]
    Merge --> Final["Final Structured JSON"]
```

**Sources:** [crawl4ai/extraction_strategy.py:510-600](), [crawl4ai/utils.py:76-161](), [crawl4ai/config.py:42-45]()

## Strategy Selection Guide

### Use Case Matrix

| Requirement | Recommended Strategy |
|-------------|----------------------|
| Fast, free extraction of product lists | `JsonCssExtractionStrategy` |
| Grouping content by semantic similarity | `CosineStrategy` |
| Complex entity extraction from messy text | `LLMExtractionStrategy` |
| Extracting data from tables | `LLMTableExtractionStrategy` (See [Table Extraction](#5.4)) |
| Simple pass-through of raw HTML | `NoExtractionStrategy` |

**Sources:** [crawl4ai/extraction_strategy.py:149-1200](), [docs/md_v2/extraction/llm-strategies.md:13-17]()

---

