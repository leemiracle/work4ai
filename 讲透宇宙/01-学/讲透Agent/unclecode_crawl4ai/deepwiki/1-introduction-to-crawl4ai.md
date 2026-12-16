<!-- source: DeepWiki mcp.deepwiki.com · repo unclecode/crawl4ai · page 1 Introduction to Crawl4AI · fetched 2026-11-13 -->

# Introduction to Crawl4AI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [MISSION.md](MISSION.md)
- [README-first.md](README-first.md)
- [README.md](README.md)
- [SPONSORS.md](SPONSORS.md)
- [crawl4ai/__version__.py](crawl4ai/__version__.py)
- [docs/assets/pitch-dark.png](docs/assets/pitch-dark.png)
- [docs/assets/pitch-dark.svg](docs/assets/pitch-dark.svg)

</details>



## Purpose and Scope

This document provides a high-level introduction to Crawl4AI, explaining its purpose, core architecture, and main components. It covers the fundamental concepts needed to understand how the system works and how to interact with it through its various interfaces.

For detailed configuration options, see **Configuration System** ([crawl4ai/async_configs.py:1-50]()). For deployment instructions, see **Deployment Options** ([deploy/docker/MIGRATION.md:1-40]()). For working code examples, see **Quick Start Guide** ([README.md:74-110]()).

## What is Crawl4AI?

Crawl4AI is an open-source web crawling and extraction system optimized for Large Language Model (LLM) applications. It transforms web pages into clean, structured markdown and JSON, making web content immediately usable for RAG systems, AI agents, and data pipelines.

**Key Characteristics:**

- **LLM-Optimized Output**: Generates smart markdown with headings, tables, code blocks, and citation hints. [README.md:66-66]()
- **Fast in Practice**: Features an async browser pool, caching, and minimal hops. [README.md:67-67]()
- **Full Control**: Supports sessions, proxies, cookies, user scripts, and a robust hooks system. [README.md:68-68]()
- **Adaptive Intelligence**: Learns site patterns and handles complex elements like infinite scroll. [README.md:69-69]()
- **Secure-by-Default**: Version 0.9.0 introduces a hardened Docker API with authentication and restricted request boundaries. [CHANGELOG.md:8-15]()

**Current Version:** 0.9.0 ([crawl4ai/__version__.py:4]())

Sources: [README.md:1-71](), [crawl4ai/__version__.py:1-9](), [CHANGELOG.md:8-52]()

## System Architecture Overview

Crawl4AI is built around a multi-layered architecture with clear separation between browser management, content processing, and data extraction:

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI Tool<br/>'crwl' command"]
        PythonSDK["Python SDK<br/>'AsyncWebCrawler'"]
        DockerAPI["Docker REST API<br/>FastAPI Server<br/>[deploy/docker/server.py]"]
    end
    
    subgraph "Core Orchestration"
        AWC["'AsyncWebCrawler'<br/>Main entry class"]
        Strategy["'AsyncPlaywrightCrawlerStrategy'<br/>Crawl execution engine"]
        BrowserPool["'BrowserPool'<br/>Lifecycle management"]
    end
    
    subgraph "Configuration Layer"
        BC["'BrowserConfig'<br/>[crawl4ai/async_configs.py]"]
        CRC["'CrawlerRunConfig'<br/>[crawl4ai/async_configs.py]"]
        LC["'LLMConfig'<br/>[crawl4ai/async_configs.py]"]
    end
    
    subgraph "Processing Pipeline"
        Scraping["'LXMLWebScrapingStrategy'<br/>HTML cleaning"]
        MarkdownGen["'DefaultMarkdownGenerator'<br/>Markdown conversion"]
        Extraction["'ExtractionStrategy'<br/>CSS/LLM/Cosine"]
        Filtering["'ContentFilter'<br/>BM25/Pruning/LLM"]
    end
    
    subgraph "Output"
        Result["'CrawlResult'<br/>html, markdown, extracted_content"]
    end
    
    CLI --> AWC
    PythonSDK --> AWC
    DockerAPI --> AWC
    
    BC --> AWC
    CRC --> AWC
    LC --> Extraction
    
    AWC --> Strategy
    Strategy --> BrowserPool
    Strategy --> Scraping
    Scraping --> MarkdownGen
    Scraping --> Extraction
    MarkdownGen --> Filtering
    
    Filtering --> Result
    Extraction --> Result
```

**Architecture Diagram: Crawl4AI Component Hierarchy**

The system follows a clear data flow:
1. **User Request** → Entry point (CLI/Python/API)
2. **Configuration** → `BrowserConfig` and `CrawlerRunConfig` applied. [crawl4ai/async_configs.py:1-50]()
3. **Browser Execution** → Page loaded, rendered, and dynamic content handled. [README.md:102-105]()
4. **Content Scraping** → HTML cleaned and structured. [README-first.md:107-115]()
5. **Processing** → Markdown generated, content filtered. [README-first.md:110-112]()
6. **Extraction** → Structured data extracted (CSS/LLM/Cosine). [README-first.md:118-122]()
7. **Result** → `CrawlResult` object returned. [README.md:103-106]()

Sources: [README.md:1-230](), [CHANGELOG.md:8-52](), [crawl4ai/async_configs.py:1-50]()

## Main Entry Points

Crawl4AI provides three primary interfaces for interacting with the system:

### Python SDK: AsyncWebCrawler

The `AsyncWebCrawler` class is the core Python API. It provides full control over crawling and extraction with an async context manager interface. [README.md:102-102]()

```mermaid
graph LR
    User["User Code"]
    AWC["'AsyncWebCrawler'"]
    arun["'arun' method<br/>Single URL crawl"]
    arun_many["'arun_many' method<br/>Batch crawl"]
    CrawlResult["'CrawlResult'<br/>html, markdown,<br/>extracted_content"]
    
    User -->|"async with AsyncWebCrawler() as crawler"| AWC
    AWC -->|"await crawler.arun(url, config)"| arun
    AWC -->|"await crawler.arun_many(urls, config)"| arun_many
    arun --> CrawlResult
    arun_many --> CrawlResult
```

**Python SDK Entry Points Diagram**

**Basic Usage:**

```python
import asyncio
from crawl4ai import AsyncWebCrawler

async def main():
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(
            url="https://www.nbcnews.com/business",
        )
        print(result.markdown)

if __name__ == "__main__":
    asyncio.run(main())
```

Sources: [README.md:97-110]()

### Command Line: crwl

The `crwl` command provides quick access to crawling functionality without writing code:

```bash
# Basic crawl with markdown output
crwl https://www.nbcnews.com/business -o markdown

# Deep crawl with BFS strategy, max 10 pages
crwl https://docs.crawl4ai.com --deep-crawl bfs --max-pages 10

# Use LLM extraction with a specific question
crwl https://www.example.com/products -q "Extract all product prices"
```

Sources: [README.md:113-122]()

### Docker REST API

The Docker deployment exposes a FastAPI server. Version 0.9.0 introduced significant security hardening, requiring `CRAWL4AI_API_TOKEN` for access. [CHANGELOG.md:10-15]()

**Core Endpoints:**
- `POST /crawl` - Synchronous crawling with declarative options. [CHANGELOG.md:25-25]()
- `POST /crawl/job` - Asynchronous job submission for long-running tasks. [CHANGELOG.md:46-46]()
- `GET /artifacts/{artifact_id}` - Retrieve generated screenshots or PDFs. [CHANGELOG.md:39-39]()
- `GET /health` - Unauthenticated health check. [CHANGELOG.md:20-20]()

**Container Launch (Secure Mode):**
```bash
docker run -d -p 11235:11235 \
  -e CRAWL4AI_API_TOKEN=your_secret_token \
  --name crawl4ai unclecode/crawl4ai:0.9.0
```

Sources: [CHANGELOG.md:8-48](), [Dockerfile:1-215]()

## Core Data Flow

Understanding how data flows through the system is essential for effective usage:

```mermaid
graph TB
    URL["Input URL"]
    
    subgraph "Browser Layer"
        Browser["Playwright Browser<br/>'BrowserPool'"]
        Page["Page Instance"]
        ShadowDOM["Shadow DOM Flattening"]
        RawHTML["Raw HTML Response"]
    end
    
    subgraph "Scraping Layer"
        Scraper["'LXMLWebScrapingStrategy'"]
        CleanedHTML["'cleaned_html'<br/>Scripts/ads removed"]
        Links["'links' dict"]
        Media["'media' dict"]
    end
    
    subgraph "Markdown Generation"
        MDGen["'DefaultMarkdownGenerator'"]
        RawMD["'raw_markdown'"]
        Filter{{"'ContentFilter'<br/>Optional"}}
        FitMD["'fit_markdown'<br/>LLM-optimized"]
    end
    
    subgraph "Structured Extraction"
        ExtStrat{{"'ExtractionStrategy'<br/>Optional"}}
        CSS["'JsonCssExtractionStrategy'"]
        LLM["'LLMExtractionStrategy'"]
        Cosine["'CosineStrategy'"]
        JSON["'extracted_content'"]
    end
    
    subgraph "Output"
        CR["'CrawlResult' Object"]
    end
    
    URL --> Browser
    Browser --> Page
    Page --> ShadowDOM
    ShadowDOM --> RawHTML
    RawHTML --> Scraper
    
    Scraper --> CleanedHTML
    Scraper --> Links
    Scraper --> Media
    
    CleanedHTML --> MDGen
    MDGen --> RawMD
    RawMD --> Filter
    Filter --> FitMD
    
    CleanedHTML --> ExtStrat
    ExtStrat --> CSS
    ExtStrat --> LLM
    ExtStrat --> Cosine
    CSS --> JSON
    LLM --> JSON
    Cosine --> JSON
    
    RawHTML --> CR
    CleanedHTML --> CR
    RawMD --> CR
    FitMD --> CR
    Links --> CR
    Media --> CR
    JSON --> CR
```

**Data Flow Through Processing Pipeline**

Sources: [README-first.md:107-125](), [CHANGELOG.md:8-52]()

## Configuration System

Crawl4AI uses a structured configuration hierarchy to manage complex crawling requirements.

### BrowserConfig (Instance Level)
Controls the underlying browser instance (Chromium, Firefox, etc.), viewport settings, and proxy configurations. [crawl4ai/async_configs.py:1-50]()

### CrawlerRunConfig (Request Level)
Controls how a specific URL is processed, including markdown generation options, extraction strategies, and content filters. [crawl4ai/async_configs.py:1-50]()

### LLMConfig (Extraction Level)
Defines parameters for LLM-based extraction, such as provider name and extraction schema. In Docker mode, providers are constrained by server-side configuration for security. [CHANGELOG.md:40-40]()

Sources: [crawl4ai/async_configs.py:1-50](), [CHANGELOG.md:37-40]()

## Key Concepts

### Secure-by-Default (v0.9.0+)
The Docker API now enforces a "Request Trust Boundary." Sensitive configurations like `js_code` or `proxy_config` are rejected if sent in the request body; they must be configured server-side. [CHANGELOG.md:21-22]()

### Declarative Hooks
Arbitrary Python hook strings are replaced by a fixed set of declarative actions (e.g., `scroll_to_bottom`, `wait_for_timeout`) to prevent code injection. [CHANGELOG.md:38-38]()

### Adaptive Intelligence
The system can learn website patterns to handle dynamic elements like virtual scrolling and lazy loading without manual script writing. [README-first.md:32-32]()

## Next Steps

- **Installation**: See [Installation and Setup](#1.1)
- **Quick Start**: See [Quick Start Guide](#1.2)
- **Deployment**: See [Deployment Options](#1.3)

Sources: [README.md:74-122](), [CHANGELOG.md:8-52]()

---

