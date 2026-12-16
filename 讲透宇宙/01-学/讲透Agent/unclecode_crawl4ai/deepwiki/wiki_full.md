# Page: Introduction to Crawl4AI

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [crawl4ai/install.py](crawl4ai/install.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document covers the installation process for Crawl4AI, including package installation, post-installation setup, browser configuration, and environment preparation. It explains the directory structure created during setup, the role of installation scripts, and verification procedures.

For deployment options after installation, see **Deployment Options (1.3)**. For basic usage after setup, see **Quick Start Guide (1.2)**.

---

## 1. Overview of Installation Process

Crawl4AI follows a two-phase installation model: **package installation** (via pip) followed by **post-installation setup** (browser installation and directory initialization).

### Installation Flow

```mermaid
graph TB
    Start["User initiates installation"]
    
    subgraph "Phase 1: Package Installation"
        PipInstall["pip install crawl4ai"]
        PyProjectToml["pyproject.toml<br/>defines dependencies"]
        SetupPy["setup.py<br/>creates .crawl4ai directory"]
    end
    
    subgraph "Phase 2: Post-Installation"
        PostInstall["crawl4ai-setup command"]
        InstallPy["crawl4ai/install.py:post_install()"]
        SetupHome["setup_home_directory()"]
        InstallPlaywright["install_playwright()"]
        RunMigration["run_migration()"]
    end
    
    subgraph "Phase 3: Verification"
        Doctor["crawl4ai-doctor command"]
        DoctorPy["crawl4ai/install.py:run_doctor()"]
        TestCrawl["Test crawl to crawl4ai.com"]
    end
    
    Start --> PipInstall
    PipInstall --> PyProjectToml
    PyProjectToml --> SetupPy
    SetupPy --> PostInstall
    PostInstall --> InstallPy
    InstallPy --> SetupHome
    InstallPy --> InstallPlaywright
    InstallPy --> RunMigration
    RunMigration --> Doctor
    Doctor --> DoctorPy
    DoctorPy --> TestCrawl
```

Sources: [setup.py:1-66](), [crawl4ai/install.py:42-66](), [pyproject.toml:1-101]()

---

## 2. Installation Methods

### 2.1 Basic Installation (Recommended)

The standard installation installs the async version using Playwright:

```bash
pip install crawl4ai
crawl4ai-setup
```

The `crawl4ai-setup` command is an entry point defined in `pyproject.toml` [pyproject.toml:81]() that triggers `post_install()` in `crawl4ai/install.py` [crawl4ai/install.py:42-66](). This function:
1. Creates the `.crawl4ai` directory structure via `setup_home_directory()` [crawl4ai/install.py:49]().
2. Installs Playwright and Patchright browsers (Chromium) via `install_playwright()` [crawl4ai/install.py:60]().
3. Initializes the SQLite database via `run_migration()` [crawl4ai/install.py:62]().

Sources: [pyproject.toml:81](), [crawl4ai/install.py:42-66]()

### 2.2 Optional Dependencies

Crawl4AI supports several optional feature sets defined in `pyproject.toml` [pyproject.toml:61-76]():

| Extra | Dependencies | Use Case |
|-------|-------------|----------|
| `[all]` | `pypdf`, `torch`, `transformers`, `selenium`, etc. | Full feature set including all extraction and processing tools |
| `[torch]` | `torch`, `nltk`, `scikit-learn` | Advanced text clustering and segmentation |
| `[transformer]` | `transformers`, `tokenizers`, `sentence-transformers` | Hugging Face model support and text summarization |
| `[cosine]` | `torch`, `transformers`, `nltk`, `sentence-transformers` | Semantic content extraction using cosine similarity |
| `[sync]` | `selenium` | Legacy synchronous crawling support |
| `[pdf]` | `pypdf` | PDF processing and extraction |

Installation with extras:

```bash
pip install "crawl4ai[all]"        # Everything
pip install "crawl4ai[torch]"      # PyTorch features only
pip install "crawl4ai[pdf]"        # PDF processing only
```

Sources: [pyproject.toml:61-76](), [requirements.txt:1-36]()

---

## 3. Post-Installation Setup

### 3.1 Setup Script Execution

The `post_install()` function handles the environment readiness.

```mermaid
graph TB
    Command["crawl4ai-setup"]
    PostInstall["post_install()"]
    
    subgraph "setup_home_directory()"
        BaseDir["Determine base directory<br/>CRAWL4_AI_BASE_DIRECTORY or HOME"]
        CreateFolders["Create folder structure"]
        CleanCache["Clean old cache if exists"]
    end
    
    subgraph "Conditional Browser Install"
        CheckMode["Check CRAWL4AI_MODE env var"]
        APIMode{"Mode == 'api'?"}
        SkipBrowser["Skip browser install"]
        InstallBrowser["install_playwright()"]
    end
    
    subgraph "install_playwright()"
        InstallChromium["python -m playwright install<br/>--with-deps chromium"]
        InstallPatchright["python -m patchright install<br/>--with-deps chromium"]
    end
    
    subgraph "run_migration()"
        ImportDB["from crawl4ai.async_database<br/>import async_db_manager"]
        InitDB["async_db_manager.initialize()"]
    end
    
    Command --> PostInstall
    PostInstall --> BaseDir
    BaseDir --> CreateFolders
    CreateFolders --> CleanCache
    CleanCache --> CheckMode
    CheckMode --> APIMode
    APIMode -->|Yes| SkipBrowser
    APIMode -->|No| InstallBrowser
    InstallBrowser --> InstallChromium
    InstallChromium --> InstallPatchright
    InstallPatchright --> ImportDB
    SkipBrowser --> ImportDB
    ImportDB --> InitDB
```

Sources: [crawl4ai/install.py:42-66](), [crawl4ai/install.py:12-40](), [crawl4ai/install.py:94-148]()

### 3.2 Directory Structure Created

The setup process creates the following directory structure in the user's home directory to store crawl artifacts and configurations:

```
~/.crawl4ai/
├── cache/                    # SQLite cache database (initialized by async_db_manager)
├── html_content/            # Cached raw HTML files
├── cleaned_html/            # Processed/Cleaned HTML files
├── markdown_content/        # Generated markdown files
├── extracted_content/       # Extracted structured data (JSON/LLM)
└── screenshots/             # Captured screenshot files
```

This structure is initialized by `setup_home_directory()` [crawl4ai/install.py:12-40](). It also creates an empty `global.yml` configuration file in the parent directory [crawl4ai/install.py:16-40]().

**Environment Variable Override**: The base directory defaults to `$HOME` but can be overridden using the `CRAWL4_AI_BASE_DIRECTORY` environment variable [setup.py:11](), [crawl4ai/install.py:14]().

Sources: [setup.py:9-31](), [crawl4ai/install.py:12-40]()

### 3.3 Browser Installation Details

The `install_playwright()` function [crawl4ai/install.py:94-148]() installs two specific browser distributions:

1. **Playwright Chromium**: Standard automation engine via `playwright install --with-deps --force chromium` [crawl4ai/install.py:102-107]().
2. **Patchright Chromium**: A modified version used for "undetected" mode to bypass bot detection via `patchright install --with-deps --force chromium` [crawl4ai/install.py:130-135]().

**Conditional Installation**: If `CRAWL4AI_MODE=api` is set, browser installation is skipped [crawl4ai/install.py:52-60](). This is useful for environments where browsers are provided externally (e.g., a dedicated browser container).

Sources: [crawl4ai/install.py:94-148](), [crawl4ai/install.py:52-60]()

### 3.4 Database Initialization

The `run_migration()` function [crawl4ai/install.py:150-164]() initializes the local SQLite database used for caching crawl results. It utilizes the `async_db_manager` to create the necessary schema via `async_db_manager.initialize()` [crawl4ai/install.py:156]().

Sources: [crawl4ai/install.py:150-164]()

---

## 4. Verification and Health Check

### 4.1 The Doctor Command

Crawl4AI includes a diagnostic tool accessible via `crawl4ai-doctor` [pyproject.toml:82](). It executes a real-world test crawl to ensure all components (Playwright, Database, Content Processors) are functioning correctly.

```mermaid
graph TB
    DoctorCmd["crawl4ai-doctor"]
    RunDoctor["crawl4ai/install.py:run_doctor()"]
    
    subgraph "Test Configuration"
        BrowserConfig["BrowserConfig<br/>headless=True<br/>browser_type=chromium"]
        RunConfig["CrawlerRunConfig<br/>cache_mode=BYPASS<br/>screenshot=True"]
    end
    
    subgraph "Test Execution"
        AsyncCrawler["AsyncWebCrawler"]
        TestURL["https://crawl4ai.com"]
        CheckResult{"result.markdown?"}
        Success["✅ Test passed"]
        Failure["❌ Test failed"]
    end
    
    DoctorCmd --> RunDoctor
    RunDoctor --> BrowserConfig
    BrowserConfig --> RunConfig
    RunConfig --> AsyncCrawler
    AsyncCrawler --> TestURL
    TestURL --> CheckResult
    CheckResult -->|Yes| Success
    CheckResult -->|No| Failure
```

The test utilizes `AsyncWebCrawler` [crawl4ai/install.py:192]() to perform a crawl on `https://crawl4ai.com` and validates that markdown content is successfully generated [crawl4ai/install.py:196]().

Sources: [crawl4ai/install.py:167-204](), [crawl4ai/install.py:82]()

---

## 5. Troubleshooting and Manual Setup

### 5.1 Manual Browser Installation
If the automated `crawl4ai-setup` fails due to network or permission issues, browsers can be installed manually:

```bash
# Standard Playwright
python -m playwright install --with-deps chromium

# Stealth-capable Patchright
python -m patchright install --with-deps chromium
```

### 5.2 PDF Support
If you intend to process PDFs, ensure the `pdf` extra is installed:
```bash
pip install "crawl4ai[pdf]"
```
This installs `pypdf` [pyproject.toml:62]().

### 5.3 Model Loading
For features like semantic extraction or topic segmentation, models must be downloaded:
```bash
crawl4ai-download-models
```
This triggers `crawl4ai.model_loader:main` [pyproject.toml:79]() to fetch required BERT or HuggingFace models.

Sources: [pyproject.toml:78-83](), [crawl4ai/install.py:53-59]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/prompts.py](crawl4ai/prompts.py)
- [docs/examples/quickstart.ipynb](docs/examples/quickstart.ipynb)
- [docs/md_v2/advanced/adaptive-strategies.md](docs/md_v2/advanced/adaptive-strategies.md)
- [docs/md_v2/api/strategies.md](docs/md_v2/api/strategies.md)
- [docs/md_v2/core/examples.md](docs/md_v2/core/examples.md)
- [docs/md_v2/core/quickstart.md](docs/md_v2/core/quickstart.md)
- [docs/md_v2/extraction/llm-strategies.md](docs/md_v2/extraction/llm-strategies.md)
- [docs/md_v2/extraction/no-llm-strategies.md](docs/md_v2/extraction/no-llm-strategies.md)
- [tests/general/test_generate_schema_usage.py](tests/general/test_generate_schema_usage.py)
- [tests/test_source_sibling_selector.py](tests/test_source_sibling_selector.py)

</details>



**Purpose**: This guide provides step-by-step instructions for performing your first web crawls with Crawl4AI, from basic URL fetching to configuring common options and accessing results. This guide assumes you have already completed installation (see [1.1 Installation and Setup]()) and focuses on immediate usage patterns for single-page and batch crawling.

**Scope**: This page covers asynchronous crawling patterns, basic configuration, result access, and common usage scenarios including dynamic content and structured extraction. For detailed configuration parameters, see [2.3 Configuration System](). For deployment as a Docker service or REST API, see [9. Docker Deployment]().

---

## Basic Crawl Workflow

The following diagram illustrates the core workflow from creating a crawler instance to receiving structured results:

**Crawl Execution Pipeline**
```mermaid
graph TB
    UserCode["User Code"]
    
    subgraph Initialization ["Initialization Space"]
        BrowserConfig["BrowserConfig<br/>(browser_type, headless)"]
        AsyncWebCrawler["AsyncWebCrawler(config)"]
        Start["__aenter__() or start()"]
    end
    
    subgraph SingleURLCrawl ["Single URL Crawl Space"]
        CrawlerRunConfig["CrawlerRunConfig<br/>(cache_mode, extraction_strategy)"]
        ArunMethod["arun(url, config)"]
        
        subgraph InternalProcessing ["Internal Processing"]
            AsyncDatabaseManager["AsyncDatabaseManager<br/>(aget_cached_url)"]
            AsyncCrawlerStrategy["AsyncPlaywrightCrawlerStrategy<br/>(crawl)"]
            AprocessHTML["aprocess_html()<br/>(LXMLWebScrapingStrategy)"]
            DefaultMarkdownGenerator["DefaultMarkdownGenerator<br/>(generate_markdown)"]
            ExtractionStrategy["ExtractionStrategy<br/>(extract)"]
        end
        
        CrawlResult["CrawlResult object"]
    end
    
    subgraph ResultFields ["Result Data Space"]
        ResultFieldsNode["CrawlResult<br/>html: str<br/>markdown: MarkdownGenerationResult<br/>links: Dict<br/>media: Dict<br/>extracted_content: str"]
    end
    
    UserCode --> BrowserConfig
    BrowserConfig --> AsyncWebCrawler
    AsyncWebCrawler --> Start
    Start --> CrawlerRunConfig
    CrawlerRunConfig --> ArunMethod
    
    ArunMethod --> AsyncDatabaseManager
    AsyncDatabaseManager -->|cache_miss| AsyncCrawlerStrategy
    AsyncDatabaseManager -->|cache_hit| CrawlResult
    AsyncCrawlerStrategy --> AprocessHTML
    AprocessHTML --> DefaultMarkdownGenerator
    DefaultMarkdownGenerator --> ExtractionStrategy
    ExtractionStrategy --> CrawlResult
    
    CrawlResult --> ResultFieldsNode
    ResultFieldsNode --> UserCode
```
**Sources**: [docs/md_v2/core/quickstart.md:13-22](), [docs/md_v2/api/strategies.md:7-9](), [docs/md_v2/extraction/no-llm-strategies.md:70-80]()

---

## Your First Crawl

### Python SDK: Basic Example

The simplest way to crawl a webpage requires only a few lines. By default, `AsyncWebCrawler` launches a headless Chromium browser and automatically converts HTML to Markdown.

```python
import asyncio
from crawl4ai import AsyncWebCrawler

async def main():
    async with AsyncWebCrawler() as crawler:
        # Fetches URL and returns a CrawlResult object
        result = await crawler.arun(url="https://www.nbcnews.com/business")
        
        # Access the generated markdown (first 500 chars)
        print(result.markdown[:500])

if __name__ == "__main__":
    asyncio.run(main())
```

**Key Code Entities**:

| Entity | Type | Purpose | Reference |
|--------|------|---------|-----------|
| `AsyncWebCrawler` | Class | Main crawler orchestrator | [docs/md_v2/core/quickstart.md:17-17]() |
| `arun(url, config)` | Method | Single-URL crawl execution | [docs/md_v2/core/quickstart.md:36-36]() |
| `BrowserConfig` | Class | Controls browser-level settings | [docs/md_v2/core/quickstart.md:56-56]() |
| `CrawlerRunConfig` | Class | Controls per-run execution logic | [docs/md_v2/core/quickstart.md:57-57]() |

**Sources**: [docs/md_v2/core/quickstart.md:26-48](), [docs/examples/quickstart.ipynb:108-121]()

---

## Configuration Essentials

Crawl4AI uses two primary configuration classes to separate browser-level environment settings from per-request execution logic.

**Configuration System Architecture**
```mermaid
graph TB
    subgraph BrowserConfigSpace ["BrowserConfig (Environment)"]
        BCFields["browser_type: str<br/>headless: bool<br/>viewport_width: int<br/>proxy_config: ProxyConfig<br/>headers: Dict<br/>use_persistent_context: bool"]
    end
    
    subgraph CrawlerRunConfigSpace ["CrawlerRunConfig (Execution)"]
        CRCFields["cache_mode: CacheMode<br/>wait_for: str<br/>js_code: str|List[str]<br/>extraction_strategy: ExtractionStrategy<br/>markdown_generator: MarkdownGenerationStrategy<br/>screenshot: bool<br/>pdf: bool"]
    end
    
    subgraph RuntimeApplication ["Runtime Application"]
        InitCrawler["AsyncWebCrawler(config=BrowserConfig)"]
        CallArun["arun(url, config=CrawlerRunConfig)"]
        
        InitCrawler --> CallArun
    end
    
    BCFields -.->|"Configures Browser Instance"| InitCrawler
    CRCFields -.->|"Configures Specific Crawl"| CallArun
```

| Class | Purpose | Scope | Reference |
|-------|---------|-------|-----------|
| `BrowserConfig` | Controls browser behavior (engine, headless, proxies, user-agent). | Per-crawler instance | [docs/md_v2/core/quickstart.md:56-56]() |
| `CrawlerRunConfig` | Controls how each crawl runs (caching, extraction, JS execution). | Per-`arun()` call | [docs/md_v2/core/quickstart.md:57-57]() |

**Sources**: [docs/md_v2/core/quickstart.md:52-84](), [docs/examples/quickstart_examples_set_2.py:32-43]()

### Example: Advanced Configuration

```python
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode

async def main():
    browser_conf = BrowserConfig(headless=True)
    run_conf = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,  # Force fresh content
        screenshot=True,               # Capture page screenshot
        exclude_external_images=True   # Optimize by skipping external images
    )

    async with AsyncWebCrawler(config=browser_conf) as crawler:
        result = await crawler.arun(url="https://example.com", config=run_conf)
        print(f"Success: {result.success}")
```

**Sources**: [docs/md_v2/core/quickstart.md:59-80](), [docs/examples/quickstart_examples_set_2.py:120-130]()

---

## Working with Results

The `CrawlResult` object provides access to extracted data, including multiple Markdown formats and structured JSON.

### Markdown Variants
By default, Crawl4AI generates a raw conversion. By applying a `ContentFilter`, you can generate "Fit" markdown which removes noise (headers, footers, nav).

| Property | Type | Description | Reference |
|----------|------|-------------|-----------|
| `result.markdown.raw_markdown` | `str` | Direct HTML-to-Markdown conversion. | [docs/md_v2/core/quickstart.md:115-115]() |
| `result.markdown.fit_markdown` | `str` | Content after applying filters (e.g., `PruningContentFilter`). | [docs/md_v2/core/quickstart.md:116-116]() |

```python
from crawl4ai.content_filter_strategy import PruningContentFilter
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator

md_generator = DefaultMarkdownGenerator(
    content_filter=PruningContentFilter(threshold=0.4, threshold_type="fixed")
)

config = CrawlerRunConfig(markdown_generator=md_generator)
# result.markdown.fit_markdown will now contain cleaned content
```

**Sources**: [docs/md_v2/core/quickstart.md:88-120](), [docs/examples/quickstart_examples_set_2.py:45-66]()

---

## Dynamic Content & JavaScript

Crawl4AI can handle pages that load content via JavaScript or require interaction (like clicking "Load More").

```python
async def crawl_dynamic():
    run_conf = CrawlerRunConfig(
        # Execute JS to click a button before extraction
        js_code="const btn = Array.from(document.querySelectorAll('button')).find(b => b.textContent.includes('Load More')); btn && btn.click();",
        # Wait for a specific CSS selector to appear after JS execution
        wait_for="article.tease-card:nth-child(10)"
    )
    
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(url="https://www.nbcnews.com/business", config=run_conf)
```

**Sources**: [docs/examples/quickstart.ipynb:161-184](), [docs/examples/quickstart_examples_set_2.py:87-103]()

---

## Extraction Strategies

### CSS-Based (No-LLM)
For repetitive structures, use `JsonCssExtractionStrategy`. This is fast, precise, and carbon-free. You can even use `generate_schema` to let an LLM write the CSS selectors for you once, then reuse them for high-speed extraction.

```python
from crawl4ai import JsonCssExtractionStrategy, LLMConfig

# One-time schema generation (optional)
# schema = JsonCssExtractionStrategy.generate_schema(html, llm_config=LLMConfig(...))

schema = {
    "name": "Crypto Prices",
    "baseSelector": "div.crypto-row",
    "fields": [
        {"name": "coin_name", "selector": "h2.coin-name", "type": "text"},
        {"name": "price", "selector": "span.coin-price", "type": "text"}
    ]
}
strategy = JsonCssExtractionStrategy(schema)
```

**Sources**: [docs/md_v2/extraction/no-llm-strategies.md:33-60](), [docs/md_v2/api/strategies.md:101-128](), [docs/md_v2/core/quickstart.md:137-140]()

### LLM-Powered Extraction
Extract structured data using models like GPT-4o or Llama 3 via `LLMExtractionStrategy`. This uses [LiteLLM](https://github.com/BerriAI/litellm) under the hood to support multiple providers.

```python
from crawl4ai import LLMExtractionStrategy, LLMConfig
from pydantic import BaseModel

class Product(BaseModel):
    name: str
    price: str

strategy = LLMExtractionStrategy(
    llm_config=LLMConfig(provider="openai/gpt-4o-mini", api_token="your-token"),
    schema=Product.model_json_schema(),
    extraction_type="schema",
    instruction="Extract product name and price from the page.",
    input_format="markdown"
)
```

**Sources**: [docs/md_v2/extraction/llm-strategies.md:107-123](), [docs/md_v2/api/strategies.md:11-37]()

---

## Next Steps

- **[6. Multi-URL Crawling]()**: Learn how to use `arun_many()` with `MemoryAdaptiveDispatcher` for high-performance batching.
- **[4. Content Processing Pipeline]()**: Deep dive into Markdown generation and chunking strategies.
- **[7.5 Hooks System]()**: Learn how to inject custom logic into the crawling lifecycle using `before_goto` or `after_goto` hooks.

**Sources**: [docs/examples/quickstart_examples_set_2.py:132-143](), [docs/md_v2/advanced/adaptive-strategies.md:1-20]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/docker/README.md](deploy/docker/README.md)
- [deploy/docker/requirements.txt](deploy/docker/requirements.txt)
- [deploy/docker/supervisord.conf](deploy/docker/supervisord.conf)
- [docker-compose.yml](docker-compose.yml)
- [docs/blog/release-v0.7.4.md](docs/blog/release-v0.7.4.md)
- [docs/blog/release-v0.8.5.md](docs/blog/release-v0.8.5.md)
- [docs/md_v2/assets/page_actions.css](docs/md_v2/assets/page_actions.css)
- [docs/md_v2/assets/page_actions.js](docs/md_v2/assets/page_actions.js)
- [docs/md_v2/blog/index.md](docs/md_v2/blog/index.md)
- [docs/md_v2/blog/releases/v0.8.5.md](docs/md_v2/blog/releases/v0.8.5.md)
- [docs/md_v2/branding/index.md](docs/md_v2/branding/index.md)
- [docs/md_v2/core/self-hosting.md](docs/md_v2/core/self-hosting.md)
- [docs/releases_review/demo_v0.8.5.py](docs/releases_review/demo_v0.8.5.py)
- [mkdocs.yml](mkdocs.yml)

</details>



Crawl4AI provides three primary deployment modes: a Python SDK for direct library integration, a CLI tool for terminal-based operations, and a Docker-based server for production REST API access. Each mode utilizes the same core `AsyncWebCrawler` engine but exposes it through different interfaces tailored to specific use cases.

For installation steps, see [1.1 Installation and Setup](). For basic usage patterns, see [1.2 Quick Start Guide](). For Docker server configuration and monitoring, see [9. Docker Deployment]().

---

## Deployment Modes Overview

**Deployment Architecture - Code Entity Mapping**

```mermaid
graph TB
    subgraph PythonSDK["Python SDK Mode"]
        PyInstall["pip install crawl4ai"]
        PyInstall --> AsyncWebCrawlerClass["AsyncWebCrawler<br/>crawl4ai/async_webcrawler.py"]
        AsyncWebCrawlerClass --> BrowserConfigClass["BrowserConfig<br/>crawl4ai/async_configs.py"]
        AsyncWebCrawlerClass --> CrawlerRunConfigClass["CrawlerRunConfig<br/>crawl4ai/async_configs.py"]
        AsyncWebCrawlerClass --> ArunMethod["arun()"]
        AsyncWebCrawlerClass --> ArunManyMethod["arun_many()"]
    end
    
    subgraph CLIMode["CLI Tool Mode"]
        CrwlEntry["crwl<br/>crawl4ai/cli.py:main()"]
        CrwlEntry --> ClickApp["@click.group()<br/>crawl4ai/cli.py"]
        ClickApp --> CrawlCommand["crawl_command()<br/>crawl4ai/cli.py"]
        ClickApp --> ProfilesCommand["profiles_command()<br/>crawl4ai/cli.py"]
        ClickApp --> BrowserCommand["browser_command()<br/>crawl4ai/cli.py"]
        CrawlCommand --> RunCrawler["run_crawler()<br/>Uses AsyncWebCrawler"]
    end
    
    subgraph DockerMode["Docker Server Mode"]
        DockerImage["unclecode/crawl4ai:0.8.6<br/>Dockerfile"]
        DockerImage --> SupervisordConf["supervisord.conf<br/>deploy/docker/"]
        SupervisordConf --> RedisServer["redis-server<br/>port 6379"]
        SupervisordConf --> GunicornServer["gunicorn<br/>deploy/docker/server.py:app"]
        GunicornServer --> FastAPIApp["FastAPI()<br/>deploy/docker/server.py"]
        FastAPIApp --> CrawlEndpoint["POST /crawl<br/>server.py"]
        FastAPIApp --> StreamEndpoint["POST /crawl/stream<br/>server.py"]
        FastAPIApp --> JobRouter["POST /crawl/job<br/>deploy/docker/job.py"]
        FastAPIApp --> MonitorRouter["GET /monitor/*<br/>deploy/docker/monitor_routes.py"]
        CrawlEndpoint --> HandleCrawl["handle_crawl_request()<br/>deploy/docker/api.py"]
        HandleCrawl --> CrawlerPool["get_crawler()<br/>deploy/docker/crawler_pool.py"]
    end
    
    PythonSDK -.->|same core| DockerMode
    CLIMode --> AsyncWebCrawlerClass
```

**Deployment Mode Comparison**

| Mode | Entry Point | Configuration | Browser Lifecycle | Process Model | Best For |
|------|------------|---------------|-------------------|---------------|----------|
| Python SDK | `AsyncWebCrawler()` | Python objects (`BrowserConfig`, `CrawlerRunConfig`) | Context manager per script | Single process, async I/O | Scripts, Jupyter notebooks, embedded apps |
| CLI Tool | `crwl` command | CLI flags + YAML files | Managed by command | One process per invocation | Shell scripts, ad-hoc crawling, automation |
| Docker API | HTTP endpoints | JSON request bodies | Shared 3-tier pool (`PERMANENT`/`HOT`/`COLD`) | Gunicorn + supervisord | Multi-user APIs, production services, AI tool integration |

**Sources:** [deploy/docker/README.md:52-132](), [deploy/docker/supervisord.conf:18-32](), [mkdocs.yml:27-32]()

---

## Python Library Deployment

The Python library deployment provides direct access to `AsyncWebCrawler` for local development and scripting. This is the simplest deployment mode with minimal infrastructure requirements.

### Installation and Setup

```bash
# Basic installation
pip install crawl4ai

# Post-installation setup (installs Playwright browsers)
crawl4ai-setup

# Verify installation
crawl4ai-doctor
```

The setup process initializes the `~/.crawl4ai/` directory and installs necessary Playwright binaries.

### Python SDK Usage

```python
import asyncio
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig

async def main():
    browser_config = BrowserConfig(headless=True)
    crawler_config = CrawlerRunConfig(cache_mode="bypass")
    
    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(
            url="https://example.com",
            config=crawler_config
        )
        print(result.markdown)

asyncio.run(main())
```

The `AsyncWebCrawler` context manager handles:
- **Browser Lifecycle**: Startup and cleanup of the browser instance.
- **Context Pooling**: Creation and reuse of browser contexts based on configuration hashes.
- **Cache Management**: Connections to the local SQLite metadata store.

**Key Configuration Classes:**
- `BrowserConfig`: Browser-level settings (headless, viewport, proxy, user agent).
- `CrawlerRunConfig`: Per-crawl settings (extraction strategy, markdown generation, caching).
- `LLMConfig`: LLM provider settings (API keys, model selection).

**Sources:** [mkdocs.yml:65-72](), [docs/blog/release-v0.7.4.md:27-59]()

---

## CLI Tool Deployment

The `crwl` command provides terminal-based access to Crawl4AI features without requiring Python code.

### Basic CLI Usage

```bash
# Simple crawl with markdown output
crwl https://www.example.com -o markdown

# Deep crawl with BFS strategy, max 10 pages
crwl https://docs.crawl4ai.com --deep-crawl bfs --max-pages 10

# Profile management
crwl profiles
```

### Advanced Features via CLI
The CLI exposes advanced capabilities such as:
- **Deep Crawling**: Access to BFS, DFS, and Best-First strategies.
- **Profile Management**: Interactive creation and management of browser profiles for authenticated sessions.
- **Browser Control**: Direct management of builtin browser instances.

**Sources:** [mkdocs.yml:27-32](), [mkdocs.yml:82-84]()

---

## Docker Container Deployment

Docker deployment provides isolated environments with pre-configured dependencies, suitable for production scaling and REST API access.

### Container Architecture

**Docker Image Build and Runtime Structure**

```mermaid
graph TB
    subgraph BaseImage["Base Image: python:3.12-slim-bookworm"]
        SystemPkgs["APT packages"]
        SystemPkgs --> Chromium["Chromium Dependencies"]
        SystemPkgs --> RedisServer["redis-server"]
        SystemPkgs --> Supervisor["supervisor"]
    end
    
    subgraph PythonLayer["Python Layer"]
        PipInstall["pip install crawl4ai"]
        PipInstall --> WebDeps["fastapi, gunicorn, redis<br/>deploy/docker/requirements.txt"]
        PipInstall --> OptionalML["torch, transformers<br/>if INSTALL_TYPE=all"]
    end
    
    subgraph BrowserSetup["Browser Installation"]
        PlaywrightCmd["playwright install"]
        Crawl4aiSetup["crawl4ai-setup"]
        PlaywrightCmd --> ChromiumBinary["ms-playwright/"]
        Crawl4aiSetup --> DatabaseInit["~/.crawl4ai/cache/"]
    end
    
    subgraph Runtime["Runtime: supervisord.conf"]
        SupervisordEntry["CMD supervisord"]
        SupervisordEntry --> RedisProc["redis-server<br/>port 6379"]
        SupervisordEntry --> GunicornProc["gunicorn<br/>server:app"]
    end
    
    BaseImage --> PythonLayer
    PythonLayer --> BrowserSetup
    BrowserSetup --> Runtime
```

### Build and Run Configuration

**Installation Types:**
- `default`: Standard crawling and extraction.
- `all`: Includes `torch` and `transformers` for ML-based features like semantic filtering.

**Running the Container:**
```bash
docker run -d \
  -p 11235:11235 \
  --name crawl4ai \
  --shm-size=1g \
  unclecode/crawl4ai:0.8.6
```

### Production Security and Features

**1. Authentication:**
The server supports JWT authentication and can be bound to loopback for security. It requires a `CRAWL4AI_API_TOKEN` if exposed.

**2. Anti-Bot and Stealth:**
Includes 3-tier anti-bot detection with automatic proxy escalation and fallback mechanisms [docs/md_v2/blog/releases/v0.8.5.md:26-34]().

**3. Resource Management:**
- **Shared Memory**: Requires `--shm-size=1g` for stable Chromium operation [docker-compose.yml:19-21]().
- **Memory Adaptive Dispatching**: Monitors system memory to adjust concurrency [deploy/docker/README.md:72-73]().

**4. Advanced DOM Handling:**
Supports Shadow DOM flattening to extract content hidden within web components [docs/md_v2/blog/releases/v0.8.5.md:61-64]().

**Sources:** [deploy/docker/README.md:1-132](), [docker-compose.yml:1-65](), [deploy/docker/supervisord.conf:1-33](), [docs/md_v2/blog/releases/v0.8.5.md:1-103]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/__init__.py](crawl4ai/__init__.py)
- [crawl4ai/async_configs.py](crawl4ai/async_configs.py)
- [crawl4ai/async_crawler_strategy.py](crawl4ai/async_crawler_strategy.py)
- [crawl4ai/async_database.py](crawl4ai/async_database.py)
- [crawl4ai/async_webcrawler.py](crawl4ai/async_webcrawler.py)
- [crawl4ai/browser_manager.py](crawl4ai/browser_manager.py)
- [crawl4ai/chunking_strategy.py](crawl4ai/chunking_strategy.py)
- [crawl4ai/config.py](crawl4ai/config.py)
- [crawl4ai/content_scraping_strategy.py](crawl4ai/content_scraping_strategy.py)
- [crawl4ai/extraction_strategy.py](crawl4ai/extraction_strategy.py)
- [crawl4ai/model_loader.py](crawl4ai/model_loader.py)
- [crawl4ai/models.py](crawl4ai/models.py)
- [crawl4ai/utils.py](crawl4ai/utils.py)
- [docs/examples/quickstart.py](docs/examples/quickstart.py)
- [tests/browser/test_page_reuse_race_condition.py](tests/browser/test_page_reuse_race_condition.py)

</details>



This document provides a comprehensive overview of Crawl4AI's architecture, explaining how the major components interact to enable flexible, scalable web crawling. It covers the orchestration layer, browser management, content processing pipeline, configuration system, and data flow patterns.

For details on specific components:
- AsyncWebCrawler orchestrator: see [AsyncWebCrawler](#2.1)
- Crawler execution strategies: see [Crawler Strategy and Execution](#2.2)
- Configuration objects: see [Configuration System](#2.3)
- Data models and result structures: see [Data Models and Results](#2.4)
- Caching implementation: see [Caching and Database System](#2.5)

---

## System Overview

Crawl4AI follows a layered architecture with clear separation of concerns. At its core, the system provides three deployment modes (Python SDK, CLI, Docker API) that all converge on the same underlying components.

### Component Relationship Map

This diagram maps high-level system concepts to their concrete implementations in the codebase, bridging the "Natural Language Space" to the "Code Entity Space".

```mermaid
graph TB
    subgraph "Entry Points"
        SDK["crawl4ai.async_webcrawler.AsyncWebCrawler"]
        CLI["crawl4ai.cli:crwl"]
        Docker["crawl4ai.docker:FastAPI"]
    end
    
    subgraph "Orchestration: async_webcrawler.py"
        AWC["AsyncWebCrawler"]
        AWCInit["__init__"]
        AWCStart["start"]
        AWCRun["arun"]
        AWCRunMany["arun_many"]
        AWCClose["close"]
    end
    
    subgraph "Strategy: async_crawler_strategy.py"
        ACS["AsyncCrawlerStrategy"]
        APCS["AsyncPlaywrightCrawlerStrategy"]
        APCSCrawl["crawl"]
        APCSHooks["execute_hook"]
    end
    
    subgraph "Browser: browser_manager.py"
        BM["BrowserManager"]
        MB["ManagedBrowser"]
        BMStart["start"]
        BMClose["close"]
    end
    
    subgraph "Processing Pipeline"
        LXMLS["LXMLWebScrapingStrategy"]
        LXMLScrap["scrap"]
        DMG["DefaultMarkdownGenerator"]
        DMGGen["agenerate_markdown"]
        ES["ExtractionStrategy"]
    end
    
    subgraph "Data: async_database.py"
        ADM["AsyncDatabaseManager"]
        ADMInit["initialize"]
        ADMCache["acache_url"]
        ADMGet["aget_cached_url"]
        SQLite["crawl4ai.db"]
    end
    
    subgraph "Config: async_configs.py"
        BC["BrowserConfig"]
        CRC["CrawlerRunConfig"]
        LC["LLMConfig"]
    end
    
    SDK --> AWC
    AWC --> AWCInit
    AWC --> AWCStart
    AWC --> AWCRun
    AWC --> AWCRunMany
    AWC --> AWCClose
    
    AWCRun --> APCSCrawl
    AWCRunMany --> APCSCrawl
    
    APCS --> APCSCrawl
    APCS --> APCSHooks
    APCSCrawl --> BM
    
    BM --> BMStart
    BM --> BMClose
    BM --> MB
    
    APCSCrawl --> LXMLScrap
    LXMLScrap --> DMGGen
    
    AWC --> ADM
    ADM --> ADMInit
    ADM --> ADMCache
    ADM --> ADMGet
    
    BC --> BM
    CRC --> AWC
```

**Sources:** [crawl4ai/async_webcrawler.py:58-174](), [crawl4ai/async_crawler_strategy.py:46-118](), [crawl4ai/async_configs.py:354-680](), [crawl4ai/content_scraping_strategy.py:101-135](), [crawl4ai/browser_manager.py:44-173]()

---

## Core Components

### AsyncWebCrawler - Main Orchestrator

**Class:** `crawl4ai.async_webcrawler.AsyncWebCrawler`  
**Location:** [crawl4ai/async_webcrawler.py:58-111]()

The `AsyncWebCrawler` class is the main entry point for all crawling operations, implementing both context manager and explicit lifecycle patterns.

#### Class Structure and Key Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `__init__` | `(crawler_strategy, config, base_directory, thread_safe, logger, **kwargs)` | Initialize crawler with optional config objects [crawl4ai/async_webcrawler.py:115-154]() |
| `start` | `async def start() -> AsyncWebCrawler` | Initialize browser strategy and set ready flag [crawl4ai/async_webcrawler.py:176-186]() |
| `close` | `async def close()` | Clean up browser resources [crawl4ai/async_webcrawler.py:188-195]() |
| `arun` | `async def arun(url, config, **kwargs)` | Crawl single URL (decorated with deep crawling) [crawl4ai/async_webcrawler.py:170-171]() |
| `arun_many` | `async def arun_many(urls, config, **kwargs)` | Run the crawler for multiple sources using a dispatcher [crawl4ai/async_webcrawler.py:95]() |

#### Lifecycle Management

The class implements the async context manager protocol:

```python
# Pattern 1: Context manager (recommended)
async with AsyncWebCrawler() as crawler:
    result = await crawler.arun(url="https://example.com")

# Pattern 2: Explicit lifecycle
crawler = AsyncWebCrawler()
await crawler.start()
result = await crawler.arun(url="https://example.com")
await crawler.close()
```

**Sources:** [crawl4ai/async_webcrawler.py:58-111](), [crawl4ai/async_webcrawler.py:176-195]()

---

### Crawler Strategy Layer

**Abstract Base:** `AsyncCrawlerStrategy` [crawl4ai/async_crawler_strategy.py:36-44]()  
**Implementation:** `AsyncPlaywrightCrawlerStrategy` [crawl4ai/async_crawler_strategy.py:46-73]()

The strategy pattern decouples browser automation from orchestration. `AsyncPlaywrightCrawlerStrategy` uses `BrowserManager` to handle browser-specific tasks and lifecycle management [crawl4ai/async_crawler_strategy.py:114-118]().

#### Hook System

Hooks allow custom code injection at various points [crawl4ai/async_crawler_strategy.py:101-111]():

| Hook Type | Invocation Point |
|-----------|-----------------|
| `on_browser_created` | Called when a new browser instance is created [crawl4ai/async_crawler_strategy.py:132-136]() |
| `on_page_context_created` | Called when a new page context is created |
| `before_goto` | Called before a goto operation |
| `after_goto` | Called after a goto operation |
| `before_return_html` | Called before returning HTML content |

**Hook registration:** [crawl4ai/async_crawler_strategy.py:164-185]()

**Sources:** [crawl4ai/async_crawler_strategy.py:36-118](), [crawl4ai/async_crawler_strategy.py:164-185]()

---

### Configuration System

Crawl4AI uses specialized configuration classes defined in `crawl4ai/async_configs.py`.

#### Configuration Class Hierarchy

```mermaid
graph TB
    subgraph "Browser: BrowserConfig"
        BC["BrowserConfig"]
        BCProps["browser_type<br/>headless<br/>proxy_config<br/>user_agent"]
    end
    
    subgraph "Run: CrawlerRunConfig"
        CRC["CrawlerRunConfig"]
        CRCProps["cache_mode<br/>js_code<br/>css_selector<br/>extraction_strategy"]
    end
    
    subgraph "LLM: LLMConfig"
        LC["LLMConfig"]
        LCProps["provider<br/>api_token<br/>temperature"]
    end
    
    BC --> BCProps
    CRC --> CRCProps
    LC --> LCProps
```

**Validation:** The system uses a `Provenance` enum to distinguish between `TRUSTED` (SDK) and `UNTRUSTED` (Docker API) inputs, enforcing strict type allowlists for the latter [crawl4ai/async_configs.py:166-186]().

**Sources:** [crawl4ai/async_configs.py:125-156](), [crawl4ai/async_configs.py:166-186]()

---

### Data Models and Results

The `CrawlResult` class encapsulates all output from a crawl operation [crawl4ai/models.py:130-162]().

**Key Fields:**
- `html`, `cleaned_html`: Content variants [crawl4ai/models.py:131-135]()
- `markdown`: A property returning `StringCompatibleMarkdown` for backward compatibility [crawl4ai/models.py:189-199]()
- `media`, `links`: Extracted structured elements [crawl4ai/models.py:136-137]()
- `metadata`: Page metadata and HTTP headers [crawl4ai/models.py:145-148]()
- `screenshot`, `pdf`: Binary artifacts [crawl4ai/models.py:140-141]()

**Sources:** [crawl4ai/models.py:130-162](), [crawl4ai/models.py:189-199]()

---

### Cache and Database System

**Class:** `AsyncDatabaseManager` (aliased as `async_db_manager`) [crawl4ai/async_webcrawler.py:21]()  
**Storage:** SQLite for metadata + Filesystem for HTML cache.

#### Database Architecture

```mermaid
graph TB
    ADM["crawl4ai.async_database.async_db_manager"]
    Pool["Connection Pool<br/>asyncio.Lock"]
    SQLite["crawl4ai.db"]
    FSCache["Filesystem<br/>~/.crawl4ai/cache/"]
    
    ADM --> Pool
    Pool --> SQLite
    ADM --> FSCache
```

**Cache Validation:** The `CacheValidator` uses `head_fingerprint` to determine if cached content is still valid without re-downloading the entire page [crawl4ai/async_webcrawler.py:52-54]().

**Sources:** [crawl4ai/async_webcrawler.py:21-54](), [crawl4ai/async_webcrawler.py:160-162]()

---

## Request Flow Architecture

### Single URL Crawl Flow

```mermaid
sequenceDiagram
    participant User
    participant AWC as "AsyncWebCrawler"
    participant Strategy as "AsyncPlaywrightCrawlerStrategy"
    participant Scrap as "LXMLWebScrapingStrategy"
    
    User->>AWC: arun(url, config)
    AWC->>Strategy: crawl(url, config)
    Strategy-->>AWC: AsyncCrawlResponse
    AWC->>Scrap: scrap(url, html)
    Scrap-->>AWC: ScrapingResult
    AWC-->>User: CrawlResult
```

**Sources:** [crawl4ai/async_webcrawler.py:170-171](), [crawl4ai/async_crawler_strategy.py:42-44](), [crawl4ai/content_scraping_strategy.py:122-133]()

---

## Content Processing Pipeline

The pipeline transforms raw HTML into structured content through several stages.

1.  **Scraping:** `LXMLWebScrapingStrategy` extracts media items (images, videos, audios), links, and metadata using fast LXML parsing [crawl4ai/content_scraping_strategy.py:101-133]().
2.  **Markdown:** `DefaultMarkdownGenerator` converts the cleaned HTML into various markdown formats (raw, fit, citations) [crawl4ai/markdown_generation_strategy.py:24]().
3.  **Extraction:** Optional `ExtractionStrategy` (LLM, CSS, XPath, or Cosine similarity) extracts structured data from the processed text [crawl4ai/extraction_strategy.py:86-133]().

**Sources:** [crawl4ai/content_scraping_strategy.py:101-185](), [crawl4ai/extraction_strategy.py:86-133]()

---

## Key Architectural Patterns

### 1. Strategy Pattern
Pluggable behaviors for crawling, scraping, chunking, and extraction.
- `AsyncCrawlerStrategy` [crawl4ai/async_crawler_strategy.py:36]()
- `ExtractionStrategy` [crawl4ai/extraction_strategy.py:86]()
- `ContentScrapingStrategy` [crawl4ai/content_scraping_strategy.py:91]()

### 2. Adapter Pattern
Decouples browser implementation details from the strategy.
- `BrowserAdapter` (PlaywrightAdapter, UndetectedAdapter) [crawl4ai/async_crawler_strategy.py:25]()

### 3. Decorator Pattern
`DeepCrawlDecorator` dynamically extends `arun()` with traversal and link-following capabilities.
- `DeepCrawlDecorator` [crawl4ai/async_webcrawler.py:170-171]()

**Sources:** [crawl4ai/async_crawler_strategy.py:36](), [crawl4ai/extraction_strategy.py:86](), [crawl4ai/content_scraping_strategy.py:91](), [crawl4ai/async_webcrawler.py:170-171]()

---

# Page: AsyncWebCrawler

# AsyncWebCrawler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/__init__.py](crawl4ai/__init__.py)
- [crawl4ai/async_configs.py](crawl4ai/async_configs.py)
- [crawl4ai/async_crawler_strategy.py](crawl4ai/async_crawler_strategy.py)
- [crawl4ai/async_database.py](crawl4ai/async_database.py)
- [crawl4ai/async_webcrawler.py](crawl4ai/async_webcrawler.py)
- [crawl4ai/browser_manager.py](crawl4ai/browser_manager.py)
- [crawl4ai/content_scraping_strategy.py](crawl4ai/content_scraping_strategy.py)
- [crawl4ai/models.py](crawl4ai/models.py)
- [docs/examples/demo_multi_config_clean.py](docs/examples/demo_multi_config_clean.py)
- [docs/md_v2/api/arun.md](docs/md_v2/api/arun.md)
- [docs/md_v2/api/arun_many.md](docs/md_v2/api/arun_many.md)
- [docs/md_v2/api/async-webcrawler.md](docs/md_v2/api/async-webcrawler.md)
- [docs/md_v2/api/crawl-result.md](docs/md_v2/api/crawl-result.md)
- [tests/browser/test_page_reuse_race_condition.py](tests/browser/test_page_reuse_race_condition.py)
- [tests/test_memory_macos.py](tests/test_memory_macos.py)
- [tests/test_multi_config.py](tests/test_multi_config.py)

</details>



## Purpose and Scope

`AsyncWebCrawler` is the main orchestrator class in Crawl4AI, responsible for coordinating all aspects of asynchronous web crawling operations. It manages the browser lifecycle, delegates crawling tasks to strategies, handles caching, processes content through extraction pipelines, and coordinates multi-URL batch operations.

This document covers:
- Class initialization and configuration
- Lifecycle management (start/close methods and context managers)
- Single-URL crawling via `arun()`
- Multi-URL batch crawling via `arun_many()`
- Session management and browser reuse

For browser-level configuration details, see [Configuration System](./2.3). For per-crawl configuration, see [Configuration System](./2.3). For the underlying crawling strategy implementation, see [Crawler Strategy and Execution](./2.2).

Sources: [crawl4ai/async_webcrawler.py:58-111]()

---

## Architecture Position

`AsyncWebCrawler` sits at the orchestration layer of Crawl4AI's architecture, serving as the primary interface between user code and the internal subsystems.

**System Context Diagram**

```mermaid
graph TB
    User["User Code"]
    AWC["AsyncWebCrawler<br/>(async_webcrawler.py)"]
    
    subgraph "Configuration Layer"
        BC["BrowserConfig"]
        CRC["CrawlerRunConfig"]
    end
    
    subgraph "Execution Layer"
        ACS["AsyncCrawlerStrategy<br/>(AsyncPlaywrightCrawlerStrategy)"]
        BM["BrowserManager<br/>(browser_manager.py)"]
        Dispatcher["Dispatchers<br/>(MemoryAdaptiveDispatcher,<br/>SemaphoreDispatcher)"]
    end
    
    subgraph "Processing Layer"
        ProcessHTML["aprocess_html()"]
        Scraping["ContentScrapingStrategy"]
        MDGen["MarkdownGenerator"]
        Extract["ExtractionStrategy"]
    end
    
    subgraph "Data Layer"
        Cache["CacheContext"]
        DB["AsyncDatabaseManager<br/>(async_db_manager)"]
        Validator["CacheValidator"]
    end
    
    User -->|"arun(url, config)"| AWC
    User -->|"arun_many(urls, configs)"| AWC
    BC --> AWC
    CRC --> AWC
    AWC -->|"crawl()"| ACS
    AWC -->|"manage lifecycle"| BM
    AWC -->|"batch crawling"| Dispatcher
    AWC -->|"process content"| ProcessHTML
    AWC -->|"cache operations"| Cache
    Cache --> DB
    Cache --> Validator
    ACS --> BM
    ProcessHTML --> Scraping
    ProcessHTML --> MDGen
    ProcessHTML --> Extract
```

Sources: [crawl4ai/async_webcrawler.py:13-56](), [crawl4ai/async_webcrawler.py:58-111]()

---

## Class Structure and Initialization

### Constructor Signature

The `AsyncWebCrawler` constructor accepts configuration objects and lifecycle parameters:

```python
def __init__(
    self,
    crawler_strategy: AsyncCrawlerStrategy = None,
    config: BrowserConfig = None,
    base_directory: str = str(os.getenv("CRAWL4_AI_BASE_DIRECTORY", Path.home())),
    thread_safe: bool = False,
    logger: AsyncLoggerBase = None,
    **kwargs,
)
```

**Key Parameters**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `crawler_strategy` | `AsyncCrawlerStrategy` | `None` | Custom strategy (defaults to `AsyncPlaywrightCrawlerStrategy`) |
| `config` | `BrowserConfig` | `None` | Browser configuration (defaults to `BrowserConfig()`) |
| `base_directory` | `str` | `$HOME` | Base directory for cache and logs |
| `thread_safe` | `bool` | `False` | Whether to use async locks for concurrent operations |
| `logger` | `AsyncLoggerBase` | `None` | Custom logger instance |

Sources: [crawl4ai/async_webcrawler.py:115-134]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant AWC as AsyncWebCrawler
    participant BC as BrowserConfig
    participant Logger as AsyncLogger
    participant ACS as AsyncCrawlerStrategy
    participant BM as BrowserManager
    participant Deep as DeepCrawlDecorator
    
    User->>AWC: __init__(config)
    AWC->>BC: config or BrowserConfig()
    AWC->>Logger: AsyncLogger(log_file, verbose)
    AWC->>ACS: AsyncPlaywrightCrawlerStrategy(browser_config, logger)
    ACS->>BM: BrowserManager(browser_config, logger)
    AWC->>AWC: Create crawl4ai_folder directories
    AWC->>AWC: Initialize RobotsParser
    AWC->>Deep: DeepCrawlDecorator(self)
    Deep->>AWC: Decorate arun() method
    AWC->>AWC: ready = False
    AWC-->>User: AsyncWebCrawler instance
```

**Initialization Steps**

1. **Configuration Setup** [crawl4ai/async_webcrawler.py:136-138](): Creates or uses provided `BrowserConfig`.
2. **Logger Initialization** [crawl4ai/async_webcrawler.py:141-145](): Creates `AsyncLogger` with log file in `.crawl4ai/crawler.log`.
3. **Strategy Creation** [crawl4ai/async_webcrawler.py:148-154](): Instantiates `AsyncPlaywrightCrawlerStrategy` with config.
4. **Thread Safety** [crawl4ai/async_webcrawler.py:157](): Optionally creates `asyncio.Lock()` if `thread_safe=True`.
5. **Directory Setup** [crawl4ai/async_webcrawler.py:160-162](): Creates `.crawl4ai` and `.crawl4ai/cache` directories.
6. **Robots Parser** [crawl4ai/async_webcrawler.py:165](): Initializes `RobotsParser()` for robots.txt compliance.
7. **Deep Crawl Decoration** [crawl4ai/async_webcrawler.py:170-171](): Wraps `arun()` with `DeepCrawlDecorator`.
8. **URL Seeder** [crawl4ai/async_webcrawler.py:173](): Prepares for `AsyncUrlSeeder` integration.
9. **State Initialization** [crawl4ai/async_webcrawler.py:167](): Sets `ready = False` (requires explicit `start()` or context manager).

Sources: [crawl4ai/async_webcrawler.py:115-174]()

---

## Lifecycle Management

### Start and Stop Methods

`AsyncWebCrawler` follows an explicit lifecycle pattern with `start()` and `close()` methods:

**start() Method**

```python
async def start(self):
    """Start the crawler explicitly without using context manager."""
    await self.crawler_strategy.__aenter__()
    self.logger.info(f"Crawl4AI {crawl4ai_version}", tag="INIT")
    self.ready = True
    return self
```

This method:
1. Calls `__aenter__()` on the crawler strategy, which launches the browser [crawl4ai/async_webcrawler.py:183]().
2. Logs the Crawl4AI version [crawl4ai/async_webcrawler.py:184]().
3. Sets `ready = True` flag [crawl4ai/async_webcrawler.py:185]().
4. Returns `self` for chaining [crawl4ai/async_webcrawler.py:186]().

Sources: [crawl4ai/async_webcrawler.py:176-186]()

**close() Method**

```python
async def close(self):
    """Close the crawler explicitly without using context manager."""
    await self.crawler_strategy.__aexit__(None, None, None)
```

This method:
1. Calls `__aexit__()` on the crawler strategy [crawl4ai/async_webcrawler.py:197]().
2. Closes the browser and cleans up resources via `browser_manager.close()` [crawl4ai/async_crawler_strategy.py:142]().
3. Resets the static Playwright instance in the strategy implementation [crawl4ai/async_crawler_strategy.py:144-145]().

Sources: [crawl4ai/async_webcrawler.py:188-197](), [crawl4ai/async_crawler_strategy.py:138-146]()

### Context Manager Usage

The recommended pattern is using `async with` for automatic resource management:

```python
# Recommended pattern - automatic lifecycle
async with AsyncWebCrawler(config=browser_config) as crawler:
    result = await crawler.arun(url="https://example.com")
    # Browser automatically closed when exiting context

# Manual lifecycle - more control
crawler = AsyncWebCrawler(config=browser_config)
await crawler.start()
try:
    result = await crawler.arun(url="https://example.com")
finally:
    await crawler.close()
```

**Context Manager Implementation**

```mermaid
graph LR
    Enter["__aenter__()"] --> Start["start()"]
    Start --> Strategy["crawler_strategy.__aenter__()"]
    Strategy --> Browser["Launch Browser"]
    Browser --> Hook["Execute on_browser_created hook"]
    Hook --> Ready["ready = True"]
    
    Exit["__aexit__()"] --> Close["close()"]
    Close --> StrategyExit["crawler_strategy.__aexit__()"]
    StrategyExit --> CleanBrowser["Close browser"]
    CleanBrowser --> ResetPW["Reset _playwright_instance"]
```

Sources: [crawl4ai/async_webcrawler.py:199-207](), [crawl4ai/async_crawler_strategy.py:120-146]()

### Auto-Start Mechanism

If `arun()` is called before explicit `start()`, the crawler auto-initializes:

```python
# In arun()
if not self.ready:
    await self.start()
```

Sources: [crawl4ai/async_webcrawler.py:241-242]()

---

## Single-URL Crawling: arun()

The `arun()` method executes a complete crawl pipeline for a single URL.

### Method Signature

```python
async def arun(
    self,
    url: str,
    config: CrawlerRunConfig = None,
    **kwargs,
) -> RunManyReturn:
```

**Return Type**: `RunManyReturn` is a `CrawlResultContainer` wrapping a `CrawlResult` object [crawl4ai/models.py:18-19]().

Sources: [crawl4ai/async_webcrawler.py:208-214]()

### Execution Pipeline

**arun() Execution Flow**

```mermaid
sequenceDiagram
    participant User
    participant AWC as arun()
    participant Cache as CacheContext
    participant DB as async_db_manager
    participant Validator as CacheValidator
    participant Robots as RobotsParser
    participant ACS as crawler_strategy.crawl()
    participant Process as aprocess_html()
    
    User->>AWC: arun(url, config)
    AWC->>AWC: Auto-start if not ready
    AWC->>AWC: Create CacheContext(url, cache_mode)
    
    alt cache_mode.should_read()
        AWC->>DB: aget_cached_url(url)
        DB-->>AWC: cached_result or None
        
        alt check_cache_freshness=True
            AWC->>DB: aget_cache_metadata(url)
            AWC->>Validator: validate(url, metadata)
            Validator-->>AWC: FRESH/STALE/ERROR
            
            alt Status is STALE
                AWC->>AWC: cached_result = None (force recrawl)
            end
        end
    end
    
    alt cached_result exists
        AWC-->>User: Return cached CrawlResult
    else No cache or BYPASS
        alt check_robots_txt=True
            AWC->>Robots: can_fetch(url, user_agent)
            alt blocked
                AWC-->>User: CrawlResult(success=False, status=403)
            end
        end
        
        AWC->>ACS: crawl(url, config)
        ACS-->>AWC: AsyncCrawlResponse(html, screenshot, etc.)
        
        AWC->>Process: aprocess_html(url, html, config)
        Process-->>AWC: CrawlResult(markdown, extracted_content, etc.)
        
        alt cache_mode.should_write()
            AWC->>DB: acache_url(crawl_result)
        end
        
        AWC-->>User: CrawlResultContainer(CrawlResult)
    end
```

Sources: [crawl4ai/async_webcrawler.py:241-505]()

### Cache Handling

The cache system uses a three-tier validation approach:

1. **Cache Mode Check** [crawl4ai/async_webcrawler.py:254-258](): Determines if cache should be read based on `CrawlerRunConfig.cache_mode`.
2. **Database Lookup** [crawl4ai/async_webcrawler.py:270](): Calls `async_db_manager.aget_cached_url(url)` to retrieve cached result.
3. **Smart Cache Validation** [crawl4ai/async_webcrawler.py:273-313](): If `check_cache_freshness=True`:
   - Retrieves cache metadata (ETag, Last-Modified, head_fingerprint).
   - Performs HEAD request via `CacheValidator.validate()`.
   - Returns FRESH/STALE/ERROR status.
   - Forces recrawl if STALE.

**Cache Status Values** [crawl4ai/models.py:160]():
- `"hit"`: Cache found and used.
- `"hit_validated"`: Cache found and validated as fresh.
- `"hit_fallback"`: Cache validation failed but cache used anyway.
- `"miss"`: No cache found, fresh crawl performed.

Sources: [crawl4ai/async_webcrawler.py:268-316](), [crawl4ai/cache_validator.py:53-54]()

---

## HTML Processing Pipeline: aprocess_html()

The `aprocess_html()` method transforms raw HTML into structured, extracted content.

### Processing Stages

**aprocess_html() Pipeline**

```mermaid
graph TB
    Input["Raw HTML + Config"]
    
    PrefetchCheck{{"prefetch=True?"}}
    PrefetchReturn["Return early with<br/>html + links only"]
    
    TargetCheck{{"target_elements?"}}
    ExtractTarget["Extract target element subtree"]
    UseFullHTML["Use full HTML"]
    
    Scrape["ContentScrapingStrategy.ascrap()<br/>(LXMLWebScrapingStrategy)"]
    ScrapResult["ScrapingResult:<br/>cleaned_html, media, links, metadata"]
    
    MDGen["MarkdownGenerator.generate_markdown()"]
    MDResult["MarkdownGenerationResult:<br/>raw_markdown, fit_markdown, citations"]
    
    ChunkCheck{{"chunking_strategy?"}}
    Chunk["Apply chunking strategy"]
    NoChunk["Use identity chunking"]
    
    ExtractCheck{{"extraction_strategy?"}}
    Extract["ExtractionStrategy.arun()"]
    ExtractedJSON["JSON extracted content"]
    NoExtract["extracted_content = None"]
    
    BuildResult["Build CrawlResult object"]
    
    Input --> PrefetchCheck
    PrefetchCheck -->|Yes| PrefetchReturn
    PrefetchCheck -->|No| TargetCheck
    TargetCheck -->|Set| ExtractTarget
    TargetCheck -->|None| UseFullHTML
    ExtractTarget --> Scrape
    UseFullHTML --> Scrape
    Scrape --> ScrapResult
    ScrapResult --> MDGen
    MDGen --> MDResult
    MDResult --> ChunkCheck
    ChunkCheck -->|Set| Chunk
    ChunkCheck -->|None| NoChunk
    Chunk --> ExtractCheck
    NoChunk --> ExtractCheck
    ExtractCheck -->|Set| Extract
    ExtractCheck -->|None| NoExtract
    Extract --> ExtractedJSON
    ExtractedJSON --> BuildResult
    NoExtract --> BuildResult
```

Sources: [crawl4ai/async_webcrawler.py:507-850]()

### Content Scraping and Markdown

**Step 1**: Instantiate scraping strategy (defaults to `LXMLWebScrapingStrategy`) [crawl4ai/async_webcrawler.py:588]().
**Step 2**: Execute scraping via `ascrap()` [crawl4ai/async_webcrawler.py:601]().
**Step 3**: Generate markdown from cleaned HTML via `agenerate_markdown()` [crawl4ai/async_webcrawler.py:661]().

Sources: [crawl4ai/async_webcrawler.py:588-681](), [crawl4ai/content_scraping_strategy.py:101-110]()

---

## Multi-URL Crawling: arun_many()

The `arun_many()` method orchestrates concurrent crawling of multiple URLs using dispatchers for concurrency control and memory-adaptive rate limiting.

### Method Signature

```python
async def arun_many(
    self,
    urls: Union[List[str], List[Any]],
    config: Optional[Union[CrawlerRunConfig, List[CrawlerRunConfig]]] = None,
    dispatcher: Optional[BaseDispatcher] = None,
    **kwargs
) -> RunManyReturn:
```

Sources: [crawl4ai/async_webcrawler.py:864-870]()

### URL-Config Matching

When multiple `CrawlerRunConfig` objects are provided, `AsyncWebCrawler` uses `url_matcher` patterns to select the appropriate configuration for each URL.

**Matching Logic** [crawl4ai/async_configs.py:117-120]():
- **Glob strings**: e.g., `"*.pdf"`.
- **Lambda functions**: e.g., `lambda url: 'api' in url`.
- **MatchMode**: `OR` (default) or `AND` logic for multiple patterns.

Sources: [crawl4ai/async_configs.py:37-41](), [docs/md_v2/api/arun_many.md:100-151]()

### Memory-Adaptive Dispatching

The default dispatcher, `MemoryAdaptiveDispatcher`, monitors system memory usage to prevent crashes and optimize throughput.

**Memory States** [tests/test_memory_macos.py:44-48]():
- **Normal**: Full concurrency.
- **Pressure**: Slow down new tasks.
- **Critical**: Pause or requeue tasks.
- **Recovery**: Resume after memory drops.

Sources: [crawl4ai/async_dispatcher.py:41](), [tests/test_memory_macos.py:23-38]()

---

## Session Management

Sessions enable browser page reuse across multiple crawls, preserving cookies, local storage, and navigation state.

### Session ID Mechanism

The `session_id` parameter in `CrawlerRunConfig` controls session behavior. If re-used in subsequent `arun()` calls, the same tab/page context is continued.

**Session Kill** [crawl4ai/async_crawler_strategy.py:147-163]():
To explicitly terminate a session, `kill_session(session_id)` is called. Note that in newer versions, session auto-kill is enabled, and manual killing is typically unnecessary.

Sources: [crawl4ai/async_webcrawler.py:147-150](), [crawl4ai/async_crawler_strategy.py:158-160]()

---

## Internal Components Integration

### Component Interaction Diagram

```mermaid
graph TB
    AWC["AsyncWebCrawler"]
    
    subgraph "Strategy Layer"
        ACS["AsyncPlaywrightCrawlerStrategy<br/>(async_crawler_strategy.py)"]
        BM["BrowserManager<br/>(browser_manager.py)"]
        Adapter["BrowserAdapter<br/>(PlaywrightAdapter/UndetectedAdapter)"]
    end
    
    subgraph "Configuration"
        BC["BrowserConfig<br/>(async_configs.py)"]
        CRC["CrawlerRunConfig<br/>(async_configs.py)"]
    end
    
    subgraph "Cache System"
        DBM["async_db_manager<br/>(async_database.py)"]
        CV["CacheValidator<br/>(cache_validator.py)"]
    end
    
    subgraph "Processing Strategies"
        CSS["ContentScrapingStrategy<br/>(LXMLWebScrapingStrategy)"]
        MDG["DefaultMarkdownGenerator<br/>(markdown_generation_strategy.py)"]
        ES["ExtractionStrategy<br/>(extraction_strategy.py)"]
    end
    
    AWC -->|"uses"| ACS
    AWC -->|"owns"| DBM
    AWC -->|"delegates to"| Dispatcher["MemoryAdaptiveDispatcher"]
    
    ACS -->|"manages"| BM
    ACS -->|"uses"| Adapter
    BM -->|"reads"| BC
    
    AWC -->|"reads"| CRC
    CRC -->|"contains"| BC
    CRC -->|"contains"| CSS
    CRC -->|"contains"| MDG
    CRC -->|"contains"| ES
    
    AWC -->|"calls"| CSS
    AWC -->|"calls"| MDG
    AWC -->|"calls"| ES
```

Sources: [crawl4ai/async_webcrawler.py:115-174](), [crawl4ai/async_crawler_strategy.py:46-118]()

### Key Relationships

**1. AsyncWebCrawler → AsyncCrawlerStrategy** [crawl4ai/async_webcrawler.py:150-154]():
Delegation pattern where crawler orchestrates but strategy executes the raw crawl.

**2. AsyncWebCrawler → async_db_manager** [crawl4ai/async_webcrawler.py:21]():
Singleton pattern for database access, used for retrieving and storing `CrawlResult` data [crawl4ai/async_webcrawler.py:270, 468]().

**3. AsyncWebCrawler → DeepCrawlDecorator** [crawl4ai/async_webcrawler.py:170-171]():
Decorator pattern that wraps `arun()` to add recursive crawling capabilities.

Sources: [crawl4ai/async_webcrawler.py:21](), [crawl4ai/async_webcrawler.py:147-171]()

---

## Thread Safety and Concurrency

### Lock Mechanism

When `thread_safe=True`, `AsyncWebCrawler` uses an `asyncio.Lock()` for serialization [crawl4ai/async_webcrawler.py:157](). This ensures that sensitive operations, like internal state updates, are protected during concurrent execution.

Sources: [crawl4ai/async_webcrawler.py:157]()

---

## Error Handling and Logging

### Error Context Extraction

When exceptions occur in `arun()`, detailed context is captured via `get_error_context()` [crawl4ai/async_webcrawler.py:48]().

```python
# In arun() exception handler
error_context = get_error_context(sys.exc_info())
error_message = (
    f"Unexpected error in _crawl_web at line {error_context['line_no']} "
    f"in {error_context['function']} ({error_context['filename']}):\n"
    f"Error: {str(e)}\n\n"
    f"Code context:\n{error_context['code_context']}"
)
```

Sources: [crawl4ai/async_webcrawler.py:45-53](), [crawl4ai/async_database.py:113-115]()

### Logger Integration

The `AsyncLogger` is initialized during construction [crawl4ai/async_webcrawler.py:141-145]() and provides tagged logging for various crawler operations such as `INIT`, `FETCH`, `COMPLETE`, and `ERROR`.

Sources: [crawl4ai/async_webcrawler.py:141-145](), [crawl4ai/async_logger.py:14-17]()

---

**Key Files Referenced:**
- [crawl4ai/async_webcrawler.py:58-850]() - Main class implementation.
- [crawl4ai/async_crawler_strategy.py:46-163]() - Strategy pattern and browser interaction.
- [crawl4ai/async_configs.py:117-201]() - Configuration classes and matching logic.
- [crawl4ai/models.py:130-216]() - `CrawlResult` and related data models.
- [crawl4ai/async_database.py:24-115]() - Cache and database operations.
- [crawl4ai/async_dispatcher.py:41-53]() - Multi-URL concurrency control.
- [tests/test_memory_macos.py:7-38]() - Memory monitoring logic.

---

# Page: Crawler Strategy and Execution

# Crawler Strategy and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/__init__.py](crawl4ai/__init__.py)
- [crawl4ai/async_configs.py](crawl4ai/async_configs.py)
- [crawl4ai/async_crawler_strategy.py](crawl4ai/async_crawler_strategy.py)
- [crawl4ai/async_database.py](crawl4ai/async_database.py)
- [crawl4ai/async_webcrawler.py](crawl4ai/async_webcrawler.py)
- [crawl4ai/browser_adapter.py](crawl4ai/browser_adapter.py)
- [crawl4ai/browser_manager.py](crawl4ai/browser_manager.py)
- [crawl4ai/content_scraping_strategy.py](crawl4ai/content_scraping_strategy.py)
- [crawl4ai/models.py](crawl4ai/models.py)
- [docs/examples/c4a_script/api_usage_examples.py](docs/examples/c4a_script/api_usage_examples.py)
- [docs/examples/c4a_script/c4a_script_hello_world.py](docs/examples/c4a_script/c4a_script_hello_world.py)
- [docs/examples/c4a_script/c4a_script_hello_world_error.py](docs/examples/c4a_script/c4a_script_hello_world_error.py)
- [docs/examples/hello_world_undetected.py](docs/examples/hello_world_undetected.py)
- [docs/examples/stealth_mode_example.py](docs/examples/stealth_mode_example.py)
- [tests/browser/test_page_reuse_race_condition.py](tests/browser/test_page_reuse_race_condition.py)

</details>



## Purpose and Scope

This document explains the crawler strategy architecture and the execution flow of individual crawl requests in Crawl4AI. It covers the `AsyncCrawlerStrategy` interface, the primary `AsyncPlaywrightCrawlerStrategy` implementation, and the lifecycle of browser-level responses.

For information about how `AsyncWebCrawler` orchestrates the overall crawling process, see [AsyncWebCrawler](2.1). For configuration options that control crawl behavior, see [Configuration System](2.3). For the final data models returned to users, see [Data Models and Results](2.4).

---

## Strategy Pattern Architecture

Crawl4AI uses the Strategy pattern to separate the crawling mechanism from the orchestration logic. The `AsyncWebCrawler` class delegates all browser interaction and HTML retrieval to an `AsyncCrawlerStrategy` implementation [[crawl4ai/async_webcrawler.py:146-154]]().

### Strategy Class Hierarchy

The architecture utilizes a tiered approach where the strategy interacts with a `BrowserManager` for lifecycle control and a `BrowserAdapter` for low-level browser commands.

**Strategy and Adapter Relationship**
```mermaid
classDiagram
    class AsyncCrawlerStrategy {
        <<abstract>>
        +crawl(url, **kwargs)* AsyncCrawlResponse
    }
    
    class AsyncPlaywrightCrawlerStrategy {
        +BrowserConfig browser_config
        +BrowserManager browser_manager
        +BrowserAdapter adapter
        +AsyncLogger logger
        +Dict hooks
        +__init__(browser_config, logger, browser_adapter)
        +start()
        +close()
        +crawl(url, **kwargs)
        +set_hook(hook_type, hook)
        +execute_hook(hook_type, *args, **kwargs)
        +smart_wait(page, wait_for, timeout)
        +kill_session(session_id)
    }
    
    class BrowserManager {
        +BrowserConfig browser_config
        +Browser browser
        +BrowserContext default_context
        +start()
        +close()
        +get_page(config)
        +kill_session(session_id)
    }
    
    class BrowserAdapter {
        <<abstract>>
        +evaluate(page, js_code)*
        +setup_console_capture(page, captured)*
    }
    
    class PlaywrightAdapter {
        +evaluate(page, js_code)
        +setup_console_capture(page, captured)
    }
    
    class UndetectedAdapter {
        +evaluate(page, js_code)
        +setup_console_capture(page, captured)
    }
    
    AsyncCrawlerStrategy <|-- AsyncPlaywrightCrawlerStrategy
    AsyncPlaywrightCrawlerStrategy --> BrowserManager : "Uses for lifecycle"
    AsyncPlaywrightCrawlerStrategy --> BrowserAdapter : "Uses for JS/CDP"
    BrowserAdapter <|-- PlaywrightAdapter
    BrowserAdapter <|-- UndetectedAdapter
```
**Sources:** [crawl4ai/async_crawler_strategy.py:36-46](), [crawl4ai/async_crawler_strategy.py:75-118](), [crawl4ai/browser_manager.py:44-173]()

---

## AsyncCrawlerStrategy Interface

The `AsyncCrawlerStrategy` abstract base class defines the contract that all crawler implementations must fulfill [[crawl4ai/async_crawler_strategy.py:36-44]]().

### Core Method

The only required method is `crawl()`:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `crawl()` | `async crawl(url: str, **kwargs) -> AsyncCrawlResponse` | Execute a single crawl request and return raw response [[crawl4ai/async_crawler_strategy.py:42-44]]() |

### AsyncCrawlResponse Structure

The `crawl()` method returns an `AsyncCrawlResponse` (defined in `models.py`) containing the raw output of the browser execution phase [[crawl4ai/async_crawler_strategy.py:18]]().

| Field | Type | Description |
|-------|------|-------------|
| `html` | `str` | Raw HTML content from the page |
| `response_headers` | `dict` | HTTP response headers |
| `status_code` | `int` | HTTP status code |
| `screenshot` | `str` | Base64-encoded screenshot |
| `pdf_data` | `bytes` | PDF binary data |
| `downloaded_files` | `List[str]` | Paths to files downloaded during session |
| `js_execution_result` | `Dict` | Results from `js_code` execution |

**Sources:** [crawl4ai/async_crawler_strategy.py:42-44](), [crawl4ai/models.py:130-162]()

---

## AsyncPlaywrightCrawlerStrategy Implementation

`AsyncPlaywrightCrawlerStrategy` is the primary crawler implementation, using Playwright for browser automation [[crawl4ai/async_crawler_strategy.py:46]]().

### Initialization and Lifecycle

The strategy is initialized with a `BrowserConfig` and a `BrowserAdapter`. It manages the `BrowserManager` instance which handles the actual Playwright process [[crawl4ai/async_crawler_strategy.py:90-118]]().

**Lifecycle Sequence**
```mermaid
sequenceDiagram
    participant AWC as AsyncWebCrawler
    participant APCS as AsyncPlaywrightCrawlerStrategy
    participant BM as BrowserManager
    
    AWC->>APCS: start() / __aenter__()
    APCS->>BM: start()
    BM->>BM: Launch Browser Process
    APCS->>APCS: execute_hook("on_browser_created")
    
    Note over AWC,BM: Ready to crawl
    
    AWC->>APCS: close() / __aexit__()
    APCS->>BM: close()
    BM->>BM: Terminate Process
```
**Sources:** [crawl4ai/async_crawler_strategy.py:127-146](), [crawl4ai/async_webcrawler.py:174-184]()

---

## Crawl Request Execution Flow

The `crawl()` method handles URL routing and determines whether to use a full browser or a "fast path" for local/raw content [[crawl4ai/async_crawler_strategy.py:429-503]]().

### URL Type Routing

```mermaid
flowchart TB
    Start["crawl(url, **kwargs)"]
    
    CheckPrefix{"URL prefix?"}
    
    Web["http:// or https://"]
    File["file://"]
    Raw["raw:// or raw:"]
    
    CheckBrowser{"Needs browser<br/>processing?"}
    
    FastPath["Fast path:<br/>Direct Read<br/>Return AsyncCrawlResponse"]
    
    CrawlWeb["_crawl_web(url, config)"]
    
    Start --> CheckPrefix
    
    CheckPrefix -->|"http(s)://"| Web
    CheckPrefix -->|"file://"| File
    CheckPrefix -->|"raw:"| Raw
    
    Web --> CrawlWeb
    
    File --> CheckBrowser
    Raw --> CheckBrowser
    
    CheckBrowser -->|"screenshot/js_code/etc."| CrawlWeb
    CheckBrowser -->|"No browser config"| FastPath
```
**Sources:** [crawl4ai/async_crawler_strategy.py:431-480]()

### Browser Processing Criteria
Browser processing for `file://` or `raw:` is triggered if `CrawlerRunConfig` specifies features like `screenshot`, `pdf`, `js_code`, or `wait_for` [[crawl4ai/async_crawler_strategy.py:457-471]]().

---

## The _crawl_web Method Pipeline

The `_crawl_web()` method is the core execution engine [[crawl4ai/async_crawler_strategy.py:504]]().

### Execution Stages

1.  **Page Setup**: Requests a page from `BrowserManager.get_page()` [[crawl4ai/async_crawler_strategy.py:542]]().
2.  **Hook Injection**: Executes `on_page_context_created` [[crawl4ai/async_crawler_strategy.py:557]]().
3.  **Navigation**: Performs `page.goto()` with configurable `wait_until` and `timeout` [[crawl4ai/async_crawler_strategy.py:695]]().
4.  **Interaction**:
    *   **Smart Wait**: Polls for CSS or JS conditions [[crawl4ai/async_crawler_strategy.py:734]]().
    *   **JS Execution**: Runs custom scripts via `adapter.evaluate()` [[crawl4ai/async_crawler_strategy.py:772]]().
    *   **Content Cleanup**: Removes overlays or simulates user behavior [[crawl4ai/async_crawler_strategy.py:760-766]]().
5.  **Data Extraction**: Captures HTML, screenshots, and PDFs [[crawl4ai/async_crawler_strategy.py:787-810]]().

**Sources:** [crawl4ai/async_crawler_strategy.py:504-817]()

---

## Smart Wait System

The `smart_wait()` method provides flexible waiting for page conditions, supporting CSS selectors or JavaScript predicates [[crawl4ai/async_crawler_strategy.py:231]]().

```mermaid
flowchart LR
    Input["wait_for string"]
    
    CheckPrefix{"Explicit<br/>prefix?"}
    
    JSPrefix["'js:'"]
    CSSPrefix["'css:'"]
    Auto["Auto-detect"]
    
    ExecuteJS["adapter.evaluate()<br/>Predicate Check"]
    WaitForSelector["page.wait_for_selector()"]
    
    Input --> CheckPrefix
    CheckPrefix --> JSPrefix --> ExecuteJS
    CheckPrefix --> CSSPrefix --> WaitForSelector
    CheckPrefix --> Auto --> ExecuteJS
```
**Sources:** [crawl4ai/async_crawler_strategy.py:231-294]()

---

## Hooks System

The hooks system allows custom logic injection at key points. All hooks except `on_browser_created` accept a `page` and `context` [[crawl4ai/async_crawler_strategy.py:164-177]]().

| Hook Name | When Executed |
|-----------|---------------|
| `on_browser_created` | Immediately after `BrowserManager.start()` [[crawl4ai/async_crawler_strategy.py:132]]() |
| `before_goto` | Before `page.goto()` [[crawl4ai/async_crawler_strategy.py:686]]() |
| `after_goto` | After successful navigation [[crawl4ai/async_crawler_strategy.py:726]]() |
| `before_retrieve_html` | Before calling `page.content()` [[crawl4ai/async_crawler_strategy.py:783]]() |

**Sources:** [crawl4ai/async_crawler_strategy.py:101-111](), [crawl4ai/async_crawler_strategy.py:164-180]()

---

## Integration with AsyncWebCrawler

`AsyncWebCrawler` orchestrates the flow between caching, the crawler strategy, and the content processor [[crawl4ai/async_webcrawler.py:373]]().

**Orchestration Pipeline**
```mermaid
sequenceDiagram
    participant AWC as AsyncWebCrawler
    participant DB as AsyncDatabaseManager
    participant ACS as AsyncCrawlerStrategy
    participant LXML as LXMLWebScrapingStrategy
    
    AWC->>DB: Check Cache (if ENABLED)
    alt Cache Miss
        AWC->>ACS: crawl(url, config)
        ACS-->>AWC: AsyncCrawlResponse (HTML, status)
        AWC->>LXML: scrap(html)
        LXML-->>AWC: ScrapingResult (Links, Media)
        AWC->>DB: Store in Cache
    end
    AWC-->>AWC: Construct CrawlResult
```
**Sources:** [crawl4ai/async_webcrawler.py:373-483](), [crawl4ai/async_database.py:24-40](), [crawl4ai/content_scraping_strategy.py:122-185]()

### Key Orchestration Steps
*   **Strategy Execution**: `await self.crawler_strategy.crawl(url, config=config)` [[crawl4ai/async_webcrawler.py:400]]().
*   **HTML Sanitization**: Uses `sanitize_input_encode` on raw HTML [[crawl4ai/async_webcrawler.py:412]]().
*   **Content Processing**: Calls `aprocess_html` to handle markdown generation and extraction [[crawl4ai/async_webcrawler.py:422]]().
*   **Result Assembly**: Combines metadata, status codes, and processed content into a `CrawlResult` [[crawl4ai/async_webcrawler.py:436-483]]().

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/c4ai-check.md](.claude/commands/c4ai-check.md)
- [docs/examples/full_page_screenshot_and_pdf_export.md](docs/examples/full_page_screenshot_and_pdf_export.md)
- [docs/md_v2/advanced/advanced-features.md](docs/md_v2/advanced/advanced-features.md)
- [docs/md_v2/api/parameters.md](docs/md_v2/api/parameters.md)
- [docs/md_v2/complete-sdk-reference.md](docs/md_v2/complete-sdk-reference.md)
- [docs/md_v2/core/browser-crawler-config.md](docs/md_v2/core/browser-crawler-config.md)
- [tests/regression/__init__.py](tests/regression/__init__.py)
- [tests/regression/conftest.py](tests/regression/conftest.py)
- [tests/regression/test_reg_browser.py](tests/regression/test_reg_browser.py)
- [tests/regression/test_reg_config.py](tests/regression/test_reg_config.py)
- [tests/regression/test_reg_content.py](tests/regression/test_reg_content.py)
- [tests/regression/test_reg_core_crawl.py](tests/regression/test_reg_core_crawl.py)
- [tests/regression/test_reg_deep_crawl.py](tests/regression/test_reg_deep_crawl.py)
- [tests/regression/test_reg_edge_cases.py](tests/regression/test_reg_edge_cases.py)
- [tests/regression/test_reg_extraction.py](tests/regression/test_reg_extraction.py)
- [tests/regression/test_reg_utils.py](tests/regression/test_reg_utils.py)
- [tests/test_issue_1848_logger_serialize.py](tests/test_issue_1848_logger_serialize.py)

</details>



## Purpose and Scope

The Configuration System in Crawl4AI provides a tiered hierarchy for controlling browser behavior, crawl execution, and LLM integration. It is designed for both programmatic use in Python and serializable communication in distributed environments like Docker. This system decouples resource management (browser processes) from request-specific logic (extraction strategies).

**Related pages:**
- For usage examples of these configurations, see [Quick Start Guide](1.2)
- For the `AsyncWebCrawler` class that consumes these configs, see [AsyncWebCrawler](2.1)
- For the crawler execution pipeline, see [Crawler Strategy and Execution](2.2)

---

## Configuration Hierarchy

Crawl4AI separates configuration into three distinct levels, each serving a different scope and lifecycle.

Title: Configuration Lifecycle and Scope
```mermaid
graph TB
    subgraph "Configuration Levels"
        BC["BrowserConfig<br/>Browser Instance Scope"]
        CRC["CrawlerRunConfig<br/>Per-Request Scope"]
        LC["LLMConfig<br/>AI Provider Scope"]
    end
    
    subgraph "Code Entity Association"
        BC --- BC_Class["crawl4ai.async_configs.BrowserConfig"]
        CRC --- CRC_Class["crawl4ai.async_configs.CrawlerRunConfig"]
        LC --- LC_Class["crawl4ai.async_configs.LLMConfig"]
    end
    
    subgraph "Lifecycle"
        BC --> |"Passed to __init__"| Instance["AsyncWebCrawler Instance"]
        Instance --> |"Passed to arun()"| CRC
        CRC --> |"Referenced by ExtractionStrategy"| LC
    end
```
Sources: [crawl4ai/async_configs.py:354-759](), [crawl4ai/async_configs.py:761-1644](), [crawl4ai/async_configs.py:1646-1758]()

---

## Core Configuration Classes

### BrowserConfig

`BrowserConfig` dictates **how** the browser is launched and behaves. It is set once when creating an `AsyncWebCrawler` and applies to the lifecycle of the browser process managed by `BrowserManager`.

Title: BrowserConfig to ManagedBrowser Data Flow
```mermaid
graph LR
    BC["BrowserConfig"] --> BM["BrowserManager"]
    BM --> Flags["build_browser_flags()"]
    Flags --> Proc["subprocess.Popen (Browser Process)"]
    
    subgraph "Key Parameters"
        BC --> BT["browser_type"]
        BC --> Mode["browser_mode"]
        BC --> Stealth["enable_stealth"]
        BC --> Memory["memory_saving_mode"]
    end

    subgraph "Implementation Entities"
        BM_Class["crawl4ai.browser_manager.BrowserManager"]
        MB_Class["crawl4ai.browser_manager.ManagedBrowser"]
    end
```

**Key Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `browser_type` | str | Engine: `"chromium"`, `"firefox"`, `"webkit"` | `"chromium"` |
| `headless` | bool | Run without visible UI | `True` |
| `browser_mode` | str | `"dedicated"`, `"builtin"`, `"custom"`, `"docker"` | `"dedicated"` |
| `use_managed_browser`| bool | Launch via CDP for advanced control | `False` |
| `proxy_config` | ProxyConfig | Proxy server and credentials | `None` |
| `enable_stealth` | bool | Uses `playwright-stealth` to avoid detection | `False` |
| `text_mode` | bool | Disables images/heavy content | `False` |
| `light_mode` | bool | Disables background features for performance | `False` |
| `avoid_ads` | bool | Blocks common ad/tracker domains | `False` |
| `avoid_css` | bool | Blocks loading of CSS files | `False` |

**Browser Modes Explained:**
The `browser_mode` determines how `BrowserManager` connects to the browser:
- `"dedicated"`: Creates a fresh browser instance for the session. [docs/md_v2/api/parameters.md:24-24]()
- `"builtin"`: Uses the builtin CDP browser running in the background. [docs/md_v2/api/parameters.md:24-24]()
- `"custom"`: Uses explicit CDP settings provided in `cdp_url`. [docs/md_v2/api/parameters.md:24-24]()
- `"docker"`: Runs browser in a Docker container with isolation. [docs/md_v2/core/browser-crawler-config.md:65-65]()

Sources: [docs/md_v2/api/parameters.md:20-55](), [docs/md_v2/core/browser-crawler-config.md:16-47](), [tests/regression/test_reg_config.py:40-79]()

---

### CrawlerRunConfig

`CrawlerRunConfig` dictates **how** each individual crawl operates. It is passed to `arun()` or `arun_many()` and can be unique per URL.

**Key Parameter Categories:**

*   **Caching:** Controlled by `cache_mode` (e.g., `CacheMode.BYPASS`, `CacheMode.ENABLED`). [docs/md_v2/api/parameters.md:102-110]()
*   **JS Execution:** `js_code` (string or list), `wait_for` (CSS selector or JS function), and `js_only` mode. [docs/md_v2/api/parameters.md:154-175]()
*   **Visuals & Exports:** `screenshot` (bool), `pdf` (bool), and `force_viewport_screenshot`. [docs/examples/full_page_screenshot_and_pdf_export.md:30-34](), [docs/examples/full_page_screenshot_and_pdf_export.md:88-90]()
*   **Deep Crawling:** Configured via `deep_crawl_strategy` (e.g., `BFSDeepCrawlStrategy`). [tests/regression/test_reg_deep_crawl.py:48-49]()
*   **Markdown Generation:** Controlled via `markdown_generator` and `content_filter`. [docs/md_v2/api/parameters.md:224-230]()

Sources: [docs/md_v2/api/parameters.md:98-335](), [docs/md_v2/core/browser-crawler-config.md:154-162](), [tests/regression/test_reg_config.py:196-235]()

---

### LLMConfig

`LLMConfig` configures the AI provider settings used by extraction and filtering strategies.

**Key Parameters:**
- `provider`: Format `"provider/model"` (e.g., `"openai/gpt-4o"`, `"ollama/llama3.3"`). [docs/md_v2/api/parameters.md:364-364]()
- `api_token`: API key for the provider. [docs/md_v2/api/parameters.md:366-366]()
- `temperature`: Controls output randomness. [docs/md_v2/api/parameters.md:374-374]()
- `base_url`: Custom endpoint for the LLM provider. [docs/md_v2/api/parameters.md:370-370]()

Sources: [docs/md_v2/api/parameters.md:358-385](), [docs/md_v2/core/browser-crawler-config.md:7-7]()

---

### Strategy Configuration Pattern

`CrawlerRunConfig` uses the Strategy pattern to allow pluggable logic for different stages of the content processing pipeline.

Title: Pipeline Strategy Association
```mermaid
graph LR
    CRC["CrawlerRunConfig"]
    
    CRC --> ES["extraction_strategy"]
    ES --- ES_Impl["LLMExtractionStrategy<br/>JsonCssExtractionStrategy<br/>CosineStrategy"]
    
    CRC --> MG["markdown_generator"]
    MG --- MG_Impl["DefaultMarkdownGenerator"]
    
    CRC --> CF["content_filter"]
    CF --- CF_Impl["PruningContentFilter<br/>BM25ContentFilter<br/>LLMContentFilter"]
    
    CRC --> DCS["deep_crawl_strategy"]
    DCS --- DCS_Impl["BFSDeepCrawlStrategy<br/>DFSDeepCrawlStrategy"]
```
Sources: [docs/md_v2/api/parameters.md:224-230](), [docs/md_v2/api/parameters.md:244-244](), [tests/regression/test_reg_deep_crawl.py:11-15]()

---

## Configuration Serialization

Crawl4AI includes a specialized serialization system to facilitate Docker and API usage. It converts complex Python objects into a standard `{type, params}` dictionary format.

**Key Components:**
- `to_serializable_dict(obj)`: Converts objects to JSON-compatible dicts. [tests/test_issue_1848_logger_serialize.py:15-15]()
- `from_serializable_dict(data)`: Reconstructs objects from dicts, restricted to an allowlist `ALLOWED_DESERIALIZE_TYPES`. [tests/test_issue_1848_logger_serialize.py:16-17]()

**Handling Non-Serializable Types:**
To prevent errors in distributed environments, certain types (like `logging.Logger` or arbitrary callables) are skipped during serialization (returned as `None`) rather than raising exceptions. [tests/test_issue_1848_logger_serialize.py:31-36]()

Sources: [tests/test_issue_1848_logger_serialize.py:1-110](), [tests/regression/test_reg_config.py:18-18]()

---

## Class-Level Defaults

Both `BrowserConfig` and `CrawlerRunConfig` support **class-level default overrides** via `set_defaults()`. This is useful in server/cloud deployments where every config instance needs the same base settings.

**Methods:**
- `set_defaults(**kwargs)`: Set class-level defaults. [docs/md_v2/core/browser-crawler-config.md:177-177]()
- `get_defaults()`: Return the current class-level overrides. [docs/md_v2/core/browser-crawler-config.md:178-178]()
- `reset_defaults()`: Clear all overrides. [tests/regression/test_reg_config.py:192-192]()

**Priority Order:**
1. Explicit arguments passed to the class constructor. [tests/regression/test_reg_config.py:176-181]()
2. Class-level user defaults (set via `set_defaults`). [tests/regression/test_reg_config.py:167-172]()
3. Hardcoded system defaults. [tests/regression/test_reg_config.py:43-78]()

Sources: [docs/md_v2/core/browser-crawler-config.md:149-178](), [tests/regression/test_reg_config.py:164-192]()

---

# Page: Data Models and Results

# Data Models and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/legacy/web_crawler.py](crawl4ai/legacy/web_crawler.py)
- [crawl4ai/types.py](crawl4ai/types.py)
- [docs/blog/release-v0.7.1.md](docs/blog/release-v0.7.1.md)
- [docs/examples/dispatcher_example.py](docs/examples/dispatcher_example.py)
- [docs/examples/link_head_extraction_example.py](docs/examples/link_head_extraction_example.py)
- [docs/examples/scraping_strategies_performance.py](docs/examples/scraping_strategies_performance.py)
- [docs/md_v2/core/crawler-result.md](docs/md_v2/core/crawler-result.md)
- [docs/md_v2/core/link-media.md](docs/md_v2/core/link-media.md)
- [docs/md_v2/migration/webscraping-strategy-migration.md](docs/md_v2/migration/webscraping-strategy-migration.md)
- [tests/test_link_extractor.py](tests/test_link_extractor.py)

</details>



This page documents the data models returned by Crawl4AI's crawling operations, including `CrawlResult`, `MarkdownGenerationResult`, `DispatchResult`, and related structures. These models represent the output at different stages of the crawling and processing pipeline.

---

## Result Model Hierarchy

The crawling pipeline produces results at multiple stages, each represented by a specific model. Understanding this hierarchy helps clarify where each model is used and what data it contains.

### Logical Model Relationship
```mermaid
graph TB
    subgraph "User-Facing Results"
        CrawlResult["CrawlResult<br/>(Final Output)"]
        CrawlResultContainer["CrawlResultContainer<br/>(Wrapper for single/batch)"]
    end
    
    subgraph "Internal Pipeline Results"
        AsyncCrawlResponse["AsyncCrawlResponse<br/>(Browser Strategy Output)"]
        ScrapingResult["ScrapingResult<br/>(HTML Processor Output)"]
        MarkdownResult["MarkdownGenerationResult<br/>(Markdown Generator Output)"]
    end
    
    subgraph "Component Results"
        Media["Media<br/>(images, videos, audios, tables)"]
        Links["Links<br/>(internal, external)"]
        MediaItem["MediaItem<br/>(Individual media asset)"]
        Link["Link<br/>(Individual link)"]
    end
    
    subgraph "Multi-URL Results"
        CrawlerTaskResult["CrawlerTaskResult<br/>(Per-task metadata)"]
        DispatchResult["DispatchResult<br/>(Dispatcher stats)"]
        CrawlStats["CrawlStats<br/>(Progress tracking)"]
    end
    
    AsyncCrawlResponse --> CrawlResult
    ScrapingResult --> CrawlResult
    MarkdownResult --> CrawlResult
    
    Media --> ScrapingResult
    Links --> ScrapingResult
    MediaItem --> Media
    Link --> Links
    
    CrawlResult --> CrawlResultContainer
    CrawlerTaskResult --> CrawlResultContainer
    DispatchResult --> CrawlResult
```

**Sources:** [docs/md_v2/core/crawler-result.md:12-49](), [crawl4ai/types.py:99-100]()

---

## CrawlResult: The Primary Output Model

`CrawlResult` is the main data structure returned by `AsyncWebCrawler.arun()` and contains all extracted information from a crawled page. It is defined as a Pydantic `BaseModel`.

### Core Fields and Attributes

| Field | Type | Description |
|-------|------|-------------|
| `url` | `str` | The final crawled URL (after redirects) [docs/md_v2/core/crawler-result.md:20]() |
| `redirected_url` | `Optional[str]` | The URL after any redirects [docs/md_v2/core/crawler-result.md:41]() |
| `html` | `str` | Original, unmodified page HTML [docs/md_v2/core/crawler-result.md:21]() |
| `cleaned_html` | `Optional[str]` | Sanitized HTML with scripts/styles removed [docs/md_v2/core/crawler-result.md:24]() |
| `fit_html` | `Optional[str]` | Preprocessed HTML optimized for extraction [docs/md_v2/core/crawler-result.md:22]() |
| `success` | `bool` | `True` if the crawl completed without major errors [docs/md_v2/core/crawler-result.md:23]() |
| `status_code` | `Optional[int]` | HTTP status code (e.g., 200) [docs/md_v2/core/crawler-result.md:38]() |
| `redirected_status_code` | `Optional[int]` | HTTP status code of the final destination [docs/md_v2/core/crawler-result.md:42]() |

### Content and Media Fields

| Field | Type | Description |
|-------|------|-------------|
| `markdown` | `MarkdownGenerationResult` | Multiple markdown variants (raw, fit, citations) [docs/md_v2/core/crawler-result.md:32]() |
| `extracted_content` | `Optional[str]` | Output from a structured extraction (CSS/LLM) [docs/md_v2/core/crawler-result.md:33]() |
| `media` | `Dict[str, List[Dict]]` | Extracted images, videos, and audios with attributes [docs/md_v2/core/crawler-result.md:25]() |
| `tables` | `List[Dict]` | Table data (headers, rows, caption, summary) [docs/md_v2/core/crawler-result.md:45]() |
| `links` | `Dict[str, List[Dict]]` | Internal and external links with text and metadata [docs/md_v2/core/crawler-result.md:26]() |
| `metadata` | `Optional[dict]` | Additional info about the crawl or page [docs/md_v2/core/crawler-result.md:34]() |

### Artifacts and Diagnostics

| Field | Type | Description |
|-------|------|-------------|
| `screenshot` | `Optional[str]` | Base64-encoded screenshot [docs/md_v2/core/crawler-result.md:29]() |
| `pdf` | `Optional[bytes]` | PDF version of the page [docs/md_v2/core/crawler-result.md:30]() |
| `mhtml` | `Optional[str]` | MHTML snapshot of the full page [docs/md_v2/core/crawler-result.md:31]() |
| `network_requests` | `Optional[List[Dict]]` | List of captured network activity [docs/md_v2/core/crawler-result.md:43]() |
| `console_messages` | `Optional[List[Dict]]` | List of browser console messages [docs/md_v2/core/crawler-result.md:44]() |
| `ssl_certificate` | `Optional[SSLCertificate]` | SSL certificate info if requested [docs/md_v2/core/crawler-result.md:39]() |
| `downloaded_files` | `Optional[List[str]]` | Filepaths of saved downloads [docs/md_v2/core/crawler-result.md:27]() |

**Sources:** [docs/md_v2/core/crawler-result.md:19-49](), [docs/md_v2/core/crawler-result.md:51-80]()

---

## MarkdownGenerationResult

`MarkdownGenerationResult` is generated by the markdown generation pipeline and contains multiple versions of the page content converted to markdown.

### Data Structure
- `raw_markdown`: The basic HTML-to-Markdown conversion [docs/md_v2/core/crawler-result.md:13]().
- `markdown_with_citations`: Markdown using citations for links [docs/md_v2/core/crawler-result.md:14]().
- `references_markdown`: A separate list of references for the citations [docs/md_v2/core/crawler-result.md:15]().
- `fit_markdown`: A filtered version optimized for LLMs [docs/md_v2/core/crawler-result.md:16]().
- `fit_html`: The HTML that resulted in the `fit_markdown` [docs/md_v2/core/crawler-result.md:17]().

**Sources:** [docs/md_v2/core/crawler-result.md:12-18](), [docs/md_v2/core/crawler-result.md:115-125]()

---

## Link and Media Structures

Crawl4AI performs deep extraction of links and media, storing them in structured dictionaries within `CrawlResult`.

### Link Extraction
Links are categorized into `internal` and `external`. Each link dictionary typically contains:
- `href`: The raw URL [docs/md_v2/core/link-media.md:101]().
- `text`: The anchor text [docs/md_v2/core/link-media.md:102]().
- `title`: The title attribute [docs/md_v2/core/link-media.md:103]().
- `base_domain`: The domain for easy filtering [docs/md_v2/core/link-media.md:104]().

### Advanced Link Preview
When `LinkPreviewConfig` is enabled, links are enhanced with:
- `head_data`: Extracted `<head>` metadata (title, description) [docs/examples/link_head_extraction_example.py:78-84]().
- `intrinsic_score`: Quality score based on URL and text [docs/examples/link_head_extraction_example.py:65]().
- `contextual_score`: Relevance score based on a provided query [docs/examples/link_head_extraction_example.py:66]().
- `total_score`: Combined ranking score [docs/examples/link_head_extraction_example.py:67]().

**Sources:** [docs/md_v2/core/link-media.md:50-105](), [docs/examples/link_head_extraction_example.py:24-87]()

---

## Internal Strategy Models

### Natural Language to Code Entity Space: Browser Strategy
This diagram maps the browser's raw output to internal response entities.

```mermaid
graph LR
    subgraph "Natural Language Space"
        PageHTML["The raw page source"]
        Status["HTTP status code"]
        Headers["Response headers"]
        MediaFiles["Screenshots or PDFs"]
    end

    subgraph "Code Entity Space"
        ACR["AsyncCrawlResponse"]
        ACR_html["ACR.html"]
        ACR_status["ACR.status_code"]
        ACR_headers["ACR.response_headers"]
        ACR_screenshot["ACR.screenshot"]
    end

    PageHTML -.-> ACR_html
    Status -.-> ACR_status
    Headers -.-> ACR_headers
    MediaFiles -.-> ACR_screenshot
```

**Sources:** [docs/md_v2/core/crawler-result.md:51-80](), [crawl4ai/legacy/web_crawler.py:193-194]()

---

## Multi-URL and Dispatcher Results

When using `arun_many`, results are managed via dispatchers which track execution metadata.

### DispatchResult
`DispatchResult` contains performance and resource metrics for a batch operation:
- `memory_usage`: List of memory snapshots during the crawl [docs/md_v2/core/crawler-result.md:75]().
- `peak_memory`: Maximum memory consumed during the session.
- `start_time` / `end_time`: Execution timestamps.

### Natural Language to Code Entity Space: Dispatching
This diagram maps concurrency and resource concepts to the specific dispatcher models.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Memory["RAM usage monitoring"]
        Timing["Start and end times"]
        Throttling["Rate limiting delays"]
        Batch["The whole group of results"]
    end

    subgraph "Code Entity Space"
        DR["DispatchResult"]
        DR_mem["DR.memory_usage"]
        RL["RateLimiter"]
        MAD["MemoryAdaptiveDispatcher"]
        SD["SemaphoreDispatcher"]
    end

    Memory -.-> DR_mem
    Memory -.-> MAD
    Timing -.-> DR
    Throttling -.-> RL
    Batch -.-> SD
```

**Sources:** [docs/examples/dispatcher_example.py:9-11](), [docs/examples/dispatcher_example.py:23-29](), [docs/md_v2/core/crawler-result.md:75]()

---

## Content Processing: LXMLWebScrapingStrategy

The `LXMLWebScrapingStrategy` (aliased as `WebScrapingStrategy`) is the core engine for generating the structured data in `CrawlResult`.

### Implementation Details
The strategy processes the raw HTML to:
1. Extract and score images/media [docs/examples/scraping_strategies_performance.py:56]().
2. Clean HTML based on `CrawlerRunConfig` (e.g., `excluded_tags`) [docs/md_v2/core/crawler-result.md:98-101]().
3. Extract tables into structured JSON [docs/md_v2/core/crawler-result.md:80]().

**Sources:** [docs/md_v2/migration/webscraping-strategy-migration.md:9-12](), [docs/examples/scraping_strategies_performance.py:89-90]()

---

# Page: Caching and Database System

# Caching and Database System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/__init__.py](crawl4ai/__init__.py)
- [crawl4ai/async_configs.py](crawl4ai/async_configs.py)
- [crawl4ai/async_crawler_strategy.py](crawl4ai/async_crawler_strategy.py)
- [crawl4ai/async_database.py](crawl4ai/async_database.py)
- [crawl4ai/async_webcrawler.py](crawl4ai/async_webcrawler.py)
- [crawl4ai/browser_manager.py](crawl4ai/browser_manager.py)
- [crawl4ai/cache_context.py](crawl4ai/cache_context.py)
- [crawl4ai/cache_validator.py](crawl4ai/cache_validator.py)
- [crawl4ai/content_scraping_strategy.py](crawl4ai/content_scraping_strategy.py)
- [crawl4ai/models.py](crawl4ai/models.py)
- [docs/examples/docker_example.py](docs/examples/docker_example.py)
- [tests/browser/test_page_reuse_race_condition.py](tests/browser/test_page_reuse_race_condition.py)
- [tests/cache_validation/__init__.py](tests/cache_validation/__init__.py)
- [tests/cache_validation/conftest.py](tests/cache_validation/conftest.py)
- [tests/cache_validation/test_end_to_end.py](tests/cache_validation/test_end_to_end.py)
- [tests/cache_validation/test_head_fingerprint.py](tests/cache_validation/test_head_fingerprint.py)
- [tests/cache_validation/test_real_domains.py](tests/cache_validation/test_real_domains.py)
- [tests/docker_example.py](tests/docker_example.py)
- [tests/test_docker.py](tests/test_docker.py)
- [tests/test_main.py](tests/test_main.py)

</details>



This document describes Crawl4AI's caching and database architecture, including cache modes, `AsyncDatabaseManager`, smart validation, and the hybrid storage model.

---

## Overview

Crawl4AI implements a **hybrid caching system** that combines SQLite metadata storage with filesystem-based content storage. This design prevents database bloat by storing small metadata in SQLite while large HTML/markdown content lives in separate files, deduplicated by content hashes. The system supports smart validation using HTML head fingerprints and cache status tracking to avoid redundant browser launches.

**Key Features:**
- **Connection Pooling**: Managed by `AsyncDatabaseManager` with Write-Ahead Logging (WAL) for concurrent access. [crawl4ai/async_database.py:25-33]()
- **Content Deduplication**: Uses content hashing to generate unique identifiers for large content. [crawl4ai/async_database.py:13-14]()
- **Smart Validation**: `CacheValidator` performs checks to determine if cached content is stale. [crawl4ai/cache_validator.py:1-20]()
- **Flexible Cache Modes**: Configurable via `CacheMode` enum (ENABLED, BYPASS, READ_ONLY, WRITE_ONLY). [crawl4ai/cache_context.py:29-30]()

Sources: [crawl4ai/async_database.py:25-33](), [crawl4ai/async_webcrawler.py:57-110](), [crawl4ai/async_configs.py:29-30]()

---

## System Architecture

The following diagram illustrates the relationship between the crawler, the database manager, and the storage layers.

### Cache & Storage Architecture
```mermaid
graph TB
    subgraph "Crawl Execution"
        WebCrawler["AsyncWebCrawler.arun()"]
        RunConfig["CrawlerRunConfig<br/>(cache_mode)"]
    end

    subgraph "Logic Layer"
        CacheContext["CacheContext<br/>(should_read/should_write)"]
        CacheValidator["CacheValidator<br/>(Fingerprint Validation)"]
    end
    
    subgraph "Data Management"
        AsyncDB["AsyncDatabaseManager<br/>(Connection Pool)"]
        VersionMgr["VersionManager<br/>(Schema Migrations)"]
    end
    
    subgraph "Storage Layer"
        SQLite["SQLite DB<br/>crawl4ai.db"]
        FileStore["Filesystem Cache<br/>~/.crawl4ai/cache/"]
    end

    WebCrawler --> RunConfig
    WebCrawler --> CacheContext
    CacheContext -->|If ENABLED| AsyncDB
    
    AsyncDB --> VersionMgr
    AsyncDB --> SQLite
    AsyncDB --> FileStore
    
    WebCrawler -->|Smart Validation| CacheValidator
    CacheValidator -->|Fingerprint| TargetSite["Target Website"]
```

**Key Components:**
- `AsyncWebCrawler`: Orchestrates the flow, checking cache before initiating a crawl strategy. [crawl4ai/async_webcrawler.py:114-173]()
- `AsyncDatabaseManager`: Handles connection pooling and low-level SQL operations. [crawl4ai/async_database.py:24-100]()
- `CacheValidator`: Performs lightweight validation checks using `compute_head_fingerprint`. [crawl4ai/cache_validator.py:1-20](), [crawl4ai/utils.py:52-53]()

Sources: [crawl4ai/async_webcrawler.py:114-173](), [crawl4ai/async_database.py:24-100](), [crawl4ai/utils.py:52-53]()

---

## Database System

### AsyncDatabaseManager

The `AsyncDatabaseManager` class provides an asynchronous interface to SQLite using `aiosqlite`. It implements a connection pool to handle concurrent tasks in `arun_many`.

```mermaid
graph LR
    subgraph "Pool Management"
        Init["AsyncDatabaseManager.initialize()"]
        GetConn["AsyncDatabaseManager.get_connection()"]
        Cleanup["AsyncDatabaseManager.cleanup()"]
    end
    
    subgraph "State"
        ConnPool["connection_pool<br/>Dict[task_id, Connection]"]
        Semaphore["connection_semaphore<br/>(pool_size=10)"]
    end
    
    subgraph "Data Access"
        ACache["AsyncDatabaseManager.acache_url()"]
        AGet["AsyncDatabaseManager.aget_cached_url()"]
        AMeta["AsyncDatabaseManager.aget_cache_metadata()"]
    end
    
    Init --> ConnPool
    GetConn --> Semaphore
    Semaphore --> ConnPool
    ACache --> GetConn
    AGet --> GetConn
```

**Configuration Details:**
- **Pool Size**: Default is 10 connections. [crawl4ai/async_database.py:25-28]()
- **WAL Mode**: Enabled via `PRAGMA journal_mode = WAL` for better concurrency. [crawl4ai/async_database.py:134-135]()
- **Initialization**: Automatically creates the `crawled_data` table and handles schema updates via `VersionManager`. [crawl4ai/async_database.py:42-80]()

Sources: [crawl4ai/async_database.py:24-163]()

### Database Schema

Crawl4AI maintains primary storage in `crawl4ai.db`. The table `crawled_data` stores the following fields: [crawl4ai/async_database.py:138-156]()

| Field | Description |
| :--- | :--- |
| `url` | Primary key for the crawl record. |
| `html` | Raw HTML content or content hash pointer. |
| `markdown` | Generated markdown result. |
| `extracted_content` | Results from extraction strategies (JSON string). |
| `success` | Boolean flag for crawl status. |
| `media` | JSON storage for images, videos, and audio. |
| `links` | JSON storage for internal and external links. |
| `metadata` | Page metadata (OG tags, etc.). |
| `screenshot` | Base64 encoded screenshot data. |
| `response_headers` | HTTP headers from the crawl. |
| `downloaded_files` | List of paths to files downloaded during session. |

Sources: [crawl4ai/async_database.py:138-162]()

---

## Cache Storage Strategy

### Hybrid Storage Model

Crawl4AI uses a hybrid approach to prevent the SQLite database file from growing excessively large. Metadata and small strings are stored in the DB, while larger content is offloaded to the filesystem. [crawl4ai/async_database.py:26-27]()

**Filesystem Structure:**
- `~/.crawl4ai/cache/`: Base directory for filesystem cache. [crawl4ai/async_webcrawler.py:159-162]()
- Content is organized into subdirectories based on type (html, markdown, etc.) and managed by `ensure_content_dirs`. [crawl4ai/async_database.py:27]()

Sources: [crawl4ai/async_database.py:26-27](), [crawl4ai/async_webcrawler.py:159-162]()

### Content Hashing and Deduplication
The system uses `generate_content_hash` to ensure that identical content across different URLs is deduplicated at the storage level. [crawl4ai/async_database.py:13-14]()

---

## Cache Modes

The `CacheMode` enum (defined in `cache_context.py`) controls the behavior of `AsyncWebCrawler.arun()`. [crawl4ai/async_configs.py:29-30]()

| Mode | Read Behavior | Write Behavior | Description |
| :--- | :--- | :--- | :--- |
| `ENABLED` | Check cache first | Update cache after crawl | Standard caching behavior. |
| `BYPASS` | Ignore cache | Do not update cache | Forces fresh fetch. |
| `READ_ONLY` | Check cache first | Do not update cache | Use existing data; never write new data. |
| `WRITE_ONLY` | Ignore cache | Update cache after crawl | Always fetch fresh, but save for future use. |

Sources: [crawl4ai/async_webcrawler.py:32](), [crawl4ai/async_configs.py:29-30]()

---

## Smart Cache Validation

Smart validation allows the crawler to determine if a page has changed using a lightweight check before committing to a full browser-based crawl.

### Validation Logic Flow
The `CacheValidator` (referenced in `async_webcrawler.py`) performs the following: [crawl4ai/async_webcrawler.py:53-54]()

1.  **Fingerprint Comparison**: The crawler computes a `head_fingerprint` (hash of the HTML `<head>` section) using `compute_head_fingerprint`. [crawl4ai/utils.py:52-53]()
2.  **Result Interpretation**:
    - If the fingerprint matches the cached version, the record is considered a `hit_validated`. [crawl4ai/models.py:160]()
    - If the fingerprint differs, the crawler proceeds to a full crawl.

### Cache Status in Results
The `CrawlResult` object includes metadata to inform the user of the outcome: [crawl4ai/models.py:157-160]()
- `head_fingerprint`: The hash used for validation.
- `cached_at`: Timestamp (float) of when the result was first stored.
- `cache_status`: Can be `"hit"`, `"hit_validated"`, `"hit_fallback"`, or `"miss"`.

Sources: [crawl4ai/async_webcrawler.py:53-54](), [crawl4ai/models.py:157-160](), [crawl4ai/utils.py:52-53]()

---

## Cache Operations

### Writing and Reading
The `AsyncDatabaseManager` provides the core logic for persisting results and retrieving them. It handles the mapping between the database entries and the physical files stored on disk. 

- `aget_cached_url`: Retrieves a full `CrawlResult` from the database. [crawl4ai/async_database.py:9]()
- `acache_url`: Serializes a `CrawlResult` and stores it in the hybrid storage system. [crawl4ai/async_database.py:9]()

Sources: [crawl4ai/async_database.py:9](), [crawl4ai/async_database.py:24-40]()

---

# Page: Browser Management

# Browser Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/__init__.py](crawl4ai/__init__.py)
- [crawl4ai/async_configs.py](crawl4ai/async_configs.py)
- [crawl4ai/async_crawler_strategy.py](crawl4ai/async_crawler_strategy.py)
- [crawl4ai/async_database.py](crawl4ai/async_database.py)
- [crawl4ai/async_webcrawler.py](crawl4ai/async_webcrawler.py)
- [crawl4ai/browser_manager.py](crawl4ai/browser_manager.py)
- [crawl4ai/browser_profiler.py](crawl4ai/browser_profiler.py)
- [crawl4ai/content_scraping_strategy.py](crawl4ai/content_scraping_strategy.py)
- [crawl4ai/models.py](crawl4ai/models.py)
- [docs/examples/crypto_analysis_example.py](docs/examples/crypto_analysis_example.py)
- [docs/examples/docker/demo_docker_api.py](docs/examples/docker/demo_docker_api.py)
- [docs/examples/hello_world.py](docs/examples/hello_world.py)
- [docs/examples/session_id_example.py](docs/examples/session_id_example.py)
- [tests/browser/test_page_reuse_race_condition.py](tests/browser/test_page_reuse_race_condition.py)
- [tests/browser/test_profiles.py](tests/browser/test_profiles.py)
- [tests/profiler/test_keyboard_handle.py](tests/profiler/test_keyboard_handle.py)

</details>



This page covers the browser lifecycle management system in Crawl4AI, including the `BrowserManager` class, browser launch strategies, context pooling, and page management. 

**Scope**: This page focuses on the core browser management infrastructure. For details on specific features:
- Browser pool architecture (permanent/hot/cold tiers) → See [Browser Pool and Lifecycle](#3.1)
- Browser profiles and identity-based crawling → See [Browser Profiles and Identity](#3.2)
- CDP connections and browser modes → See [Browser Modes and CDP](#3.3)
- Session persistence with `session_id` → See [Session Management](#3.4)

---

## Overview

Crawl4AI's browser management layer provides a robust abstraction over Playwright for browser automation. The system supports multiple launch modes, context reuse strategies, and thread-safe page management. The architecture separates browser lifecycle control (`ManagedBrowser`) from resource management (`BrowserManager`), enabling flexible deployment patterns from local development to Docker production.

**Key Components**:
- **`BrowserManager`**: Main orchestrator for browser contexts and pages. [crawl4ai/browser_manager.py:562-562]()
- **`ManagedBrowser`**: Subprocess-based browser launcher with CDP support. [crawl4ai/browser_manager.py:44-67]()
- **`AsyncPlaywrightCrawlerStrategy`**: Integrates the `BrowserManager` into the crawling workflow. [crawl4ai/async_crawler_strategy.py:114-119]()
- **Context Pool**: Config-based context reuse to minimize browser overhead. [crawl4ai/browser_manager.py:614-616]()
- **Session Pool**: Persistent pages identified by `session_id`. [crawl4ai/browser_manager.py:617-617]()

Sources: [crawl4ai/browser_manager.py:44-67](), [crawl4ai/browser_manager.py:562-617](), [crawl4ai/async_crawler_strategy.py:114-119]()

---

## Browser Lifecycle

The browser lifecycle in Crawl4AI follows a multi-stage initialization pattern optimized for both single-use and persistent crawling scenarios.

### Browser Lifecycle and Entity Association

Title: Browser Lifecycle and Entity Association
```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["Start Crawler"]
        GetPage["Request Page"]
        PerformCrawl["Execute Crawl"]
        Cleanup["Cleanup Resources"]
    end

    subgraph "Code Entity Space"
        Start --> BM_Start["BrowserManager.start()"]
        BM_Start --> PW_Start["playwright.async_api.async_playwright()"]
        
        GetPage --> BM_GetPage["BrowserManager.get_page(config)"]
        BM_GetPage --> Hash["_config_hash(BrowserConfig, CrawlerRunConfig)"]
        Hash --> ContextPool["_contexts: Dict[str, BrowserContext]"]
        
        ContextPool --> SessionCheck["Check session_id"]
        SessionCheck --> SessionPool["_sessions: Dict[str, Page]"]
        
        PerformCrawl --> Strategy_Crawl["AsyncPlaywrightCrawlerStrategy.crawl()"]
        
        Cleanup --> BM_Close["BrowserManager.close()"]
        BM_Close --> SessionKill["kill_session(session_id)"]
    end

    style PW_Start stroke-dasharray: 5 5
```

**Lifecycle Phases**:

1. **Browser Launch**: 
   - Playwright instance started via `async_playwright().start()`. [crawl4ai/browser_manager.py:676-681]()
   - Browser launched with `chromium.launch()` or connected via `connect_over_cdp()`. [crawl4ai/browser_manager.py:688-705]()
   - Default context created automatically. [crawl4ai/browser_manager.py:707-712]()

2. **Context Management**:
   - Contexts cached by `_config_hash()` combining browser and crawler configs. [crawl4ai/browser_manager.py:672-674]()
   - Thread-safe access via `_contexts_lock`. [crawl4ai/browser_manager.py:626-626]()

3. **Page Allocation**:
   - Session pool checked first for `session_id` to page mapping. [crawl4ai/browser_manager.py:925-929]()
   - New pages created from context pool via `context.new_page()`. [crawl4ai/browser_manager.py:943-944]()

4. **Cleanup**:
   - Pages closed if not in session pool. [crawl4ai/browser_manager.py:1058-1065]()
   - Browser terminated on `close()`. [crawl4ai/browser_manager.py:1085-1091]()

Sources: [crawl4ai/browser_manager.py:626-712](), [crawl4ai/browser_manager.py:922-1091]()

---

## BrowserManager Class

The `BrowserManager` class is the central orchestrator for all browser operations in Crawl4AI. It manages the Playwright instance, browser contexts, and page lifecycle.

### Architecture

Title: BrowserManager Class Relationships
```mermaid
classDiagram
    class BrowserManager {
        +BrowserConfig browser_config
        +Browser browser
        +BrowserContext default_context
        +ManagedBrowser managed_browser
        +Dict _contexts
        +Dict _sessions
        +start() Browser
        +get_page(CrawlerRunConfig) Page
        +kill_session(str) bool
        +close()
    }
    
    class ManagedBrowser {
        +BrowserConfig browser_config
        +subprocess.Popen browser_process
        +start() str
        +cleanup()
        +build_browser_flags(BrowserConfig) List
    }
    
    class BrowserConfig {
        +str browser_type
        +bool headless
        +str browser_mode
        +str cdp_url
    }
    
    BrowserManager --> ManagedBrowser : "manages"
    BrowserManager --> BrowserConfig : "initialized with"
    ManagedBrowser --> BrowserConfig : "uses for flags"
```

### Key Methods

| Method | Purpose | Returns | Thread-Safe |
|--------|---------|---------|-------------|
| `start()` | Launch browser or connect to CDP. [crawl4ai/browser_manager.py:676-712]() | `Browser` | Yes |
| `get_page(config)` | Get or create page for config. [crawl4ai/browser_manager.py:922-1003]() | `(Page, BrowserContext)` | Yes |
| `kill_session(session_id)` | Close session and remove from pool. [crawl4ai/browser_manager.py:1005-1046]() | `bool` | Yes |
| `close()` | Cleanup all resources. [crawl4ai/browser_manager.py:1047-1091]() | `None` | Yes |

**Context Hashing Strategy**:
Crawl4AI ensures contexts are reused for identical configurations by generating an MD5 hash of the combined `BrowserConfig` and `CrawlerRunConfig`. [crawl4ai/browser_manager.py:672-674]()

Sources: [crawl4ai/browser_manager.py:672-1091]()

---

## Browser Launch Strategies

Crawl4AI supports multiple distinct browser launch modes, controlled by `BrowserConfig.browser_mode`.

### 1. Direct Playwright Launch (`"dedicated"`)
The default mode where Playwright launches a fresh browser instance directly. [crawl4ai/browser_manager.py:688-691]()

### 2. CDP Connection (`"custom"`)
Connects to an existing browser via Chrome DevTools Protocol using `cdp_url`. [crawl4ai/browser_manager.py:693-697]()

### 3. ManagedBrowser (`"builtin"`)
Uses the `ManagedBrowser` class to spawn a Chromium subprocess with specific flags for performance and memory saving. [crawl4ai/browser_manager.py:44-67]()

**Key Flags**:
- **Memory Saving**: Aggressive cache discard and limited JS memory. [crawl4ai/browser_manager.py:101-105]()
- **Light Mode**: Disables background networking, sync, and extensions via `BROWSER_DISABLE_OPTIONS`. [crawl4ai/browser_manager.py:21-41](), [crawl4ai/browser_manager.py:106-107]()
- **Stealth**: Maintains WebGL/GPU support to avoid detection while masking automation. [crawl4ai/browser_manager.py:93-100]()

### 4. Browser Adapters
Crawl4AI uses `BrowserAdapter` to abstract the underlying driver. The `PlaywrightAdapter` is standard, while the `UndetectedAdapter` (leveraging `patchright`) is used for advanced anti-detection. [crawl4ai/browser_adapter.py:101-105](), [crawl4ai/async_crawler_strategy.py:94-95]()

Sources: [crawl4ai/browser_manager.py:44-116](), [crawl4ai/browser_manager.py:21-41](), [crawl4ai/browser_adapter.py:101-105](), [crawl4ai/async_crawler_strategy.py:94-95]()

---

## Context and Page Management

Crawl4AI implements a two-tier caching system: **context pooling** and **session pooling**.

### Context Pooling
Contexts are reused based on a hash of their configuration. [crawl4ai/browser_manager.py:672-674]() This includes settings like `viewport`, `user_agent`, `proxy_config`, and `headers`. [crawl4ai/browser_manager.py:730-800]()

### Session Pooling
When a `session_id` is provided in `CrawlerRunConfig`, the resulting `Page` is stored in the `_sessions` dictionary. [crawl4ai/browser_manager.py:946-947]() Subsequent calls with the same `session_id` return the exact same page, preserving cookies and local storage. [crawl4ai/browser_manager.py:925-929]()

**Thread Safety**:
- `_contexts_lock`: Protects the context pool. [crawl4ai/browser_manager.py:626-626]()
- `_page_lock`: Serializes page operations and creation within a context. [crawl4ai/browser_manager.py:627-627]()

Sources: [crawl4ai/browser_manager.py:626-947]()

---

## Configuration System

### BrowserConfig
Focuses on **how** the browser is launched. [crawl4ai/async_configs.py:127-128]()
- `headless`: Toggle visible UI. [crawl4ai/browser_manager.py:164-164]()
- `use_persistent_context`: Keep cookies/sessions across runs. [crawl4ai/browser_manager.py:138-138]()
- `enable_stealth`: Enable anti-bot features. [crawl4ai/browser_manager.py:95-95]()

### CrawlerRunConfig
Focuses on **how** the crawl operates. [crawl4ai/async_configs.py:127-128]()
- `session_id`: Identify a persistent session. [crawl4ai/models.py:147-147]()
- `cache_mode`: Control interaction with the database cache. [crawl4ai/async_configs.py:29-29]()

Sources: [crawl4ai/async_configs.py:29-128](), [crawl4ai/browser_manager.py:95-164](), [crawl4ai/models.py:147-147]()

---

## Browser Profiles and Identity

Crawl4AI provides a `BrowserProfiler` class to manage browser profiles for identity-based crawling. [crawl4ai/__init__.py:56-56]()

- **Profile Management**: `BrowserProfiler` allows creating, listing, and shrinking profiles. [crawl4ai/browser_profiler.py:134-145]()
- **Persistence**: Profiles are stored in `~/.crawl4ai/profiles/` and used via `user_data_dir` in `BrowserConfig`. [crawl4ai/browser_profiler.py:167-168](), [crawl4ai/browser_manager.py:163-163]()
- **Optimization**: `shrink_profile` can remove caches and history while preserving authentication data (cookies, localStorage). [crawl4ai/browser_profiler.py:83-98]()

Sources: [crawl4ai/__init__.py:56-56](), [crawl4ai/browser_profiler.py:83-168](), [crawl4ai/browser_manager.py:163-163]()

---

This page provides a high-level overview. For detailed technical implementation, see the child pages:
- [Browser Pool and Lifecycle](#3.1)
- [Browser Profiles and Identity](#3.2)
- [Browser Modes and CDP](#3.3)
- [Session Management](#3.4)

---

# Page: Browser Pool and Lifecycle

# Browser Pool and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/docker/crawler_pool.py](deploy/docker/crawler_pool.py)
- [deploy/docker/monitor.py](deploy/docker/monitor.py)
- [deploy/docker/monitor_routes.py](deploy/docker/monitor_routes.py)
- [deploy/docker/static/monitor/index.html](deploy/docker/static/monitor/index.html)
- [deploy/docker/static/playground/index.html](deploy/docker/static/playground/index.html)
- [deploy/docker/test-websocket.py](deploy/docker/test-websocket.py)
- [deploy/docker/tests/test_security_2026_04.py](deploy/docker/tests/test_security_2026_04.py)
- [docs/md_v2/assets/page_actions.css](docs/md_v2/assets/page_actions.css)
- [docs/md_v2/assets/page_actions.js](docs/md_v2/assets/page_actions.js)
- [docs/md_v2/branding/index.md](docs/md_v2/branding/index.md)
- [docs/md_v2/core/self-hosting.md](docs/md_v2/core/self-hosting.md)
- [mkdocs.yml](mkdocs.yml)
- [tests/docker/test_server_requests.py](tests/docker/test_server_requests.py)

</details>



## Overview

This document describes the **browser pool system** and **lifecycle management** in Crawl4AI. While the Python SDK provides granular control over individual browser instances via `AsyncWebCrawler`, the system architecture includes a sophisticated 3-tier pooling mechanism—implemented in the Docker deployment—to minimize startup latency and optimize resource consumption.

**Scope**: This page covers the internal mechanics of browser management, the lifecycle hooks in `AsyncPlaywrightCrawlerStrategy`, and the 3-tier pooling logic used for resource optimization in high-concurrency environments.

---

## Three-Tier Architecture

The browser pool organizes instances into three tiers based on usage patterns and configuration signatures. This logic ensures that frequently used configurations remain "hot" and ready, while rare configurations are eventually purged to save memory.

### Pool Tier Mapping

The following diagram associates the logical "Natural Language" tiers with the specific code entities and data structures in the Docker environment that implement them.

```mermaid
graph TB
    subgraph "Natural Language Space"
        T1["Tier 1: Permanent Instance"]
        T2["Tier 2: Hot Pool"]
        T3["Tier 3: Cold Pool"]
        Cleanup["Adaptive Janitor"]
    end

    subgraph "Code Entity Space [deploy/docker/]"
        BC["BrowserConfig<br/>crawl4ai:338"]
        
        subgraph "Pool State [crawler_pool.py]"
            PERM["PERMANENT<br/>(Always-ready Crawler)"]
            HOT["HOT_POOL<br/>(Dict of frequent configs)"]
            COLD["COLD_POOL<br/>(Dict of rare configs)"]
            LAST["LAST_USED<br/>(Timestamp tracking)"]
            USG["USAGE_COUNT<br/>(Promotion counter)"]
        end

        subgraph "Logic Functions"
            SIG["_sig(cfg)<br/>SHA1 config signature"]
            GC["get_crawler(cfg)<br/>Tier selection logic"]
            JAN["janitor()<br/>Memory-aware cleanup"]
        end
    end

    T1 --> PERM
    T2 --> HOT
    T3 --> COLD
    Cleanup --> JAN
    
    BC --> SIG
    SIG --> GC
    GC --> PERM
    GC --> HOT
    GC --> COLD
    USG -.->|"Count >= 3"| HOT
    LAST -.->|"TTL expiry"| JAN
```

**Sources**: [deploy/docker/crawler_pool.py:12-18](), [deploy/docker/crawler_pool.py:46-49](), [deploy/docker/crawler_pool.py:55-119]()

---

## Lifecycle Management Flow

The lifecycle of a browser instance is managed through `AsyncWebCrawler` and its underlying `AsyncPlaywrightCrawlerStrategy`. The strategy handles the actual process management and hook execution.

### Browser Startup and Hook Execution
When `crawler.start()` is called, the system follows a strict initialization sequence, including the execution of lifecycle hooks.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant AWC as "AsyncWebCrawler"
    participant APCS as "AsyncPlaywrightCrawlerStrategy"
    participant BM as "BrowserManager"
    participant P as "Playwright/Browser"

    User->>AWC: start()
    AWC->>APCS: start()
    APCS->>BM: start()
    BM->>P: Launch Browser Process
    BM-->>APCS: Browser Instance
    APCS->>APCS: execute_hook("on_browser_created")
    APCS-->>AWC: Ready
    AWC-->>User: Crawler Instance
```

**Sources**: [deploy/docker/crawler_pool.py:113-114](), [deploy/docker/crawler_pool.py:132-143]()

---

## Pool Selection Logic

When a request arrives, the system generates a signature from the `BrowserConfig`. This signature determines which pool tier is searched.

1.  **Signature Generation**: Uses a SHA1 hash of the serialized configuration [deploy/docker/crawler_pool.py:46-49]().
2.  **Tier 1 (Permanent)**: If the config matches the default system config, the `PERMANENT` instance is used [deploy/docker/crawler_pool.py:60-67]().
3.  **Tier 2 (Hot)**: If a matching signature is found in `HOT_POOL`, it is returned immediately [deploy/docker/crawler_pool.py:70-78]().
4.  **Tier 3 (Cold)**: If found in `COLD_POOL`, its `USAGE_COUNT` is incremented. If count $\ge 3$, it is promoted to `HOT_POOL` [deploy/docker/crawler_pool.py:81-103]().
5.  **New Instance**: If no match exists, a new `AsyncWebCrawler` is created, provided memory usage is below the threshold (default 95%) [deploy/docker/crawler_pool.py:106-119]().

---

## Monitoring and Real-time Stats

The system tracks the state of all pooled browsers via a `MonitorStats` class, which persists data to Redis and feeds the real-time dashboard.

| Metric | Code Entity / Source | Purpose |
| :--- | :--- | :--- |
| **Active Requests** | `self.active_requests` | Tracks current browser load [deploy/docker/monitor.py:24]() |
| **Pool Hits** | `pool_hit: bool` | Calculates reuse rate for efficiency [deploy/docker/monitor.py:68]() |
| **Memory Delta** | `mem_delta` | Monitors per-request memory growth [deploy/docker/monitor.py:77]() |
| **Janitor Events** | `janitor_events` | Logs browser closures and promotions [deploy/docker/monitor.py:115-122]() |

**Sources**: [deploy/docker/monitor.py:16-40](), [deploy/docker/monitor_routes.py:59-85]()

---

## Adaptive Janitor (Cleanup)

In high-load environments, a background "janitor" process monitors system health and cleans up idle resources based on memory pressure.

### Dynamic TTL Logic
The janitor adjusts cleanup intervals and TTLs (Time-To-Live) dynamically based on the container's memory percentage.

| Memory Usage | Check Interval | Cold Pool TTL | Hot Pool TTL |
| :--- | :--- | :--- | :--- |
| **> 80%** | 10 seconds | 30 seconds | 120 seconds |
| **> 60%** | 30 seconds | 60 seconds | 300 seconds |
| **Normal** | 60 seconds | `BASE_IDLE_TTL` | `BASE_IDLE_TTL * 2` |

**Sources**: [deploy/docker/crawler_pool.py:159-172]()

### Cleanup Execution
The janitor iterates through pools and closes idle browsers (where `active_requests == 0`).
*   **Cold Pool**: Browsers are closed if idle time exceeds `cold_ttl` [deploy/docker/crawler_pool.py:177-186]().
*   **Hot Pool**: Browsers are closed if idle time exceeds `hot_ttl` [deploy/docker/crawler_pool.py:192-200]().
*   **Force Cleanup**: Administrators can trigger an immediate purge of the cold pool via `/monitor/actions/cleanup` [deploy/docker/monitor_routes.py:158-185]().

**Sources**: [deploy/docker/crawler_pool.py:175-200](), [deploy/docker/monitor_routes.py:158-185]()

---

# Page: Browser Profiles and Identity

# Browser Profiles and Identity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/browser_profiler.py](crawl4ai/browser_profiler.py)
- [docs/examples/c4a_script/tutorial/README.md](docs/examples/c4a_script/tutorial/README.md)
- [docs/examples/c4a_script/tutorial/server.py](docs/examples/c4a_script/tutorial/server.py)
- [docs/examples/crypto_analysis_example.py](docs/examples/crypto_analysis_example.py)
- [docs/examples/docker/demo_docker_api.py](docs/examples/docker/demo_docker_api.py)
- [docs/examples/hello_world.py](docs/examples/hello_world.py)
- [docs/examples/session_id_example.py](docs/examples/session_id_example.py)
- [docs/md_v2/advanced/identity-based-crawling.md](docs/md_v2/advanced/identity-based-crawling.md)
- [docs/md_v2/apps/c4a-script/README.md](docs/md_v2/apps/c4a-script/README.md)
- [docs/md_v2/apps/c4a-script/server.py](docs/md_v2/apps/c4a-script/server.py)
- [docs/md_v2/core/c4a-script.md](docs/md_v2/core/c4a-script.md)
- [tests/async_assistant/test_extract_pipeline.py](tests/async_assistant/test_extract_pipeline.py)
- [tests/async_assistant/test_extract_pipeline_v2.py](tests/async_assistant/test_extract_pipeline_v2.py)
- [tests/browser/test_profiles.py](tests/browser/test_profiles.py)
- [tests/profiler/test_keyboard_handle.py](tests/profiler/test_keyboard_handle.py)

</details>



This document covers browser profile management and identity-based crawling in Crawl4AI. Browser profiles enable authenticated crawling by persisting cookies, `localStorage`, and other browser state across multiple crawl sessions. This is essential for crawling pages that require login or maintain user-specific content.

For information about browser lifecycle management and pooling, see [Browser Pool and Lifecycle](3.1). For session management within a single crawl run, see [Session Management](3.4).

---

## Overview

Browser profiles in Crawl4AI allow you to maintain a persistent browser identity across multiple crawl sessions. When you create a profile, you can interactively log in to websites, configure settings, and save cookies. This profile can then be reused in subsequent crawls, enabling you to access authenticated content without re-entering credentials.

**Key Use Cases:**
- **Authenticated Crawling**: Accessing dashboards or user-specific content that requires a session. [docs/md_v2/advanced/identity-based-crawling.md:121-125]()
- **Persistence**: Maintaining login state across multiple independent script executions. [tests/browser/test_profiles.py:84-151]()
- **Efficiency**: Reducing storage overhead via profile shrinking while keeping essential auth data. [crawl4ai/browser_profiler.py:29-35]()
- **Fingerprinting**: Retaining a consistent browser state to appear more human-like. [docs/md_v2/advanced/identity-based-crawling.md:16-18]()

---

## Profile Management Architecture

```mermaid
graph TB
    subgraph "Code Entity Space: Creation"
        CLI["crwl profiles command"]
        BP["crawl4ai.browser_profiler:BrowserProfiler"]
        MB["crawl4ai.browser_manager:ManagedBrowser"]
        Config["crawl4ai.async_configs:BrowserConfig"]
        
        CLI -->|calls| BP
        BP -->|instantiates| MB
        MB -->|uses| Config
    end
    
    subgraph "Natural Language Space: Storage"
        ProfileDir["~/.crawl4ai/profiles/{name}/"]
        DefaultDir["Default/ Subdirectory"]
        StateFile["storage_state.json (Playwright Format)"]
        
        MB -->|writes to| ProfileDir
        ProfileDir --> DefaultDir
        ProfileDir --> StateFile
    end
    
    subgraph "Code Entity Space: Execution"
        Crawler["crawl4ai.async_webcrawler:AsyncWebCrawler"]
        RunConfig["crawl4ai.async_configs:CrawlerRunConfig"]
        
        Crawler -->|arun()| RunConfig
        RunConfig -.->|references| ProfileDir
    end
```

**Diagram: Profile Lifecycle and Code Associations**

Sources: [crawl4ai/browser_profiler.py:134-174](), [docs/md_v2/advanced/identity-based-crawling.md:89-98](), [crawl4ai/browser_profiler.py:460-466]()

---

## BrowserProfiler Class

The `BrowserProfiler` class is the primary interface for managing identities. It handles the interactive creation of profiles, path resolution, and optimization. [crawl4ai/browser_profiler.py:134-145]()

### Class Structure

```mermaid
classDiagram
    class BrowserProfiler {
        +profiles_dir: str
        +builtin_browser_dir: str
        +logger: AsyncLoggerBase
        +create_profile(profile_name, browser_config) str
        +list_profiles() List[Dict]
        +get_profile_path(profile_name) str
        +delete_profile(profile_name_or_path) bool
        +shrink_profile(profile_path, level) Dict
    }
    
    class ShrinkLevel {
        <<enumeration>>
        NONE
        LIGHT
        MEDIUM
        AGGRESSIVE
        MINIMAL
    }
    
    class ManagedBrowser {
        +user_data_dir: str
        +headless: bool
        +start() str
        +cleanup() None
    }
    
    BrowserProfiler ..> ShrinkLevel : uses for optimization
    BrowserProfiler --> ManagedBrowser : launches for setup
```

**Diagram: BrowserProfiler and Related Entities**

Sources: [crawl4ai/browser_profiler.py:29-35](), [crawl4ai/browser_profiler.py:134-174](), [crawl4ai/browser_profiler.py:440-492]()

### Profile Shrinking Logic

Crawl4AI provides a `shrink_profile` utility to remove non-essential browser data (caches, history) while preserving authentication state. This is critical for keeping profile sizes manageable. [crawl4ai/browser_profiler.py:83-98]()

| Level | Description | Preserved Patterns |
|-------|-------------|-------------------|
| `LIGHT` | Removes caches only | Network, Cookies, Local Storage, Session Storage, IndexedDB, Preferences, History, etc. [crawl4ai/browser_profiler.py:44-49]() |
| `MEDIUM` | Caches + history/favicons | Network, Cookies, Local Storage, Session Storage, IndexedDB, Preferences, Login Data. [crawl4ai/browser_profiler.py:50-54]() |
| `AGGRESSIVE` | Auth only (Recommended) | Network, Cookies, Local Storage, IndexedDB, Preferences, `storage_state.json`. [crawl4ai/browser_profiler.py:55]() |
| `MINIMAL` | Bare minimum state | Network, Cookies, Local Storage, `storage_state.json`. [crawl4ai/browser_profiler.py:56]() |

Sources: [crawl4ai/browser_profiler.py:29-57](), [crawl4ai/browser_profiler.py:83-131]()

---

## Creating Profiles

### Programmatic Profile Creation

You can launch an interactive session to create a profile. This opens a browser window where you can manually log in. [crawl4ai/browser_profiler.py:440-445]()

```python
from crawl4ai import BrowserProfiler
import asyncio

async def setup_identity():
    profiler = BrowserProfiler()
    
    # Launches browser window for manual login
    # Default storage: ~/.crawl4ai/profiles/my-auth-profile
    profile_path = await profiler.create_profile(
        profile_name="my-auth-profile"
    )
    
    # The process waits until the user presses 'q' in the terminal
    return profile_path
```

Sources: [crawl4ai/browser_profiler.py:440-492](), [tests/browser/test_profiles.py:26-48]()

### Cross-Platform Keyboard Listening

The profile creation flow uses platform-specific listeners to detect the completion signal ('q' key):

1. **Windows**: Utilizes `msvcrt.kbhit()` and `msvcrt.getch()`. [crawl4ai/browser_profiler.py:196-224]()
2. **Unix/macOS**: Uses `termios` and `tty` to set the terminal to raw mode and `select.select` for non-blocking reads. [crawl4ai/browser_profiler.py:226-259]()
3. **Fallback**: Employs a standard `input()` in a separate thread if specific libraries are unavailable. [crawl4ai/browser_profiler.py:261-273]()

---

## Using Profiles with AsyncWebCrawler

Once a profile exists, reference its directory in the `BrowserConfig`. [docs/md_v2/advanced/identity-based-crawling.md:106-111]()

### Configuration for Authenticated Crawling

```python
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig

browser_config = BrowserConfig(
    user_data_dir="~/.crawl4ai/profiles/my-auth-profile",
    use_managed_browser=True, # Required for persistent profile usage
    headless=True             # Headless is fine once auth is captured
)

async with AsyncWebCrawler(config=browser_config) as crawler:
    result = await crawler.arun(
        url="https://example.com/private-dashboard",
        config=CrawlerRunConfig(cache_mode="bypass")
    )
```

Sources: [tests/browser/test_profiles.py:104-115](), [docs/md_v2/advanced/identity-based-crawling.md:126-153]()

---

## Technical Implementation Details

### Profile Detection Logic
The `BrowserProfiler.list_profiles()` method identifies valid profiles by scanning for specific indicators:
- **Chromium**: Looks for `Default/Preferences` or `Preferences` at the root. [crawl4ai/browser_profiler.py:515-530]()
- **Firefox**: Scans for `prefs.js`. [crawl4ai/browser_profiler.py:532-540]()

### Storage State Serialization
When a profile is saved during `create_profile`, Crawl4AI triggers Playwright's `storage_state()` to export all cookies and `localStorage` to `storage_state.json`. [crawl4ai/browser_profiler.py:460-466]() This file is essential for cross-machine profile portability as it is unencrypted. [crawl4ai/browser_profiler.py:40-41]()

### Data Persistence Verification
The persistence of identity is verified by setting items in `localStorage` in one session and retrieving them in a subsequent session using the same `user_data_dir`. [tests/browser/test_profiles.py:122-140]()

---

## CLI Profile Management

The `crwl profiles` command provides a guided, interactive setup for managing persistent browser profiles. [docs/md_v2/advanced/identity-based-crawling.md:85-91]()

| Option | Action |
|---------|--------|
| **Create new profile** | Opens Chromium to log in to sites; press `q` to save. [docs/md_v2/advanced/identity-based-crawling.md:94]() |
| **List profiles** | View all available profiles and their paths. [docs/md_v2/advanced/identity-based-crawling.md:98]() |
| **Delete profile** | Removes the profile directory from disk. [crawl4ai/browser_profiler.py:557-565]() |

Sources: [docs/md_v2/advanced/identity-based-crawling.md:85-117](), [crawl4ai/browser_profiler.py:134-145]()

---

# Page: Browser Modes and CDP

# Browser Modes and CDP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/__init__.py](crawl4ai/__init__.py)
- [crawl4ai/async_configs.py](crawl4ai/async_configs.py)
- [crawl4ai/async_crawler_strategy.py](crawl4ai/async_crawler_strategy.py)
- [crawl4ai/async_database.py](crawl4ai/async_database.py)
- [crawl4ai/async_webcrawler.py](crawl4ai/async_webcrawler.py)
- [crawl4ai/browser_manager.py](crawl4ai/browser_manager.py)
- [crawl4ai/content_scraping_strategy.py](crawl4ai/content_scraping_strategy.py)
- [crawl4ai/models.py](crawl4ai/models.py)
- [tests/browser/docker/test_docker_browser.py](tests/browser/docker/test_docker_browser.py)
- [tests/browser/test_builtin_browser.py](tests/browser/test_builtin_browser.py)
- [tests/browser/test_cdp_strategy.py](tests/browser/test_cdp_strategy.py)
- [tests/browser/test_page_reuse_race_condition.py](tests/browser/test_page_reuse_race_condition.py)
- [tests/browser/test_playwright_strategy.py](tests/browser/test_playwright_strategy.py)

</details>



This page documents the different browser execution modes in Crawl4AI and how the Chrome DevTools Protocol (CDP) enables remote browser control. It covers local browser process management, CDP connection patterns, and the `ManagedBrowser` implementation that handles different deployment scenarios.

---

## Overview of Browser Modes

Crawl4AI supports multiple browser execution modes to accommodate different use cases, from development to production deployment. The mode is primarily determined by the `browser_mode` parameter in `BrowserConfig`.

| Mode | Description | Use Case | Implementation Detail |
|------|-------------|----------|-----------------------|
| **`dedicated`** | New browser process per crawler instance. | Isolation, testing. | Default Playwright launch via `AsyncPlaywrightCrawlerStrategy`. |
| **`builtin`** | Uses a background browser process managed by Crawl4AI. | Development, long-running tasks. | Uses `ManagedBrowser` typically on port 9222. |
| **`custom`** | Connect to an existing external browser via CDP URL. | Remote control, debugging. | `connect_over_cdp` with `cdp_url` via `BrowserManager`. |
| **`docker`** | Browser running in a Docker container. | Production deployment. | Managed via `DockerUtils` and `DockerRegistry`. |

**Sources:** [crawl4ai/async_configs.py:187-200](), [crawl4ai/browser_manager.py:143-172](), [tests/browser/test_builtin_browser.py:52-68](), [tests/browser/test_cdp_strategy.py:27-31]()

---

## Browser Mode Architecture

The selection of the browser strategy happens within the `BrowserManager` during initialization based on the provided configuration. The `AsyncPlaywrightCrawlerStrategy` delegates browser lifecycle to this manager.

Title: Browser Mode Selection Logic
```mermaid
graph TB
    subgraph "BrowserConfig Input"
        BC["BrowserConfig"]
    end
    
    subgraph "Strategy Logic (BrowserManager.start)"
        BC --> ModeCheck{"browser_mode?"}
        
        ModeCheck -->|"dedicated"| Dedicated["Playwright Native Launch"]
        ModeCheck -->|"builtin"| Builtin["ManagedBrowser.start()"]
        ModeCheck -->|"custom"| Custom["Connect via cdp_url"]
        ModeCheck -->|"docker"| Docker["DockerUtils + ManagedBrowser"]
    end
    
    subgraph "Execution Flow"
        Dedicated --> PWLaunch["playwright.chromium.launch()"]
        Builtin --> MBStart["subprocess.Popen(chromium)"]
        Custom --> CDPConn["playwright.chromium.connect_over_cdp()"]
        Docker --> DockerUtils["docker_utils.create_container()"]
    end
    
    MBStart -->|"Returns ws://localhost:9222"| CDPConn
    PWLaunch --> Context["BrowserContext"]
    CDPConn --> Context
    DockerUtils -->|"CDP Handshake"| CDPConn
```

**Sources:** [crawl4ai/async_crawler_strategy.py:114-119](), [crawl4ai/browser_manager.py:174-180](), [tests/browser/test_builtin_browser.py:52-68](), [tests/browser/docker/test_docker_browser.py:91-111]()

---

## ManagedBrowser Class

The `ManagedBrowser` class in `crawl4ai/browser_manager.py` provides low-level control over browser processes. It is the engine behind the `builtin` mode and persistent profile management.

### Key Responsibilities
1.  **Process Management**: Spawns Chromium processes using `subprocess.Popen` with specific security and performance flags [crawl4ai/browser_manager.py:130-133]().
2.  **CDP Provisioning**: Configures `--remote-debugging-port` and manages the host/port settings [crawl4ai/browser_manager.py:167-168]().
3.  **Conflict Resolution**: Detects and kills existing processes on the target debugging port to prevent "Address already in use" errors.
4.  **Resource Optimization**: Implements memory-saving and "light mode" flags.

### Browser Flags and Optimization
`ManagedBrowser.build_browser_flags` generates CLI arguments based on `BrowserConfig`:

*   **Memory Saving**: Adds flags like `--aggressive-cache-discard` and limits JS heap size [crawl4ai/browser_manager.py:101-105]().
*   **Text Mode**: Disables images and fonts via `--blink-settings=imagesEnabled=false` [crawl4ai/browser_manager.py:108-116]().
*   **Stealth**: Keeps WebGL working (avoiding `--disable-gpu`) when stealth mode is active [crawl4ai/browser_manager.py:95-100]().

**Sources:** [crawl4ai/browser_manager.py:44-67](), [crawl4ai/browser_manager.py:70-125]()

---

## CDP Connection Flow

The Chrome DevTools Protocol (CDP) allows Crawl4AI to control browsers that are already running or are launched as separate processes. This is handled in `BrowserManager`.

Title: CDP Connection Sequence (Managed & Custom)
```mermaid
sequenceDiagram
    participant CS as "AsyncPlaywrightCrawlerStrategy"
    participant BM as "BrowserManager"
    participant MB as "ManagedBrowser"
    participant PW as "Playwright (CDP)"
    participant CH as "Chromium Process"

    CS->>BM: start()
    
    alt Mode is "builtin"
        BM->>MB: start()
        MB->>CH: subprocess.Popen(--remote-debugging-port=9222)
        CH-->>MB: Process Started
        MB-->>BM: cdp_url ("ws://localhost:9222")
    else Mode is "custom"
        BM-->>BM: Use config.cdp_url
    end

    BM->>PW: connect_over_cdp(cdp_url)
    PW->>CH: WebSocket Handshake
    CH-->>PW: Connection Established
    PW-->>BM: browser_instance
```

**Sources:** [crawl4ai/async_crawler_strategy.py:127-136](), [crawl4ai/browser_manager.py:174-185](), [tests/browser/test_cdp_strategy.py:23-37]()

---

## Docker Browser Mode

The `docker` mode utilizes `DockerUtils` to manage browser containers. This allows the Python application to manage the lifecycle of an isolated browser container.

### Docker Strategy Components
*   **`DockerConfig`**: Configuration for the container, including image name and port mapping [tests/browser/docker/test_docker_browser.py:20]().
*   **`DockerRegistry`**: Tracks running containers and their associated configuration hashes using a registry file (e.g., `test_registry.json`) to allow reuse of existing containers [tests/browser/docker/test_docker_browser.py:47-52]().
*   **`DockerUtils`**: Handles low-level Docker CLI commands like `create_container`, `exec_in_container`, `is_container_running`, and `remove_container` [tests/browser/docker/test_docker_browser.py:68-168]().

**Sources:** [tests/browser/docker/test_docker_browser.py:20-22](), [tests/browser/docker/test_docker_browser.py:107-117]()

---

## Port Conflict Resolution and Cleanup

One of the most robust features of `ManagedBrowser` and the browser strategy system is its ability to handle stale browser instances and port conflicts.

### Cleanup Logic
Before launching a new browser on a debugging port, Crawl4AI:
1.  **Port Detection**: Uses `docker_utils.is_port_in_use()` to check if the target port is available [tests/browser/docker/test_docker_browser.py:71-72]().
2.  **Process Termination**: If a port is occupied, it can kill the existing browser process using `kill_builtin_browser()` [tests/browser/test_builtin_browser.py:163-167]().
3.  **Status Verification**: Checks the status of the browser (running or not) via `get_builtin_browser_status()` [tests/browser/test_builtin_browser.py:152-156]().

**Sources:** [tests/browser/docker/test_docker_browser.py:70-76](), [tests/browser/test_builtin_browser.py:150-167]()

---

## Page and Context Management

The `BrowserManager` coordinates how pages are retrieved from the underlying browser instance. It supports session management where multiple pages can share the same context or reuse existing sessions.

Title: Page Retrieval Data Flow
```mermaid
graph LR
    subgraph "Input"
        CRC["CrawlerRunConfig"]
    end

    subgraph "BrowserManager.get_page"
        CRC --> SessionCheck{"session_id?"}
        SessionCheck -->|Existing| Reuse["Return Cached Page/Context"]
        SessionCheck -->|None| NewCtx["Create New Context"]
        
        NewCtx --> NewPage["context.new_page()"]
        Reuse --> NewPage
    end

    subgraph "Output"
        NewPage --> PageResult["(Page, BrowserContext)"]
    end
```

**Sources:** [crawl4ai/browser_manager.py:12-13](), [tests/browser/test_page_reuse_race_condition.py:101-123](), [tests/browser/test_cdp_strategy.py:174-190]()

---

## Configuration Examples

### Builtin Mode with Managed Browser
```python
browser_config = BrowserConfig(
    browser_mode="builtin",
    headless=True,
    debugging_port=9222
)
```
In this mode, Crawl4AI launches a managed browser process via `ManagedBrowser` [crawl4ai/browser_manager.py:162-172]().

### Custom CDP Connection
```python
browser_config = BrowserConfig(
    browser_mode="cdp", 
    cdp_url="ws://remote-host:9222"
)
```
This configuration bypasses local launch and connects directly to an existing browser instance [tests/browser/test_cdp_strategy.py:27-31]().

**Sources:** [crawl4ai/async_configs.py:187-200](), [tests/browser/test_builtin_browser.py:54-56]()

---

## Summary of Key Classes

| Class | Source File | Role |
|-------|-------------|------|
| `BrowserManager` | `crawl4ai/browser_manager.py` | Coordinates browser lifecycle, adapters, and CDP connections. |
| `ManagedBrowser` | `crawl4ai/browser_manager.py` | Manages the raw browser process and CLI flags. |
| `AsyncPlaywrightCrawlerStrategy` | `crawl4ai/async_crawler_strategy.py` | The main implementation of `AsyncCrawlerStrategy` using Playwright. |
| `BrowserConfig` | `crawl4ai/async_configs.py` | Configuration model for browser settings and modes. |
| `DockerUtils` | `tests/browser/docker/test_docker_browser.py` | (Internal/Test) Utility for container management. |

**Sources:** [crawl4ai/browser_manager.py:44](), [crawl4ai/async_crawler_strategy.py:46](), [crawl4ai/async_configs.py:187]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/__init__.py](crawl4ai/__init__.py)
- [crawl4ai/async_configs.py](crawl4ai/async_configs.py)
- [crawl4ai/async_crawler_strategy.py](crawl4ai/async_crawler_strategy.py)
- [crawl4ai/async_database.py](crawl4ai/async_database.py)
- [crawl4ai/async_webcrawler.py](crawl4ai/async_webcrawler.py)
- [crawl4ai/browser_manager.py](crawl4ai/browser_manager.py)
- [crawl4ai/browser_profiler.py](crawl4ai/browser_profiler.py)
- [crawl4ai/content_scraping_strategy.py](crawl4ai/content_scraping_strategy.py)
- [crawl4ai/models.py](crawl4ai/models.py)
- [docs/examples/crypto_analysis_example.py](docs/examples/crypto_analysis_example.py)
- [docs/examples/docker/demo_docker_api.py](docs/examples/docker/demo_docker_api.py)
- [docs/examples/hello_world.py](docs/examples/hello_world.py)
- [docs/examples/session_id_example.py](docs/examples/session_id_example.py)
- [tests/browser/test_page_reuse_race_condition.py](tests/browser/test_page_reuse_race_condition.py)
- [tests/browser/test_profiles.py](tests/browser/test_profiles.py)
- [tests/profiler/test_keyboard_handle.py](tests/profiler/test_keyboard_handle.py)

</details>



## Purpose and Scope

Session Management in Crawl4AI enables reusing the same browser page (tab) across multiple crawl operations, allowing for stateful interactions, multi-step workflows, and efficient resource utilization. This system is essential for scenarios requiring authentication, maintaining cookies/localStorage, or executing sequences of actions on the same page without repeated navigation overhead.

For browser-level configuration and lifecycle management, see [Browser Pool and Lifecycle](3.1). For persistent browser contexts and identity-based crawling, see [Browser Profiles and Identity](3.2).

**Sources**: [crawl4ai/browser_manager.py:44-67](), [crawl4ai/async_webcrawler.py:61-80]()

---

## Core Concepts

### Session Identity

A **session** in Crawl4AI represents a persistent browser page (Playwright `Page` object) stored in `BrowserManager.session_pool` that can be reused across multiple `arun()` calls. Each session is identified by a `session_id` string.

When the same `session_id` is used in subsequent crawls, `BrowserManager.get_page()` retrieves the existing `(Page, BrowserContext, config_hash)` tuple from `session_pool` instead of creating a new page, preserving all page state including:
- Cookies and authentication tokens
- localStorage and sessionStorage
- DOM state and JavaScript context
- Navigation history

**Sources**: [crawl4ai/browser_manager.py:259-490](), [crawl4ai/models.py:147-147](), [crawl4ai/async_configs.py:715-720]()

### Session vs. Context vs. Page

Understanding the hierarchy is crucial for resource management:

```mermaid
graph TD
    subgraph "BrowserManager_Internal_State"
        B["Browser_Instance"]
        BC["BrowserContext_Isolated_Scope"]
        P["Page_Active_Tab"]
        
        B --> BC
        BC --> P
    end
    
    subgraph "Code_Entity_Space"
        BC_ID["config_hash_MD5"]
        P_ID["session_id_String"]
    end
    
    BC -.-> BC_ID
    P -.-> P_ID
```

- **Browser**: Managed by `BrowserManager`, shared across all sessions.
- **BrowserContext**: Isolated environment for cookies/storage, created per unique configuration.
- **Page**: The actual tab/window, stored in `session_pool` [crawl4ai/browser_manager.py:259-490]().

Multiple sessions can share the same `BrowserContext` if they have identical configuration (same `config_hash`), but each session has its own `Page` object.

**Sources**: [crawl4ai/browser_manager.py:259-490]()

### Page Reuse vs. Fresh Navigation

Session behavior depends on the `js_only` parameter in `CrawlerRunConfig`:

| Mode | Behavior | Use Case |
|------|----------|----------|
| `js_only=False` (default) | Navigates to URL using `page.goto()` | Full page load with new content |
| `js_only=True` | Skips navigation, executes JS only | Execute scripts on already-loaded page (e.g., clicking "Next") |

The `js_only` mode is critical for multi-step workflows where navigation would discard the current page state or where the URL remains the same but the content updates dynamically.

**Sources**: [crawl4ai/async_configs.py:730-740](), [crawl4ai/async_crawler_strategy.py:715-740]()

---

## Session Lifecycle

### Diagram: Session Lookup and Creation Flow (Code Entity Mapping)

```mermaid
graph TB
    subgraph "User_Space"
        U1["AsyncWebCrawler.arun(url, config)"]
        U2["CrawlerRunConfig(session_id='user_session')"]
    end
    
    subgraph "AsyncWebCrawler_py"
        AWC["arun()"]
        Strategy["AsyncPlaywrightCrawlerStrategy.crawl()"]
    end
    
    subgraph "AsyncPlaywrightCrawlerStrategy_py"
        Crawl["crawl()"]
        CallBM["BrowserManager.get_page(config)"]
    end
    
    subgraph "BrowserManager_py"
        GetPage["get_page(crawlerRunConfig)"]
        PoolLookup{"session_id_in_self.session_pool?"}
        ConfigCheck{"config_hash_matches?"}
        GetExisting["Return_cached_tuple"]
        CreateNew["BrowserContext.new_page()"]
        StoreSession["session_pool[session_id]_=_tuple"]
    end
    
    subgraph "Data_Storage"
        Pool["session_pool_Dict_str_Tuple"]
    end
    
    U1 --> U2
    U2 --> AWC
    AWC --> Strategy
    Strategy --> Crawl
    Crawl --> CallBM
    CallBM --> GetPage
    GetPage --> PoolLookup
    PoolLookup -->|"Yes"| ConfigCheck
    PoolLookup -->|"No"| CreateNew
    ConfigCheck -->|"Match"| GetExisting
    ConfigCheck -->|"Mismatch"| CreateNew
    CreateNew --> StoreSession
    StoreSession --> Pool
    GetExisting --> Pool
```

**Sources**: [crawl4ai/browser_manager.py:259-490](), [crawl4ai/async_crawler_strategy.py:75-118]()

### Creation and Cleanup

Sessions are created implicitly on the first `arun()` call that includes a `session_id`.

**Automatic Cleanup**:
Sessions are automatically cleaned up when the `AsyncWebCrawler` instance is closed, typically via the `async with` context manager. Manual cleanup can be performed using `kill_session(session_id)`.

```python
async with AsyncWebCrawler() as crawler:
    # Session is created and used
    await crawler.arun(url, config=CrawlerRunConfig(session_id="my_session"))
    
    # Optional manual cleanup via strategy
    await crawler.crawler_strategy.kill_session("my_session")
# All sessions in session_pool are closed here
```

**Sources**: [crawl4ai/browser_manager.py:492-529](), [crawl4ai/async_crawler_strategy.py:147-163]()

---

## Configuration Parameters

### Primary Session Parameters in `CrawlerRunConfig`

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `session_id` | `str` | `None` | Identifier to reuse a specific browser tab/page. |
| `js_only` | `bool` | `False` | If True, skips `page.goto()` and only executes `js_code`. |
| `js_code` | `str/list` | `None` | JavaScript to execute on the page after waiting. |
| `js_code_before_wait` | `str/list` | `None` | JS to run *before* the `wait_for` condition. |
| `wait_for` | `str` | `None` | CSS selector (`css:`) or JS function (`js:`) to wait for. |

**Sources**: [crawl4ai/async_configs.py:715-760](), [crawl4ai/async_crawler_strategy.py:101-111]()

---

## Usage Patterns

### Pattern 1: Multi-Step Dynamic Workflows

Handle "Load More" buttons or dynamic pagination without reloading the page by using `js_only=True` and a consistent `session_id`:

```python
async with AsyncWebCrawler() as crawler:
    session_id = "dynamic_list"
    
    # Step 1: Initial load
    res1 = await crawler.arun(
        url="https://example.com", 
        config=CrawlerRunConfig(session_id=session_id)
    )
    
    # Step 2: Click "More" and wait for new content
    res2 = await crawler.arun(
        url="https://example.com",
        config=CrawlerRunConfig(
            session_id=session_id,
            js_code="document.querySelector('.load-more')?.click();",
            js_only=True,
            wait_for="css:.new-item"
        )
    )
```

**Sources**: [crawl4ai/async_crawler_strategy.py:715-750](), [crawl4ai/async_configs.py:730-750]()

### Pattern 2: Form Interaction and Submission

Execute complex JS to fill forms and navigate within the same session context:

```python
js_search = """
document.querySelector('#search-input').value = 'Crawl4AI';
document.querySelector('#search-button').click();
"""

config = CrawlerRunConfig(
    session_id="search_session",
    js_code=js_search,
    wait_for="css:.search-results"
)
```

**Sources**: [crawl4ai/async_crawler_strategy.py:164-180]()

---

## Implementation Architecture

### Diagram: Session Pool Data Structure

```mermaid
graph LR
    subgraph "BrowserManager_Entity"
        SP["session_pool_Dict"]
        CP["_contexts_Dict"]
    end

    subgraph "Session_Pool_Entries"
        S1["sid_1"]
        S2["sid_2"]
    end

    subgraph "Playwright_Objects"
        P1["Page_1"]
        P2["Page_2"]
        C1["BrowserContext_A"]
        C2["BrowserContext_B"]
    end

    SP --> S1
    SP --> S2
    S1 --> P1
    S1 --> C1
    S2 --> P2
    S2 --> C2
    CP --> C1
    CP --> C2
```

**Key Observation**: The `session_pool` maps a `session_id` to a specific `Page` and its parent `BrowserContext`. If the `CrawlerRunConfig` changes significantly (e.g., different proxy or user agent), the `config_hash` will change, triggering the `BrowserManager` to close the existing page and create a new one to maintain configuration integrity [crawl4ai/browser_manager.py:259-490]().

**Sources**: [crawl4ai/browser_manager.py:259-490]()

---

## Troubleshooting and Constraints

### Concurrency Warning
Sessions are **not thread-safe**. Do not use the same `session_id` in parallel `arun()` calls (e.g., within `asyncio.gather`). Each concurrent task must have its own unique `session_id` or no session ID at all.

### Configuration Mismatch
If you attempt to reuse a `session_id` with a `CrawlerRunConfig` that results in a different `config_hash` (e.g., changing `headers`), the `BrowserManager` will invalidate the existing session and create a new page to ensure the browser state matches the requested configuration [crawl4ai/browser_manager.py:259-490]().

### JavaScript Execution Order
The execution pipeline follows a strict sequence to ensure reliability:
1. Page navigation (`page.goto`) [crawl4ai/async_crawler_strategy.py:715-720]()
2. `js_code_before_wait` (Trigger actions) [crawl4ai/async_crawler_strategy.py:750-760]()
3. `wait_for` (Poll for condition) [crawl4ai/async_crawler_strategy.py:770-780]()
4. `js_code` (Final cleanup/extraction) [crawl4ai/async_crawler_strategy.py:790-800]()

**Sources**: [crawl4ai/browser_manager.py:259-490](), [crawl4ai/async_crawler_strategy.py:715-800]()

---

# Page: Content Processing Pipeline

# Content Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/chunking_strategy.py](crawl4ai/chunking_strategy.py)
- [crawl4ai/config.py](crawl4ai/config.py)
- [crawl4ai/extraction_strategy.py](crawl4ai/extraction_strategy.py)
- [crawl4ai/html2text/__init__.py](crawl4ai/html2text/__init__.py)
- [crawl4ai/js_snippet/__init__.py](crawl4ai/js_snippet/__init__.py)
- [crawl4ai/js_snippet/navigator_overrider.js](crawl4ai/js_snippet/navigator_overrider.js)
- [crawl4ai/js_snippet/remove_overlay_elements.js](crawl4ai/js_snippet/remove_overlay_elements.js)
- [crawl4ai/js_snippet/update_image_dimensions.js](crawl4ai/js_snippet/update_image_dimensions.js)
- [crawl4ai/markdown_generation_strategy.py](crawl4ai/markdown_generation_strategy.py)
- [crawl4ai/model_loader.py](crawl4ai/model_loader.py)
- [crawl4ai/utils.py](crawl4ai/utils.py)
- [docs/examples/quickstart.py](docs/examples/quickstart.py)
- [tests/async/test_0.4.2_browser_manager.py](tests/async/test_0.4.2_browser_manager.py)
- [tests/async/test_markdown_genertor.py](tests/async/test_markdown_genertor.py)
- [tests/test_table_gfm_compliance.py](tests/test_table_gfm_compliance.py)

</details>



## Purpose and Scope

The Content Processing Pipeline is the multi-stage transformation system that converts raw HTML into structured, LLM-ready content. This document provides an overview of the pipeline architecture and how the four main stages—scraping, filtering, markdown generation, and extraction—work together to process web content.

For detailed information about specific stages:
- Web scraping implementation details: see [Content Scraping Strategies](#4.1)
- Markdown generation specifics: see [Markdown Generation](#4.2)
- Content filtering strategies: see [Content Filtering Strategies](#4.3)
- Chunking mechanisms: see [Chunking Strategies](#4.4)
- Data extraction methods: see [Content Extraction](#5)

## Pipeline Architecture

The content processing pipeline transforms raw HTML through four distinct stages, each with pluggable strategy implementations. The pipeline is orchestrated by `AsyncWebCrawler.arun()` which utilizes `CrawlerRunConfig` to determine which strategies to apply to the retrieved HTML.

### Pipeline Flow Diagram
The following diagram illustrates the flow from raw HTML to the final `CrawlResult`.

```mermaid
graph TD
    subgraph "Input Space"
        RawHTML["Raw HTML<br/>(from Browser)"]
    end
    
    subgraph "Stage 1: Scraping & Cleaning"
        LXMLStrategy["LXMLWebScrapingStrategy<br/>.scrap()"]
        JS_Clean["remove_overlay_elements.js"]
    end
    
    subgraph "Stage 2: Markdown & Filtering"
        MDGen["DefaultMarkdownGenerator<br/>.generate_markdown()"]
        Filter["RelevantContentFilter<br/>(Pruning/BM25/LLM)"]
    end
    
    subgraph "Stage 3: Extraction"
        ExtractStrat["ExtractionStrategy<br/>.extract() / .arun()"]
        Chunker["ChunkingStrategy<br/>(Regex/NLP/Topic)"]
    end
    
    subgraph "Output Space"
        CrawlResult["CrawlResult Object"]
    end
    
    RawHTML --> JS_Clean
    JS_Clean --> LXMLStrategy
    LXMLStrategy --> Filter
    Filter --> MDGen
    MDGen --> ExtractStrat
    ExtractStrat -.-> Chunker
    ExtractStrat --> CrawlResult
```

**Pipeline Orchestration**

The `AsyncWebCrawler` handles the execution of these strategies based on the `CrawlerRunConfig` provided.

1. **Scraping Configuration**: Uses `LXMLWebScrapingStrategy` by default to parse and clean the DOM.
2. **Markdown Generation**: The `DefaultMarkdownGenerator` is invoked to produce LLM-friendly text variants [crawl4ai/markdown_generation_strategy.py:55-72]().
3. **Data Extraction**: If an `ExtractionStrategy` is provided, the pipeline executes its `extract` or `arun` method [crawl4ai/extraction_strategy.py:107-147]().

Sources: [crawl4ai/extraction_strategy.py:87-133](), [crawl4ai/markdown_generation_strategy.py:55-80]()

## Stage 1: Web Scraping and HTML Cleaning

This stage focuses on structural analysis and cleaning. It removes noise (scripts, styles) and extracts semantic elements like links and media. It also includes optional JavaScript-based cleaning like `remove_overlay_elements.js` which targets popups, cookie banners, and modals [crawl4ai/js_snippet/remove_overlay_elements.js:1-35]().

**Core Implementation**

The default strategy uses `lxml` for high-performance parsing. It identifies important attributes like `src`, `href`, and `alt` while ignoring non-essential tags [crawl4ai/config.py:50-73]().

**Key Features:**
- **Media Scoring**: Images are scored (1-6) based on dimensions, format, and presence of alt text to filter out icons or tracking pixels. The default threshold is set by `IMAGE_SCORE_THRESHOLD` [crawl4ai/config.py:86-95]().
- **Link Categorization**: Distinguishes between internal and external links, often filtering social media domains listed in `SOCIAL_MEDIA_DOMAINS` [crawl4ai/config.py:75-85]().

Sources: [crawl4ai/config.py:46-95](), [crawl4ai/js_snippet/remove_overlay_elements.js:1-120]()

## Stage 2: Content Filtering

Content filtering is an optional stage applied during markdown generation to remove noise and focus on relevant content. Filters implement the `RelevantContentFilter` interface [crawl4ai/markdown_generation_strategy.py:6-7]().

**Filter Strategies:**

1. **PruningContentFilter**: Uses heuristic scoring (text density, link density) to prune low-value elements [docs/examples/quickstart.py:51-53]().
2. **BM25ContentFilter**: Ranks content blocks using the BM25 algorithm based on a user query.
3. **LLMContentFilter**: Uses an LLM to identify relevant content chunks.

Sources: [docs/examples/quickstart.py:45-56](), [crawl4ai/markdown_generation_strategy.py:31-36]()

## Stage 3: Markdown Generation

The `DefaultMarkdownGenerator` converts HTML into structured markdown using a customized `CustomHTML2Text` parser [crawl4ai/markdown_generation_strategy.py:4-5](). It supports complex features like converting links into a citation system to keep the main text clean for LLMs.

**Markdown Output Formats**

The `MarkdownGenerationResult` produces multiple variants:
1. `raw_markdown`: Complete conversion of input HTML.
2. `fit_markdown`: Markdown after content filtering (if a filter is used).
3. `markdown_with_citations`: Markdown where links are replaced with `⟨n⟩` markers [crawl4ai/markdown_generation_strategy.py:82-146]().
4. `references_markdown`: A bibliography mapping the markers back to URLs [crawl4ai/markdown_generation_strategy.py:140-144]().

Sources: [crawl4ai/markdown_generation_strategy.py:148-177](), [crawl4ai/html2text/__init__.py:37-96]()

## Stage 4: Content Extraction

The extraction stage transforms the processed text into structured JSON data using various algorithms.

### Extraction Strategy Hierarchy

```mermaid
classDiagram
    class ExtractionStrategy {
        <<abstract>>
        +extract(url, html)
        +run(url, sections)
        +arun(url, sections)
    }
    class NoExtractionStrategy {
        +extract()
    }
    class LLMExtractionStrategy {
        +llm_config: LLMConfig
        +schema: BaseModel
        +extract()
    }
    class CosineStrategy {
        +semantic_filter: str
        +word_count_threshold: int
        +extract()
    }
    class JsonCssExtractionStrategy {
        +schema: dict
        +extract()
    }

    ExtractionStrategy <|-- NoExtractionStrategy
    ExtractionStrategy <|-- LLMExtractionStrategy
    ExtractionStrategy <|-- CosineStrategy
    ExtractionStrategy <|-- JsonCssExtractionStrategy
```

**Strategy Implementations:**

- **LLMExtractionStrategy**: Uses LLMs to map text to a Pydantic schema [crawl4ai/extraction_strategy.py:21]().
- **CosineStrategy**: Uses `sentence-transformers` (e.g., `all-MiniLM-L6-v2`) to cluster similar text blocks and extract meaningful segments based on semantic relevance [crawl4ai/extraction_strategy.py:173-204]().
- **JsonCssExtractionStrategy**: A template-based approach using CSS selectors to extract repeated patterns into JSON.

Sources: [crawl4ai/extraction_strategy.py:87-204]()

## Chunking Integration

Chunking is a utility layer used primarily by `LLMExtractionStrategy` and `CosineStrategy` to handle context window limits.

**Key Chunking Mechanisms:**

- **RegexChunking**: Splits by patterns like double newlines [crawl4ai/chunking_strategy.py:38-61]().
- **NlpSentenceChunking**: Uses NLTK's `sent_tokenize` for grammatically correct splits [crawl4ai/chunking_strategy.py:65-89]().
- **TopicSegmentationChunking**: Uses `TextTilingTokenizer` for semantic boundary detection [crawl4ai/chunking_strategy.py:92-116]().
- **Token-based Chunking**: `chunk_documents` and `merge_chunks` utilities ensure chunks stay within token limits (default 2048) while maintaining overlap for context [crawl4ai/utils.py:76-156](), [crawl4ai/config.py:42-44]().

Sources: [crawl4ai/chunking_strategy.py:8-116](), [crawl4ai/utils.py:76-207](), [crawl4ai/config.py:41-45]()

---

# Page: Content Scraping Strategies

# Content Scraping Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/__init__.py](crawl4ai/__init__.py)
- [crawl4ai/async_configs.py](crawl4ai/async_configs.py)
- [crawl4ai/async_crawler_strategy.py](crawl4ai/async_crawler_strategy.py)
- [crawl4ai/async_database.py](crawl4ai/async_database.py)
- [crawl4ai/async_webcrawler.py](crawl4ai/async_webcrawler.py)
- [crawl4ai/browser_manager.py](crawl4ai/browser_manager.py)
- [crawl4ai/content_scraping_strategy.py](crawl4ai/content_scraping_strategy.py)
- [crawl4ai/js_snippet/flatten_shadow_dom.js](crawl4ai/js_snippet/flatten_shadow_dom.js)
- [crawl4ai/models.py](crawl4ai/models.py)
- [docs/examples/shadow_dom_crawling.py](docs/examples/shadow_dom_crawling.py)
- [docs/md_v2/core/content-selection.md](docs/md_v2/core/content-selection.md)
- [docs/md_v2/core/page-interaction.md](docs/md_v2/core/page-interaction.md)
- [tests/browser/test_page_reuse_race_condition.py](tests/browser/test_page_reuse_race_condition.py)
- [tests/general/test_flatten_shadow_dom.py](tests/general/test_flatten_shadow_dom.py)

</details>



## Purpose and Scope

This document details the content scraping layer in Crawl4AI's processing pipeline. Content scraping is the first stage of the multi-stage pipeline (scraping → markdown generation → chunking → extraction), responsible for parsing raw HTML and extracting structured content including media, links, and cleaned HTML.

The primary component is the `LXMLWebScrapingStrategy` [crawl4ai/content_scraping_strategy.py:101-110](), which handles high-performance HTML parsing and data extraction.

---

## Architecture Overview

The scraping system is built around the `ContentScrapingStrategy` abstract interface [crawl4ai/content_scraping_strategy.py:91-98](), which defines a contract for all scraping implementations. 

### Strategy Pattern Architecture

Title: Scraping Strategy Class Hierarchy and Data Flow
```mermaid
graph TB
    subgraph "Abstract Interface"
        ContentScrapingStrategy["ContentScrapingStrategy<br/>(ABC)"]
    end
    
    subgraph "Implementation"
        LXMLWebScrapingStrategy["LXMLWebScrapingStrategy"]
        PDFContentScrapingStrategy["PDFContentScrapingStrategy"]
        WebScrapingStrategy["WebScrapingStrategy<br/>(alias for backward compatibility)"]
    end
    
    subgraph "Input"
        URL["URL"]
        HTML["Raw HTML"]
        Config["CrawlerRunConfig"]
    end
    
    subgraph "Core Methods"
        scrap["scrap(url, html, **kwargs)<br/>→ ScrapingResult"]
        ascrap["ascrap(url, html, **kwargs)<br/>→ ScrapingResult (async)"]
        process_element["process_element(url, element)<br/>→ Dict"]
    end
    
    subgraph "Output Models"
        ScrapingResult["ScrapingResult"]
        Media["Media (images, videos, audios, tables)"]
        Links["Links (internal, external)"]
        CleanedHTML["cleaned_html"]
        Metadata["metadata"]
    end
    
    ContentScrapingStrategy --> LXMLWebScrapingStrategy
    ContentScrapingStrategy --> PDFContentScrapingStrategy
    LXMLWebScrapingStrategy --> WebScrapingStrategy
    
    URL --> scrap
    HTML --> scrap
    Config --> scrap
    
    LXMLWebScrapingStrategy --> scrap
    LXMLWebScrapingStrategy --> ascrap
    LXMLWebScrapingStrategy --> process_element
    
    scrap --> ScrapingResult
    ScrapingResult --> Media
    ScrapingResult --> Links
    ScrapingResult --> CleanedHTML
    ScrapingResult --> Metadata
```

**Sources:** [crawl4ai/content_scraping_strategy.py:91-110](), [crawl4ai/__init__.py:8-13]()

---

## LXMLWebScrapingStrategy Implementation

`LXMLWebScrapingStrategy` is the primary scraping implementation, providing high-performance HTML parsing and content extraction using the `lxml` library [crawl4ai/content_scraping_strategy.py:101-107]().

### Initialization and Configuration

The strategy initializes with an optional `AsyncLogger` and pre-compiled regex patterns for performance:
- `DIMENSION_REGEX`: `r"(\d+)(\D*)"` for parsing image sizes [crawl4ai/content_scraping_strategy.py:113]().
- `BASE64_PATTERN`: `r'data:image/[^;]+;base64,([^"]+)'` for detecting embedded images [crawl4ai/content_scraping_strategy.py:114]().

**Sources:** [crawl4ai/content_scraping_strategy.py:111-120]()

### Processing Flow

The `scrap` method follows a structured execution path:
1. **Redirect Handling**: Uses `redirected_url` if provided in `kwargs` [crawl4ai/content_scraping_strategy.py:134]().
2. **Internal Scrape**: Calls `_scrap` to perform the heavy lifting of parsing and cleaning [crawl4ai/content_scraping_strategy.py:135]().
3. **Model Conversion**: Converts raw dictionaries into structured Pydantic models: `Media`, `Links`, and `MediaItem` [crawl4ai/content_scraping_strategy.py:146-185]().

**Sources:** [crawl4ai/content_scraping_strategy.py:122-186]()

---

## HTML Parsing and Element Processing

### Core Parsing Pipeline

The scraping process uses `lxml.html` for robust and fast HTML processing:

Title: LXML Parsing and Selection Logic
```mermaid
graph TB
    RawHTML["Raw HTML String"]
    Parse["lxml.html.fromstring(html)"]
    Root["lxml.HtmlElement (root)"]
    
    subgraph "Selection Logic"
        CheckSelector{"css_selector or<br/>target_elements?"}
        ApplySelector["root.cssselect(selector)"]
        WrapDiv["Wrap selected elements<br/>in new div"]
    end
    
    subgraph "Body Extraction"
        FindBody["Find body element"]
        UseRoot["Use root if no body"]
    end
    
    ProcessElement["_process_element()<br/>Recursive element processing"]
    
    RawHTML --> Parse
    Parse --> Root
    Root --> CheckSelector
    
    CheckSelector -->|Yes| ApplySelector
    ApplySelector --> WrapDiv
    WrapDiv --> ProcessElement
    
    CheckSelector -->|No| FindBody
    FindBody --> UseRoot
    UseRoot --> ProcessElement
```

**Key behaviors:**
- Supports CSS selector-based content extraction via `css_selector` or the more flexible `target_elements` [crawl4ai/async_configs.py:442-443]().
- Handles base URL extraction from `<base href="">` tags [crawl4ai/content_scraping_strategy.py:236-241]().

**Sources:** [crawl4ai/content_scraping_strategy.py:542-627](), [crawl4ai/async_configs.py:442-443]()

---

## Media Extraction

### Image Processing and Scoring

The `process_image()` method extracts images and assigns a quality score [crawl4ai/content_scraping_strategy.py:410-539]().

**Image scoring criteria:**
- **Dimensions**: +1 point if width > 150px, +1 if height > 150px [crawl4ai/content_scraping_strategy.py:469-472]().
- **Metadata**: +1 point if it has `alt` text [crawl4ai/content_scraping_strategy.py:474-475]().
- **Position**: +1 point if it appears in the first 50% of the page [crawl4ai/content_scraping_strategy.py:477-478]().
- **Threshold**: Images below `IMAGE_SCORE_THRESHOLD` (default 2) are often filtered [crawl4ai/config.py:16]().

**Srcset processing:**
The strategy uses `parse_srcset` to extract multiple image variants from the `srcset` attribute, capturing URLs and width descriptors [crawl4ai/content_scraping_strategy.py:42-59]().

### Table Extraction

Tables are extracted and structured into a standard format [crawl4ai/content_scraping_strategy.py:680-762]().
- **Headers**: Extracted from `<th>` or the first `<tr>` [crawl4ai/content_scraping_strategy.py:700-715]().
- **Rows**: Data extracted from `<td>` elements [crawl4ai/content_scraping_strategy.py:724-748]().
- **Metadata**: Captures `<caption>` and `summary` [crawl4ai/content_scraping_strategy.py:688-693]().

**Sources:** [crawl4ai/content_scraping_strategy.py:680-762](), [crawl4ai/models.py:156]()

---

## HTML Cleaning and Content Selection

### Configuration-Based Filtering

Crawl4AI provides extensive parameters in `CrawlerRunConfig` to refine content [crawl4ai/async_configs.py:421-500]():

| Parameter | Purpose | Source |
|-----------|---------|--------|
| `excluded_tags` | Removes entire tags (e.g., `['form', 'header']`) | [crawl4ai/async_configs.py:447]() |
| `exclude_external_links` | Strips links pointing outside the base domain | [crawl4ai/async_configs.py:449]() |
| `exclude_social_media_links`| Removes links to domains like Facebook, Twitter | [crawl4ai/async_configs.py:450]() |
| `word_count_threshold` | Ignores text blocks below a certain word count | [crawl4ai/async_configs.py:446]() |
| `remove_forms` | Specifically targets and removes `<form>` elements | [crawl4ai/async_configs.py:456]() |

**Sources:** [crawl4ai/async_configs.py:421-500](), [crawl4ai/config.py:17]()

---

## Link Extraction and Analysis

Links are categorized into `internal` and `external` based on the base domain [crawl4ai/content_scraping_strategy.py:255-311]().

Title: Link Filtering and Scoring Workflow
```mermaid
graph LR
    Link["<a> element"] --> Norm["Normalize URL"]
    Norm --> Ext{"Is External?"}
    Ext -->|Yes| Filter{"Check exclude_external_links"}
    Ext -->|No| Int["Add to internal_links"]
    Filter -->|Allowed| ExtList["Add to external_links"]
    Filter -->|Blocked| Drop["Remove from Output"]
```

- **Intrinsic Scoring**: If `score_links` is enabled, links are scored based on their text, title, and URL structure using `calculate_link_intrinsic_score` [crawl4ai/content_scraping_strategy.py:274-287]().
- **Social Media**: Uses a pre-defined list `SOCIAL_MEDIA_DOMAINS` to identify and filter social links [crawl4ai/config.py:17]().

**Sources:** [crawl4ai/content_scraping_strategy.py:255-311](), [crawl4ai/config.py:17]()

---

## Integration with AsyncWebCrawler

The scraping strategy is typically invoked during the `arun` process inside `aprocess_html` [crawl4ai/async_webcrawler.py:560-606]().

Title: WebCrawler to Scraping Strategy Interaction
```mermaid
sequenceDiagram
    participant C as AsyncWebCrawler
    participant S as LXMLWebScrapingStrategy
    participant M as DefaultMarkdownGenerator

    C->>S: scrap(url, html, config)
    S-->>C: ScrapingResult (cleaned_html, media, links)
    C->>M: generate(result.cleaned_html)
    M-->>C: MarkdownGenerationResult
```

**Sources:** [crawl4ai/async_webcrawler.py:560-606](), [crawl4ai/async_configs.py:25]()

---

## Configuration Reference

### Key Constants
- `MIN_WORD_THRESHOLD`: Default 1 [crawl4ai/config.py:10]().
- `IMAGE_SCORE_THRESHOLD`: Default 2 [crawl4ai/config.py:16]().
- `PAGE_TIMEOUT`: Default 60000ms [crawl4ai/config.py:15]().

### Result Model: ScrapingResult
The `ScrapingResult` object [crawl4ai/models.py:17]() encapsulates:
- `cleaned_html`: The processed HTML after filtering and flattening [crawl4ai/content_scraping_strategy.py:180]().
- `media`: A `Media` object containing `images`, `videos`, `audios`, and `tables` [crawl4ai/content_scraping_strategy.py:146-163]().
- `links`: A `Links` object with `internal` and `external` lists [crawl4ai/content_scraping_strategy.py:166-177]().
- `metadata`: Dictionary of page metadata (OpenGraph, Twitter cards, etc.) [crawl4ai/content_scraping_strategy.py:184]().

**Sources:** [crawl4ai/content_scraping_strategy.py:146-185](), [crawl4ai/config.py:10-17]()

---

# Page: Markdown Generation

# Markdown Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/async_logger.py](crawl4ai/async_logger.py)
- [crawl4ai/cli.py](crawl4ai/cli.py)
- [crawl4ai/content_filter_strategy.py](crawl4ai/content_filter_strategy.py)
- [crawl4ai/html2text/__init__.py](crawl4ai/html2text/__init__.py)
- [crawl4ai/js_snippet/__init__.py](crawl4ai/js_snippet/__init__.py)
- [crawl4ai/js_snippet/navigator_overrider.js](crawl4ai/js_snippet/navigator_overrider.js)
- [crawl4ai/js_snippet/remove_overlay_elements.js](crawl4ai/js_snippet/remove_overlay_elements.js)
- [crawl4ai/js_snippet/update_image_dimensions.js](crawl4ai/js_snippet/update_image_dimensions.js)
- [crawl4ai/markdown_generation_strategy.py](crawl4ai/markdown_generation_strategy.py)
- [docs/examples/llm_markdown_generator.py](docs/examples/llm_markdown_generator.py)
- [docs/md_v2/core/fit-markdown.md](docs/md_v2/core/fit-markdown.md)
- [docs/md_v2/core/markdown-generation.md](docs/md_v2/core/markdown-generation.md)
- [docs/md_v2/core/simple-crawling.md](docs/md_v2/core/simple-crawling.md)
- [tests/async/test_0.4.2_browser_manager.py](tests/async/test_0.4.2_browser_manager.py)
- [tests/async/test_markdown_genertor.py](tests/async/test_markdown_genertor.py)
- [tests/test_async_logger_stderr.py](tests/test_async_logger_stderr.py)
- [tests/test_issue_1213_bm25_dedup.py](tests/test_issue_1213_bm25_dedup.py)
- [tests/test_issue_1370_1818_1762_1509.py](tests/test_issue_1370_1818_1762_1509.py)
- [tests/test_table_gfm_compliance.py](tests/test_table_gfm_compliance.py)

</details>



This document describes the markdown generation system in Crawl4AI, which converts processed HTML content into clean, structured markdown output. The system is built around the `DefaultMarkdownGenerator` class and supports multiple content filtering strategies to produce both raw and filtered markdown variants.

For information about content filtering algorithms in depth, see [Content Filtering Strategies](4.3). For general content processing overview, see [Content Processing Pipeline](4).

---

## Architecture Overview

Markdown generation sits near the end of the content processing pipeline, operating on HTML that has already been scraped and optionally filtered. The generator is configured through `CrawlerRunConfig.markdown_generator` [crawl4ai/async_configs.py:168-168]() and produces multiple output variants packaged in the `MarkdownGenerationResult` data structure [crawl4ai/markdown_generation_strategy.py:3-3]().

**Title: Markdown Generation in Content Pipeline**

```mermaid
graph TB
    subgraph "Input Sources"
        RawHTML["raw_html<br/>(Original page HTML)"]
        CleanedHTML["cleaned_html<br/>(LXMLWebScrapingStrategy output)"]
        FitHTML["fit_html<br/>(Preprocessed for extraction)"]
    end
    
    subgraph "Generator Configuration"
        DMG["DefaultMarkdownGenerator"]
        ContentSource["content_source parameter<br/>Selects HTML input"]
        Options["options dict<br/>(ignore_links, body_width, etc.)"]
        Filter["content_filter<br/>(Optional)"]
    end
    
    subgraph "Content Filters"
        PruningFilter["PruningContentFilter<br/>Heuristic scoring"]
        BM25Filter["BM25ContentFilter<br/>Query-based ranking"]
        LLMFilter["LLMContentFilter<br/>AI-powered filtering"]
        NoFilter["None<br/>(No filtering)"]
    end
    
    subgraph "HTML to Markdown Conversion"
        HTML2Text["CustomHTML2Text<br/>(Forked & modified)"]
        LinkCitations["Link Citation System<br/>[text]⟨1⟩ format"]
        StructurePreservation["Structure Preservation<br/>(headings, code blocks, lists)"]
    end
    
    subgraph "Output Variants"
        RawMD["raw_markdown<br/>(Unfiltered conversion)"]
        FitMD["fit_markdown<br/>(Filtered content)"]
        CitationsMD["markdown_with_citations<br/>(Numbered references)"]
        FitHTMLOut["fit_html<br/>(HTML source of fit_markdown)"]
    end
    
    subgraph "Result Package"
        MGResult["MarkdownGenerationResult"]
        CrawlResult["CrawlResult.markdown"]
    end
    
    RawHTML --> ContentSource
    CleanedHTML --> ContentSource
    FitHTML --> ContentSource
    
    ContentSource --> DMG
    Options --> DMG
    Filter --> DMG
    
    Filter -.-> PruningFilter
    Filter -.-> BM25Filter
    Filter -.-> LLMFilter
    Filter -.-> NoFilter
    
    DMG --> HTML2Text
    DMG --> LinkCitations
    DMG --> StructurePreservation
    
    HTML2Text --> RawMD
    PruningFilter --> FitMD
    BM25Filter --> FitMD
    LLMFilter --> FitMD
    LinkCitations --> CitationsMD
    
    RawMD --> MGResult
    FitMD --> MGResult
    CitationsMD --> MGResult
    FitHTMLOut --> MGResult
    
    MGResult --> CrawlResult
```

**Sources:** [crawl4ai/markdown_generation_strategy.py:55-72](), [docs/md_v2/core/markdown-generation.md:49-68](), [crawl4ai/models.py:30-36]()

---

## DefaultMarkdownGenerator Class

The `DefaultMarkdownGenerator` class is the primary markdown generation implementation [crawl4ai/markdown_generation_strategy.py:55-55](). It inherits from `MarkdownGenerationStrategy` [crawl4ai/markdown_generation_strategy.py:26-26]() and accepts three main configuration parameters in its constructor [crawl4ai/markdown_generation_strategy.py:74-80]():

| Parameter | Type | Purpose |
|-----------|------|---------|
| `content_source` | str | Selects which HTML variant to convert (`"cleaned_html"`, `"raw_html"`, `"fit_html"`) |
| `content_filter` | RelevantContentFilter | Optional filter to produce fit_markdown (default: None) |
| `options` | dict | HTML-to-text conversion settings |

The class is instantiated and passed to `CrawlerRunConfig`:

```python
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator
from crawl4ai import CrawlerRunConfig

md_generator = DefaultMarkdownGenerator(
    content_source="cleaned_html",  # Default
    options={"ignore_links": False, "body_width": 0}
)

config = CrawlerRunConfig(markdown_generator=md_generator)
```

**Sources:** [crawl4ai/markdown_generation_strategy.py:74-80](), [docs/md_v2/core/markdown-generation.md:17-41]()

---

## Content Source Selection

The `content_source` parameter controls which HTML input is fed to the markdown converter [crawl4ai/markdown_generation_strategy.py:39-39](). This occurs before any content filtering is applied.

**Title: Content Source Selection Logic**

```mermaid
graph LR
    subgraph "HTML Input Variants"
        Raw["raw_html<br/>Original page"]
        Cleaned["cleaned_html<br/>LXMLWebScrapingStrategy"]
        Fit["fit_html<br/>Preprocessed"]
    end
    
    subgraph "DefaultMarkdownGenerator"
        SourceParam["content_source parameter"]
    end
    
    subgraph "Markdown Conversion"
        Converter["CustomHTML2Text"]
    end
    
    Raw --> SourceParam
    Cleaned --> SourceParam
    Fit --> SourceParam
    
    SourceParam --> Converter
```

**Content Source Options:**

- **`"cleaned_html"`** (default): Uses the HTML after it has been processed by the scraping strategy. This HTML is typically cleaner and more focused on content, with some boilerplate removed [docs/md_v2/core/markdown-generation.md:160-160]().
- **`"raw_html"`**: Uses the original HTML directly from the webpage, before any cleaning or processing. This preserves more of the original content, but may include navigation bars, ads, footers [docs/md_v2/core/markdown-generation.md:162-162]().
- **`"fit_html"`**: Uses HTML preprocessed for schema extraction. This HTML is optimized for structured data extraction and may have certain elements simplified or removed [docs/md_v2/core/markdown-generation.md:164-164]().

**Sources:** [docs/md_v2/core/markdown-generation.md:114-164](), [crawl4ai/markdown_generation_strategy.py:78-78]()

---

## Conversion Options

The `options` dict configures the `CustomHTML2Text` engine [crawl4ai/markdown_generation_strategy.py:180-180](). The generator applies a set of default options [crawl4ai/markdown_generation_strategy.py:181-190]() which can be overridden by user-provided `html2text_options` [crawl4ai/markdown_generation_strategy.py:193-194]().

| Option | Type | Default | Effect |
|--------|------|---------|--------|
| `ignore_links` | bool | False | Remove all hyperlinks from output [crawl4ai/html2text/__init__.py:70-70]() |
| `ignore_images` | bool | False | Remove all image references [crawl4ai/html2text/__init__.py:72-72]() |
| `escape_html` | bool | True | Convert HTML entities to text [docs/md_v2/core/markdown-generation.md:109-109]() |
| `body_width` | int | 0 | Wrap text at N characters (0 = no wrap) [crawl4ai/markdown_generation_strategy.py:182-182]() |
| `skip_internal_links` | bool | False | Omit same-page anchors [crawl4ai/html2text/__init__.py:66-66]() |
| `include_sup_sub` | bool | False | Handle `<sup>`/`<sub>` formatting [crawl4ai/html2text/__init__.py:95-95]() |

### GFM Table Compliance
The engine ensures that markdown tables are GitHub Flavored Markdown (GFM) compliant, featuring leading and trailing pipe delimiters and proper separator row formatting [tests/test_table_gfm_compliance.py:25-25]().

**Sources:** [crawl4ai/markdown_generation_strategy.py:178-200](), [crawl4ai/html2text/__init__.py:52-95](), [tests/test_table_gfm_compliance.py:25-92]()

---

## Content Filter Integration

Content filters are optional components that produce `fit_markdown` by removing or ranking content blocks [crawl4ai/markdown_generation_strategy.py:164-164](). All filters inherit from the abstract `RelevantContentFilter` [crawl4ai/content_filter_strategy.py:33-33]().

**Title: Content Filter Class Hierarchy**

```mermaid
classDiagram
    class RelevantContentFilter {
        <<abstract>>
        +filter_content(html: str) List[str]
        +extract_page_query(soup, body) str
        +extract_text_chunks(body) List
    }
    class PruningContentFilter {
        +threshold: float
        +threshold_type: str
        +filter_content(html)
    }
    class BM25ContentFilter {
        +user_query: str
        +bm25_threshold: float
        +filter_content(html)
    }
    class LLMContentFilter {
        +llm_config: LLMConfig
        +instruction: str
        +filter_content(html)
    }
    RelevantContentFilter <|-- PruningContentFilter
    RelevantContentFilter <|-- BM25ContentFilter
    RelevantContentFilter <|-- LLMContentFilter
```

**Sources:** [crawl4ai/content_filter_strategy.py:33-33](), [crawl4ai/content_filter_strategy.py:381-381](), [crawl4ai/content_filter_strategy.py:533-533]()

### PruningContentFilter
Heuristic-based filtering using text density, link density, and structural analysis [crawl4ai/content_filter_strategy.py:533-533](). It uses a `threshold` to decide which content blocks to keep [crawl4ai/content_filter_strategy.py:539-539]().

### BM25ContentFilter
Query-based ranking using the `BM25Okapi` algorithm [crawl4ai/content_filter_strategy.py:381-381](). It scores text chunks against a query and filters based on `bm25_threshold` [crawl4ai/content_filter_strategy.py:389-389](). It includes deduplication logic to collapse identical text blocks [tests/test_issue_1213_bm25_dedup.py:56-66]().

### LLMContentFilter
AI-powered filtering that uses an LLM to identify and extract relevant content based on a natural language instruction [docs/examples/llm_markdown_generator.py:25-43](). It processes content in chunks defined by `chunk_token_threshold` [docs/examples/llm_markdown_generator.py:47-47]().

---

## Output Variants

The `generate_markdown` method [crawl4ai/markdown_generation_strategy.py:148-148]() returns a `MarkdownGenerationResult` containing several variants:

| Field | Content |
|-------|---------|
| `raw_markdown` | Unfiltered markdown from the selected HTML source [crawl4ai/markdown_generation_strategy.py:218-218]() |
| `markdown_with_citations` | Markdown where links are replaced by `⟨n⟩` markers [crawl4ai/markdown_generation_strategy.py:129-133]() |
| `references_markdown` | A list of URLs corresponding to the citations [crawl4ai/markdown_generation_strategy.py:140-144]() |
| `fit_markdown` | Filtered markdown (if a `content_filter` was provided) [crawl4ai/markdown_generation_strategy.py:236-236]() |
| `fit_html` | The HTML source used to generate the `fit_markdown` [crawl4ai/markdown_generation_strategy.py:235-235]() |

**Sources:** [crawl4ai/markdown_generation_strategy.py:148-245](), [crawl4ai/models.py:30-36]()

---

## Link Citation System

The `convert_links_to_citations` method [crawl4ai/markdown_generation_strategy.py:82-82]() uses a pre-compiled regex `LINK_PATTERN` [crawl4ai/markdown_generation_strategy.py:11-11]() to find markdown links and replace them with unique citation numbers.

**Citation Implementation:**
1. Iterates through links in the markdown using `LINK_PATTERN.finditer(markdown)` [crawl4ai/markdown_generation_strategy.py:109-109]().
2. Normalizes URLs using `fast_urljoin` with an internal `url_cache` [crawl4ai/markdown_generation_strategy.py:114-117]().
3. Maps unique URLs to incremental counters in a `link_map` [crawl4ai/markdown_generation_strategy.py:119-126]().
4. Replaces the link with `text⟨num⟩` or `![text⟨num⟩]` for images [crawl4ai/markdown_generation_strategy.py:130-133]().
5. Appends a "References" section with full URLs and optional titles/descriptions [crawl4ai/markdown_generation_strategy.py:140-146]().

**Sources:** [crawl4ai/markdown_generation_strategy.py:82-146]()

---

# Page: Content Filtering Strategies

# Content Filtering Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/async_logger.py](crawl4ai/async_logger.py)
- [crawl4ai/chunking_strategy.py](crawl4ai/chunking_strategy.py)
- [crawl4ai/cli.py](crawl4ai/cli.py)
- [crawl4ai/config.py](crawl4ai/config.py)
- [crawl4ai/content_filter_strategy.py](crawl4ai/content_filter_strategy.py)
- [crawl4ai/extraction_strategy.py](crawl4ai/extraction_strategy.py)
- [crawl4ai/model_loader.py](crawl4ai/model_loader.py)
- [crawl4ai/utils.py](crawl4ai/utils.py)
- [docs/examples/llm_markdown_generator.py](docs/examples/llm_markdown_generator.py)
- [docs/examples/quickstart.py](docs/examples/quickstart.py)
- [docs/md_v2/core/fit-markdown.md](docs/md_v2/core/fit-markdown.md)
- [docs/md_v2/core/markdown-generation.md](docs/md_v2/core/markdown-generation.md)
- [docs/md_v2/core/simple-crawling.md](docs/md_v2/core/simple-crawling.md)
- [tests/test_async_logger_stderr.py](tests/test_async_logger_stderr.py)
- [tests/test_issue_1213_bm25_dedup.py](tests/test_issue_1213_bm25_dedup.py)
- [tests/test_issue_1370_1818_1762_1509.py](tests/test_issue_1370_1818_1762_1509.py)

</details>



## Purpose and Scope

Content filtering strategies in Crawl4AI determine which portions of HTML content are most relevant for markdown generation. These filters analyze parsed HTML and apply heuristic, statistical, or AI-based logic to identify high-value content while discarding boilerplate, navigation elements, and low-density text.

This document covers the abstract `RelevantContentFilter` base class and its concrete implementations: `PruningContentFilter` (density-based heuristics), `BM25ContentFilter` (query-based ranking), and `LLMContentFilter` (AI-powered filtering).

---

## Content Filtering Architecture

Content filters operate as a pre-processing or inline step during markdown generation. The `DefaultMarkdownGenerator` [crawl4ai/markdown_generation_strategy.py:17]() accepts an optional `content_filter` parameter that determines which HTML elements contribute to the final "fit" markdown output.

### Filter Execution Flow

```mermaid
graph LR
    HTML["Raw HTML<br/>(from scraping)"]
    CleanedHTML["Cleaned HTML<br/>(from scraping strategy)"]
    Filter["RelevantContentFilter<br/>.filter_content()"]
    FilteredBlocks["Filtered Text Blocks"]
    MDGen["DefaultMarkdownGenerator"]
    RawMD["raw_markdown"]
    FitMD["fit_markdown"]
    FitHTML["fit_html"]
    
    HTML --> CleanedHTML
    CleanedHTML --> Filter
    Filter --> FilteredBlocks
    FilteredBlocks --> MDGen
    CleanedHTML --> MDGen
    MDGen --> RawMD
    MDGen --> FitMD
    MDGen --> FitHTML
```

**Sources:** [crawl4ai/content_filter_strategy.py:121-123](), [crawl4ai/markdown_generation_strategy.py:17-30](), [docs/md_v2/core/fit-markdown.md:1-50]()

---

## Base Class: RelevantContentFilter

All content filters inherit from the abstract `RelevantContentFilter` class [crawl4ai/content_filter_strategy.py:33](), which defines the filtering contract and provides common utilities for HTML parsing and text extraction.

### Class Structure

| Component | Purpose |
|-----------|---------|
| `filter_content(html: str)` | Abstract method that subclasses implement to return filtered text blocks [crawl4ai/content_filter_strategy.py:121]() |
| `extract_page_query()` | Extracts metadata-based query from title, h1, meta tags [crawl4ai/content_filter_strategy.py:125]() |
| `extract_text_chunks()` | Parses HTML into `(index, text, tag_type, element)` tuples [crawl4ai/content_filter_strategy.py:161]() |
| `included_tags` | Set of semantic tags to preserve (article, main, p, h1-h6, etc.) [crawl4ai/content_filter_strategy.py:50-100]() |
| `excluded_tags` | Set of tags to remove (nav, footer, script, style, etc.) [crawl4ai/content_filter_strategy.py:101-111]() |

### Key Methods and Inheritance

```mermaid
classDiagram
    class RelevantContentFilter {
        <<abstract>>
        +str user_query
        +bool verbose
        +AsyncLogger logger
        +set included_tags
        +set excluded_tags
        +filter_content(html: str)* List
        +extract_page_query(soup, body) str
        +extract_text_chunks(body, min_word_threshold) List
    }
    
    class PruningContentFilter {
        +float threshold
        +str threshold_type
        +int min_word_threshold
        +filter_content(html: str) List
    }
    
    class BM25ContentFilter {
        +str user_query
        +float bm25_threshold
        +filter_content(html: str) List
    }
    
    class LLMContentFilter {
        +LLMConfig llm_config
        +str instruction
        +filter_content(html: str) List
    }
    
    RelevantContentFilter <|-- PruningContentFilter
    RelevantContentFilter <|-- BM25ContentFilter
    RelevantContentFilter <|-- LLMContentFilter
```

**Sources:** [crawl4ai/content_filter_strategy.py:33-123]()

### Text Extraction Pipeline

The `extract_text_chunks()` method [crawl4ai/content_filter_strategy.py:161]() performs a depth-first traversal of the HTML tree, accumulating text into logical blocks separated by block-level tags. It uses a `deque` stack for efficient processing [crawl4ai/content_filter_strategy.py:224]().

```mermaid
graph TB
    Start["BeautifulSoup Body Element"]
    Stack["deque Stack<br/>(element, visited)"]
    IsString{"Is NavigableString?"}
    AccumText["Accumulate in<br/>current_text[]"]
    IsBlock{"Is Block Element?"}
    FlushChunk["Flush to chunks[]<br/>with (index, text, type, element)"]
    PushChildren["Push children<br/>to stack"]
    Continue["Continue"]
    
    Start --> Stack
    Stack --> IsString
    IsString -->|Yes| AccumText
    AccumText --> Continue
    IsString -->|No| IsBlock
    IsBlock -->|Yes| FlushChunk
    FlushChunk --> PushChildren
    IsBlock -->|No| PushChildren
    PushChildren --> Continue
    Continue -->|More elements| Stack
```

**Sources:** [crawl4ai/content_filter_strategy.py:161-240]()

---

## PruningContentFilter: Density-Based Heuristics

`PruningContentFilter` scores HTML nodes based on text density and structural importance. Nodes below the threshold are pruned.

### Scoring Algorithm

The filter computes scores based on the ratio of text characters to total HTML content and tag importance [crawl4ai/content_filter_strategy.py:290](). It specifically checks for negative patterns in class names or IDs (e.g., "nav", "footer", "ads") using `negative_patterns` [crawl4ai/content_filter_strategy.py:113]().

| Factor | Weight/Impact | Description |
|--------|---------------|-------------|
| Text Density | High | Ratio of text characters to total node HTML length |
| Tag Importance | Variable | Boosts semantic tags like `article` or `main` |
| Link Density | Negative | Penalizes nodes with excessive link-to-text ratios |

### Configuration Parameters

```python
PruningContentFilter(
    threshold=0.48,              # Base cutoff score (0.0-1.0)
    threshold_type="fixed",      # "fixed" or "dynamic"
    min_word_threshold=0         # Minimum words per block
)
```

**Sources:** [crawl4ai/content_filter_strategy.py:290-310](), [docs/examples/quickstart.py:51-53]()

---

## BM25ContentFilter: Query-Based Ranking

`BM25ContentFilter` [crawl4ai/content_filter_strategy.py:585]() applies the BM25 (Best Matching 25) ranking algorithm to score text chunks by relevance to a query.

### BM25 Filtering Pipeline

```mermaid
graph LR
    HTML["HTML Content"]
    ExtractChunks["extract_text_chunks()"]
    Query["User Query or Meta Query"]
    Tokenize["Tokenize and stem<br/>(SnowballStemmer)"]
    BM25["BM25Okapi.get_scores()"]
    Filter{"score >= threshold?"}
    KeepChunks["Retained chunks"]
    
    HTML --> ExtractChunks
    ExtractChunks --> Tokenize
    Query --> Tokenize
    Tokenize --> BM25
    BM25 --> Filter
    Filter -->|Yes| KeepChunks
```

**Sources:** [crawl4ai/content_filter_strategy.py:585-680]()

### Configuration Parameters

```python
BM25ContentFilter(
    user_query="machine learning",  # Target query
    bm25_threshold=1.0,             # Minimum BM25 score
    language="english"              # For SnowballStemmer
)
```

**Sources:** [crawl4ai/content_filter_strategy.py:585-610]()

---

## LLMContentFilter: AI-Powered Filtering

`LLMContentFilter` [crawl4ai/content_filter_strategy.py:752]() uses an LLM to intelligently filter content based on custom instructions. It leverages `perform_completion_with_backoff` [crawl4ai/content_filter_strategy.py:12]() to ensure reliable API communication.

### Architecture and Data Flow

It uses `merge_chunks` [crawl4ai/utils.py:162]() to group text into token-limited sections before sending them to the LLM.

```mermaid
graph TB
    HTML["HTML Content"]
    ExtractChunks["extract_text_chunks()"]
    Merging["merge_chunks()<br/>(Token-limited)"]
    LLMCall["LLM Completion<br/>(PROMPT_FILTER_CONTENT)"]
    ParseXML["extract_xml_data()"]
    FilteredBlocks["Filtered Content"]
    
    HTML --> ExtractChunks
    ExtractChunks --> Merging
    Merging --> LLMCall
    LLMCall --> ParseXML
    ParseXML --> FilteredBlocks
```

**Sources:** [crawl4ai/content_filter_strategy.py:752-850](), [crawl4ai/utils.py:162-200]()

### Configuration Parameters

```python
LLMContentFilter(
    llm_config=LLMConfig(provider="openai/gpt-4o"),
    instruction="Extract only the main news article text.",
    chunk_token_threshold=2048
)
```

**Sources:** [crawl4ai/content_filter_strategy.py:752-780](), [crawl4ai/config.py:42]()

---

## Usage in Crawler Configuration

Content filters are typically passed to a `DefaultMarkdownGenerator` [crawl4ai/markdown_generation_strategy.py:17](), which is then included in the `CrawlerRunConfig`.

```python
from crawl4ai import CrawlerRunConfig, DefaultMarkdownGenerator
from crawl4ai.content_filter_strategy import PruningContentFilter

crawler_config = CrawlerRunConfig(
    markdown_generator=DefaultMarkdownGenerator(
        content_filter=PruningContentFilter(
            threshold=0.48, 
            threshold_type="fixed"
        )
    )
)
```

**Sources:** [docs/examples/quickstart.py:46-56](), [crawl4ai/cli.py:26-29]()

### Summary of Filter Capabilities

| Filter | Logic | Speed | Cost |
|--------|-------|-------|------|
| **Pruning** | Heuristic (Density) | Fast | Free |
| **BM25** | Statistical (Query) | Medium | Free |
| **LLM** | Semantic (AI) | Slow | API Fees |

**Sources:** [crawl4ai/content_filter_strategy.py:33-1020]()

---

# Page: Chunking Strategies

# Chunking Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/chunking_strategy.py](crawl4ai/chunking_strategy.py)
- [crawl4ai/config.py](crawl4ai/config.py)
- [crawl4ai/extraction_strategy.py](crawl4ai/extraction_strategy.py)
- [crawl4ai/model_loader.py](crawl4ai/model_loader.py)
- [crawl4ai/utils.py](crawl4ai/utils.py)
- [docs/examples/quickstart.py](docs/examples/quickstart.py)

</details>



## Purpose and Scope

Chunking strategies in Crawl4AI provide methods for splitting text content into smaller, manageable segments. These strategies are primarily used when processing large documents for LLM-based content filtering and extraction, where entire documents may exceed token limits or where semantic segmentation is beneficial.

This page covers the abstract `ChunkingStrategy` interface defined in [crawl4ai/chunking_strategy.py:8-24]() and all built-in implementations. For content filtering that uses chunking (like `LLMContentFilter`), see **4.3 Content Filtering Strategies**. For markdown generation that produces the text to be chunked, see **4.2 Markdown Generation**.

---

## Architecture and Integration Points

Chunking strategies operate on text content after markdown generation and are primarily invoked by content filters that need to process text in segments.

**Chunking Integration in Content Processing Pipeline**

```mermaid
graph TB
    HTML["HTML Content"]
    Scraping["Web Scraping Strategy<br/>LXMLWebScrapingStrategy"]
    Markdown["Markdown Generator<br/>DefaultMarkdownGenerator"]
    Filter["Content Filter<br/>(e.g., LLMContentFilter)"]
    Chunker["Chunking Strategy<br/>chunk()"]
    Chunks["Text Chunks<br/>List[str]"]
    Processing["Parallel Processing<br/>(for LLM filters)"]
    Result["Filtered Content"]
    
    HTML --> Scraping
    Scraping --> Markdown
    Markdown --> Filter
    Filter --> Chunker
    Chunker --> Chunks
    Chunks --> Processing
    Processing --> Result
    
    style Chunker fill:#e1f5ff
    style Chunks fill:#fff4e1
```

Sources: [crawl4ai/chunking_strategy.py:8-24](), [crawl4ai/extraction_strategy.py:117-133]()

---

## ChunkingStrategy Base Class

All chunking strategies inherit from the abstract `ChunkingStrategy` class, which defines a single required method.

**Abstract Interface**

```mermaid
classDiagram
    class ChunkingStrategy {
        <<abstract>>
        +chunk(text: str) list~str~
    }
    
    class IdentityChunking {
        +chunk(text: str) list~str~
    }
    
    class RegexChunking {
        -patterns: list
        +chunk(text: str) list~str~
    }
    
    class NlpSentenceChunking {
        +chunk(text: str) list~str~
    }
    
    class TopicSegmentationChunking {
        -tokenizer: TextTilingTokenizer
        -num_keywords: int
        +chunk(text: str) list~str~
        +extract_keywords(text: str) list~str~
        +chunk_with_topics(text: str) list~tuple~
    }
    
    class FixedLengthWordChunking {
        -chunk_size: int
        +chunk(text: str) list~str~
    }
    
    class SlidingWindowChunking {
        -window_size: int
        -step: int
        +chunk(text: str) list~str~
    }
    
    class OverlappingWindowChunking {
        -window_size: int
        -overlap: int
        +chunk(text: str) list~str~
    }
    
    ChunkingStrategy <|-- IdentityChunking
    ChunkingStrategy <|-- RegexChunking
    ChunkingStrategy <|-- NlpSentenceChunking
    ChunkingStrategy <|-- TopicSegmentationChunking
    ChunkingStrategy <|-- FixedLengthWordChunking
    ChunkingStrategy <|-- SlidingWindowChunking
    ChunkingStrategy <|-- OverlappingWindowChunking
```

The `chunk(text: str)` method takes a string and returns a list of string chunks. Each implementation defines its own logic for segmentation.

Sources: [crawl4ai/chunking_strategy.py:8-24]()

---

## Built-in Chunking Strategies

### IdentityChunking

The simplest strategy that returns the input text as a single-element list. Useful when no chunking is needed but the interface requires a chunking strategy.

**Implementation:**
[crawl4ai/chunking_strategy.py:28-34]()

Sources: [crawl4ai/chunking_strategy.py:28-34]()

---

### RegexChunking

Splits text based on regular expression patterns. By default, splits on double newlines (paragraphs).

**Configuration:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `patterns` | `list[str]` | `[r"\n\n"]` | List of regex patterns to split on |

**Behavior:**
- Applies patterns sequentially [crawl4ai/chunking_strategy.py:56-60]()
- Each pattern further subdivides existing chunks.
- Uses `re.split` for segmentation [crawl4ai/chunking_strategy.py:59]().

Sources: [crawl4ai/chunking_strategy.py:38-61]()

---

### NlpSentenceChunking

Splits text into sentences using NLTK's sentence tokenizer. Provides more intelligent sentence boundary detection than regex-based approaches.

**Dependencies:**
- Requires NLTK punkt tokenizer, initialized via `load_nltk_punkt()` [crawl4ai/chunking_strategy.py:74]().
- The utility is defined in [crawl4ai/model_loader.py:177-184]().

**Behavior:**
- Uses `sent_tokenize` from NLTK [crawl4ai/chunking_strategy.py:85]().
- Returns the resulting list of sentences [crawl4ai/chunking_strategy.py:88]().

Sources: [crawl4ai/chunking_strategy.py:65-90](), [crawl4ai/model_loader.py:177-184]()

---

### TopicSegmentationChunking

Segments text into topics using NLTK's `TextTilingTokenizer`, which identifies topic boundaries based on lexical cohesion patterns.

**Configuration:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_keywords` | `int` | `3` | Keywords to extract per topic segment |

**How It Works:**

```mermaid
graph LR
    Text["Input Text"]
    Tokenizer["TextTilingTokenizer"]
    Segments["Topic Segments"]
    Keywords["Keyword Extraction"]
    Output["Segments with Topics"]
    
    Text --> Tokenizer
    Tokenizer --> Segments
    Segments --> Keywords
    Keywords --> Output
```

**Methods:**
- `chunk(text)`: Uses `TextTilingTokenizer.tokenize` [crawl4ai/chunking_strategy.py:115]().
- `extract_keywords(text)`: Removes stopwords and punctuation, then calculates frequency distribution using `Counter` [crawl4ai/chunking_strategy.py:118-133]().
- `chunk_with_topics(text)`: Returns tuples of `(segment, keywords)` [crawl4ai/chunking_strategy.py:135-142]().

Sources: [crawl4ai/chunking_strategy.py:92-143]()

---

### FixedLengthWordChunking

Splits text into fixed-size chunks based on word count. Simple and predictable.

**Configuration:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `chunk_size` | `int` | `100` | Number of words per chunk |

**Behavior:**
- Splits text on whitespace using `text.split()` [crawl4ai/chunking_strategy.py:166]().
- Groups words into blocks of `chunk_size` [crawl4ai/chunking_strategy.py:167-171]().

Sources: [crawl4ai/chunking_strategy.py:146-171]()

---

### SlidingWindowChunking

Creates overlapping chunks using a sliding window approach with configurable window size and step.

**Configuration:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `window_size` | `int` | `100` | Size of each chunk in words |
| `step` | `int` | `50` | Words to advance for next chunk |

**Behavior:**
- Creates overlapping chunks where overlap = `window_size - step`.
- Handles the last chunk explicitly if alignment isn't perfect [crawl4ai/chunking_strategy.py:208-210]().

Sources: [crawl4ai/chunking_strategy.py:174-212]()

---

### OverlappingWindowChunking

Alternative overlapping approach that specifies overlap size directly rather than step size.

**Configuration:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `window_size` | `int` | `1000` | Size of each chunk in words |
| `overlap` | `int` | `100` | Words to overlap between chunks |

**Behavior:**
- Splits text into words using whitespace [crawl4ai/chunking_strategy.py:219]().
- Slides the window by the overlap size to return chunks [crawl4ai/chunking_strategy.py:221-223]().

Sources: [crawl4ai/chunking_strategy.py:214-233]()

---

## High-Performance Utilities

Crawl4AI includes token-aware chunking utilities in `utils.py` for efficient processing of large document sets.

### `chunk_documents`
This generator function splits a sequence of documents into token-limited sections with overlap.

- **Token Estimation**: Uses a `tokenizer` function if provided, otherwise estimates based on `word_token_rate` (default 0.75) [crawl4ai/utils.py:80-91]().
- **Overlap Logic**: Prepends overlapping tokens back to the processing queue to maintain context [crawl4ai/utils.py:145-152]().

### `merge_chunks`
Combines a sequence of document fragments into larger chunks aiming for a `target_size` [crawl4ai/utils.py:162-183](). This is often used to re-assemble content after fine-grained extraction or filtering.

Sources: [crawl4ai/utils.py:76-210]()

---

## Integration with Extraction Strategies

Extraction strategies (like `LLMExtractionStrategy`) use these chunking methods to handle content that exceeds LLM context windows.

**Extraction Strategy Parallel Flow**

```mermaid
graph TB
    URL["Source URL"]
    Sections["Text Sections<br/>List[str]"]
    Executor["ThreadPoolExecutor"]
    Extract["ExtractionStrategy.extract()"]
    Result["Combined JSON Results"]
    
    URL --> Sections
    Sections --> Executor
    Executor -->|Parallel Map| Extract
    Extract --> Result
```

The `ExtractionStrategy.run` method processes sections in parallel using a `ThreadPoolExecutor` [crawl4ai/extraction_strategy.py:125-132](). The `arun` method provides an asynchronous wrapper using `asyncio.to_thread` [crawl4ai/extraction_strategy.py:145-146]().

Sources: [crawl4ai/extraction_strategy.py:86-147](), [crawl4ai/utils.py:1-2]()

---

# Page: Content Extraction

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

# Page: LLM-Powered Extraction

# LLM-Powered Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/prompts.py](crawl4ai/prompts.py)
- [docs/examples/llm_extraction_openai_pricing.py](docs/examples/llm_extraction_openai_pricing.py)
- [docs/md_v2/advanced/adaptive-strategies.md](docs/md_v2/advanced/adaptive-strategies.md)
- [docs/md_v2/api/strategies.md](docs/md_v2/api/strategies.md)
- [docs/md_v2/core/quickstart.md](docs/md_v2/core/quickstart.md)
- [docs/md_v2/extraction/llm-strategies.md](docs/md_v2/extraction/llm-strategies.md)
- [docs/md_v2/extraction/no-llm-strategies.md](docs/md_v2/extraction/no-llm-strategies.md)
- [tests/general/test_generate_schema_usage.py](tests/general/test_generate_schema_usage.py)
- [tests/test_source_sibling_selector.py](tests/test_source_sibling_selector.py)

</details>



## Purpose and Scope

This page documents the LLM-powered extraction system in Crawl4AI, which uses Language Learning Models to extract structured data from web content. The `LLMExtractionStrategy` class [crawl4ai/extraction_strategy.py:561-929]() leverages AI to understand and extract information based on schemas or natural language instructions, supporting multiple LLM providers and intelligent content chunking for large documents.

For non-LLM extraction approaches, see **CSS and XPath Extraction (5.2)** for selector-based strategies or **Semantic Extraction (5.3)** for embedding-based clustering. For table-specific extraction, see **Table Extraction (5.4)**.

---

## System Overview

The LLM extraction system transforms unstructured web content into structured data using AI. It consists of three primary components: the `LLMExtractionStrategy` that orchestrates extraction, the `LLMConfig` [crawl4ai/types.py:42-42]() that manages provider settings, and an intelligent chunking system that handles large content [crawl4ai/utils.py:76-160]().

### LLM Extraction Pipeline
The following diagram illustrates the flow from raw web content to structured JSON using LLM strategies.

Title: LLM Extraction Pipeline Flow
```mermaid
graph TB
    subgraph "Input_Sources"
        HTML["HTML_Content"]
        Markdown["Markdown_Content"]
        FitMD["Fit_Markdown_Filtered"]
    end
    
    subgraph "LLMExtractionStrategy_Core"
        InputFormat["input_format_selector<br/>markdown|html|fit_markdown"]
        ExtractionType["extraction_type<br/>block|schema|inferred_schema"]
        Chunking["chunk_documents<br/>chunk_token_threshold"]
        Schema["Pydantic_Schema<br/>or_Dict"]
        Instruction["Custom_Instructions<br/>str"]
    end
    
    subgraph "LLMConfig_Management"
        Provider["provider_string<br/>openai/gpt-4o_etc"]
        APIToken["api_token"]
        BaseURL["base_url<br/>custom_endpoints"]
        Backoff["perform_completion_with_backoff"]
        ExtraArgs["extra_args<br/>temperature_max_tokens"]
    end
    
    subgraph "LLM_Providers_via_LiteLLM"
        OpenAI["OpenAI<br/>gpt-4o_mini"]
        Anthropic["Anthropic<br/>claude-3-*"]
        Ollama["Ollama<br/>Local_Models"]
        Groq["Groq<br/>Fast_Inference"]
        Others["Google_Deepseek_etc"]
    end
    
    subgraph "Output_Result"
        JSONOutput["Extracted_JSON<br/>List_Dict"]
        TokenStats["TokenUsage<br/>prompt_completion_tokens"]
    end
    
    HTML --> InputFormat
    Markdown --> InputFormat
    FitMD --> InputFormat
    
    InputFormat --> ExtractionType
    Schema --> ExtractionType
    Instruction --> ExtractionType
    ExtractionType --> Chunking
    
    Chunking --> Provider
    Provider --> OpenAI
    Provider --> Anthropic
    Provider --> Ollama
    Provider --> Groq
    Provider --> Others
    
    APIToken --> Provider
    BaseURL --> Provider
    Backoff --> Provider
    ExtraArgs --> Provider
    
    OpenAI --> JSONOutput
    Anthropic --> JSONOutput
    Ollama --> JSONOutput
    Groq --> JSONOutput
    Others --> JSONOutput
    
    Provider --> TokenStats
```

**Sources:** [crawl4ai/extraction_strategy.py:561-929](), [crawl4ai/config.py:7-40](), [crawl4ai/utils.py:76-160](), [docs/md_v2/extraction/llm-strategies.md:41-47]()

---

## Core Components

### LLMExtractionStrategy Class

The `LLMExtractionStrategy` class [crawl4ai/extraction_strategy.py:561-929]() is the main interface for LLM-based extraction. It inherits from `ExtractionStrategy` [crawl4ai/extraction_strategy.py:87-148]() and implements both synchronous and asynchronous extraction methods.

### Class Relationship Diagram
This diagram maps the code entities involved in the extraction process.

Title: Extraction Strategy Class Hierarchy
```mermaid
classDiagram
    class ExtractionStrategy {
        <<abstract>>
        +input_format: str
        +verbose: bool
        +extract(url, html, **kwargs) List~Dict~
        +run(url, sections, **kwargs) List~Dict~
        +arun(url, sections, **kwargs) List~Dict~
    }
    
    class LLMExtractionStrategy {
        +llm_config: LLMConfig
        +schema: Optional~Dict~
        +instruction: str
        +extraction_type: str
        +chunking_strategy: ChunkingStrategy
        +chunk_token_threshold: int
        +overlap_rate: float
        +apply_chunking: bool
        +extra_args: Dict
        -token_usage_: TokenUsage
        +extract(url, html, **kwargs) List~Dict~
        -_perform_extraction(url, sections) List~Dict~
        -_aperform_extraction_with_llm(url, sections) List~Dict~
    }
    
    class LLMConfig {
        +provider: str
        +api_token: str
        +base_url: str
        +temperature: float
        +max_tokens: int
        +backoff_base_delay: int
        +backoff_max_attempts: int
    }
    
    class ChunkingStrategy {
        <<abstract>>
        +chunk(text) List~str~
    }
    
    class RegexChunking {
        +patterns: List~str~
        +chunk(text) List~str~
    }
    
    ExtractionStrategy <|-- LLMExtractionStrategy
    LLMExtractionStrategy --> LLMConfig
    LLMExtractionStrategy --> ChunkingStrategy
    ChunkingStrategy <|-- RegexChunking
```

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `llm_config` | `LLMConfig` | Configuration for LLM provider and parameters [crawl4ai/types.py:42-42]() |
| `schema` | `Optional[Dict]` | Pydantic model schema for structured extraction [crawl4ai/extraction_strategy.py:575-575]() |
| `instruction` | `str` | Natural language instructions for extraction [crawl4ai/extraction_strategy.py:576-576]() |
| `extraction_type` | `str` | Mode: `"block"`, `"schema"`, or `"inferred_schema"` [crawl4ai/extraction_strategy.py:577-577]() |
| `input_format` | `str` | Content format: `"markdown"`, `"html"`, or `"fit_markdown"` [crawl4ai/extraction_strategy.py:569-569]() |
| `chunk_token_threshold` | `int` | Maximum tokens per chunk (default: 4000) [docs/md_v2/api/strategies.md:27-27]() |
| `apply_chunking` | `bool` | Whether to chunk large content [crawl4ai/extraction_strategy.py:583-583]() |

**Sources:** [crawl4ai/extraction_strategy.py:561-650](), [docs/md_v2/api/strategies.md:11-37](), [docs/md_v2/extraction/llm-strategies.md:57-74]()

---

### LLMConfig and Provider Support

The `LLMConfig` manages LLM provider configuration. Crawl4AI supports a wide range of providers through LiteLLM.

**Default Provider Configuration:**
The system defines default models and their corresponding environment variables in `config.py` [crawl4ai/config.py:11-39]().

| Provider Prefix | Environment Variable | Default Model |
|-----------------|----------------------|---------------|
| `openai` | `OPENAI_API_KEY` | `openai/gpt-4o` |
| `anthropic` | `ANTHROPIC_API_KEY` | `anthropic/claude-3-5-sonnet...` |
| `groq` | `GROQ_API_KEY` | `groq/llama3-70b-8192` |
| `gemini` | `GEMINI_API_KEY` | `gemini/gemini-2.0-flash` |
| `deepseek` | `DEEPSEEK_API_KEY` | `deepseek/deepseek-chat` |
| `ollama` | N/A | `ollama/llama3` |

**Sources:** [crawl4ai/config.py:1-39](), [docs/md_v2/extraction/llm-strategies.md:21-35](), [crawl4ai/types.py:42-42]()

---

## Extraction Types

The LLM extraction system supports three distinct extraction modes [crawl4ai/extraction_strategy.py:691-803]().

### 1. Block Extraction (`extraction_type="block"`)
Used for free-form extraction without a strict schema. It uses the `PROMPT_EXTRACT_BLOCKS` [crawl4ai/prompts.py:1-49]() or `PROMPT_EXTRACT_BLOCKS_WITH_INSTRUCTION` [crawl4ai/prompts.py:51-106]() templates. The model returns semantically relevant blocks with tags and content.

### 2. Schema Extraction (`extraction_type="schema"`)
Requires a Pydantic schema or JSON schema dictionary. It uses `PROMPT_EXTRACT_SCHEMA_WITH_INSTRUCTION` [crawl4ai/prompts.py:108-143]() to ensure the LLM follows a specific data structure. This is the recommended approach for structured data [docs/md_v2/extraction/llm-strategies.md:53-53]().

### 3. Inferred Schema (`extraction_type="inferred_schema"`)
Uses `PROMPT_EXTRACT_INFERRED_SCHEMA` [crawl4ai/prompts.py:145-152]() to let the LLM determine the most appropriate schema based on the content structure (repetitive items vs single content) and provided instructions.

**Sources:** [crawl4ai/extraction_strategy.py:691-803](), [crawl4ai/prompts.py:1-152](), [docs/md_v2/extraction/llm-strategies.md:48-54]()

---

## Chunking and Token Management

Large documents are split into manageable sections using `chunk_documents` [crawl4ai/utils.py:76-161]() and `merge_chunks` [crawl4ai/utils.py:162-209]().

### Intelligent Chunking Flow
This diagram shows how the system bridges natural language text into processed code chunks for the LLM.

Title: Content Chunking and Processing Flow
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        RawText["Raw_Web_Content<br/>Markdown/HTML"]
    end
    
    subgraph "Code_Entity_Space"
        ChunkFn["utils.py:<br/>chunk_documents"]
        MergeFn["utils.py:<br/>merge_chunks"]
        Threshold["chunk_token_threshold<br/>(4000)"]
        Overlap["overlap_rate<br/>(0.1)"]
    end
    
    subgraph "LLM_Execution_Space"
        Strategy["LLMExtractionStrategy._perform_extraction"]
        Completion["aperform_completion_with_backoff"]
    end
    
    RawText --> ChunkFn
    Threshold --> ChunkFn
    Overlap --> ChunkFn
    ChunkFn --> MergeFn
    MergeFn --> Strategy
    Strategy --> Completion
```

**Chunking Parameters [docs/md_v2/api/strategies.md:27-30]():**
- `chunk_token_threshold`: Maximum tokens per chunk (default: 4000).
- `overlap_rate`: Overlap ratio between adjacent chunks (default: 0.1).
- `word_token_rate`: Word to token conversion rate (default: 0.75).

**Sources:** [crawl4ai/utils.py:76-209](), [docs/md_v2/api/strategies.md:26-30](), [crawl4ai/extraction_strategy.py:804-929](), [docs/md_v2/extraction/llm-strategies.md:65-67]()

---

## Usage Examples

### Schema-Based Extraction with Pydantic
This pattern uses a Pydantic model to define the expected structure [docs/examples/llm_extraction_openai_pricing.py:9-40]().

```python
from pydantic import BaseModel, Field
from crawl4ai import LLMExtractionStrategy, LLMConfig

class OpenAIModelFee(BaseModel):
    model_name: str = Field(..., description="Name of the OpenAI model.")
    input_fee: str = Field(..., description="Fee for input token.")
    output_fee: str = Field(..., description="Fee for output token.")

strategy = LLMExtractionStrategy(
    llm_config=LLMConfig(provider="openai/gpt-4o", api_token=os.getenv("OPENAI_API_KEY")),
    schema=OpenAIModelFee.model_json_schema(),
    extraction_type="schema",
    instruction="Extract all model names along with their fees for input and output tokens."
)
```

### Accessing Token Usage
The `LLMExtractionStrategy` tracks usage through a `TokenUsage` object [crawl4ai/models.py:21-21]().

```python
# After running extraction
llm_strategy.show_usage() 
# This prints token usage stats per chunk and total.
```

**Sources:** [docs/examples/llm_extraction_openai_pricing.py:9-40](), [docs/md_v2/extraction/llm-strategies.md:107-147](), [crawl4ai/extraction_strategy.py:910-929]()

---

## Advanced Configuration

### Retry Logic and Backoff
The system uses `aperform_completion_with_backoff` [tests/general/test_generate_schema_usage.py:25-25]() to handle rate limits or transient API failures. It implements exponential backoff based on parameters defined in `LLMConfig`.

### Dynamic Schema Generation
`JsonCssExtractionStrategy` provides a utility `generate_schema` [docs/md_v2/core/quickstart.md:137-146]() that uses an LLM to generate a reusable CSS extraction schema from a sample of HTML, allowing for fast, LLM-free subsequent extractions.

**Sources:** [tests/general/test_generate_schema_usage.py:25-25](), [docs/md_v2/core/quickstart.md:127-150](), [docs/md_v2/extraction/llm-strategies.md:72-72]()

---

# Page: CSS and XPath Extraction

# CSS and XPath Extraction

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



This page documents selector-based extraction strategies in Crawl4AI: `JsonCssExtractionStrategy` and `JsonXPathExtractionStrategy`. These strategies enable fast, deterministic extraction of structured data from HTML using CSS selectors or XPath expressions without requiring LLM calls.

**Scope**: This page covers schema definition, selector syntax, field types, sibling navigation via the `source` parameter, and integration with the crawler. For AI-powered extraction, see [5.1 LLM-Powered Extraction](). For semantic similarity-based extraction, see [5.3 Semantic Extraction]().

**When to use CSS/XPath extraction**:
- You know the exact DOM structure of target pages [docs/md_v2/extraction/no-llm-strategies.md:21-29]().
- You need deterministic, repeatable results [docs/md_v2/extraction/no-llm-strategies.md:10-15]().
- You want maximum performance with no API costs or latency [docs/md_v2/extraction/no-llm-strategies.md:10-15]().
- You're extracting tabular or list-based data with consistent markup [docs/md_v2/extraction/no-llm-strategies.md:21-29]().

---

## Architecture Overview

### Core Classes

The selector-based extraction system consists of strategy classes that implement the `ExtractionStrategy` abstract base class [crawl4ai/extraction_strategy.py:86-103]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        ExtractionStrategy["ExtractionStrategy<br/>(crawl4ai/extraction_strategy.py)"]
        JsonCssExtractionStrategy["JsonCssExtractionStrategy<br/>(crawl4ai/extraction_strategy.py)"]
        JsonXPathExtractionStrategy["JsonXPathExtractionStrategy<br/>(crawl4ai/extraction_strategy.py)"]
        
        ExtractionStrategy --> JsonCssExtractionStrategy
        ExtractionStrategy --> JsonXPathExtractionStrategy
        
        Schema["Schema Dictionary<br/>{name, baseSelector, fields}"]
        Schema --> JsonCssExtractionStrategy
        Schema --> JsonXPathExtractionStrategy
        
        CrawlerRunConfig["CrawlerRunConfig<br/>(crawl4ai/models.py)"]
        CrawlerRunConfig -->|"extraction_strategy"| JsonCssExtractionStrategy
        
        AsyncWebCrawler["AsyncWebCrawler<br/>(crawl4ai/async_webcrawler.py)"]
        AsyncWebCrawler -->|"uses"| CrawlerRunConfig
    end
```

**Sources**: [crawl4ai/extraction_strategy.py:86-103](), [crawl4ai/extraction_strategy.py:631-635](), [crawl4ai/extraction_strategy.py:851-855](), [docs/md_v2/core/quickstart.md:63-75]()

---

## Extraction Pipeline

The CSS/XPath extraction process follows a multi-stage pipeline. The strategy typically processes sections of text in parallel using a `ThreadPoolExecutor` [crawl4ai/extraction_strategy.py:117-132]().

### Data Flow Diagram

```mermaid
graph TB
    subgraph "Natural Language Space"
        Input["HTML Content<br/>(Raw or Cleaned)"]
        BaseSelection["Identify Repeated Containers"]
        FieldExtraction["Extract Specific Data Points"]
        Output["Structured JSON List"]
    end

    subgraph "Code Entity Space"
        Input --> lxml_parse["lxml.html.fromstring()"]
        lxml_parse --> base_elements["tree.xpath(baseSelector)"]
        base_elements --> loop["Iterate Elements"]
        loop --> extract_method["_extract_from_single_element()"]
        extract_method --> Output
    end
    
    Schema["Schema Definition"]
    Schema -.->|"defines"| base_elements
    Schema -.->|"defines"| extract_method
```

**Sources**: [crawl4ai/extraction_strategy.py:117-132](), [crawl4ai/extraction_strategy.py:681-700](), [crawl4ai/extraction_strategy.py:801-840]()

---

## Schema Definition

### Schema Structure

A schema is a dictionary defining how to locate and extract data. It is passed to the constructor of the extraction strategy [crawl4ai/extraction_strategy.py:631-645]().

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `name` | `str` | Yes | Descriptive name for the extraction schema [docs/md_v2/api/strategies.md:113-113]() |
| `baseSelector` | `str` | Yes | CSS/XPath selector to locate container elements [docs/md_v2/api/strategies.md:114-114]() |
| `fields` | `List[Dict]` | Yes | List of field definitions for data extraction [docs/md_v2/api/strategies.md:115-115]() |

### Field Definition

Each field in the `fields` array defines a single piece of data to capture:

| Property | Type | Required | Description | Default |
|----------|------|----------|-------------|---------|
| `name` | `str` | Yes | Key name in output JSON | - |
| `selector` | `str` | Yes | CSS/XPath selector relative to base element | - |
| `type` | `str` | No | `text`, `attribute`, `html`, `regex` | `text` |
| `attribute` | `str` | Conditional | Attribute name when `type="attribute"` | - |
| `source` | `str` | No | Navigate to sibling first (e.g. `+ tr`) | `None` |
| `default` | `Any` | No | Default value if selector matches nothing | `None` |
| `transform` | `str` | No | Post-extraction: `lowercase`, `uppercase`, `strip` | - |

**Sources**: [docs/md_v2/api/strategies.md:112-127](), [crawl4ai/extraction_strategy.py:631-680](), [docs/md_v2/extraction/no-llm-strategies.md:45-60]()

---

## Strategy Classes

### JsonCssExtractionStrategy

Uses CSS selectors for element matching. It utilizes `lxml` for parsing and internal CSS-to-XPath translation [crawl4ai/extraction_strategy.py:631-640]().

**Key Features**:
- **Base Selector**: Identifies repeated items (e.g., rows in a table, cards in a grid) [docs/md_v2/extraction/no-llm-strategies.md:95-100]().
- **Sibling Data (`source`)**: Can look for data in adjacent elements using CSS sibling selectors like `+ tr` [tests/test_source_sibling_selector.py:55-67]().
- **Field Types**: Supports `text`, `attribute`, `html`, and `regex` [crawl4ai/extraction_strategy.py:701-745]().

**Sources**: [crawl4ai/extraction_strategy.py:631-850](), [docs/md_v2/extraction/no-llm-strategies.md:35-91](), [tests/test_source_sibling_selector.py:48-67]()

### JsonXPathExtractionStrategy

Uses XPath expressions for element matching. XPath is more powerful than CSS, allowing for parent navigation and complex attribute filtering [crawl4ai/extraction_strategy.py:851-860]().

**Advantages**:
- **Axis Navigation**: Can select parents or siblings using `.//..` or `following-sibling::` [docs/md_v2/extraction/no-llm-strategies.md:131-147]().
- **Text Matching**: Can filter elements based on their inner text content using `contains(text(), '...')` [tests/test_source_sibling_selector.py:177-177]().
- **Raw HTML Support**: Works well with the `raw://` URL scheme for testing [docs/md_v2/extraction/no-llm-strategies.md:104-182]().

**Sources**: [crawl4ai/extraction_strategy.py:851-950](), [docs/md_v2/extraction/no-llm-strategies.md:104-182](), [tests/test_source_sibling_selector.py:166-180]()

---

## Automated Schema Generation

Crawl4AI provides a utility to generate these schemas automatically using an LLM. The `generate_schema` method (often invoked through the strategy class) takes HTML and an optional instruction to produce the required JSON schema [docs/md_v2/core/quickstart.md:137-140]().

**Logic**:
1. Pass sample HTML and instructions to an LLM via `LLMConfig` [docs/md_v2/core/quickstart.md:139-140]().
2. The LLM identifies the repeated structure (`baseSelector`) and maps requested data points to specific selectors (`fields`).
3. The resulting schema can be used for fast, repeated, LLM-free extractions [docs/md_v2/core/quickstart.md:148-150]().

**Sources**: [docs/md_v2/core/quickstart.md:127-150](), [crawl4ai/extraction_strategy.py:9-9]()

---

## Integration with AsyncWebCrawler

Extraction strategies are passed to the crawler via the `CrawlerRunConfig` [docs/md_v2/extraction/no-llm-strategies.md:70-71]().

```python
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, JsonCssExtractionStrategy

schema = {
    "name": "Crypto Prices",
    "baseSelector": "div.crypto-row",
    "fields": [
        {"name": "coin", "selector": "h2", "type": "text"},
        {"name": "price", "selector": "span.price", "type": "text"}
    ]
}

config = CrawlerRunConfig(
    extraction_strategy=JsonCssExtractionStrategy(schema)
)

async with AsyncWebCrawler() as crawler:
    result = await crawler.arun(url="https://example.com", config=config)
    # result.extracted_content contains the JSON string
```

**Sources**: [docs/md_v2/extraction/no-llm-strategies.md:37-91](), [docs/md_v2/core/quickstart.md:177-180]()

---

## Performance and Optimization

### Performance Comparison

| Strategy | Technology | Best For | Overhead |
|----------|------------|----------|----------|
| **CSS** | lxml/cssselect | Simple structures, grids | Low |
| **XPath** | lxml/etree | Complex DOM relationships | Low |
| **LLM** | External APIs | Unstructured text, reasoning | High |

### Optimization Tips
1. **Cache Mode**: Use `CacheMode.BYPASS` during development to see live changes, then `CacheMode.ENABLED` for production speed [docs/md_v2/core/quickstart.md:82-82]().
2. **Raw HTML Testing**: Use the `raw://` scheme to test your selectors against static HTML strings without network overhead [docs/md_v2/extraction/no-llm-strategies.md:155-160]().
3. **JS Execution**: If content is dynamic, use `js_code` or `wait_for` in `CrawlerRunConfig` to ensure the DOM is ready before extraction [docs/md_v2/extraction/no-llm-strategies.md:67-68]().

**Sources**: [docs/md_v2/core/quickstart.md:82-82](), [docs/md_v2/extraction/no-llm-strategies.md:10-17](), [docs/md_v2/extraction/no-llm-strategies.md:155-160]()

---

# Page: Semantic Extraction

# Semantic Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/chunking_strategy.py](crawl4ai/chunking_strategy.py)
- [crawl4ai/config.py](crawl4ai/config.py)
- [crawl4ai/extraction_strategy.py](crawl4ai/extraction_strategy.py)
- [crawl4ai/model_loader.py](crawl4ai/model_loader.py)
- [crawl4ai/utils.py](crawl4ai/utils.py)
- [docs/examples/quickstart.py](docs/examples/quickstart.py)

</details>



## Purpose and Scope

This page documents **semantic extraction** in Crawl4AI, which uses embedding-based similarity and hierarchical clustering to automatically group and categorize content blocks. The `CosineStrategy` class implements this approach for extracting topically coherent chunks from web pages without requiring explicit schemas or CSS selectors.

For structured data extraction using LLMs, see [LLM-Powered Extraction](5.1). For selector-based extraction, see [CSS and XPath Extraction](5.2).

**Sources:** [crawl4ai/extraction_strategy.py:173-473](), [crawl4ai/extraction_strategy.py:87-133]()

---

## Overview

The `CosineStrategy` extraction strategy employs semantic embeddings and unsupervised machine learning to identify and extract meaningful content clusters from web pages. Unlike rule-based strategies that rely on CSS selectors or LLM prompts, semantic extraction:

1.  Converts text chunks into dense vector embeddings.
2.  Measures semantic similarity using cosine distance.
3.  Groups similar content using hierarchical clustering.
4.  Filters clusters by relevance and word count.
5.  Categorizes clusters using a multilabel text classifier.

This approach is particularly useful for extracting content from pages with inconsistent structure, identifying topically similar sections across different URLs, and preprocessing content before LLM-based extraction.

**Sources:** [crawl4ai/extraction_strategy.py:173-192]()

---

## Architecture

### Component Diagram: Semantic Extraction Engine

The following diagram associates the logical components of the semantic extraction system with their specific code entities in `extraction_strategy.py` and `model_loader.py`.

```mermaid
graph TB
    subgraph "CosineStrategy [extraction_strategy.py:173]"
        CS["CosineStrategy Class"]
        
        subgraph "Internal State"
            Tokenizer["self.tokenizer<br/>(from load_HF_embedding_model)"]
            Model["self.model<br/>(from load_HF_embedding_model)"]
            Device["self.device<br/>(from get_device)"]
            NLP["self.nlp<br/>(from load_text_multilabel_classifier)"]
        end
        
        subgraph "Logic Flow"
            Extract["extract()<br/>:403"]
            FilterDocs["filter_documents_embeddings()<br/>:242"]
            GetEmbed["get_embeddings()<br/>:298"]
            HierCluster["hierarchical_clustering()<br/>:353"]
            FilterClust["filter_clusters_by_word_count()<br/>:378"]
        end
    end
    
    subgraph "Model Infrastructure [model_loader.py]"
        GetDev["get_device()<br/>:45"]
        LoadHF["load_HF_embedding_model()<br/>:86"]
        LoadClass["load_text_multilabel_classifier()<br/>:122"]
        CalcBatch["calculate_batch_size()<br/>:25"]
    end
    
    CS --> GetDev
    CS --> LoadHF
    CS --> LoadClass
    CS --> CalcBatch
    
    Extract --> FilterDocs
    FilterDocs --> GetEmbed
    Extract --> GetEmbed
    Extract --> HierCluster
    Extract --> FilterClust
    HierCluster --> GetEmbed
```

**Sources:** [crawl4ai/extraction_strategy.py:173-240](), [crawl4ai/model_loader.py:25-173]()

### Data Flow: From Markdown to Semantic Clusters

This diagram maps the data transformation steps to the functions and external libraries used during the extraction process.

```mermaid
graph LR
    Raw["Input Sections<br/>(List[str])"] --> Filter["filter_documents_embeddings()<br/>:242"]
    
    subgraph "Vector Space Operations"
        Filter --> Embed["get_embeddings()<br/>:298"]
        Embed --> Sim["sklearn.metrics.pairwise<br/>cosine_similarity"]
    end
    
    Sim --> Cluster["hierarchical_clustering()<br/>:353"]
    
    subgraph "Clustering Logic"
        Cluster --> Pdist["scipy.spatial.distance<br/>pdist"]
        Pdist --> Linkage["scipy.cluster.hierarchy<br/>linkage"]
        Linkage --> Fcluster["scipy.cluster.hierarchy<br/>fcluster"]
    end
    
    Fcluster --> Post["filter_clusters_by_word_count()<br/>:378"]
    Post --> Classify["self.nlp()<br/>(Multilabel Classifier)"]
    Classify --> Result["JSON Output<br/>(List[Dict])"]
```

**Sources:** [crawl4ai/extraction_strategy.py:242-473]()

---

## How It Works

### Initialization and Model Loading

The `CosineStrategy` constructor loads two neural models at initialization using the `model_loader` utility.

1.  **Embedding Model**: Converts text to dense vectors. By default, it uses `sentence-transformers/all-MiniLM-L6-v2` via `load_HF_embedding_model()` [crawl4ai/extraction_strategy.py:218]().
2.  **Multilabel Classifier**: Assigns topic categories using the `cardiffnlp/tweet-topic-21-multi` model loaded via `load_text_multilabel_classifier()` [crawl4ai/extraction_strategy.py:220]().

The strategy automatically detects the best available hardware (CUDA, MPS, or CPU) via `get_device()` [crawl4ai/model_loader.py:45-54]() and calculates an optimal batch size for inference via `calculate_batch_size()` [crawl4ai/model_loader.py:25-41]().

**Sources:** [crawl4ai/extraction_strategy.py:194-240](), [crawl4ai/model_loader.py:25-173]()

### Step 1: Semantic Filtering

If a `semantic_filter` (a string of keywords) is provided, the strategy first filters the input documents to keep only those relevant to the filter.

*   **Function**: `filter_documents_embeddings(documents, semantic_filter, at_least_k)` [crawl4ai/extraction_strategy.py:242]().
*   **Logic**: It calculates the cosine similarity between the filter embedding and each document embedding. Only documents exceeding the `sim_threshold` are kept, ensuring at least `at_least_k` documents remain if possible [crawl4ai/extraction_strategy.py:270-290]().

**Sources:** [crawl4ai/extraction_strategy.py:242-296]()

### Step 2: Embedding Generation

The `get_embeddings()` method handles the conversion of text to vectors in batches to optimize memory usage.

*   **Function**: `get_embeddings(sentences, batch_size, bypass_buffer)` [crawl4ai/extraction_strategy.py:298]().
*   **Performance**: It uses `torch.no_grad()` and `model.eval()` to speed up inference and reduce memory footprint [crawl4ai/extraction_strategy.py:320-330](). It performs mean pooling on the token embeddings to produce a single vector per sentence [crawl4ai/extraction_strategy.py:340]().

**Sources:** [crawl4ai/extraction_strategy.py:298-351]()

### Step 3: Hierarchical Clustering

Once embeddings are generated, the strategy groups similar sentences.

*   **Function**: `hierarchical_clustering(sentences, embeddings)` [crawl4ai/extraction_strategy.py:353]().
*   **Method**: It uses Scipy's `linkage` function with the specified `linkage_method` (default: `"ward"`) [crawl4ai/extraction_strategy.py:372]().
*   **Threshold**: The `max_dist` parameter controls the granularity of the clusters. A smaller `max_dist` results in more, smaller clusters [crawl4ai/extraction_strategy.py:373]().

**Sources:** [crawl4ai/extraction_strategy.py:353-377]()

### Step 4: Cluster Filtering and Classification

Finally, clusters are refined and tagged.

1.  **Word Count Filtering**: Clusters with total word counts below `word_count_threshold` are discarded in `filter_clusters_by_word_count()` [crawl4ai/extraction_strategy.py:378]().
2.  **Topic Tagging**: The remaining clusters are passed to `self.nlp()` (the multilabel classifier). Each cluster is assigned tags representing its semantic topics (e.g., "Business", "Tech", "Politics") [crawl4ai/extraction_strategy.py:465-470]().

**Sources:** [crawl4ai/extraction_strategy.py:378-473]()

---

## Configuration Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `semantic_filter` | str | `None` | Keywords to filter documents before clustering. |
| `word_count_threshold` | int | `10` | Minimum words in a cluster to keep it. |
| `max_dist` | float | `0.2` | Threshold for hierarchical clustering (lower = tighter clusters). |
| `linkage_method` | str | `"ward"` | Scipy linkage method: `"ward"`, `"complete"`, `"average"`, `"single"`. |
| `top_k` | int | `3` | Number of top categories to return per cluster. |
| `model_name` | str | `"sentence-transformers/all-MiniLM-L6-v2"` | HuggingFace model for embeddings. |
| `sim_threshold` | float | `0.3` | Minimum similarity for the semantic filter. |

**Sources:** [crawl4ai/extraction_strategy.py:194-213]()

---

## Performance Considerations

The `CosineStrategy` is computationally intensive compared to selector-based strategies.

*   **Batch Sizing**: The `calculate_batch_size` function in `model_loader.py` dynamically adjusts based on system memory:
    *   CPU: 16 [crawl4ai/model_loader.py:28-29]()
    *   MPS (Apple Silicon): 48 (conservative estimate) [crawl4ai/model_loader.py:18-19]()
    *   CUDA (High VRAM > 31GB): 256 [crawl4ai/model_loader.py:32-33]()
    *   CUDA (Low VRAM < 8GB): 32 [crawl4ai/model_loader.py:38-39]()
*   **Complexity**: Hierarchical clustering has a time complexity related to distance matrix calculation and linkage. For very large pages, using `semantic_filter` to reduce the input size is highly recommended [crawl4ai/extraction_strategy.py:242-296]().

**Sources:** [crawl4ai/model_loader.py:25-41](), [crawl4ai/extraction_strategy.py:242-296]()

---

## Usage Example

```python
import asyncio
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
from crawl4ai.extraction_strategy import CosineStrategy

async def main():
    # Configure semantic extraction
    semantic_strategy = CosineStrategy(
        semantic_filter="finance investing stock market",
        word_count_threshold=20,
        max_dist=0.2,
        top_k=2
    )

    config = CrawlerRunConfig(
        extraction_strategy=semantic_strategy,
        cache_mode="bypass"
    )

    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(
            url="https://www.bloomberg.com/markets",
            config=config
        )
        
        if result.success:
            # The extracted content is a JSON string of clusters
            import json
            clusters = json.loads(result.extracted_content)
            for cluster in clusters:
                print(f"Tags: {cluster['tags']}")
                print(f"Content: {cluster['content'][:100]}...")

if __name__ == "__main__":
    asyncio.run(main())
```

**Sources:** [docs/examples/quickstart.py:194-222](), [crawl4ai/extraction_strategy.py:403-473]()

---

# Page: Table Extraction

# Table Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/table_extraction.py](crawl4ai/table_extraction.py)
- [docs/examples/llm_table_extraction_example.py](docs/examples/llm_table_extraction_example.py)
- [docs/examples/table_extraction_example.py](docs/examples/table_extraction_example.py)
- [docs/md_v2/core/table_extraction.md](docs/md_v2/core/table_extraction.md)
- [docs/md_v2/migration/table_extraction_v073.md](docs/md_v2/migration/table_extraction_v073.md)
- [tests/test_llm_simple_url.py](tests/test_llm_simple_url.py)

</details>



## Purpose and Scope

This document covers table extraction strategies in Crawl4AI, focusing on both the standard heuristic-based extraction and the advanced `LLMTableExtraction` strategy. The system is designed to handle everything from simple data tables to complex, massive structures with thousands of rows that exceed LLM context limits.

Key capabilities include:
1.  **Strategy Pattern Architecture**: A pluggable system for table detection and extraction [crawl4ai/table_extraction.py:21-27]().
2.  **Heuristic Scoring**: Automatic detection of "data tables" vs. "layout tables" using a multi-factor scoring system [crawl4ai/table_extraction.py:132-189]().
3.  **LLM-Powered Extraction**: Intelligent processing of complex tables (rowspan, colspan, nested) using Large Language Models [crawl4ai/table_extraction.py:346-355]().
4.  **Smart Chunking**: Automatic splitting of large tables with row overlap to maintain data integrity across LLM calls [crawl4ai/table_extraction.py:440-480]().

Sources: [crawl4ai/table_extraction.py:1-27](), [docs/md_v2/core/table_extraction.md:1-18]()

---

## Table Extraction Architecture

The table extraction system operates as a specialized component within the content processing pipeline. It can be explicitly configured via `CrawlerRunConfig` [crawl4ai/async_configs.py:115-125]().

**Diagram: Table Extraction Logic Flow**

```mermaid
graph TD
    subgraph "ConfigurationSpace"
        CRC["CrawlerRunConfig"]
        TES["TableExtractionStrategy"]
        DTE["DefaultTableExtraction"]
        LTE["LLMTableExtraction"]
        NTE["NoTableExtraction"]
    end

    subgraph "ExecutionSpace"
        ARUN["AsyncWebCrawler.arun()"]
        SCRAPE["LXMLWebScrapingStrategy"]
        EXTRACT["TableExtractionStrategy.extract_tables()"]
    end

    subgraph "DataModel"
        TABLES["CrawlResult.tables"]
    end

    CRC -->|contains| TES
    TES <|-- DTE
    TES <|-- LTE
    TES <|-- NTE

    ARUN --> SCRAPE
    SCRAPE -->|calls| EXTRACT
    TES -->|implements| EXTRACT
    EXTRACT -->|populates| TABLES
```
Sources: [crawl4ai/table_extraction.py:21-27](), [docs/md_v2/migration/table_extraction_v073.md:180-204](), [crawl4ai/table_extraction.py:66-73]()

---

## Standard Extraction: DefaultTableExtraction

The `DefaultTableExtraction` strategy is the workhorse of Crawl4AI. It uses a scoring algorithm to identify valid data tables and preserves structural elements like `colspan` and `rowspan` without requiring an LLM [crawl4ai/table_extraction.py:66-73]().

### The Scoring System
To distinguish between data tables and tables used for page layout, the strategy evaluates several factors [crawl4ai/table_extraction.py:132-189]():

| Factor | Score Impact | Reason |
| :--- | :--- | :--- |
| `<thead>` presence | +2 | Semantic structure indicator [crawl4ai/table_extraction.py:146-149]() |
| `<th>` elements | +2 | Explicit header cells [crawl4ai/table_extraction.py:154-159]() |
| Consistent Column Count | +2 | Regular data structure (low variance) [crawl4ai/table_extraction.py:174-179]() |
| `<caption>` element | +2 | Descriptive metadata [crawl4ai/table_extraction.py:182-183]() |
| Nested `<table>` | -3 | Usually indicates layout/formatting [crawl4ai/table_extraction.py:161-162]() |
| `role="presentation"` | -3 | Explicitly marked as non-data [crawl4ai/table_extraction.py:165-167]() |

### Configuration
```python
from crawl4ai import DefaultTableExtraction, CrawlerRunConfig

strategy = DefaultTableExtraction(
    table_score_threshold=7,  # Minimum score to be considered a data table
    min_rows=3,               # Filter out small tables
    min_cols=2,               # Filter out narrow tables
    verbose=True
)

config = CrawlerRunConfig(table_extraction=strategy)
```
Sources: [crawl4ai/table_extraction.py:66-89](), [docs/md_v2/core/table_extraction.md:110-128]()

---

## Advanced Extraction: LLMTableExtraction

`LLMTableExtraction` is used for tables where structural complexity (nested tables, irregular merged cells) prevents standard parsers from working correctly [crawl4ai/table_extraction.py:346-355]().

### Intelligent Chunking Mechanism
When a table is too large for an LLM's context window, `LLMTableExtraction` performs the following steps:
1.  **Token Estimation**: Uses `tiktoken` to estimate the table's token count [crawl4ai/table_extraction.py:18, 440-450]().
2.  **Row-Based Splitting**: If tokens > `chunk_token_threshold`, the table is split into row-based chunks [crawl4ai/table_extraction.py:460-470]().
3.  **Context Preservation**: Adds `overlap_threshold` rows from the previous chunk to the current one to ensure the LLM understands the sequence [crawl4ai/table_extraction.py:475-485]().
4.  **Parallel Processing**: Chunks are sent to the LLM in parallel using a `ThreadPoolExecutor` for efficiency [crawl4ai/table_extraction.py:16, 530-545]().

**Diagram: LLM Chunking and Reconstruction**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UI["Complex Web Table (HTML)"]
    end

    subgraph "CodeEntitySpace"
        LTE["LLMTableExtraction"]
        CHUNKER["_chunk_table"]
        COMPLETION["perform_completion_with_backoff"]
        MERGER["_merge_results"]
        DEDUP["_deduplicate_rows"]
    end

    UI --> LTE
    LTE --> CHUNKER
    CHUNKER -->|"Chunk 1...N"| COMPLETION
    COMPLETION --> MERGER
    MERGER --> DEDUP
    DEDUP -->|"List[Dict]"| OUT["Final result.tables"]
```
Sources: [crawl4ai/table_extraction.py:346-380](), [crawl4ai/table_extraction.py:530-560](), [docs/examples/llm_table_extraction_example.py:44-53](), [crawl4ai/utils.py:14]()

---

## Implementation Details

### Strategy Interface
All table strategies must implement the `TableExtractionStrategy` abstract base class [crawl4ai/table_extraction.py:21-56]():

```python
class TableExtractionStrategy(ABC):
    @abstractmethod
    def extract_tables(self, element: etree.Element, **kwargs) -> List[Dict[str, Any]]:
        """
        Returns a list of dicts:
        {
            "headers": List[str],
            "rows": List[List[Any]],
            "metadata": Dict,
            "caption": str
        }
        """
        pass
```

### LLMTableExtraction Parameters
| Parameter | Default | Description |
| :--- | :--- | :--- |
| `llm_config` | Required | `LLMConfig` object with provider/token [crawl4ai/types.py:13]() |
| `chunk_token_threshold` | 5000 | Max tokens per LLM request [crawl4ai/table_extraction.py:365]() |
| `min_rows_per_chunk` | 10 | Minimum rows to process in a single chunk [crawl4ai/table_extraction.py:366]() |
| `max_parallel_chunks` | 5 | Max concurrent LLM requests [crawl4ai/table_extraction.py:367]() |

Sources: [crawl4ai/table_extraction.py:346-375](), [tests/test_llm_simple_url.py:42-54]()

---

## Usage Example: Complex Wikipedia Table

This example demonstrates using the LLM strategy to handle a large Wikipedia table with significant merged cells.

```python
import asyncio
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, LLMConfig, LLMTableExtraction

async def main():
    llm_config = LLMConfig(
        provider="openai/gpt-4o-mini",
        api_token="your_api_key"
    )

    table_strategy = LLMTableExtraction(
        llm_config=llm_config,
        enable_chunking=True,
        chunk_token_threshold=4000,
        max_parallel_chunks=3
    )

    config = CrawlerRunConfig(table_extraction=table_strategy)

    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(
            url="https://en.wikipedia.org/wiki/List_of_chemical_elements",
            config=config
        )
        
        if result.success and result.tables:
            for table in result.tables:
                print(f"Extracted Table: {table['headers']}")
                print(f"Row Count: {len(table['rows'])}")

if __name__ == "__main__":
    asyncio.run(main())
```
Sources: [docs/examples/llm_table_extraction_example.py:31-66](), [tests/test_llm_simple_url.py:39-67]()

---

# Page: Multi-URL Crawling

# Multi-URL Crawling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/async_dispatcher.py](crawl4ai/async_dispatcher.py)
- [deploy/docker/c4ai-doc-context.md](deploy/docker/c4ai-doc-context.md)
- [docs/examples/demo_multi_config_clean.py](docs/examples/demo_multi_config_clean.py)
- [docs/md_v2/advanced/multi-url-crawling.md](docs/md_v2/advanced/multi-url-crawling.md)
- [docs/md_v2/api/arun.md](docs/md_v2/api/arun.md)
- [docs/md_v2/api/arun_many.md](docs/md_v2/api/arun_many.md)
- [docs/md_v2/api/async-webcrawler.md](docs/md_v2/api/async-webcrawler.md)
- [docs/md_v2/api/crawl-result.md](docs/md_v2/api/crawl-result.md)
- [docs/md_v2/core/cache-modes.md](docs/md_v2/core/cache-modes.md)
- [docs/md_v2/core/local-files.md](docs/md_v2/core/local-files.md)
- [tests/test_memory_macos.py](tests/test_memory_macos.py)
- [tests/test_multi_config.py](tests/test_multi_config.py)

</details>



Multi-URL crawling enables processing multiple web pages efficiently through concurrent execution, intelligent resource management, and URL-specific configuration selection. This system allows crawling hundreds or thousands of URLs with automatic rate limiting, memory-aware dispatching, and per-URL customization.

For single-page crawling, see [AsyncWebCrawler](#2.1). For configuration options, see [Configuration System](#2.3).

---

## Overview

The `arun_many()` method provides batch crawling capabilities with:

- **Concurrent Execution**: Process multiple URLs simultaneously with configurable limits [crawl4ai/async_webcrawler.py:1605-1615]().
- **Intelligent Dispatching**: Memory-adaptive or semaphore-based concurrency control [crawl4ai/async_dispatcher.py:148-260]().
- **URL Pattern Matching**: Apply different configurations based on URL patterns using `is_match` logic [crawl4ai/async_configs.py:165-195]().
- **Streaming Support**: Process results as they complete using `AsyncGenerator` [crawl4ai/async_webcrawler.py:1617-1625]().
- **Rate Limiting**: Automatic delays and exponential backoff for 429/503 responses [crawl4ai/async_dispatcher.py:28-85]().
- **Resource Monitoring**: Track memory usage and adapt concurrency dynamically [crawl4ai/async_dispatcher.py:175-210]().

Sources: [crawl4ai/async_webcrawler.py:1600-1650](), [docs/md_v2/advanced/multi-url-crawling.md:1-20]()

---

## Basic Multi-URL Crawling

### Function Signature

The `arun_many()` method in `AsyncWebCrawler` accepts a list of URLs and returns either a list of `CrawlResult` objects or an async generator for streaming [crawl4ai/async_webcrawler.py:1605-1615]():

```python
async def arun_many(
    self,
    urls: List[str],
    config: Optional[Union[CrawlerRunConfig, List[CrawlerRunConfig]]] = None,
    dispatcher: Optional[BaseDispatcher] = None,
    **kwargs
) -> Union[List[CrawlResult], AsyncGenerator[CrawlResult, None]]:
```

Sources: [crawl4ai/async_webcrawler.py:1605-1615](), [crawl4ai/types.py:62-62](), [docs/md_v2/api/arun_many.md:8-25]()

### Simple Batch Crawling

The most basic usage applies a single configuration to all URLs. If no dispatcher is provided, a default `MemoryAdaptiveDispatcher` is used [crawl4ai/async_webcrawler.py:1645-1655]().

```python
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, CacheMode

async with AsyncWebCrawler() as crawler:
    results = await crawler.arun_many(
        urls=["https://site1.com", "https://site2.com"],
        config=CrawlerRunConfig(cache_mode=CacheMode.BYPASS)
    )
```

Sources: [docs/md_v2/api/arun_many.md:53-65](), [crawl4ai/async_webcrawler.py:1640-1660]()

### System Architecture

The following diagram illustrates how `arun_many` coordinates between dispatchers, rate limiters, and the core crawling strategy.

```mermaid
graph TB
    subgraph "Entry Point"
        arun_many["AsyncWebCrawler.arun_many()"]
    end
    
    subgraph "Configuration Selection"
        select_config["BaseDispatcher.select_config()"]
        config_match["CrawlerRunConfig.is_match()"]
        
        arun_many --> select_config
        select_config --> config_match
    end
    
    subgraph "Dispatcher Layer"
        dispatcher_exec["BaseDispatcher.run_urls()"]
        memory_dispatcher["MemoryAdaptiveDispatcher"]
        semaphore_dispatcher["SemaphoreDispatcher"]
        
        arun_many --> dispatcher_exec
        dispatcher_exec -.-> memory_dispatcher
        dispatcher_exec -.-> semaphore_dispatcher
    end
    
    subgraph "Execution Control"
        rate_limiter["RateLimiter.wait_if_needed()"]
        mem_monitor["MemoryAdaptiveDispatcher._memory_monitor_task()"]
        
        memory_dispatcher --> mem_monitor
        memory_dispatcher --> rate_limiter
        semaphore_dispatcher --> rate_limiter
    end
    
    subgraph "Worker Execution"
        worker["AsyncWebCrawler.arun()"]
        rate_limiter --> worker
    end
    
    subgraph "Result Collection"
        results_queue["asyncio.Queue"]
        worker --> results_queue
        results_queue -->|"stream=True"| async_gen["AsyncGenerator"]
        results_queue -->|"stream=False"| list_res["List[CrawlResult]"]
    end
```

Sources: [crawl4ai/async_webcrawler.py:1605-1700](), [crawl4ai/async_dispatcher.py:89-145](), [crawl4ai/async_dispatcher.py:148-260]()

---

## Dispatchers and Concurrency Control

Dispatchers manage how many URLs are crawled concurrently and when to pause/resume based on system resources.

### Dispatcher Types

#### MemoryAdaptiveDispatcher

This is the default dispatcher. It dynamically adjusts concurrency based on system memory usage [crawl4ai/async_dispatcher.py:148-160](). It tracks `current_memory_percent` using `get_true_memory_usage_percent()` [crawl4ai/async_dispatcher.py:178-178]() and enters `memory_pressure_mode` if thresholds are exceeded [crawl4ai/async_dispatcher.py:181-186]().

For details, see [Dispatchers and Concurrency](#6.1) and [Memory Adaptive Crawling](#6.3).

#### SemaphoreDispatcher

Provides a fixed concurrency limit using an `asyncio.Semaphore` [crawl4ai/async_dispatcher.py:340-355](). It is useful when you want strict control over the number of parallel browser contexts regardless of system load.

For details, see [Dispatchers and Concurrency](#6.1).

### Rate Limiting

The `RateLimiter` class handles domain-specific delays and retries [crawl4ai/async_dispatcher.py:28-40](). It uses `base_delay` for jittered intervals [crawl4ai/async_dispatcher.py:61-61]() and performs exponential backoff when encountering `rate_limit_codes` (default 429, 503) [crawl4ai/async_dispatcher.py:65-85]().

For details, see [Rate Limiting](#6.2).

---

## URL Configuration Matching

`arun_many` can handle a list of `CrawlerRunConfig` objects. The dispatcher uses `select_config` to find the first config where `config.is_match(url)` returns true [crawl4ai/async_dispatcher.py:101-125]().

### Match Modes
- **String Globbing**: Uses `fnmatch` for patterns like `*.pdf` [crawl4ai/async_configs.py:180-185]().
- **Regex**: Matches complex URL structures [crawl4ai/async_configs.py:187-190]().
- **Callable**: Custom functions to determine matching logic [crawl4ai/async_configs.py:192-194]().

For details, see [URL Configuration Matching](#6.4).

---

## Streaming and Batch Modes

Crawl4AI supports processing results as they arrive or waiting for the entire batch.

### Streaming Mode
When `stream=True` is set in `CrawlerRunConfig`, `arun_many` returns an `AsyncGenerator` [crawl4ai/async_webcrawler.py:1617-1625](). This significantly reduces memory footprint for large crawls by not holding all `CrawlResult` objects in memory simultaneously.

### Batch Mode
The default mode collects all results into a list and returns them once the dispatcher finishes all tasks [crawl4ai/async_webcrawler.py:1635-1640]().

For details, see [Streaming and Batch Modes](#6.5).

---

## Code Entity Mapping

The following diagram maps high-level multi-URL concepts to specific classes and methods in the codebase.

```mermaid
classDiagram
    class AsyncWebCrawler {
        +arun_many(urls, config, dispatcher)
        +arun(url, config)
    }
    class BaseDispatcher {
        <<abstract>>
        +run_urls(urls, crawler, config)
        +select_config(url, configs)
    }
    class MemoryAdaptiveDispatcher {
        +memory_threshold_percent
        -_memory_monitor_task()
    }
    class RateLimiter {
        +base_delay
        +wait_if_needed(url)
        +update_delay(url, status_code)
    }
    class CrawlerRunConfig {
        +url_matcher
        +is_match(url)
    }
    
    AsyncWebCrawler --> BaseDispatcher : uses
    BaseDispatcher <|-- MemoryAdaptiveDispatcher
    BaseDispatcher --> RateLimiter : uses
    BaseDispatcher ..> CrawlerRunConfig : selects
```

Sources: [crawl4ai/async_webcrawler.py:1605-1615](), [crawl4ai/async_dispatcher.py:89-145](), [crawl4ai/async_dispatcher.py:148-160](), [crawl4ai/async_configs.py:165-175]()

---

## Performance Impact

Using the `MemoryAdaptiveDispatcher` and `arun_many` provides significant performance benefits:
- **Resource Management**: Prevents system crashes by monitoring memory usage and pausing tasks [crawl4ai/async_dispatcher.py:181-198]().
- **Adaptive Concurrency**: Automatically scales the number of sessions based on system health [crawl4ai/async_dispatcher.py:200-210]().
- **Streaming Efficiency**: Reduces peak memory usage for large URL lists by yielding results immediately [docs/md_v2/api/arun_many.md:40-45]().

Sources: [crawl4ai/async_dispatcher.py:148-210](), [docs/md_v2/advanced/multi-url-crawling.md:13-19]()

---

# Page: Dispatchers and Concurrency

# Dispatchers and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/async_dispatcher.py](crawl4ai/async_dispatcher.py)
- [crawl4ai/legacy/web_crawler.py](crawl4ai/legacy/web_crawler.py)
- [crawl4ai/types.py](crawl4ai/types.py)
- [deploy/docker/c4ai-doc-context.md](deploy/docker/c4ai-doc-context.md)
- [docs/examples/dispatcher_example.py](docs/examples/dispatcher_example.py)
- [docs/examples/scraping_strategies_performance.py](docs/examples/scraping_strategies_performance.py)
- [docs/md_v2/advanced/multi-url-crawling.md](docs/md_v2/advanced/multi-url-crawling.md)
- [docs/md_v2/core/cache-modes.md](docs/md_v2/core/cache-modes.md)
- [docs/md_v2/core/local-files.md](docs/md_v2/core/local-files.md)
- [docs/md_v2/migration/webscraping-strategy-migration.md](docs/md_v2/migration/webscraping-strategy-migration.md)

</details>



This document covers Crawl4AI's dispatcher system for managing concurrent multi-URL crawling operations. Dispatchers control task execution, memory usage, and rate limiting when processing multiple URLs through `AsyncWebCrawler.arun_many()`.

For single-URL crawling patterns, see [AsyncWebCrawler](2.1). For URL-specific configuration matching, see [URL Configuration Matching](6.4). For monitoring crawl operations, see [Monitoring and Performance](10.1).

---

## Overview

Crawl4AI uses dispatchers to manage concurrent execution of crawl tasks across multiple URLs. The dispatcher layer sits between `AsyncWebCrawler.arun_many()` and individual crawl operations, providing:

- **Concurrency control**: Limit simultaneous browser sessions via `max_session_permit` [crawl4ai/async_dispatcher.py:166]().
- **Memory management**: Monitor and respond to system memory pressure using thresholds [crawl4ai/async_dispatcher.py:151-153]().
- **Rate limiting**: Per-domain delays and exponential backoff for 429/503 status codes [crawl4ai/async_dispatcher.py:28-40]().
- **Task prioritization**: Prevent starvation of long-waiting tasks using a `PriorityQueue` [crawl4ai/async_dispatcher.py:170]().
- **Real-time monitoring**: Track task progress and system resources via `CrawlerMonitor` [crawl4ai/async_dispatcher.py:93]().

The dispatcher architecture follows a strategy pattern with two main implementations: `MemoryAdaptiveDispatcher` for dynamic memory-aware concurrency, and `SemaphoreDispatcher` for fixed concurrency limits.

**Sources:** [crawl4ai/async_dispatcher.py:1-20](), [docs/md_v2/advanced/multi-url-crawling.md:1-50]()

---

## Dispatcher Architecture

The following diagram illustrates how user-provided URLs and configurations flow through the dispatcher layer into the execution environment.

**Dispatcher System Overview**
```mermaid
graph TB
    subgraph "User Code Space"
        URLs["List[str] urls"]
        Config["CrawlerRunConfig"]
        Crawler["AsyncWebCrawler"]
    end
    
    subgraph "Code Entity: Dispatcher Layer"
        Base["BaseDispatcher<br/>(crawl4ai/async_dispatcher.py)"]
        Memory["MemoryAdaptiveDispatcher"]
        Semaphore["SemaphoreDispatcher"]
        
        Base --> Memory
        Base --> Semaphore
    end
    
    subgraph "Supporting Components"
        RateLimiter["RateLimiter<br/>(crawl4ai/async_dispatcher.py)"]
        Monitor["CrawlerMonitor<br/>(crawl4ai/components/crawler_monitor.py)"]
        DomainState["DomainState<br/>(crawl4ai/models.py)"]
    end
    
    subgraph "Execution Space"
        TaskQueue["asyncio.PriorityQueue<br/>(MemoryAdaptiveDispatcher.task_queue)"]
        CrawlTasks["asyncio.Task[CrawlerTaskResult]"]
        Results["List[CrawlerTaskResult]<br/>or AsyncGenerator"]
    end
    
    Crawler --> Base
    URLs --> Base
    Config --> Base
    
    Memory --> RateLimiter
    Memory --> Monitor
    Memory --> TaskQueue
    
    Semaphore --> RateLimiter
    Semaphore --> Monitor
    
    RateLimiter --> DomainState
    
    TaskQueue --> CrawlTasks
    CrawlTasks --> Results
```

**Dispatcher Selection Flow**

The dispatcher determines how concurrent tasks are scheduled and executed. `arun_many()` accepts an optional `dispatcher` parameter; if not provided, it defaults to `MemoryAdaptiveDispatcher`.

**Sources:** [crawl4ai/async_dispatcher.py:89-146](), [docs/md_v2/advanced/multi-url-crawling.md:20-50]()

---

## BaseDispatcher Interface

All dispatchers inherit from `BaseDispatcher` [crawl4ai/async_dispatcher.py:89](), which defines the contract for managing concurrent crawl operations:

**Dispatcher Class Hierarchy**
```mermaid
classDiagram
    class BaseDispatcher {
        <<abstract>>
        +crawler: AsyncWebCrawler
        +rate_limiter: Optional[RateLimiter]
        +monitor: Optional[CrawlerMonitor]
        +_domain_last_hit: Dict[str, float]
        +concurrent_sessions: int
        
        +select_config(url, configs) CrawlerRunConfig
        +crawl_url(url, config, task_id, monitor)* CrawlerTaskResult
        +run_urls(urls, crawler, config, monitor)* List[CrawlerTaskResult]
    }
    
    class MemoryAdaptiveDispatcher {
        +memory_threshold_percent: float
        +critical_threshold_percent: float
        +recovery_threshold_percent: float
        +check_interval: float
        +max_session_permit: int
        +fairness_timeout: float
        +task_queue: PriorityQueue
        +memory_pressure_mode: bool
        
        +crawl_url(url, config, task_id, retry_count) CrawlerTaskResult
        +run_urls(urls, crawler, config) List[CrawlerTaskResult]
        +run_urls_stream(urls, crawler, config) AsyncGenerator
        -_memory_monitor_task() None
        -_get_priority_score(wait_time, retry_count) float
        -_update_queue_priorities() None
    }
    
    class SemaphoreDispatcher {
        +max_session_permit: int
        +semaphore: asyncio.Semaphore
        
        +crawl_url(url, config, task_id, monitor) CrawlerTaskResult
        +run_urls(urls, crawler, config, monitor) List[CrawlerTaskResult]
    }
    
    BaseDispatcher <|-- MemoryAdaptiveDispatcher
    BaseDispatcher <|-- SemaphoreDispatcher
```

**Key Methods:**

- **`select_config(url, configs)`**: Matches URL to appropriate `CrawlerRunConfig` using `config.is_match(url)` [crawl4ai/async_dispatcher.py:121](). Returns `None` if no match, causing the URL to be skipped [crawl4ai/async_dispatcher.py:125]().
- **`crawl_url(url, config, task_id, monitor)`**: Abstract method to execute a single crawl operation, applying rate limiting and tracking metrics.
- **`run_urls(urls, crawler, config, monitor)`**: Orchestrates concurrent execution of all URLs, managing the task queue and returning results [crawl4ai/async_dispatcher.py:138-145]().

**Sources:** [crawl4ai/async_dispatcher.py:89-146]()

---

## RateLimiter

The `RateLimiter` [crawl4ai/async_dispatcher.py:28]() implements per-domain rate limiting with exponential backoff:

**RateLimiter Internal Logic**
```mermaid
graph LR
    subgraph "Code Entity: RateLimiter State"
        Domains["domains: Dict[str, DomainState]"]
    end
    
    subgraph "Code Entity: DomainState (crawl4ai/models.py)"
        LastRequest["last_request_time: float"]
        CurrentDelay["current_delay: float"]
        FailCount["fail_count: int"]
    end
    
    subgraph "RateLimiter Configuration"
        BaseDelay["base_delay: Tuple[float, float]<br/>Default: (1.0, 3.0)"]
        MaxDelay["max_delay: float<br/>Default: 60.0"]
        MaxRetries["max_retries: int<br/>Default: 3"]
        Codes["rate_limit_codes: List[int]<br/>Default: [429, 503]"]
    end
    
    Domains --> LastRequest
    Domains --> CurrentDelay
    Domains --> FailCount
    
    BaseDelay --> CurrentDelay
    MaxDelay --> CurrentDelay
```

**Rate Limiting Flow:**

1. **`wait_if_needed(url)`**: Called before each request [crawl4ai/async_dispatcher.py:45](). Extracts domain from URL, checks `last_request_time`, and sleeps if necessary to enforce `current_delay` [crawl4ai/async_dispatcher.py:57]().
2. **`update_delay(url, status_code)`**: Called after response [crawl4ai/async_dispatcher.py:65](). If `status_code` in `rate_limit_codes`, increments `fail_count` and applies exponential backoff with random jitter [crawl4ai/async_dispatcher.py:75-77]().
3. **Retry limit**: Returns `False` if `fail_count > max_retries` [crawl4ai/async_dispatcher.py:71-72](). On success, it gradually reduces delay [crawl4ai/async_dispatcher.py:80-82]().

**Sources:** [crawl4ai/async_dispatcher.py:28-86](), [docs/md_v2/advanced/multi-url-crawling.md:44-115]()

---

## MemoryAdaptiveDispatcher

The `MemoryAdaptiveDispatcher` [crawl4ai/async_dispatcher.py:148]() dynamically adjusts concurrency based on system memory usage:

**Memory State Machine**
```mermaid
stateDiagram-v2
    [*] --> Normal
    
    Normal: Memory < memory_threshold_percent
    Normal: Greedy task scheduling
    Normal: Fill all available slots
    
    Pressure: Memory >= memory_threshold_percent
    Pressure: Stop starting new tasks
    Pressure: Wait for completion
    
    Critical: Memory >= critical_threshold_percent
    Critical: Requeue active tasks
    Critical: Preserve work
    
    Recovery: Memory <= recovery_threshold_percent
    Recovery: Resume normal operation
    
    Normal --> Pressure: Memory exceeds threshold
    Pressure --> Critical: Memory continues rising
    Pressure --> Recovery: Memory drops
    Critical --> Pressure: Tasks requeued
    Recovery --> Normal: Threshold cleared
```

**Memory State Monitoring:**

The dispatcher runs a background `_memory_monitor_task()` [crawl4ai/async_dispatcher.py:175]() that checks memory every `check_interval` seconds using `get_true_memory_usage_percent()` [crawl4ai/async_dispatcher.py:178]():

- **Normal State**: Greedily fills all `max_session_permit` slots with tasks from the queue.
- **Pressure State** (>= `memory_threshold_percent`): Stops starting new tasks. Sets `memory_pressure_mode = True` [crawl4ai/async_dispatcher.py:183]().
- **Critical State** (>= `critical_threshold_percent`): Triggers logic to potentially requeue or throttle active tasks to prevent system failure [crawl4ai/async_dispatcher.py:152]().
- **Recovery State** (<= `recovery_threshold_percent`): Clears `memory_pressure_mode` and returns to normal scheduling [crawl4ai/async_dispatcher.py:153]().

**Sources:** [crawl4ai/async_dispatcher.py:148-216](), [crawl4ai/async_dispatcher.py:374-469]()

---

## Priority Queue and Anti-Starvation

`MemoryAdaptiveDispatcher` uses `asyncio.PriorityQueue` [crawl4ai/async_dispatcher.py:170]() to manage task ordering based on wait times and retries:

**`_get_priority_score(wait_time, retry_count)`** [crawl4ai/async_dispatcher.py:470]():
- If `wait_time > fairness_timeout` (default 600s): Returns `-wait_time` (negative for higher priority) [crawl4ai/async_dispatcher.py:475]().
- Otherwise: Returns `retry_count` (more retries = lower priority) [crawl4ai/async_dispatcher.py:478]().

**`_update_queue_priorities()`** [crawl4ai/async_dispatcher.py:480]():
- Periodically drains the queue, recalculates priorities based on current wait times, and refills the queue to prevent starvation of older tasks.

**Sources:** [crawl4ai/async_dispatcher.py:170](), [crawl4ai/async_dispatcher.py:470-528]()

---

## Task Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant arun_many
    participant Dispatcher
    participant MemoryMonitor
    participant TaskQueue
    participant CrawlTask
    participant RateLimiter
    participant AsyncWebCrawler
    
    User->>arun_many: urls, config, dispatcher
    arun_many->>Dispatcher: run_urls(urls, crawler, config)
    
    Dispatcher->>MemoryMonitor: Start background task
    
    loop For each URL
        Dispatcher->>TaskQueue: put((priority, (url, task_id, retry_count, enqueue_time)))
    end
    
    loop While queue not empty or tasks active
        MemoryMonitor->>Dispatcher: Update memory_pressure_mode
        
        alt Memory Normal
            Dispatcher->>TaskQueue: get_nowait() (greedy fill slots)
            Dispatcher->>CrawlTask: create_task(crawl_url(...))
        else Memory Pressure
            Dispatcher->>Dispatcher: Wait for task completion
        end
        
        CrawlTask->>RateLimiter: wait_if_needed(url)
        RateLimiter-->>CrawlTask: Sleep if needed
        
        alt Memory Critical
            CrawlTask->>TaskQueue: Requeue with higher priority
            CrawlTask-->>Dispatcher: Placeholder result (requeued)
        else Memory Normal
            CrawlTask->>AsyncWebCrawler: arun(url, config)
            AsyncWebCrawler-->>CrawlTask: CrawlResult
            CrawlTask->>RateLimiter: update_delay(url, status_code)
        end
        
        CrawlTask-->>Dispatcher: CrawlerTaskResult
        Dispatcher->>Dispatcher: Update priorities
    end
    
    Dispatcher->>MemoryMonitor: Stop background task
    Dispatcher-->>arun_many: List[CrawlerTaskResult]
    arun_many-->>User: Results
```

**Sources:** [crawl4ai/async_dispatcher.py:374-469]()

---

## SemaphoreDispatcher

The `SemaphoreDispatcher` provides simpler concurrency control using `asyncio.Semaphore` [docs/md_v2/advanced/multi-url-crawling.md:187]():

- **Fixed concurrency**: Always allows exactly `max_session_permit` (or `semaphore_count`) concurrent tasks, regardless of system memory [docs/examples/dispatcher_example.py:63]().
- **No memory monitoring**: Runs all tasks to completion without adaptive pressure checks.
- **Use Case**: Best for environments with guaranteed resources or when crawling lightweight pages where memory usage is predictable.

**Sources:** [docs/md_v2/advanced/multi-url-crawling.md:187-216](), [docs/examples/dispatcher_example.py:58-72]()

---

## Configuration Parameters Reference

### MemoryAdaptiveDispatcher Constructor

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `memory_threshold_percent` | `float` | `90.0` | Memory % to enter pressure mode [crawl4ai/async_dispatcher.py:151]() |
| `critical_threshold_percent` | `float` | `95.0` | Memory % to trigger critical handling [crawl4ai/async_dispatcher.py:152]() |
| `recovery_threshold_percent` | `float` | `85.0` | Memory % to exit pressure mode [crawl4ai/async_dispatcher.py:153]() |
| `check_interval` | `float` | `1.0` | Seconds between memory checks [crawl4ai/async_dispatcher.py:154]() |
| `max_session_permit` | `int` | `20` | Max concurrent crawl tasks [crawl4ai/async_dispatcher.py:155]() |
| `fairness_timeout` | `float` | `600.0` | Seconds before prioritizing waiting URLs [crawl4ai/async_dispatcher.py:156]() |
| `memory_wait_timeout` | `Optional[float]` | `600.0` | Max seconds in pressure before `MemoryError` [crawl4ai/async_dispatcher.py:157]() |

**Sources:** [crawl4ai/async_dispatcher.py:148-174]()

### RateLimiter Constructor

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `base_delay` | `Tuple[float, float]` | `(1.0, 3.0)` | Random delay range (seconds) [crawl4ai/async_dispatcher.py:31]() |
| `max_delay` | `float` | `60.0` | Maximum backoff delay (seconds) [crawl4ai/async_dispatcher.py:32]() |
| `max_retries` | `int` | `3` | Retries before giving up on a URL [crawl4ai/async_dispatcher.py:33]() |
| `rate_limit_codes` | `List[int]` | `[429, 503]` | HTTP codes triggering backoff [crawl4ai/async_dispatcher.py:34]() |

**Sources:** [crawl4ai/async_dispatcher.py:28-40]()

---

## Performance Considerations

**Concurrency tuning:**
- Start with `max_session_permit=10` and monitor memory usage [docs/md_v2/advanced/multi-url-crawling.md:172]().
- Increase cautiously if memory remains stable (< 70%).
- Reduce if seeing frequent pressure/critical states in the `CrawlerMonitor`.

**Memory thresholds:**
- Keep `memory_threshold_percent` at least 10% below system OOM killer threshold.
- Set `recovery_threshold_percent` 5-10% below `memory_threshold_percent` to avoid "flapping" between states.

**Streaming vs Batch:**
- Use streaming (`stream=True` in `CrawlerRunConfig`) for large URL lists to reduce the memory footprint of result storage [docs/md_v2/advanced/multi-url-crawling.md:340]().
- Process results in real-time using `async for result in await crawler.arun_many(...)` [docs/md_v2/advanced/multi-url-crawling.md:350]().

**Sources:** [docs/md_v2/advanced/multi-url-crawling.md:340-380](), [crawl4ai/async_dispatcher.py:148-215]()

---

# Page: Rate Limiting

# Rate Limiting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/async_dispatcher.py](crawl4ai/async_dispatcher.py)
- [deploy/docker/api.py](deploy/docker/api.py)
- [deploy/docker/auth.py](deploy/docker/auth.py)
- [deploy/docker/c4ai-doc-context.md](deploy/docker/c4ai-doc-context.md)
- [deploy/docker/config.yml](deploy/docker/config.yml)
- [deploy/docker/job.py](deploy/docker/job.py)
- [deploy/docker/schemas.py](deploy/docker/schemas.py)
- [deploy/docker/server.py](deploy/docker/server.py)
- [deploy/docker/tests/test_security_2026_04_b2.py](deploy/docker/tests/test_security_2026_04_b2.py)
- [deploy/docker/utils.py](deploy/docker/utils.py)
- [deploy/docker/webhook.py](deploy/docker/webhook.py)
- [docs/md_v2/advanced/multi-url-crawling.md](docs/md_v2/advanced/multi-url-crawling.md)
- [docs/md_v2/core/cache-modes.md](docs/md_v2/core/cache-modes.md)
- [docs/md_v2/core/local-files.md](docs/md_v2/core/local-files.md)

</details>



## Purpose and Scope

Rate limiting in Crawl4AI is a critical mechanism for maintaining system stability and ensuring polite crawling behavior. It operates at two distinct levels:

1.  **Crawler Rate Limiting**: Managed by the `RateLimiter` class, it controls the frequency of requests to target domains to prevent IP blocking and server strain. This is used by dispatchers during multi-URL crawling.
2.  **API Endpoint Rate Limiting**: Protects the Crawl4AI Docker server from excessive client requests using the `slowapi` library and global semaphores.

This page details the implementation of the `RateLimiter` class, its integration with dispatchers, and how it handles adaptive backoff when encountering rate-limit status codes (e.g., 429, 503).

---

## System Architecture

The following diagram illustrates the data flow from a multi-URL request down to the individual rate-limited crawl execution.

### Rate Limiting Data Flow
```mermaid
graph TD
    subgraph "Dispatcher Logic [crawl4ai/async_dispatcher.py]"
        MemoryAdaptiveDispatcher["MemoryAdaptiveDispatcher"]
        PriorityQueue["task_queue (asyncio.PriorityQueue)"]
    end

    subgraph "Rate Limiting Logic [crawl4ai/async_dispatcher.py]"
        RateLimiter["RateLimiter"]
        DomainState["DomainState (per netloc)"]
        WaitIf["wait_if_needed(url)"]
        UpdateDelay["update_delay(url, status_code)"]
    end

    subgraph "Execution [crawl4ai/types.py]"
        AsyncWebCrawler["AsyncWebCrawler"]
        Target["Target Website"]
    end

    MemoryAdaptiveDispatcher -->|1. Pop Task| PriorityQueue
    MemoryAdaptiveDispatcher -->|2. Check Timing| WaitIf
    WaitIf -->|3. Lookup| DomainState
    WaitIf -->|4. Sleep if needed| RateLimiter
    RateLimiter -->|5. Execute| AsyncWebCrawler
    AsyncWebCrawler -->|6. Request| Target
    Target -->|7. Response Code| AsyncWebCrawler
    AsyncWebCrawler -->|8. Feedback| UpdateDelay
    UpdateDelay -->|9. Adjust Delay| DomainState

    style RateLimiter fill:#f9f9f9
    style DomainState fill:#f9f9f9
```
**Sources:** [crawl4ai/async_dispatcher.py:28-87](), [crawl4ai/async_dispatcher.py:148-174]()

---

## The RateLimiter Class

The `RateLimiter` class defined in `crawl4ai/async_dispatcher.py` [crawl4ai/async_dispatcher.py:28-40]() is responsible for tracking the state of different domains and enforcing delays.

### Key Components and Logic

| Method | Role | Logic |
| :--- | :--- | :--- |
| `wait_if_needed(url)` | Pre-request delay | Calculates time since `last_request_time`. If less than `current_delay`, performs `asyncio.sleep()`. [crawl4ai/async_dispatcher.py:45-63]() |
| `update_delay(url, status_code)` | Post-request adjustment | If `status_code` is in `rate_limit_codes` (default 429, 503), it triggers exponential backoff. On success, it gradually reduces the delay. [crawl4ai/async_dispatcher.py:65-85]() |
| `get_domain(url)` | URL Parsing | Extracts `netloc` using `urlparse` to ensure rate limits are per-domain, not per-URL. [crawl4ai/async_dispatcher.py:42-43]() |

### Adaptive Backoff Algorithm
When a crawl fails due to rate limiting, the `RateLimiter` adjusts the `current_delay` for that specific domain:

1.  **On Rate Limit (429/503)**:
    *   `fail_count` increments.
    *   `current_delay` is doubled and multiplied by a random jitter (0.75 to 1.25).
    *   Delay is capped at `max_delay`. [crawl4ai/async_dispatcher.py:69-77]()
2.  **On Success**:
    *   `fail_count` resets to 0.
    *   `current_delay` is reduced by 25% (multiplied by 0.75).
    *   Delay never drops below the `base_delay` minimum. [crawl4ai/async_dispatcher.py:79-83]()

**Sources:** [crawl4ai/async_dispatcher.py:65-85](), [docs/md_v2/advanced/multi-url-crawling.md:27-41]()

---

## Configuration

### Python API Configuration
The `RateLimiter` is typically passed into a dispatcher like `MemoryAdaptiveDispatcher`.

```python
from crawl4ai.async_dispatcher import RateLimiter, MemoryAdaptiveDispatcher

rate_limiter = RateLimiter(
    base_delay=(2.0, 5.0),   # Random start delay between 2-5s
    max_delay=60.0,          # Never wait more than 60s
    max_retries=3,           # Stop retrying after 3 rate-limit hits
    rate_limit_codes=[429, 503] # Status codes to trigger backoff
)

dispatcher = MemoryAdaptiveDispatcher(rate_limiter=rate_limiter)
```
**Sources:** [crawl4ai/async_dispatcher.py:28-40](), [docs/md_v2/advanced/multi-url-crawling.md:100-112]()

### Docker Mode Configuration (`config.yml`)
In Docker deployments, rate limiting settings are defined in `deploy/docker/config.yml` and loaded via `load_config()` in `deploy/docker/utils.py`.

| YAML Key | Mapping | Description |
| :--- | :--- | :--- |
| `crawler.rate_limiter.enabled` | Boolean | Whether to enable the domain-level rate limiter. [deploy/docker/config.yml:79]() |
| `crawler.rate_limiter.base_delay` | `base_delay` | Min/Max list for initial random delays. [deploy/docker/config.yml:80]() |
| `rate_limiting.default_limit` | String | Global API request limit for `slowapi`. [deploy/docker/config.yml:51]() |

**Sources:** [deploy/docker/config.yml:49-53](), [deploy/docker/config.yml:78-80](), [deploy/docker/utils.py:114-150]()

---

## API Endpoint and Concurrency Control (Docker)

The Docker server implements multiple layers of throttling to protect system resources.

### Global Page Cap (Semaphore)
In `deploy/docker/server.py`, a global semaphore `GLOBAL_SEM` is used to enforce a hard cap on concurrent browser pages across all API requests. The default value is derived from `config["crawler"]["pool"]["max_pages"]`.

```mermaid
graph LR
    subgraph "deploy/docker/server.py"
        API_Req["API Request"]
        CappedArun["capped_arun()"]
        GLOBAL_SEM["GLOBAL_SEM (asyncio.Semaphore)"]
        OrigArun["AsyncWebCrawler.arun()"]
    end

    API_Req --> CappedArun
    CappedArun -->|acquire| GLOBAL_SEM
    GLOBAL_SEM -->|proceed| OrigArun
    OrigArun -->|release| GLOBAL_SEM
```
**Sources:** [deploy/docker/server.py:86-87](), [deploy/docker/server.py:150-157]()

### Background Job Quotas
For asynchronous jobs (`/crawl/job`, `/llm/job`), the system uses a `WorkQueue` that can enforce per-principal (user) quotas.

*   **Queue Size**: Managed by `limits.queue.maxsize`. [deploy/docker/config.yml:44]()
*   **Per-Principal Cap**: Managed by `limits.queue.per_principal`. If a user exceeds this, the API returns HTTP 429. [deploy/docker/config.yml:46](), [deploy/docker/api.py:47-48]()

**Sources:** [deploy/docker/config.yml:38-46](), [deploy/docker/api.py:34-54]()

---

## Best Practices

1.  **Jitter is Mandatory**: The `RateLimiter` uses a random delay range (jitter) between requests to avoid predictable traffic patterns that are easily detected by anti-bot systems. [crawl4ai/async_dispatcher.py:59-63]()
2.  **Memory Awareness**: While the `RateLimiter` handles domain politeness, the `MemoryAdaptiveDispatcher` handles system health. If memory exceeds `memory_threshold_percent`, the dispatcher will pause even if the rate limiter says it's okay to proceed. [crawl4ai/async_dispatcher.py:181-186]()
3.  **Domain Isolation**: The `RateLimiter` tracks state per domain (`netloc`). This allows for high-concurrency crawling across different websites while remaining polite to individual servers. [crawl4ai/async_dispatcher.py:42-43]()
4.  **Exponential Backoff**: For production use, ensure `max_delay` is set high enough (e.g., 60s) to allow servers time to recover from a 429 status. [docs/md_v2/advanced/multi-url-crawling.md:62-70]()

**Sources:** [crawl4ai/async_dispatcher.py:28-87](), [docs/md_v2/advanced/multi-url-crawling.md:141-162]()

---

# Page: Memory Adaptive Crawling

# Memory Adaptive Crawling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/async_dispatcher.py](crawl4ai/async_dispatcher.py)
- [crawl4ai/components/crawler_monitor.py](crawl4ai/components/crawler_monitor.py)
- [deploy/docker/c4ai-doc-context.md](deploy/docker/c4ai-doc-context.md)
- [docs/examples/crawler_monitor_example.py](docs/examples/crawler_monitor_example.py)
- [docs/md_v2/advanced/multi-url-crawling.md](docs/md_v2/advanced/multi-url-crawling.md)
- [docs/md_v2/core/cache-modes.md](docs/md_v2/core/cache-modes.md)
- [docs/md_v2/core/local-files.md](docs/md_v2/core/local-files.md)
- [tests/memory/test_crawler_monitor.py](tests/memory/test_crawler_monitor.py)
- [tests/memory/test_dispatcher_stress.py](tests/memory/test_dispatcher_stress.py)

</details>



## Purpose and Scope

Memory Adaptive Crawling is a dynamic concurrency management system that automatically adjusts the number of active crawling tasks based on real-time system memory usage. Unlike fixed-concurrency approaches, it prevents system overload by monitoring memory pressure and intelligently pausing, requeuing, or resuming tasks to maintain system stability during large-scale multi-URL operations.

This page documents the `MemoryAdaptiveDispatcher` implementation, its four-state memory management system, and its integration with rate limiting and monitoring components.

**Sources:** [crawl4ai/async_dispatcher.py:148-173](), [docs/md_v2/advanced/multi-url-crawling.md:1-18]()

---

## Architecture Overview

The following diagram illustrates how the `MemoryAdaptiveDispatcher` coordinates between the crawler, resource monitors, and the task execution pipeline.

```mermaid
graph TB
    subgraph "Client Layer"
        AsyncWebCrawler["AsyncWebCrawler"]
        arun_many["arun_many()"]
    end
    
    subgraph "Memory Adaptive Dispatcher"
        MAD["MemoryAdaptiveDispatcher"]
        
        subgraph "State Machine"
            Normal["Normal State<br/>Greedy execution"]
            Pressure["Pressure State<br/>No new tasks"]
            Critical["Critical State<br/>Requeue tasks"]
            Recovery["Recovery State<br/>Resume normal"]
        end
        
        subgraph "Queue Management"
            PriorityQueue["asyncio.PriorityQueue<br/>priority, url, task_id,<br/>retry_count, enqueue_time"]
            update_queue_priorities["_update_queue_priorities()"]
        end
        
        subgraph "Background Monitoring"
            memory_monitor_task["_memory_monitor_task()"]
            get_true_memory_usage["get_true_memory_usage_percent()"]
        end
        
        subgraph "Task Execution"
            crawl_url["crawl_url()"]
            active_tasks["active_tasks: List[Task]"]
        end
    end
    
    subgraph "External Components"
        RateLimiter["RateLimiter<br/>wait_if_needed()<br/>update_delay()"]
        CrawlerMonitor["CrawlerMonitor<br/>update_task()<br/>update_memory_status()"]
        psutil["psutil.Process<br/>memory_info()"]
    end
    
    AsyncWebCrawler --> arun_many
    arun_many --> MAD
    
    MAD --> PriorityQueue
    MAD --> memory_monitor_task
    MAD --> crawl_url
    
    memory_monitor_task --> get_true_memory_usage
    memory_monitor_task --> Normal
    Normal --> Pressure
    Pressure --> Critical
    Pressure --> Recovery
    Recovery --> Normal
    
    PriorityQueue --> update_queue_priorities
    update_queue_priorities --> PriorityQueue
    
    crawl_url --> active_tasks
    crawl_url --> RateLimiter
    crawl_url --> CrawlerMonitor
    crawl_url --> psutil
    
    memory_monitor_task --> CrawlerMonitor
```

**Diagram: Memory Adaptive Dispatcher Architecture**

The dispatcher operates as a state machine with continuous memory monitoring. The `_memory_monitor_task()` background coroutine runs every `check_interval` seconds, updating the internal state based on defined memory thresholds. The `PriorityQueue` ensures long-waiting URLs are eventually prioritized through a fairness timeout mechanism.

**Sources:** [crawl4ai/async_dispatcher.py:148-173](), [crawl4ai/async_dispatcher.py:175-215](), [crawl4ai/async_dispatcher.py:470-527]()

---

## Memory-Based State Machine

The system transitions between four distinct states to protect system resources while maximizing throughput.

```mermaid
stateDiagram-v2
    [*] --> Normal
    
    Normal --> Pressure: memory >= memory_threshold_percent
    Pressure --> Critical: memory >= critical_threshold_percent
    Pressure --> Recovery: memory <= recovery_threshold_percent
    Critical --> Pressure: Always returns to Pressure
    Recovery --> Normal: Clears pressure flag
    
    note right of Normal
        State: Greedy Execution
        - Fill all max_session_permit slots
        - Start new tasks immediately
        - Monitor: "NORMAL"
    end note
    
    note right of Pressure
        State: Paused New Tasks
        - No new task starts
        - Active tasks continue
        - Monitor: "PRESSURE"
        - Tracks _high_memory_start_time
    end note
    
    note right of Critical
        State: Emergency Requeue
        - Requeue pending tasks
        - Priority += 1 (higher priority)
        - Monitor: "CRITICAL"
        - Tasks get placeholder result
    end note
    
    note right of Recovery
        State: Transition
        - Clears _high_memory_start_time
        - Resets pressure flag
        - Returns to Normal
    end note
```

**Diagram: Four-State Memory Management**

State transitions are managed by `_memory_monitor_task()` which samples `get_true_memory_usage_percent()`. When memory exceeds `memory_threshold_percent` (default 90%), the system enters **Pressure** mode and stops starting new tasks. If memory continues to rise above `critical_threshold_percent` (default 95%), existing queued tasks are requeued with increased priority to alleviate load. Recovery occurs when memory drops below `recovery_threshold_percent` (default 85%).

**Sources:** [crawl4ai/async_dispatcher.py:175-215](), [crawl4ai/async_dispatcher.py:148-160]()

---

## Core Components

### MemoryAdaptiveDispatcher Class

The `MemoryAdaptiveDispatcher` is defined in [crawl4ai/async_dispatcher.py:148-173]() and inherits from `BaseDispatcher`. It implements adaptive concurrency control through real-time memory monitoring.

| Constructor Parameter | Type | Default | Description |
|----------------------|------|---------|-------------|
| `memory_threshold_percent` | `float` | `90.0` | Memory usage % to enter Pressure state |
| `critical_threshold_percent` | `float` | `95.0` | Memory usage % to enter Critical state |
| `recovery_threshold_percent` | `float` | `85.0` | Memory usage % to exit Pressure state |
| `check_interval` | `float` | `1.0` | Seconds between memory checks |
| `max_session_permit` | `int` | `20` | Maximum concurrent crawl tasks |
| `fairness_timeout` | `float` | `600.0` | Seconds before prioritizing waiting URLs |
| `memory_wait_timeout` | `Optional[float]` | `600.0` | Timeout for high memory condition (raises `MemoryError`) |
| `rate_limiter` | `Optional[RateLimiter]` | `None` | Rate limiting integration |
| `monitor` | `Optional[CrawlerMonitor]` | `None` | Real-time monitoring integration |

**Key Instance Variables:**

- `memory_pressure_mode` (`bool`): Flag indicating current pressure state. [crawl4ai/async_dispatcher.py:171]()
- `current_memory_percent` (`float`): Latest memory usage reading. [crawl4ai/async_dispatcher.py:172]()
- `task_queue` (`asyncio.PriorityQueue`): Priority queue of `(priority, (url, task_id, retry_count, enqueue_time))` tuples. [crawl4ai/async_dispatcher.py:170]()
- `_high_memory_start_time` (`Optional[float]`): Timestamp when high memory condition started. [crawl4ai/async_dispatcher.py:173]()

**Sources:** [crawl4ai/async_dispatcher.py:148-173]()

---

### Memory Monitoring Loop

The monitoring sequence ensures the dispatcher is always aware of the host system's resource state.

```mermaid
sequenceDiagram
    participant MMT as _memory_monitor_task()
    participant GMU as get_true_memory_usage_percent()
    participant State as memory_pressure_mode
    participant Monitor as CrawlerMonitor
    
    loop Every check_interval seconds
        MMT->>GMU: Get current memory %
        GMU-->>MMT: current_memory_percent
        
        alt Memory >= memory_threshold_percent
            MMT->>State: Set memory_pressure_mode = True
            MMT->>Monitor: update_memory_status("PRESSURE")
            
            alt First time high
                MMT->>MMT: _high_memory_start_time = time.time()
            else Already high for too long
                alt time - _high_memory_start_time > memory_wait_timeout
                    MMT-->>MMT: Raise MemoryError
                end
            end
            
            alt Memory >= critical_threshold_percent
                MMT->>Monitor: update_memory_status("CRITICAL")
            end
            
        else Memory <= recovery_threshold_percent
            MMT->>State: Set memory_pressure_mode = False
            MMT->>MMT: _high_memory_start_time = None
            MMT->>Monitor: update_memory_status("NORMAL")
        end
        
        MMT->>MMT: await asyncio.sleep(check_interval)
    end
```

**Diagram: Memory Monitoring Sequence**

The `_memory_monitor_task()` coroutine runs continuously as a background task. It uses `get_true_memory_usage_percent()` from `crawl4ai.utils` to obtain accurate memory readings that exclude shared memory and cached pages.

**Sources:** [crawl4ai/async_dispatcher.py:175-215](), [crawl4ai/utils.py:25]()

---

### Priority Queue with Fairness

The fairness mechanism prevents starvation of long-waiting URLs through dynamic priority scoring. If a URL waits longer than `fairness_timeout`, it is moved to the front of the queue.

```python
def _get_priority_score(self, wait_time: float, retry_count: int) -> float:
    """
    Lower score = higher priority
    - URLs waiting > fairness_timeout get negative priority (high priority)
    - Other URLs prioritized by retry count (fewer retries = higher priority)
    """
    if wait_time > self.fairness_timeout:
        return -wait_time  # Negative = high priority
    return retry_count
```

The `_update_queue_priorities()` method periodically recalculates priorities by draining the queue and refilling it with updated scores based on current wait times.

**Sources:** [crawl4ai/async_dispatcher.py:217-227](), [crawl4ai/async_dispatcher.py:470-527]()

---

## Task Lifecycle and Requeuing

When the system hits the **Critical** memory threshold, active dispatch logic will requeue tasks rather than executing them.

```mermaid
flowchart TD
    Start["URL added to task_queue<br/>priority=0, retry_count=0"]
    
    CheckMemory{"memory_pressure_mode?"}
    
    Greedy["Greedy execution:<br/>Fill all max_session_permit slots"]
    
    Wait["Wait for task completion<br/>asyncio.wait(FIRST_COMPLETED)"]
    
    CheckCritical{"In crawl_url():<br/>memory >= critical_threshold?"}
    
    Execute["Execute crawler.arun()"]
    
    Requeue["Requeue task:<br/>priority = _get_priority_score(wait_time, retry_count+1)<br/>Return placeholder result"]
    
    UpdateMonitor["Update CrawlerMonitor:<br/>status=COMPLETED or FAILED"]
    
    CheckQueue{"task_queue.empty() AND<br/>active_tasks empty?"}
    
    Done["Return results"]
    
    Start --> CheckMemory
    CheckMemory -->|False| Greedy
    CheckMemory -->|True| Wait
    Greedy --> CheckCritical
    CheckCritical -->|True| Requeue
    CheckCritical -->|False| Execute
    Requeue --> Wait
    Execute --> UpdateMonitor
    UpdateMonitor --> Wait
    Wait --> CheckQueue
    CheckQueue -->|No| CheckMemory
    CheckQueue -->|Yes| Done
```

**Diagram: Task Lifecycle Through Memory States**

During **Critical** state, the `crawl_url()` method performs task requeuing:

1. Checks if `current_memory_percent >= critical_threshold_percent`. [crawl4ai/async_dispatcher.py:289]()
2. Calculates new priority based on increased wait time and incremented retry count. [crawl4ai/async_dispatcher.py:292]()
3. Adds the task back to the `task_queue` with higher priority. [crawl4ai/async_dispatcher.py:293]()
4. Updates the `CrawlerMonitor` with status `QUEUED` and the message "Requeued due to critical memory pressure". [crawl4ai/async_dispatcher.py:296-301]()
5. Returns a placeholder `CrawlerTaskResult` with `success=False` and `metadata={"status": "requeued"}` to signal the dispatcher loop. [crawl4ai/async_dispatcher.py:304-317]()

**Sources:** [crawl4ai/async_dispatcher.py:228-372](), [crawl4ai/async_dispatcher.py:374-468]()

---

## Usage Patterns

### Basic Usage

```python
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig
from crawl4ai.async_dispatcher import MemoryAdaptiveDispatcher, RateLimiter
from crawl4ai.components.crawler_monitor import CrawlerMonitor

async def crawl_with_memory_management():
    # Configure dispatcher with custom thresholds
    dispatcher = MemoryAdaptiveDispatcher(
        memory_threshold_percent=85.0,
        max_session_permit=15,
        rate_limiter=RateLimiter(base_delay=(1.0, 2.0)),
        monitor=CrawlerMonitor()
    )
    
    async with AsyncWebCrawler() as crawler:
        # arun_many uses the dispatcher to manage URL processing
        results = await crawler.arun_many(
            urls=["https://example.com/page1", "https://example.com/page2"],
            dispatcher=dispatcher
        )
```

**Sources:** [docs/md_v2/advanced/multi-url-crawling.md:148-161]()

---

### Integration with RateLimiter

The `MemoryAdaptiveDispatcher` integrates with the `RateLimiter` to handle domain-specific delays and backoffs. It calls `wait_if_needed(url)` before starting a crawl [crawl4ai/async_dispatcher.py:45]() and `update_delay(url, status_code)` after completion to adjust the pace based on server responses like 429 or 503. [crawl4ai/async_dispatcher.py:65]()

**Sources:** [crawl4ai/async_dispatcher.py:28-86](), [crawl4ai/async_dispatcher.py:285-331]()

---

### Integration with CrawlerMonitor

The `CrawlerMonitor` provides a real-time terminal UI for tracking task status and memory usage. It supports `DisplayMode.DETAILED` for per-task stats and `DisplayMode.AGGREGATED` for summaries.

| Method | Role | Source |
|--------|------|--------|
| `update_memory_status` | Updates UI header with memory pressure alerts (PRESSURE, CRITICAL, NORMAL) | [crawl4ai/components/crawler_monitor.py:153-158]() |
| `update_task` | Updates individual task progress, memory usage, and peak memory | [crawl4ai/components/crawler_monitor.py:252-273]() |
| `update_queue_statistics` | Updates UI with queue length, avg wait time, and highest wait time | [crawl4ai/components/crawler_monitor.py:241-250]() |

**Sources:** [crawl4ai/components/crawler_monitor.py:1-180](), [crawl4ai/async_dispatcher.py:182-212]()

---

# Page: URL Configuration Matching

# URL Configuration Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/demo_multi_config_clean.py](docs/examples/demo_multi_config_clean.py)
- [docs/examples/full_page_screenshot_and_pdf_export.md](docs/examples/full_page_screenshot_and_pdf_export.md)
- [docs/md_v2/advanced/advanced-features.md](docs/md_v2/advanced/advanced-features.md)
- [docs/md_v2/api/arun.md](docs/md_v2/api/arun.md)
- [docs/md_v2/api/arun_many.md](docs/md_v2/api/arun_many.md)
- [docs/md_v2/api/async-webcrawler.md](docs/md_v2/api/async-webcrawler.md)
- [docs/md_v2/api/crawl-result.md](docs/md_v2/api/crawl-result.md)
- [docs/md_v2/api/parameters.md](docs/md_v2/api/parameters.md)
- [docs/md_v2/complete-sdk-reference.md](docs/md_v2/complete-sdk-reference.md)
- [docs/md_v2/core/browser-crawler-config.md](docs/md_v2/core/browser-crawler-config.md)
- [tests/test_memory_macos.py](tests/test_memory_macos.py)
- [tests/test_multi_config.py](tests/test_multi_config.py)

</details>



## Purpose and Scope

URL Configuration Matching enables applying different `CrawlerRunConfig` settings to different URLs when crawling multiple URLs via `arun_many()`. This system allows pattern-based routing of URLs to specialized configurations—for example, routing PDF files to a PDF extraction strategy, blog pages to content filters, and API endpoints to JSON parsers.

**Related Pages:**
- For multi-URL crawling basics and dispatchers, see [6.1 Dispatchers and Concurrency]()
- For streaming vs batch result delivery, see [6.5 Streaming and Batch Modes]()
- For the overall `arun_many()` API, see [AsyncWebCrawler API Reference: arun_many]().

---

## Core Matching Parameters

URL matching is controlled by parameters in `CrawlerRunConfig`. While the configuration objects are passed to `arun_many`, the matching logic resides within the `CrawlerRunConfig` class and is utilized by the dispatcher.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `url_matcher` | `str | Callable | List[str | Callable] | None` | `None` | Pattern(s) to match URLs against. `None` matches ALL URLs (acts as fallback). |
| `match_mode` | `MatchMode` | `MatchMode.OR` | When `url_matcher` is a list, determines if ANY (`OR`) or ALL (`AND`) patterns must match. |

**Key Behavior:** A config with `url_matcher=None` (or no `url_matcher` specified) matches **every** URL, making it ideal as a default/fallback configuration [docs/md_v2/api/arun_many.md:137-138]().

**Sources:** [docs/md_v2/api/arun_many.md:100-110](), [docs/examples/demo_multi_config_clean.py:69-71]()

---

## Pattern Types

### Glob Patterns (String)

String patterns use glob-style matching similar to shell wildcards [docs/md_v2/api/arun_many.md:154-154]():

```python
from crawl4ai import CrawlerRunConfig

# Match all PDF files
pdf_config = CrawlerRunConfig(
    url_matcher="*.pdf",
    scraping_strategy=PDFContentScrapingStrategy()
)

# Match blog paths
blog_config = CrawlerRunConfig(
    url_matcher="*/blog/*",
    markdown_generator=DefaultMarkdownGenerator(...)
)
```

**Common Glob Patterns:**
- `*.pdf` - Any URL ending with `.pdf` [docs/examples/demo_multi_config_clean.py:70]().
- `*/api/*` - Any URL with `/api/` in the path.
- `*python.org*` - Any URL containing "python.org" [docs/md_v2/api/arun_many.md:154-154]().

**Sources:** [docs/md_v2/api/arun_many.md:112-124](), [docs/md_v2/api/arun_many.md:154-154](), [docs/examples/demo_multi_config_clean.py:69-71]()

### Lambda Functions

Custom functions provide complex matching logic [docs/md_v2/api/arun_many.md:155-155]():

```python
# Match secure URLs with specific content
secure_config = CrawlerRunConfig(
    url_matcher=lambda url: url.startswith('https://') and 'secure' in url
)

# Match by domain presence
github_config = CrawlerRunConfig(
    url_matcher=lambda url: 'github.com' in url,
    js_code="window.scrollTo(0, 500);"
)
```

**Sources:** [docs/md_v2/api/arun_many.md:126-129](), [docs/md_v2/api/arun_many.md:155-155](), [docs/examples/demo_multi_config_clean.py:92-94]()

### Mixed Lists with Match Modes

Combine strings and functions with `MatchMode.OR` or `MatchMode.AND` [docs/md_v2/api/arun_many.md:156-156]():

```python
from crawl4ai import MatchMode

# OR mode: Any pattern matches (default)
api_config = CrawlerRunConfig(
    url_matcher=[
        "*.json", 
        lambda url: 'api' in url
    ],
    match_mode=MatchMode.OR
)

# AND mode: All patterns must match
secure_doc_config = CrawlerRunConfig(
    url_matcher=[
        "*.doc*", 
        lambda url: url.startswith('https://')
    ],
    match_mode=MatchMode.AND
)
```

**Sources:** [docs/md_v2/api/arun_many.md:132-136](), [docs/md_v2/api/arun_many.md:156-156](), [tests/test_multi_config.py:33-40](), [docs/examples/demo_multi_config_clean.py:104-111]()

---

## Dispatcher Configuration Selection

### Selection Flow Diagram

The `BaseDispatcher` is responsible for selecting the correct configuration before initiating a crawl task.

**Diagram: Configuration Selection Logic in BaseDispatcher**

```mermaid
flowchart TD
    Start["AsyncWebCrawler.arun_many(urls, config)"]
    Dispatch["BaseDispatcher.run_urls()"]
    Loop["Iterate through urls"]
    CheckConfig{"config is List?"}
    
    subgraph SelectionLogic["Selection Logic: BaseDispatcher.select_config()"]
    Single["Return single config"]
    Iterate["Iterate configs list"]
    Match{"config.is_match(url)?"}
    Found["Return matching config"]
    NoneFound["Return None"]
    end

    Start --> Dispatch
    Dispatch --> Loop
    Loop --> CheckConfig
    CheckConfig -- "No" --> Single
    CheckConfig -- "Yes" --> Iterate
    Iterate --> Match
    Match -- "Yes" --> Found
    Match -- "No" --> Iterate
    Iterate -- "End of list" --> NoneFound
    
    Found --> Execute["BaseDispatcher.crawl_url()"]
    Single --> Execute
    NoneFound --> Fail["Return result with 'No matching configuration' error"]
```

**Sources:** [docs/md_v2/api/arun_many.md:11-21](), [docs/md_v2/api/arun_many.md:101-102]()

### BaseDispatcher.select_config() Implementation

The `select_config` method handles the logic of matching a URL to a provided list of `CrawlerRunConfig` objects.

```python
# Conceptual implementation in Crawl4AI dispatchers
def select_config(self, url: str, configs: Union[CrawlerRunConfig, List[CrawlerRunConfig]]) -> Optional[CrawlerRunConfig]:
    """Select the appropriate config for a given URL."""
    # Single config - return as is
    if isinstance(configs, CrawlerRunConfig):
        return configs
    
    # Empty list - return None
    if not configs:
        return None
    
    # Find first matching config
    for config in configs:
        if config.is_match(url):
            return config
    
    # No match found - return None to indicate URL should be skipped
    return None
```

**Key Implementation Details:**
1. **Single Config:** If a single `CrawlerRunConfig` is passed, it is used for all URLs [docs/md_v2/api/arun_many.md:18-19]().
2. **Sequential Evaluation:** Configs in a list are tested **in order** [docs/md_v2/api/arun_many.md:157-157]().
3. **First Match Wins:** The first configuration where `is_match(url)` returns `True` is selected [docs/md_v2/api/arun_many.md:157-157]().
4. **No Match Handling:** If no match is found, unmatched URLs typically fail [docs/md_v2/api/arun_many.md:163-163]().

**Sources:** [docs/md_v2/api/arun_many.md:101-102](), [docs/md_v2/api/arun_many.md:157-157]()

---

## Matching Logic and Behavior

### Order of Evaluation

Configs are evaluated **sequentially** in the order provided in the list [docs/md_v2/api/arun_many.md:157-157](). This means:

1. **Specific patterns should come first** (e.g., specific file types or subdomains).
2. **General patterns should follow**.
3. **Default config (no matcher) should be last**.

```python
configs = [
    pdf_config,      # matches *.pdf
    blog_config,     # matches */blog/*
    github_config,   # matches lambda for github.com
    default_config   # fallback for everything else
]
```

**Sources:** [docs/md_v2/api/arun_many.md:141-150](), [docs/md_v2/api/arun_many.md:157-157](), [tests/test_multi_config.py:47-54]()

### Default Configuration Behavior

A `CrawlerRunConfig` without a `url_matcher` (or with `url_matcher=None`) acts as a **universal matcher**. In the internal `is_match` implementation, if the matcher is `None`, it returns `True`.

**Best Practice:** Always include a default config as the last item in your list to avoid crawl failures for unmatched URLs [docs/md_v2/api/arun_many.md:163-163]().

**Sources:** [docs/md_v2/api/arun_many.md:137-139](), [docs/md_v2/api/arun_many.md:163-163](), [tests/test_multi_config.py:42-45]()

---

## Data Flow: From URL to Configured Task

The following diagram maps the natural language intent of "matching a URL to a config" to the specific code entities involved in the process.

**Diagram: URL Matching Entity Mapping**

```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        URL["Target URL"]
        Patterns["Matching Rules"]
        Selected["Specific Config"]
    end

    subgraph CodeEntity["Code Entity Space"]
        URL_Str["url: str"]
        Matcher["CrawlerRunConfig.url_matcher"]
        IsMatch["CrawlerRunConfig.is_match()"]
        Dispatcher["BaseDispatcher.select_config()"]
        Result["CrawlResult"]
    end

    URL -.-> URL_Str
    Patterns -.-> Matcher
    Selected -.-> Result

    URL_Str --> Dispatcher
    Matcher --> IsMatch
    Dispatcher --> IsMatch
    IsMatch -->|True| FoundConfig["Selected CrawlerRunConfig"]
    FoundConfig --> Execute["AsyncWebCrawler.arun()"]
    Execute --> Result
```

**Sources:** [docs/md_v2/api/arun_many.md:18-24](), [docs/md_v2/api/arun_many.md:101-102](), [tests/test_multi_config.py:71-75]()

---

## Complete Example

### Multi-Content-Type Crawl with Specialized Configs

This example demonstrates how `arun_many` handles a variety of URLs using a list of configurations [docs/md_v2/api/arun_many.md:141-150]().

```python
import asyncio
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, MatchMode
from crawl4ai.processors.pdf import PDFContentScrapingStrategy
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator

async def main():
    # 1. Specialized config for PDFs
    pdf_config = CrawlerRunConfig(
        url_matcher="*.pdf",
        scraping_strategy=PDFContentScrapingStrategy()
    )

    # 2. Config for blog posts with content filtering
    blog_config = CrawlerRunConfig(
        url_matcher=["*/blog/*", "*/article/*"],
        markdown_generator=DefaultMarkdownGenerator(
            content_filter=PruningContentFilter(threshold=0.48)
        )
    )

    # 3. Default fallback config
    default_config = CrawlerRunConfig()

    configs = [pdf_config, blog_config, default_config]

    async with AsyncWebCrawler() as crawler:
        # The dispatcher will call select_config() for each URL
        results = await crawler.arun_many(
            urls=[
                "https://example.com/file.pdf",
                "https://example.com/blog/post-1",
                "https://example.com/home"
            ],
            config=configs
        )
        
        for res in results:
            print(f"URL: {res.url}, Success: {res.success}")

if __name__ == "__main__":
    asyncio.run(main())
```

**Sources:** [docs/md_v2/api/arun_many.md:141-150](), [tests/test_multi_config.py:13-66](), [docs/examples/demo_multi_config_clean.py:163-206]()

---

## Best Practices

1.  **Order Matters:** Place the most specific matchers at the top of the list and the most general (or the default) at the bottom [docs/md_v2/api/arun_many.md:157-157]().
2.  **Fallback Safety:** Always include a `CrawlerRunConfig` with no `url_matcher` as the final element in your config list to catch URLs that don't match specific patterns [docs/md_v2/api/arun_many.md:163-163]().
3.  **Use MatchMode:** Explicitly set `match_mode=MatchMode.AND` if a URL must satisfy multiple criteria (e.g., must be a specific domain AND a specific file extension) [tests/test_multi_config.py:33-40]().
4.  **Verification:** Use the `is_match(url)` method on a `CrawlerRunConfig` instance to manually verify your matching logic during development [tests/test_multi_config.py:71-78]().

**Sources:** [docs/md_v2/api/arun_many.md:157-163](), [tests/test_multi_config.py:71-78](), [docs/examples/demo_multi_config_clean.py:149-150]()

---

# Page: Streaming and Batch Modes

# Streaming and Batch Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/__init__.py](crawl4ai/__init__.py)
- [crawl4ai/async_configs.py](crawl4ai/async_configs.py)
- [crawl4ai/async_crawler_strategy.py](crawl4ai/async_crawler_strategy.py)
- [crawl4ai/async_database.py](crawl4ai/async_database.py)
- [crawl4ai/async_dispatcher.py](crawl4ai/async_dispatcher.py)
- [crawl4ai/async_webcrawler.py](crawl4ai/async_webcrawler.py)
- [crawl4ai/browser_manager.py](crawl4ai/browser_manager.py)
- [crawl4ai/content_scraping_strategy.py](crawl4ai/content_scraping_strategy.py)
- [crawl4ai/models.py](crawl4ai/models.py)
- [deploy/docker/c4ai-doc-context.md](deploy/docker/c4ai-doc-context.md)
- [docs/md_v2/advanced/multi-url-crawling.md](docs/md_v2/advanced/multi-url-crawling.md)
- [docs/md_v2/core/cache-modes.md](docs/md_v2/core/cache-modes.md)
- [docs/md_v2/core/local-files.md](docs/md_v2/core/local-files.md)
- [tests/browser/test_page_reuse_race_condition.py](tests/browser/test_page_reuse_race_condition.py)

</details>



## Purpose and Scope

This document explains the two result delivery modes available in Crawl4AI's multi-URL crawling system: **batch mode** (default) and **streaming mode**. These modes determine how `CrawlResult` objects are returned from `arun_many()` operations, with different implications for memory usage, latency, and processing patterns.

For information about the dispatchers that power multi-URL crawling, see [6.1 Dispatchers and Concurrency](). For memory management specifics, see [6.3 Memory Adaptive Crawling]().

---

## Conceptual Overview

Multi-URL crawling produces a sequence of `CrawlResult` objects, one per URL. The system offers two strategies for delivering these results:

| Mode | Return Type | Behavior | Memory Profile |
|------|-------------|----------|----------------|
| **Batch** | `List[CrawlResult]` | Collects all results, returns when complete | O(n) - all results in memory |
| **Streaming** | `AsyncGenerator[CrawlResult, None]` | Yields results as they complete | O(1) - results released after processing |

**Batch mode** is the default behavior where `arun_many()` waits for all URLs to be crawled and returns a complete list. This is simpler to use but requires holding all results in memory.

**Streaming mode** yields results individually via an `AsyncGenerator` as soon as each URL completes crawling. This enables immediate processing and releases memory after each result is consumed.

**Sources**: [crawl4ai/async_dispatcher.py:374-468](), [crawl4ai/async_dispatcher.py:529-619](), [docs/md_v2/advanced/multi-url-crawling.md:7-18]()

---

## Implementation Architecture

### Dispatcher Method Routing

The system routes between batch and streaming implementations based on the `stream` parameter in `CrawlerRunConfig` [crawl4ai/async_configs.py:217-250](). When `arun_many` is called on the `AsyncWebCrawler` [crawl4ai/async_webcrawler.py:95](), it delegates the execution to a dispatcher.

### Natural Language to Code Entity Space: Dispatcher Routing
Title: Dispatcher Execution Flow
```mermaid
graph TB
    User["User: AsyncWebCrawler.arun_many()"]
    Config["CrawlerRunConfig<br/>stream: bool"]
    
    Dispatcher["BaseDispatcher"]
    
    BatchMethod["MemoryAdaptiveDispatcher.run_urls()<br/>→ List[CrawlerTaskResult]"]
    StreamMethod["MemoryAdaptiveDispatcher.run_urls_stream()<br/>→ AsyncGenerator"]
    
    BatchCollect["Result Collection<br/>results.append()"]
    StreamYield["Result Yielding<br/>yield result"]
    
    BatchReturn["Return List[CrawlResult]"]
    StreamAsync["AsyncGenerator Protocol"]
    
    User --> Config
    Config --> Dispatcher
    
    Dispatcher -->|"stream=False"| BatchMethod
    Dispatcher -->|"stream=True"| StreamMethod
    
    BatchMethod --> BatchCollect
    StreamMethod --> StreamYield
    
    BatchCollect --> BatchReturn
    StreamYield --> StreamAsync
```

**Sources**: [crawl4ai/async_dispatcher.py:374-468](), [crawl4ai/async_dispatcher.py:529-619](), [crawl4ai/async_webcrawler.py:650-710]()

---

## Batch Mode Processing

### Core Implementation

Batch mode is implemented in `MemoryAdaptiveDispatcher.run_urls()` and `SemaphoreDispatcher.run_urls()`. The key characteristic is accumulating all results in a list before returning.

### Natural Language to Code Entity Space: Batch Mode
Title: Batch Result Accumulation
```mermaid
graph TB
    subgraph "MemoryAdaptiveDispatcher.run_urls()"
        Init["Initialize<br/>task_queue, active_tasks"]
        MemMon["Start Memory Monitor<br/>_memory_monitor_task()"]
        ResultList["results = []"]
        
        Loop["Process Loop"]
        QueueTask["Get task from queue"]
        StartTask["Create crawl task<br/>crawl_url()"]
        WaitDone["Wait for completion<br/>asyncio.wait()"]
        AppendResult["results.append(result)"]
        
        CheckComplete{"All URLs<br/>processed?"}
        ReturnList["return results"]
    end
    
    Init --> MemMon
    MemMon --> ResultList
    ResultList --> Loop
    Loop --> QueueTask
    QueueTask --> StartTask
    StartTask --> WaitDone
    WaitDone --> AppendResult
    AppendResult --> CheckComplete
    CheckComplete -->|No| Loop
    CheckComplete -->|Yes| ReturnList
```

The implementation at [crawl4ai/async_dispatcher.py:374-468]() shows:

1. **Result Accumulation**: [crawl4ai/async_dispatcher.py:388]() `results = []` - empty list to collect all results.
2. **Task Processing Loop**: [crawl4ai/async_dispatcher.py:402-455]() Continuously processes URLs from the queue.
3. **Result Collection**: [crawl4ai/async_dispatcher.py:446-448]() Completed tasks append to `results` list.
4. **Final Return**: [crawl4ai/async_dispatcher.py:468]() `return results` - return complete list after all URLs processed.

**Key Methods**:
- `MemoryAdaptiveDispatcher.run_urls()` [crawl4ai/async_dispatcher.py:374-468]()
- `SemaphoreDispatcher.run_urls()` [crawl4ai/async_dispatcher.py:745-771]()

**Sources**: [crawl4ai/async_dispatcher.py:374-468](), [crawl4ai/async_dispatcher.py:745-771]()

---

## Streaming Mode Processing

### Core Implementation

Streaming mode is implemented in `MemoryAdaptiveDispatcher.run_urls_stream()`. Instead of accumulating results, it yields them immediately via `AsyncGenerator`.

Title: Streaming Execution Flow
```mermaid
graph TB
    subgraph "MemoryAdaptiveDispatcher.run_urls_stream()"
        Init["Initialize<br/>task_queue, active_tasks"]
        MemMon["Start Memory Monitor"]
        Counter["completed_count = 0"]
        
        Loop["Stream Loop"]
        QueueTask["Get task from queue"]
        StartTask["Create crawl task"]
        WaitDone["Wait for completion"]
        
        CheckRequeued{"Result<br/>requeued?"}
        IncrCount["completed_count += 1"]
        YieldResult["yield result"]
        
        CheckComplete{"completed_count<br/>< total_urls?"}
    end
    
    Init --> MemMon
    MemMon --> Counter
    Counter --> Loop
    Loop --> QueueTask
    QueueTask --> StartTask
    StartTask --> WaitDone
    WaitDone --> CheckRequeued
    CheckRequeued -->|No| IncrCount
    CheckRequeued -->|Yes| Loop
    IncrCount --> YieldResult
    YieldResult --> CheckComplete
    CheckComplete -->|Yes| Loop
    CheckComplete -->|No| End["Generator Exhausted"]
```

The implementation at [crawl4ai/async_dispatcher.py:529-619]() shows:

1. **No Result List**: Results are not accumulated in memory.
2. **Immediate Yielding**: [crawl4ai/async_dispatcher.py:598-604]() Each completed result is yielded via `yield result`.
3. **Requeue Handling**: [crawl4ai/async_dispatcher.py:602]() Requeued results (due to memory pressure) don't count toward completion.
4. **Completion Tracking**: [crawl4ai/async_dispatcher.py:603]() `completed_count` tracks actual completions vs. total URLs.

**Key Method**:
- `MemoryAdaptiveDispatcher.run_urls_stream()` [crawl4ai/async_dispatcher.py:529-619]()

**Sources**: [crawl4ai/async_dispatcher.py:529-619]()

---

## Configuration and Usage

### Enabling Streaming Mode

The `stream` parameter in `CrawlerRunConfig` controls the mode:

```python
from crawl4ai import CrawlerRunConfig

# Batch mode (default)
batch_config = CrawlerRunConfig(
    stream=False,  # or omit - False is default
)

# Streaming mode
stream_config = CrawlerRunConfig(
    stream=True,   # Enable streaming
)
```

**Sources**: [crawl4ai/async_configs.py:217-250](), [crawl4ai/async_dispatcher.py:374-619]()

### Streaming Mode Usage Pattern

The streaming implementation uses Python's `AsyncGenerator` protocol, which requires specific usage patterns. Note that `arun_many` is an `async` function that returns either a list or an async generator.

```python
# Note the 'await' before the async for loop
async for result in await crawler.arun_many(urls, config=config):
    # Process result immediately
    if result.success:
        await process_result(result)
    # Result memory can be released after this iteration
```

**Sources**: [docs/md_v2/advanced/multi-url-crawling.md:265-302](), [crawl4ai/async_webcrawler.py:650-710]()

---

## Memory and Performance Implications

### Memory Pressure Interaction

Both modes interact with `MemoryAdaptiveDispatcher`'s memory monitoring. The dispatcher enters "PRESSURE" mode when `current_memory_percent` exceeds `memory_threshold_percent` [crawl4ai/async_dispatcher.py:181-186]().

In streaming mode, consumed results allow the garbage collector to reclaim memory if not referenced elsewhere. In batch mode, the `results` list [crawl4ai/async_dispatcher.py:388]() holds references to every `CrawlResult` until the entire operation finishes, which can lead to high memory usage for large URL sets.

**Sources**: [crawl4ai/async_dispatcher.py:175-215](), [crawl4ai/async_dispatcher.py:388-468]()

### Comparison Matrix

| Aspect | Batch Mode | Streaming Mode |
|--------|------------|----------------|
| **Memory Usage** | O(n) - accumulates all results | O(1) - one result at a time |
| **Latency to First Result** | High - must complete all URLs | Low - yields immediately |
| **Total Execution Time** | Same as streaming | Same as batch |
| **Result Processing** | All at end | Progressive during crawl |
| **Simplicity** | Simpler - standard list iteration | Requires async iteration |
| **Dispatcher Support** | `MemoryAdaptive`, `Semaphore` | `MemoryAdaptive` |

**Sources**: [docs/md_v2/advanced/multi-url-crawling.md:6-18](), [crawl4ai/async_dispatcher.py:622-771]()

---

## Troubleshooting

### Streaming Mode Not Yielding Results

**Issue**: No results appear when using streaming mode.
**Cause**: Missing `await` before the `async for` loop. `arun_many` is a coroutine that returns a generator; you must await the coroutine to get the generator [docs/md_v2/advanced/multi-url-crawling.md:284-295]().

### Memory Still Growing in Streaming Mode

**Issue**: Memory usage grows despite using streaming mode.
**Possible Causes**:
1. Results are being stored in a user-defined list within the processing loop.
2. Extracted content contains large objects that aren't being released.
3. Tasks are being requeued frequently due to memory pressure, leading to a large `task_queue` [crawl4ai/async_dispatcher.py:170]().

**Sources**: [crawl4ai/async_dispatcher.py:529-619](), [docs/md_v2/advanced/multi-url-crawling.md:220-302]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/antibot_detector.py](crawl4ai/antibot_detector.py)
- [crawl4ai/deep_crawling/__init__.py](crawl4ai/deep_crawling/__init__.py)
- [crawl4ai/deep_crawling/bff_strategy.py](crawl4ai/deep_crawling/bff_strategy.py)
- [crawl4ai/deep_crawling/bfs_strategy.py](crawl4ai/deep_crawling/bfs_strategy.py)
- [crawl4ai/deep_crawling/crazy.py](crawl4ai/deep_crawling/crazy.py)
- [crawl4ai/deep_crawling/dfs_strategy.py](crawl4ai/deep_crawling/dfs_strategy.py)
- [crawl4ai/deep_crawling/filters.py](crawl4ai/deep_crawling/filters.py)
- [crawl4ai/deep_crawling/scorers.py](crawl4ai/deep_crawling/scorers.py)
- [docs/examples/dfs_crawl_demo.py](docs/examples/dfs_crawl_demo.py)
- [docs/md_v2/advanced/anti-bot-and-fallback.md](docs/md_v2/advanced/anti-bot-and-fallback.md)
- [docs/md_v2/advanced/proxy-security.md](docs/md_v2/advanced/proxy-security.md)
- [docs/md_v2/advanced/undetected-browser.md](docs/md_v2/advanced/undetected-browser.md)
- [tests/deep_crawling/__init__.py](tests/deep_crawling/__init__.py)
- [tests/deep_crawling/test_deep_crawl_cancellation.py](tests/deep_crawling/test_deep_crawl_cancellation.py)
- [tests/deep_crawling/test_deep_crawl_resume.py](tests/deep_crawling/test_deep_crawl_resume.py)
- [tests/deep_crawling/test_deep_crawl_resume_integration.py](tests/deep_crawling/test_deep_crawl_resume_integration.py)
- [tests/docker/test_filter_deep_crawl.py](tests/docker/test_filter_deep_crawl.py)
- [tests/general/test_bff_scoring.py](tests/general/test_bff_scoring.py)
- [tests/proxy/test_antibot_detector.py](tests/proxy/test_antibot_detector.py)
- [tests/test_cloud_bugs_batch.py](tests/test_cloud_bugs_batch.py)

</details>



This page provides a high-level overview of Crawl4AI's advanced crawling capabilities, including deep traversal, adaptive learning, dynamic content handling, and the extensible hooks system. These features enable the crawler to move beyond simple page fetching into complex, multi-stage information gathering.

## Architecture Overview

Advanced features in Crawl4AI are implemented through a modular architecture of strategies, filters, and configuration objects. This design allows features like deep crawling or proxy rotation to be composed and swapped without modifying the core `AsyncWebCrawler` logic.

### Core Components and Their Interactions

The following diagram illustrates how advanced features interface with the core crawler.

**Crawl4AI Advanced Feature Map**
```mermaid
graph TB
    subgraph "EntryPoints"
        AWC["AsyncWebCrawler<br/>[crawl4ai/async_webcrawler.py]"]
        ArunMany["arun_many()<br/>Multi-URL Entry"]
    end
    
    subgraph "AdvancedTraversalLayer"
        DeepCrawl["DeepCrawlStrategy<br/>[crawl4ai/deep_crawling/base_strategy.py]"]
        BFS["BFSDeepCrawlStrategy<br/>[crawl4ai/deep_crawling/bfs_strategy.py]"]
        DFS["DFSDeepCrawlStrategy<br/>[crawl4ai/deep_crawling/dfs_strategy.py]"]
        BFF["BestFirstCrawlingStrategy<br/>[crawl4ai/deep_crawling/bff_strategy.py]"]
        
        Adaptive["AdaptiveCrawler<br/>[crawl4ai/adaptive_crawler.py]"]
    end
    
    subgraph "FilteringScoring"
        FilterChain["FilterChain<br/>[crawl4ai/deep_crawling/filters.py]"]
        URLScorer["URLScorer<br/>[crawl4ai/deep_crawling/scorers.py]"]
        Detector["AntibotDetector<br/>[crawl4ai/antibot_detector.py]"]
    end
    
    subgraph "ConfigurationSecurity"
        RunConfig["CrawlerRunConfig<br/>[crawl4ai/models.py]"]
        ProxyConfig["ProxyConfig<br/>[crawl4ai/models.py]"]
        Hooks["Hook System<br/>[crawl4ai/async_crawler_strategy.py]"]
    end
    
    AWC --> ArunMany
    ArunMany --> RunConfig
    RunConfig --> DeepCrawl
    RunConfig --> ProxyConfig
    
    DeepCrawl --> BFS
    DeepCrawl --> DFS
    DeepCrawl --> BFF
    
    DeepCrawl --> FilterChain
    DeepCrawl --> URLScorer
    
    AWC --> Detector
    AWC --> Hooks
```
Sources: [crawl4ai/async_webcrawler.py:1-100](), [crawl4ai/deep_crawling/__init__.py:1-47](), [crawl4ai/deep_crawling/bfs_strategy.py:16-39](), [crawl4ai/deep_crawling/bff_strategy.py:22-50]()

## Deep Crawling

Deep crawling allows Crawl4AI to discover and follow links automatically based on specific traversal strategies. Unlike standard crawling, which requires a list of URLs, deep crawling starts from a seed URL and explores the site graph.

*   **Strategies**: Supports Breadth-First (`BFSDeepCrawlStrategy`), Depth-First (`DFSDeepCrawlStrategy`), and Priority-based (`BestFirstCrawlingStrategy`) [crawl4ai/deep_crawling/__init__.py:2-5]().
*   **State Management**: Includes support for `resume_state` to recover from crashes and `on_state_change` callbacks for progress tracking [crawl4ai/deep_crawling/bfs_strategy.py:34-38](), [crawl4ai/deep_crawling/bff_strategy.py:45-47]().
*   **Limits**: Traversal is controlled via `max_depth` and `max_pages` to prevent infinite loops [crawl4ai/deep_crawling/bfs_strategy.py:40-45]().

For details, see [Deep Crawling](#7.1).

## Link Analysis and Filtering

To ensure deep crawling stays relevant, Crawl4AI employs an optimized filtering and scoring pipeline.

*   **FilterChain**: A composite of multiple `URLFilter` objects (e.g., `URLPatternFilter`, `DomainFilter`) that determines if a discovered link should be queued [crawl4ai/deep_crawling/filters.py:69-75]().
*   **URL Scoring**: The `URLScorer` assigns weights to links based on keywords, path depth, or content relevance [crawl4ai/deep_crawling/scorers.py:1-50]().
*   **Performance**: Filters are optimized using `__slots__` and concurrent application via `asyncio.gather` [crawl4ai/deep_crawling/filters.py:43-116]().

For details, see [Link Analysis and Filtering](#7.2).

## Anti-Bot Detection and Fallback

Crawl4AI includes a sophisticated heuristics engine to detect when a crawl has been blocked by anti-bot systems like Cloudflare, Akamai, or PerimeterX.

*   **Heuristics**: Uses tiered detection including structural markers (Tier 1), content patterns on short pages (Tier 2), and structural integrity checks (Tier 3) [crawl4ai/antibot_detector.py:22-111]().
*   **Data Detection**: Specifically handles browser-rendered JSON/XML to avoid false positives on API-like responses [crawl4ai/antibot_detector.py:121-135]().
*   **Escalation**: When a block is detected, the system can escalate through a list of proxies or trigger a `fallback_fetch_function` [docs/md_v2/advanced/anti-bot-and-fallback.md:28-42]().

For details, see [Proxy and Security](#7.6).

## Virtual Scroll and Dynamic Content

Crawl4AI handles modern web applications that use infinite scroll or lazy loading through `VirtualScrollConfig`.

*   **Detection**: Identifies if content is appended or replaced during scrolling.
*   **Wait Conditions**: Configurable delays and selector-based wait conditions ensure content is fully rendered before capture.

For details, see [Virtual Scroll and Dynamic Content](#7.3).

## Hooks System

The hook system allows developers to inject custom logic at specific points in the crawling lifecycle, such as after a browser is created or before a page is navigated.

**Crawler Lifecycle and Hook Points**
```mermaid
sequenceDiagram
    participant User as User Code
    participant Strategy as AsyncPlaywrightCrawlerStrategy
    participant Page as Browser Page
    
    User->>Strategy: set_hook("on_browser_created", ...)
    Strategy->>Strategy: execute_hook("on_browser_created")
    Strategy->>Page: New Page Context
    Strategy->>Strategy: execute_hook("on_page_context_created")
    Strategy->>Page: goto(url)
    Strategy->>Strategy: execute_hook("before_goto")
    Page-->>Strategy: Response
    Strategy->>Strategy: execute_hook("after_goto")
    Strategy->>Strategy: execute_hook("before_retrieve_html")
    Strategy->>User: CrawlResult
```
Sources: [crawl4ai/async_crawler_strategy.py:161-186](), [crawl4ai/async_crawler_strategy.py:554-700]()

For details, see [Hooks System](#7.5).

## Proxy and Security

Security features protect the crawler's identity and manage network access.

*   **Proxy Management**: Supports `ProxyConfig` for authenticated proxies and `ProxyRotationStrategy` for cycling through multiple IPs [docs/md_v2/advanced/proxy-security.md:5-116]().
*   **SSL Analysis**: Can perform per-request SSL certificate analysis to inspect subject, issuer, and validity [docs/md_v2/advanced/proxy-security.md:170-208]().
*   **Stealth Mode**: Includes anti-detection headers and browser fingerprinting protection.

For details, see [Proxy and Security](#7.6).

## URL Seeding and Domain Mapping

Crawl4AI provides tools for large-scale discovery before the high-resource browser phase.

*   **AsyncUrlSeeder**: Discovers URLs from external sources like sitemaps or the Common Crawl index.
*   **DomainMapper**: Performs comprehensive domain reconnaissance including subdomains across multiple sources.

For details, see [URL Seeding and Domain Mapping](#7.4).

## C4A-Script: Web Automation DSL

Crawl4AI introduces a domain-specific language for visual web automation. This allows for complex multi-step interactions, form filling, and data extraction using a human-readable syntax or a Blockly-based editor.

For details, see [C4A-Script: Web Automation DSL](#7.8).

## Network and Console Capture

For debugging and deep analysis, Crawl4AI can capture low-level browser events.

*   **Network Capture**: Logs all network requests and responses made by the page [docs/md_v2/advanced/proxy-security.md:185-208]().
*   **Console Capture**: Captures browser console logs (warnings, errors, info) for analysis of client-side failures.

For details, see [Network and Console Capture](#7.9).

---

# Page: Deep Crawling

# Deep Crawling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/deep_crawling/__init__.py](crawl4ai/deep_crawling/__init__.py)
- [crawl4ai/deep_crawling/base_strategy.py](crawl4ai/deep_crawling/base_strategy.py)
- [crawl4ai/deep_crawling/bff_strategy.py](crawl4ai/deep_crawling/bff_strategy.py)
- [crawl4ai/deep_crawling/bfs_strategy.py](crawl4ai/deep_crawling/bfs_strategy.py)
- [crawl4ai/deep_crawling/crazy.py](crawl4ai/deep_crawling/crazy.py)
- [crawl4ai/deep_crawling/dfs_strategy.py](crawl4ai/deep_crawling/dfs_strategy.py)
- [crawl4ai/deep_crawling/filters.py](crawl4ai/deep_crawling/filters.py)
- [crawl4ai/deep_crawling/scorers.py](crawl4ai/deep_crawling/scorers.py)
- [crawl4ai/user_agent_generator.py](crawl4ai/user_agent_generator.py)
- [docs/examples/deep_crawl_cancellation.py](docs/examples/deep_crawl_cancellation.py)
- [docs/examples/deep_crawl_crash_recovery.py](docs/examples/deep_crawl_crash_recovery.py)
- [docs/examples/deepcrawl_example.py](docs/examples/deepcrawl_example.py)
- [docs/examples/dfs_crawl_demo.py](docs/examples/dfs_crawl_demo.py)
- [docs/examples/identity_based_browsing.py](docs/examples/identity_based_browsing.py)
- [docs/examples/prefetch_two_phase_crawl.py](docs/examples/prefetch_two_phase_crawl.py)
- [docs/md_v2/core/deep-crawling.md](docs/md_v2/core/deep-crawling.md)
- [tests/deep_crawling/__init__.py](tests/deep_crawling/__init__.py)
- [tests/deep_crawling/test_deep_crawl_cancellation.py](tests/deep_crawling/test_deep_crawl_cancellation.py)
- [tests/deep_crawling/test_deep_crawl_contextvar.py](tests/deep_crawling/test_deep_crawl_contextvar.py)
- [tests/deep_crawling/test_deep_crawl_resume.py](tests/deep_crawling/test_deep_crawl_resume.py)
- [tests/deep_crawling/test_deep_crawl_resume_integration.py](tests/deep_crawling/test_deep_crawl_resume_integration.py)
- [tests/docker/test_filter_deep_crawl.py](tests/docker/test_filter_deep_crawl.py)
- [tests/general/test_bff_scoring.py](tests/general/test_bff_scoring.py)

</details>



Deep crawling is Crawl4AI's system for systematically discovering and extracting content from multiple interconnected pages on a website. Unlike single-page crawling, deep crawling follows links to explore an entire site structure, applying filters and scoring mechanisms to control which pages to visit and in what order.

**Scope**: This document covers the technical implementation of deep crawl strategy classes (`BFSDeepCrawlStrategy`, `DFSDeepCrawlStrategy`, `BestFirstCrawlingStrategy`), the URL filtering system, scoring mechanisms, crash recovery, and prefetch mode.

---

## 1. Overview and Architecture

### 1.1 Core Concept

Deep crawling starts from a seed URL and systematically explores linked pages up to a specified depth. The system maintains a frontier of URLs to visit, applies filters to exclude irrelevant pages, and uses scorers to prioritize which pages to crawl first.

**Key Components**:
- **Strategy**: Controls traversal order (BFS, DFS, or Best-First).
- **Filters**: Determine which URLs are eligible for crawling via `FilterChain` [crawl4ai/deep_crawling/filters.py:69-74]().
- **Scorers**: Assign priority scores to URLs for ordering [crawl4ai/deep_crawling/scorers.py:63-69]().
- **State Management**: Tracks visited URLs, current depth, and supports cancellation/recovery [crawl4ai/deep_crawling/bfs_strategy.py:53-61]().

### Deep Crawl Architecture

The following diagram illustrates the flow from a seed URL through the traversal strategies to result generation.

Title: Deep Crawl System Data Flow
```mermaid
graph TB
    SeedURL["Seed URL<br/>(depth 0)"]
    Strategy["DeepCrawlStrategy<br/>(BFS / DFS / BestFirst)"]
    Frontier["URL Frontier<br/>(Queue / Stack / Priority Queue)"]
    
    subgraph "URL Validation & Scoring"
        FilterChain["FilterChain.apply()<br/>(filters.py)"]
        URLScorer["URLScorer.score()<br/>(scorers.py)"]
        CanProcess["can_process_url()"]
    end
    
    subgraph "Execution Pipeline"
        Crawler["AsyncWebCrawler.arun_many()"]
        Result["CrawlResult<br/>(metadata: depth, parent)"]
        Discovery["link_discovery()"]
    end
    
    subgraph "Persistence & Control"
        StateCB["on_state_change()"]
        Cancel["_check_cancellation()"]
    end
    
    SeedURL --> Strategy
    Strategy --> Frontier
    Frontier --> CanProcess
    CanProcess --> FilterChain
    FilterChain --> URLScorer
    URLScorer --> Crawler
    Crawler --> Result
    Result --> Discovery
    Discovery --> Frontier
    
    Crawler -.->|After each batch| StateCB
    Cancel -.->|Before each URL| Strategy
```
Sources: [crawl4ai/deep_crawling/bfs_strategy.py:16-45](), [crawl4ai/deep_crawling/filters.py:91-116](), [crawl4ai/deep_crawling/bff_strategy.py:22-50]()

---

## 2. Strategy Implementations

### 2.1 BFSDeepCrawlStrategy (Breadth-First)
The `BFSDeepCrawlStrategy` explores all links at depth `N` before moving to `N+1` [crawl4ai/deep_crawling/bfs_strategy.py:16-24](). It uses a level-by-level approach, collecting all valid links from one level to form the next [crawl4ai/deep_crawling/bfs_strategy.py:133-146]().

- **Key Method**: `_arun_batch` and `_arun_stream` handle the loop of crawling the `current_level` and discovering the `next_level` [crawl4ai/deep_crawling/bfs_strategy.py:214-230]().
- **Link Discovery**: `link_discovery` extracts internal/external links, normalizes them, and filters them before adding to the next level [crawl4ai/deep_crawling/bfs_strategy.py:158-185]().

### 2.2 DFSDeepCrawlStrategy (Depth-First)
Inherits from `BFSDeepCrawlStrategy` but overrides the traversal to use a stack (`LIFO`) [crawl4ai/deep_crawling/dfs_strategy.py:10-18](). It fully explores one branch before backtracking.

- **Deduplication**: Uses a specialized `_dfs_seen` set to drop duplicate links at discovery time [crawl4ai/deep_crawling/dfs_strategy.py:20-22]().
- **Implementation**: Pops from a stack of `(url, parent, depth)` tuples and processes them individually via `crawler.arun_many` with deep crawling disabled in the sub-config [crawl4ai/deep_crawling/dfs_strategy.py:71-78]().

### 2.3 BestFirstCrawlingStrategy (Priority-Based)
Prioritizes URLs based on a score assigned by a `URLScorer` [crawl4ai/deep_crawling/bff_strategy.py:22-35](). Higher-value pages are crawled first.

- **Priority Queue**: Uses an `asyncio.PriorityQueue` containing tuples of `(priority, tiebreaker, url, parent_url)` [crawl4ai/deep_crawling/bff_strategy.py:216-225]().
- **Scoring**: Scores are negated (since `PriorityQueue` is a min-heap) to ensure higher scores have higher priority [crawl4ai/deep_crawling/bff_strategy.py:220-223]().

### Strategy Comparison

Title: Strategy Class Hierarchy and Components
```mermaid
classDiagram
    class DeepCrawlStrategy {
        <<abstract>>
        +arun()
        +link_discovery()
        +can_process_url()
    }
    class BFSDeepCrawlStrategy {
        +max_depth: int
        +filter_chain: FilterChain
        +url_scorer: URLScorer
        +link_discovery()
    }
    class DFSDeepCrawlStrategy {
        -_dfs_seen: Set
        +_arun_batch()
    }
    class BestFirstCrawlingStrategy {
        +score_threshold: float
        -_arun_best_first()
    }

    DeepCrawlStrategy <|-- BFSDeepCrawlStrategy
    BFSDeepCrawlStrategy <|-- DFSDeepCrawlStrategy
    DeepCrawlStrategy <|-- BestFirstCrawlingStrategy
    BFSDeepCrawlStrategy --> FilterChain : uses
    BFSDeepCrawlStrategy --> URLScorer : uses
```
Sources: [crawl4ai/deep_crawling/bfs_strategy.py:16-45](), [crawl4ai/deep_crawling/dfs_strategy.py:10-18](), [crawl4ai/deep_crawling/bff_strategy.py:22-50]()

---

## 3. URL Filtering and Scoring

### 3.1 FilterChain
The `FilterChain` manages a collection of `URLFilter` objects [crawl4ai/deep_crawling/filters.py:69-75](). It applies filters concurrently using `asyncio.gather` when filters are awaitable [crawl4ai/deep_crawling/filters.py:91-116]().

- **URLPatternFilter**: Uses glob-style patterns (e.g., `*.html`) or regex for fast matching [crawl4ai/deep_crawling/filters.py:119-132](). It categorizes patterns into `SUFFIX`, `PREFIX`, `DOMAIN`, or `REGEX` for optimized execution [crawl4ai/deep_crawling/filters.py:165-183]().
- **DomainFilter**: Restricts crawling to specific allowed domains or blocks specific domains [crawl4ai/deep_crawling/filters.py:179-182]().
- **ContentRelevanceFilter**: Uses query-based relevance to filter discovered links based on text content [crawl4ai/deep_crawling/filters.py:176-180]().

### 3.2 URLScorer
The base `URLScorer` class defines the interface for assigning numeric values to URLs [crawl4ai/deep_crawling/scorers.py:63-70]().

- **KeywordRelevanceScorer**: Scores based on the presence of keywords in the URL string [crawl4ai/deep_crawling/scorers.py:160-168]().
- **CompositeScorer**: Combines multiple scorers with weights to produce a final normalized score [crawl4ai/deep_crawling/scorers.py:91-114]().
- **PathDepthScorer**: Penalizes or rewards URLs based on their directory depth [crawl4ai/deep_crawling/scorers.py:190-196]().

Sources: [crawl4ai/deep_crawling/filters.py:1-200](), [crawl4ai/deep_crawling/scorers.py:63-145]()

---

## 4. Crash Recovery and State Management

### 4.1 State Tracking
Strategies track their progress using `visited` sets and depth maps [crawl4ai/deep_crawling/bfs_strategy.py:218-225](). They support an `on_state_change` callback that is triggered whenever a new URL is successfully processed [crawl4ai/deep_crawling/bfs_strategy.py:269-281]().

### 4.2 Resume Support
Strategies accept a `resume_state` dictionary during initialization [crawl4ai/deep_crawling/bfs_strategy.py:35-36]().
- If provided, the strategy initializes its internal frontier (queue/stack/priority queue) and `visited` sets from this dictionary instead of starting fresh [crawl4ai/deep_crawling/bfs_strategy.py:218-235]().
- This allows long-running crawls to be interrupted (e.g., container restart) and resumed without re-crawling existing pages.

### 4.3 Cancellation
Strategies provide a `cancel()` method which sets an internal `asyncio.Event` [crawl4ai/deep_crawling/bfs_strategy.py:84-91]().
- The main traversal loops check `_check_cancellation()` before processing each URL or batch [crawl4ai/deep_crawling/bfs_strategy.py:103-131]().
- It also supports an external `should_cancel` callback for dynamic cancellation logic (e.g., checking a flag) [crawl4ai/deep_crawling/bfs_strategy.py:116-126]().

Sources: [crawl4ai/deep_crawling/bfs_strategy.py:34-131](), [crawl4ai/deep_crawling/dfs_strategy.py:46-63](), [crawl4ai/deep_crawling/bff_strategy.py:68-144]()

---

## 5. Prefetch Mode

Prefetch mode is a configuration option that optimizes for fast URL discovery [docs/md_v2/core/deep-crawling.md:13](). 

- When enabled, the crawler typically skips expensive operations like complex extraction strategies [docs/md_v2/core/deep-crawling.md:255-265]().
- This is often used in the first phase of a two-phase crawl:
    1. **Phase 1**: Deep crawl with a simple scraping strategy (e.g., `LXMLWebScrapingStrategy`) to discover all relevant URLs quickly.
    2. **Phase 2**: Use `arun_many` on the discovered URLs with full extraction settings or LLM processing.

Sources: [docs/md_v2/core/deep-crawling.md:13-14](), [docs/examples/prefetch_two_phase_crawl.py:1-20]()

---

## 6. Implementation Details

### Summary of Key Functions

| Class | Method | Role |
|-------|--------|------|
| `BFSDeepCrawlStrategy` | `link_discovery` | Extracts links from `CrawlResult`, normalizes them, and filters them for the next level [crawl4ai/deep_crawling/bfs_strategy.py:133-185](). |
| `DFSDeepCrawlStrategy` | `_arun_batch` | Implements the stack-based loop, popping URLs and pushing discovered children in reverse order [crawl4ai/deep_crawling/dfs_strategy.py:28-103](). |
| `BestFirstCrawlingStrategy` | `_arun_best_first` | Implements the priority-queue loop, yielding results as they are crawled [crawl4ai/deep_crawling/bff_strategy.py:204-265](). |
| `FilterChain` | `apply` | Orchestrates the sequential or concurrent execution of all registered filters [crawl4ai/deep_crawling/filters.py:91-116](). |
| `URLPatternFilter` | `_categorize_pattern` | Optimizes pattern matching by choosing the fastest algorithm (glob, regex, suffix) [crawl4ai/deep_crawling/filters.py:165-183](). |

Sources: [crawl4ai/deep_crawling/bfs_strategy.py:1-250](), [crawl4ai/deep_crawling/dfs_strategy.py:1-150](), [crawl4ai/deep_crawling/bff_strategy.py:1-300](), [crawl4ai/deep_crawling/filters.py:1-200]()

---

# Page: Link Analysis and Filtering

# Link Analysis and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/deep_crawling/__init__.py](crawl4ai/deep_crawling/__init__.py)
- [crawl4ai/deep_crawling/bff_strategy.py](crawl4ai/deep_crawling/bff_strategy.py)
- [crawl4ai/deep_crawling/bfs_strategy.py](crawl4ai/deep_crawling/bfs_strategy.py)
- [crawl4ai/deep_crawling/crazy.py](crawl4ai/deep_crawling/crazy.py)
- [crawl4ai/deep_crawling/dfs_strategy.py](crawl4ai/deep_crawling/dfs_strategy.py)
- [crawl4ai/deep_crawling/filters.py](crawl4ai/deep_crawling/filters.py)
- [crawl4ai/deep_crawling/scorers.py](crawl4ai/deep_crawling/scorers.py)
- [docs/blog/release-v0.7.1.md](docs/blog/release-v0.7.1.md)
- [docs/examples/dfs_crawl_demo.py](docs/examples/dfs_crawl_demo.py)
- [docs/examples/link_head_extraction_example.py](docs/examples/link_head_extraction_example.py)
- [docs/md_v2/core/crawler-result.md](docs/md_v2/core/crawler-result.md)
- [docs/md_v2/core/link-media.md](docs/md_v2/core/link-media.md)
- [tests/deep_crawling/__init__.py](tests/deep_crawling/__init__.py)
- [tests/deep_crawling/test_deep_crawl_cancellation.py](tests/deep_crawling/test_deep_crawl_cancellation.py)
- [tests/deep_crawling/test_deep_crawl_resume.py](tests/deep_crawling/test_deep_crawl_resume.py)
- [tests/deep_crawling/test_deep_crawl_resume_integration.py](tests/deep_crawling/test_deep_crawl_resume_integration.py)
- [tests/docker/test_filter_deep_crawl.py](tests/docker/test_filter_deep_crawl.py)
- [tests/general/test_bff_scoring.py](tests/general/test_bff_scoring.py)
- [tests/test_link_extractor.py](tests/test_link_extractor.py)

</details>



This document describes Crawl4AI's link analysis and filtering system, which provides two complementary capabilities for intelligent crawling:

1.  **Link Scoring**: A multi-layer scoring mechanism that ranks links by quality and relevance.
2.  **URL Filtering**: Composable filters that determine which links to follow during deep crawling.

Together, these features enable focused crawling, research automation, and content discovery by identifying the most valuable links while excluding irrelevant ones.

## Overview

Crawl4AI provides two orthogonal systems for link management:

### Link Scoring System

The scoring system evaluates extracted links through independent layers that combine to produce a final ranking. Configuration is managed via `LinkPreviewConfig` [crawl4ai/async_configs.py:128-128]() and enabled through `CrawlerRunConfig.score_links` [docs/examples/link_head_extraction_example.py:43-43]().

**Primary use cases:**
*   Prioritizing which links to follow first in deep crawls (e.g., in `BestFirstCrawlingStrategy` [crawl4ai/deep_crawling/bff_strategy.py:22-35]()).
*   Identifying high-quality content for research.
*   Ranking links for AI-powered content discovery.

### URL Filtering System

The filtering system uses composable filter classes from `crawl4ai.deep_crawling.filters` [crawl4ai/deep_crawling/filters.py:40-41]() to determine which URLs should be followed during deep crawling. Filters can be chained together using `FilterChain` [crawl4ai/deep_crawling/filters.py:69-77]() to create complex filtering logic.

**Primary use cases:**
*   Excluding navigation, footer, and administrative pages.
*   Limiting crawls to specific domains or URL patterns.
*   Filtering by content type or SEO quality.
*   Semantic relevance filtering using LLMs or BM25.

Title: "Link Analysis and Scoring Pipeline"
```mermaid
graph TB
    subgraph "Input Configuration"
        CrawlerRunConfig["CrawlerRunConfig"]
        LinkPreviewConfig["LinkPreviewConfig"]
        QueryParam["query parameter"]
    end
    
    subgraph "HTML Processing"
        Page["Crawled Page HTML"]
        LinkExtractor["HTML Link Extractor"]
        RawLinks["List[Link] objects"]
    end
    
    subgraph "Scoring Layers"
        IntrinsicScorer["Intrinsic Scoring<br/>(DOM position, attributes)"]
        ContextualScorer["Contextual Scoring<br/>(BM25 Algorithm)"]
    end
    
    subgraph "Calculation & Filtering"
        CombineScores["calculate_total_score()"]
        WeightFormula["0.7 * Intrinsic + 0.3 * Contextual"]
        ThresholdFilter["filter by score_threshold"]
        SortByScore["sort by total_score DESC"]
    end
    
    subgraph "Output in CrawlResult"
        CrawlResultLinks["CrawlResult.links"]
        InternalLinks["internal: List[Dict]"]
        ExternalLinks["external: List[Dict]"]
    end
    
    CrawlerRunConfig --> LinkPreviewConfig
    LinkPreviewConfig --> QueryParam
    
    Page --> LinkExtractor
    LinkExtractor --> RawLinks
    
    RawLinks --> IntrinsicScorer
    RawLinks --> ContextualScorer
    
    IntrinsicScorer --> CombineScores
    ContextualScorer --> CombineScores
    CombineScores --> WeightFormula
    WeightFormula --> ThresholdFilter
    ThresholdFilter --> SortByScore
    
    SortByScore --> CrawlResultLinks
    CrawlResultLinks --> InternalLinks
    CrawlResultLinks --> ExternalLinks
```
Sources: [crawl4ai/deep_crawling/bff_strategy.py:178-215](), [docs/md_v2/core/link-media.md:110-120](), [docs/examples/link_head_extraction_example.py:31-45]()

## Link Scoring Architecture

The scoring system evaluates links based on their structure and relevance to a provided query.

### Scoring Layers

1.  **Intrinsic Scoring**: Evaluates link quality based on structural indicators like DOM position, anchor text length, and URL structure. This is stored in the `intrinsic_score` attribute of the `Link` model [tests/test_link_extractor.py:92-96]().
2.  **Contextual Scoring**: Measures relevance to a user query using algorithms like BM25 [docs/md_v2/core/link-media.md:118-118](). This requires a `query` string in the `LinkPreviewConfig` [docs/examples/link_head_extraction_example.py:39-39]().
3.  **Total Score**: A weighted combination of intrinsic and contextual scores [tests/test_link_extractor.py:107-110]().

### Configuration Parameters

The `LinkPreviewConfig` class [crawl4ai/async_configs.py:128-128]() controls the behavior:
*   `query`: The search string for contextual relevance [docs/examples/link_head_extraction_example.py:39-39]().
*   `score_threshold`: Minimum score required for a link to be included in results [docs/examples/link_head_extraction_example.py:104-104]().
*   `max_links`: Limit on the number of links to process [docs/examples/link_head_extraction_example.py:36-36]().

Sources: [docs/md_v2/core/link-media.md:139-150](), [tests/test_link_extractor.py:85-113](), [docs/examples/link_head_extraction_example.py:31-45]()

## URL Filtering System

The filtering system provides optimized classes for controlling traversal during deep crawling.

### FilterChain

`FilterChain` [crawl4ai/deep_crawling/filters.py:69-77]() is the primary container for filters. It applies filters concurrently when they are awaitable [crawl4ai/deep_crawling/filters.py:91-103]() and supports short-circuiting: if any sync filter returns `False`, the URL is rejected immediately [crawl4ai/deep_crawling/filters.py:101-103](). It also tracks performance via `FilterStats` [crawl4ai/deep_crawling/filters.py:20-25]().

### URLPatternFilter

`URLPatternFilter` [crawl4ai/deep_crawling/filters.py:119-121]() balances speed and completeness by categorizing patterns into suffixes, prefixes, domains, or regex [crawl4ai/deep_crawling/filters.py:133-139]().

**Key Features:**
*   **Glob Support**: Automatically translates glob patterns (e.g., `*.html`, `/foo/*`) into optimized matchers [crawl4ai/deep_crawling/filters.py:174-183]().
*   **Specialized Categorization**: Patterns are categorized as `SUFFIX`, `PREFIX`, `DOMAIN`, `PATH`, or `REGEX` for efficient processing [crawl4ai/deep_crawling/filters.py:133-139]().
*   **Reverse Logic**: Can be inverted to act as an exclusion list via the `reverse` parameter [crawl4ai/deep_crawling/filters.py:153-153]().

### DomainFilter

`DomainFilter` [crawl4ai/deep_crawling/__init__.py:9-9]() restricts crawling to specific domains or blocks undesirable ones. It is essential for keeping a deep crawl within the boundaries of the target site.

### ContentRelevanceFilter

`ContentRelevanceFilter` [crawl4ai/deep_crawling/filters.py:13-13]() uses semantic analysis or BM25 to filter URLs based on a query and a threshold [tests/docker/test_filter_deep_crawl.py:176-180]().

Title: "Bridging Natural Language Intent to Code Filters"
```mermaid
graph TD
    subgraph "Code Entity Space"
        FilterChain["FilterChain class"]
        URLPatternFilter["URLPatternFilter class"]
        DomainFilter["DomainFilter class"]
        ContentRelevanceFilter["ContentRelevanceFilter class"]
    end
    
    subgraph "Natural Language Space"
        Logic["'Only crawl the documentation'"]
        StayHome["'Stay on the same website'"]
        Topic["'Must be about machine learning'"]
    end
    
    Logic -.-> URLPatternFilter
    StayHome -.-> DomainFilter
    Topic -.-> ContentRelevanceFilter
    
    URLPatternFilter --> FilterChain
    DomainFilter --> FilterChain
    ContentRelevanceFilter --> FilterChain
    
    FilterChain --> Apply["apply(url)"]
```
Sources: [crawl4ai/deep_crawling/filters.py:69-121](), [tests/docker/test_filter_deep_crawl.py:167-181]()

## Link Scoring in Deep Crawling

Scoring is deeply integrated into traversal strategies, especially the `BestFirstCrawlingStrategy` [crawl4ai/deep_crawling/bff_strategy.py:22-35]().

### Priority Queue Traversal

The `BestFirstCrawlingStrategy` uses a priority queue to ensure higher-value pages (based on their score) are crawled first [crawl4ai/deep_crawling/bff_strategy.py:26-28]().

1.  **Link Discovery**: During `link_discovery` [crawl4ai/deep_crawling/bff_strategy.py:146-154](), links are extracted from a `CrawlResult`.
2.  **Scoring**: If a `URLScorer` is provided, each discovered URL is scored [crawl4ai/deep_crawling/bff_strategy.py:202-202]().
3.  **Thresholding**: URLs with scores below the `score_threshold` are skipped [crawl4ai/deep_crawling/bff_strategy.py:205-209]().
4.  **Priority**: URLs are pushed onto the priority queue using their score as the priority value [crawl4ai/deep_crawling/bff_strategy.py:215-215]().

### URL Scorers

Various scorers are available in `crawl4ai.deep_crawling.scorers` [crawl4ai/deep_crawling/scorers.py:1-24]():
*   **KeywordRelevanceScorer**: Scores based on keyword frequency in the URL [crawl4ai/deep_crawling/scorers.py:17-17]().
*   **PathDepthScorer**: Penalizes deeply nested URLs to favor flatter site structures [crawl4ai/deep_crawling/scorers.py:22-22]().
*   **CompositeScorer**: Combines multiple scorers with weights [crawl4ai/deep_crawling/scorers.py:19-19]().

Title: "Priority-Based Traversal Flow"
```mermaid
graph LR
    subgraph "Strategy: BestFirstCrawlingStrategy"
        PQ["Priority Queue"]
        Discovery["link_discovery()"]
        Scorer["URLScorer.score(url)"]
    end
    
    Discovery --> Scorer
    Scorer --> Threshold{"Score >= Threshold?"}
    Threshold -->|Yes| PQ
    Threshold -->|No| Skip["Skip URL"]
    
    PQ --> Next["Pop Highest Score URL"]
    Next --> Process["crawler.arun_many()"]
```
Sources: [crawl4ai/deep_crawling/bff_strategy.py:22-50](), [crawl4ai/deep_crawling/bff_strategy.py:146-215](), [crawl4ai/deep_crawling/scorers.py:16-24]()

## Link Head Extraction

The `LinkPreviewConfig` enables a specialized "head extraction" mode [docs/examples/link_head_extraction_example.py:33-41](). This process fetches the `<head>` section of discovered links to gather rich metadata without downloading the full page body.

### Metadata Extraction

When enabled, the crawler performs concurrent requests to gather:
*   **Page Title**: Extracted from `<title>` tags [docs/examples/link_head_extraction_example.py:80-80]().
*   **Meta Description**: Extracted from `<meta name="description">` [docs/examples/link_head_extraction_example.py:81-81]().
*   **OpenGraph Tags**: Social media metadata gathered via the `HeadPeekr` utility [crawl4ai/deep_crawling/filters.py:14-14]().

This metadata is stored in the `head_data` field of the link dictionary [docs/examples/link_head_extraction_example.py:54-55](). This rich context is then used to refine the `contextual_score` when a query is provided [docs/examples/link_head_extraction_example.py:138-139]().

Sources: [docs/md_v2/core/link-media.md:110-120](), [docs/examples/link_head_extraction_example.py:31-84](), [tests/test_link_extractor.py:78-82]()

---

# Page: Virtual Scroll and Dynamic Content

# Virtual Scroll and Dynamic Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/js_snippet/flatten_shadow_dom.js](crawl4ai/js_snippet/flatten_shadow_dom.js)
- [docs/examples/assets/instagram_grid_result.png](docs/examples/assets/instagram_grid_result.png)
- [docs/examples/assets/virtual_scroll_append_only.html](docs/examples/assets/virtual_scroll_append_only.html)
- [docs/examples/assets/virtual_scroll_instagram_grid.html](docs/examples/assets/virtual_scroll_instagram_grid.html)
- [docs/examples/assets/virtual_scroll_news_feed.html](docs/examples/assets/virtual_scroll_news_feed.html)
- [docs/examples/assets/virtual_scroll_twitter_like.html](docs/examples/assets/virtual_scroll_twitter_like.html)
- [docs/examples/shadow_dom_crawling.py](docs/examples/shadow_dom_crawling.py)
- [docs/examples/virtual_scroll_example.py](docs/examples/virtual_scroll_example.py)
- [docs/md_v2/advanced/lazy-loading.md](docs/md_v2/advanced/lazy-loading.md)
- [docs/md_v2/core/content-selection.md](docs/md_v2/core/content-selection.md)
- [docs/md_v2/core/page-interaction.md](docs/md_v2/core/page-interaction.md)
- [tests/general/test_flatten_shadow_dom.py](tests/general/test_flatten_shadow_dom.py)

</details>



## Purpose and Scope

This document covers Crawl4AI's virtual scroll capabilities for handling modern web applications that load content dynamically through infinite scroll, virtual scrolling, or DOM replacement patterns. It explains the `VirtualScrollConfig` class, automatic content change detection, and dynamic content strategies like Shadow DOM flattening and lazy-loading management.

For general JavaScript execution and wait conditions, see [AsyncCrawlerStrategy and Execution](2.2). For multi-page navigation, see [Deep Crawling](7.1).

---

## Overview

Modern web applications frequently use dynamic rendering techniques where:
- **Infinite scroll**: New content appends to the DOM as the user scrolls down [[docs/examples/assets/virtual_scroll_append_only.html:60-61]]().
- **Virtual scroll**: DOM elements are recycled/replaced to maintain constant memory usage, common in social media timelines [[docs/examples/assets/virtual_scroll_twitter_like.html:62-63]]().
- **Lazy loading**: Images or components load only when scrolling reaches specific viewport thresholds [[docs/md_v2/advanced/lazy-loading.md:1-3]]().
- **Shadow DOM**: Content is encapsulated in web components, making it invisible to standard page serialization [[crawl4ai/js_snippet/flatten_shadow_dom.js:1-10]]().

Crawl4AI handles these patterns by simulating user scroll behavior, detecting content changes, and flattening encapsulated trees into a single, LLM-friendly document.

Sources: [[docs/examples/assets/virtual_scroll_twitter_like.html:62-63]](), [[docs/md_v2/advanced/lazy-loading.md:1-3]](), [[crawl4ai/js_snippet/flatten_shadow_dom.js:1-10]]().

---

## Architecture Overview

The virtual scroll and dynamic content logic is orchestrated by `AsyncPlaywrightCrawlerStrategy` and configured via `CrawlerRunConfig`.

### System Data Flow

```mermaid
graph TB
    subgraph "Configuration Space"
        VSC["VirtualScrollConfig<br/>(container_selector, scroll_count)"]
        CRC["CrawlerRunConfig<br/>(virtual_scroll_config, flatten_shadow_dom)"]
    end
    
    subgraph "Execution Space (AsyncPlaywrightCrawlerStrategy)"
        CrawlMethod["_crawl_web()"]
        ScrollLoop["Scroll Iteration Loop"]
        ExecJS["page.evaluate('window.scrollBy')"]
        Wait["asyncio.sleep(wait_after_scroll)"]
    end
    
    subgraph "Content Processing Space"
        Capture["page.content() or flatten_shadow_dom.js"]
        Dedupe["Deduplication Engine<br/>(seen_hashes set)"]
        Accumulate["Accumulated HTML String"]
    end

    VSC --> CRC
    CRC --> CrawlMethod
    CrawlMethod --> ScrollLoop
    ScrollLoop --> ExecJS
    ExecJS --> Wait
    Wait --> Capture
    Capture --> Dedupe
    Dedupe --> Accumulate
    Accumulate --> ScrollLoop
```
**Diagram: Dynamic Content Data Flow**

Sources: [[crawl4ai/async_crawler_strategy.py:504-818]](), [[crawl4ai/async_configs.py:129-156]](), [[crawl4ai/js_snippet/flatten_shadow_dom.js:11-104]]().

---

## VirtualScrollConfig Reference

The `VirtualScrollConfig` class defines how the crawler interacts with scrollable areas. It is passed to the `CrawlerRunConfig` to activate specialized scrolling logic.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `container_selector` | `Optional[str]` | `None` | CSS selector for the scrollable element. If `None`, scrolls the main window [[crawl4ai/async_configs.py:133-134]](). |
| `scroll_count` | `int` | `10` | Number of scroll iterations to perform [[crawl4ai/async_configs.py:135-136]](). |
| `scroll_by` | `str` | `"viewport_height"` | Amount to scroll: `"viewport_height"`, `"container_height"`, `"pixel"`, or `"full"` [[crawl4ai/async_configs.py:137-138]](). |
| `scroll_pixels` | `Optional[int]` | `None` | Fixed pixels to scroll when `scroll_by="pixel"` [[crawl4ai/async_configs.py:139-140]](). |
| `wait_after_scroll` | `float` | `1.0` | Seconds to wait for content to load after each scroll [[crawl4ai/async_configs.py:141-142]](). |

Sources: [[crawl4ai/async_configs.py:129-156]]().

### Scroll Amount Modes

```mermaid
graph LR
    subgraph "scroll_by Modes"
        VH["viewport_height"]
        CH["container_height"]
        PX["pixel"]
        FL["full"]
    end
    
    subgraph "Code Implementation (AsyncPlaywrightCrawlerStrategy)"
        GetVH["page.evaluate('window.innerHeight')"]
        GetCH["element.evaluate('el.clientHeight')"]
        UsePX["vsc.scroll_pixels"]
        GetSH["page.evaluate('document.body.scrollHeight')"]
    end
    
    VH --> GetVH
    CH --> GetCH
    PX --> UsePX
    FL --> GetSH
```
**Diagram: Scroll Mode Implementation Mapping**

Sources: [[crawl4ai/async_crawler_strategy.py:504-818]]().

---

## Content Change Detection and Deduplication

To handle dynamic content efficiently, Crawl4AI employs a hash-based deduplication mechanism. This is critical for "True Virtual Scroll" scenarios where the DOM is recycled.

### Deduplication Pipeline

1. **Capture**: The crawler takes a snapshot of the DOM after each scroll wait [[crawl4ai/async_crawler_strategy.py:504-818]]().
2. **Hashing**: Unique identifiers (like `data-tweet-id` or content hashes) are extracted from the current view [[docs/examples/virtual_scroll_example.py:105-107]]().
3. **Accumulation**: Only unique content blocks are appended to the final result, preventing duplicates in the markdown output [[docs/examples/virtual_scroll_example.py:168-169]]().

Sources: [[crawl4ai/async_crawler_strategy.py:504-818]](), [[docs/examples/virtual_scroll_example.py:105-107]]().

---

## Lazy Loading Handling

Many websites load images lazily as the user scrolls. `CrawlerRunConfig` provides dedicated parameters to ensure these images are captured in `result.media`.

- **`wait_for_images=True`**: Forces the crawler to wait for image resources to fully load before finalizing HTML [[docs/md_v2/advanced/lazy-loading.md:5]]().
- **`scan_full_page=True`**: Automatically scrolls from top to bottom to trigger lazy-load listeners [[docs/md_v2/advanced/lazy-loading.md:24]]().
- **`scroll_delay`**: Adds a pause (e.g., `0.5s`) between scroll steps to allow the browser to fetch resources [[docs/md_v2/advanced/lazy-loading.md:25]]().

Sources: [[docs/md_v2/advanced/lazy-loading.md:19-32]]().

---

## Flattening Shadow DOM

Modern sites built with Web Components (Stencil, Lit, Shoelace) render content inside Shadow DOM, which is invisible to standard `page.content()` calls [[docs/examples/shadow_dom_crawling.py:9-12]]().

### Shadow DOM Flattening Logic

When `flatten_shadow_dom=True` is set in `CrawlerRunConfig` [[crawl4ai/async_configs.py:648]](), the crawler executes a specialized JavaScript snippet [[crawl4ai/js_snippet/flatten_shadow_dom.js]]() that:
1. **Recursively Walks**: Traverses the DOM, detecting every `shadowRoot` [[crawl4ai/js_snippet/flatten_shadow_dom.js:28-29]]().
2. **Resolves Slots**: Uses `assignedNodes({ flatten: true })` to find light DOM content projected into `<slot>` elements [[crawl4ai/js_snippet/flatten_shadow_dom.js:65]]().
3. **Serializes**: Produces a single flat HTML string including all encapsulated content [[crawl4ai/js_snippet/flatten_shadow_dom.js:103]]().

```mermaid
graph TD
    subgraph "DOM Tree"
        Host["Shadow Host"]
        SR["Shadow Root"]
        Slot["&lt;slot&gt;"]
    end
    
    subgraph "flatten_shadow_dom.js"
        Walk["serializeShadowRoot()"]
        Resolve["assignedNodes() Resolution"]
        Serialize["Flat HTML Output"]
    end
    
    SR --> Walk
    Slot --> Resolve
    Walk --> Serialize
```
**Diagram: Shadow DOM Flattening Pipeline**

Sources: [[crawl4ai/js_snippet/flatten_shadow_dom.js:42-77]](), [[crawl4ai/async_configs.py:648]]().

---

## Performance and Implementation

### Core Execution Order
The virtual scroll and dynamic interaction logic follows a strict execution order within the crawling pipeline:
1. **Page Navigation**: `page.goto` [[docs/md_v2/core/page-interaction.md:69]]().
2. **Pre-Wait JS**: `js_code_before_wait` (triggers clicks/tabs) [[docs/md_v2/core/page-interaction.md:70]]().
3. **Wait Condition**: `wait_for` (waits for elements) [[docs/md_v2/core/page-interaction.md:71]]().
4. **Scroll Loop**: `VirtualScrollConfig` iterations [[crawl4ai/async_crawler_strategy.py:504-818]]().
5. **Final JS**: `js_code` execution [[docs/md_v2/core/page-interaction.md:73]]().
6. **Shadow DOM**: `flatten_shadow_dom` if enabled [[docs/md_v2/core/page-interaction.md:74]]().

### Usage Example
```python
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, VirtualScrollConfig

async def main():
    v_scroll = VirtualScrollConfig(
        container_selector="#timeline",
        scroll_count=50,
        scroll_by="container_height",
        wait_after_scroll=0.3
    )
    
    config = CrawlerRunConfig(
        virtual_scroll_config=v_scroll,
        flatten_shadow_dom=True
    )
    
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(url="https://twitter.com/example", config=config)
```

Sources: [[docs/examples/virtual_scroll_example.py:80-102]](), [[docs/md_v2/core/page-interaction.md:68-76]]().

---

# Page: URL Seeding and Domain Mapping

# URL Seeding and Domain Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/async_url_seeder.py](crawl4ai/async_url_seeder.py)
- [crawl4ai/domain_mapper.py](crawl4ai/domain_mapper.py)
- [crawl4ai/link_preview.py](crawl4ai/link_preview.py)
- [docs/apps/linkdin/Crawl4ai_Linkedin_Data_Discovery_Part_1.ipynb](docs/apps/linkdin/Crawl4ai_Linkedin_Data_Discovery_Part_1.ipynb)
- [docs/apps/linkdin/Crawl4ai_Linkedin_Data_Discovery_Part_2.ipynb](docs/apps/linkdin/Crawl4ai_Linkedin_Data_Discovery_Part_2.ipynb)
- [docs/apps/linkdin/templates/graph_view_template.html](docs/apps/linkdin/templates/graph_view_template.html)
- [docs/examples/domain_mapper/domain_mapper_demo.py](docs/examples/domain_mapper/domain_mapper_demo.py)
- [docs/examples/url_seeder/Crawl4AI_URL_Seeder_Tutorial.ipynb](docs/examples/url_seeder/Crawl4AI_URL_Seeder_Tutorial.ipynb)
- [docs/examples/url_seeder/bbc_sport_research_assistant.py](docs/examples/url_seeder/bbc_sport_research_assistant.py)
- [docs/examples/url_seeder/convert_tutorial_to_colab.py](docs/examples/url_seeder/convert_tutorial_to_colab.py)
- [docs/examples/url_seeder/tutorial_url_seeder.md](docs/examples/url_seeder/tutorial_url_seeder.md)
- [docs/examples/url_seeder/url_seeder_demo.py](docs/examples/url_seeder/url_seeder_demo.py)
- [docs/examples/url_seeder/url_seeder_quick_demo.py](docs/examples/url_seeder/url_seeder_quick_demo.py)
- [docs/md_v2/core/domain-mapping.md](docs/md_v2/core/domain-mapping.md)
- [docs/md_v2/core/url-seeding.md](docs/md_v2/core/url-seeding.md)
- [tests/adversarial/test_domain_mapper_adversarial.py](tests/adversarial/test_domain_mapper_adversarial.py)
- [tests/general/test_url_seeder_for_only_sitemap.py](tests/general/test_url_seeder_for_only_sitemap.py)
- [tests/integration/test_domain_mapper_e2e.py](tests/integration/test_domain_mapper_e2e.py)
- [tests/regression/test_reg_domain_mapper.py](tests/regression/test_reg_domain_mapper.py)
- [tests/test_merge_head_data_scoring.py](tests/test_merge_head_data_scoring.py)
- [tests/unit/test_sitemap_namespace_parsing.py](tests/unit/test_sitemap_namespace_parsing.py)

</details>



URL seeding and domain mapping are high-performance discovery systems in Crawl4AI designed to identify and collect relevant URLs from websites before or during a crawl. While `AsyncUrlSeeder` focuses on bulk discovery from known indexes like sitemaps and Common Crawl, `DomainMapper` provides comprehensive reconnaissance across 8 different sources, including subdomain discovery.

---

## Architecture and Data Flow

The discovery ecosystem consists of two primary engines that can feed URLs into `AsyncWebCrawler.arun_many` or `amap_domain`. They manage networking via `httpx`, concurrency via semaphores, and specialized disk-based caching.

### System Entity Map

The following diagram bridges the natural language concepts of discovery to the specific code entities.

```mermaid
graph TB
    subgraph "Configuration Space"
        SC["SeedingConfig<br/>(async_configs.py)"]
        DMC["DomainMapperConfig<br/>(async_configs.py)"]
    end

    subgraph "Discovery Engines"
        AUS["class AsyncUrlSeeder<br/>(async_url_seeder.py)"]
        DM["class DomainMapper<br/>(domain_mapper.py)"]
    end

    subgraph "Core Logic"
        URLs["AUS.urls()"]
        Scan["DM.scan()"]
        SCC["AUS._fetch_cc_urls()"]
        SSM["AUS._fetch_sitemap_urls()"]
        DCRT["DM._fetch_crt_hosts()"]
        DPROBE["DM._probe_paths()"]
    end

    subgraph "Infrastructure"
        Cache["_is_cache_valid()<br/>_write_cache()"]
        HTTPX["httpx.AsyncClient<br/>(HTTP/2 streaming)"]
        BM25["rank_bm25<br/>(Relevance Scoring)"]
    end

    SC --> AUS
    DMC --> DM
    AUS --> URLs
    DM --> Scan
    DM -.->|Composes| AUS
    URLs --> SSM & SCC
    Scan --> DCRT & DPROBE
    URLs & Scan --> Cache
    URLs & Scan --> BM25
    SSM & SCC & DCRT & DPROBE --> HTTPX
```

**Diagram: Code Entity Map for Discovery Systems**
Sources: [crawl4ai/async_url_seeder.py:122-144](), [crawl4ai/domain_mapper.py:122-165](), [crawl4ai/domain_mapper.py:193-201](), [crawl4ai/async_url_seeder.py:465-475]()

---

## AsyncUrlSeeder Implementation

The `AsyncUrlSeeder` is designed for massive concurrency, capable of handling thousands of URLs on a single event loop [crawl4ai/async_url_seeder.py:13-14](). It uses an `asyncio.Semaphore` to enforce rate limits [crawl4ai/async_url_seeder.py:12-12]().

### Key Functions

| Function | Role | Source |
|----------|------|--------|
| `urls(domain, config)` | Main entry point for discovering URLs based on `SeedingConfig`. | [crawl4ai/async_url_seeder.py:465-475]() |
| `_fetch_sitemap_urls()` | Recursively crawls sitemap indexes and extracts URLs. | [crawl4ai/async_url_seeder.py:270-280]() |
| `_fetch_cc_urls()` | Streams results from Common Crawl's CDX index using HTTP/2. | [crawl4ai/async_url_seeder.py:380-390]() |
| `_extract_head()` | Performs partial `<head>` downloads to parse meta tags and titles. | [crawl4ai/async_url_seeder.py:590-600]() |
| `_score_urls_with_bm25()` | Ranks URLs against a search query using the BM25 algorithm. | [crawl4ai/async_url_seeder.py:640-650]() |

---

## DomainMapper: Comprehensive Reconnaissance

`DomainMapper` goes beyond sitemaps by combining 8 discovery sources to find every URL under a domain, including subdomains [crawl4ai/domain_mapper.py:5-14]().

### The 8 Discovery Sources

| Source | Method | Code Entity |
|--------|--------|-------------|
| `sitemap` | Per-host sitemap and robots.txt parsing. | `_fetch_sitemap_urls` [crawl4ai/domain_mapper.py:6]() |
| `cc` | Common Crawl CDX API for `*.domain.tld/*`. | `_fetch_cc_urls` [crawl4ai/domain_mapper.py:7]() |
| `wayback` | Internet Archive Wayback Machine CDX API. | `_fetch_wayback_urls` [crawl4ai/domain_mapper.py:8]() |
| `crt` | Certificate Transparency (crt.sh) for subdomain discovery. | `_fetch_crt_hosts` [crawl4ai/domain_mapper.py:9]() |
| `probe` | Probing common paths (e.g., `/api`, `/docs`) with soft-404 detection. | `_probe_paths` [crawl4ai/domain_mapper.py:10]() |
| `robots` | Mining `Disallow:` and `Allow:` paths from robots.txt. | `_fetch_robots_paths` [crawl4ai/domain_mapper.py:11]() |
| `feed` | RSS/Atom feed discovery and parsing. | `_fetch_feed_urls` [crawl4ai/domain_mapper.py:12]() |
| `homepage` | Lightweight homepage link extraction. | `_fetch_homepage_links` [crawl4ai/domain_mapper.py:13]() |

### Soft-404 Detection
To avoid false positives on Single Page Applications (SPAs) that return HTTP 200 for non-existent paths, `DomainMapper` implements fingerprinting. It fetches a guaranteed-bad URL (e.g., `/c4ai-probe-...`) and captures the `Soft404Fingerprint` (status, title, body hash) to filter subsequent probes [crawl4ai/domain_mapper.py:111-118](), [crawl4ai/domain_mapper.py:500-515]().

---

## Integration and Execution Pipeline

Discovery can be used as a standalone step or integrated directly into the crawler via `amap_domain` [crawl4ai/domain_mapper.py:135-136]().

### Scan Execution Flow

```mermaid
sequenceDiagram
    participant App
    participant DM as "DomainMapper"
    participant AUS as "AsyncUrlSeeder"
    participant Net as "External APIs/Web"

    App->>DM: "scan(domain, config)"
    DM->>Net: "crt.sh / Wayback / CC (Host Discovery)"
    Net-->>DM: "Subdomains (app, docs, api...)"
    loop "For Each Valid Host"
        DM->>DM: "_fingerprint_soft_404()"
        DM->>AUS: "urls(host, config) [Sitemap/CC]"
        DM->>Net: "Probe paths / robots.txt / Feeds"
    end
    DM->>DM: "Normalize & Deduplicate"
    DM->>DM: "Nonsense Filtering (ASSET_EXTENSIONS)"
    DM-->>App: "List[Dict] (URL, Source, Metadata)"
```

**Diagram: DomainMapper Scan Sequence**
Sources: [crawl4ai/domain_mapper.py:206-250](), [crawl4ai/domain_mapper.py:98-106](), [crawl4ai/domain_mapper.py:500-515]()

### Filtering and Scoring
Discovered URLs undergo post-processing:
1.  **Nonsense Filtering**: Removes static assets like `.js`, `.css`, and images defined in `_ASSET_EXTENSIONS` [crawl4ai/domain_mapper.py:98-106]().
2.  **Relevance Scoring**: If a query is provided, `rank_bm25` scores URLs based on path tokens and metadata [crawl4ai/async_url_seeder.py:640-660]().
3.  **LinkPreview Enrichment**: During active crawls, `LinkPreview` uses the seeder to fetch `head_data` for discovered links, allowing for intelligent priority calculation [crawl4ai/link_preview.py:71-85]().

Sources: [crawl4ai/async_url_seeder.py:1-680](), [crawl4ai/domain_mapper.py:1-600](), [crawl4ai/link_preview.py:18-110](), [docs/md_v2/core/domain-mapping.md:1-200]()

---

# Page: Hooks System

# Hooks System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/__init__.py](crawl4ai/__init__.py)
- [crawl4ai/async_configs.py](crawl4ai/async_configs.py)
- [crawl4ai/async_crawler_strategy.py](crawl4ai/async_crawler_strategy.py)
- [crawl4ai/async_database.py](crawl4ai/async_database.py)
- [crawl4ai/async_webcrawler.py](crawl4ai/async_webcrawler.py)
- [crawl4ai/browser_manager.py](crawl4ai/browser_manager.py)
- [crawl4ai/content_scraping_strategy.py](crawl4ai/content_scraping_strategy.py)
- [crawl4ai/models.py](crawl4ai/models.py)
- [docs/examples/docker_hooks_examples.py](docs/examples/docker_hooks_examples.py)
- [tests/browser/test_page_reuse_race_condition.py](tests/browser/test_page_reuse_race_condition.py)
- [tests/docker/test_hooks_client.py](tests/docker/test_hooks_client.py)
- [tests/docker/test_hooks_comprehensive.py](tests/docker/test_hooks_comprehensive.py)

</details>



The Hooks System provides programmable injection points throughout Crawl4AI's browser automation and crawling pipeline. Hooks allow users to insert custom Python code at key lifecycle events—from browser initialization through content retrieval—enabling advanced use cases like authentication workflows, custom request manipulation, stealth techniques, and dynamic content handling.

This page covers the core hooks API available in the Python library (`AsyncWebCrawler`). For Docker API hook submission and execution, see [Docker Hooks System](). For browser-level initialization scripts that run before page load, see `BrowserConfig.init_scripts` in [Configuration System]().

---

## Hook Lifecycle and Execution Points

The hooks system defines several injection points in the crawling pipeline. Each hook receives specific context objects and can modify or augment crawler behavior at runtime.

### Hook Execution Flow

The following diagram maps the logical lifecycle stages to the specific code entities (hook names) used in `AsyncPlaywrightCrawlerStrategy`.

**Crawl Lifecycle Hook Mapping**

```mermaid
graph TB
    Start["AsyncWebCrawler.arun()"]
    BrowserInit["Browser/Context Creation"]
    OnBrowserCreated["on_browser_created"]
    PageCreation["Page Creation"]
    OnPageContextCreated["on_page_context_created"]
    OnUserAgentUpdated["on_user_agent_updated"]
    OnExecutionStarted["on_execution_started"]
    BeforeGoto["before_goto"]
    Navigation["page.goto()"]
    AfterGoto["after_goto"]
    JSExecution["JavaScript Execution"]
    BeforeRetrieveHTML["before_retrieve_html"]
    HTMLRetrieval["page.content()"]
    BeforeReturnHTML["before_return_html"]
    Return["Return CrawlResult"]
    OnExecutionEnded["on_execution_ended"]
    
    Start --> BrowserInit
    BrowserInit --> OnBrowserCreated
    OnBrowserCreated --> PageCreation
    PageCreation --> OnPageContextCreated
    OnPageContextCreated --> OnUserAgentUpdated
    OnUserAgentUpdated --> OnExecutionStarted
    OnExecutionStarted --> BeforeGoto
    BeforeGoto --> Navigation
    Navigation --> AfterGoto
    AfterGoto --> JSExecution
    JSExecution --> BeforeRetrieveHTML
    BeforeRetrieveHTML --> HTMLRetrieval
    HTMLRetrieval --> BeforeReturnHTML
    BeforeReturnHTML --> Return
    Return --> OnExecutionEnded
    
    classDef hookNode stroke-width:2px
    class OnBrowserCreated,OnPageContextCreated,OnUserAgentUpdated,OnExecutionStarted,BeforeGoto,AfterGoto,BeforeRetrieveHTML,BeforeReturnHTML,OnExecutionEnded hookNode
```

**Sources:** [crawl4ai/async_crawler_strategy.py:101-111](), [crawl4ai/async_crawler_strategy.py:164-175]()

---

## Hook Types and Signatures

### Hook Registration Interface

Hooks are registered via the `AsyncCrawlerStrategy.set_hook()` method. The `AsyncPlaywrightCrawlerStrategy` maintains a dictionary of these hooks and executes them at the appropriate time using `execute_hook()`.

**Hook System Class Structure**

```mermaid
classDiagram
    class "AsyncPlaywrightCrawlerStrategy" {
        +dict hooks
        +set_hook(hook_type, hook)
        +execute_hook(hook_type, *args, **kwargs)
    }
    
    class "HookPoints" {
        on_browser_created
        on_page_context_created
        on_user_agent_updated
        on_execution_started
        on_execution_ended
        before_goto
        after_goto
        before_return_html
        before_retrieve_html
    }
    
    "AsyncPlaywrightCrawlerStrategy" "1" -- "*" "HookPoints" : manages
```

**Sources:** [crawl4ai/async_crawler_strategy.py:101-111](), [crawl4ai/async_crawler_strategy.py:164-185]()

### Hook Function Signatures

| Hook Type | Signature | Purpose |
|-----------|-----------|---------|
| `on_browser_created` | `(browser, context, **kwargs)` | Invoked after browser/context creation. Receives Playwright `Browser` and `BrowserContext`. |
| `on_page_context_created` | `(page, context, **kwargs)` | Invoked after page creation but before navigation. |
| `on_user_agent_updated` | `(page, context, user_agent, **kwargs)` | Invoked when the user agent is modified. |
| `on_execution_started` | `(page, context, **kwargs)` | Invoked at the start of crawl execution. |
| `before_goto` | `(page, context, url, **kwargs)` | Invoked before `page.goto()`. Used for header/cookie manipulation. |
| `after_goto` | `(page, context, url, response, **kwargs)` | Invoked after navigation completes. Receives the `Response` object. |
| `before_retrieve_html` | `(page, context, **kwargs)` | Invoked before extracting HTML content. Last chance for DOM manipulation. |
| `before_return_html` | `(page, context, html, **kwargs)` | Invoked before returning HTML. Receives the raw HTML string. |
| `on_execution_ended` | `(page, context, **kwargs)` | Invoked after crawl completion for cleanup. |

**Sources:** [crawl4ai/async_crawler_strategy.py:164-185]()

---

## Hook Registration and Execution

### Registration via `set_hook()`

The `set_hook` method [crawl4ai/async_crawler_strategy.py:164-185]() updates the internal `self.hooks` dictionary. It validates that the `hook_type` is one of the supported strings defined in the constructor [crawl4ai/async_crawler_strategy.py:101-111]().

### Execution via `execute_hook()`

The `execute_hook` method [crawl4ai/async_crawler_strategy.py:187-205]() is responsible for calling the registered function. It handles both synchronous and asynchronous callables:

1.  Retrieves the callable from `self.hooks`.
2.  Checks if it is an `asyncio.iscoroutinefunction`.
3.  If async, it `await`s the call; otherwise, it calls it directly.
4.  If no hook is registered, it returns the first argument passed (usually the `page` or `browser` object) to maintain the pipeline flow.

### Hook Call Sites

Hooks are strategically placed within the `AsyncPlaywrightCrawlerStrategy` methods:
*   **`on_browser_created`**: Called in `start()` [crawl4ai/async_crawler_strategy.py:132-136]().
*   **`on_page_context_created`**: Called after context and page initialization.
*   **`before_goto`**: Called immediately before navigation.

**Sources:** [crawl4ai/async_crawler_strategy.py:132-136](), [crawl4ai/async_crawler_strategy.py:187-205]()

---

## Security and Sandboxing

Security is paramount when executing hooks, especially in Docker environments where hooks might be provided as code strings. 

*   **Restricted Builtins**: For string-based hooks (Docker), the execution namespace excludes dangerous functions like `__import__`, `eval`, and `exec` to prevent unauthorized system access.
*   **URL Scheme Validation**: The system inherently blocks dangerous schemes to prevent Local File Inclusion (LFI).
*   **Deserialization Allowlist**: `ALLOWED_DESERIALIZE_TYPES` [crawl4ai/async_configs.py:125-156]() prevents arbitrary class instantiation from untrusted input by restricting which types can be constructed from serializable dictionaries.
*   **Untrusted Input Boundary**: `UNTRUSTED_ALLOWED_TYPES` [crawl4ai/async_configs.py:187-192]() provides a strict subset of allowed types for network-originated requests, deliberately excluding power-fields and code-executing strategies.

**Sources:** [crawl4ai/async_configs.py:125-156](), [crawl4ai/async_configs.py:187-192]()

---

## Common Use Cases

### Performance Optimization
Blocking unnecessary resources (images, ads) via `on_page_context_created` or `before_goto` using Playwright's `context.route` [docs/examples/docker_hooks_examples.py:58-76]().

### Authentication and Headers
Injecting session cookies or custom headers (e.g., `X-Crawl4AI`) before the page loads [docs/examples/docker_hooks_examples.py:89-103]().

### Dynamic Content Handling
Triggering scrolls or waiting for specific selectors via `before_retrieve_html` to ensure lazy-loaded content is present [docs/examples/docker_hooks_examples.py:105-124]().

### Analytics and Monitoring
Collecting page metrics (image counts, link counts) using `page.evaluate` [docs/examples/docker_hooks_examples.py:127-148]().

---

## Summary of Hook Implementation

| Feature | Python Library (`AsyncWebCrawler`) | Docker API (`/crawl`) |
|---------|------------------------------------|-----------------------|
| **Format** | Python Callable | Source Code String |
| **Validation** | None (User Responsibility) | AST-based Signature Check |
| **Security** | Full Local Access | Restricted Builtins Sandbox |
| **Timeout** | None (User Responsibility) | Configurable (Default 30s) |
| **Persistence** | Session-based | Request-based |

**Sources:** [crawl4ai/async_crawler_strategy.py:164-205](), [docs/examples/docker_hooks_examples.py:155-192]()

---

# Page: Proxy and Security

# Proxy and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [crawl4ai/antibot_detector.py](crawl4ai/antibot_detector.py)
- [crawl4ai/proxy_strategy.py](crawl4ai/proxy_strategy.py)
- [crawl4ai/ssl_certificate.py](crawl4ai/ssl_certificate.py)
- [docs/RELEASE_NOTES_v0.8.0.md](docs/RELEASE_NOTES_v0.8.0.md)
- [docs/examples/quickstart_examples_set_1.py](docs/examples/quickstart_examples_set_1.py)
- [docs/examples/tutorial_v0.5.py](docs/examples/tutorial_v0.5.py)
- [docs/md_v2/advanced/anti-bot-and-fallback.md](docs/md_v2/advanced/anti-bot-and-fallback.md)
- [docs/md_v2/advanced/proxy-security.md](docs/md_v2/advanced/proxy-security.md)
- [docs/md_v2/advanced/undetected-browser.md](docs/md_v2/advanced/undetected-browser.md)
- [docs/md_v2/blog/releases/0.5.0.md](docs/md_v2/blog/releases/0.5.0.md)
- [docs/migration/v0.8.0-upgrade-guide.md](docs/migration/v0.8.0-upgrade-guide.md)
- [docs/security/GHSA-DRAFT-RCE-LFI.md](docs/security/GHSA-DRAFT-RCE-LFI.md)
- [tests/docker/test_rest_api_deep_crawl.py](tests/docker/test_rest_api_deep_crawl.py)
- [tests/proxy/test_antibot_detector.py](tests/proxy/test_antibot_detector.py)
- [tests/proxy/test_sticky_sessions.py](tests/proxy/test_sticky_sessions.py)
- [tests/test_cloud_bugs_batch.py](tests/test_cloud_bugs_batch.py)

</details>



This page covers proxy configuration, rotation strategies, stealth mode, anti-detection, and security best practices in Crawl4AI. The system is designed to provide granular control over network identity and request security, from basic IP masking to sophisticated anti-bot evasion.

## Architecture Overview

Crawl4AI's proxy and security system consists of three main components: the `ProxyConfig` class for defining individual proxy settings, proxy rotation strategies for managing multiple proxies, and anti-bot detection heuristics.

The following diagram maps the natural language concepts to the code entities responsible for proxy and security management:

**Proxy and Security Entity Mapping**
```mermaid
graph TB
    subgraph "Configuration Entities (Code Space)"
        PC["ProxyConfig<br/>(proxy_strategy.py)"]
        PRS["ProxyRotationStrategy<br/>(proxy_strategy.py)"]
        RR["RoundRobinProxyStrategy"]
        ABD["is_blocked()<br/>(antibot_detector.py)"]
    end
    
    subgraph "Execution Pipeline"
        CRC["CrawlerRunConfig<br/>(async_configs.py)"]
        BC["BrowserConfig<br/>(async_configs.py)"]
        APS["AsyncPlaywrightCrawlerStrategy<br/>(async_playwright_crawler_strategy.py)"]
    end
    
    subgraph "Security Output"
        SSL["SSLCertificate<br/>(ssl_certificate.py)"]
        CS["crawl_stats<br/>(CrawlResult)"]
    end
    
    PC --> CRC
    PRS --> RR
    RR --> CRC
    
    CRC --> APS
    BC --> APS
    
    APS --> ABD
    ABD --> CS
    APS --> SSL
```
Sources: [crawl4ai/proxy_strategy.py:12-121](), [crawl4ai/proxy_strategy.py:123-190](), [crawl4ai/antibot_detector.py:1-16](), [crawl4ai/ssl_certificate.py:1-15]()

## Proxy Configuration

Crawl4AI recommends configuring proxies per request through `CrawlerRunConfig.proxy_config`. This allows for precise control, especially when using `arun_many` to crawl multiple sites with different requirements.

### ProxyConfig Class
The `ProxyConfig` class is the primary data structure for proxy settings. It supports HTTP, HTTPS, and SOCKS5 protocols.

| Field | Type | Description |
|-------|------|-------------|
| `server` | str | Proxy server URL (e.g., `http://proxy.example.com:8080`) |
| `username` | Optional[str] | Username for proxy authentication |
| `password` | Optional[str] | Password for proxy authentication |
| `ip` | Optional[str] | Optional IP address for verification |

**Key Methods:**
- `from_string(proxy_str: str)`: Parses strings like `ip:port:user:pass` or `ip:port` [crawl4ai/proxy_strategy.py:49-67]().
- `from_env(env_var: str)`: Loads a list of proxies from a comma-separated environment variable (default "PROXIES") [crawl4ai/proxy_strategy.py:80-98]().
- `to_dict()`: Serializes configuration for Docker/API usage [crawl4ai/proxy_strategy.py:100-107]().

Sources: [crawl4ai/proxy_strategy.py:12-121](), [docs/md_v2/advanced/proxy-security.md:5-57]()

## Proxy Rotation and Sticky Sessions

For large-scale crawling, Crawl4AI provides the `ProxyRotationStrategy` interface. The default implementation is `RoundRobinProxyStrategy`.

### Round-Robin Strategy
This strategy cycles through a list of proxies to distribute load. It also supports **Sticky Sessions**, where a specific `session_id` is bound to a specific proxy for a duration (TTL). This is critical for crawling sites that track IP consistency during a session.

**Rotation Data Flow**
```mermaid
sequenceDiagram
    participant User as "CrawlerRunConfig"
    participant RR as "RoundRobinProxyStrategy"
    participant Pool as "Proxy List"
    
    User->>RR: get_proxy_for_session(session_id, ttl)
    alt Session Exists & Not Expired
        RR->>User: Return Bound Proxy
    else New Session or Expired
        RR->>Pool: Get Next Proxy (Cycle)
        Pool-->>RR: ProxyConfig
        RR->>RR: Bind session_id to Proxy
        RR->>User: Return New Proxy
    end
```
Sources: [crawl4ai/proxy_strategy.py:190-210](), [tests/proxy/test_sticky_sessions.py:38-53]()

## Anti-Bot Detection and Fallback

Crawl4AI features a sophisticated anti-bot detection system that goes beyond simple status code checks. It uses a tiered heuristic approach to identify blocks from providers like Cloudflare, Akamai, and DataDome.

### Detection Tiers
The `is_blocked()` function in `antibot_detector.py` executes the following logic:

1.  **Tier 1: Structural Markers**: High-confidence regex patterns for specific block pages (e.g., Akamai "Reference #", Cloudflare "challenge-form", PerimeterX `_pxAppId`) [crawl4ai/antibot_detector.py:26-67]().
2.  **Tier 2: Content Patterns**: Medium-confidence phrases (e.g., "Access Denied", "Checking your browser") that only trigger on short pages (< 10KB) to avoid false positives in legitimate articles [crawl4ai/antibot_detector.py:74-98]().
3.  **Tier 3: Structural Integrity**: Catches "silent blocks" where the page is empty or lacks standard HTML elements like `<body>` or content tags [crawl4ai/antibot_detector.py:138-160]().
4.  **Data Recognition**: `_looks_like_data()` prevents false positives on browser-rendered JSON/XML by checking if the content is wrapped in `<pre>` tags or starts with JSON markers [crawl4ai/antibot_detector.py:121-135](), [tests/test_cloud_bugs_batch.py:48-76]().

### Escalation Chain
When a block is detected, Crawl4AI can automatically escalate through a list of proxies or fallback to a custom function.

```mermaid
graph TD
    Start["Start Crawl"] --> Try1["Attempt 1 (Direct or Proxy 1)"]
    Try1 --> Det{"is_blocked()?"}
    Det -- No --> Success["Success"]
    Det -- Yes --> Retry{"Retries Left?"}
    Retry -- Yes --> TryNext["Try Next Proxy in List"]
    TryNext --> Det
    Retry -- No --> Fallback{"Fallback Function?"}
    Fallback -- Yes --> CallFB["Call fallback_fetch_function()"]
    CallFB --> End["Return HTML"]
    Fallback -- No --> Fail["Return success=False"]
```
Sources: [crawl4ai/antibot_detector.py:1-16](), [docs/md_v2/advanced/anti-bot-and-fallback.md:28-45]()

## Stealth and Undetected Browser

For sites with advanced fingerprinting, Crawl4AI offers specialized evasion techniques:

1.  **Stealth Mode**: Enabled via `BrowserConfig(enable_stealth=True)`. It uses patches to mask browser automation signals, modify navigator properties, and emulate human-like plugin signatures [docs/md_v2/advanced/undetected-browser.md:41-64]().
2.  **Anti-Detection Heuristics**: The system analyzes status codes (403, 429) and content patterns (e.g., "Pardon Our Interruption") to identify blocking [crawl4ai/antibot_detector.py:26-67]().

### Comparison Table

| Feature | Regular | Stealth Mode |
| :--- | :--- | :--- |
| **WebDriver Masking** | ❌ | ✅ |
| **Navigator Property Patches**| ❌ | ✅ |
| **Fingerprint Randomization**| ❌ | ✅ |
| **Performance Impact** | None | Minimal |

Sources: [docs/md_v2/advanced/undetected-browser.md:12-23](), [crawl4ai/antibot_detector.py:26-67]()

## SSL Security and Analysis

Crawl4AI can perform deep inspection of SSL certificates during the crawl. This is enabled via `CrawlerRunConfig(fetch_ssl_certificate=True)`.

The resulting `SSLCertificate` object (defined in `ssl_certificate.py`) provides:
- **Issuer and Subject**: Organization details.
- **Validity**: `valid_from` and `valid_until` timestamps.
- **Fingerprints**: SHA-1 and SHA-256 hashes for verification.
- **Extensions**: Subject Alternative Names (SANs).

This data is returned in `CrawlResult.ssl_certificate` and can be exported to JSON for security auditing [docs/md_v2/advanced/proxy-security.md:174-208]().

Sources: [crawl4ai/ssl_certificate.py:1-15](), [docs/md_v2/advanced/proxy-security.md:174-208]()

## Security Best Practices

1.  **Request-Level Proxies**: Use `CrawlerRunConfig.proxy_config` instead of global browser proxies to allow for rotation and per-site isolation [docs/md_v2/advanced/proxy-security.md:33-35]().
2.  **Authentication and JWT**: When deploying the Docker API, enable `jwt_enabled: true` and set a strong `SECRET_KEY` [SECURITY.md:58-68]().
3.  **Hooks Security**: Hooks are disabled by default in production (`v0.8.0+`). Only enable `CRAWL4AI_HOOKS_ENABLED` when necessary and avoid executing arbitrary code from untrusted sources [SECURITY.md:70-73]().
4.  **Environment Variable Storage**: Never hardcode proxy credentials. Use `ProxyConfig.from_env()` to load from secured environment variables [crawl4ai/proxy_strategy.py:80-98]().
5.  **Direct-First Escalation**: Use a list of proxies starting with `ProxyConfig.DIRECT` to attempt a no-proxy crawl before escalating to paid proxies [docs/md_v2/advanced/anti-bot-and-fallback.md:98-119]().

Sources: [docs/md_v2/advanced/proxy-security.md:217-282](), [SECURITY.md:58-73](), [docs/md_v2/advanced/anti-bot-and-fallback.md:98-119]()

---

# Page: Adaptive Crawling

# Adaptive Crawling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/adaptive_crawler.py](crawl4ai/adaptive_crawler.py)
- [docs/examples/adaptive_crawling/export_import_kb.py](docs/examples/adaptive_crawling/export_import_kb.py)
- [docs/examples/adaptive_crawling/llm_config_example.py](docs/examples/adaptive_crawling/llm_config_example.py)
- [docs/md_v2/api/adaptive-crawler.md](docs/md_v2/api/adaptive-crawler.md)
- [docs/md_v2/core/adaptive-crawling.md](docs/md_v2/core/adaptive-crawling.md)
- [tests/adaptive/test_embedding_strategy.py](tests/adaptive/test_embedding_strategy.py)
- [tests/adaptive/test_llm_embedding.py](tests/adaptive/test_llm_embedding.py)
- [tests/adaptive/test_query_llm_config.py](tests/adaptive/test_query_llm_config.py)

</details>



Adaptive Crawling in Crawl4AI introduces an intelligent information foraging layer that moves beyond blind traversal. It uses statistical or semantic analysis to determine when sufficient information has been gathered to answer a specific query, automatically stopping the crawl to save resources and time.

## Overview

The core of this feature is the `AdaptiveCrawler` class, which wraps a standard `AsyncWebCrawler` [crawl4ai/adaptive_crawler.py:21-21](). It maintains a `CrawlState` to track knowledge acquisition and applies a strategy (Statistical or Embedding) to evaluate whether the information foraging goal has been met [crawl4ai/adaptive_crawler.py:4-7]().

### Key Capabilities
- **Information Foraging**: Crawls with a specific intent (query) rather than just a URL limit [crawl4ai/adaptive_crawler.py:4-7]().
- **Confidence-Based Stopping**: Automatically terminates when internal metrics (Coverage, Consistency, Saturation) exceed a threshold [crawl4ai/adaptive_crawler.py:154-168]().
- **Semantic Gap Analysis**: In embedding mode, identifies "holes" in the gathered knowledge to prioritize specific links [crawl4ai/adaptive_crawler.py:49-50]().
- **Knowledge Base Persistence**: Export and import collected data and crawl states for long-running research tasks [crawl4ai/adaptive_crawler.py:53-81]().

---

## System Architecture

The following diagram illustrates the data flow from a user query to the final stopping decision, bridging the Natural Language intent with the internal code entities.

### Adaptive Crawling Flow
```mermaid
graph TD
    User["User Query"] --> AC["AdaptiveCrawler.digest()"]
    AC --> Config["AdaptiveConfig"]
    
    subgraph "Decision Engine"
        Strategy{"Strategy Selector"}
        Stat["StatisticalStrategy"]
        Emb["EmbeddingStrategy"]
    end
    
    Config --> Strategy
    Strategy -- "strategy='statistical'" --> Stat
    Strategy -- "strategy='embedding'" --> Emb
    
    subgraph "Crawl Loop"
        Crawler["AsyncWebCrawler.arun()"]
        State["CrawlState"]
        KB["Knowledge Base (List[CrawlResult])"]
    end
    
    AC --> Crawler
    Crawler --> KB
    KB --> State
    
    Stat & Emb --> Scorer["Score Calculation"]
    Scorer --> StopCheck{"Confidence > Threshold?"}
    
    StopCheck -- "No" --> Crawler
    StopCheck -- "Yes" --> Final["Return CrawlState"]
```
Sources: [crawl4ai/adaptive_crawler.py:21-33](), [crawl4ai/adaptive_crawler.py:154-168](), [docs/md_v2/core/adaptive-crawling.md:21-28]()

---

## Configuration and Strategies

Adaptive crawling is configured via the `AdaptiveConfig` class [crawl4ai/adaptive_crawler.py:154-161](). The choice of `strategy` significantly changes how Crawl4AI evaluates "sufficiency."

### AdaptiveConfig Parameters
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `strategy` | `str` | `"statistical"` | `"statistical"` (fast, term-based) or `"embedding"` (semantic, requires LLM) |
| `confidence_threshold` | `float` | `0.7` | The score (0.0 to 1.0) required to stop crawling |
| `max_pages` | `int` | `20` | Hard limit on the number of pages to crawl |
| `top_k_links` | `int` | `3` | Number of links to extract and follow from each page |
| `embedding_llm_config` | `LLMConfig` | `None` | Config for text-to-vector embedding calls |
| `query_llm_config` | `LLMConfig` | `None` | Config for chat-based query expansion (LLM) |

Sources: [crawl4ai/adaptive_crawler.py:154-168](), [docs/md_v2/core/adaptive-crawling.md:61-69](), [tests/adaptive/test_query_llm_config.py:28-32]()

### 1. Statistical Strategy
This is the default strategy. It uses pure information theory and term-based analysis without requiring external API calls [docs/md_v2/core/adaptive-crawling.md:75-83](). It analyzes term frequencies (`TF`) and document frequencies (`DF`) within the collected `CrawlResult` objects to calculate coverage and saturation [crawl4ai/adaptive_crawler.py:35-43]().

### 2. Embedding Strategy
A more advanced approach using vector spaces. It maps the query and the crawled content into a semantic space to capture meaning beyond exact term matches [docs/md_v2/core/adaptive-crawling.md:94-101]().
- **Query Expansion**: Uses an LLM to generate variations of the query to better map the "intent space" [tests/adaptive/test_query_llm_config.py:123-140]().
- **Semantic Gaps**: Identifies areas in the vector space where the query is relevant but no content has been found yet [crawl4ai/adaptive_crawler.py:49-50]().
- **Dual LLM Config**: Uses `embedding_llm_config` for vectorization and `query_llm_config` for chat-based query expansion [tests/adaptive/test_query_llm_config.py:30-32]().

---

## Implementation Details

### Data Structures: CrawlState
The `CrawlState` class is the central repository for the crawler's memory [crawl4ai/adaptive_crawler.py:27-51](). It tracks every URL visited and the resulting markdown content.

```python
@dataclass
class CrawlState:
    crawled_urls: Set[str] = field(default_factory=set)
    knowledge_base: List[CrawlResult] = field(default_factory=list)
    pending_links: List[Link] = field(default_factory=list)
    query: str = ""
    # Metrics for stopping logic
    term_frequencies: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    new_terms_history: List[int] = field(default_factory=list)
    # Embedding specific
    kb_embeddings: Optional[Any] = None
    semantic_gaps: List[Tuple[List[float], float]] = field(default_factory=list)
```
Sources: [crawl4ai/adaptive_crawler.py:27-51]()

### The Scoring Mechanism
The `AdaptiveCrawler` calculates a confidence score based on three weighted components:
1. **Coverage**: Measure of how many query terms/concepts are found [docs/md_v2/core/adaptive-crawling.md:23-23]().
2. **Consistency**: Measure of how stable the information is across different sources [docs/md_v2/core/adaptive-crawling.md:24-24]().
3. **Saturation**: The rate of discovery of new information; stopping when new pages add no value [docs/md_v2/core/adaptive-crawling.md:25-25]().

Sources: [docs/md_v2/core/adaptive-crawling.md:21-28](), [crawl4ai/adaptive_crawler.py:164-168]()

---

## Code Entity Space: Embedding Strategy
The following diagram maps the complex LLM-based decision logic in the `EmbeddingStrategy`.

```mermaid
graph LR
    subgraph "crawl4ai.adaptive_crawler"
        ES["EmbeddingStrategy"]
        MQSS["map_query_semantic_space()"]
        GE["_get_embeddings()"]
    end
    
    subgraph "External/Utility"
        LLM["LLM Provider (OpenAI/Anthropic)"]
        PCWB["perform_completion_with_backoff()"]
    end

    ES -- "Uses query_llm_config" --> MQSS
    MQSS -- "Generates variations" --> PCWB
    PCWB -- "Chat Completion" --> LLM
    
    ES -- "Uses embedding_llm_config" --> GE
    GE -- "Text-to-Vector" --> LLM
```
Sources: [tests/adaptive/test_query_llm_config.py:123-146](), [crawl4ai/adaptive_crawler.py:45-52]()

---

## Knowledge Base Management

Adaptive crawling supports long-term research by allowing the export and import of the `knowledge_base`.

### Export/Import Example
The `export_knowledge_base` method saves the state to a JSONL file [docs/api/adaptive-crawler.md:138-143](), while `import_knowledge_base` allows a new crawler instance to resume or extend an existing session [docs/api/adaptive-crawler.md:159-164]().

```python
# Exporting
adaptive.export_knowledge_base("research_results.jsonl")

# Importing in a new session
await adaptive.import_knowledge_base("research_results.jsonl")
```
Sources: [docs/api/adaptive-crawler.md:138-169](), [docs/examples/adaptive_crawling/export_import_kb.py:41-44]()

### Persistence Flow
1. **Save**: `CrawlState.save()` converts `CrawlResult` objects to serializable dictionaries and writes them to disk [crawl4ai/adaptive_crawler.py:53-81]().
2. **Load**: `CrawlState.load()` reconstructs the state, including term frequencies and embedding arrays (using `numpy.array` for vector data) [crawl4ai/adaptive_crawler.py:83-110]().

---

## Usage Example: Researching a Topic

```python
from crawl4ai import AsyncWebCrawler, AdaptiveCrawler, AdaptiveConfig

async def research():
    config = AdaptiveConfig(
        strategy="statistical",
        confidence_threshold=0.8,
        max_pages=10
    )
    
    async with AsyncWebCrawler() as crawler:
        adaptive = AdaptiveCrawler(crawler, config)
        
        # This will crawl until 80% confidence or 10 pages
        state = await adaptive.digest(
            start_url="https://docs.python.org/3/",
            query="async context managers"
        )
        
        adaptive.print_stats()
        
        # Retrieve ranked results
        for page in adaptive.get_relevant_content(top_k=3):
            print(f"URL: {page['url']}, Score: {page['score']}")
```
Sources: [docs/md_v2/core/adaptive-crawling.md:33-54](), [docs/api/adaptive-crawler.md:203-238]()

---

# Page: C4A-Script: Web Automation DSL

# C4A-Script: Web Automation DSL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/browser_adapter.py](crawl4ai/browser_adapter.py)
- [docs/examples/c4a_script/api_usage_examples.py](docs/examples/c4a_script/api_usage_examples.py)
- [docs/examples/c4a_script/c4a_script_hello_world.py](docs/examples/c4a_script/c4a_script_hello_world.py)
- [docs/examples/c4a_script/c4a_script_hello_world_error.py](docs/examples/c4a_script/c4a_script_hello_world_error.py)
- [docs/examples/c4a_script/tutorial/README.md](docs/examples/c4a_script/tutorial/README.md)
- [docs/examples/c4a_script/tutorial/server.py](docs/examples/c4a_script/tutorial/server.py)
- [docs/examples/hello_world_undetected.py](docs/examples/hello_world_undetected.py)
- [docs/examples/stealth_mode_example.py](docs/examples/stealth_mode_example.py)
- [docs/md_v2/advanced/identity-based-crawling.md](docs/md_v2/advanced/identity-based-crawling.md)
- [docs/md_v2/apps/c4a-script/README.md](docs/md_v2/apps/c4a-script/README.md)
- [docs/md_v2/apps/c4a-script/server.py](docs/md_v2/apps/c4a-script/server.py)
- [docs/md_v2/core/c4a-script.md](docs/md_v2/core/c4a-script.md)
- [tests/async_assistant/test_extract_pipeline.py](tests/async_assistant/test_extract_pipeline.py)
- [tests/async_assistant/test_extract_pipeline_v2.py](tests/async_assistant/test_extract_pipeline_v2.py)

</details>



C4A-Script is a human-readable domain-specific language (DSL) designed for high-level web automation and interaction within Crawl4AI. It provides a simplified abstraction over Playwright's low-level API, enabling developers and non-technical users to define complex interaction flows—such as multi-step logins, form submissions, and dynamic content handling—using plain English-like commands [docs/md_v2/core/c4a-script.md:3-16]().

## System Architecture and Data Flow

The C4A-Script ecosystem consists of a compiler, a validation engine, and integration points within the `CrawlerRunConfig`. Scripts are compiled into executable JavaScript arrays that the `AsyncPlaywrightCrawlerStrategy` executes within the browser context [docs/examples/c4a_script/api_usage_examples.py:25-29](), [docs/examples/c4a_script/tutorial/server.py:63-73]().

### Visual to Execution Pipeline
The following diagram illustrates how a C4A-Script moves from the user interface (Natural Language Space) to the browser execution engine (Code Entity Space).

**C4A-Script Compilation and Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Script (C4A-Script)"]
        B["Blockly Visual Editor"]
    end

    subgraph "Code Entity Space"
        C["c4a_compile()"]
        D["CompilationResult"]
        E["CrawlerRunConfig"]
        F["AsyncWebCrawler.arun()"]
        G["AsyncPlaywrightCrawlerStrategy"]
        H["Browser Page (JS Context)"]
    end

    B -- "Generates" --> A
    A -- "Input" --> C
    C -- "Produces" --> D
    D -- "js_code (List[str])" --> E
    E -- "Passed to" --> F
    F -- "Delegates to" --> G
    G -- "page.evaluate()" --> H
```
Sources: [docs/examples/c4a_script/tutorial/server.py:17-101](), [docs/examples/c4a_script/api_usage_examples.py:6-23](), [crawl4ai/browser_adapter.py:61-65]()

## Command Syntax and Categories

C4A-Script uses a straightforward syntax where commands are followed by parameters. CSS selectors are typically enclosed in backticks (`` ` ``), and string literals are enclosed in double quotes (`"`) [docs/md_v2/core/c4a-script.md:82-98]().

### 1. Navigation and Basic Interaction
| Command | Parameter | Description | Example |
| :--- | :--- | :--- | :--- |
| `GO` | `URL` | Navigates to a specific web page | `GO https://example.com` |
| `CLICK` | `Selector` | Performs a mouse click on an element | `CLICK \`#login-btn\`` |
| `TYPE` | `"Text"` | Simulates keyboard typing | `TYPE "my-password"` |
| `PRESS` | `Key` | Presses a specific keyboard key | `PRESS Enter` |
| `SCROLL` | `DIR AMT` | Scrolls the page (UP/DOWN) | `SCROLL DOWN 500` |

### 2. Wait Strategies
Waiting is critical for handling dynamic content. C4A-Script supports both fixed and conditional waits [docs/md_v2/core/c4a-script.md:148-154]().
*   `WAIT 5`: Wait for 5 seconds.
*   `WAIT \`#content\` 10`: Wait up to 10 seconds for the element matching the selector to appear.

### 3. Logic and Control Flow
C4A-Script supports conditional execution and loops to handle popups or infinite scrolling [docs/md_v2/core/c4a-script.md:176-183]().
*   **IF-THEN**: `IF (EXISTS \`.cookie-banner\`) THEN CLICK \`.accept\``
*   **REPEAT**: `REPEAT (SCROLL DOWN 300, 5)` (Scrolls 300px down, 5 times).

Sources: [docs/md_v2/core/c4a-script.md:136-191](), [docs/examples/c4a_script/tutorial/server.py:112-175]()

## Compiler and Validation Engine

The `c4a_compile` function transforms C4A-Script into JavaScript. It performs lexical analysis and syntax checking, returning a `CompilationResult` object [docs/examples/c4a_script/api_usage_examples.py:6-7]().

### Error Handling and Suggestions
The compiler provides detailed error reporting, including line numbers, column positions, and suggestions for fixing syntax errors (e.g., missing `THEN` in an `IF` statement) [docs/examples/c4a_script/c4a_script_hello_world_error.py:32-51]().

**Compiler Logic and Error Mapping**
```mermaid
graph LR
    subgraph "Input Processing"
        I["Source String"] --> P["Parser"]
    end

    subgraph "Validation Logic"
        P --> V["validate()"]
        V -- "Invalid" --> E["ValidationError"]
        V -- "Valid" --> G["Generator"]
    end

    subgraph "Code Entity Mapping"
        G --> JS["js_code: List[str]"]
        E --> ERR["C4A_AVAILABLE: bool"]
        JS --> CRC["CrawlerRunConfig.js_code"]
    end
```
Sources: [docs/examples/c4a_script/api_usage_examples.py:18-51](), [docs/examples/c4a_script/tutorial/server.py:61-86]()

## Integration with CrawlerRunConfig

To use a C4A-Script in a crawl, the script is either pre-compiled or passed directly to `CrawlerRunConfig`. The `AsyncWebCrawler` uses the generated JavaScript to interact with the page before extraction begins [docs/md_v2/apps/c4a-script/README.md:244-258]().

```python
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
from crawl4ai.script import compile

# Define and compile the script
script = """
GO https://example.com/login
TYPE "user@example.com"
PRESS Tab
TYPE "password123"
CLICK `button[type="submit"]`
WAIT `.dashboard` 10
"""
result = compile(script)

# Execute via CrawlerRunConfig
config = CrawlerRunConfig(
    js_code=result.js_code  # Pass the compiled JS array
)

async with AsyncWebCrawler() as crawler:
    crawl_result = await crawler.arun(url="https://example.com", config=config)
```
Sources: [docs/examples/c4a_script/c4a_script_hello_world_error.py:28-29](), [docs/md_v2/apps/c4a-script/README.md:244-258]()

## Blockly Editor Integration

Crawl4AI provides a visual programming interface using Google's Blockly. This allows users to drag-and-drop blocks that represent C4A-Script commands [docs/md_v2/core/c4a-script.md:18-26]().

*   **Custom Blocks**: The system defines blocks for `GO`, `CLICK`, `WAIT`, and `IF` [docs/examples/c4a_script/tutorial/README.md:278-279]().
*   **Code Generation**: A specialized `c4a-generator.js` translates the visual block arrangement into C4A-Script text, which is then sent to the Python `api/compile` endpoint [docs/examples/c4a_script/tutorial/server.py:44-45](), [docs/examples/c4a_script/tutorial/README.md:279-280]().

Sources: [docs/md_v2/core/c4a-script.md:18-26](), [docs/examples/c4a_script/tutorial/README.md:271-288](), [docs/examples/c4a_script/tutorial/server.py:44-73]()

---

# Page: Network and Console Capture

# Network and Console Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [crawl4ai/__init__.py](crawl4ai/__init__.py)
- [crawl4ai/async_configs.py](crawl4ai/async_configs.py)
- [crawl4ai/async_crawler_strategy.py](crawl4ai/async_crawler_strategy.py)
- [crawl4ai/async_database.py](crawl4ai/async_database.py)
- [crawl4ai/async_webcrawler.py](crawl4ai/async_webcrawler.py)
- [crawl4ai/browser_manager.py](crawl4ai/browser_manager.py)
- [crawl4ai/content_scraping_strategy.py](crawl4ai/content_scraping_strategy.py)
- [crawl4ai/models.py](crawl4ai/models.py)
- [crawl4ai/processors/pdf/__init__.py](crawl4ai/processors/pdf/__init__.py)
- [crawl4ai/processors/pdf/processor.py](crawl4ai/processors/pdf/processor.py)
- [docs/md_v2/advanced/crawl-dispatcher.md](docs/md_v2/advanced/crawl-dispatcher.md)
- [docs/md_v2/advanced/file-downloading.md](docs/md_v2/advanced/file-downloading.md)
- [tests/browser/test_page_reuse_race_condition.py](tests/browser/test_page_reuse_race_condition.py)
- [tests/check_dependencies.py](tests/check_dependencies.py)

</details>



Crawl4AI provides deep visibility into the browser's activity during a crawl. This includes capturing low-level network requests (AJAX, fetch, image loads), console logs (errors, warnings, debug info), SSL certificate details, and the ability to handle file downloads automatically.

## Network Request Capture

When enabled via `capture_network_requests`, the crawler monitors all network traffic initiated by the page. This is essential for debugging dynamic content loading, identifying API endpoints, or verifying that specific resources (like tracking scripts or media) are being loaded.

### Implementation and Data Flow

The `AsyncPlaywrightCrawlerStrategy` manages the lifecycle of network event listeners. When a page is created, if the configuration specifies network capture, the strategy attaches listeners to the Playwright `Page` object.

1.  **Configuration**: Set `capture_network_requests=True` in `CrawlerRunConfig` [crawl4ai/async_configs.py:530-532]().
2.  **Execution**: During the `crawl` method in `AsyncPlaywrightCrawlerStrategy`, a list is initialized to store request data [crawl4ai/async_crawler_strategy.py:704-706]().
3.  **Capture**: As the page loads, request details (URL, method, headers, etc.) are appended to this list [crawl4ai/async_crawler_strategy.py:1138-1145]().
4.  **Result**: The captured requests are returned in the `CrawlResult` model under the `network_requests` field [crawl4ai/models.py:154-154]().

**Network Capture Logic**
```mermaid
sequenceDiagram
    participant User
    participant Crawler as AsyncWebCrawler
    participant Strategy as AsyncPlaywrightCrawlerStrategy
    participant PW as Playwright Page

    User->>Crawler: arun(url, config)
    Crawler->>Strategy: crawl(url, **kwargs)
    Strategy->>PW: on("request", handler)
    Note over Strategy, PW: If capture_network_requests is True
    PW-->>Strategy: Request Event (URL, Method, Headers)
    Strategy->>Strategy: Append to network_requests list
    Strategy->>Crawler: AsyncCrawlResponse(network_requests)
    Crawler->>User: CrawlResult.network_requests
```

Sources: [crawl4ai/async_crawler_strategy.py:704-706](), [crawl4ai/async_configs.py:530-532](), [crawl4ai/models.py:154-154]()

---

## Console Message Capture

Capturing console messages allows developers to see what the website is logging to its internal developer console. This is useful for identifying JavaScript errors that might prevent content from rendering or for extracting information logged by the site's own scripts.

### Key Components

*   **`capture_console_messages`**: A boolean flag in `CrawlerRunConfig` [crawl4ai/async_configs.py:533-535]().
*   **Playwright Event**: Uses the `page.on("console", ...)` event listener [crawl4ai/async_crawler_strategy.py:1147-1155]().
*   **Storage**: Messages are stored in a list within the `crawl` execution and mapped to the `CrawlResult.console_messages` field [crawl4ai/models.py:155-155]().

Captured message details typically include:
*   `type`: (e.g., log, error, warning, info)
*   `text`: The actual message content
*   `args`: Any arguments passed to the console function

Sources: [crawl4ai/async_configs.py:533-535](), [crawl4ai/async_crawler_strategy.py:1147-1155](), [crawl4ai/models.py:155-155]()

---

## SSL Certificate Fetching

Crawl4AI can retrieve the SSL/TLS certificate details of the target website. This is implemented using the `SSLCertificate` model [crawl4ai/ssl_certificate.py:1-50]() (referenced in [crawl4ai/models.py:8-8]()).

When `fetch_ssl_certificate=True` is set in `CrawlerRunConfig` [crawl4ai/async_configs.py:536-538](), the `AsyncPlaywrightCrawlerStrategy` attempts to extract certificate information from the security details of the main resource response.

| Field | Description |
| :--- | :--- |
| `issuer` | The entity that issued the certificate |
| `subject` | The entity the certificate was issued to |
| `valid_from` | Start of validity period |
| `valid_to` | Expiration date |
| `fingerprint` | SHA-256 fingerprint of the certificate |

Sources: [crawl4ai/async_configs.py:536-538](), [crawl4ai/models.py:150-150](), [crawl4ai/ssl_certificate.py:1-50]()

---

## File Downloading Capabilities

Crawl4AI supports automatic file downloads during the crawling process. This is particularly useful for scraping sites that serve PDFs, CSVs, or other documents via download triggers.

### Implementation Detail

The download mechanism is integrated into the browser context management.

1.  **Accept Downloads**: The `BrowserConfig` determines if the browser context should allow downloads [crawl4ai/async_configs.py:108-110]().
2.  **Download Path**: A `downloads_path` can be specified in `BrowserConfig`. If not provided, a default directory within the `.crawl4ai` folder is used [crawl4ai/async_configs.py:111-113]().
3.  **Capture**: The `AsyncPlaywrightCrawlerStrategy` tracks downloaded files in the `_downloaded_files` list [crawl4ai/async_crawler_strategy.py:98-98]().
4.  **Result**: The paths to successfully downloaded files are returned in `CrawlResult.downloaded_files` [crawl4ai/models.py:138-138]().

**File Download Data Flow**
```mermaid
graph TD
    subgraph "Browser Space"
        BC["BrowserConfig.accept_downloads"]
        PW_Context["Playwright BrowserContext"]
    end

    subgraph "Code Entity Space"
        STRAT["AsyncPlaywrightCrawlerStrategy"]
        M_DOWNLOADS["_downloaded_files (List)"]
        RESULT["CrawlResult"]
    end

    BC -->|Configures| PW_Context
    PW_Context -->|Trigger Download Event| STRAT
    STRAT -->|Append Path| M_DOWNLOADS
    M_DOWNLOADS -->|Map to| RESULT
```

Sources: [crawl4ai/async_configs.py:108-113](), [crawl4ai/async_crawler_strategy.py:98-98](), [crawl4ai/models.py:138-138]()

---

## Summary of Configuration Parameters

These features are primarily controlled via the `CrawlerRunConfig` and `BrowserConfig` classes.

| Feature | Configuration Parameter | Location |
| :--- | :--- | :--- |
| **Network Capture** | `capture_network_requests` | `CrawlerRunConfig` [crawl4ai/async_configs.py:530]() |
| **Console Capture** | `capture_console_messages` | `CrawlerRunConfig` [crawl4ai/async_configs.py:533]() |
| **SSL Fetching** | `fetch_ssl_certificate` | `CrawlerRunConfig` [crawl4ai/async_configs.py:536]() |
| **Downloads** | `accept_downloads` | `BrowserConfig` [crawl4ai/async_configs.py:108]() |
| **Download Dir** | `downloads_path` | `BrowserConfig` [crawl4ai/async_configs.py:111]() |

Sources: [crawl4ai/async_configs.py:108-538]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/async_logger.py](crawl4ai/async_logger.py)
- [crawl4ai/cli.py](crawl4ai/cli.py)
- [crawl4ai/content_filter_strategy.py](crawl4ai/content_filter_strategy.py)
- [docs/examples/llm_markdown_generator.py](docs/examples/llm_markdown_generator.py)
- [docs/md_v2/core/fit-markdown.md](docs/md_v2/core/fit-markdown.md)
- [docs/md_v2/core/markdown-generation.md](docs/md_v2/core/markdown-generation.md)
- [docs/md_v2/core/simple-crawling.md](docs/md_v2/core/simple-crawling.md)
- [tests/test_async_logger_stderr.py](tests/test_async_logger_stderr.py)
- [tests/test_issue_1213_bm25_dedup.py](tests/test_issue_1213_bm25_dedup.py)
- [tests/test_issue_1370_1818_1762_1509.py](tests/test_issue_1370_1818_1762_1509.py)

</details>



This document covers the `crwl` command-line tool, which provides a terminal-based interface to Crawl4AI's web crawling capabilities. The CLI offers quick access to crawling, profile management, browser control, and advanced features without writing Python code.

For programmatic usage via Python SDK, see [AsyncWebCrawler](#2.1). For production API deployment, see [Docker Deployment](#9).

---

## Overview

The CLI is one of three deployment modes for Crawl4AI:

1.  **Python SDK** - Direct library integration in Python applications.
2.  **CLI Tool (`crwl`)** - Command-line interface for interactive use and scripting.
3.  **Docker API** - REST API for microservices and remote access.

The `crwl` command wraps the underlying `AsyncWebCrawler` class [crawl4ai/cli.py:18](), providing a simplified interface for common crawling tasks while exposing most of the SDK's functionality through configuration files and command-line options.

### CLI System Architecture

```mermaid
graph TB
    User["User Terminal"]
    CLI["crwl Command<br/>(crawl4ai/cli.py)"]
    
    subgraph "Command Groups"
        Crawl["crawl<br/>Main crawling"]
        Profiles["profiles<br/>Interactive manager"]
        Browser["browser<br/>Lifecycle control"]
        CDP["cdp<br/>DevTools Protocol"]
    end
    
    subgraph "Core Entities"
        AsyncWebCrawler["AsyncWebCrawler<br/>(crawl4ai/web_crawler.py)"]
        BrowserProfiler["BrowserProfiler<br/>(crawl4ai/browser_profiler.py)"]
        Configs["BrowserConfig & CrawlerRunConfig<br/>(crawl4ai/async_configs.py)"]
    end
    
    subgraph "Configuration Logic"
        GlobalYML["~/.crawl4ai/global.yml"]
        ParseKV["parse_key_values()"]
        LoadFile["load_config_file()"]
    end
    
    User --> CLI
    CLI --> Crawl
    CLI --> Profiles
    CLI --> Browser
    CLI --> CDP
    
    Crawl --> Configs
    Configs --> AsyncWebCrawler
    Profiles --> BrowserProfiler
    Browser --> BrowserProfiler
    CDP --> BrowserProfiler
    
    GlobalYML --> ParseKV
    LoadFile --> ParseKV
    ParseKV --> Configs
```

**Sources**: [crawl4ai/cli.py:1-40](), [crawl4ai/cli.py:622-625]()

---

## Installation and Entry Point

The CLI is registered as a console script named `crwl`. It is built using the `click` library [crawl4ai/cli.py:1]().

**Entry Point**:
- Main function: `cli()` [crawl4ai/cli.py:622-625]()
- Command Group: `@click.group()` defines the primary `crwl` command.

**Verification**:
```bash
crwl --help
```

**Sources**: [crawl4ai/cli.py:622-625]()

---

## Basic Crawling Command

The `crawl` command is the primary interface for web content extraction. For details, see [Basic CLI Usage](#8.1).

### Command Structure
```bash
crwl crawl <URL> [OPTIONS]
```

**Title: Configuration Merging for `arun`**
```mermaid
graph LR
    subgraph "Input Sources"
        G["Global Config<br/>(global.yml)"]
        F["File Config<br/>(-B, -C)"]
        A["CLI Args<br/>(-b, -c)"]
    end

    subgraph "Processing (crawl4ai/cli.py)"
        P["parse_key_values()"]
        L["load_config_file()"]
    end

    subgraph "Execution"
        BC["BrowserConfig"]
        CC["CrawlerRunConfig"]
        Run["AsyncWebCrawler.arun()"]
    end

    G --> P
    F --> L
    A --> P
    P --> BC
    P --> CC
    L --> BC
    L --> CC
    BC --> Run
    CC --> Run
```

### Key Options
- `-o, --output`: Choose between `json`, `markdown`, `markdown-fit`, or `all`. [crawl4ai/cli.py:1143-1181]()
- `-b, --browser`: Direct key=value pairs for `BrowserConfig`. [crawl4ai/cli.py:108-133]()
- `-c, --crawler`: Direct key=value pairs for `CrawlerRunConfig`. [crawl4ai/cli.py:108-133]()
- `-j, --llm-extraction`: Quick LLM-based structured data extraction. [crawl4ai/cli.py:1085-1124]()

**Sources**: [crawl4ai/cli.py:1004-1186](), [crawl4ai/cli.py:108-133]()

---

## Profile Management

Browser profiles enable persistent identity for authenticated crawling. The CLI provides an interactive manager for these profiles. For details, see [Profile Management](#8.2).

**Command**: `crwl profiles`

This command invokes `manage_profiles()`, which uses the `BrowserProfiler` class to:
- List existing profiles with disk usage metrics. [crawl4ai/cli.py:407-440]()
- Create new profiles via an interactive browser session. [crawl4ai/cli.py:442-463]()
- Delete profiles and their associated data. [crawl4ai/cli.py:465-497]()
- Shrink profiles to remove non-essential data while keeping auth cookies using `BrowserProfiler.shrink_profile`. [crawl4ai/browser_profiler.py:83-131]()

**Sources**: [crawl4ai/cli.py:574-618](), [crawl4ai/browser_profiler.py:134-145](), [crawl4ai/browser_profiler.py:83-131]()

---

## Browser Control

The `browser` command group manages builtin browser instances, allowing them to run as persistent background processes. For details, see [Browser Control](#8.3).

**Subcommands**:
- `start`: Launches a browser with CDP enabled. [crawl4ai/cli.py:672-732]()
- `status`: Checks if the builtin browser is currently running. [crawl4ai/cli.py:640-670]()
- `stop`: Terminates the background browser process. [crawl4ai/cli.py:734-774]()
- `view`: Opens a visible window connected to the running instance. [crawl4ai/cli.py:776-844]()

These commands interact with `BrowserProfiler` methods like `launch_builtin_browser` and `get_builtin_browser_status`.

**Sources**: [crawl4ai/cli.py:628-638](), [crawl4ai/browser_profiler.py:134-145]()

---

## CDP and Configuration

Advanced users can utilize the `cdp` command for direct browser interaction and fine-tune global settings. For details, see [CDP and Configuration](#8.4).

### CDP Mode
The `crwl cdp` command launches a standalone browser instance with the Chrome DevTools Protocol (CDP) enabled. It displays the WebSocket URL required for remote connection.
- Implementation: `cdp_cmd()` [crawl4ai/cli.py:929-1001]()
- Key Parameter: `--port` (default 9222) [crawl4ai/cli.py:935]()

### Global Configuration
The CLI reads from `~/.crawl4ai/global.yml` to set default LLM providers and API tokens.
- `get_global_config()`: Reads the YAML configuration. [crawl4ai/cli.py:45-55]()
- `save_global_config()`: Persists changes to the global file using `encoding="utf-8"`. [crawl4ai/cli.py:56-60](), [tests/test_issue_1370_1818_1762_1509.py:28-42]()

**Sources**: [crawl4ai/cli.py:929-1001](), [crawl4ai/cli.py:45-60]()

---

## Summary Table of Commands

| Command | Function in `crawl4ai/cli.py` | Description |
| :--- | :--- | :--- |
| `crwl crawl` | `crawl_cmd` | Executes a crawl for a specific URL. |
| `crwl profiles` | `manage_profiles` | Interactive profile manager (CRUD). |
| `crwl browser start` | `browser_start_cmd` | Starts a persistent background browser. |
| `crwl cdp` | `cdp_cmd` | Launches a standalone CDP-enabled browser. |
| `crwl cloud` | `cloud_cmd` | (Imported) Manages cloud-related deployment tasks. |

**Sources**: [crawl4ai/cli.py:622-1186](), [crawl4ai/cli.py:37]()

---

# Page: Basic CLI Usage

# Basic CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/async_logger.py](crawl4ai/async_logger.py)
- [crawl4ai/cli.py](crawl4ai/cli.py)
- [crawl4ai/content_filter_strategy.py](crawl4ai/content_filter_strategy.py)
- [docs/examples/llm_markdown_generator.py](docs/examples/llm_markdown_generator.py)
- [docs/md_v2/core/fit-markdown.md](docs/md_v2/core/fit-markdown.md)
- [docs/md_v2/core/markdown-generation.md](docs/md_v2/core/markdown-generation.md)
- [docs/md_v2/core/simple-crawling.md](docs/md_v2/core/simple-crawling.md)
- [tests/test_async_logger_stderr.py](tests/test_async_logger_stderr.py)
- [tests/test_issue_1213_bm25_dedup.py](tests/test_issue_1213_bm25_dedup.py)
- [tests/test_issue_1370_1818_1762_1509.py](tests/test_issue_1370_1818_1762_1509.py)

</details>



This document covers the fundamental usage of the Crawl4AI command-line interface (`crwl`), focusing on basic crawling operations, output formats, and configuration options. The CLI provides a convenient way to perform web crawling tasks without writing Python code.

For advanced CLI features, see:
- Browser profile management and identity-based crawling → [Profile Management](8.2)
- Builtin browser lifecycle control → [Browser Control](8.3)
- CDP connections and configuration files → [CDP and Configuration](8.4)

---

## 1. CLI Architecture Overview

The `crwl` command provides multiple entry points to Crawl4AI's functionality through a hierarchical command structure implemented with the `click` library in `crawl4ai/cli.py` [crawl4ai/cli.py:1]().

### CLI Command Structure

```mermaid
graph TB
    subgraph "CLI Entry Point"
        CLI["crwl command<br/>(crawl4ai/cli.py)"]
    end
    
    subgraph "Main Commands"
        CRAWL["crawl command<br/>(crawl4ai/cli.py)"]
        PROFILES["profiles command<br/>(crawl4ai/cli.py)"]
        CDP["cdp command<br/>(crawl4ai/cli.py)"]
        BROWSER["browser command<br/>(crawl4ai/cli.py)"]
        CLOUD["cloud command<br/>(crawl4ai/cli.py:37)"]
    end
    
    subgraph "Core Processing Logic"
        RUN_CRAWLER["run_crawler()<br/>(crawl4ai/cli.py:152)"]
        PARSE_KV["parse_key_values()<br/>(crawl4ai/cli.py:110)"]
        LLM_SETUP["setup_llm_config()<br/>(crawl4ai/cli.py:61)"]
    end
    
    subgraph "Code Entities"
        AWC["AsyncWebCrawler<br/>(crawl4ai/cli.py:18)"]
        BC["BrowserConfig<br/>(crawl4ai/cli.py:20)"]
        CRC["CrawlerRunConfig<br/>(crawl4ai/cli.py:21)"]
        BP["BrowserProfiler<br/>(crawl4ai/cli.py:28)"]
    end
    
    CLI --> CRAWL
    CLI --> PROFILES
    CLI --> CDP
    CLI --> BROWSER
    CLI --> CLOUD
    
    CRAWL --> PARSE_KV
    CRAWL --> RUN_CRAWLER
    RUN_CRAWLER --> AWC
    RUN_CRAWLER --> BC
    RUN_CRAWLER --> CRC
    
    PROFILES --> BP
    
    style CLI stroke-width:2px
    style AWC stroke-dasharray: 5 5
```

**Sources:** [crawl4ai/cli.py:1-40](), [crawl4ai/cli.py:61-164]()

---

## 2. Basic Crawl Command

The default `crwl` command performs web crawling with configurable output formats. It internally constructs a `BrowserConfig` [crawl4ai/cli.py:20]() and `CrawlerRunConfig` [crawl4ai/cli.py:21]() from the provided arguments.

### Command Syntax
```bash
crwl [URL] [OPTIONS]
```

### Minimal Example
```bash
# Simplest crawl - prints raw markdown to stdout
crwl https://example.com

# With explicit output format
crwl https://example.com -o markdown
```

### Execution Flow
When a URL is provided, the CLI invokes `run_crawler` [crawl4ai/cli.py:152](), which initializes an `AsyncWebCrawler` [crawl4ai/cli.py:158]() and calls `crawler.arun()` [crawl4ai/cli.py:160]().

**Sources:** [crawl4ai/cli.py:152-164](), [crawl4ai/cli.py:169-174]()

---

## 3. Output Formats

The `-o` or `--output` parameter controls which part of the `CrawlResult` [crawl4ai/cli.py:19]() is displayed.

| Format | Flag | Description | Code Reference |
|--------|------|-------------|----------------|
| **markdown** | `-o markdown` | Raw markdown (default) | `result.markdown` [crawl4ai/cli.py:174]() |
| **json** | `-o json` | Full result as JSON | `result.model_dump()` |
| **html** | `-o html` | Raw HTML content | `result.html` |
| **cleaned-html** | `-o cleaned-html` | Cleaned HTML content | `result.cleaned_html` |

**Sources:** [crawl4ai/cli.py:169-178](), [crawl4ai/cli.py:152-164]()

---

## 4. Configuration and Parameters

The CLI supports both file-based configurations and direct key-value overrides to customize the crawling process.

### Configuration Files
- **Browser Config (`-B`)**: Loads a YAML/JSON file into `BrowserConfig` [crawl4ai/cli.py:181]().
- **Crawler Config (`-C`)**: Loads a YAML/JSON file into `CrawlerRunConfig` [crawl4ai/cli.py:181]().

```bash
crwl https://example.com -B browser.yml -C crawler.yml
```

### Direct Parameters (`-b` and `-c`)
Parameters are parsed via `parse_key_values` [crawl4ai/cli.py:110](), which handles types like booleans, integers, lists, and JSON objects [crawl4ai/cli.py:119-130]().

```bash
# Browser settings: headless mode and viewport
crwl https://example.com -b "headless=true,viewport_width=1280"

# Crawler settings: CSS selector and delay
crwl https://example.com -c "css_selector=#main,delay_before_return_html=2"
```

**Sources:** [crawl4ai/cli.py:110-133](), [crawl4ai/cli.py:135-151](), [crawl4ai/cli.py:194-199]()

---

## 5. LLM Integration and Extraction

The CLI provides a streamlined path for structured data extraction using LLMs via the `-j` (JSON) flag. This utilizes `LLMExtractionStrategy` [crawl4ai/cli.py:22]() and `LLMConfig` [crawl4ai/cli.py:30]().

### Quick Extraction
```bash
# Prompt-based extraction
crwl https://example.com -j "Extract product details including name and price"
```

### Configuration Persistence
On the first run, the CLI calls `setup_llm_config()` [crawl4ai/cli.py:61](), which:
1. Prompts for a provider (e.g., `openai/gpt-4o`) [crawl4ai/cli.py:70]().
2. Prompts for an API token [crawl4ai/cli.py:74]().
3. Saves settings to `~/.crawl4ai/global.yml` [crawl4ai/cli.py:81]().

### Data Flow for LLM Extraction
```mermaid
graph LR
    subgraph "CLI Processing"
        INPUT["User Query (-j)<br/>(crawl4ai/cli.py:191)"]
        GLOBAL["global.yml<br/>(crawl4ai/cli.py:47)"]
    end
    
    subgraph "Code Entity Space"
        STRATEGY["LLMExtractionStrategy<br/>(crawl4ai/cli.py:22)"]
        LLM_CONF["LLMConfig<br/>(crawl4ai/cli.py:30)"]
        AWC["AsyncWebCrawler<br/>(crawl4ai/cli.py:18)"]
    end
    
    INPUT --> STRATEGY
    GLOBAL --> LLM_CONF
    STRATEGY --> AWC
    LLM_CONF --> AWC
```

**Sources:** [crawl4ai/cli.py:61-84](), [crawl4ai/cli.py:86-107]()

---

## 6. Cache Management

Cache behavior is determined by the `CacheMode` [crawl4ai/cli.py:17]() enum within the crawler configuration.

- **Default**: Uses the configured default (typically enabled).
- **Bypass**: Use `--bypass-cache` flag to force a fresh crawl [crawl4ai/cli.py:177]().

**Sources:** [crawl4ai/cli.py:177](), [crawl4ai/cli.py:152-161]()

---

## 7. Content Filtering

The CLI can apply content filters to generate "fit" markdown, which focuses on relevant content by removing boilerplate.

- **BM25 Filter**: Focuses on relevance to a query [crawl4ai/content_filter_strategy.py:33](). It uses `BM25Okapi` [crawl4ai/content_filter_strategy.py:6]() and includes logic to extract text chunks from the body [crawl4ai/content_filter_strategy.py:161]().
- **Pruning Filter**: Removes boilerplate based on node density [crawl4ai/cli.py:27]().

**Sources:** [crawl4ai/content_filter_strategy.py:33-119](), [crawl4ai/cli.py:26-27]()

---

## 8. Summary of Common Flags

| Flag | Description |
|------|-------------|
| `-o` | Output format (json, markdown, html, etc.) [crawl4ai/cli.py:174]() |
| `-v` | Enable verbose logging [crawl4ai/cli.py:177]() |
| `-b` | Inline `BrowserConfig` overrides (key=val) [crawl4ai/cli.py:195]() |
| `-c` | Inline `CrawlerRunConfig` overrides (key=val) [crawl4ai/cli.py:198]() |
| `-B` | Path to browser config file (YAML/JSON) [crawl4ai/cli.py:181]() |
| `-C` | Path to crawler config file (YAML/JSON) [crawl4ai/cli.py:181]() |
| `-j` | Quick LLM-based extraction [crawl4ai/cli.py:190]() |
| `-p` | Use a specific browser profile name [crawl4ai/cli.py:206]() |

**Sources:** [crawl4ai/cli.py:169-215]()

---

# Page: Profile Management

# Profile Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/async_logger.py](crawl4ai/async_logger.py)
- [crawl4ai/browser_profiler.py](crawl4ai/browser_profiler.py)
- [crawl4ai/cli.py](crawl4ai/cli.py)
- [crawl4ai/content_filter_strategy.py](crawl4ai/content_filter_strategy.py)
- [docs/examples/crypto_analysis_example.py](docs/examples/crypto_analysis_example.py)
- [docs/examples/docker/demo_docker_api.py](docs/examples/docker/demo_docker_api.py)
- [docs/examples/hello_world.py](docs/examples/hello_world.py)
- [docs/examples/llm_markdown_generator.py](docs/examples/llm_markdown_generator.py)
- [docs/examples/session_id_example.py](docs/examples/session_id_example.py)
- [docs/md_v2/core/fit-markdown.md](docs/md_v2/core/fit-markdown.md)
- [docs/md_v2/core/markdown-generation.md](docs/md_v2/core/markdown-generation.md)
- [docs/md_v2/core/simple-crawling.md](docs/md_v2/core/simple-crawling.md)
- [tests/browser/test_profiles.py](tests/browser/test_profiles.py)
- [tests/profiler/test_keyboard_handle.py](tests/profiler/test_keyboard_handle.py)
- [tests/test_async_logger_stderr.py](tests/test_async_logger_stderr.py)
- [tests/test_issue_1213_bm25_dedup.py](tests/test_issue_1213_bm25_dedup.py)
- [tests/test_issue_1370_1818_1762_1509.py](tests/test_issue_1370_1818_1762_1509.py)

</details>



## Purpose and Scope

Profile Management in Crawl4AI enables **identity-based crawling** by creating and managing browser profiles that persist cookies, local storage, session data, and other authentication state across crawl sessions. This is essential for crawling authenticated content or maintaining consistent browsing identities.

This document covers:
- Creating, listing, and deleting browser profiles via the `BrowserProfiler` class.
- Shrinking profiles to minimize disk usage while preserving authentication.
- CLI profile management tools (`crwl profiles`).
- Storage state persistence mechanisms.

For general browser configuration options, see [Browser Configuration](). For session management within a single crawl, see [Session Management]().

---

## Profile System Architecture

The profile system bridges the gap between interactive user login and automated crawling by managing persistent storage directories.

### System Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserAction["User logs in via Browser"]
        SaveProfile["Save Auth State"]
        ListProfiles["List Profiles"]
        Cleanup["Shrink Profile"]
    end

    subgraph "Code Entity Space (crawl4ai)"
        BP["BrowserProfiler (class)"]
        CP["create_profile() (method)"]
        LP["list_profiles() (method)"]
        SP["shrink_profile() (function)"]
        MB["ManagedBrowser (class)"]
        BC["BrowserConfig (class)"]
    end

    UserAction -.-> CP
    CP --> MB
    SaveProfile -.-> CP
    CP --> BP
    ListProfiles -.-> LP
    Cleanup -.-> SP
    BP --> BC
```

**Sources:** [crawl4ai/browser_profiler.py:134-174](), [crawl4ai/cli.py:574-619](), [crawl4ai/async_configs.py:23-24]()

### Data Flow Diagram

```mermaid
graph TD
    subgraph "Storage Layer"
        PD["profiles_dir (~/.crawl4ai/profiles/)"]
        SS["storage_state.json (Playwright Format)"]
        Pref["Preferences (Chromium File)"]
    end
    
    subgraph "Execution"
        CLI["crwl profiles (CLI)"]
        BP["BrowserProfiler"]
        MB["ManagedBrowser"]
    end
    
    CLI --> BP
    BP --> MB
    MB -- "Writes to" --> PD
    BP -- "Exports" --> SS
    MB -- "Reads" --> Pref
    
    subgraph "Optimization"
        SL["ShrinkLevel (Enum)"]
        KP["KEEP_PATTERNS (Whitelist)"]
        SPF["shrink_profile()"]
    end
    
    SPF -- "Uses" --> SL
    SPF -- "Checks" --> KP
    SPF -- "Prunes" --> PD
```

**Sources:** [crawl4ai/browser_profiler.py:29-57](), [crawl4ai/browser_profiler.py:167-174](), [crawl4ai/cli.py:202-211]()

---

## BrowserProfiler Class

The `BrowserProfiler` class manages all profile operations and is located in `crawl4ai/browser_profiler.py`.

### Initialization

```python
from crawl4ai import BrowserProfiler

profiler = BrowserProfiler(logger=None)
```

**Key Attributes:**
- `profiles_dir`: Path to `~/.crawl4ai/profiles/` [crawl4ai/browser_profiler.py:167-168]().
- `console`: Rich console for interactive prompts [crawl4ai/browser_profiler.py:156]().
- `logger`: `AsyncLoggerBase` instance for operation tracking [crawl4ai/browser_profiler.py:159-164]().

**Sources:** [crawl4ai/browser_profiler.py:134-174]()

### Core Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `create_profile(profile_name, browser_config)` | Launch interactive browser for profile setup | `str` (profile path) |
| `list_profiles()` | List all available profiles with metadata | `List[Dict]` |
| `get_profile_path(profile_name)` | Get full path to a profile by name | `str` or `None` |
| `delete_profile(profile_name_or_path)` | Remove a profile directory | `bool` |

**Sources:** [crawl4ai/browser_profiler.py:351-648]()

---

## Profile Shrinking and Optimization

Browser profiles can grow significantly due to cache and history. `BrowserProfiler` provides a `shrink_profile` utility to reduce disk usage while keeping authentication active.

### Shrink Levels

The `ShrinkLevel` enum defines aggressiveness:
- `NONE`: Keep everything [crawl4ai/browser_profiler.py:31]().
- `LIGHT`: Removes caches only [crawl4ai/browser_profiler.py:32]().
- `MEDIUM`: Removes caches, history, and favicons [crawl4ai/browser_profiler.py:33]().
- `AGGRESSIVE` (Recommended): Keeps only Auth (Cookies, Local Storage, IndexedDB, Preferences) [crawl4ai/browser_profiler.py:34]().
- `MINIMAL`: Keeps only Cookies and Local Storage [crawl4ai/browser_profiler.py:35]().

**Sources:** [crawl4ai/browser_profiler.py:29-36]()

### Implementation Detail
The shrinking process uses `KEEP_PATTERNS` to whitelist essential files and deletes everything else in the profile directory or its `Default/` subdirectory [crawl4ai/browser_profiler.py:42-57](). It calculates `bytes_freed` by comparing directory sizes before and after the operation [crawl4ai/browser_profiler.py:110-131]().

```python
from crawl4ai.browser_profiler import shrink_profile, ShrinkLevel

result = shrink_profile(
    profile_path="~/.crawl4ai/profiles/my-session",
    level=ShrinkLevel.AGGRESSIVE
)
print(f"Freed: {result['bytes_freed']} bytes")
```

**Sources:** [crawl4ai/browser_profiler.py:83-131]()

---

## Creating Profiles Interactively

Profile creation launches a visible browser for the user to perform login actions. When finished, the user presses `q` in the terminal to save the state.

### Creation Process Flow

```mermaid
sequenceDiagram
    participant User
    participant BrowserProfiler
    participant ManagedBrowser
    participant Playwright
    participant KeyboardListener
    
    User->>BrowserProfiler: create_profile(profile_name)
    BrowserProfiler->>BrowserProfiler: Generate profile_path<br/>~/.crawl4ai/profiles/{name}
    BrowserProfiler->>ManagedBrowser: start() with user_data_dir
    ManagedBrowser->>Playwright: Launch chromium<br/>headless=False
    Playwright-->>ManagedBrowser: CDP endpoint
    ManagedBrowser-->>BrowserProfiler: cdp_url
    
    BrowserProfiler->>Playwright: connect_over_cdp(cdp_url)
    Playwright-->>BrowserProfiler: browser + context
    
    BrowserProfiler->>KeyboardListener: Start listening for 'q'
    BrowserProfiler->>User: Browser window opens<br/>Log in to sites...
    
    User->>User: Perform logins<br/>Configure settings
    User->>KeyboardListener: Press 'q'
    
    KeyboardListener->>BrowserProfiler: user_done_event.set()
    BrowserProfiler->>Playwright: context.storage_state(path)
    Playwright->>BrowserProfiler: Save storage_state.json
    BrowserProfiler->>ManagedBrowser: cleanup()
    BrowserProfiler-->>User: Profile saved at path
```

**Sources:** [crawl4ai/browser_profiler.py:351-492]()

### Keyboard Listener Mechanism

The profile creation process uses platform-specific listeners to detect the `q` command:

- **Windows**: Uses `msvcrt.kbhit()` and `msvcrt.getch()` [crawl4ai/browser_profiler.py:196-227]().
- **Unix/Linux/macOS**: Uses `termios`, `tty`, and `select.select()` [crawl4ai/browser_profiler.py:229-287]().
- **Fallback**: Uses `input()` in a separate thread for non-TTY environments [crawl4ai/browser_profiler.py:289-347]().

---

## Managing Profiles

### Profile Structure
A standard Crawl4AI profile directory contains standard Chromium files plus a portable state file:
- `storage_state.json`: Playwright's portable cookie/localStorage format [crawl4ai/browser_profiler.py:40-41]().
- `Default/Preferences`: Browser settings and metadata [crawl4ai/browser_profiler.py:533-534]().

### Listing and Validation
`list_profiles()` validates directories by checking for `Preferences` (Chromium) or `prefs.js` (Firefox) [crawl4ai/browser_profiler.py:533-537](). It uses `_format_size` to provide human-readable disk usage [crawl4ai/browser_profiler.py:74-80]().

```python
profiles = profiler.list_profiles()
# Returns: [{'name': '...', 'path': '...', 'created': '...', 'type': 'chromium', 'size': '...'}]
```

**Sources:** [crawl4ai/browser_profiler.py:494-555]()

---

## CLI Profile Management

The `crwl profiles` command provides an interactive terminal interface using the `click` and `rich` libraries.

### CLI Menu Options
1. **List profiles**: Displays a Rich table with name, path, creation date, and disk size [crawl4ai/cli.py:407-440]().
2. **Create profile**: Prompts for a name and launches the interactive browser [crawl4ai/cli.py:442-475]().
3. **Delete profile**: Selects from existing profiles and confirms deletion [crawl4ai/cli.py:477-497]().
4. **Use for crawl**: Selects a profile and prompts for a URL to crawl using that identity [crawl4ai/cli.py:499-538]().

**Sources:** [crawl4ai/cli.py:574-619]()

---

## Using Profiles with AsyncWebCrawler

To use a profile, pass the directory path to `BrowserConfig.user_data_dir`.

```python
import asyncio
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, BrowserProfiler

async def main():
    profiler = BrowserProfiler()
    profile_path = profiler.get_profile_path("my-authenticated-session")
    
    browser_cfg = BrowserConfig(
        user_data_dir=profile_path,
        use_managed_browser=True,
        use_persistent_context=True, # Required for profiles
        headless=True
    )
    
    async with AsyncWebCrawler(config=browser_cfg) as crawler:
        result = await crawler.arun(url="https://example.com/dashboard")
        print(result.markdown)

asyncio.run(main())
```

**Sources:** [tests/browser/test_profiles.py:104-115](), [crawl4ai/cli.py:499-538]()

### Persistence Logic
When `user_data_dir` is used, the `BrowserManager` creates a persistent context. Any changes made during the crawl (new cookies, updated localStorage) are automatically saved back to the profile directory by the browser engine [tests/browser/test_profiles.py:121-140](). This is verified in functional tests where `localStorage` data set in one session persists to a second session using the same profile [tests/browser/test_profiles.py:135-140]().

**Sources:** [crawl4ai/browser_profiler.py:460-466](), [tests/browser/test_profiles.py:130-140]()

---

# Page: Browser Control

# Browser Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/async_logger.py](crawl4ai/async_logger.py)
- [crawl4ai/cli.py](crawl4ai/cli.py)
- [crawl4ai/content_filter_strategy.py](crawl4ai/content_filter_strategy.py)
- [docs/examples/llm_markdown_generator.py](docs/examples/llm_markdown_generator.py)
- [docs/md_v2/core/fit-markdown.md](docs/md_v2/core/fit-markdown.md)
- [docs/md_v2/core/markdown-generation.md](docs/md_v2/core/markdown-generation.md)
- [docs/md_v2/core/simple-crawling.md](docs/md_v2/core/simple-crawling.md)
- [tests/browser/test_cdp_strategy.py](tests/browser/test_cdp_strategy.py)
- [tests/browser/test_playwright_strategy.py](tests/browser/test_playwright_strategy.py)
- [tests/test_async_logger_stderr.py](tests/test_async_logger_stderr.py)
- [tests/test_issue_1213_bm25_dedup.py](tests/test_issue_1213_bm25_dedup.py)
- [tests/test_issue_1370_1818_1762_1509.py](tests/test_issue_1370_1818_1762_1509.py)

</details>



This page documents the CLI commands and underlying implementation for managing builtin browser instances in Crawl4AI. The `crwl browser` command group provides tools to start, stop, monitor, and interact with persistent browser processes that can be shared across multiple crawl operations.

---

## Overview

The builtin browser feature allows you to run a persistent browser instance in the background that multiple Crawl4AI operations can connect to via Chrome DevTools Protocol (CDP). This provides several benefits:

- **Faster startup time**: Browser process remains running between crawls.
- **Session persistence**: Maintain login state and cookies across operations.
- **Resource efficiency**: Share one browser instance instead of launching new ones.
- **External debugging**: Connect other tools (Puppeteer, Playwright, Chrome DevTools) to the same browser.

The builtin browser is managed through the `crwl browser` command group and stores its configuration in `~/.crawl4ai/builtin-browser/browser_config.json`.

Sources: `[crawl4ai/cli.py:200-211]()`

---

## Builtin Browser Lifecycle

The lifecycle is managed by the CLI interaction layer and the internal browser management strategies, which handle process execution, PID tracking, and configuration persistence.

"Builtin Browser State Machine"
```mermaid
stateDiagram-v2
    [*] --> "NotRunning"
    "NotRunning" --> "Starting": "crwl_browser_start"
    "Starting" --> "Running": "launch_builtin_browser()"
    "Running" --> "NotRunning": "kill_builtin_browser()"
    "Running" --> "Viewing": "view_builtin_browser()"
    "Viewing" --> "Running": "Window_closed"
    "NotRunning" --> "Checking": "get_builtin_browser_status()"
    "Running" --> "Checking": "get_builtin_browser_status()"
    "Checking" --> "NotRunning"
    "Checking" --> "Running"
```

The builtin browser has two primary states:
- **NotRunning**: No browser process exists, no config file present.
- **Running**: Browser process active with CDP endpoint available as verified by status checks.

Sources: `[crawl4ai/cli.py:200-215]()`, `[tests/browser/test_cdp_strategy.py:23-37]()`

---

## CLI Commands Reference

### Command Structure

All browser control commands follow the subcommand pattern implemented in `crawl4ai/cli.py`.

Available subcommands (referenced in CLI help and examples):
- `status`: Check if builtin browser is running.
- `start`: Launch a new builtin browser instance.
- `stop`: Terminate the running builtin browser.
- `view`: Open a visible window connected to the browser.
- `restart`: Stop and start the browser with new options.

Sources: `[crawl4ai/cli.py:165-215]()`

---

## Command Details

### `crwl browser status`

Displays the current state of the builtin browser, including process information and CDP connection details. The status is determined by checking for an active PID and checking CDP endpoint availability.

```bash
crwl browser status
```

Sources: `[crawl4ai/cli.py:176-178]()`, `[tests/browser/test_cdp_strategy.py:174-190]()`

---

### `crwl browser start`

Launches a new builtin browser instance with specified options.

**Common Options:**

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-b, --browser-type` | choice | `chromium` | Browser type (`chromium`, `firefox`, `webkit`) |
| `-p, --port` | int | `9222` | CDP debugging port |
| `--headless/--no-headless` | flag | `True` | Run browser in headless mode |

**Implementation Flow:**
1. Checks if browser is already running.
2. Creates a `BrowserConfig` with specified options.
3. Initializes the browser process.
4. Writes process metadata to `browser_config.json`.

Sources: `[crawl4ai/cli.py:193-196]()`, `[tests/browser/test_cdp_strategy.py:27-31]()`

---

### `crwl browser stop`

Terminates the running builtin browser instance and removes configuration.

**Implementation Flow:**
1. Reads `browser_config.json` to retrieve the PID.
2. Sends termination signals to the process.
3. Cleans up the configuration file and temporary data.

Sources: `[crawl4ai/cli.py:200-215]()`, `[tests/browser/test_cdp_strategy.py:53-54]()`

---

## Using Builtin Browser in Code

To connect to a running builtin instance programmatically, set `browser_mode="cdp"` and `use_managed_browser=True` in `BrowserConfig`. This instructs the `BrowserManager` to connect to an existing instance via CDP rather than launching a fresh one.

```python
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig

browser_config = BrowserConfig(
    browser_mode="cdp",
    use_managed_browser=True,
    headless=True
)

async with AsyncWebCrawler(config=browser_config) as crawler:
    result = await crawler.arun(
        url="https://example.com",
        config=CrawlerRunConfig()
    )
```

Sources: `[tests/browser/test_cdp_strategy.py:27-31]()`, `[crawl4ai/cli.py:158-163]()`

---

## Browser Modes Comparison

"Browser Mode Architecture"
```mermaid
graph TB
    subgraph "Browser Mode Selection"
        "BrowserConfig.browser_mode"
        
        "BrowserConfig.browser_mode" -->|"cdp"| "CDPBrowserStrategy"
        "BrowserConfig.browser_mode" -->|"default"| "AsyncPlaywrightCrawlerStrategy"
    end
    
    subgraph "CDP Mode Flow"
        "CDPBrowserStrategy" --> "Connect_via_CDP"
        "Connect_via_CDP" --> "Shared_Browser_Process"
    end
    
    subgraph "Standard Mode Flow"
        "AsyncPlaywrightCrawlerStrategy" --> "Launch_new_browser_process"
        "Launch_new_browser_process" --> "Isolated_Browser_Process"
    end
```

| Mode | Behavior | Process Ownership | Lifetime |
|------|----------|-------------------|----------|
| **cdp** | Connects to existing CDP endpoint | Shared | Managed by external process or CLI |
| **default** | Launches new Playwright instance | Per-crawler | During `AsyncWebCrawler` context |

Sources: `[tests/browser/test_cdp_strategy.py:27-33]()`, `[tests/browser/test_playwright_strategy.py:26-34]()`

---

## Command Implementation Details

"CLI to Code Entity Mapping"
```mermaid
graph LR
    subgraph "CLI Layer (crawl4ai/cli.py)"
        "run_crawler"
        "cli_main"
    end
    
    subgraph "Browser Management (crawl4ai/browser_manager.py)"
        "BrowserManager.start()"
        "BrowserManager.get_page()"
        "BrowserManager.close()"
    end
    
    subgraph "Core Components"
        "BrowserConfig"
        "CrawlerRunConfig"
        "AsyncWebCrawler"
    end
    
    "cli_main" --> "run_crawler"
    "run_crawler" --> "AsyncWebCrawler"
    "AsyncWebCrawler" --> "BrowserManager.start()"
    "BrowserManager.start()" --> "BrowserConfig"
```

### Screenshot and Display Management

When controlling the browser, specific adjustments are made for content capture. For example, `take_screenshot_scroller` freezes element dimensions to prevent distortion on dynamic sites (like Elementor) before capturing segments.

Sources: `[tests/test_issue_1370_1818_1762_1509.py:107-124]()`

### Logging in Browser Control

The `AsyncLogger` ensures that diagnostic information from browser control commands is sent to `stderr` by default. This prevents log pollution of `stdout`, which is critical for tools that expect clean data output (like MCP stdio transports).

Sources: `[crawl4ai/async_logger.py:145-151]()`, `[tests/test_async_logger_stderr.py:47-68]()`

---

# Page: CDP and Configuration

# CDP and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/__init__.py](crawl4ai/__init__.py)
- [crawl4ai/async_configs.py](crawl4ai/async_configs.py)
- [crawl4ai/async_crawler_strategy.py](crawl4ai/async_crawler_strategy.py)
- [crawl4ai/async_database.py](crawl4ai/async_database.py)
- [crawl4ai/async_logger.py](crawl4ai/async_logger.py)
- [crawl4ai/async_webcrawler.py](crawl4ai/async_webcrawler.py)
- [crawl4ai/browser_manager.py](crawl4ai/browser_manager.py)
- [crawl4ai/cli.py](crawl4ai/cli.py)
- [crawl4ai/content_filter_strategy.py](crawl4ai/content_filter_strategy.py)
- [crawl4ai/content_scraping_strategy.py](crawl4ai/content_scraping_strategy.py)
- [crawl4ai/models.py](crawl4ai/models.py)
- [docs/examples/llm_markdown_generator.py](docs/examples/llm_markdown_generator.py)
- [docs/md_v2/core/fit-markdown.md](docs/md_v2/core/fit-markdown.md)
- [docs/md_v2/core/markdown-generation.md](docs/md_v2/core/markdown-generation.md)
- [docs/md_v2/core/simple-crawling.md](docs/md_v2/core/simple-crawling.md)
- [tests/browser/test_page_reuse_race_condition.py](tests/browser/test_page_reuse_race_condition.py)
- [tests/test_async_logger_stderr.py](tests/test_async_logger_stderr.py)
- [tests/test_issue_1213_bm25_dedup.py](tests/test_issue_1213_bm25_dedup.py)
- [tests/test_issue_1370_1818_1762_1509.py](tests/test_issue_1370_1818_1762_1509.py)

</details>



This page documents the `crwl cdp` command for launching standalone browsers with Chrome DevTools Protocol (CDP) debugging enabled, and covers advanced CLI configuration features including validation, deep crawling, and LLM-powered extraction.

For basic CLI crawling operations, see [Basic CLI Usage](#8.1). For browser profile management used with CDP, see [Profile Management](#8.2). For managing persistent browser instances, see [Browser Control](#8.3).

---

## 1. Chrome DevTools Protocol (CDP) Overview

CDP is a protocol that allows tools to instrument, inspect, debug, and profile Chromium-based browsers. The `crwl cdp` command launches a standalone browser with CDP debugging enabled, providing a WebSocket endpoint that external tools (Puppeteer, Playwright, Selenium) can connect to for automation.

**Key Use Cases:**
- Remote browser automation from external scripts.
- Debugging complex JavaScript interactions.
- Multi-tool workflows where different tools need to share the same browser session.
- Long-running browser sessions with persistent state.

**CDP vs. Standard Crawling:**
- **Standard crawling**: `AsyncWebCrawler` manages the full browser lifecycle internally via `AsyncCrawlerStrategy` [crawl4ai/async_webcrawler.py:115-174]().
- **CDP mode**: Browser runs independently as a `ManagedBrowser` instance; external tools connect via the `cdp_url` endpoint [crawl4ai/browser_manager.py:44-67]().
- CDP allows multiple clients to connect to the same browser instance.

Sources: [crawl4ai/cli.py:929-1001](), [crawl4ai/browser_manager.py:44-67]()

---

## 2. CDP Command Structure

The `crwl cdp` command is implemented in the `cdp_cmd` function and uses `BrowserProfiler` to manage the browser process.

Title: CDP Command Architecture
```mermaid
graph TB
    subgraph "CLI_Layer"
        cdp_cmd["cdp_cmd()<br/>@cli.command('cdp')"]
    end
    
    subgraph "Browser_Management"
        profiler["BrowserProfiler"]
        launch_standalone["launch_standalone_browser()"]
        managed_browser["ManagedBrowser"]
    end
    
    subgraph "Browser_Process"
        chromium["Chromium/Firefox<br/>with --remote-debugging-port"]
        cdp_endpoint["WebSocket CDP Endpoint<br/>ws://localhost:PORT/devtools"]
    end
    
    subgraph "Configuration_Entities"
        user_data["BrowserConfig.user_data_dir"]
        port["BrowserConfig.debugging_port"]
        headless["BrowserConfig.headless"]
        host["BrowserConfig.host"]
    end
    
    cdp_cmd --> profiler
    profiler --> launch_standalone
    launch_standalone --> managed_browser
    managed_browser --> chromium
    chromium --> cdp_endpoint
    
    user_data --> managed_browser
    port --> managed_browser
    headless --> managed_browser
    host --> managed_browser
```

**CDP Command Execution Flow**

Sources: [crawl4ai/cli.py:929-1001](), [crawl4ai/browser_manager.py:44-67]()

---

## 3. Basic CDP Usage

### 3.1 Launch Browser with Default Settings

```bash
# Launch Chromium with CDP on port 9222
crwl cdp

# Output:
# CDP URL: ws://127.0.0.1:9222/devtools/browser/xxx
# Press 'q' to quit
```

The browser stays running until you press 'q' in the terminal. The `cdp_url` is displayed and can be used by external tools [crawl4ai/cli.py:957-1001]().

### 3.2 Custom Port and Browser Type

```bash
# Use Firefox with custom port
crwl cdp --browser-type firefox --port 9223

# Launch in headless mode
crwl cdp --headless

# Use incognito mode (no profile persistence)
crwl cdp --incognito
```

**Options:**

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `--user-data-dir` | `-d` | path | temp dir | Directory for browser profile data [crawl4ai/browser_manager.py:163]() |
| `--port` | `-P` | int | 9222 | CDP debugging port [crawl4ai/browser_manager.py:167]() |
| `--browser-type` | `-b` | choice | chromium | Browser type: chromium, firefox, or webkit [crawl4ai/browser_manager.py:162]() |
| `--headless` | | flag | false | Run without visible UI [crawl4ai/browser_manager.py:164]() |
| `--incognito` | | flag | false | Private mode (ignores user-data-dir) |

Sources: [crawl4ai/cli.py:930-936](), [crawl4ai/browser_manager.py:146-173]()

### 3.3 Using Custom Profile Directory

```bash
# Create and use persistent profile
mkdir ~/my-browser-profile
crwl cdp --user-data-dir ~/my-browser-profile --port 9222

# Later sessions reuse the same profile (cookies, storage, etc.)
crwl cdp --user-data-dir ~/my-browser-profile --port 9222
```

The `user_data_dir` specifies where browser data (cookies, local storage) is stored [crawl4ai/browser_manager.py:163](). 

---

## 4. CDP Integration with External Tools

Once the CDP browser is running, external automation tools can connect to the WebSocket endpoint.

Title: Multi-Tool CDP Connection Architecture
```mermaid
graph LR
    subgraph "crwl_cdp_Process"
        managed_browser["ManagedBrowser<br/>:9222"]
        cdp_url_entity["cdp_url<br/>ws://localhost:9222"]
    end
    
    subgraph "External_Clients"
        puppeteer["Puppeteer<br/>puppeteer.connect()"]
        playwright["Playwright<br/>browser.connectOverCDP()"]
        selenium["Selenium<br/>Remote WebDriver"]
        crawl4ai_client["Crawl4AI<br/>BrowserConfig(cdp_url='ws://...')"]
    end
    
    managed_browser --> cdp_url_entity
    cdp_url_entity --> puppeteer
    cdp_url_entity --> playwright
    cdp_url_entity --> selenium
    cdp_url_entity --> crawl4ai_client
```

Sources: [crawl4ai/cli.py:943-956](), [crawl4ai/browser_manager.py:44-67]()

---

## 5. Configuration System

The CLI supports multiple configuration methods for crawling operations, with a clear precedence hierarchy.

Title: Configuration Loading and Precedence Flow
```mermaid
graph TB
    subgraph "Configuration_Sources"
        yaml["YAML Config Files<br/>-B browser.yml<br/>-C crawler.yml<br/>-e extraction.yml"]
        cli_params["CLI Parameters<br/>-b key=value<br/>-c key=value"]
        schema["Schema Files<br/>-s schema.json"]
    end
    
    subgraph "Configuration_Parsing"
        load_config["load_config_file()"]
        parse_kv["parse_key_values()"]
        load_schema["load_schema_file()"]
    end
    
    subgraph "Code_Entities"
        bc["BrowserConfig"]
        crc["CrawlerRunConfig"]
        llm_cfg["LLMConfig"]
    end
    
    subgraph "Logic"
        merge["Config Merge<br/>File → CLI Override"]
    end
    
    yaml --> load_config
    cli_params --> parse_kv
    schema --> load_schema
    
    load_config --> merge
    parse_kv --> merge
    load_schema --> merge
    
    merge --> bc
    merge --> crc
    merge --> llm_cfg
```

Sources: [crawl4ai/cli.py:108-148](), [crawl4ai/async_configs.py:125-157]()

### 5.1 Configuration File Loading

The `load_config_file` function handles both YAML and JSON configuration files [crawl4ai/cli.py:135-146]():

**Supported formats:**
- `.yaml` / `.yml` files: Parsed with `yaml.safe_load()` [crawl4ai/cli.py:141-142]().
- `.json` files: Parsed with `json.load()` [crawl4ai/cli.py:143]().

### 5.2 Key-Value Parameter Parsing

The `parse_key_values` function parses CLI parameters in the format `key=value,key2=value2` [crawl4ai/cli.py:110-133]():

**Type inference:**
- `true`/`false` → `bool` [crawl4ai/cli.py:119-120]().
- Numeric strings → `int` or `float` [crawl4ai/cli.py:121-122]().
- `[item1,item2]` → `list` [crawl4ai/cli.py:123-124]().
- `{...}` → `dict` (JSON parsed) [crawl4ai/cli.py:125-129]().

### 5.3 Configuration Precedence

Precedence order is typically handled during CLI argument processing:
1. **CLI parameters** (`-b`, `-c`) - highest priority.
2. **Config files** (`-B`, `-C`, `-e`).
3. **Global Defaults** (`~/.crawl4ai/global.yml`) [crawl4ai/cli.py:45-54]().

---

## 6. Configuration Validation

### 6.1 BrowserConfig Parameters

CLI browser configuration via `-B` (file) or `-b` (key-value) maps to the `BrowserConfig` class [crawl4ai/async_configs.py:40-114]().

Common parameters [crawl4ai/browser_manager.py:70-125]():
- `headless` (bool): Run without UI.
- `viewport_width` / `viewport_height` (int): Window dimensions.
- `user_agent_mode` (str): `"random"`, `"desktop"`, `"mobile"`.
- `enable_stealth` (bool): Enable anti-detection features.
- `text_mode` (bool): Disable images/JS for speed.

### 6.2 CrawlerRunConfig Parameters

Crawler behavior maps to `CrawlerRunConfig` via `-C` (file) or `-c` (key-value) [crawl4ai/cli.py:152-164]().

Common parameters [crawl4ai/cli.py:194-199]():
- `css_selector` (str): Target specific elements.
- `word_count_threshold` (int): Minimum words per block.
- `delay_before_return_html` (float): Wait time in seconds.
- `cache_mode` (CacheMode): Controls cache behavior (e.g., `BYPASS`).

Sources: [crawl4ai/cli.py:152-164](), [crawl4ai/async_configs.py:40-114]()

---

## 7. Advanced CLI Features

### 7.1 Deep Crawling

The CLI supports multi-page crawling strategies via `CrawlerRunConfig` [crawl4ai/cli.py:31-34]().

Title: Deep Crawl Strategy Mapping
```mermaid
graph LR
    subgraph "CLI_Input"
        bfs_opt["BFS Strategy"]
        dfs_opt["DFS Strategy"]
        bf_opt["Best-First Strategy"]
    end
    
    subgraph "Strategy_Entities"
        BFSDeepCrawlStrategy["BFSDeepCrawlStrategy"]
        DFSDeepCrawlStrategy["DFSDeepCrawlStrategy"]
        BestFirstCrawlingStrategy["BestFirstCrawlingStrategy"]
    end
    
    subgraph "Run_Config"
        max_depth["CrawlerRunConfig.max_depth"]
        deep_cfg["CrawlerRunConfig.deep_crawl_strategy"]
    end
    
    bfs_opt --> BFSDeepCrawlStrategy
    dfs_opt --> DFSDeepCrawlStrategy
    bf_opt --> BestFirstCrawlingStrategy
    
    BFSDeepCrawlStrategy --> deep_cfg
    DFSDeepCrawlStrategy --> deep_cfg
    BestFirstCrawlingStrategy --> deep_cfg
```

Sources: [crawl4ai/cli.py:31-34](), [crawl4ai/async_configs.py:141-142]()

### 7.2 LLM-Powered Extraction

The CLI enables `LLMExtractionStrategy` through global configuration and command-line flags [crawl4ai/cli.py:61-84]().

The CLI invokes `setup_llm_config()` to check for `DEFAULT_LLM_PROVIDER` in `~/.crawl4ai/global.yml` [crawl4ai/cli.py:61-84]().

**Provider Configuration:**
- Uses `litellm` for multi-provider support [crawl4ai/cli.py:38]().
- Format: `company/model` (e.g., `openai/gpt-4o`) [crawl4ai/cli.py:68-70]().

Sources: [crawl4ai/cli.py:59-84](), [crawl4ai/cli.py:22]()

### 7.3 Content Filtering

Filters like `BM25ContentFilter` or `PruningContentFilter` can be applied to reduce noise [crawl4ai/cli.py:26-27]().

- **BM25**: Relevance-based filtering using a `user_query` [crawl4ai/content_filter_strategy.py:33-49]().
- **Pruning**: Structural filtering based on node density [crawl4ai/cli.py:27]().

Sources: [crawl4ai/content_filter_strategy.py:33-49](), [crawl4ai/cli.py:26-27]()

---

## 8. Output Formats

The CLI allows selecting output formats that transform the `CrawlResult` [crawl4ai/cli.py:18-19]():

| Format | Code Reference | Description |
|--------|----------------|-------------|
| `json` | `result.extracted_content` | Structured data from extraction strategies [crawl4ai/models.py:144](). |
| `markdown` | `result.markdown` | Raw markdown generated by `DefaultMarkdownGenerator` [crawl4ai/models.py:189-199](). |
| `markdown-fit` | `result.markdown.fit_markdown` | Markdown after applying content filtering [crawl4ai/models.py:124](). |

Sources: [crawl4ai/cli.py:18-19](), [crawl4ai/models.py:120-165]()

---

## 9. Global Configuration

The CLI manages persistent settings in `~/.crawl4ai/global.yml` [crawl4ai/cli.py:46-47]().

- `get_global_config()`: Reads from `Path.home() / ".crawl4ai" / "global.yml"` [crawl4ai/cli.py:45-54]().
- `save_global_config(config)`: Writes to the same path [crawl4ai/cli.py:56-59]().

Sources: [crawl4ai/cli.py:45-60]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/docker/api.py](deploy/docker/api.py)
- [deploy/docker/auth.py](deploy/docker/auth.py)
- [deploy/docker/config.yml](deploy/docker/config.yml)
- [deploy/docker/job.py](deploy/docker/job.py)
- [deploy/docker/requirements.txt](deploy/docker/requirements.txt)
- [deploy/docker/schemas.py](deploy/docker/schemas.py)
- [deploy/docker/server.py](deploy/docker/server.py)
- [deploy/docker/supervisord.conf](deploy/docker/supervisord.conf)
- [deploy/docker/tests/test_security_2026_04_b2.py](deploy/docker/tests/test_security_2026_04_b2.py)
- [deploy/docker/utils.py](deploy/docker/utils.py)
- [deploy/docker/webhook.py](deploy/docker/webhook.py)
- [docker-compose.yml](docker-compose.yml)

</details>



Docker Deployment provides a production-ready, self-contained server for Crawl4AI with a FastAPI REST API, browser pool management, job queuing, and real-time monitoring. This deployment mode packages the entire crawling infrastructure into a containerized service that exposes HTTP endpoints for crawling, markdown generation, LLM extraction, and media capture.

**Scope**: This document covers the Docker container architecture, API server implementation, deployment procedures, and operational features. For browser management internals, see [Browser Pool and Lifecycle](#3.1). For content processing strategies, see [Content Processing Pipeline](#4). For crawler configuration details, see [Configuration System](#2.3).

## Container Architecture

The Docker deployment runs as a single container managed by `supervisord`, which coordinates multiple processes and services. The architecture separates concerns between the API layer, browser management, job processing, and monitoring.

Title: Docker Container Process and Routing Architecture
```mermaid
graph TB
    subgraph Container["Container: unclecode/crawl4ai"]
        subgraph ProcessManager["supervisord"]
            Supervisor["supervisord<br/>deploy/docker/supervisord.conf"]
        end
        
        subgraph ApplicationLayer["Application Layer"]
            FastAPI["FastAPI App<br/>server.py:app<br/>Port 11235"]
            Redis["Redis Server<br/>localhost:6379"]
        end
        
        subgraph APIRoutes["API Routes"]
            CrawlRoute["/crawl<br/>server.py:609"]
            StreamRoute["/crawl/stream<br/>server.py:652"]
            JobRoute["/crawl/job<br/>job.py"]
            MDRoute["/md<br/>server.py:320"]
            LLMRoute["/llm/*<br/>server.py:511"]
            HTMLRoute["/html<br/>server.py:345"]
            ScreenshotRoute["/screenshot<br/>server.py:376"]
            PDFRoute["/pdf<br/>server.py:411"]
            JSRoute["/execute_js<br/>server.py:444"]
            MCPRoutes["/mcp/sse<br/>/mcp/ws<br/>mcp_bridge.py"]
        end
        
        subgraph CoreLogic["Core Logic Modules"]
            APIModule["api.py<br/>handle_crawl_request<br/>handle_stream_crawl_request<br/>handle_markdown_request"]
            CrawlerPool["crawler_pool.py<br/>get_crawler<br/>close_all<br/>janitor"]
            WebhookService["webhook.py<br/>WebhookDeliveryService"]
            EgressBroker["egress_broker.py<br/>enforce_egress<br/>resolve_and_pin"]
        end
        
        subgraph BackgroundTasks["Background Tasks"]
            Janitor["Janitor Task<br/>crawler_pool.janitor<br/>Browser cleanup"]
            ArtifactJanitor["Artifact Janitor<br/>server.py:173<br/>File cleanup"]
            WorkQueue["WorkQueue<br/>work_queue.py<br/>Background jobs"]
        end
        
        subgraph Config["Configuration"]
            ConfigYML["config.yml<br/>deploy/docker/config.yml"]
        end
    end
    
    subgraph External["External Clients"]
        HTTPClient["HTTP Clients<br/>REST API calls"]
        Playground["Playground UI<br/>:11235/playground"]
        Dashboard["Monitor Dashboard<br/>:11235/dashboard"]
    end
    
    Supervisor --> FastAPI
    Supervisor --> Redis
    
    FastAPI --> CrawlRoute
    FastAPI --> StreamRoute
    FastAPI --> JobRoute
    FastAPI --> MDRoute
    FastAPI --> LLMRoute
    FastAPI --> HTMLRoute
    FastAPI --> ScreenshotRoute
    FastAPI --> PDFRoute
    FastAPI --> JSRoute
    FastAPI --> MCPRoutes
    
    CrawlRoute --> APIModule
    StreamRoute --> APIModule
    JobRoute --> APIModule
    MDRoute --> APIModule
    LLMRoute --> APIModule
    
    APIModule --> CrawlerPool
    APIModule --> EgressBroker
    
    JobRoute --> Redis
    JobRoute --> WebhookService
    
    FastAPI --> Janitor
    FastAPI --> ArtifactJanitor
    FastAPI --> WorkQueue
    
    ConfigYML -.-> FastAPI
    
    HTTPClient --> FastAPI
    Playground --> FastAPI
    Dashboard --> FastAPI
```
Sources: [deploy/docker/server.py:1-206](), [deploy/docker/api.py:1-159](), [deploy/docker/config.yml:1-133](), [deploy/docker/supervisord.conf:1-32]()

## Process Management with supervisord

The container uses `supervisord` to manage the FastAPI application server and Redis instance. The supervisor configuration ensures both services start automatically and restart on failure.

| Component | Process | Managed By | Purpose |
|-----------|---------|------------|---------|
| FastAPI Application | `gunicorn server:app` | supervisord | HTTP API server on port 11235 using UvicornWorker [deploy/docker/supervisord.conf:23-23]() |
| Redis Server | `redis-server` | supervisord | Job queue and task state storage [deploy/docker/supervisord.conf:9-9]() |
| Janitor Task | `asyncio.create_task(janitor())` | FastAPI lifespan | Browser pool cleanup [deploy/docker/server.py:192-192]() |
| Artifact Janitor | `asyncio.create_task(_artifact_janitor())` | FastAPI lifespan | Sandboxed artifact store cleanup [deploy/docker/server.py:173-173]() |

The FastAPI application uses an async lifespan context manager ([deploy/docker/server.py:161-206]()) that initializes the sandboxed artifact store, starts the localhost pinning forward-proxy via `PinningProxy` ([deploy/docker/server.py:178-179]()), and initializes the bounded background job queue ([deploy/docker/server.py:182-187]()).

Sources: [deploy/docker/server.py:161-206](), [deploy/docker/supervisord.conf:1-32]()

## API Server Implementation

The FastAPI server implements the REST API with middleware for security, rate limiting, and observability. It uses a global semaphore `GLOBAL_SEM` to cap the number of concurrent pages ([deploy/docker/server.py:86-87]()).

Title: API Request Handling and Security Middleware
```mermaid
graph TB
    subgraph Middleware["Middleware Stack"]
        AuthGate["AuthGateMiddleware<br/>auth_gate.py"]
        HTTPS["HTTPSRedirectMiddleware<br/>server.py:61"]
        TrustedHost["TrustedHostMiddleware<br/>server.py:62"]
        RateLimit["SlowAPI Limiter<br/>server.py:71"]
        Prometheus["Prometheus Metrics<br/>server.py:73"]
    end
    
    subgraph Routes["Route Handlers"]
        PublicEndpoints["Public Endpoints"]
        JobEndpoints["Job Queue Endpoints"]
        MCPEndpoints["MCP Protocol"]
        StaticRoutes["Static Content"]
    end
    
    subgraph PublicEndpoints["Public Endpoints"]
        Crawl["/crawl<br/>POST"]
        Stream["/crawl/stream<br/>POST"]
        Markdown["/md<br/>POST"]
        HTML["/html<br/>POST"]
        Screenshot["/screenshot<br/>POST"]
        PDF["/pdf<br/>POST"]
        LLM["/llm/{url:path}<br/>GET"]
    end
    
    subgraph AuthSystem["Authentication"]
        TokenEndpoint["/token<br/>POST"]
        JWTDecode["decode_token<br/>auth.py:101"]
        SecretKey["resolve_secret_key<br/>auth.py:42"]
    end
    
    Request["HTTP Request"] --> Middleware
    Middleware --> Routes
    
    Routes --> PublicEndpoints
    Routes --> JobEndpoints
    Routes --> MCPEndpoints
    Routes --> StaticRoutes
    
    AuthGate --> JWTDecode
    JWTDecode --> SecretKey
```
Sources: [deploy/docker/server.py:61-73](), [deploy/docker/auth.py:1-133](), [deploy/docker/config.yml:55-71]()

## Request Processing Flow

The API server delegates request handling to specialized functions that orchestrate browser management, crawling, and result generation. A critical security feature is the global page cap implemented via `capped_arun` which wraps `AsyncWebCrawler.arun` with `GLOBAL_SEM` ([deploy/docker/server.py:153-156]()). Egress hardening is applied to the default browser config to protect against DNS-rebinding and SSRF ([deploy/docker/server.py:122-136]()).

Sources: [deploy/docker/server.py:86-87](), [deploy/docker/server.py:153-156](), [deploy/docker/api.py:119-192]()

## Job Queue System with Webhooks

The job queue system uses Redis for task state storage and supports webhook notifications for asynchronous job completion. Background jobs are submitted to a bounded work queue with per-principal quotas ([deploy/docker/api.py:34-53]()).

Title: Asynchronous Job Lifecycle and Webhook Notification
```mermaid
graph TB
    subgraph JobSubmission["Job Submission"]
        SubmitReq["POST /crawl/job<br/>job.py:114"]
        EnqueueJob["_enqueue_job<br/>api.py:34"]
        StoreTask["Redis HSET task:{id}<br/>api.py:113"]
    end
    
    subgraph BackgroundExecution["Background Execution"]
        WorkQueue["WorkQueue.submit<br/>work_queue.py"]
        RunnerFunc["process_llm_extraction<br/>api.py:194"]
        CallCrawl["crawler.arun()"]
    end
    
    subgraph WebhookSystem["Webhook System"]
        WebhookSvc["WebhookDeliveryService<br/>webhook.py"]
        SendWebhook["send_webhook<br/>webhook.py:98"]
    end
    
    subgraph RedisStorage["Redis Storage"]
        TaskHash["task:{task_id}<br/>TTL: task_ttl_seconds"]
    end
    
    SubmitReq --> EnqueueJob
    EnqueueJob --> WorkQueue
    WorkQueue --> RunnerFunc
    RunnerFunc --> StoreTask
    
    RunnerFunc --> CallCrawl
    CallCrawl --> WebhookSvc
    WebhookSvc --> SendWebhook
    
    StoreTask --> TaskHash
```
Sources: [deploy/docker/api.py:34-53](), [deploy/docker/api.py:104-117](), [deploy/docker/api.py:194-213](), [deploy/docker/config.yml:24-34](), [deploy/docker/job.py:68-150]()

## Configuration System

The configuration system uses `config.yml` for server settings with environment variable overrides for sensitive values and specific overrides for `LLM_PROVIDER` and `REDIS_TASK_TTL` ([deploy/docker/utils.py:130-150]()).

| Section | Key Settings | Default | Override Via |
|---------|-------------|---------|--------------|
| app | host, port | 127.0.0.1:11235 | config.yml [deploy/docker/config.yml:8-9]() |
| llm | provider | openai/gpt-4o-mini | `LLM_PROVIDER` env [deploy/docker/utils.py:130-133]() |
| redis | task_ttl_seconds | 3600 | `REDIS_TASK_TTL` env [deploy/docker/utils.py:142-149]() |
| security | jwt_enabled | false | config.yml [deploy/docker/config.yml:62]() |
| crawler | max_pages | 40 | config.yml [deploy/docker/config.yml:85]() |
| webhooks | enabled | true | config.yml [deploy/docker/config.yml:124]() |

Sources: [deploy/docker/config.yml:1-133](), [deploy/docker/utils.py:114-150]()

## API Endpoints Reference

The server exposes multiple endpoint categories for crawling, extraction, and management.

| Category | Endpoint | Method | Purpose |
|----------|----------|--------|---------|
| **Crawling** | `/crawl` | POST | Synchronous multi-URL crawl |
| | `/crawl/stream` | POST | Streaming crawl with NDJSON |
| | `/crawl/job` | POST | Async job submission [deploy/docker/job.py:114]() |
| **Extraction** | `/md` | POST | Markdown generation with filtering |
| | `/html` | POST | Preprocessed HTML extraction |
| | `/llm` | GET | LLM Q&A over content [deploy/docker/api.py:119]() |
| | `/llm/job` | POST | Async LLM extraction job [deploy/docker/job.py:68]() |
| **Media** | `/screenshot` | POST | Full-page PNG screenshot |
| | `/pdf` | POST | PDF document generation |
| **MCP** | `/mcp/sse` | GET | MCP via Server-Sent Events |
| | `/mcp/ws` | WS | MCP via WebSocket |

Sources: [deploy/docker/server.py:1-206](), [deploy/docker/api.py:119-192](), [deploy/docker/job.py:1-150]()

## Authentication System

Authentication is handled by `AuthGateMiddleware` which runs as the outermost ASGI layer. The system supports JWT (HS256) and a static API token ([deploy/docker/auth.py:1-19]()). Production deployments require a strong `SECRET_KEY` of at least 32 characters ([deploy/docker/auth.py:58-62]()).

Sources: [deploy/docker/auth.py:1-133](), [deploy/docker/config.yml:55-71](), [deploy/docker/server.py:104-110]()

## Child Pages
- [Docker Setup](#9.1) — Detailed installation and environment configuration via `config.yml` and `.llm.env`.
- [API Endpoints](#9.2) — Complete reference for all REST endpoints including `/crawl`, `/md`, and `/screenshot`.
- [Job Queue and Webhooks](#9.3) — Async processing via `/crawl/job` and notification delivery through `WebhookDeliveryService`.
- [Docker LLM Configuration](#9.4) — Provider setup, `LLM_PROVIDER` overrides, and per-request `LLMConfig`.
- [Docker Hooks System](#9.5) — Declarative hooks in the Docker API and security model.
- [Model Context Protocol](#9.6) — MCP integration for AI assistants via SSE and WebSocket transports.
- [Authentication and Security](#9.7) — JWT implementation, `SECRET_KEY` management, and production hardening.

---

# Page: Docker Setup

# Docker Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/docker/README.md](deploy/docker/README.md)
- [deploy/docker/requirements.txt](deploy/docker/requirements.txt)
- [deploy/docker/supervisord.conf](deploy/docker/supervisord.conf)
- [docker-compose.yml](docker-compose.yml)
- [docs/blog/release-v0.7.4.md](docs/blog/release-v0.7.4.md)
- [docs/blog/release-v0.8.5.md](docs/blog/release-v0.8.5.md)
- [docs/md_v2/assets/page_actions.css](docs/md_v2/assets/page_actions.css)
- [docs/md_v2/assets/page_actions.js](docs/md_v2/assets/page_actions.js)
- [docs/md_v2/blog/index.md](docs/md_v2/blog/index.md)
- [docs/md_v2/blog/releases/v0.8.5.md](docs/md_v2/blog/releases/v0.8.5.md)
- [docs/md_v2/branding/index.md](docs/md_v2/branding/index.md)
- [docs/md_v2/core/self-hosting.md](docs/md_v2/core/self-hosting.md)
- [docs/releases_review/demo_v0.8.5.py](docs/releases_review/demo_v0.8.5.py)
- [mkdocs.yml](mkdocs.yml)

</details>



This document covers the technical setup and deployment of Crawl4AI using Docker. It explains the Docker image architecture, build process, container configuration, and deployment options. For information about using the Docker API endpoints, see [API Endpoints](#9.2). For job queue and webhook configuration, see [Job Queue and Webhooks](#9.3).

## Overview

Crawl4AI provides a production-ready Docker image that packages the entire crawling infrastructure into a single container. The image includes:

- FastAPI server with REST API endpoints [deploy/docker/requirements.txt:1-2]()
- Redis for job queue management [deploy/docker/supervisord.conf:6-9]()
- Supervisord for process management [deploy/docker/supervisord.conf:1-2]()
- Pre-installed Chromium browser with Playwright [deploy/docker/README.md:177-181]()
- Multi-architecture support (AMD64/ARM64) [deploy/docker/README.md:132-133]()

The Docker deployment exposes the API on port `11235` [docker-compose.yml:6]() and provides both synchronous and streaming crawl endpoints, a monitoring dashboard, and a playground interface.

**Sources:** [deploy/docker/README.md:1-117](), [docker-compose.yml:1-51](), [deploy/docker/supervisord.conf:1-33]()

## Docker Image Architecture

### System and Code Entity Association

```mermaid
graph TB
    subgraph "Docker Image: unclecode/crawl4ai"
        Base["Python 3.12 Slim<br/>Debian Bookworm"]
        
        subgraph "System Dependencies"
            Sys1["Browser Libraries<br/>libglib2.0, libnss3, libgbm1"]
            Sys2["Build Tools<br/>cmake, pkg-config, gcc"]
            Sys3["redis-server"]
            Sys4["supervisord"]
        end
        
        subgraph "Python Environment"
            Core["crawl4ai Library<br/>INSTALL_TYPE=default|all|torch"]
            FastAPI["FastAPI + Gunicorn"]
            Playwright["Playwright + Chromium"]
            Optional["Optional: torch, transformers<br/>INSTALL_TYPE=all"]
        end
        
        subgraph "Application Layer (deploy/docker/)"
            Server["server.py<br/>FastAPI App"]
            API["api.py<br/>Endpoint Handlers"]
            Config["config.yml<br/>Configuration"]
            Pool["crawler_pool.py<br/>Browser Pool Manager"]
        end
        
        subgraph "Static Assets"
            Play["Playground UI<br/>/static/playground"]
            Monitor["Monitoring Dashboard<br/>/static/monitor"]
        end
    end
    
    Base --> Sys1
    Base --> Sys2
    Base --> Sys3
    Base --> Sys4
    Base --> Core
    Core --> FastAPI
    Core --> Playwright
    Core --> Optional
    
    FastAPI --> Server
    Server --> API
    Server --> Config
    Server --> Pool
    Server --> Play
    Server --> Monitor

    classDef core fill:#f9f9f9,stroke:#333,stroke-width:2px
    class Server,API core
```

**Diagram 1: Docker Image Layer Structure**

The image uses a multi-stage build process that installs system dependencies, Python packages, and application code. The final image runs as a non-root user `appuser` for security [docker-compose.yml:48]().

**Sources:** [docker-compose.yml:4-48](), [deploy/docker/requirements.txt:1-16](), [deploy/docker/supervisord.conf:10-25]()

## Build Parameters and Installation Types

The Docker image supports several build arguments that control what features are included:

```mermaid
graph LR
    subgraph "Build Arguments (Dockerfile)"
        IT["INSTALL_TYPE"]
        GPU["ENABLE_GPU"]
        ARCH["TARGETARCH"]
    end
    
    subgraph "INSTALL_TYPE Options"
        IT --> Default["default<br/>Basic crawling<br/>Smallest size"]
        IT --> All["all<br/>torch + transformers<br/>CosineStrategy support<br/>Largest size"]
        IT --> Torch["torch<br/>PyTorch only"]
    end
    
    subgraph "Platform Detection"
        ARCH --> AMD64["amd64<br/>libomp-dev<br/>Optional CUDA"]
        ARCH --> ARM64["arm64<br/>libopenblas-dev"]
    end
    
    GPU --> CUDAYes["true: Install nvidia-cuda-toolkit<br/>AMD64 only"]
    GPU --> CUDANo["false: Skip GPU"]
```

**Diagram 2: Docker Build Configuration Matrix**

| Build Argument | Default | Purpose | Impact |
|----------------|---------|---------|--------|
| `INSTALL_TYPE` | `default` | Feature set selection [docker-compose.yml:61]() | Image size and capabilities |
| `ENABLE_GPU` | `false` | CUDA toolkit installation [docker-compose.yml:62]() | GPU acceleration (AMD64 only) |
| `IMAGE` | `unclecode/crawl4ai` | Base image name [docker-compose.yml:54]() | Target registry |
| `TAG` | `latest` | Image version tag [docker-compose.yml:54]() | Version to pull/build |

**Sources:** [docker-compose.yml:54-62](), [deploy/docker/README.md:197-204]()

## Container Lifecycle and Supervisord

The container uses `supervisord` to manage multiple processes in the foreground [deploy/docker/supervisord.conf:2]():

```mermaid
graph TB
    subgraph "Container Start"
        CMD["CMD supervisord -c supervisord.conf"]
    end
    
    CMD --> Super["supervisord Process"]
    
    Super --> Redis["redis-server<br/>Port 6379<br/>Local only"]
    Super --> Gunicorn["gunicorn<br/>--worker-class uvicorn.workers.UvicornWorker<br/>server:app"]
    
    subgraph "Gunicorn Workers"
        Gunicorn --> W1["Worker 1<br/>FastAPI App"]
    end
    
    subgraph "FastAPI Lifespan"
        W1 --> Init["lifespan startup"]
        Init --> Pool["Browser Pool"]
        Init --> Monitor["MonitorStats"]
    end
    
    Redis -.-> Queue["Job Queue<br/>Redis-backed"]
    W1 -.-> Queue
```

**Diagram 3: Container Process Architecture**

The Supervisord configuration [deploy/docker/supervisord.conf:1-33]() manages two services:
- **Redis** [deploy/docker/supervisord.conf:6-16](): Loopback-only and password-protected server for job queueing.
- **Gunicorn** [deploy/docker/supervisord.conf:18-32](): WSGI server with workers running the FastAPI app on the port specified by `GUNICORN_BIND`.

**Sources:** [deploy/docker/supervisord.conf:1-33](), [docker-compose.yml:5-6]()

## Deployment Options

### Option 1: Docker Compose

The `docker-compose.yml` provides a standard deployment configuration with security hardening, such as dropping capabilities and using a read-only root filesystem [docker-compose.yml:23-29]().

```yaml
# docker-compose.yml snippet
services:
  crawl4ai:
    image: ${IMAGE:-unclecode/crawl4ai:${TAG:-latest}}
    ports:
      - "11235:11235"
    env_file:
      - .llm.env
    shm_size: "1gb"
    read_only: true
    tmpfs:
      - /tmp
      - /var/lib/redis
```

Compose usage:

```bash
# Build locally with specific installation type
INSTALL_TYPE=all docker compose up --build -d
```

**Sources:** [docker-compose.yml:1-65](), [deploy/docker/README.md:183-204]()

## Environment Variables and LLM Configuration

The Docker container supports multiple LLM providers through a hierarchical configuration system [deploy/docker/README.md:158-177]().

### LLM Provider Association

```mermaid
graph LR
    subgraph "LLM Configuration Priority"
        P1["1. Environment Variable<br/>LLM_PROVIDER"]
        P2["2. API Request Parameter<br/>provider: '...'"]
        P3["3. Config File Default<br/>config.yml"]
    end
    
    subgraph "API Keys (.llm.env)"
        K1["OPENAI_API_KEY"]
        K2["ANTHROPIC_API_KEY"]
        K3["GROQ_API_KEY"]
        K4["GEMINI_API_TOKEN"]
    end
    
    P1 -.->|Used by| Server["FastAPI Server"]
    P2 -.-> Server
    P3 -.-> Server
    
    K1 --> Server
    K2 --> Server
    K3 --> Server
    K4 --> Server
```

**Diagram 4: LLM Provider Configuration**

The `.llm.env` file [docker-compose.yml:8]() is used to store API keys. The system automatically selects the appropriate key based on the provider [deploy/docker/README.md:177]().

**Sources:** [deploy/docker/README.md:156-177](), [docker-compose.yml:7-18]()

## Resource Management and Security

### Shared Memory (shm-size)
Chromium requires shared memory for stability. The setup uses a private sized `tmpfs` of `1gb` [docker-compose.yml:21]().

### Security Hardening
The container is configured with "Least Privilege" principles:
- **Capabilities**: Drops all capabilities (`cap_drop: ALL`) [docker-compose.yml:23-24]().
- **Privilege Escalation**: Forbidden (`no-new-privileges:true`) [docker-compose.yml:26]().
- **PID Limit**: Capped at 512 [docker-compose.yml:27]().
- **Filesystem**: Read-only root with specific `tmpfs` mounts for writable paths [docker-compose.yml:29-34]().

### Health Check Configuration
The Docker Compose configuration includes a health check against the `/health` endpoint [docker-compose.yml:42-47]():

```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:11235/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 40s
```

**Sources:** [docker-compose.yml:19-47](), [docs/md_v2/core/self-hosting.md:3-10]()

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/docker/api.py](deploy/docker/api.py)
- [deploy/docker/auth.py](deploy/docker/auth.py)
- [deploy/docker/config.yml](deploy/docker/config.yml)
- [deploy/docker/job.py](deploy/docker/job.py)
- [deploy/docker/schemas.py](deploy/docker/schemas.py)
- [deploy/docker/server.py](deploy/docker/server.py)
- [deploy/docker/tests/test_security_2026_04_b2.py](deploy/docker/tests/test_security_2026_04_b2.py)
- [deploy/docker/utils.py](deploy/docker/utils.py)
- [deploy/docker/webhook.py](deploy/docker/webhook.py)
- [docs/examples/assets/basic.png](docs/examples/assets/basic.png)
- [docs/examples/assets/css_js.png](docs/examples/assets/css_js.png)
- [docs/examples/assets/css_selector.png](docs/examples/assets/css_selector.png)
- [docs/examples/assets/semantic_extraction_cosine.png](docs/examples/assets/semantic_extraction_cosine.png)
- [docs/examples/assets/semantic_extraction_llm.png](docs/examples/assets/semantic_extraction_llm.png)
- [docs/examples/rest_call.py](docs/examples/rest_call.py)

</details>



## Purpose and Scope

This document describes the REST API endpoints exposed by the Crawl4AI Docker server. These endpoints provide HTTP access to crawling, content processing, LLM extraction, and system management. The server follows a hardened security model, utilizing a 3-tier browser pool and resource governance to prevent DoS and unauthorized access.

The server runs on port 11235 by default [deploy/docker/utils.py:27](). All endpoints are protected by the `AuthGateMiddleware` [deploy/docker/server.py:18]() which enforces authentication via JWT or static API tokens.

---

## Endpoint Architecture Overview

The API is built using FastAPI. `server.py` handles route definitions and lifecycle management, while `api.py` contains the business logic for crawling and extraction.

Title: API Request Flow and Entity Mapping
```mermaid
graph TB
    subgraph "Client Space"
        User["Client Request"]
    end
    
    subgraph "FastAPI Entity Space (server.py)"
        Gate["AuthGateMiddleware"]
        Limiter["slowapi.Limiter"]
        Sem["GLOBAL_SEM (Semaphore)"]
        Router["FastAPI Router"]
    end
    
    subgraph "Execution Space (api.py)"
        H_Crawl["handle_crawl_request"]
        H_Stream["handle_stream_crawl_request"]
        H_LLM["handle_llm_qa"]
        H_MD["handle_markdown_request"]
    end

    subgraph "Core Entity Space"
        Pool["crawler_pool.get_crawler"]
        Crawler["AsyncWebCrawler"]
        Strategy["AsyncCrawlerStrategy"]
    end
    
    User --> Gate
    Gate --> Limiter
    Limiter --> Router
    
    Router -->|POST /crawl| H_Crawl
    Router -->|POST /crawl/stream| H_Stream
    Router -->|POST /md| H_MD
    Router -->|GET /llm| H_LLM
    
    H_Crawl --> Sem
    Sem --> Pool
    Pool --> Crawler
    Crawler --> Strategy
```
**Sources:** [deploy/docker/server.py:10-40](), [deploy/docker/server.py:85-87](), [deploy/docker/api.py:119-126](), [deploy/docker/api.py:319-325]()

---

## Core Crawling Endpoints

### POST /crawl
The primary endpoint for batch web crawling. It supports up to 100 URLs per request [deploy/docker/schemas.py:8]().

- **Concurrency Control**: Every call to `AsyncWebCrawler.arun` is wrapped in `capped_arun`, which acquires a slot from `GLOBAL_SEM` [deploy/docker/server.py:153-156](). The default cap is 30-40 pages [deploy/docker/server.py:86](), [deploy/docker/utils.py:67]().
- **Hardening**: `BrowserConfig` is passed through `enforce_egress` to prevent DNS rebinding and access to internal metadata services [deploy/docker/server.py:134-135]().

**Sources:** [deploy/docker/server.py:153-156](), [deploy/docker/schemas.py:7-18](), [deploy/docker/api.py:319-380]()

### POST /crawl/stream
A streaming variant that uses `StreamingResponse` to return results as they are generated.
- **Implementation**: Uses `handle_stream_crawl_request` [deploy/docker/api.py:713]() and `stream_results` [deploy/docker/api.py:480]().
- **Monitoring**: Each JSON chunk includes `server_memory_mb` for real-time resource tracking [deploy/docker/api.py:488-490]().

**Sources:** [deploy/docker/api.py:480-514](), [deploy/docker/api.py:713-778]()

---

## Content Extraction and Processing

### POST /md
Generates high-quality Markdown from a URL using various filtering strategies.

| Filter Type | Strategy Class | Purpose |
| :--- | :--- | :--- |
| `raw` | N/A | Returns raw markdown without filtering |
| `fit` | `PruningContentFilter` | Heuristic-based cleaning of boilerplate |
| `bm25` | `BM25ContentFilter` | Relevance-based filtering using query `q` |
| `llm` | `LLMContentFilter` | Semantic filtering using an LLM |

**Sources:** [deploy/docker/api.py:241-317](), [deploy/docker/utils.py:16-20]()

### GET /llm/{url:path}
Performs a "Quick Q&A" on a specific URL.
- **Data Flow**: The endpoint crawls the URL, extracts markdown, and feeds it as context to `perform_completion_with_backoff` [deploy/docker/api.py:149-179]().
- **Security**: The `base_url` for the LLM is derived server-side to prevent credential exfiltration [deploy/docker/api.py:165-168]().

**Sources:** [deploy/docker/api.py:119-189]()

---

## Media and Execution Endpoints

### POST /screenshot & POST /pdf
Captures visual snapshots of the target page.
- **Artifact Storage**: Files are not saved to arbitrary paths (to prevent RCE). They are stored in a sandboxed artifact store [deploy/docker/server.py:171-172]() and returned as base64 or an `artifact_id`.
- **Wait Conditions**: Supports `screenshot_wait_for` (seconds) and `wait_for_images` (boolean) [deploy/docker/schemas.py:85-86]().

**Sources:** [deploy/docker/server.py:376-441](), [deploy/docker/schemas.py:83-95]()

### POST /execute_js
Executes arbitrary JavaScript on a page.
- **Security Guard**: Disabled by default via `EXECUTE_JS_ENABLED` [deploy/docker/server.py:93-94]().
- **SSRF Protection**: Validates the target URL against blocklists before execution [deploy/docker/tests/test_security_2026_04_b2.py:153-160]().

**Sources:** [deploy/docker/server.py:476-525](), [deploy/docker/schemas.py:97-102]()

---

## Asynchronous Job System

For long-running tasks, the server provides a background job queue managed via `WorkQueue` [deploy/docker/server.py:182-187]().

Title: Asynchronous Job Execution Flow
```mermaid
graph LR
    subgraph "API Layer (job.py)"
        Req["POST /llm/job"]
        Status["GET /llm/job/{id}"]
    end

    subgraph "Queue System (work_queue.py)"
        WQ["WorkQueue.submit"]
        Dispatcher["Background Worker"]
    end

    subgraph "Persistence (api.py)"
        Redis["Redis: task_id hash"]
    end

    subgraph "Notification (webhook.py)"
        WS["WebhookDeliveryService"]
    end

    Req --> WQ
    WQ --> Redis
    WQ --> Dispatcher
    Dispatcher -->|On Complete| Redis
    Dispatcher -->|Notify| WS
    Status --> Redis
```
**Sources:** [deploy/docker/job.py:68-150](), [deploy/docker/api.py:194-239](), [deploy/docker/webhook.py:82-147]()

### POST /llm/job
Submits an LLM extraction task. Returns a `task_id` immediately [deploy/docker/job.py:68-98]().
- **Polling**: Use `GET /llm/job/{task_id}` to check status (`processing`, `completed`, `failed`) [deploy/docker/job.py:101-110]().
- **Webhooks**: If `webhook_config` is provided, the `WebhookDeliveryService` will POST the result to the client's URL with exponential backoff [deploy/docker/webhook.py:126-146]().

**Sources:** [deploy/docker/job.py:68-110](), [deploy/docker/api.py:194-239](), [deploy/docker/webhook.py:82-147]()

---

## System Endpoints

- **GET /health**: Returns server version and status [deploy/docker/server.py:599-601]().
- **GET /metrics**: Exposes Prometheus metrics for scraping [deploy/docker/server.py:230-231]().
- **POST /token**: Mints HS256 JWT tokens for authenticated access [deploy/docker/server.py:304-309](). Requires `CRAWL4AI_API_TOKEN` to be configured [deploy/docker/auth.py:144-147]().

**Sources:** [deploy/docker/server.py:599-601](), [deploy/docker/auth.py:85-98](), [deploy/docker/utils.py:84-87]()

---

# Page: Job Queue and Webhooks

# Job Queue and Webhooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/docker/WEBHOOK_EXAMPLES.md](deploy/docker/WEBHOOK_EXAMPLES.md)
- [deploy/docker/api.py](deploy/docker/api.py)
- [deploy/docker/auth.py](deploy/docker/auth.py)
- [deploy/docker/config.yml](deploy/docker/config.yml)
- [deploy/docker/job.py](deploy/docker/job.py)
- [deploy/docker/schemas.py](deploy/docker/schemas.py)
- [deploy/docker/server.py](deploy/docker/server.py)
- [deploy/docker/tests/test_security_2026_04_b2.py](deploy/docker/tests/test_security_2026_04_b2.py)
- [deploy/docker/utils.py](deploy/docker/utils.py)
- [deploy/docker/webhook.py](deploy/docker/webhook.py)
- [docs/examples/docker_webhook_example.py](docs/examples/docker_webhook_example.py)
- [test_llm_webhook_feature.py](test_llm_webhook_feature.py)
- [test_webhook_implementation.py](test_webhook_implementation.py)
- [tests/WEBHOOK_TEST_README.md](tests/WEBHOOK_TEST_README.md)
- [tests/test_webhook_feature.sh](tests/test_webhook_feature.sh)

</details>



## Purpose and Scope

This document describes the asynchronous job queue and webhook notification system in Crawl4AI's Docker deployment. The system enables fire-and-forget crawling and LLM-powered extraction operations, eliminating the need for client-side polling by pushing results to external endpoints.

The architecture relies on:
- **Redis-backed state management**: Persistent storage for task status and results using `aioredis` [deploy/docker/api.py:104-117]().
- **Work Queue & Resource Governance**: A bounded background queue with per-principal quotas and concurrency limits [deploy/docker/server.py:181-188]().
- **Webhook Delivery Service**: A robust notification system with exponential backoff and SSRF protection [deploy/docker/webhook.py:82-147]().
- **Status Polling Endpoints**: Fallback endpoints for monitoring job progress [deploy/docker/job.py:101-110]().

Sources: [deploy/docker/server.py:181-188](), [deploy/docker/api.py:34-54](), [deploy/docker/webhook.py:82-147]()

## Architecture and Data Flow

### Request to Notification Pipeline

The diagram below maps the journey of an asynchronous request from the API entry point through the internal work queue to final webhook delivery.

**System Flow: Code Entity Mapping**

```mermaid
graph TB
    Client["Client Application"]
    
    subgraph "FastAPI Routing (deploy/docker/job.py)"
        LLMJobRoute["@router.post('/llm/job')<br/>llm_job_enqueue()"]
        CrawlJobRoute["@router.post('/crawl/job')<br/>crawl_job_enqueue()"]
    end
    
    subgraph "Resource Governance (deploy/docker/api.py)"
        EnqueueFn["_enqueue_job()<br/>Validates Quotas & Queue Full"]
        WorkQueue["WorkQueue (from work_queue.py)<br/>Bounded Job Queue"]
    end
    
    subgraph "Execution Logic (deploy/docker/api.py)"
        ProcLLM["process_llm_extraction()<br/>Background Worker"]
        ProcCrawl["handle_crawl_job() -> _runner()"]
    end
    
    subgraph "Persistence (Redis)"
        RedisHash["redis.hset('task:{id}')<br/>Fields: status, result, error"]
    end
    
    subgraph "Notification (deploy/docker/webhook.py)"
        WebhookSvc["WebhookDeliveryService<br/>send_webhook()"]
    end
    
    Client -->|"POST /llm/job"| LLMJobRoute
    LLMJobRoute -->|"call"| EnqueueFn
    EnqueueFn -->|"submit()"| WorkQueue
    WorkQueue -->|"trigger"| ProcLLM
    
    ProcLLM -->|"hset_with_ttl()"| RedisHash
    ProcLLM -->|"notify"| WebhookSvc
    WebhookSvc -->|"HTTP POST"| ClientWebhook["External Webhook URL"]
```

Sources: [deploy/docker/api.py:34-54](), [deploy/docker/api.py:104-117](), [deploy/docker/job.py:68-98](), [deploy/docker/server.py:181-188]()

## Job Queue Management

### Task Persistence and State

Tasks are stored as Redis hashes with an automatic TTL to prevent memory exhaustion [deploy/docker/api.py:104-117](). The `TaskStatus` enum defines the valid states of a job [deploy/docker/utils.py:11-14]().

**Redis Task Model**

| Field | Code Reference | Description |
| :--- | :--- | :--- |
| `status` | `TaskStatus` [deploy/docker/utils.py:11]() | `processing`, `completed`, or `failed`. |
| `created_at` | `datetime.isoformat` [deploy/docker/api.py:215]() | Timestamp for TTL calculation and auditing. |
| `result` | JSON String [deploy/docker/api.py:209]() | Final data (Markdown, JSON extraction, etc). |
| `webhook_config` | `WebhookConfig` [deploy/docker/schemas.py:105]() | Configuration for notification delivery. |

Sources: [deploy/docker/api.py:104-117](), [deploy/docker/utils.py:11-14](), [deploy/docker/schemas.py:105-110]()

### Resource Governance

To prevent Denial of Service (DoS) and resource exhaustion, the job queue implements several limits defined in `config.yml` [deploy/docker/config.yml:38-46]():

- **`maxsize`**: Maximum number of jobs allowed in the queue before returning HTTP 503 [deploy/docker/api.py:49-53]().
- **`per_principal`**: Max concurrent jobs per authenticated user (returns HTTP 429 if exceeded) [deploy/docker/api.py:47-48]().
- **`workers`**: Number of concurrent background worker threads/tasks [deploy/docker/config.yml:45]().

Sources: [deploy/docker/config.yml:38-46](), [deploy/docker/api.py:34-54]()

## Webhook Notification System

### Delivery and Security

The `WebhookDeliveryService` provides reliable delivery with several safety layers:

1.  **Exponential Backoff**: Retries are calculated using `min(initial_delay * (2 ** attempt), max_delay)` [deploy/docker/webhook.py:145]().
2.  **SSRF Protection**: Every redirect hop is re-validated against a blocklist of non-global/internal IP addresses [deploy/docker/webhook.py:155-177]().
3.  **Connection Pinning**: Uses a `_PinnedResolver` to bind the connection to a validated IP, preventing DNS rebinding attacks [deploy/docker/webhook.py:25-45]().
4.  **Header Sanitization**: Rejects unsafe or sensitive headers like `Authorization` or `Cookie` in webhook requests [deploy/docker/webhook.py:54-79]().

**Webhook Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> Init: Task Completes
    Init --> Sanitize: sanitize_webhook_headers()
    Sanitize --> Resolve: resolve_and_pin(URL)
    Resolve --> POST: _deliver()
    POST --> Success: Status 2xx
    POST --> Retry: Status 5xx / Timeout
    POST --> Blocked: SSRF / Status 4xx
    Retry --> Resolve: Wait (Backoff)
    Success --> [*]
    Blocked --> [*]
```

Sources: [deploy/docker/webhook.py:82-147](), [deploy/docker/webhook.py:150-178](), [deploy/docker/webhook.py:54-79]()

### Payload Structure

The `WebhookPayload` model defines the JSON structure sent to the consumer [deploy/docker/schemas.py:122-130]().

```python
class WebhookPayload(BaseModel):
    task_id: str
    task_type: str    # "crawl" or "llm_extraction"
    status: str       # "completed" or "failed"
    timestamp: str
    urls: List[str]
    error: Optional[str]
    data: Optional[Dict] # Included if webhook_data_in_payload is True
```

Sources: [deploy/docker/schemas.py:122-130](), [deploy/docker/api.py:214-222]()

## API Implementation

### Enqueueing Jobs

- **LLM Extraction**: `POST /llm/job` accepts an `LlmJobPayload` and uses `handle_llm_request` to manage state [deploy/docker/job.py:68-98]().
- **Crawl Job**: `POST /crawl/job` accepts a `CrawlJobPayload` and uses `handle_crawl_job` [deploy/docker/job.py:114-138]().

### Polling (Fallback)

If webhooks are not configured, clients can poll `GET /llm/job/{task_id}` or `GET /crawl/job/{task_id}`. These routes call `handle_task_status`, which retrieves the task from Redis and checks if the requester is the owner or an admin [deploy/docker/job.py:101-110](), [deploy/docker/job.py:141-150]().

Sources: [deploy/docker/job.py:41-150](), [deploy/docker/api.py:34-54]()

---

# Page: Docker LLM Configuration

# Docker LLM Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/docker/.llm.env.example](deploy/docker/.llm.env.example)
- [deploy/docker/api.py](deploy/docker/api.py)
- [deploy/docker/auth.py](deploy/docker/auth.py)
- [deploy/docker/config.yml](deploy/docker/config.yml)
- [deploy/docker/job.py](deploy/docker/job.py)
- [deploy/docker/schemas.py](deploy/docker/schemas.py)
- [deploy/docker/server.py](deploy/docker/server.py)
- [deploy/docker/tests/test_security_2026_04_b2.py](deploy/docker/tests/test_security_2026_04_b2.py)
- [deploy/docker/utils.py](deploy/docker/utils.py)
- [deploy/docker/webhook.py](deploy/docker/webhook.py)
- [tests/docker/test_llm_params.py](tests/docker/test_llm_params.py)

</details>



## Purpose and Scope

This document details LLM provider configuration in the Docker deployment of Crawl4AI. It covers API key management, environment variable hierarchy, provider-specific settings, and how configuration flows from environment variables through the system to LLM strategies. For general configuration concepts, see [Configuration System](2.3). For LLM extraction usage, see [LLM-Powered Extraction](5.1). For Docker setup basics, see [Docker Setup](9.1).

**Sources**: [deploy/docker/config.yml:14-17](), [deploy/docker/utils.py:129-140]()

---

## Configuration Sources and Precedence

The Docker deployment supports a hierarchical configuration system where specific overrides take precedence over general defaults.

Title: LLM Configuration Resolution Hierarchy
```mermaid
graph TB
    subgraph "Configuration Precedence (Highest to Lowest)"
        API["API Request Parameters<br/>(provider, temperature, base_url)"]
        ENV["Environment Variables<br/>(LLM_PROVIDER, OPENAI_API_KEY, etc.)"]
        CONFIG["config.yml Defaults<br/>(provider: openai/gpt-4o-mini)"]
    end
    
    subgraph "Resolution Flow"
        Request["Incoming API Request<br/>(MarkdownRequest, LlmJobPayload)"]
        Utils["utils.py Functions<br/>get_llm_api_key()<br/>get_llm_temperature()<br/>get_llm_base_url()"]
        LLMConfigObj["LLMConfig Object<br/>(provider, api_token,<br/>temperature, base_url)"]
        Strategy["LLM Strategies<br/>LLMExtractionStrategy<br/>LLMContentFilter"]
    end
    
    Request --> API
    Request --> ENV
    Request --> CONFIG
    
    API -.->|"1st priority"| Utils
    ENV -.->|"2nd priority"| Utils
    CONFIG -.->|"3rd priority"| Utils
    
    Utils --> LLMConfigObj
    LLMConfigObj --> Strategy
```

**Configuration Resolution Priority**:
1. **API Request Parameters**: Per-request overrides via fields in `MarkdownRequest` [deploy/docker/schemas.py:65-72]() or `LlmJobPayload` [deploy/docker/job.py:49-57](). Note that for security, `base_url` is no longer accepted in raw requests to prevent credential exfiltration [deploy/docker/schemas.py:73-74]().
2. **Environment Variables**: Container environment variables such as `LLM_PROVIDER`, `LLM_API_KEY`, and provider-specific keys [deploy/docker/utils.py:129-140]().
3. **config.yml Defaults**: System-wide defaults loaded via `load_config()` [deploy/docker/utils.py:114-121]().

**Sources**: [deploy/docker/utils.py:114-150](), [deploy/docker/api.py:165-179](), [deploy/docker/schemas.py:65-76]()

---

## Environment Variable System

### API Key Management

The system uses a flexible environment variable naming convention. The `load_config` function handles initial environment overrides for the global state.

Title: API Key Discovery Logic
```mermaid
graph LR
    subgraph "load_config and resolve_llm Logic"
        Input["load_config()"]
        EnvKey{"os.environ.get<br/>('LLM_API_KEY')?"}
        UpdateConfig["Update config['llm']['api_key']"]
        Broker["llm_broker.resolve_llm()"]
        FinalKey["Final API Token"]
    end
    
    Input --> EnvKey
    EnvKey -->|"Yes"| UpdateConfig
    UpdateConfig --> Broker
    Broker --> FinalKey
    
    FinalKey -.->|"litellm uses"| ENV1["OPENAI_API_KEY"]
    FinalKey -.->|"litellm uses"| ENV2["ANTHROPIC_API_KEY"]
    FinalKey -.->|"litellm uses"| ENV3["GEMINI_API_TOKEN"]
    FinalKey -.->|"etc."| ENV4["Other provider keys"]
```

**Key Points**:
- The system supports a direct `LLM_API_KEY` environment variable for quick setup [deploy/docker/utils.py:136-139]().
- Provider-specific keys (e.g., `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`) are managed through the `.llm.env` file or container environment [deploy/docker/.llm.env.example:1-8]().
- The `resolve_llm` function in the LLM broker ensures that API tokens are server-derived rather than request-supplied to prevent exfiltration [deploy/docker/api.py:168-169]().

**Sources**: [deploy/docker/utils.py:136-140](), [deploy/docker/api.py:165-179](), [deploy/docker/.llm.env.example:1-8]()

### Temperature and Base URL Configuration

The system provides hierarchical control over model behavior:

**Temperature Priority**:
1. API request `temperature` parameter (e.g., in `MarkdownRequest` [deploy/docker/schemas.py:72]()).
2. Provider-specific environment variables (e.g., `OPENAI_TEMPERATURE`) [deploy/docker/.llm.env.example:25]().
3. Global environment variable `LLM_TEMPERATURE` [deploy/docker/.llm.env.example:17]().
4. Default server configuration [deploy/docker/api.py:174]().

**Base URL Priority**:
1. Server-side resolution via `resolve_llm` based on the provider [deploy/docker/api.py:168-169]().
2. Global `LLM_BASE_URL` environment variable [deploy/docker/.llm.env.example:21]().
3. Provider-specific overrides (e.g., `OPENAI_BASE_URL`) [deploy/docker/.llm.env.example:31]().

**Sources**: [deploy/docker/api.py:119-126](), [deploy/docker/schemas.py:71-72](), [deploy/docker/.llm.env.example:15-32]()

---

## Provider Configuration

### Provider Format

Providers are specified using the format `provider_name/model_name` (e.g., `openai/gpt-4o-mini`). 

Title: Provider String Resolution
```mermaid
graph LR
    subgraph "llm_broker.resolve_llm"
        Input["provider_name (e.g. 'openai')"]
        Config["config.yml lookup"]
        Env["Environment lookup"]
        Result["Resolved Provider Config<br/>(API Key + Base URL)"]
    end
    
    Input --> Config
    Input --> Env
    Config --> Result
    Env --> Result
```

### Default Provider Override

The default provider is set to `openai/gpt-4o-mini` in `config.yml` [deploy/docker/config.yml:16](). This can be overridden by setting the `LLM_PROVIDER` environment variable, which is processed during `load_config()` [deploy/docker/utils.py:130-133]().

**Sources**: [deploy/docker/config.yml:15-16](), [deploy/docker/utils.py:130-134](), [deploy/docker/.llm.env.example:10-13]()

---

## Configuration Flow Through the System

Title: LLM Configuration Data Flow
```mermaid
graph TB
    subgraph "Environment & Config"
        EnvFile[".llm.env File<br/>OPENAI_API_KEY=sk-..."]
        ConfigYML["config.yml<br/>llm.provider: openai/gpt-4o-mini"]
    end
    
    subgraph "Startup: load_config()"
        LoadConfig["load_config() in utils.py:114"]
        ApplyEnvOverrides["Apply LLM_PROVIDER override<br/>utils.py:130"]
        FinalConfig["Global Config Object"]
    end
    
    subgraph "Request Time: API Endpoints"
        APIRequest["API Request<br/>(e.g., handle_llm_qa)"]
        ResolveLLM["resolve_llm(config, provider)<br/>llm_broker.py"]
        Backoff["perform_completion_with_backoff()<br/>api.py:170"]
    end
    
    EnvFile --> LoadConfig
    ConfigYML --> LoadConfig
    LoadConfig --> ApplyEnvOverrides
    ApplyEnvOverrides --> FinalConfig
    
    FinalConfig --> APIRequest
    APIRequest --> ResolveLLM
    ResolveLLM --> Backoff
    
    Backoff --> Litellm["litellm completion"]
```

**Key Code Entities**:
- `load_config()`: Merges defaults with `config.yml` and environment variables [deploy/docker/utils.py:114-150]().
- `resolve_llm()`: Resolves the provider, API token, and base URL for a request, ensuring security by ignoring request-supplied base URLs [deploy/docker/api.py:168-169]().
- `perform_completion_with_backoff()`: Executes the LLM call with retry logic and the resolved configuration [deploy/docker/api.py:170-179]().
- `handle_llm_qa()`: High-level handler for LLM-based question answering using crawled content [deploy/docker/api.py:119-181]().

**Sources**: [deploy/docker/utils.py:114-150](), [deploy/docker/api.py:119-181]()

---

## .llm.env File Configuration

The `.llm.env` file (see `.llm.env.example` [deploy/docker/.llm.env.example:1-32]()) is the recommended way to manage secrets and global LLM settings in Docker.

### Usage in Docker

Pass the environment file to the container:

```bash
docker run -d \
  -p 11235:11235 \
  --env-file .llm.env \
  unclecode/crawl4ai:latest
```

**Sources**: [deploy/docker/.llm.env.example:1-32]()

---

## Per-Request Configuration Override

### API Request Parameters

Endpoints like `/llm/job` and `/md` allow users to override the provider and temperature.

**Example: /llm/job Payload** [deploy/docker/job.py:49-57]():
```json
{
    "url": "https://example.com",
    "q": "Extract the main price",
    "provider": "anthropic/claude-3-5-sonnet",
    "temperature": 0.5
}
```

### Security Note: Base URL Overrides
To prevent SSRF and credential exfiltration, `base_url` parameters provided in API requests are ignored by the server [deploy/docker/schemas.py:73-74](). All LLM endpoints are derived server-side from the provider name and environment configuration [deploy/docker/api.py:165-167]().

**Sources**: [deploy/docker/api.py:165-169](), [deploy/docker/job.py:49-57](), [deploy/docker/schemas.py:71-74]()

---

## Configuration Reference Tables

### Environment Variables

| Variable | Purpose | Source |
|----------|---------|--------|
| `LLM_PROVIDER` | Sets the default model/provider string | [deploy/docker/utils.py:130]() |
| `LLM_API_KEY` | Global fallback API key | [deploy/docker/utils.py:136]() |
| `LLM_TEMPERATURE` | Global default temperature (0.0-2.0) | [deploy/docker/.llm.env.example:17]() |
| `LLM_BASE_URL` | Global default API base URL | [deploy/docker/.llm.env.example:21]() |
| `{PROVIDER}_API_KEY` | Provider-specific key (e.g. `OPENAI_API_KEY`) | [deploy/docker/.llm.env.example:2]() |
| `{PROVIDER}_TEMPERATURE`| Provider-specific temperature override | [deploy/docker/.llm.env.example:25]() |

### Key Code Entities

| Entity | Role | Location |
|----------|------|----------|
| `load_config` | Merges YAML and environment configuration | [deploy/docker/utils.py:114]() |
| `resolve_llm` | Securely resolves LLM parameters for a request | [deploy/docker/api.py:168]() |
| `perform_completion_with_backoff` | Executes LLM calls with retry logic | [deploy/docker/api.py:170]() |
| `handle_llm_qa` | Processes Q&A requests using LLM and context | [deploy/docker/api.py:119]() |
| `MarkdownRequest` | Schema for markdown generation with LLM options | [deploy/docker/schemas.py:65]() |

**Sources**: [deploy/docker/utils.py:114-150](), [deploy/docker/api.py:119-181](), [deploy/docker/schemas.py:65-76]()

---

# Page: Docker Hooks System

# Docker Hooks System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/docker/api.py](deploy/docker/api.py)
- [deploy/docker/auth.py](deploy/docker/auth.py)
- [deploy/docker/config.yml](deploy/docker/config.yml)
- [deploy/docker/job.py](deploy/docker/job.py)
- [deploy/docker/schemas.py](deploy/docker/schemas.py)
- [deploy/docker/server.py](deploy/docker/server.py)
- [deploy/docker/tests/test_security_2026_04_b2.py](deploy/docker/tests/test_security_2026_04_b2.py)
- [deploy/docker/utils.py](deploy/docker/utils.py)
- [deploy/docker/webhook.py](deploy/docker/webhook.py)
- [docs/examples/docker_hooks_examples.py](docs/examples/docker_hooks_examples.py)
- [tests/docker/test_hooks_client.py](tests/docker/test_hooks_client.py)
- [tests/docker/test_hooks_comprehensive.py](tests/docker/test_hooks_comprehensive.py)

</details>



The Docker Hooks System provides a mechanism for injecting user-defined logic into the crawl lifecycle when running Crawl4AI as a containerized service. In recent versions, this system has shifted from arbitrary code execution to a more secure, declarative model to mitigate Remote Code Execution (RCE) risks while maintaining flexibility for complex crawling tasks.

## Security Model and Configuration

Due to the inherent risks of executing user-provided logic, the hooks system in Docker is subject to strict security controls and is **disabled by default** [deploy/docker/server.py:90-91]().

### Enabling Hooks
To use hooks in a Docker deployment, the operator must explicitly opt-in via environment variables:
```bash
export CRAWL4AI_HOOKS_ENABLED=true
```
This flag is checked during server initialization [deploy/docker/server.py:91](). If `HOOKS_ENABLED` is false, the system will not process declarative hook specifications.

### Transition to Declarative Hooks
Crawl4AI has moved away from accepting raw Python code strings in the standard Docker API to prevent `exec()`-based RCE surfaces [deploy/docker/schemas.py:21-27](). 
- **HookSpec**: Hooks are now defined as a `HookSpec` containing a registered `action` and a dictionary of `params` [deploy/docker/schemas.py:28-29]().
- **Validation**: Available actions are validated by the `hook_registry.py` [deploy/docker/api.py:29](). Unknown actions or invalid parameters trigger a `HookValidationError`, which the API maps to an HTTP 400 response [deploy/docker/api.py:59-60]().
- **Resource Limits**: The number of hooks per request is capped at 10, and execution time is bounded by a configurable timeout (default 30s, max 120s) [deploy/docker/schemas.py:34-43]().

Sources: [deploy/docker/server.py:90-95](), [deploy/docker/schemas.py:21-44](), [deploy/docker/api.py:29](), [deploy/docker/api.py:56-66]()

---

## Architecture and Data Flow

The hooks system bridges the REST API layer with the internal `AsyncWebCrawler` lifecycle.

### Hook Execution Pipeline
The pipeline ensures that declarative specs are transformed into executable functions and safely attached to the crawler strategy.

Title: Docker Declarative Hook Pipeline
```mermaid
graph TD
    A["Client Request (JSON)"] --> B["FastAPI /crawl Endpoint"]
    B --> C["CrawlRequestWithHooks<br/>Schema Validation"]
    C --> D["_attach_declarative_hooks()"]
    D --> E["hook_registry.py<br/>build_declarative_hooks()"]
    E --> F["Action Validation &<br/>Function Mapping"]
    F --> G["CrawlerStrategy.set_hook()"]
    G --> H["AsyncWebCrawler Lifecycle"]
    H --> I["Hook Execution<br/>(Internal Context)"]

    subgraph "api.py"
    D
    end
    subgraph "hook_registry.py"
    E
    F
    end
```
Sources: [deploy/docker/api.py:56-66](), [deploy/docker/schemas.py:58-64](), [deploy/docker/server.py:32-40]()

### Code Entity Mapping
This diagram maps conceptual requirements to specific implementation entities within the Docker API and schema definitions.

Title: Hook System Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        REQ1["'Define Hook Action'"]
        REQ2["'Limit Execution Time'"]
        REQ3["'Validate Input Schema'"]
        REQ4["'Attach to Crawler'"]
    end

    subgraph "Code Entity Space"
        CE1["schemas.HookSpec"]
        CE2["schemas.HookConfig.timeout"]
        CE3["hook_registry.HookValidationError"]
        CE4["api._attach_declarative_hooks()"]
    end

    REQ1 --> CE1
    REQ2 --> CE2
    REQ3 --> CE3
    REQ4 --> CE4
```
Sources: [deploy/docker/schemas.py:21-44](), [deploy/docker/api.py:56-66](), [deploy/docker/api.py:29]()

---

## Hook Implementation and Registration

Hooks are attached to the `AsyncWebCrawler` instance via the `crawler_strategy` before execution begins.

### Attachment Process
The function `_attach_declarative_hooks` in `api.py` handles the registration:
1. It extracts hook specifications from the `hooks_config` dictionary [deploy/docker/api.py:62]().
2. It calls `build_declarative_hooks` to resolve string actions (e.g., "scroll_to_bottom") into internal Python functions [deploy/docker/api.py:63]().
3. It iterates through the resolved hooks and applies them to the crawler strategy using `set_hook(hook_point, fn)` [deploy/docker/api.py:64-65]().

### Common Hook Points
While the system is declarative, it targets the same lifecycle points used in the core library:
- `on_page_context_created`: Used for initial page setup, such as setting viewports or blocking resources [deploy/docker/schemas.py:50]().
- `before_goto`: Used for modifying headers or pre-navigation checks [docs/examples/docker_hooks_examples.py:176-183]().
- `before_retrieve_html`: Used for triggering lazy loading through scrolling or waiting [deploy/docker/schemas.py:51]().

Sources: [deploy/docker/api.py:56-66](), [deploy/docker/schemas.py:47-55](), [docs/examples/docker_hooks_examples.py:167-192]()

---

## Usage and Examples

### Declarative JSON Example
Clients send a list of actions and their associated parameters. This approach ensures the server only executes pre-approved, safe logic.

```json
{
  "urls": ["https://example.com"],
  "hooks": {
    "hooks": [
      {
        "action": "block_resources", 
        "params": {"resource_types": ["image", "font"]}
      },
      {
        "action": "scroll_to_bottom", 
        "params": {"max_steps": 10, "delay_ms": 500}
      }
    ],
    "timeout": 30
  }
}
```
Sources: [deploy/docker/schemas.py:47-55]()

### Legacy String-Based Hooks (Internal/Dev)
For development environments where `CRAWL4AI_HOOKS_ENABLED` is set to `true`, the system may still support string-based Python hooks for advanced users. In this mode, the client provides a dictionary of Python code strings which the server compiles and executes in a restricted namespace [docs/examples/docker_hooks_examples.py:155-163]().

### Hook Result Tracking
The API response includes a `hooks` field summarizing the execution:
- `status`: Indicates if hooks were successfully attached [deploy/docker/api.py:66]().
- `attached`: A list of hook points that were successfully registered [deploy/docker/api.py:66]().
- `execution_log`: (In dev modes) A log of successes, failures, and execution times for each hook point [tests/docker/test_hooks_client.py:108-112]().

Sources: [deploy/docker/api.py:66](), [tests/docker/test_hooks_client.py:88-117]()

---

# Page: Model Context Protocol

# Model Context Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.context/PR-TODOLIST.md](.context/PR-TODOLIST.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [deploy/docker/mcp_bridge.py](deploy/docker/mcp_bridge.py)
- [docs/md_v2/assets/page_actions.css](docs/md_v2/assets/page_actions.css)
- [docs/md_v2/assets/page_actions.js](docs/md_v2/assets/page_actions.js)
- [docs/md_v2/branding/index.md](docs/md_v2/branding/index.md)
- [docs/md_v2/core/self-hosting.md](docs/md_v2/core/self-hosting.md)
- [mkdocs.yml](mkdocs.yml)
- [tests/async/test_http_file_download.py](tests/async/test_http_file_download.py)
- [tests/test_issue_1594_mcp_sse.py](tests/test_issue_1594_mcp_sse.py)
- [tests/test_issue_1850_mcp_sse.py](tests/test_issue_1850_mcp_sse.py)

</details>



The Model Context Protocol (MCP) integration provides a standardized interface for AI assistants to access Crawl4AI's web crawling capabilities. This enables LLM-powered applications like Claude Desktop to directly invoke crawling tools without requiring manual API calls.

**Scope**: This page documents the MCP server implementation in Crawl4AI's Docker deployment, including endpoint architecture, tool registration, and AI assistant compatibility.

---

## What is MCP?

Model Context Protocol is an open protocol specification that standardizes how applications expose tools, resources, and context to Large Language Models. Crawl4AI implements MCP to allow AI assistants to perform web scraping, screenshot capture, and content extraction operations through natural language commands.

Key features include:
- **Standardized Tool Discovery**: AI assistants can query available tools and their schemas. [deploy/docker/mcp_bridge.py:134-143]()
- **Unified Interface**: Consistent request/call format across different tool providers. [deploy/docker/mcp_bridge.py:146-158]()
- **Multi-Transport Support**: SSE (Server-Sent Events) and WebSocket transports. [deploy/docker/mcp_bridge.py:180-216]()

**Sources**: [deploy/docker/mcp_bridge.py:1-17](), [deploy/docker/mcp_bridge.py:134-143]()

---

## MCP Server Architecture

The MCP implementation bridges the gap between the "Natural Language Space" (LLM tools) and the "Code Entity Space" (FastAPI endpoints and Crawler logic).

### System Entity Mapping

Title: MCP Bridge Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Space (MCP Tools)"
        T_MD["Tool: 'md'"]
        T_CRAWL["Tool: 'crawl'"]
        T_QA["Tool: 'handle_llm_qa'"]
        T_SS["Tool: 'screenshot'"]
    end

    subgraph "Code Entity Space (FastAPI & Bridge)"
        MB["mcp_bridge.py"]
        AM["attach_mcp()"]
        MT["@mcp_tool decorator"]
        
        subgraph "Endpoints (api.py & server.py)"
            E_MD["handle_markdown_request()"]
            E_CRAWL["handle_crawl_request()"]
            E_QA["handle_llm_qa()"]
            E_SS["ScreenshotRequest"]
        end
    end

    subgraph "Core Execution (crawl4ai)"
        AWC["AsyncWebCrawler"]
        CRC["CrawlerRunConfig"]
        BC["BrowserConfig"]
    end

    T_MD -.->|Invokes| E_MD
    T_CRAWL -.->|Invokes| E_CRAWL
    T_QA -.->|Invokes| E_QA
    T_SS -.->|Invokes| E_SS

    MT -->|Marks| E_MD
    MT -->|Marks| E_CRAWL
    MT -->|Marks| E_QA

    AM -->|Registers| MB
    E_MD --> AWC
    E_CRAWL --> AWC
    E_QA --> AWC
    E_CRAWL --> CRC
    E_MD --> BC
```
**Sources**: [deploy/docker/mcp_bridge.py:32-36](), [deploy/docker/mcp_bridge.py:85-116](), [deploy/docker/mcp_bridge.py:55-82]()

---

## Transport Endpoints

Crawl4AI supports two primary transports for MCP, implemented in `mcp_bridge.py`.

### SSE (Server-Sent Events)
The SSE transport is the recommended method for Claude Desktop. It uses a specialized class `_MCPSseApp` to handle the ASGI scope and bypass Starlette's default route wrapping which previously caused `AssertionError` crashes. [tests/test_issue_1850_mcp_sse.py:116-118](), [tests/test_issue_1594_mcp_sse.py:4-10]()

- **Endpoint**: `/mcp/sse`
- **Implementation**: Uses `mcp.server.sse.SseServerTransport`. [deploy/docker/mcp_bridge.py:13]()
- **Routing**: Mounted via `starlette.routing.Route` to ensure raw ASGI access. [tests/test_issue_1594_mcp_sse.py:38-45]()

### WebSocket
The WebSocket transport provides bidirectional communication for real-time tool invocation.

- **Endpoint**: `/mcp/ws`
- **Logic**: Handled via `app.websocket_route` using `anyio` memory object streams for message passing. [deploy/docker/mcp_bridge.py:180-216]()

**Sources**: [deploy/docker/mcp_bridge.py:180-216](), [tests/test_issue_1850_mcp_sse.py:142-155](), [tests/test_issue_1594_mcp_sse.py:53-60]()

---

## Tool Registration System

Tools are registered using decorators that attach metadata to FastAPI endpoints. The `attach_mcp` function then inspects these routes to build the tool registry.

### Data Flow: Registration to Invocation

Title: MCP Tool Data Flow
```mermaid
sequenceDiagram
    participant LLM as AI Assistant (Claude)
    participant Bridge as mcp_bridge.py
    participant Proxy as _make_http_proxy
    participant Endpoint as api.py / server.py
    participant Crawler as AsyncWebCrawler

    Note over Bridge: Initialization via attach_mcp()
    Bridge->>Bridge: Scan app.routes for @mcp_tool
    Bridge->>Bridge: Extract JSON Schema from Pydantic Models

    LLM->>Bridge: tools/call (name="md", arguments={url: "..."})
    Bridge->>Proxy: proxy(**arguments)
    Proxy->>Endpoint: HTTP Request (via httpx.AsyncClient)
    Endpoint->>Crawler: arun(url, config)
    Crawler-->>Endpoint: CrawlResult
    Endpoint-->>Proxy: JSON/Text Response
    Proxy-->>Bridge: Result Dict
    Bridge-->>LLM: TextContent (JSON string)
```

### Key Components
- `mcp_tool(name)`: Decorator that marks a function with `__mcp_kind__ = "tool"`. [deploy/docker/mcp_bridge.py:32-36]()
- `_service_auth_headers()`: Mints a short-lived service token to bypass the `AuthGateMiddleware` during internal loopback calls. [deploy/docker/mcp_bridge.py:39-52]()
- `_make_http_proxy()`: Creates an async proxy that translates MCP tool calls into internal HTTP requests using `httpx.AsyncClient`. It handles path parameter replacement for routes like `/items/{id}`. [deploy/docker/mcp_bridge.py:55-82]()
- `attach_mcp()`: Iterates over `app.routes`, identifies decorated functions, and initializes the `mcp.server.lowlevel.server.Server`. [deploy/docker/mcp_bridge.py:85-116]()
- `_schema()`: Utility to generate JSON Schema from Pydantic models for LLM tool definitions. [deploy/docker/mcp_bridge.py:123-124]()

**Sources**: [deploy/docker/mcp_bridge.py:32-116](), [deploy/docker/mcp_bridge.py:146-158]()

---

## Available MCP Tools

The Docker deployment exposes several core functions as MCP tools. These are typically mapped from `api.py` and `server.py` handlers.

| Tool Name | Source Function | Purpose |
|-----------|-----------------|---------|
| `md` | `handle_markdown_request` | Generate markdown from a URL with optional filtering. |
| `crawl` | `handle_crawl_request` | Execute a crawl with full configuration support. |
| `handle_llm_qa`| `handle_llm_qa` | Crawl a page and answer a question using LLM context. |
| `screenshot`| `ScreenshotRequest` | Capture a visual snapshot of a webpage. |
| `pdf` | `PDFRequest` | Generate a PDF document from a webpage. |

**Sources**: [deploy/docker/mcp_bridge.py:103-116](), [deploy/docker/mcp_bridge.py:134-143]()

---

## Client Integration

### Claude Desktop Configuration
To connect Claude Desktop to a running Crawl4AI Docker instance, update the `claude_desktop_config.json` to point to the SSE endpoint:

```json
{
  "mcpServers": {
    "crawl4ai": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-http", "http://localhost:11235/mcp/sse"]
    }
  }
}
```

### Technical Considerations
- **Internal Proxying**: The MCP bridge uses `httpx` to call the local FastAPI endpoints. It includes an Authorization header with a service token. [deploy/docker/mcp_bridge.py:55-74](), [deploy/docker/mcp_bridge.py:39-52]()
- **Error Handling**: Exceptions in the underlying crawler (HTTPStatusError, TimeoutException) are caught by the proxy and returned as MCP "text/error" payloads. [deploy/docker/mcp_bridge.py:77-81](), [deploy/docker/mcp_bridge.py:155-157]()
- **Timeout Management**: The `attach_mcp` function allows configuring a global `timeout` for all tool calls made via the proxy. [deploy/docker/mcp_bridge.py:91](), [deploy/docker/mcp_bridge.py:55]()

**Sources**: [deploy/docker/mcp_bridge.py:39-82](), [deploy/docker/mcp_bridge.py:146-158](), [tests/test_issue_1850_mcp_sse.py:1-10]()

---

# Page: Authentication and Security

# Authentication and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY-CREDITS.md](SECURITY-CREDITS.md)
- [SECURITY.md](SECURITY.md)
- [deploy/docker/api.py](deploy/docker/api.py)
- [deploy/docker/auth.py](deploy/docker/auth.py)
- [deploy/docker/config.yml](deploy/docker/config.yml)
- [deploy/docker/job.py](deploy/docker/job.py)
- [deploy/docker/schemas.py](deploy/docker/schemas.py)
- [deploy/docker/server.py](deploy/docker/server.py)
- [deploy/docker/tests/test_security_2026_04_b2.py](deploy/docker/tests/test_security_2026_04_b2.py)
- [deploy/docker/tests/test_security_fixes.py](deploy/docker/tests/test_security_fixes.py)
- [deploy/docker/tests/test_security_ssrf_crawl.py](deploy/docker/tests/test_security_ssrf_crawl.py)
- [deploy/docker/utils.py](deploy/docker/utils.py)
- [deploy/docker/webhook.py](deploy/docker/webhook.py)
- [docs/RELEASE_NOTES_v0.8.0.md](docs/RELEASE_NOTES_v0.8.0.md)
- [docs/migration/v0.8.0-upgrade-guide.md](docs/migration/v0.8.0-upgrade-guide.md)
- [docs/security/GHSA-DRAFT-RCE-LFI.md](docs/security/GHSA-DRAFT-RCE-LFI.md)
- [tests/test_eval_security_adversarial.py](tests/test_eval_security_adversarial.py)

</details>



## Purpose and Scope

This document covers the authentication and security mechanisms built into the Crawl4AI Docker deployment. It explains how JWT-based authentication works, how to configure security features, and best practices for production deployments. It also details the security model for the Docker Hooks system and hardening measures against RCE, SSRF, and LFI vulnerabilities.

For information about the general Docker deployment setup, see [Docker Deployment](). For specifics on the hooks system implementation, see [Docker Hooks System]().

---

## Overview

The Docker API provides optional JWT authentication, rate limiting, egress hardening, and security headers. Security features are **enabled by default** in recent versions for production readiness, though authentication requires explicit configuration of a `CRAWL4AI_API_TOKEN` [deploy/docker/server.py:104-110]().

### Security Architecture

```mermaid
graph TB
    Client["Client Request"]
    AuthGate["AuthGateMiddleware"]
    RateLimit["slowapi Limiter"]
    Egress["egress_broker (SSRF Guard)"]
    SecurityHeaders["Security Headers Middleware"]
    Endpoint["FastAPI Endpoint Handler"]
    
    Client --> AuthGate
    AuthGate --> RateLimit
    RateLimit --> Egress
    Egress --> SecurityHeaders
    SecurityHeaders --> Endpoint
    
    AuthGate -.->|"401 Unauthorized"| Client
    RateLimit -.->|"429 Too Many Requests"| Client
    Egress -.->|"403 Forbidden"| Client
```

**Security Pipeline Flow**

Sources: [deploy/docker/server.py:18-18](), [deploy/docker/auth_gate.py:1-50](), [deploy/docker/server.py:134-136]()

---

## JWT Authentication System

### Token-Based Authentication

The Docker API uses JWT (JSON Web Tokens) for stateless authentication. When enabled, clients must obtain a token by providing a valid `api_token` (static secret) to the `/token` endpoint [deploy/docker/auth.py:11-13]().

```mermaid
sequenceDiagram
    participant Client
    participant TokenEndpoint as "/token Endpoint"
    participant AuthLogic as "auth.py"
    participant ProtectedEndpoint as "/crawl Endpoint"
    participant AuthGate as "AuthGateMiddleware"
    
    Client->>TokenEndpoint: POST /token {email, api_token}
    TokenEndpoint->>AuthLogic: constant_time_eq(api_token, _api_token)
    
    alt Valid Secret
        AuthLogic-->>TokenEndpoint: Valid
        TokenEndpoint->>AuthLogic: create_access_token(email, scope)
        AuthLogic-->>TokenEndpoint: Signed JWT
        TokenEndpoint-->>Client: {access_token}
    else Invalid Secret
        AuthLogic-->>TokenEndpoint: Invalid
        TokenEndpoint-->>Client: 401 Unauthorized
    end
    
    Client->>ProtectedEndpoint: POST /crawl<br/>Authorization: Bearer <token>
    ProtectedEndpoint->>AuthGate: decode_token(token)
    
    alt Valid Token
        AuthGate-->>ProtectedEndpoint: Set request.state.principal
        ProtectedEndpoint-->>Client: 200 OK
    else Invalid/Expired
        AuthGate-->>Client: 401 Unauthorized
    end
```

**JWT Authentication Flow**

Sources: [deploy/docker/auth.py:1-110](), [deploy/docker/server.py:14-18](), [deploy/docker/auth_gate.py:1-30]()

### Implementation Details

| Component | Entity / Logic | Location |
|-----------|---------------|----------|
| Signing Algorithm | HS256 (HMAC-SHA256) | [deploy/docker/auth.py:33]() |
| Secret Key | `SECRET_KEY` env var (Required for JWT) | [deploy/docker/auth.py:42-76]() |
| Token Expiry | 60 minutes | [deploy/docker/auth.py:32]() |
| Timing Attack Guard | `constant_time_eq` (hmac.compare_digest) | [deploy/docker/auth.py:111-113]() |
| Auth Enforcement | `AuthGateMiddleware` (Outer ASGI layer) | [deploy/docker/auth_gate.py:9-10]() |

### Token Security

The `resolve_secret_key` function enforces strict security requirements for production. If a secret key is too short (under 32 characters) or uses a known weak value (e.g., "password"), the server will fail to start [deploy/docker/auth.py:53-62]().

Sources: [deploy/docker/auth.py:42-76]()

---

## Security Configuration

### config.yml Security Section

The application loads security settings from `config.yml`, which can be overridden by environment variables [deploy/docker/utils.py:114-150]().

```yaml
security:
  enabled: true                 # Master security toggle
  jwt_enabled: false            # Enable JWT authentication
  api_token: ""                 # Static secret for /token endpoint
  https_redirect: false         # Redirect HTTP to HTTPS
  trusted_hosts: ["*"]          # Allowed Host headers
  headers:                      # Security headers to add
    x_content_type_options: "nosniff"
    x_frame_options: "DENY"
    content_security_policy: "default-src 'self'"
    strict_transport_security: "max-age=63072000; includeSubDomains"
```

Sources: [deploy/docker/config.yml:55-72]()

---

## Egress Hardening and SSRF Protection

Crawl4AI implements a "Pinning Proxy" and an `egress_broker` to prevent Server-Side Request Forgery (SSRF) and DNS rebinding attacks.

### Egress Protection Mechanisms

1.  **URL Validation**: Every URL is checked for allowed schemes (`http`, `https`). Schemes like `file://` or `data://` are blocked to prevent local file inclusion (LFI) [deploy/docker/tests/test_security_fixes.py:31-60]().
2.  **DNS Pinning**: The `egress_broker` resolves hostnames to IPs and pins the connection to that specific IP. This prevents attackers from using a malicious DNS server to redirect a request to an internal IP after the initial validation [deploy/docker/webhook.py:25-45]().
3.  **Destination Validation**: The `validate_url_destination` function checks if the resolved IP is a global, public address. Requests to private, loopback, or link-local addresses are blocked [deploy/docker/api.py:133-133]().
4.  **Credential Protection**: The `/md` and `/llm` endpoints no longer accept a user-supplied `base_url` for LLM providers, as this was a vector for API key exfiltration [deploy/docker/schemas.py:73-75]().

Sources: [deploy/docker/server.py:122-136](), [deploy/docker/webhook.py:149-160](), [SECURITY-CREDITS.md:14-15]()

---

## Hooks Security Model

The Hooks system allows users to inject logic into the crawling lifecycle. Due to the high risk of Remote Code Execution (RCE), the system has transitioned to a **declarative model**.

### Declarative Hooks

Arbitrary Python code strings are no longer accepted in the API. Instead, users provide `HookSpec` objects consisting of an `action` and `params` [deploy/docker/schemas.py:21-30]().

1.  **Opt-in Required**: Hooks are disabled by default. Set `CRAWL4AI_HOOKS_ENABLED=true` to enable them [deploy/docker/server.py:91]().
2.  **Action Registry**: Only actions defined in the server-side `hook_registry.py` can be executed. These include safe operations like `block_resources` or `scroll_to_bottom` [deploy/docker/tests/test_security_fixes.py:92-101]().
3.  **No Eval/Exec**: The system no longer uses `exec()` or `eval()` on user-provided strings, eliminating the AST-escape surface [deploy/docker/tests/test_security_fixes.py:84-90]().

```mermaid
graph TD
    UserRequest["CrawlRequestWithHooks"]
    Validator["Schema Validator"]
    Registry["hook_registry.py"]
    ActionExec["Pre-defined Python Function"]
    
    UserRequest --> Validator
    Validator -->|"Valid Action & Params"| Registry
    Registry --> ActionExec
    ActionExec -->|"Playwright Callback"| Crawler
```

**Declarative Hook Safety**

Sources: [deploy/docker/schemas.py:21-45](), [deploy/docker/api.py:56-66](), [deploy/docker/tests/test_security_fixes.py:84-101]()

---

## Resource Governance (DoS Protection)

The system includes hard limits to prevent resource exhaustion and Denial of Service (DoS) attacks.

| Limit | Config Key | Description |
|-------|------------|-------------|
| Request Body | `limits.max_body_bytes` | Caps request size (default 10 MiB) [deploy/docker/config.yml:39](). |
| Global Pages | `max_pages` | Global semaphore capping total concurrent browser pages [deploy/docker/server.py:86-87](). |
| Job Queue | `limits.queue.maxsize` | Caps number of pending background jobs [deploy/docker/config.yml:44](). |
| Per-User Quota | `limits.queue.per_principal` | Concurrent job limit per authenticated user [deploy/docker/config.yml:46](). |

Sources: [deploy/docker/config.yml:36-47](), [deploy/docker/server.py:153-156](), [deploy/docker/api.py:34-53]()

---

## Production Best Practices

1.  **Mandatory Auth**: Always set `CRAWL4AI_API_TOKEN` and `SECRET_KEY`. The server warns loudly if endpoints are unauthenticated [deploy/docker/server.py:104-110]().
2.  **Renderer Sandbox**: By default, the container runs with `--no-sandbox`. For higher security, configure the host to support unprivileged user namespaces and set `CRAWL4AI_CHROMIUM_SANDBOX=true` [deploy/docker/server.py:96-101]().
3.  **Redis TTL**: Ensure `task_ttl_seconds` is set (default 3600) to prevent Redis memory growth from job results [deploy/docker/config.yml:24-29]().
4.  **Logging Safety**: The `CRLFSafeFilter` is applied to all logs to prevent log injection/forging attacks [deploy/docker/utils.py:152-171]().

Sources: [deploy/docker/server.py:96-120](), [deploy/docker/utils.py:173-182](), [SECURITY.md:52-83]()

---

# Page: Monitoring and Performance

# Monitoring and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/components/crawler_monitor.py](crawl4ai/components/crawler_monitor.py)
- [deploy/docker/crawler_pool.py](deploy/docker/crawler_pool.py)
- [deploy/docker/monitor.py](deploy/docker/monitor.py)
- [deploy/docker/monitor_routes.py](deploy/docker/monitor_routes.py)
- [deploy/docker/static/monitor/index.html](deploy/docker/static/monitor/index.html)
- [deploy/docker/static/playground/index.html](deploy/docker/static/playground/index.html)
- [deploy/docker/test-websocket.py](deploy/docker/test-websocket.py)
- [deploy/docker/tests/test_security_2026_04.py](deploy/docker/tests/test_security_2026_04.py)
- [docs/examples/crawler_monitor_example.py](docs/examples/crawler_monitor_example.py)
- [tests/docker/test_server_requests.py](tests/docker/test_server_requests.py)
- [tests/memory/test_crawler_monitor.py](tests/memory/test_crawler_monitor.py)
- [tests/memory/test_dispatcher_stress.py](tests/memory/test_dispatcher_stress.py)

</details>



This page documents Crawl4AI's monitoring and performance optimization systems. It covers real-time task tracking, memory-adaptive concurrency control, browser pool optimization, and operational metrics.

For details on dashboard endpoints and WebSocket streaming, see [Monitoring Dashboard](#10.1). For browser lifecycle tuning, see [Browser Pool Optimization](#10.2). For general scaling patterns, see [Performance Best Practices](#10.3).

---

## Monitoring Architecture Overview

Crawl4AI provides multi-layered monitoring capabilities across both the Python SDK and Docker API deployments. The system tracks request lifecycles, memory pressure, and browser pool health.

**Diagram: Monitoring and Performance Entity Map**

```mermaid
graph TB
    subgraph "Process Monitoring"
        MonitorStats["MonitorStats<br/>(deploy/docker/monitor.py)"]
        TerminalUI["TerminalUI<br/>(crawl4ai/components/crawler_monitor.py)"]
    end
    
    subgraph "Resource Management"
        CrawlerPool["crawler_pool.py<br/>(deploy/docker/crawler_pool.py)"]
        Janitor["janitor()<br/>(deploy/docker/crawler_pool.py)"]
        MemAdaptive["MemoryAdaptiveDispatcher<br/>(crawl4ai/async_dispatcher.py)"]
    end
    
    subgraph "Data Sources"
        Psutil["psutil.Process().memory_info()"]
        Redis["aioredis.Redis"]
        PoolSnap["get_pool_snapshot()"]
    end

    MonitorStats -->|"persists to"| Redis
    MonitorStats -->|"queries"| Psutil
    MonitorStats -->|"calls"| PoolSnap
    PoolSnap -->|"reads"| CrawlerPool
    TerminalUI -->|"renders"| Psutil
    Janitor -->|"checks"| Psutil
    Janitor -->|"manages"| CrawlerPool
    MemAdaptive -->|"monitors"| Psutil
```

**Sources:** [deploy/docker/monitor.py:16-40](), [crawl4ai/components/crawler_monitor.py:17-42](), [deploy/docker/crawler_pool.py:159-171](), [deploy/docker/crawler_pool.py:26-43]()

---

## Real-Time Task Monitoring

The `CrawlerMonitor` and its associated `TerminalUI` provide live visibility into crawling operations. In Docker environments, this is extended via `MonitorStats` which tracks every request from start to finish and exposes data via a WebSocket and REST API.

### SDK Monitoring (Terminal UI)
The `TerminalUI` uses the `rich` library to render a dashboard in the console, showing URL progress, memory status (`NORMAL`, `PRESSURE`, `CRITICAL`), and pipeline statistics [crawl4ai/components/crawler_monitor.py:148-173](). It calculates `memory_percent` using `psutil` to provide real-time resource feedback [crawl4ai/components/crawler_monitor.py:161-162]().

### Docker API Monitoring
The `MonitorStats` class maintains:
- **`active_requests`**: A dictionary mapping `request_id` to current info like `start_time` and `mem_start` [deploy/docker/monitor.py:41-51]().
- **`completed_requests`**: A `deque` of the last 100 finished tasks including `elapsed` time and `mem_delta` [deploy/docker/monitor.py:91-101]().
- **`timeline_data`**: 5-minute windows of memory, request counts, and browser counts [deploy/docker/monitor.py:36-39]().

For details, see [Monitoring Dashboard](#10.1).

**Sources:** [crawl4ai/components/crawler_monitor.py:153-158](), [deploy/docker/monitor.py:41-113](), [deploy/docker/monitor_routes.py:15-148]()

---

## Browser Pool Optimization

Crawl4AI utilizes a tiered browser management strategy to balance performance (ready-to-use browsers) with resource conservation.

**Diagram: Browser Pool Tiered Logic**

```mermaid
graph TD
    Request["get_crawler(BrowserConfig)"]
    Perm["PERMANENT Pool<br/>(Default Config)"]
    Hot["HOT_POOL<br/>(Frequent Configs)"]
    Cold["COLD_POOL<br/>(Rare Configs)"]
    Create["New AsyncWebCrawler"]

    Request -->|"Match default?"| Perm
    Request -->|"Match signature?"| Hot
    Request -->|"Match signature?"| Cold
    Cold -->|"Usage >= 3?"| Promote["Promote to HOT_POOL"]
    Request -->|"No Match"| Create
    
    subgraph "Cleanup"
        JanitorTask["janitor()"]
        JanitorTask -->|"If Idle > TTL"| CloseCold["Close COLD_POOL"]
        JanitorTask -->|"If Mem > 80%"| Aggressive["Shorten TTLs"]
    end
```

### Tiered Management
- **`PERMANENT`**: Always-ready browser for the default configuration [deploy/docker/crawler_pool.py:13]().
- **`HOT_POOL`**: Browsers with specific configurations used frequently [deploy/docker/crawler_pool.py:14]().
- **`COLD_POOL`**: Recently used configurations. If a configuration is used 3+ times, it is promoted to the `HOT_POOL` [deploy/docker/crawler_pool.py:89-91]().

### The Janitor Service
The `janitor()` function performs adaptive cleanup based on memory pressure. If memory exceeds 80%, it reduces the `interval` to 10s and `cold_ttl` to 30s [deploy/docker/crawler_pool.py:165-170](). It uses `active_requests` to ensure it never closes a browser currently serving a request [deploy/docker/crawler_pool.py:180-181]().

For details, see [Browser Pool Optimization](#10.2).

**Sources:** [deploy/docker/crawler_pool.py:55-119](), [deploy/docker/crawler_pool.py:159-185]()

---

## Performance Best Practices

Optimizing Crawl4AI involves tuning concurrency, memory thresholds, and resource filtering.

### Resource Filtering
Significant performance gains can be achieved by preventing the browser from loading unnecessary assets via `BrowserConfig`. By blocking images, CSS, and media, you reduce CPU overhead and memory usage per page.

### Memory Adaptive Dispatching
The system monitors `get_container_memory_percent()` and will refuse to create new browser instances if the `MEM_LIMIT` (default 95%) is reached [deploy/docker/crawler_pool.py:106-109](). In the SDK, the `MemoryAdaptiveDispatcher` dynamically adjusts concurrency based on available RAM to prevent OOM (Out of Memory) crashes.

### Concurrency Control
In the Docker environment, users should manage `active_requests` by ensuring `release_crawler()` is called in a `finally` block. This allows the `janitor` to safely identify and close truly idle browsers [deploy/docker/crawler_pool.py:121-131]().

For details, see [Performance Best Practices](#10.3).

**Sources:** [deploy/docker/crawler_pool.py:107-109](), [deploy/docker/crawler_pool.py:180-181](), [deploy/docker/crawler_pool.py:121-131]()

---

## Summary

- **Monitoring**: Real-time stats are tracked via `MonitorStats` and exposed via `/monitor` endpoints and WebSockets [deploy/docker/monitor_routes.py:12-148]().
- **Pool Management**: A 3-tier system (`PERMANENT`, `HOT`, `COLD`) optimizes browser reuse while a `janitor` manages memory [deploy/docker/crawler_pool.py:12-18]().
- **Adaptive Performance**: The system reacts to memory pressure by shortening TTLs or refusing new browser allocations [deploy/docker/crawler_pool.py:164-171]().

---

# Page: Monitoring Dashboard

# Monitoring Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/components/crawler_monitor.py](crawl4ai/components/crawler_monitor.py)
- [deploy/docker/crawler_pool.py](deploy/docker/crawler_pool.py)
- [deploy/docker/monitor.py](deploy/docker/monitor.py)
- [deploy/docker/monitor_routes.py](deploy/docker/monitor_routes.py)
- [deploy/docker/static/monitor/index.html](deploy/docker/static/monitor/index.html)
- [deploy/docker/static/playground/index.html](deploy/docker/static/playground/index.html)
- [deploy/docker/test-websocket.py](deploy/docker/test-websocket.py)
- [deploy/docker/tests/test_security_2026_04.py](deploy/docker/tests/test_security_2026_04.py)
- [docs/examples/crawler_monitor_example.py](docs/examples/crawler_monitor_example.py)
- [tests/docker/test_server_requests.py](tests/docker/test_server_requests.py)
- [tests/memory/test_crawler_monitor.py](tests/memory/test_crawler_monitor.py)
- [tests/memory/test_dispatcher_stress.py](tests/memory/test_dispatcher_stress.py)

</details>



This document describes the real-time monitoring and metrics system built into the Crawl4AI Docker deployment and its local components. The system provides operational visibility into crawl operations, browser pool status, memory usage, and system health through a web dashboard, programmatic API endpoints, and a Terminal UI.

## Overview

The monitoring system operates as an integrated component of the FastAPI server in Docker environments, and as a specialized `CrawlerMonitor` component for local Python execution. It collects metrics about active crawl requests, browser pool utilization, and system performance.

**Key Capabilities:**
- **Real-time Dashboard**: Visual display of active requests, system health, and browser pool distribution [deploy/docker/static/monitor/index.html:120-180]().
- **RESTful API**: Endpoints for metrics retrieval, historical timelines, and manual cleanup actions [deploy/docker/monitor_routes.py:15-150]().
- **WebSocket Streaming**: Live updates for memory, requests, and browser counts [deploy/docker/monitor.py:141-165]().
- **Browser Pool Monitoring**: Detailed tracking of Permanent, Hot, and Cold browser tiers [deploy/docker/crawler_pool.py:26-43]().
- **Terminal UI**: A `rich`-based terminal interface for local monitoring of `AsyncWebCrawler` tasks [crawl4ai/components/crawler_monitor.py:17-42]().
- **Persistence**: Aggregated endpoint statistics are persisted in Redis with a 24h TTL [deploy/docker/monitor.py:167-175]().

Sources: [deploy/docker/monitor.py:16-39](), [deploy/docker/monitor_routes.py:12-150](), [crawl4ai/components/crawler_monitor.py:17-42]()

---

## Architecture

### System Components and Code Entities

The monitoring architecture bridges the gap between raw system metrics and user-facing dashboards.

Title: Monitoring System Architecture
```mermaid
graph TB
    subgraph "FastAPI Server [deploy/docker/server.py]"
        Server["FastAPI App"]
        MonitorRouter["monitor_routes.py<br/>APIRouter"]
    end
    
    subgraph "Metrics Engine [deploy/docker/monitor.py]"
        MonitorStats["class MonitorStats<br/>Metrics Aggregator"]
        Redis["aioredis.Redis<br/>Persistence"]
    end
    
    subgraph "Data Sources"
        CrawlerPool["crawler_pool.py<br/>get_pool_snapshot()"]
        ProcessInfo["psutil.Process<br/>Memory/CPU Info"]
        ContainerInfo["utils.py<br/>get_container_memory_percent()"]
    end
    
    subgraph "Interfaces"
        WebUI["index.html<br/>Web Dashboard"]
        WS["WebSocket<br/>/monitor/ws"]
        TermUI["TerminalUI<br/>Rich Terminal Interface"]
    end
    
    MonitorRouter --> MonitorStats
    MonitorStats --> Redis
    MonitorStats -.-> CrawlerPool
    MonitorStats -.-> ProcessInfo
    MonitorStats -.-> ContainerInfo
    
    WebUI --> MonitorRouter
    WS --> MonitorStats
    TermUI -.-> MonitorStats
```

Sources: [deploy/docker/monitor.py:16-21](), [deploy/docker/monitor_routes.py:12](), [deploy/docker/crawler_pool.py:26](), [crawl4ai/components/crawler_monitor.py:17-42]()

### Request Lifecycle Data Flow

Every request is tracked from initiation to completion to provide granular performance data.

Title: Request Tracking Data Flow
```mermaid
graph LR
    subgraph "Request Handling [deploy/docker/monitor.py]"
        TrackStart["track_request_start()"]
        TrackEnd["track_request_end()"]
    end
    
    subgraph "State Management [deploy/docker/monitor.py]"
        Active["self.active_requests<br/>(In-memory Dict)"]
        Completed["self.completed_requests<br/>(deque maxlen=100)"]
        EndpointStats["self.endpoint_stats<br/>(Redis Persisted)"]
        PersistQueue["self._persist_queue<br/>(asyncio.Queue)"]
    end
    
    TrackStart --> Active
    TrackStart --> PersistQueue
    Active -- "On Completion" --> TrackEnd
    TrackEnd --> Completed
    TrackEnd --> EndpointStats
```

Sources: [deploy/docker/monitor.py:41-113](), [deploy/docker/monitor.py:24-33]()

---

## Monitor Service (`MonitorStats`)

The `MonitorStats` class is the central hub for all metrics in the Docker environment. It maintains in-memory queues for speed and persists aggregated data to Redis.

### Key Methods and Logic
- **`track_request_start`**: Captures `request_id`, `endpoint`, and `mem_start` using `psutil`. It truncates long URLs and escapes them for XSS prevention [deploy/docker/monitor.py:41-51]().
- **`track_request_end`**: Calculates `elapsed` time and `mem_delta` (change in RSS memory), then moves the request from the active dictionary to the completed deque [deploy/docker/monitor.py:67-101]().
- **`update_timeline`**: A periodic task (every 5s) that captures snapshots of memory usage and browser counts [deploy/docker/monitor.py:141-165](). It calls `get_pool_snapshot()` from `crawler_pool.py` to avoid lock contention during slow browser operations [deploy/docker/monitor.py:155-156]().
- **`track_janitor_event`**: Logs browser lifecycle events like "promote" (cold to hot) or "close_cold" [deploy/docker/monitor.py:115-122]().
- **`_persistence_worker`**: A background task that processes the `_persist_queue` to ensure Redis updates don't block request handling [deploy/docker/monitor.py:178-185]().

Sources: [deploy/docker/monitor.py:41-185](), [deploy/docker/crawler_pool.py:26-43]()

---

## Browser Pool Monitoring

The dashboard provides a detailed view of the tiered browser pool. The `get_pool_snapshot()` function in `crawler_pool.py` provides a lock-free view of the current state, ensuring the monitor never blocks the crawler's main execution loop.

### Pool Tiers Tracked:
1. **Permanent**: Always-ready default browser instance [deploy/docker/crawler_pool.py:13]().
2. **Hot Pool**: Frequently used configurations (promoted after 3+ uses) kept warm for immediate reuse [deploy/docker/crawler_pool.py:14, 89-91]().
3. **Cold Pool**: Rarely used configurations subject to adaptive cleanup by the janitor based on memory pressure [deploy/docker/crawler_pool.py:15, 159-170]().

The monitor tracks the `usage_count` and `active_requests` for each pooled crawler to visualize load distribution and promotion status [deploy/docker/crawler_pool.py:17, 74-77]().

Sources: [deploy/docker/crawler_pool.py:12-18](), [deploy/docker/crawler_pool.py:26-43](), [deploy/docker/crawler_pool.py:89-91]()

---

## Local Terminal UI (`TerminalUI`)

For non-Docker usage, Crawl4AI provides a `TerminalUI` class within `crawler_monitor.py` that uses the `rich` library to display real-time crawling progress.

### Components and Features
- **Header**: Displays runtime, memory status (NORMAL, PRESSURE, CRITICAL), and overall progress [crawl4ai/components/crawler_monitor.py:148-173]().
- **Pipeline Status**: A table showing counts and percentages for different `CrawlStatus` states (QUEUED, IN_PROGRESS, COMPLETED, FAILED) [crawl4ai/components/crawler_monitor.py:175-186]().
- **Task Details**: Real-time view of individual URL tasks, including their current state and memory usage [crawl4ai/components/crawler_monitor.py:143]().
- **Interactive Control**: Supports the 'q' key to stop the monitor and crawler loop [crawl4ai/components/crawler_monitor.py:95-100]().

Sources: [crawl4ai/components/crawler_monitor.py:17-42](), [crawl4ai/components/crawler_monitor.py:148-186]()

---

## API Endpoints (`/monitor`)

The monitoring routes provide programmatic access to the system state and control actions.

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/monitor/health` | `GET` | Returns system health snapshot (CPU, Memory, Network, Uptime) [deploy/docker/monitor_routes.py:15-23](). |
| `/monitor/requests` | `GET` | Returns active and completed requests with status filtering [deploy/docker/monitor_routes.py:26-56](). |
| `/monitor/browsers` | `GET` | Detailed list of all browsers in the pool with memory stats and reuse rates [deploy/docker/monitor_routes.py:59-85](). |
| `/monitor/timeline` | `GET` | Historical data for charts (memory, requests, browsers) over a 5m window [deploy/docker/monitor_routes.py:99-119](). |
| `/monitor/actions/cleanup` | `POST` | Forces immediate janitor cleanup of idle cold browsers (Admin only) [deploy/docker/monitor_routes.py:157-185](). |
| `/monitor/actions/kill_browser` | `POST` | Kills a specific browser by signature prefix (Admin only) [deploy/docker/monitor_routes.py:188-208](). |
| `/monitor/ws` | `WS` | WebSocket endpoint for real-time dashboard updates [deploy/docker/test-websocket.py:10](). |

Sources: [deploy/docker/monitor_routes.py:15-208](), [deploy/docker/test-websocket.py:10]()

---

## Security Considerations

The monitoring dashboard and endpoints include several security protections:
- **Admin Authentication**: Destructive actions like `force_cleanup` or `kill_browser` require admin privileges [deploy/docker/monitor_routes.py:157, 188]().
- **WebSocket Gating**: The monitor WebSocket is protected by the `AuthGateMiddleware` to prevent unauthorized access [deploy/docker/tests/test_security_2026_04.py:152-168]().
- **XSS Prevention**: URLs and error messages are HTML-escaped before being stored or displayed in the dashboard [deploy/docker/monitor.py:46, 109]().
- **Path Validation**: Previous vulnerabilities regarding arbitrary file writes via output paths have been resolved by removing user-provided output paths entirely [deploy/docker/tests/test_security_2026_04.py:84-110]().

Sources: [deploy/docker/monitor_routes.py:157](), [deploy/docker/monitor.py:46](), [deploy/docker/tests/test_security_2026_04.py:152-168]()

---

## Performance Metrics Collection

The system measures several critical performance indicators during the request lifecycle:

- **Memory Delta**: Calculated as `mem_end - mem_start` (RSS) for every request to identify resource-intensive pages [deploy/docker/monitor.py:77]().
- **Endpoint Latency**: Aggregated in `endpoint_stats` to show total time and average latency per API route [deploy/docker/monitor.py:30, 82]().
- **Pool Reuse Rate**: Calculated as the percentage of requests served by existing pooled browsers versus new browser creation [deploy/docker/monitor_routes.py:72-73]().
- **Memory Pressure**: The `janitor` adjusts its cleanup interval and TTLs dynamically based on container memory percentage [deploy/docker/crawler_pool.py:162-171]().

Sources: [deploy/docker/monitor.py:77, 82](), [deploy/docker/monitor_routes.py:72-73](), [deploy/docker/crawler_pool.py:162-171]()

---

# Page: Browser Pool Optimization

# Browser Pool Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/docker/crawler_pool.py](deploy/docker/crawler_pool.py)
- [deploy/docker/monitor.py](deploy/docker/monitor.py)
- [deploy/docker/monitor_routes.py](deploy/docker/monitor_routes.py)
- [deploy/docker/static/monitor/index.html](deploy/docker/static/monitor/index.html)
- [deploy/docker/static/playground/index.html](deploy/docker/static/playground/index.html)
- [deploy/docker/test-websocket.py](deploy/docker/test-websocket.py)
- [deploy/docker/tests/test_security_2026_04.py](deploy/docker/tests/test_security_2026_04.py)
- [docs/md_v2/assets/page_actions.css](docs/md_v2/assets/page_actions.css)
- [docs/md_v2/assets/page_actions.js](docs/md_v2/assets/page_actions.js)
- [docs/md_v2/branding/index.md](docs/md_v2/branding/index.md)
- [docs/md_v2/core/self-hosting.md](docs/md_v2/core/self-hosting.md)
- [mkdocs.yml](mkdocs.yml)
- [tests/docker/test_server_requests.py](tests/docker/test_server_requests.py)

</details>



## Purpose and Scope

This document explains the browser pool management system in Crawl4AI, focusing on the tiered architecture, memory janitor, and resource optimization strategies. While Crawl4AI supports standard on-demand browser launching, its high-performance Docker deployment and large-scale crawling features rely on a sophisticated pooling mechanism to balance low latency with memory efficiency.

**Key Concepts:**
- **Tiered Management:** Categorizing browsers as Permanent, Hot, or Cold based on usage frequency.
- **Memory Janitor:** An adaptive background process that prunes idle browsers based on system pressure.
- **Resource Limits:** Hard and soft constraints on concurrency and memory usage.

---

## Browser Pool Architecture

The browser pool (primarily implemented in the Docker deployment but available for high-scale local use) uses a 3-tier system to manage `AsyncWebCrawler` instances. Each instance encapsulates a browser process and its associated contexts.

### Tiered Logic and Data Flow

```mermaid
graph TD
    subgraph "Request Entry"
        [get_crawler] --> [sig_gen]
        [sig_gen] -- "SHA1 Hash" --> [check_pools]
    end

    subgraph "Tiered Pool [crawler_pool.py]"
        [PERMANENT] -- "Default Config" --> [Active]
        [HOT_POOL] -- "Usage >= 3" --> [Active]
        [COLD_POOL] -- "Usage < 3" --> [Active]
    end

    subgraph "Code Entities"
        [AsyncWebCrawler] -- "starts" --> [BrowserManager]
        [janitor] -- "monitors" --> [COLD_POOL]
        [janitor] -- "monitors" --> [HOT_POOL]
    end

    [check_pools] -->|Match Default| [PERMANENT]
    [check_pools] -->|In Hot| [HOT_POOL]
    [check_pools] -->|In Cold| [COLD_POOL]
    [check_pools] -->|New| [NEW_CRAWLER]
    
    [COLD_POOL] -- "USAGE_COUNT >= 3" --> [HOT_POOL]
    [NEW_CRAWLER] -- "add to" --> [COLD_POOL]
    
    [janitor] -- "close_idle" --> [COLD_POOL]
    [janitor] -- "close_idle" --> [HOT_POOL]
```

**Sources:** [deploy/docker/crawler_pool.py:12-18](), [deploy/docker/crawler_pool.py:46-49](), [deploy/docker/crawler_pool.py:55-119]()

### Pool Tier Characteristics

| Tier | Definition | Lifecycle | Promotion Logic |
| :--- | :--- | :--- | :--- |
| **Permanent** | The "Always-Ready" browser. | Lives for the server's duration. | Set at startup via `init_permanent`. |
| **Hot Pool** | Browsers with frequently used configurations. | High TTL; kept "warm" for fast reuse. | Promoted from Cold after 3+ uses. |
| **Cold Pool** | Browsers with rare or new configurations. | Short TTL; first to be pruned by Janitor. | New configurations start here. |

**Sources:** [deploy/docker/crawler_pool.py:13-17](), [deploy/docker/crawler_pool.py:89-91](), [deploy/docker/crawler_pool.py:132-144]()

---

## Memory Janitor and Cleanup Strategies

The `janitor()` function is a background task that monitors system memory and closes idle browsers to prevent Out-Of-Memory (OOM) conditions.

### Adaptive Cleanup Logic

The janitor adjusts its intensity based on `get_container_memory_percent()`. It uses `asyncio.Lock` to ensure thread-safe cleanup of pool dictionaries.

| Memory Usage | Check Interval | Cold TTL | Hot TTL |
| :--- | :--- | :--- | :--- |
| **> 80%** | 10 seconds | 30 seconds | 120 seconds |
| **> 60%** | 30 seconds | 60 seconds | 300 seconds |
| **< 60%** | 60 seconds | `BASE_IDLE_TTL` | `BASE_IDLE_TTL * 2` |

```mermaid
graph LR
    subgraph "Resource Monitoring"
        [get_container_memory_percent] -- "pct" --> [janitor_loop]
        [psutil_Process] -- "RSS" --> [MonitorStats]
    end

    subgraph "Janitor Process [crawler_pool.py]"
        [janitor_loop] -- "Adaptive Interval" --> [LOCK_ACQUIRE]
        [LOCK_ACQUIRE] -- "check idle" --> [COLD_POOL_CLEAN]
        [COLD_POOL_CLEAN] -- "close()" --> [AsyncWebCrawler_close]
    end

    [AsyncWebCrawler_close] -- "Free RAM" --> [get_container_memory_percent]
```

**Sources:** [deploy/docker/crawler_pool.py:159-171](), [deploy/docker/monitor.py:143-164](), [deploy/docker/crawler_pool.py:175-185]()

---

## Browser Process Optimization

Crawl4AI provides specific flags and network-level filtering to reduce the footprint of each browser process in the pool.

### Memory-Saving Flags
When `BrowserConfig.memory_saving_mode` is enabled, Crawl4AI injects flags to force aggressive cache discarding and limit V8 engine memory usage.

### Resource Filtering
The system can block heavy resources at the network level using `BrowserConfig` flags.
- `avoid_css`: Blocks `.css` files. 
- `avoid_ads`: Blocks known ad/tracker domains.
- `text_mode`: Disables images and heavy media.

**Sources:** [deploy/docker/crawler_pool.py:113-114](), [tests/docker/test_server_requests.py:111-125]()

---

## Resource Limits and Concurrency

### Active Request Tracking
The pool tracks `active_requests` per crawler instance. The `release_crawler` function must be called (typically in a `finally` block) to decrement this counter, signaling to the janitor that the browser is idle and safe to close.

```python
# deploy/docker/crawler_pool.py:121-130
async def release_crawler(crawler: AsyncWebCrawler):
    async with LOCK:
        if hasattr(crawler, 'active_requests'):
            crawler.active_requests = max(0, crawler.active_requests - 1)
```

### Memory Thresholds
The pool enforces a `MEM_LIMIT` (default 95% of container memory). If memory usage exceeds this threshold, `get_crawler` raises a `MemoryError` instead of spawning a new browser.

**Sources:** [deploy/docker/crawler_pool.py:21-22](), [deploy/docker/crawler_pool.py:106-110]()

---

## Monitoring and Observability

The `MonitorStats` class tracks the lifecycle of pooled browsers and exposes metrics via a WebSocket and Redis persistence.

### Key Metrics Tracked
- **Active Requests:** Current in-flight crawls tracked in `self.active_requests`.
- **Pool Hits:** Success rate of reusing an existing browser, calculated from `completed_requests`.
- **Janitor Events:** Logs of "close_cold", "close_hot", or "promote" events.
- **Browser Timeline:** 5-minute window of counts for Permanent, Hot, and Cold browsers.

```mermaid
sequenceDiagram
    participant API as monitor_routes.py
    participant P as crawler_pool.py
    participant M as monitor.py
    
    API->>M: get_browser_list()
    M->>P: get_pool_snapshot()
    Note over P: Atomic read of dicts (Lock-free)
    P-->>M: Pool state (Hot/Cold/Perm)
    M-->>API: Browser list with memory stats
```

**Sources:** [deploy/docker/monitor.py:40-112](), [deploy/docker/monitor.py:152-160](), [deploy/docker/crawler_pool.py:26-43](), [deploy/docker/monitor_routes.py:58-84]()

---

## Configuration Tuning Reference

### Pool Settings (Docker `config.yml`)
| Parameter | Default | Description |
| :--- | :--- | :--- |
| `memory_threshold_percent` | `95.0` | Threshold to stop spawning new browsers. |
| `idle_ttl_sec` | `300` | Base time a browser stays in Cold pool before cleanup. |

### Browser Optimization (Python `BrowserConfig`)
| Parameter | Type | Impact |
| :--- | :--- | :--- |
| `avoid_css` | `bool` | Aborts CSS requests to save bandwidth/RAM. |
| `memory_saving_mode` | `bool` | Injects V8 memory limits and cache discarding. |

**Sources:** [deploy/docker/crawler_pool.py:21-22](), [deploy/docker/monitor_routes.py:156-181]()

---

# Page: Performance Best Practices

# Performance Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JOURNAL.md](JOURNAL.md)
- [crawl4ai/async_dispatcher.py](crawl4ai/async_dispatcher.py)
- [deploy/docker/c4ai-doc-context.md](deploy/docker/c4ai-doc-context.md)
- [docs/md_v2/advanced/multi-url-crawling.md](docs/md_v2/advanced/multi-url-crawling.md)
- [docs/md_v2/core/cache-modes.md](docs/md_v2/core/cache-modes.md)
- [docs/md_v2/core/local-files.md](docs/md_v2/core/local-files.md)
- [tests/memory/README.md](tests/memory/README.md)
- [tests/memory/benchmark_report.py](tests/memory/benchmark_report.py)
- [tests/memory/requirements.txt](tests/memory/requirements.txt)
- [tests/memory/run_benchmark.py](tests/memory/run_benchmark.py)

</details>



This guide covers performance optimization strategies for Crawl4AI, focusing on reducing crawl times, minimizing memory usage, and maximizing throughput. It addresses caching, concurrency control, browser management, and configuration tuning for high-performance scraping.

---

## Caching Architecture

Crawl4AI implements a two-layer caching system: SQLite metadata storage and filesystem content storage. Understanding cache modes is critical for optimizing repeat crawls and reducing network overhead.

### Cache Modes

The `CacheMode` enum `[crawl4ai/async_configs.py:12-17]()` defines how the crawler interacts with the database managed by `AsyncDatabaseManager` `[crawl4ai/async_database.py:14-16]()`.

| Mode | Behavior | Use Case |
|------|----------|----------|
| `CacheMode.ENABLED` | Read from cache if available, write misses | Default for most workflows |
| `CacheMode.BYPASS` | Always fetch fresh, never read or write | Testing, real-time data |
| `CacheMode.READ_ONLY` | Read from cache only, fail if missing | Offline analysis |
| `CacheMode.WRITE_ONLY` | Always fetch fresh, always update cache | Cache warming |
| `CacheMode.DISABLED` | No cache interaction | Temporary crawls |

**Smart Cache Validation**: When `check_cache_freshness=True` is set in `CrawlerRunConfig` `[crawl4ai/async_configs.py:318]()`, cached content is validated using ETags and HEAD fingerprints `[crawl4ai/utils.py:1343-1345]()` before being returned.

### Cache Data Flow

The following diagram illustrates how `AsyncWebCrawler` `[crawl4ai/async_webcrawler.py:28]()` interacts with `AsyncDatabaseManager` during a crawl execution.

**Cache Logic Flow**
```mermaid
graph TB
    Request["AsyncWebCrawler.arun(url, config)"]
    CacheCheck{"config.cache_mode?"}
    
    Request --> CacheCheck
    
    CacheCheck -->|BYPASS/DISABLED| Fetch["Fetch Fresh (AsyncPlaywrightCrawlerStrategy)"]
    CacheCheck -->|ENABLED/READ_ONLY| DBLookup["AsyncDatabaseManager.aget_cached_url()"]
    
    DBLookup --> CacheFound{"Cache Hit?"}
    CacheFound -->|Yes| Validation{"config.check_cache_freshness?"}
    CacheFound -->|No| Fetch
    
    Validation -->|True| ValidateCache["CacheValidator.validate()"]
    Validation -->|False| ReturnCached["Return CrawlResult"]
    
    ValidateCache --> FreshnessCheck{"Status?"}
    FreshnessCheck -->|FRESH| UpdateMeta["Update Metadata"]
    FreshnessCheck -->|STALE| Fetch
    
    UpdateMeta --> ReturnCached
    Fetch --> ProcessHTML["AsyncWebCrawler.aprocess_html()"]
    ProcessHTML --> ShouldWrite{"cache_mode allows write?"}
    ShouldWrite -->|Yes| WriteCache["AsyncDatabaseManager.acache_url()"]
    ShouldWrite -->|No| Return["Return CrawlResult"]
    WriteCache --> Return
    ReturnCached --> Return
```
Sources: `[crawl4ai/async_webcrawler.py:269-315]()`, `[crawl4ai/async_database.py:176-264]()`, `[crawl4ai/cache_context.py:1-15]()`

### Cache Performance Tuning

**Content Fingerprinting**: The system uses `compute_head_fingerprint()` `[crawl4ai/utils.py:1343-1345]()` on `<head>` sections to detect structural changes without full content comparison.

**File-Based Storage**: Large HTML content and screenshots are stored in `~/.crawl4ai/cache/` directories to avoid database bloat `[crawl4ai/async_webcrawler.py:159-161]()`. Only metadata resides in the SQLite file `crawl4ai.db` `[crawl4ai/async_database.py:17-21]()`.

Sources: `[crawl4ai/async_webcrawler.py:452-457]()`, `[crawl4ai/async_database.py:176-264]()`, `[crawl4ai/utils.py:1343-1360]()`

---

## Browser and Session Optimization

### Browser Pool Architecture

Crawl4AI maintains a browser pool via `BrowserManager` `[crawl4ai/async_crawler_strategy.py:114-119]()` for resource efficiency.

**Browser Management Entities**
```mermaid
graph LR
    Crawler["AsyncWebCrawler"] --> Strategy["AsyncPlaywrightCrawlerStrategy"]
    Strategy --> Manager["BrowserManager"]
    Manager --> Adapter["BrowserAdapter (PlaywrightAdapter/UndetectedAdapter)"]
    
    subgraph "Resource Lifecycle"
        Manager --> Start["__aenter__ / start()"]
        Manager --> Close["__aexit__ / close()"]
        Manager --> Session["kill_session(session_id)"]
    end
```
Sources: `[crawl4ai/async_crawler_strategy.py:46-119]()`, `[crawl4ai/browser_manager.py:1-50]()`

### Session Management Performance

Reusing browser sessions via `session_id` `[crawl4ai/async_configs.py:392-395]()` dramatically reduces overhead by avoiding repeated browser launches and context creation.

```python
# Session reuse configuration in CrawlerRunConfig
config = CrawlerRunConfig(
    session_id="my_persistent_session",  # Reuses page/context
    cache_mode=CacheMode.BYPASS
)
```

**Performance Impact**:
- First request: ~2000ms (Browser + Context + Page launch)
- Subsequent requests: ~100-300ms (Reusing existing `Page` object)

Sources: `[crawl4ai/async_crawler_strategy.py:405-427]()`, `[crawl4ai/async_configs.py:392-395]()`

### Browser Configuration for Speed

High-performance settings in `BrowserConfig` `[crawl4ai/async_configs.py:48-52]()`:

```python
browser_config = BrowserConfig(
    headless=True,                    # Standard for performance
    text_mode=True,                   # Blocks images/fonts in Playwright
    light_mode=True,                  # Disables heavy background features
    extra_args=["--disable-gpu"]      # Useful for Docker/Server environments
)
```
Sources: `[crawl4ai/async_configs.py:101-120]()`, `[deploy/docker/c4ai-doc-context.md:104-123]()`

---

## Concurrency and Dispatching

### Dispatcher Comparison

Crawl4AI provides two primary dispatchers for `arun_many()` `[crawl4ai/async_webcrawler.py:94]()`:

| Dispatcher | Concurrency Model | Resource Awareness |
|------------|-------------------|--------------------|
| `MemoryAdaptiveDispatcher` | Dynamic batching | Monitors RAM via `psutil` `[crawl4ai/async_dispatcher.py:178]()` |
| `SemaphoreDispatcher` | Fixed concurrency | Simple `asyncio.Semaphore` `[crawl4ai/async_dispatcher.py:348]()` |

### Memory-Adaptive Crawling

The `MemoryAdaptiveDispatcher` `[crawl4ai/async_dispatcher.py:148-174]()` adjusts the number of concurrent crawls based on system memory pressure. It includes a `critical_threshold_percent` `[crawl4ai/async_dispatcher.py:152]()` and `recovery_threshold_percent` `[crawl4ai/async_dispatcher.py:153]()` to handle extreme resource contention.

**Memory-Aware Dispatching**
```mermaid
graph TB
    Start["arun_many(urls)"] --> Dispatcher["MemoryAdaptiveDispatcher"]
    Dispatcher --> Monitor["_memory_monitor_task"]
    Monitor --> Check{"RAM > threshold?"}
    
    Check -->|Yes| Pressure["Memory Pressure Mode: True"]
    Pressure --> Wait["Wait for Memory Recovery"]
    
    Check -->|No| Execute["Execute Next Batch"]
    Execute --> Limit["max_session_permit"]
    Limit --> Results["Aggregate Results"]
```
Sources: `[crawl4ai/async_dispatcher.py:148-200]()`, `[crawl4ai/async_dispatcher.py:178-183]()`

### Rate Limiting

The `RateLimiter` `[crawl4ai/async_dispatcher.py:28-40]()` tracks domain-specific hits to prevent blocking using exponential backoff `[crawl4ai/async_dispatcher.py:75-77]()`.

```python
rate_limiter = RateLimiter(
    base_delay=(1.0, 3.0),      # Random jitter between requests
    max_retries=3,              # Retries on 429/503
    rate_limit_codes=[429, 503]
)
```
Sources: `[crawl4ai/async_dispatcher.py:42-85]()`, `[docs/md_v2/advanced/multi-url-crawling.md:27-41]()`

---

## Content Processing Optimization

### LXML Scraping Strategy

Crawl4AI uses `LXMLWebScrapingStrategy` `[crawl4ai/content_scraping_strategy.py:101-110]()` for high-performance HTML parsing. It utilizes pre-compiled regex patterns `[crawl4ai/content_scraping_strategy.py:113-114]()` to minimize overhead during repeated scrapes.

### Content Source Selection

As of the latest updates, users can optimize performance by selecting the content source for markdown generation `[JOURNAL.md:5-21]()`. Selecting `raw_html` or `fit_html` can skip certain cleaning steps if the original structure is preferred or already optimized `[JOURNAL.md:36-40]()`.

### Chunking and Extraction

For large documents, using a `ChunkingStrategy` `[crawl4ai/chunking_strategy.py:22]()` prevents memory spikes during LLM extraction by breaking content into manageable pieces.

```python
# RegexChunking is efficient for large text
chunker = RegexChunking(patterns=[r'\n\n']) 
```
Sources: `[crawl4ai/async_configs.py:22]()`, `[crawl4ai/utils.py:76-160]()`

### Content Filtering

Using `PruningContentFilter` or `BM25ContentFilter` `[crawl4ai/content_filter_strategy.py:39-44]()` before extraction reduces the token count sent to LLMs, significantly improving performance and reducing costs.

**Content Pipeline**
```mermaid
graph LR
    HTML["Raw HTML"] --> LXML["LXMLWebScrapingStrategy"]
    LXML --> Clean["Cleaned HTML"]
    Clean --> Filter["Pruning/BM25 Filter"]
    Filter --> Markdown["Markdown Generation"]
    Markdown --> Extraction["LLM/CSS Extraction"]
```
Sources: `[crawl4ai/content_scraping_strategy.py:122-185]()`, `[crawl4ai/markdown_generation_strategy.py:24]()`

---

## Real-time Monitoring

For long-running or large-scale crawls, the `CrawlerMonitor` `[crawl4ai/async_dispatcher.py:10]()` provides a terminal-based dashboard to track memory usage, success rates, and task statuses `[docs/md_v2/advanced/multi-url-crawling.md:117-130]()`.

```python
monitor = CrawlerMonitor(
    display_mode=DisplayMode.DETAILED,
    max_visible_rows=15
)
```
Sources: `[crawl4ai/async_dispatcher.py:158-159]()`, `[docs/md_v2/advanced/multi-url-crawling.md:123-130]()`

---

## Summary Checklist

1. **Use `arun_many`**: Always prefer batch processing over individual `arun` calls in loops for concurrency `[crawl4ai/async_webcrawler.py:94]()`.
2. **Enable Sessions**: Use `session_id` to keep the browser context alive and avoid launch overhead `[crawl4ai/async_crawler_strategy.py:405]()`.
3. **Configure Headless**: Ensure `headless=True` in `BrowserConfig` for server environments `[crawl4ai/async_configs.py:104]()`.
4. **Monitor Memory**: Use `MemoryAdaptiveDispatcher` for large-scale tasks to prevent system crashes `[crawl4ai/async_dispatcher.py:148]()`.
5. **Smart Caching**: Use `CacheMode.ENABLED` with `check_cache_freshness=True` to minimize network traffic `[crawl4ai/async_webcrawler.py:269]()`.

Sources: `[crawl4ai/async_webcrawler.py:57-110]()`, `[crawl4ai/async_configs.py:125-156]()`

---

# Page: Utilities and Infrastructure

# Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/async_logger.py](crawl4ai/async_logger.py)
- [crawl4ai/chunking_strategy.py](crawl4ai/chunking_strategy.py)
- [crawl4ai/cli.py](crawl4ai/cli.py)
- [crawl4ai/config.py](crawl4ai/config.py)
- [crawl4ai/content_filter_strategy.py](crawl4ai/content_filter_strategy.py)
- [crawl4ai/extraction_strategy.py](crawl4ai/extraction_strategy.py)
- [crawl4ai/model_loader.py](crawl4ai/model_loader.py)
- [crawl4ai/utils.py](crawl4ai/utils.py)
- [docs/examples/llm_markdown_generator.py](docs/examples/llm_markdown_generator.py)
- [docs/examples/quickstart.py](docs/examples/quickstart.py)
- [docs/md_v2/core/fit-markdown.md](docs/md_v2/core/fit-markdown.md)
- [docs/md_v2/core/markdown-generation.md](docs/md_v2/core/markdown-generation.md)
- [docs/md_v2/core/simple-crawling.md](docs/md_v2/core/simple-crawling.md)
- [tests/test_async_logger_stderr.py](tests/test_async_logger_stderr.py)
- [tests/test_issue_1213_bm25_dedup.py](tests/test_issue_1213_bm25_dedup.py)
- [tests/test_issue_1370_1818_1762_1509.py](tests/test_issue_1370_1818_1762_1509.py)

</details>



This document covers the supporting infrastructure and utility systems that underpin the Crawl4AI framework. These utilities provide foundational capabilities such as device management, model loading, logging infrastructure, configuration management, and specialized document processing strategies (including text chunking and HTML sanitization) that are consumed by higher-level components throughout the codebase.

For details on specific sub-systems, see:
- [Model Loading](#11.1) — Detailed explanation of `model_loader.py`, device management, and BERT/HuggingFace model loading.
- [Processing Utilities](#11.2) — Documentation for utility functions in `utils.py` for HTML processing, JSON handling, and text operations.
- [Logging System](#11.3) — Explanation of `AsyncLogger`, logging configuration, and output formatting.
- [PDF Processing](#11.4) — Documentation for the PDF processor module and PDF-to-markdown conversion strategies.

---

## Model Loading System

The model loading system provides centralized management of machine learning models, device allocation, and resource optimization. All model loading operations are cached using `@lru_cache()` to prevent redundant downloads and initialization [crawl4ai/model_loader.py:12-104]().

### Device Management and Resource Allocation

The system automatically detects and selects the optimal compute device (CUDA, MPS, or CPU) via `get_device()` and calculates appropriate batch sizes based on available memory using `calculate_batch_size()` [crawl4ai/model_loader.py:13-61]().

**Title: Natural Language Task to Model & Device Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        Task1["'Extract semantic meaning'"]
        Task2["'Classify text topic'"]
        Task3["'Split into sentences'"]
    end

    subgraph "Code Entity Space (model_loader.py)"
        ML1["load_HF_embedding_model()"]
        ML2["load_text_multilabel_classifier()"]
        ML3["load_nltk_punkt()"]
        
        GD["get_device()"]
        CBS["calculate_batch_size()"]
        
        subgraph "Hardware Resources"
            CUDA["torch.device('cuda')"]
            MPS["torch.device('mps')"]
            CPU["torch.device('cpu')"]
        end
    end

    Task1 --> ML1
    Task2 --> ML2
    Task3 --> ML3
    
    ML1 & ML2 & ML3 --> GD
    GD --> CUDA & MPS & CPU
    GD --> CBS
```
**Sources:** [crawl4ai/model_loader.py:13-184]()

| Function | Purpose | Return Type | Cache |
|----------|---------|-------------|-------|
| `get_device()` | Detect optimal compute device | `torch.device` | Yes |
| `calculate_batch_size(device)` | Compute optimal batch size | `int` | Yes |
| `load_HF_embedding_model()` | Load BAAI/bge-small-en-v1.5 | `tuple` | Yes |
| `load_text_multilabel_classifier()`| Load cardiffnlp/tweet-topic-21-multi | `tuple` | Yes |

**Sources:** [crawl4ai/model_loader.py:25-173]()

---

## Text and HTML Processing Utilities

Crawl4AI includes a robust set of utilities in `utils.py` for handling the transformation of web content into LLM-friendly formats. These include high-performance text splitters and document chunkers used by extraction strategies [crawl4ai/utils.py:76-224]().

### Document Chunking and Merging

The system provides two primary ways to segment documents: `chunk_documents` for token-limited sections with overlap [crawl4ai/utils.py:76-161]() and `merge_chunks` for combining fragments into target-sized blocks [crawl4ai/utils.py:162-224]().

**Title: Content Processing Pipeline Infrastructure**

```mermaid
graph LR
    subgraph "Input Processing"
        RawHTML["Raw HTML String"]
        Docs["Iterable[str]"]
    end

    subgraph "Utility Functions (utils.py)"
        AS["advanced_split()"]
        CD["chunk_documents()"]
        MC["merge_chunks()"]
        RIT["replace_inline_tags()"]
    end

    subgraph "Data Structures"
        TQ["token_queue (deque)"]
        AC["array('I') token_counts"]
    end

    RawHTML --> RIT
    RIT --> AS
    Docs --> CD
    CD --> TQ
    AS --> MC
    MC --> AC
```
**Sources:** [crawl4ai/utils.py:76-452](), [crawl4ai/utils.py:825-886]()

**Key Processing Utilities:**
- **`advanced_split()`**: A high-performance splitter using a `bytearray` lookup table for ASCII and multi-char symbols [crawl4ai/utils.py:383-452]().
- **`chunk_documents()`**: Uses a `deque` based token queue to yield overlapping chunks of text based on a `chunk_token_threshold` [crawl4ai/utils.py:76-161]().
- **`replace_inline_tags()`**: Converts HTML tags like `<b>` or `<code>` into Markdown equivalents [crawl4ai/utils.py:825-886]().

---

## Logging System

The logging system, centered around `AsyncLogger`, provides structured, color-coded console output using `rich.console` and persistent file logging [crawl4ai/async_logger.py:79-143]().

### Logging Infrastructure

The system supports various `LogLevel` values from `DEBUG` to `FATAL` and provides specialized methods like `url_status` for tracking crawl progress [crawl4ai/async_logger.py:12-23, 71-76](). By default, `AsyncLogger` writes to `stderr` to avoid corrupting `stdout`-based protocols like the Model Context Protocol (MCP) [crawl4ai/async_logger.py:145-151]().

| Level | Color | Icon | Purpose |
|-------|-------|------|---------|
| `INFO` | Cyan | ℹ | General status updates |
| `SUCCESS`| Green | ✔ | Successful operations |
| `WARNING`| Yellow| ⚠ | Non-critical issues |
| `ERROR` | Red | × | Critical failures |

**Sources:** [crawl4ai/async_logger.py:85-111](), [crawl4ai/async_logger.py:145-151]()

---

## Configuration Management

The `config.py` file serves as the central authority for system constants, LLM provider mappings, and default user settings [crawl4ai/config.py:1-154]().

### LLM Provider Mappings
The system maintains a dictionary of supported providers (OpenAI, Anthropic, Gemini, Groq, Ollama) and their associated environment variables [crawl4ai/config.py:11-39]().

```python
PROVIDER_MODELS = {
    "ollama/llama3": "no-token-needed",
    "openai/gpt-4o": os.getenv("OPENAI_API_KEY"),
    "anthropic/claude-3-5-sonnet-20240620": os.getenv("ANTHROPIC_API_KEY"),
}
```
**Sources:** [crawl4ai/config.py:11-31]()

### System Thresholds
- `CHUNK_TOKEN_THRESHOLD`: 2048 tokens [crawl4ai/config.py:42]().
- `IMAGE_SCORE_THRESHOLD`: 2 (range 1-6) [crawl4ai/config.py:94]().
- `PAGE_TIMEOUT`: 60000ms [crawl4ai/config.py:102]().

---

## Infrastructure Components

### Robots.txt Compliance
The system includes a monkey patch for `urllib.robotparser` to handle wildcard paths correctly [crawl4ai/utils.py:53-74](). It also provides a `RobotsParser` utility with an asynchronous, SQLite-backed cache for `robots.txt` rules [crawl4ai/utils.py:252-376]().

### CLI and Identity Management
The `crwl` CLI tool provides an interface for managing browser profiles and global configurations [crawl4ai/cli.py:1-210](). The `BrowserProfiler` class manages browser profiles for identity-based crawling, allowing for interactive profile creation and storage optimization via `ShrinkLevel` [crawl4ai/cli.py:200-210]().

**Sources:** [crawl4ai/utils.py:53-376](), [crawl4ai/cli.py:1-210](), [crawl4ai/browser_profiler.py:134-174]()

---

# Page: Model Loading

# Model Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/chunking_strategy.py](crawl4ai/chunking_strategy.py)
- [crawl4ai/config.py](crawl4ai/config.py)
- [crawl4ai/extraction_strategy.py](crawl4ai/extraction_strategy.py)
- [crawl4ai/model_loader.py](crawl4ai/model_loader.py)
- [crawl4ai/utils.py](crawl4ai/utils.py)
- [docs/examples/quickstart.py](docs/examples/quickstart.py)

</details>



The `model_loader` module provides centralized device management, model loading, and resource caching for machine learning models used throughout Crawl4AI. This module handles automatic device detection (CUDA/MPS/CPU), memory-aware batch size calculation, and lazy loading of transformer models, text classifiers, and NLP resources with LRU caching.

For information about content extraction strategies that consume these models, see [Semantic Extraction](5.3). For chunking strategies that use NLTK resources, see [Chunking Strategies](4.4).

## System Overview

The model loading system provides three primary capabilities:

1.  **Device Management**: Automatic detection of available compute devices (CUDA GPUs, Apple Metal Performance Shaders, CPU) and memory-aware configuration [crawl4ai/model_loader.py:12-60]().
2.  **Model Loading**: Lazy loading and caching of transformer models, classifiers, and NLP resources from HuggingFace and other sources [crawl4ai/model_loader.py:74-249]().
3.  **Resource Management**: Centralized home directory management and model download utilities [crawl4ai/model_loader.py:63-71]().

**Diagram: Model Loading Architecture**

```mermaid
graph TB
    subgraph "EntryPoints"
        ["CosineStrategy<br/>(extraction_strategy.py)"]
        ["NlpSentenceChunking<br/>(chunking_strategy.py)"]
        ["User Code<br/>(optional preload)"]
    end
    
    subgraph "ModelLoaderModule"
        ["get_device()<br/>@lru_cache"]
        ["get_available_memory()<br/>@lru_cache"]
        ["calculate_batch_size()<br/>@lru_cache"]
        ["set_model_device()"]
        
        ["load_bert_base_uncased()<br/>@lru_cache"]
        ["load_HF_embedding_model()<br/>@lru_cache"]
        ["load_text_classifier()<br/>@lru_cache"]
        ["load_text_multilabel_classifier()<br/>@lru_cache"]
        ["load_nltk_punkt()<br/>@lru_cache"]
        ["load_spacy_model()<br/>@lru_cache"]
        
        ["get_home_folder()<br/>@lru_cache"]
    end
    
    subgraph "DeviceDetection"
        ["torch.cuda.is_available()"]
        ["torch.backends.mps.is_available()"]
        ["torch.device('cpu')"]
    end
    
    subgraph "ModelSources"
        ["HuggingFace Hub<br/>transformers library"]
        ["GitHub Repository<br/>unclecode/crawl4ai"]
        ["NLTK Data<br/>punkt tokenizer"]
    end
    
    subgraph "FileSystem"
        ["~/.crawl4ai/<br/>CRAWL4_AI_BASE_DIRECTORY"]
        ["~/.crawl4ai/cache/"]
        ["~/.crawl4ai/models/"]
        ["~/.crawl4ai/models/reuters/"]
    end
    
    ["CosineStrategy<br/>(extraction_strategy.py)"] --> ["load_HF_embedding_model()<br/>@lru_cache"]
    ["NlpSentenceChunking<br/>(chunking_strategy.py)"] --> ["load_nltk_punkt()<br/>@lru_cache"]
    
    ["load_bert_base_uncased()<br/>@lru_cache"] --> ["get_device()<br/>@lru_cache"]
    ["load_HF_embedding_model()<br/>@lru_cache"] --> ["get_device()<br/>@lru_cache"]
    ["load_text_classifier()<br/>@lru_cache"] --> ["get_device()<br/>@lru_cache"]
    ["load_text_multilabel_classifier()<br/>@lru_cache"] --> ["get_device()<br/>@lru_cache"]
    
    ["get_device()<br/>@lru_cache"] --> ["torch.cuda.is_available()"]
    ["get_device()<br/>@lru_cache"] --> ["torch.backends.mps.is_available()"]
    ["get_device()<br/>@lru_cache"] --> ["torch.device('cpu')"]
    
    ["get_available_memory()<br/>@lru_cache"] --> ["torch.cuda.is_available()"]
    ["calculate_batch_size()<br/>@lru_cache"] --> ["get_available_memory()<br/>@lru_cache"]
    
    ["set_model_device()"] --> ["get_device()<br/>@lru_cache"]
    ["load_bert_base_uncased()<br/>@lru_cache"] --> ["set_model_device()"]
    ["load_HF_embedding_model()<br/>@lru_cache"] --> ["set_model_device()"]
    ["load_text_classifier()<br/>@lru_cache"] --> ["set_model_device()"]
    ["load_text_multilabel_classifier()<br/>@lru_cache"] --> ["set_model_device()"]
    
    ["load_bert_base_uncased()<br/>@lru_cache"] --> ["HuggingFace Hub<br/>transformers library"]
    ["load_HF_embedding_model()<br/>@lru_cache"] --> ["HuggingFace Hub<br/>transformers library"]
    ["load_text_classifier()<br/>@lru_cache"] --> ["HuggingFace Hub<br/>transformers library"]
    ["load_text_multilabel_classifier()<br/>@lru_cache"] --> ["HuggingFace Hub<br/>transformers library"]
    ["load_nltk_punkt()<br/>@lru_cache"] --> ["NLTK Data<br/>punkt tokenizer"]
    ["load_spacy_model()<br/>@lru_cache"] --> ["GitHub Repository<br/>unclecode/crawl4ai"]
    
    ["get_home_folder()<br/>@lru_cache"] --> ["~/.crawl4ai/<br/>CRAWL4_AI_BASE_DIRECTORY"]
    ["~/.crawl4ai/<br/>CRAWL4_AI_BASE_DIRECTORY"] --> ["~/.crawl4ai/cache/"]
    ["~/.crawl4ai/<br/>CRAWL4_AI_BASE_DIRECTORY"] --> ["~/.crawl4ai/models/"]
    ["load_spacy_model()<br/>@lru_cache"] --> ["~/.crawl4ai/models/reuters/"]
```

**Sources**: [crawl4ai/model_loader.py:1-249](), [crawl4ai/extraction_strategy.py:33-39](), [crawl4ai/chunking_strategy.py:5-6]()

## Device Management

The model loader implements automatic device detection with support for CUDA GPUs, Apple Silicon (MPS), and CPU fallback.

### Device Detection

The `get_device()` function detects the best available compute device in priority order: CUDA > MPS > CPU [crawl4ai/model_loader.py:45-54](). Results are cached using `@lru_cache()` to avoid repeated detection overhead [crawl4ai/model_loader.py:44]().

**Device Priority Table**:

| Priority | Device Type | Condition | Typical Use Case |
| :--- | :--- | :--- | :--- |
| 1 | `cuda` | `torch.cuda.is_available()` | NVIDIA GPU servers, workstations |
| 2 | `mps` | `torch.backends.mps.is_available()` | Apple Silicon (M1/M2/M3) Macs |
| 3 | `cpu` | Fallback | Systems without GPU acceleration |

The `set_model_device()` function moves a model to the detected device using `model.to(device)` [crawl4ai/model_loader.py:57-60]().

**Sources**: [crawl4ai/model_loader.py:44-60]()

### Memory Management

The `get_available_memory()` function returns device memory capacity with conservative estimates for non-CUDA devices [crawl4ai/model_loader.py:13-21]().

**Memory Detection Table**:

| Device Type | Detection Method | Notes |
| :--- | :--- | :--- |
| CUDA | `torch.cuda.get_device_properties(device).total_memory` | Actual GPU memory [crawl4ai/model_loader.py:17]() |
| MPS | Fixed 48GB estimate | Conservative estimate for Apple Silicon [crawl4ai/model_loader.py:19]() |
| CPU | Returns 0 | CPU memory not tracked [crawl4ai/model_loader.py:21]() |

**Sources**: [crawl4ai/model_loader.py:12-21]()

### Batch Size Calculation

The `calculate_batch_size()` function computes optimal batch sizes based on available memory thresholds [crawl4ai/model_loader.py:25-41]().

**Batch Size Configuration Table**:

| Device Type | Memory Range | Batch Size |
| :--- | :--- | :--- |
| CUDA/MPS | ≥ 32GB | 256 |
| CUDA/MPS | 16GB - 32GB | 128 |
| CUDA/MPS | 8GB - 16GB | 64 |
| CUDA/MPS | < 8GB | 32 |
| CPU | Any | 16 |

**Sources**: [crawl4ai/model_loader.py:24-41]()

## Model Loading Functions

All model loading functions use `@lru_cache()` to ensure models are loaded once per process and reused across calls. Each function returns the loaded model in evaluation mode (`model.eval()`) and places it on the appropriate device.

**Diagram: Model Loading Function Flow**

```mermaid
graph LR
    subgraph "FunctionCall"
        ["load_xxx_model()"]
    end
    
    subgraph "CacheCheck"
        ["@lru_cache()<br/>cached?"]
    end
    
    subgraph "ModelSource"
        ["HuggingFace<br/>from_pretrained()"]
        ["Git Clone<br/>GitHub Repo"]
        ["nltk.download()"]
    end
    
    subgraph "ModelSetup"
        ["model.eval()"]
        ["set_model_device()"]
        ["Return (tokenizer, model)<br/>or model"]
    end
    
    ["load_xxx_model()"] --> ["@lru_cache()<br/>cached?"]
    ["@lru_cache()<br/>cached?"] -->|cache miss| ["HuggingFace<br/>from_pretrained()"]
    ["@lru_cache()<br/>cached?"] -->|cache miss| ["Git Clone<br/>GitHub Repo"]
    ["@lru_cache()<br/>cached?"] -->|cache miss| ["nltk.download()"]
    ["@lru_cache()<br/>cached?"] -->|cache hit| ["Return (tokenizer, model)<br/>or model"]
    
    ["HuggingFace<br/>from_pretrained()"] --> ["model.eval()"]
    ["Git Clone<br/>GitHub Repo"] --> ["model.eval()"]
    ["nltk.download()"] --> ["Return (tokenizer, model)<br/>or model"]
    
    ["model.eval()"] --> ["set_model_device()"]
    ["set_model_device()"] --> ["Return (tokenizer, model)<br/>or model"]
```

**Sources**: [crawl4ai/model_loader.py:74-249]()

### BERT Models

The `load_bert_base_uncased()` function loads the standard BERT base model from HuggingFace [crawl4ai/model_loader.py:75-82]().

**Model Details**:
*   **Model**: `bert-base-uncased`
*   **Components**: Returns `(tokenizer, model)` tuple [crawl4ai/model_loader.py:82]().
*   **State**: Model placed in evaluation mode via `model.eval()` [crawl4ai/model_loader.py:80]().

**Sources**: [crawl4ai/model_loader.py:74-82]()

### HuggingFace Embedding Models

The `load_HF_embedding_model()` function loads arbitrary HuggingFace embedding models, defaulting to BGE small [crawl4ai/model_loader.py:86-101]().

**Default Model**: `BAAI/bge-small-en-v1.5` - primarily used by `CosineStrategy` for semantic similarity [crawl4ai/extraction_strategy.py:200]().

**Sources**: [crawl4ai/model_loader.py:85-101](), [crawl4ai/extraction_strategy.py:172-203]()

### Text Classification Models

#### Single-Label Classifier
The `load_text_classifier()` function returns a HuggingFace pipeline for topic classification using `dstefa/roberta-base_topic_classification_nyt_news` [crawl4ai/model_loader.py:105-118]().

#### Multi-Label Classifier
The `load_text_multilabel_classifier()` function loads `cardiffnlp/tweet-topic-21-multi` and returns a specialized `_classifier` closure [crawl4ai/model_loader.py:122-173]().

**Closure Features**:
*   **Thresholding**: Default 0.5 using `expit` (sigmoid) on logits [crawl4ai/model_loader.py:161-162]().
*   **Batching**: Processes multiple texts simultaneously [crawl4ai/model_loader.py:145]().
*   **Device Handling**: Automatically moves input tokens to the detected device [crawl4ai/model_loader.py:153-155]().

**Sources**: [crawl4ai/model_loader.py:104-173]()

### NLTK and Spacy Resources

*   **NLTK Punkt**: `load_nltk_punkt()` ensures the sentence tokenizer is available, downloading it if necessary [crawl4ai/model_loader.py:177-184]().
*   **Spacy Model**: `load_spacy_model()` downloads a custom `reuters` model from the Crawl4AI GitHub repository if not present in the home folder [crawl4ai/model_loader.py:188-249](). It uses `git clone -b MODEL_REPO_BRANCH` for the download [crawl4ai/model_loader.py:198, 219-224]().

**Sources**: [crawl4ai/model_loader.py:176-249](), [crawl4ai/config.py:9]()

## Directory Structure

The `get_home_folder()` function establishes the local storage path for models and cache [crawl4ai/model_loader.py:64-71]().

**Directory Hierarchy**:
*   **Base**: `~/.crawl4ai` (Overridable via `CRAWL4_AI_BASE_DIRECTORY` environment variable) [crawl4ai/model_loader.py:65-67]().
*   **Cache**: `~/.crawl4ai/cache` [crawl4ai/model_loader.py:69]().
*   **Models**: `~/.crawl4ai/models` [crawl4ai/model_loader.py:70]().

**Sources**: [crawl4ai/model_loader.py:63-71]()

## Integration with Extraction and Chunking

The model loading system is a foundational utility for content processing.

**Diagram: System Entity Association**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["Semantic Extraction"]
        ["Sentence Chunking"]
        ["Hardware Acceleration"]
    end
    
    subgraph "CodeEntitySpace"
        ["CosineStrategy<br/>(extraction_strategy.py)"]
        ["NlpSentenceChunking<br/>(chunking_strategy.py)"]
        ["model_loader.py"]
        
        ["load_HF_embedding_model()"]
        ["load_nltk_punkt()"]
        ["get_device()"]
    end
    
    ["Semantic Extraction"] --- ["CosineStrategy<br/>(extraction_strategy.py)"]
    ["Sentence Chunking"] --- ["NlpSentenceChunking<br/>(chunking_strategy.py)"]
    ["Hardware Acceleration"] --- ["model_loader.py"]
    
    ["CosineStrategy<br/>(extraction_strategy.py)"] --> ["load_HF_embedding_model()"]
    ["NlpSentenceChunking<br/>(chunking_strategy.py)"] --> ["load_nltk_punkt()"]
    ["model_loader.py"] --> ["get_device()"]
```

**Sources**: [crawl4ai/model_loader.py:1-121](), [crawl4ai/extraction_strategy.py:33-39](), [crawl4ai/chunking_strategy.py:5-6]()

---

# Page: Processing Utilities

# Processing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/chunking_strategy.py](crawl4ai/chunking_strategy.py)
- [crawl4ai/config.py](crawl4ai/config.py)
- [crawl4ai/extraction_strategy.py](crawl4ai/extraction_strategy.py)
- [crawl4ai/model_loader.py](crawl4ai/model_loader.py)
- [crawl4ai/utils.py](crawl4ai/utils.py)
- [docs/examples/quickstart.py](docs/examples/quickstart.py)

</details>



This page documents the utility functions and helper classes in `crawl4ai/utils.py` that support core crawling operations. These utilities handle text processing, HTML manipulation, system resource management, robots.txt compliance, and various data transformation tasks.

For content extraction and structured data retrieval, see [Content Extraction](5.1). For HTML cleaning and scraping strategies, see [Content Scraping Strategies](4.1). For model loading utilities, see [Model Loading](11.1).

---

## Overview of Utility Categories

The `utils.py` module provides primary categories of utilities that support Crawl4AI's processing pipeline.

**Sources:** [crawl4ai/utils.py:1-50]()

```mermaid
graph TB
    subgraph "Processing Utilities Module"
        Utils["utils.py"]
        
        Utils --> TextProc["Text/Document Processing"]
        Utils --> HTMLProc["HTML Processing"]
        Utils --> SysRes["System Resources"]
        Utils --> Robots["Robots.txt Compliance"]
        Utils --> FileOps["File System Operations"]
    end
    
    subgraph "Text Processing"
        TextProc --> chunk_documents["chunk_documents()"]
        TextProc --> merge_chunks["merge_chunks()"]
        TextProc --> advanced_split["advanced_split()"]
    end
    
    subgraph "HTML Processing"
        HTMLProc --> sanitize_html["sanitize_html()"]
        HTMLProc --> beautify_html["beautify_html()"]
        HTMLProc --> escape_json_string["escape_json_string()"]
        HTMLProc --> replace_inline_tags["replace_inline_tags()"]
    end
    
    subgraph "System Resources"
        SysRes --> calculate_semaphore_count["calculate_semaphore_count()"]
        SysRes --> get_system_memory["get_system_memory()"]
        SysRes --> get_chromium_path["get_chromium_path()"]
    end
    
    subgraph "Robots.txt"
        Robots --> RobotsParser["RobotsParser class"]
        RobotsParser --> can_fetch["can_fetch()"]
    end
```

---

## Text and Document Processing

### Document Chunking

The `chunk_documents()` function efficiently splits large documents into token-limited chunks with configurable overlap. This is essential for processing content that exceeds LLM context windows.

**Sources:** [crawl4ai/utils.py:76-161]()

```mermaid
graph LR
    Input["Document Iterator"] --> TokenQueue["token_queue (deque)"]
    Input --> ContribQueue["contribution_queue (deque)"]
    
    TokenQueue --> ChunkBuilder["Chunk Builder"]
    ContribQueue --> ChunkBuilder
    
    ChunkBuilder --> Threshold{"current_token_count >= chunk_token_threshold?"}
    Threshold -->|Yes| CalcOverlap["Calculate Overlap"]
    Threshold -->|No| Accumulate["Continue Accumulating"]
    
    CalcOverlap --> PrependOverlap["Prepend Overlap to Queues"]
    PrependOverlap --> YieldChunk["Yield Chunk"]
    
    Accumulate --> ChunkBuilder
    YieldChunk --> ChunkBuilder
```

**Function Signature:**
```python
def chunk_documents(
    documents: Iterable[str],
    chunk_token_threshold: int,
    overlap: int,
    word_token_rate: float = 0.75,
    tokenizer: Optional[Callable[[str], List[str]]] = None,
) -> Generator[str, None, None]
```

**Key Parameters:**
- `documents`: Iterable of document strings to process. [crawl4ai/utils.py:77]()
- `chunk_token_threshold`: Maximum tokens per chunk. [crawl4ai/utils.py:78]()
- `overlap`: Number of tokens to overlap between consecutive chunks. [crawl4ai/utils.py:79]()
- `word_token_rate`: Estimated tokens per word when no tokenizer is provided (default 0.75). [crawl4ai/utils.py:80]()
- `tokenizer`: Optional custom tokenizer function. [crawl4ai/utils.py:81]()

**Sources:** [crawl4ai/utils.py:76-161]()

---

### Chunk Merging

The `merge_chunks()` function combines multiple documents into optimally-sized chunks based on a target token count.

**Sources:** [crawl4ai/utils.py:162-225]()

**Process:**
1. Pre-tokenizes all documents to calculate token counts using `array('I')` for efficiency. [crawl4ai/utils.py:186]()
2. Pre-allocates chunks based on total token count. [crawl4ai/utils.py:202]()
3. Distributes tokens across chunks to meet `target_size`. [crawl4ai/utils.py:176]()
4. Applies `overlap` between consecutive chunks if specified. [crawl4ai/utils.py:177]()

**Sources:** [crawl4ai/utils.py:162-225]()

---

### Advanced Text Splitting

The `advanced_split()` function provides high-performance text splitting that handles both standard delimiters and HTML/code-specific characters.

**Sources:** [crawl4ai/utils.py:383-453]()

```mermaid
graph TB
    Text["Input Text"] --> FastPath{"ASCII < 256?"}
    
    FastPath -->|Yes| LookupTable["SPLITS Bytearray Lookup O(1)"]
    FastPath -->|No| MultiChar["Check HTML_CODE_CHARS Set"]
    
    LookupTable --> IsSplit{"Is Split Character?"}
    MultiChar --> IsSplit
    
    IsSplit -->|Yes| Flush["Flush Word Buffer"]
    IsSplit -->|No| Append["Append to Buffer"]
    
    Flush --> Result["Result List"]
    Append --> Continue["Continue"]
    Continue --> FastPath
```

**Key Features:**

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| **Fast ASCII Path** | `SPLITS` bytearray lookup [crawl4ai/utils.py:384]() | O(1) split detection for common ASCII characters. |
| **Multi-char Symbols** | `HTML_CODE_CHARS` set [crawl4ai/utils.py:406]() | Handles `=>`, `!=`, `++`, etc. |
| **Buffer Management** | `array('u')` for accumulation [crawl4ai/utils.py:421]() | Memory-efficient character building. |

**Sources:** [crawl4ai/utils.py:383-453]()

---

## HTML Processing Utilities

### HTML Sanitization and Encoding

Multiple functions handle HTML cleaning and safety.

**Sources:** [crawl4ai/utils.py:752-823]()

| Function | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `sanitize_html()` | Escapes quotes for JS strings. | Replaces `"` with `\"` and `'` with `\'`. [crawl4ai/utils.py:752-763]() |
| `sanitize_input_encode()` | Ensures safe UTF-8/ASCII encoding. | Falls back to ASCII with `xmlcharrefreplace` on error. [crawl4ai/utils.py:797-809]() |
| `escape_json_string()` | Prepares strings for JSON. | Escapes backslashes and control characters. [crawl4ai/utils.py:811-823]() |

---

### Inline Tag Replacement

The `replace_inline_tags()` function converts HTML inline elements to Markdown-style equivalents while preserving text content.

**Sources:** [crawl4ai/utils.py:825-887]()

**Supported Tag Mappings:**

| HTML Tag | Markdown Output |
|----------|----------------|
| `<b>`, `<strong>` | `**text**` |
| `<i>`, `em` | `*text*` |
| `<u>` | `__text__` |
| `<del>`, `<s>` | `~~text~~` |
| `<code>`, `<kbd>` | `` `text` `` |
| `<abbr>` | `text (title)` |

**Sources:** [crawl4ai/utils.py:825-887]()

---

### JSON Object Parsing

The `split_and_parse_json_objects()` function handles malformed JSON arrays by attempting to parse individual objects using brace-depth tracking.

**Sources:** [crawl4ai/utils.py:707-750]()

**Algorithm:**
1. Strips outer brackets `[...]`. [crawl4ai/utils.py:718]()
2. Tracks brace depth (`{` increment, `}` decrement) to identify object boundaries. [crawl4ai/utils.py:726-735]()
3. Extracts individual object strings and attempts `json.loads()`. [crawl4ai/utils.py:737-742]()

---

## System Resource Management

### Semaphore Count Calculation

The `calculate_semaphore_count()` function determines optimal concurrency limits based on system resources.

**Sources:** [crawl4ai/utils.py:534-553]()

**Formula:**
- `base_count = max(1, os.cpu_count() // 2)` [crawl4ai/utils.py:548]()
- `memory_based_cap = int(memory_gb / 2)` (Assumes 2GB per instance) [crawl4ai/utils.py:549]()
- **Result:** `min(base_count, memory_based_cap)` [crawl4ai/utils.py:551]()

---

### System Memory Detection

The `get_system_memory()` function retrieves total system RAM in bytes across Linux, macOS, and Windows.

**Sources:** [crawl4ai/utils.py:555-607]()

| Platform | Method |
|----------|--------|
| Linux | Parses `/proc/meminfo` for `MemTotal`. [crawl4ai/utils.py:561]() |
| macOS | Uses `sysctl -n hw.memsize`. [crawl4ai/utils.py:575]() |
| Windows | Uses `kernel32.GlobalMemoryStatusEx` via `ctypes`. [crawl4ai/utils.py:588]() |

---

## Robots.txt Compliance

### RobotsParser Class

The `RobotsParser` class provides efficient robots.txt fetching, caching, and rule checking with SQLite-backed persistence.

**Sources:** [crawl4ai/utils.py:252-377]()

```mermaid
graph TB
    URL["Target URL"] --> ExtractDomain["Extract Domain"]
    ExtractDomain --> CheckCache["Query SQLite Cache"]
    
    CheckCache --> IsCached{"Cached & Fresh?"}
    
    IsCached -->|Yes| ReturnCached["Return Cached Rules"]
    IsCached -->|No| FetchRobots["Fetch /robots.txt"]
    
    FetchRobots --> Success{"Status 200?"}
    Success -->|Yes| CacheRules["Store in SQLite with MD5 hash"]
    Success -->|No| AllowAccess["Allow Access (No robots.txt)"]
    
    CacheRules --> ParseRules["Parse with RobotFileParser"]
    ReturnCached --> ParseRules
    
    ParseRules --> CheckUA["Check User-Agent Rules"]
    CheckUA --> Return["Return can_fetch()"]
```

**Key Features:**
1. **SQLite Caching:** Persistent cache stored in `~/.crawl4ai/crawl4ai.db`. [crawl4ai/utils.py:284]()
2. **TTL-based Expiration:** Default 7-day cache lifetime. [crawl4ai/utils.py:254]()
3. **Monkey Patching:** Fixes wildcard handling in `urllib.robotparser.RuleLine.applies_to` for paths like `*`. [crawl4ai/utils.py:53-74]()

**Sources:** [crawl4ai/utils.py:252-377]()

---

## File System and Versioning

### Home Folder Management

The `get_home_folder()` function ensures the Crawl4AI home directory exists with subdirectories for `cache` and `models`.

**Sources:** [crawl4ai/model_loader.py:64-71]()

- **Default Location:** `~/.crawl4ai` [crawl4ai/model_loader.py:65-67]()
- **Override:** `CRAWL4_AI_BASE_DIRECTORY` environment variable. [crawl4ai/model_loader.py:66]()

### Version Management

The `VersionManager` class tracks version changes to coordinate database migrations.

**Sources:** [crawl4ai/utils.py:227-250]()

- `get_installed_version()`: Reads from `version.txt`. [crawl4ai/utils.py:234]()
- `needs_update()`: Compares current `__version__` with installed version. [crawl4ai/utils.py:243]()

---

## Integration with Core Components

The utilities in `utils.py` are used extensively across the system.

**Sources:** [crawl4ai/extraction_strategy.py:19-29](), [crawl4ai/chunking_strategy.py:5](), [crawl4ai/model_loader.py:13-41]()

```mermaid
graph LR
    subgraph "Natural Language Logic"
        LLM["LLM Context Window Limits"]
        RobotsRules["Robots.txt Exclusion Rules"]
        Hardware["Hardware Constraints"]
    end

    subgraph "Code Entity Space"
        Utils_Chunk["chunk_documents()"]
        Utils_Merge["merge_chunks()"]
        Utils_Robots["RobotsParser.can_fetch()"]
        Model_Mem["get_available_memory()"]
        Model_Batch["calculate_batch_size()"]
    end

    LLM -.-> Utils_Chunk
    LLM -.-> Utils_Merge
    RobotsRules -.-> Utils_Robots
    Hardware -.-> Model_Mem
    Hardware -.-> Model_Batch
```

- **Extraction Strategies:** Use `chunk_documents`, `merge_chunks`, and `sanitize_html` for processing content before LLM submission. [crawl4ai/extraction_strategy.py:21-28]()
- **Chunking Strategies:** Use `load_nltk_punkt` from `model_loader.py` for NLP-based sentence splitting. [crawl4ai/chunking_strategy.py:5]()
- **Model Loader:** Uses `get_available_memory` and `calculate_batch_size` to optimize GPU/CPU usage. [crawl4ai/model_loader.py:13-41]()

**Sources:** [crawl4ai/utils.py:1-161](), [crawl4ai/model_loader.py:13-41](), [crawl4ai/extraction_strategy.py:20-28](), [crawl4ai/chunking_strategy.py:5]()

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/async_logger.py](crawl4ai/async_logger.py)
- [crawl4ai/cli.py](crawl4ai/cli.py)
- [crawl4ai/content_filter_strategy.py](crawl4ai/content_filter_strategy.py)
- [crawl4ai/crawlers/google_search/crawler.py](crawl4ai/crawlers/google_search/crawler.py)
- [crawl4ai/hub.py](crawl4ai/hub.py)
- [docs/examples/llm_markdown_generator.py](docs/examples/llm_markdown_generator.py)
- [docs/md_v2/core/fit-markdown.md](docs/md_v2/core/fit-markdown.md)
- [docs/md_v2/core/markdown-generation.md](docs/md_v2/core/markdown-generation.md)
- [docs/md_v2/core/simple-crawling.md](docs/md_v2/core/simple-crawling.md)
- [tests/hub/test_simple.py](tests/hub/test_simple.py)
- [tests/loggers/test_logger.py](tests/loggers/test_logger.py)
- [tests/test_async_logger_stderr.py](tests/test_async_logger_stderr.py)
- [tests/test_issue_1213_bm25_dedup.py](tests/test_issue_1213_bm25_dedup.py)
- [tests/test_issue_1370_1818_1762_1509.py](tests/test_issue_1370_1818_1762_1509.py)

</details>



The Logging System provides centralized, structured logging capabilities across all Crawl4AI components. It supports both console output with rich formatting (colors, icons, boxes) and file-based logging with configurable verbosity levels and tag-based categorization. This system is implemented through the `AsyncLogger` class and integrates with all major components including crawlers, database managers, and browser managers.

---

## Architecture Overview

The logging system is built around an abstract base class (`AsyncLoggerBase`) with a concrete implementation (`AsyncLogger`) that provides rich console output via the Rich library and optional file logging. Each major component receives a logger instance during initialization and uses it for structured, categorized output.

### Logger Class Hierarchy

```mermaid
graph TB
    subgraph "Code Entity Space"
        ABC["ABC"]
        AsyncLoggerBase["AsyncLoggerBase<br/>(crawl4ai/async_logger.py)"]
        AsyncLogger["AsyncLogger<br/>(crawl4ai/async_logger.py)"]
        
        ABC --> AsyncLoggerBase
        AsyncLoggerBase --> AsyncLogger
        
        AsyncLoggerBase --> |"defines"| debug["debug()"]
        AsyncLoggerBase --> |"defines"| info["info()"]
        AsyncLoggerBase --> |"defines"| success["success()"]
        AsyncLoggerBase --> |"defines"| warning["warning()"]
        AsyncLoggerBase --> |"defines"| error["error()"]
        AsyncLoggerBase --> |"defines"| url_status["url_status()"]
        AsyncLoggerBase --> |"defines"| error_status["error_status()"]
        
        AsyncLogger --> |"implements"| _log["_log()<br/>(Core Formatter)"]
        AsyncLogger --> |"uses"| Console["rich.console.Console"]
        AsyncLogger --> |"writes to"| LogFile["log_file<br/>(Optional File Path)"]
    end

    subgraph "Natural Language Space"
        "Abstract Interface" --- AsyncLoggerBase
        "Concrete Logger" --- AsyncLogger
        "Console Output" --- Console
        "Persistent Logs" --- LogFile
    end
```

**Sources:** [crawl4ai/async_logger.py:50-79](), [crawl4ai/async_logger.py:80-112]()

### Component Integration

```mermaid
graph TB
    subgraph "Code Entity Space"
        AsyncWebCrawler["AsyncWebCrawler<br/>(crawl4ai/async_webcrawler.py)"]
        AsyncPlaywrightCrawlerStrategy["AsyncPlaywrightCrawlerStrategy<br/>(crawl4ai/async_crawler_strategy.py)"]
        RelevantContentFilter["RelevantContentFilter<br/>(crawl4ai/content_filter_strategy.py)"]
        BaseCrawler["BaseCrawler<br/>(crawl4ai/hub.py)"]
        BrowserProfiler["BrowserProfiler<br/>(crawl4ai/browser_profiler.py)"]
        
        Logger["AsyncLogger instance"]
        
        AsyncWebCrawler --> |"self.logger"| Logger
        AsyncPlaywrightCrawlerStrategy --> |"self.logger"| Logger
        RelevantContentFilter --> |"self.logger"| Logger
        BaseCrawler --> |"self.logger"| Logger
        BrowserProfiler --> |"self.logger"| Logger
    end

    subgraph "Natural Language Space"
        "Main Crawler" --- AsyncWebCrawler
        "Crawl Engine" --- AsyncPlaywrightCrawlerStrategy
        "Content Filtering" --- RelevantContentFilter
        "Hub Base Class" --- BaseCrawler
        "Profile Utility" --- BrowserProfiler
    end
```

**Sources:** [crawl4ai/content_filter_strategy.py:33-41](), [crawl4ai/hub.py:12-14](), [crawl4ai/async_logger.py:80-112]()

---

## Core Classes and Enums

### LogLevel Enum

Defines hierarchical log levels for filtering messages. The logger only outputs messages where the level value is greater than or equal to the configured `log_level` [crawl4ai/async_logger.py:205-206]().

| Level | Value | Use Case |
|-------|-------|----------|
| `DEFAULT` | 0 | Base level |
| `DEBUG` | 1 | Detailed debugging information |
| `INFO` | 2 | General informational messages |
| `SUCCESS` | 3 | Success confirmations |
| `WARNING` | 4 | Warning messages |
| `ERROR` | 5 | Error messages |
| `CRITICAL` | 6 | Critical failures |
| `ALERT` | 7 | Alert notifications |
| `NOTICE` | 8 | Notice messages |
| `EXCEPTION` | 9 | Exception details |
| `FATAL` | 10 | Fatal errors |

**Sources:** [crawl4ai/async_logger.py:13-24]()

### LogColor Enum

Pre-defined color constants mapping to Rich color strings [crawl4ai/async_logger.py:30-47]().

```python
class LogColor(str, Enum):
    DEBUG = "bright_black"
    INFO = "cyan"
    SUCCESS = "green"
    WARNING = "yellow"
    ERROR = "red"
    # Additional semantic colors...
```

**Sources:** [crawl4ai/async_logger.py:30-47]()

---

## AsyncLogger Implementation

### Initialization and Configuration

The `AsyncLogger` class is initialized with parameters controlling output stream, verbosity, and formatting [crawl4ai/async_logger.py:114-138]().

```python
AsyncLogger(
    log_file: Optional[str] = None,          # Path for persistent logging
    log_level: LogLevel = LogLevel.DEBUG,    # Filter threshold
    tag_width: int = 10,                     # Alignment for tags
    icons: Optional[Dict[str, str]] = None,  # Custom icon map
    colors: Optional[Dict[LogLevel, LogColor]] = None,
    verbose: bool = True,                    # Toggle console output
    console: Optional[Console] = None        # Custom Rich Console instance
)
```

**Output Stream Safety (MCP Support):**
By default, `AsyncLogger` initializes its `Console` to write to `stderr` [crawl4ai/async_logger.py:151](). This prevents log messages from corrupting `stdout`-based communication protocols, such as the Model Context Protocol (MCP) [tests/test_async_logger_stderr.py:50-68]().

**Default Icons Map:**
The system uses a set of default icons to visually categorize logs [crawl4ai/async_logger.py:86-104](). For example, `INIT` uses `→`, `FETCH` uses `↓`, and `ERROR` uses `×`.

**Sources:** [crawl4ai/async_logger.py:86-104](), [crawl4ai/async_logger.py:114-151](), [tests/test_async_logger_stderr.py:50-68]()

### Message Formatting System

The core logic resides in the `_log` method [crawl4ai/async_logger.py:182-192]().

1. **Level Filtering**: Compares current level against `self.log_level` [crawl4ai/async_logger.py:205-206]().
2. **Template Parsing**: Escapes brackets to avoid Rich formatting conflicts [crawl4ai/async_logger.py:209]().
3. **Parameter Injection**: Uses Python's `.format(**params)` to inject data [crawl4ai/async_logger.py:215]().
4. **Coloring & Boxing**: Applies specific colors to parameters [crawl4ai/async_logger.py:220-223]() and wraps designated parameters in boxes using `create_box_message` [crawl4ai/async_logger.py:226-230]().
5. **Output Dispatch**: 
   - **Console**: Uses `self.console.print()` if `verbose` is True [crawl4ai/async_logger.py:236-237]().
   - **File**: Calls `_write_to_file()` to append plain text to the log file [crawl4ai/async_logger.py:240-241]().

**Sources:** [crawl4ai/async_logger.py:182-242](), [crawl4ai/async_logger.py:205-215]()

---

## Specialized Logging Methods

### URL Status Logging

Used primarily in fetch operations to report the outcome. It handles URL shortening and status coloring [crawl4ai/async_logger.py:270-288]().

```python
def url_status(self, url: str, success: bool, timing: float, tag: str = "FETCH", url_length: int = 100):
    # Shortens URL and formats status message with success/failure colors
```

**Sources:** [crawl4ai/async_logger.py:270-288]()

### Error Status Logging

Provides a standardized way to log failures associated with specific URLs [crawl4ai/async_logger.py:290-296]().

```python
def error_status(self, url: str, error: str, tag: str = "ERROR", url_length: int = 100):
    # Formats error message with red text and appropriate icons
```

**Sources:** [crawl4ai/async_logger.py:290-296]()

---

## File Logging

When a `log_file` is provided during initialization, the logger automatically creates the directory if it doesn't exist [crawl4ai/async_logger.py:154-155]().

### File Output Format
The `_write_to_file` method strips Rich markup to ensure the log file contains clean, readable text with a high-precision timestamp [crawl4ai/async_logger.py:173-180]().

```python
# Implementation detail
text = Text.from_markup(message)
plain_text = text.plain
timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
# Writes: [timestamp] [TAG] message
```

**Sources:** [crawl4ai/async_logger.py:173-180]()

---

## Integration Patterns

### Content Filtering
The `RelevantContentFilter` and its subclasses (like `BM25ContentFilter` and `PruningContentFilter`) accept an `AsyncLogger` during initialization to log filtering progress and statistics [crawl4ai/content_filter_strategy.py:33-41]().

### Crawler Hub
The `BaseCrawler` class in the hub system initializes a standard Python logger for subclasses, ensuring that even custom search crawlers (like `GoogleSearchCrawler`) have consistent logging infrastructure [crawl4ai/hub.py:12-14]().

### CLI Verbosity
The Crawl4AI CLI uses a `verbose` flag to control the amount of detail output during crawling, which is passed directly to the `AsyncWebCrawler` and its internal logger [crawl4ai/cli.py:152-163]().

**Sources:** [crawl4ai/content_filter_strategy.py:33-41](), [crawl4ai/hub.py:12-14](), [crawl4ai/cli.py:152-163]()

---

## Utility Integration

The logging system frequently uses `create_box_message` from `utils.py` to highlight significant events [crawl4ai/async_logger.py:10]().

```mermaid
graph LR
    subgraph "crawl4ai/utils.py"
        BoxFn["create_box_message()"]
    end
    
    subgraph "crawl4ai/async_logger.py"
        LogMethod["_log()"]
    end
    
    LogMethod --> |"if boxes parameter provided"| BoxFn
```

**Sources:** [crawl4ai/async_logger.py:10](), [crawl4ai/async_logger.py:226-230]()

---

# Page: PDF Processing

# PDF Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/processors/pdf/__init__.py](crawl4ai/processors/pdf/__init__.py)
- [crawl4ai/processors/pdf/processor.py](crawl4ai/processors/pdf/processor.py)
- [tests/check_dependencies.py](tests/check_dependencies.py)

</details>



The PDF processing module in Crawl4AI provides a specialized pipeline for ingesting, parsing, and converting PDF documents into LLM-friendly formats like Markdown and structured HTML. It utilizes a strategy-based architecture to handle both local and remote PDF files with support for image extraction, metadata retrieval, and parallel page processing.

## Architecture Overview

PDF processing is integrated into the core crawling pipeline through specialized strategies that satisfy the `AsyncCrawlerStrategy` and `ContentScrapingStrategy` interfaces.

### Key Components

| Class | Role |
|-------|------|
| `PDFCrawlerStrategy` | A lightweight crawler strategy that identifies PDF content and passes it to the scraper. |
| `PDFContentScrapingStrategy` | Manages the lifecycle of PDF processing, including downloading remote files and cleaning up temporary resources. |
| `PDFProcessorStrategy` | An abstract base class defining the interface for PDF parsing engines. |
| `NaivePDFProcessorStrategy` | The default implementation using `pypdf` for text, link, and image extraction. |
| `PDFMetadata` | A data class containing document information (title, author, size, etc.). |

### Data Flow Diagram

The following diagram illustrates how a PDF URL is transformed into a `ScrapingResult`.

**PDF Processing Pipeline**
```mermaid
graph TD
    URL["URL (Local or Remote)"] --> PCS["PDFContentScrapingStrategy"]
    PCS -->|Download if Remote| TMP["Temporary .pdf File"]
    TMP --> NPPS["NaivePDFProcessorStrategy"]
    NPPS -->|Batch/Parallel| PB["process_batch()"]
    PB -->|Page 1..N| PP["_process_page()"]
    PP -->|Extract| TXT["Raw Text"]
    PP -->|Extract| IMG["Images (Base64/Local)"]
    PP -->|Extract| LNK["Hyperlinks"]
    TXT --> HTML["Cleaned HTML & Markdown"]
    HTML --> SR["ScrapingResult"]
    IMG --> SR
    LNK --> SR
```
Sources: [crawl4ai/processors/pdf/__init__.py:10-140](), [crawl4ai/processors/pdf/processor.py:57-124]()

## PDF Processor Strategy

The `PDFProcessorStrategy` is an abstract base class [crawl4ai/processors/pdf/processor.py:52-55]() that defines the contract for any PDF parsing engine.

### NaivePDFProcessorStrategy
The `NaivePDFProcessorStrategy` is the primary implementation. It supports:
- **Image Extraction**: Extracts images from PDF pages and can save them locally or return them as base64 strings [crawl4ai/processors/pdf/processor.py:58-73]().
- **Batch Processing**: Uses a `ThreadPoolExecutor` to process multiple pages in parallel, significantly improving performance for large documents [crawl4ai/processors/pdf/processor.py:124-188]().
- **Text Cleaning**: Utilizes utility functions like `clean_pdf_text` and `clean_pdf_text_to_html` to sanitize PDF text and convert it into valid HTML structures [crawl4ai/processors/pdf/processor.py:12-16]().

### Metadata Extraction
The processor automatically extracts document-level metadata into a `PDFMetadata` object [crawl4ai/processors/pdf/processor.py:25-34]():
- Title, Author, Producer
- Creation and Modification dates
- Page count and encryption status
- File size

## PDF Content Scraping

The `PDFContentScrapingStrategy` acts as the bridge between the raw PDF file and the Crawl4AI results system.

### Implementation Details
When `scrap` is called, the strategy performs the following steps:
1. **File Acquisition**: If the URL is remote, it downloads the file to a temporary location using `requests` with streaming support [crawl4ai/processors/pdf/__init__.py:141-177]().
2. **Processing**: It invokes `process_batch` on the `pdf_processor` [crawl4ai/processors/pdf/__init__.py:88]().
3. **HTML Construction**: It wraps extracted page content into a structured HTML format, where each page is contained in a `div` with `class="pdf-page"` and `data-page` attributes [crawl4ai/processors/pdf/__init__.py:91-99]().
4. **Media and Link Mapping**: It aggregates images and links across all pages, ensuring each item is tagged with its corresponding page number [crawl4ai/processors/pdf/__init__.py:101-116]().
5. **Cleanup**: Automatically deletes temporary PDF files after processing is complete [crawl4ai/processors/pdf/__init__.py:127-134]().

**Entity Mapping: Code to System**
```mermaid
graph LR
    subgraph "Natural Language Space"
        PDF["PDF Document"]
        MD["Markdown Output"]
        META["Document Info"]
    end

    subgraph "Code Entity Space"
        PDF -->|Processed by| NPPS["NaivePDFProcessorStrategy"]
        NPPS -->|Generates| PP["PDFPage"]
        PP -->|Contains| PHTML["PDFPage.html"]
        PHTML -->|Converted to| MD
        NPPS -->|Extracts| PMETA["PDFMetadata"]
        PMETA -->|Maps to| META
    end
```
Sources: [crawl4ai/processors/pdf/processor.py:25-50](), [crawl4ai/processors/pdf/__init__.py:91-124]()

## Dependency Management

PDF processing requires the `pypdf` library. Crawl4AI manages this as an optional dependency. The `NaivePDFProcessorStrategy` checks for the presence of `pypdf` during initialization and method execution to provide clear error messages if the requirement is missing [crawl4ai/processors/pdf/processor.py:61-64](), [crawl4ai/processors/pdf/processor.py:77-80]().

**Dependency Check Logic**
```mermaid
graph TD
    INIT["NaivePDFProcessorStrategy.__init__"] --> CHECK{"Check pypdf"}
    CHECK -->|Missing| ERR["Raise ImportError: pip install crawl4ai[pdf]"]
    CHECK -->|Found| OK["Continue Initialization"]
```
Sources: [crawl4ai/processors/pdf/processor.py:61-64](), [tests/check_dependencies.py:74-76]()

## Configuration Parameters

The `NaivePDFProcessorStrategy` accepts several parameters to tune extraction behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `extract_images` | `bool` | `True` | Whether to attempt image extraction. |
| `save_images_locally` | `bool` | `False` | Save images to disk instead of returning base64. |
| `image_save_dir` | `Path` | `None` | Target directory for extracted images. |
| `batch_size` | `int` | `4` | Number of pages to process concurrently. |
| `image_dpi` | `int` | `144` | DPI for image rendering. |
| `image_quality` | `int` | `85` | Quality setting for extracted JPEGs/PNGs. |

Sources: [crawl4ai/processors/pdf/processor.py:58-73]()

## Usage Example

To use the PDF processing capabilities, the `PDFContentScrapingStrategy` is typically passed to the crawler or used within a specialized workflow.

```python
from crawl4ai.processors.pdf import PDFContentScrapingStrategy
from crawl4ai.async_logger import AsyncLogger

# Initialize the strategy
pdf_strategy = PDFContentScrapingStrategy(
    extract_images=True,
    batch_size=8,
    save_images_locally=True,
    image_save_dir="./output/images"
)

# The strategy can then be used to scrap a PDF URL
# result = await pdf_strategy.ascrap("https://example.com/report.pdf", "")
```
Sources: [crawl4ai/processors/pdf/__init__.py:47-68](), [crawl4ai/processors/pdf/__init__.py:136-138]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/browser_profiler.py](crawl4ai/browser_profiler.py)
- [docs/examples/assets/basic.png](docs/examples/assets/basic.png)
- [docs/examples/assets/css_js.png](docs/examples/assets/css_js.png)
- [docs/examples/assets/css_selector.png](docs/examples/assets/css_selector.png)
- [docs/examples/assets/semantic_extraction_cosine.png](docs/examples/assets/semantic_extraction_cosine.png)
- [docs/examples/assets/semantic_extraction_llm.png](docs/examples/assets/semantic_extraction_llm.png)
- [docs/examples/crypto_analysis_example.py](docs/examples/crypto_analysis_example.py)
- [docs/examples/docker/demo_docker_api.py](docs/examples/docker/demo_docker_api.py)
- [docs/examples/hello_world.py](docs/examples/hello_world.py)
- [docs/examples/rest_call.py](docs/examples/rest_call.py)
- [docs/examples/session_id_example.py](docs/examples/session_id_example.py)
- [tests/browser/test_profiles.py](tests/browser/test_profiles.py)
- [tests/profiler/test_keyboard_handle.py](tests/profiler/test_keyboard_handle.py)

</details>



This page provides practical code examples demonstrating common Crawl4AI usage patterns. Each example includes working code snippets you can adapt for your own projects.

**What You'll Learn:**
- Basic single-page and multi-page crawling patterns.
- LLM-powered structured data extraction with different providers.
- Batch processing with concurrency control and rate limiting.
- Docker API integration for distributed crawling.
- Advanced patterns including deep crawling, session management, and hooks.

For architectural details about the crawler system, see [Core Architecture](#2). For configuration reference, see [Configuration System](#2.3).

---

## Basic Crawling Examples

### Minimal Crawl
The simplest way to crawl a single URL and extract markdown content using `AsyncWebCrawler`.

```python
import asyncio
from crawl4ai import AsyncWebCrawler

async def main():
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(
            url="https://www.helloworld.org",
            bypass_cache=True
        )
        print(result.markdown.raw_markdown[:500])  # First 500 characters

asyncio.run(main())
```
**Sources:** [docs/examples/hello_world.py:12-26](), [crawl4ai/async_crawler.py:228-232]()

### Crawl with Browser Configuration
Control browser behavior with `BrowserConfig`, such as headless mode or specific viewport sizes.

```python
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig

async def configured_crawl():
    browser_config = BrowserConfig(headless=False, verbose=True)
    crawler_config = CrawlerRunConfig(bypass_cache=True)

    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(
            url="https://www.helloworld.org", 
            config=crawler_config
        )
        print(result.markdown.raw_markdown[:500])
```
**Sources:** [docs/examples/hello_world.py:13-26](), [crawl4ai/async_configs.py:12-40]()

### Content Cleaning and Filtering
Exclude specific tags and use the `PruningContentFilter` to get "fit" markdown (relevant content only).

```python
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, DefaultMarkdownGenerator, PruningContentFilter

async def clean_content():
    crawler_config = CrawlerRunConfig(
        markdown_generator=DefaultMarkdownGenerator(
            content_filter=PruningContentFilter()
        ),
    )
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(
            url="https://www.helloworld.org",
            config=crawler_config,
        )
        print(f"Fit Markdown Length: {len(result.markdown.fit_markdown)}")
```
**Sources:** [docs/examples/hello_world.py:18-25](), [crawl4ai/markdown_generation_strategy.py:136-155]()

For more basic examples including screenshots and CSS selectors, see [Basic Crawling Examples](#12.1).

---

## LLM Extraction Examples

### LLM-Powered Extraction Strategy
Extract structured data using an LLM by providing a provider and instructions.

```python
import os
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
from crawl4ai.extraction_strategy import LLMExtractionStrategy

async def extract_financial_news():
    config = CrawlerRunConfig(
        extraction_strategy=LLMExtractionStrategy(
            provider="groq/llama3-8b-8192",
            api_token=os.environ.get("GROQ_API_KEY"),
            instruction="I am interested in only financial news, and translate them in French."
        )
    )
    
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(
            url="https://www.nbcnews.com/business",
            config=config
        )
        print(result.extracted_content)
```
**Sources:** [docs/examples/rest_call.py:44-54](), [crawl4ai/extraction_strategy.py:465-490]()

### Financial Market Analysis Example
Advanced usage involving complex data cleaning and metric calculation from extracted tables.

```python
# Conceptualized from crypto_analysis_example.py
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, LXMLWebScrapingStrategy

async def analyze_crypto():
    config = CrawlerRunConfig(
        scraping_strategy=LXMLWebScrapingStrategy()
    )
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(url="https://coinmarketcap.com/", config=config)
        # Process result.extracted_content using Pandas
```
**Sources:** [docs/examples/crypto_analysis_example.py:24-32](), [docs/examples/crypto_analysis_example.py:50-90]()

For detailed LLM extraction patterns across different providers, see [LLM Extraction Examples](#12.2).

---

## Multi-URL Patterns

### Batch Crawling with arun_many
Crawl multiple URLs concurrently. The system manages browser instances and concurrency via dispatchers.

```python
async def batch_crawl():
    urls = ["https://example.com", "https://httpbin.org/html"]
    
    async with AsyncWebCrawler() as crawler:
        results = await crawler.arun_many(urls=urls)
        for result in results:
            print(f"URL: {result.url}, Success: {result.success}")
```
**Sources:** [crawl4ai/async_crawler.py:521-540](), [docs/examples/docker/demo_docker_api.py:24-25]()

**System to Code Entity Mapping: Multi-URL Dispatch**

Title: Multi-URL Execution Pipeline
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserRequest["'Crawl multiple URLs'"]
        ResourceMgmt["'Optimize memory usage'"]
    end

    subgraph "Code_Entity_Space"
        Crawler["AsyncWebCrawler"]
        Many["arun_many()"]
        Dispatcher["BaseDispatcher"]
        MemoryDispatcher["MemoryAdaptiveDispatcher"]
        Semaphore["SemaphoreDispatcher"]
    end

    UserRequest --> Many
    Many --> Dispatcher
    Dispatcher --> MemoryDispatcher
    Dispatcher --> Semaphore
    ResourceMgmt --> MemoryDispatcher
```
**Sources:** [crawl4ai/async_crawler.py:521-540](), [crawl4ai/async_dispatcher.py:22-45]()

For more on streaming and rate limiting, see [Multi-URL Patterns](#12.3).

---

## Docker API Usage

Crawl4AI can be deployed as a service and interacted with via REST API.

### REST API POST Request
Example of using the standard `requests` library to interact with a Crawl4AI Docker instance.

```python
import requests, base64

data = {
    "urls": ["https://www.nbcnews.com/business"],
    "screenshot": True,
}

response = requests.post("http://localhost:11235/crawl", json=data)
result = response.json()["results"][0]
```
**Sources:** [docs/examples/rest_call.py:1-9](), [docs/examples/docker/demo_docker_api.py:21-22]()

For details on job queues and webhooks, see [Docker API Usage](#12.4).

---

## Advanced Patterns

### Session Management
Reuse the same browser page and context for multiple steps using `session_id`.

```python
async def session_workflow():
    async with AsyncWebCrawler() as crawler:
        config = CrawlerRunConfig(session_id="my_session")
        
        # Step 1: Initial Load
        await crawler.arun(url="https://example.com", config=config)
        
        # Step 2: Execute JS in same session
        js_config = config.clone(js_code=["window.scrollTo(0, document.body.scrollHeight)"])
        result = await crawler.arun(url="https://example.com", config=js_config)
```
**Sources:** [docs/examples/session_id_example.py:13-32](), [crawl4ai/async_crawler.py:355-365]()

### Browser Profile Management
Use `BrowserProfiler` to create, list, and delete persistent browser profiles for authenticated crawling.

```python
from crawl4ai import BrowserProfiler

async def manage_profiles():
    profiler = BrowserProfiler()
    profiles = profiler.list_profiles()
    # profiler.create_profile(name="social_media_login")
```
**Sources:** [crawl4ai/browser_profiler.py:134-168](), [tests/browser/test_profiles.py:26-48]()

**System to Code Entity Mapping: Profile & Browser Lifecycle**

Title: Identity-Based Crawling Entities
```mermaid
graph LR
    subgraph "Identity_Management"
        P1["BrowserProfiler"]
        P2["ShrinkLevel"]
    end

    subgraph "Browser_Execution"
        B1["BrowserConfig"]
        B2["ManagedBrowser"]
        B3["BrowserManager"]
    end

    P1 -->|Provides Path| B1
    B1 --> B3
    B3 --> B2
```
**Sources:** [crawl4ai/browser_profiler.py:134-168](), [crawl4ai/browser_manager.py:18-35](), [crawl4ai/async_configs.py:12-40]()

For more complex workflows, see [Advanced Patterns](#12.5).

---

# Page: Basic Crawling Examples

# Basic Crawling Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/browser_profiler.py](crawl4ai/browser_profiler.py)
- [docs/examples/async_webcrawler_multiple_urls_example.py](docs/examples/async_webcrawler_multiple_urls_example.py)
- [docs/examples/crawlai_vs_firecrawl.py](docs/examples/crawlai_vs_firecrawl.py)
- [docs/examples/crypto_analysis_example.py](docs/examples/crypto_analysis_example.py)
- [docs/examples/docker/demo_docker_api.py](docs/examples/docker/demo_docker_api.py)
- [docs/examples/hello_world.py](docs/examples/hello_world.py)
- [docs/examples/language_support_example.py](docs/examples/language_support_example.py)
- [docs/examples/serp_api_project_11_feb.py](docs/examples/serp_api_project_11_feb.py)
- [docs/examples/session_id_example.py](docs/examples/session_id_example.py)
- [tests/async/test_basic_crawling.py](tests/async/test_basic_crawling.py)
- [tests/async/test_screenshot.py](tests/async/test_screenshot.py)
- [tests/browser/test_profiles.py](tests/browser/test_profiles.py)
- [tests/profiler/test_keyboard_handle.py](tests/profiler/test_keyboard_handle.py)

</details>



This page demonstrates fundamental web crawling patterns using Crawl4AI's Python SDK. It covers single-URL crawling, basic configuration, and essential features like screenshots, markdown generation, and CSS selection. These examples use asynchronous patterns with `AsyncWebCrawler` and minimal configuration.

For multi-URL crawling patterns, see [Multi-URL Patterns](#12.3). For LLM-powered extraction, see [LLM Extraction Examples](#12.2). For production deployment, see [Docker API Usage](#12.4).

---

## Prerequisites

Install Crawl4AI and set up the browser:

```bash
pip install crawl4ai
crawl4ai-setup
```

Basic imports for all examples:

```python
import asyncio
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
```

**Sources:** [docs/examples/hello_world.py:1-9](), [docs/examples/async_webcrawler_multiple_urls_example.py:10-11]()

---

## Core Crawling Workflow

The following diagram illustrates how a basic crawl request flows through Crawl4AI's architecture, bridging Natural Language intent to Code Entities:

### Workflow Mapping: Intent to Code

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'I want to crawl a URL'"]
        ConfigIntent["'Set browser and run options'"]
    end

    subgraph "Code Entity Space"
        AsyncWebCrawler["AsyncWebCrawler Class<br/>crawl4ai/async_webcrawler.py"]
        BrowserConfig["BrowserConfig Class<br/>crawl4ai/async_configs.py"]
        CrawlerRunConfig["CrawlerRunConfig Class<br/>crawl4ai/async_configs.py"]
        
        arun["arun() Method<br/>crawl4ai/async_webcrawler.py"]
        
        Strategy["AsyncPlaywrightCrawlerStrategy<br/>crawl4ai/async_crawler_strategy.py"]
        Scraper["LXMLWebScrapingStrategy<br/>crawl4ai/web_scraping_strategy.py"]
        Result["CrawlResult Class<br/>crawl4ai/models.py"]
    end

    UserIntent --> AsyncWebCrawler
    ConfigIntent --> BrowserConfig
    ConfigIntent --> CrawlerRunConfig
    
    AsyncWebCrawler -.-> arun
    BrowserConfig --> AsyncWebCrawler
    CrawlerRunConfig --> arun
    
    arun --> Strategy
    Strategy --> Scraper
    Scraper --> Result
```

**Sources:** [crawl4ai/async_webcrawler.py:1-20](), [docs/examples/hello_world.py:12-26]()

---

## Pattern 1: Simple Crawl

The most basic crawling pattern retrieves page content as markdown. By default, Crawl4AI uses caching; `bypass_cache=True` (legacy) or `CacheMode.BYPASS` ensures a fresh crawl.

```python
async def simple_crawl():
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(
            url="https://www.nbcnews.com/business",
            bypass_cache=True
        )
        print(result.markdown.raw_markdown[:500])
```

### Configuration Parameters

| Component | Parameter | Default | Purpose |
|-----------|-----------|---------|---------|
| `BrowserConfig` | `headless` | `True` | Run browser visibly or invisibly [docs/examples/hello_world.py:14]() |
| `BrowserConfig` | `verbose` | `False` | Enable detailed logging [docs/examples/hello_world.py:15]() |
| `CrawlerRunConfig` | `cache_mode` | `CacheMode.ENABLED` | Cache behavior control [docs/examples/serp_api_project_11_feb.py:36]() |

**Example with explicit configuration:**

```python
async def configured_crawl():
    browser_config = BrowserConfig(headless=True, verbose=True)
    crawler_config = CrawlerRunConfig(cache_mode=CacheMode.BYPASS)
    
    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(
            url="https://www.nbcnews.com/business",
            config=crawler_config
        )
        print(f"Success: {result.success}")
```

**Sources:** [docs/examples/hello_world.py:12-26](), [tests/async/test_basic_crawling.py:16-25]()

---

## Pattern 2: Screenshot Capture

Capture full-page screenshots during crawling. The result contains the screenshot as a base64 encoded string.

```python
async def capture_screenshot():
    browser_config = BrowserConfig(headless=True)
    crawler_config = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        screenshot=True
    )
    
    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(
            url="https://example.com",
            config=crawler_config
        )
        
        if result.success and result.screenshot:
            import base64
            screenshot_data = base64.b64decode(result.screenshot)
            with open("screenshot.png", "wb") as f:
                f.write(screenshot_data)
```

**Sources:** [tests/async/test_screenshot.py:16-28](), [docs/examples/docker/demo_docker_api.py:99-100]()

---

## Pattern 3: CSS Selector Filtering

Extract specific page sections using CSS selectors. This significantly reduces the size of the returned markdown and HTML by focusing only on relevant nodes.

```python
async def css_selector_crawl():
    browser_config = BrowserConfig(headless=True)
    crawler_config = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        css_selector=".wide-tease-item__description"
    )
    
    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(
            url="https://www.nbcnews.com/business",
            config=crawler_config
        )
        print(f"Filtered markdown: {result.markdown[:500]}")
```

### CSS Selector Implementation Mapping

```mermaid
graph TD
    subgraph "Natural Language Intent"
        SelectorGoal["'I only want the article body'"]
    end

    subgraph "Code Entities"
        RunConfig["CrawlerRunConfig(css_selector='.article')<br/>crawl4ai/async_configs.py"]
        LXMLStrategy["LXMLWebScrapingStrategy<br/>crawl4ai/web_scraping_strategy.py"]
        CrawlResult["CrawlResult.markdown<br/>crawl4ai/models.py"]
    end

    SelectorGoal --> RunConfig
    RunConfig --> LXMLStrategy
    LXMLStrategy --> CrawlResult
```

**Sources:** [docs/examples/serp_api_project_11_feb.py:103](), [docs/examples/crypto_analysis_example.py:24-30]()

---

## Pattern 4: JavaScript Execution

Execute custom JavaScript before content extraction. This is useful for clicking "Load More" buttons or interacting with dynamic elements.

```python
async def javascript_execution():
    js_code = "const loadMoreButton = Array.from(document.querySelectorAll('button')).find(button => button.textContent.includes('Load More')); loadMoreButton && loadMoreButton.click();"
    
    async with AsyncWebCrawler(verbose=True) as crawler:
        result = await crawler.arun(
            url="https://www.nbcnews.com/business",
            js_code=js_code,
            wait_for="article.tease-card:nth-child(10)",
            bypass_cache=True
        )
```

**Sources:** [docs/examples/crawlai_vs_firecrawl.py:50-58](), [tests/async/test_basic_crawling.py:51-58]()

---

## Pattern 5: Markdown Generation

Control markdown output quality using `DefaultMarkdownGenerator` and `PruningContentFilter`. This allows you to differentiate between "raw" markdown and "fit" (cleaned) markdown.

```python
async def markdown_generation():
    from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator
    from crawl4ai.content_filter_strategy import PruningContentFilter
    
    crawler_config = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        markdown_generator=DefaultMarkdownGenerator(
            content_filter=PruningContentFilter(
                threshold=0.48,
                threshold_type="fixed"
            ),
            options={"ignore_links": True}
        )
    )
    
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(
            url="https://en.wikipedia.org/wiki/Apple",
            config=crawler_config
        )
        print(f"Fit markdown: {len(result.markdown.fit_markdown)} chars")
```

**Sources:** [docs/examples/hello_world.py:18-21](), [docs/examples/serp_api_project_11_feb.py:37-41]()

---

## Pattern 6: Media and Link Extraction

Crawl4AI automatically extracts and scores media and links. You can access internal and external links via the `CrawlResult` object.

```python
async def analysis_example():
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(
            url="https://www.nbcnews.com/business",
            bypass_cache=True
        )
        
        # Access results
        internal_links = result.links.get("internal", [])
        images = result.media.get("images", [])
        print(f"Found {len(internal_links)} internal links and {len(images)} images.")
```

**Sources:** [docs/examples/async_webcrawler_multiple_urls_example.py:38-46]()

---

## CrawlResult Object Overview

The `CrawlResult` object is the primary data structure returned by `arun`. It consolidates all extracted data into a single entity.

| Field | Type | Description |
|-------|------|-------------|
| `success` | `bool` | Whether the crawl succeeded [tests/async/test_basic_crawling.py:20]() |
| `url` | `str` | The final URL crawled [tests/async/test_basic_crawling.py:21]() |
| `markdown` | `MarkdownGenerationResult` | Contains `raw_markdown` and `fit_markdown` [docs/examples/hello_world.py:26]() |
| `media` | `Dict` | Extracted images, videos, and audio [docs/examples/async_webcrawler_multiple_urls_example.py:46]() |
| `links` | `Dict` | Categorized internal and external links [docs/examples/async_webcrawler_multiple_urls_example.py:44]() |
| `screenshot` | `str` | Base64 encoded screenshot string [tests/async/test_screenshot.py:22]() |

**Sources:** [docs/examples/hello_world.py:8](), [crawl4ai/async_webcrawler.py:23-25]()

---

# Page: LLM Extraction Examples

# LLM Extraction Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/prompts.py](crawl4ai/prompts.py)
- [docs/examples/llm_extraction_openai_pricing.py](docs/examples/llm_extraction_openai_pricing.py)
- [docs/md_v2/advanced/adaptive-strategies.md](docs/md_v2/advanced/adaptive-strategies.md)
- [docs/md_v2/api/strategies.md](docs/md_v2/api/strategies.md)
- [docs/md_v2/core/quickstart.md](docs/md_v2/core/quickstart.md)
- [docs/md_v2/extraction/llm-strategies.md](docs/md_v2/extraction/llm-strategies.md)
- [docs/md_v2/extraction/no-llm-strategies.md](docs/md_v2/extraction/no-llm-strategies.md)
- [tests/general/test_generate_schema_usage.py](tests/general/test_generate_schema_usage.py)
- [tests/test_source_sibling_selector.py](tests/test_source_sibling_selector.py)

</details>



This page provides practical examples of using LLM-based extraction strategies in Crawl4AI. LLM extraction leverages Large Language Models to intelligently extract structured data from web content without requiring precise CSS selectors or XPath expressions. The system processes markdown or HTML content through an LLM with a schema definition or specific instructions, returning structured JSON data.

For technical details about the `LLMExtractionStrategy` class and its configuration options, see [Content Extraction (5.1)]().

---

## When to Use LLM Extraction

LLM extraction is ideal when:

- Content structure varies significantly across pages or different sites.
- CSS selectors would be brittle, complex, or impossible to define. [docs/md_v2/extraction/llm-strategies.md:3-9]()
- Natural language understanding is required (e.g., sentiment analysis, categorization, summarization). [docs/md_v2/extraction/llm-strategies.md:13-17]()
- Content is unstructured text requiring semantic interpretation. [docs/md_v2/extraction/llm-strategies.md:15-17]()

---

## LLM Extraction Architecture

### Extraction Pipeline Flow

The flow begins with the `CrawlResult` containing markdown or HTML. The `LLMExtractionStrategy` uses `LLMConfig` to communicate with various providers via the LiteLLM library.

```mermaid
graph TB
    subgraph "Natural Language Space"
        CrawlResult["CrawlResult<br/>(markdown/HTML content)"]
        Instruction["Extraction Instructions"]
        Schema["Pydantic Schema<br/>or JSON Schema"]
    end

    subgraph "Code Entity Space"
        LLMExtractionStrategy["LLMExtractionStrategy<br/>crawl4ai.extraction_strategy"]
        LLMConfig["LLMConfig<br/>crawl4ai.types"]
        LiteLLM["LiteLLM Library<br/>(Multi-Provider Abstraction)"]
        
        OpenAI["OpenAI Provider"]
        Ollama["Ollama (Local)"]
        Anthropic["Anthropic Provider"]
    end
    
    CrawlResult --> LLMExtractionStrategy
    Instruction --> LLMExtractionStrategy
    Schema --> LLMExtractionStrategy
    
    LLMExtractionStrategy --> LLMConfig
    LLMConfig --> LiteLLM
    
    LiteLLM --> OpenAI
    LiteLLM --> Ollama
    LiteLLM --> Anthropic
    
    OpenAI --> JSON["Structured JSON Output"]
    Ollama --> JSON
    Anthropic --> JSON
```

**Sources:** [crawl4ai/extraction_strategy.py:11-36](), [docs/md_v2/extraction/llm-strategies.md:41-46](), [docs/examples/llm_extraction_openai_pricing.py:32-40]()

---

### Configuration Objects Mapping

This diagram maps the high-level configuration classes to their specific roles in the extraction process.

```mermaid
graph LR
    subgraph "System Configuration"
        CRC["CrawlerRunConfig<br/>(crawl4ai.models)"]
        BC["BrowserConfig<br/>(crawl4ai.models)"]
    end

    subgraph "Extraction Strategy"
        LES["LLMExtractionStrategy<br/>(extraction_strategy.py)"]
        LC["LLMConfig<br/>(types.py)"]
    end

    CRC -->|"extraction_strategy"| LES
    LES -->|"llm_config"| LC
    
    LC -->|"provider"| P["e.g., 'openai/gpt-4o'"]
    LES -->|"schema"| S["Pydantic.model_json_schema()"]
    LES -->|"extraction_type"| T["'schema' or 'block'"]
```

**Sources:** [docs/md_v2/extraction/llm-strategies.md:59-74](), [docs/examples/llm_extraction_openai_pricing.py:28-40]()

---

## Basic Schema-Based Extraction

### OpenAI Example

This example extracts pricing data into a structured Pydantic model using `gpt-4o`.

```python
from pydantic import BaseModel, Field
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, LLMConfig, BrowserConfig, CacheMode
from crawl4ai.extraction_strategy import LLMExtractionStrategy
import os

class OpenAIModelFee(BaseModel):
    model_name: str = Field(..., description="Name of the OpenAI model.")
    input_fee: str = Field(..., description="Fee for input token.")
    output_fee: str = Field(..., description="Fee for output token.")

async def main():
    config = CrawlerRunConfig(
        extraction_strategy=LLMExtractionStrategy(
            llm_config=LLMConfig(provider="openai/gpt-4o", api_token=os.getenv("OPENAI_API_KEY")),
            schema=OpenAIModelFee.model_json_schema(),
            extraction_type="schema",
            instruction="Extract all model names and fees from the content."
        ),
        cache_mode=CacheMode.BYPASS
    )

    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(url="https://openai.com/api/pricing/", config=config)
        print(result.extracted_content)
```

**Sources:** [docs/examples/llm_extraction_openai_pricing.py:9-46](), [docs/md_v2/extraction/llm-strategies.md:107-153]()

---

## Multi-Provider Examples

Crawl4AI is provider-agnostic via LiteLLM. You can switch models by changing the `provider` string in `LLMConfig`. [docs/md_v2/extraction/llm-strategies.md:21-35]()

| Provider | Format | Model Examples | API Key Variable |
|----------|--------|----------------|------------------|
| OpenAI | `openai/<model>` | `gpt-4o`, `gpt-4o-mini` | `OPENAI_API_KEY` |
| Anthropic | `anthropic/<model>` | `claude-3-5-sonnet` | `ANTHROPIC_API_KEY` |
| Google | `gemini/<model>` | `gemini-2.0-flash` | `GEMINI_API_KEY` |
| Ollama | `ollama/<model>` | `llama3.3`, `mistral` | Not required (local) |
| Groq | `groq/<model>` | `llama3-70b-8192` | `GROQ_API_KEY` |

**Sources:** [docs/md_v2/extraction/llm-strategies.md:25-35](), [docs/md_v2/core/quickstart.md:137-146]()

---

### Ollama (Local LLM) Example

For local extraction without API costs, use Ollama by specifying the `ollama/` prefix. No API token is required for local instances. [docs/md_v2/core/quickstart.md:143-146]()

```python
llm_strategy = LLMExtractionStrategy(
    llm_config=LLMConfig(provider="ollama/llama3.3"),
    schema=MySchema.model_json_schema(),
    extraction_type="schema",
    instruction="Extract data locally using Llama 3.3"
)
```

**Sources:** [docs/md_v2/extraction/llm-strategies.md:31-32](), [docs/md_v2/core/quickstart.md:143-146]()

---

## Extraction Types

### 1. Schema-Based (`"schema"`)
The model returns JSON strictly conforming to your Pydantic-generated schema. Recommended for production data pipelines where predictable structure is required. [docs/md_v2/extraction/llm-strategies.md:50-53]()

### 2. Block-Based (`"block"`)
The model returns semantically relevant blocks. The system uses prompts like `PROMPT_EXTRACT_BLOCKS` to identify logical breaks and assign semantic tags to each block. [crawl4ai/prompts.py:1-49](), [docs/md_v2/extraction/llm-strategies.md:51-51]()

---

## Advanced Configuration

### Token Usage Tracking
You can track token consumption using the `TokenUsage` model. The `LLMExtractionStrategy` provides a `show_usage()` method to print cumulative totals including prompt and completion tokens. [docs/md_v2/extraction/llm-strategies.md:73-74](), [tests/general/test_generate_schema_usage.py:123-143]()

### Input Format Selection
You can choose which part of the crawl result to send to the LLM via the `input_format` parameter: [docs/md_v2/extraction/llm-strategies.md:68-71]()
- `"markdown"`: Raw markdown (default).
- `"fit_markdown"`: Filtered markdown (requires a content filter like `PruningContentFilter`). [docs/md_v2/core/quickstart.md:94-95]()
- `"html"`: Cleaned HTML.

### Chunking and Overlap
For long pages exceeding LLM context windows, use `apply_chunking=True`. The system splits content based on `chunk_token_threshold` and `overlap_rate` to maintain context across boundaries. [docs/md_v2/extraction/llm-strategies.md:65-67](), [docs/md_v2/api/strategies.md:27-30]()

```python
strategy = LLMExtractionStrategy(
    llm_config=llm_config,
    apply_chunking=True,
    chunk_token_threshold=1200,
    overlap_rate=0.1, # 10% overlap
    # ...
)
```

**Sources:** [docs/md_v2/extraction/llm-strategies.md:78-90](), [docs/md_v2/api/strategies.md:27-30]()

---

## Performance and Best Practices

1. **Deterministic Output**: Set `temperature: 0.0` in `extra_args` to minimize hallucinations and ensure consistent extraction results. [docs/examples/llm_extraction_openai_pricing.py:24-24](), [docs/md_v2/extraction/llm-strategies.md:122-122]()
2. **Schema Generation**: For repeatable, high-performance extraction on structured pages, use `JsonCssExtractionStrategy.generate_schema()` to have an LLM create a CSS-based schema once, then use that schema for subsequent crawls without LLM costs. [docs/md_v2/core/quickstart.md:127-140]()
3. **Content Filtering**: Use `fit_markdown` as the `input_format` along with a `PruningContentFilter` to reduce the amount of noise sent to the LLM, saving tokens and improving extraction quality. [docs/md_v2/core/quickstart.md:104-111](), [docs/md_v2/extraction/llm-strategies.md:70-70]()
4. **Validation**: When using `"schema"` extraction, provide the result of `MyModel.model_json_schema()` to ensure the LLM has a clear definition of the target structure. [docs/md_v2/extraction/llm-strategies.md:115-115]()

**Sources:** [docs/md_v2/extraction/llm-strategies.md:107-153](), [docs/examples/llm_extraction_openai_pricing.py:28-40](), [docs/md_v2/core/quickstart.md:130-150]()

---

# Page: Multi-URL Patterns

# Multi-URL Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/async_dispatcher.py](crawl4ai/async_dispatcher.py)
- [deploy/docker/c4ai-doc-context.md](deploy/docker/c4ai-doc-context.md)
- [docs/examples/demo_multi_config_clean.py](docs/examples/demo_multi_config_clean.py)
- [docs/md_v2/advanced/multi-url-crawling.md](docs/md_v2/advanced/multi-url-crawling.md)
- [docs/md_v2/api/arun.md](docs/md_v2/api/arun.md)
- [docs/md_v2/api/arun_many.md](docs/md_v2/api/arun_many.md)
- [docs/md_v2/api/async-webcrawler.md](docs/md_v2/api/async-webcrawler.md)
- [docs/md_v2/api/crawl-result.md](docs/md_v2/api/crawl-result.md)
- [docs/md_v2/core/cache-modes.md](docs/md_v2/core/cache-modes.md)
- [docs/md_v2/core/local-files.md](docs/md_v2/core/local-files.md)
- [tests/test_memory_macos.py](tests/test_memory_macos.py)
- [tests/test_multi_config.py](tests/test_multi_config.py)

</details>



This page provides practical examples and patterns for crawling multiple URLs with `arun_many()`, focusing on URL-specific configurations, pattern matching, streaming modes, and dispatcher usage. These examples demonstrate how to efficiently process batches of URLs with different crawling strategies.

**Scope**: This page covers usage patterns and code examples. For implementation details, see [6.1 Dispatchers and Concurrency](6.1) and [6.4 URL Configuration Matching](6.4).

---

## 1. Basic Multi-URL Patterns

### 1.1 Simplest Batch Crawl

The most basic pattern applies a single configuration to all URLs. The `arun_many` method in `AsyncWebCrawler` handles the distribution of these URLs to the underlying dispatcher.

```python
import asyncio
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, CacheMode

async def basic_batch():
    # Single config for all URLs
    config = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        word_count_threshold=10
    )
    
    urls = [
        "https://example.com/page1",
        "https://example.com/page2",
        "https://example.com/page3"
    ]
    
    async with AsyncWebCrawler() as crawler:
        # Executes URLs in parallel using default dispatcher
        results = await crawler.arun_many(urls=urls, config=config)
        
        for result in results:
            if result.success:
                print(f"✓ {result.url} - {len(result.markdown)} chars")
```

**Pattern**: Single config, batch processing, wait for all results.
**When to use**: When all URLs need the same processing strategy and the list is small enough to fit results in memory.

Sources: [crawl4ai/async_webcrawler.py:1490-1510](), [docs/md_v2/api/arun_many.md:51-65]()

---

### 1.2 Streaming Pattern

Process results as they complete instead of waiting for the entire batch. This is enabled by setting `stream=True` in `CrawlerRunConfig`.

```python
async def streaming_batch():
    config = CrawlerRunConfig(
        stream=True,  # Enable streaming mode
        cache_mode=CacheMode.BYPASS
    )
    
    urls = ["https://site1.com", "https://site2.com", "https://site3.com"]
    
    async with AsyncWebCrawler() as crawler:
        # arun_many returns an AsyncGenerator when stream=True
        async for result in await crawler.arun_many(urls=urls, config=config):
            if result.success:
                print(f"Just completed: {result.url}")
                # Process immediately to keep memory footprint low
```

**Pattern**: Async iteration, immediate processing, memory efficient.
**Key difference**: `arun_many` checks the `stream` flag in the provided `CrawlerRunConfig` and returns an `AsyncGenerator` if true.

Sources: [crawl4ai/async_webcrawler.py:1545-1565](), [docs/md_v2/api/arun_many.md:67-84]()

---

## 2. URL-Specific Configuration Patterns

### 2.1 Pattern Matching System

The `arun_many` method can accept a list of `CrawlerRunConfig` objects. The `BaseDispatcher.select_config` method is responsible for picking the first config where `config.is_match(url)` returns `True`.

**URL Configuration Matching Flow**

```mermaid
graph TB
    URL["Incoming URL"]
    
    Config1["CrawlerRunConfig 1<br/>url_matcher: '*.pdf'"]
    Config2["CrawlerRunConfig 2<br/>url_matcher: '*/blog/*'"]
    ConfigDefault["Default CrawlerRunConfig<br/>no url_matcher"]
    
    Match1{{"BaseDispatcher.select_config<br/>calls config.is_match(url)"}}
    
    Use1["Execute Task with Config 1"]
    Use2["Execute Task with Config 2"]
    UseDefault["Execute Task with Default"]
    
    URL --> Match1
    Match1 -->|"Match Config 1"| Use1
    Match1 -->|"Match Config 2"| Use2
    Match1 -->|"No Match"| UseDefault
```

Sources: [crawl4ai/async_dispatcher.py:101-125](), [tests/test_multi_config.py:47-78]()

---

### 2.2 Advanced Matchers

`CrawlerRunConfig` supports glob-style strings or callables for its `url_matcher`. Matching can use `MatchMode.OR` (default) or `MatchMode.AND`.

```python
from crawl4ai import CrawlerRunConfig, MatchMode
from crawl4ai.processors.pdf import PDFContentScrapingStrategy

# Glob Pattern
pdf_config = CrawlerRunConfig(
    url_matcher="*.pdf",
    scraping_strategy=PDFContentScrapingStrategy()
)

# Lambda/Callable Matcher
api_config = CrawlerRunConfig(
    url_matcher=lambda url: 'api' in url or url.endswith('.json'),
    match_mode=MatchMode.OR
)

# Complex Multi-Condition Matcher
secure_docs = CrawlerRunConfig(
    url_matcher=[
        lambda url: url.startswith('https://'),
        "*.org/*"
    ],
    match_mode=MatchMode.AND # Must satisfy BOTH
)
```

Sources: [docs/examples/demo_multi_config_clean.py:65-148](), [tests/test_multi_config.py:16-41]()

---

## 3. Dispatcher Patterns

### 3.1 Memory-Adaptive Dispatcher (Default)

The `MemoryAdaptiveDispatcher` monitors system resources using `get_true_memory_usage_percent`. It pauses task dispatching if memory exceeds `memory_threshold_percent`. It includes a `critical_threshold_percent` (default 95%) and `recovery_threshold_percent` (default 85%) for finer control.

```python
from crawl4ai.async_dispatcher import MemoryAdaptiveDispatcher, RateLimiter

async def resource_smart_crawl(urls):
    # Intelligent throttling based on RAM
    dispatcher = MemoryAdaptiveDispatcher(
        memory_threshold_percent=80.0,
        critical_threshold_percent=95.0,
        max_session_permit=20, # Max concurrent browser contexts
        rate_limiter=RateLimiter(base_delay=(1.0, 3.0))
    )
    
    async with AsyncWebCrawler() as crawler:
        results = await crawler.arun_many(
            urls=urls,
            dispatcher=dispatcher
        )
```

**System to Code Association**

```mermaid
graph LR
    subgraph "Resource Monitoring"
        UTILS["utils.get_true_memory_usage_percent"]
    end
    
    subgraph "Code Entity: MemoryAdaptiveDispatcher"
        MON["_memory_monitor_task"]
        QUEUE["asyncio.PriorityQueue"]
        RL["RateLimiter.wait_if_needed"]
    end
    
    UTILS --> MON
    MON -->|"Update memory_pressure_mode"| QUEUE
    QUEUE -->|"Process Task"| RL
    RL -->|"Domain-based Wait"| EXEC["crawler.arun"]
```

Sources: [crawl4ai/async_dispatcher.py:148-200](), [crawl4ai/async_dispatcher.py:45-63](), [tests/test_memory_macos.py:23-26]()

---

### 3.2 Semaphore Dispatcher

The `SemaphoreDispatcher` provides a fixed concurrency model without adaptive memory monitoring. It relies on a simple `asyncio.Semaphore` to limit concurrent tasks.

```python
from crawl4ai.async_dispatcher import SemaphoreDispatcher

async def fixed_concurrency(urls):
    # Hard limit of 5 concurrent tasks
    dispatcher = SemaphoreDispatcher(semaphore_count=5)
    
    async with AsyncWebCrawler() as crawler:
        results = await crawler.arun_many(urls, dispatcher=dispatcher)
```

Sources: [docs/md_v2/api/arun_many.md:171-176](), [docs/md_v2/advanced/multi-url-crawling.md:188-200]()

---

## 4. Performance & Reliability Patterns

### 4.1 Rate Limiting with Exponential Backoff

The `RateLimiter` class handles `429` and `503` status codes by increasing delays for specific domains using exponential backoff with random jitter. It gradually reduces the delay on successful requests.

| Parameter | Role | Default |
|-----------|------|---------|
| `base_delay` | Random range for normal requests | `(1.0, 3.0)` |
| `max_delay` | Cap for exponential backoff | `60.0` |
| `rate_limit_codes` | Status codes triggering backoff | `[429, 503]` |

Sources: [crawl4ai/async_dispatcher.py:28-40](), [crawl4ai/async_dispatcher.py:65-85]()

### 4.2 Real-time Monitoring

The `CrawlerMonitor` can be attached to any dispatcher to provide visibility. It supports `DisplayMode.DETAILED` for individual task tracking and `DisplayMode.AGGREGATED` for summary statistics.

```python
from crawl4ai.async_dispatcher import CrawlerMonitor
from crawl4ai.models import DisplayMode

monitor = CrawlerMonitor(display_mode=DisplayMode.DETAILED)
dispatcher = MemoryAdaptiveDispatcher(monitor=monitor)
```

Sources: [docs/md_v2/advanced/multi-url-crawling.md:117-130](), [crawl4ai/async_dispatcher.py:127-135]()

---

## 5. Summary Table of Patterns

| Pattern | Implementation | Best For |
|---------|----------------|----------|
| **Batch** | `await arun_many(urls, config)` | Small sets of similar pages. |
| **Streaming** | `config.stream = True` | Large datasets; immediate processing. |
| **Adaptive** | `MemoryAdaptiveDispatcher` | High-load environments; preventing OOM. |
| **Polite** | `RateLimiter(base_delay=(2, 5))` | Avoiding IP bans and server stress. |
| **Heterogeneous** | `arun_many(urls, [conf1, conf2])` | Mixed content (PDFs, APIs, Blogs). |

Sources: [crawl4ai/async_webcrawler.py:1490-1565](), [crawl4ai/async_dispatcher.py:148-160](), [docs/md_v2/api/arun_many.md:100-151]()

---

# Page: Docker API Usage

# Docker API Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/cache_context.py](crawl4ai/cache_context.py)
- [crawl4ai/docker_client.py](crawl4ai/docker_client.py)
- [docs/examples/arun_vs_arun_many.py](docs/examples/arun_vs_arun_many.py)
- [docs/examples/docker_client_hooks_example.py](docs/examples/docker_client_hooks_example.py)
- [docs/examples/docker_config_obj.py](docs/examples/docker_config_obj.py)
- [docs/examples/docker_example.py](docs/examples/docker_example.py)
- [docs/examples/docker_python_rest_api.py](docs/examples/docker_python_rest_api.py)
- [docs/examples/docker_python_sdk.py](docs/examples/docker_python_sdk.py)
- [docs/examples/extraction_strategies_examples.py](docs/examples/extraction_strategies_examples.py)
- [tests/docker/test_hooks_utility.py](tests/docker/test_hooks_utility.py)
- [tests/docker/test_server_token.py](tests/docker/test_server_token.py)
- [tests/docker_example.py](tests/docker_example.py)
- [tests/test_docker.py](tests/test_docker.py)
- [tests/test_main.py](tests/test_main.py)

</details>



This page demonstrates practical usage patterns for the Crawl4AI Docker API, including the `Crawl4aiDockerClient` Python SDK, direct REST API calls, asynchronous job processing with webhooks, and complex extraction strategies.

For Docker deployment and configuration, see [Docker Setup](#9.1). For detailed API endpoint documentation, see [API Endpoints](#9.2). For local Python SDK usage without Docker, see [AsyncWebCrawler](#2.1).

## Overview

The Crawl4AI Docker API provides multiple interaction methods:

1.  **Crawl4aiDockerClient**: Official high-level Python SDK with automatic configuration serialization and hook conversion [crawl4ai/docker_client.py:28-29]().
2.  **Direct REST API**: HTTP requests using `requests`, `aiohttp`, or `curl` targeting `/crawl`, `/crawl/job`, or `/md` [docs/examples/docker_python_rest_api.py:117-132]().
3.  **Async Job Queue**: Background processing via `/crawl/job` with polling or webhook notifications [docs/examples/docker_example.py:14-47]().
4.  **MCP Integration**: Model Context Protocol support for AI assistants via SSE or WebSocket endpoints.

### System Architecture and Data Flow

The following diagram maps the logical system components to their corresponding code entities and data flow paths.

Title: Docker API Architecture and Data Flow
```mermaid
graph TB
    subgraph "Client Space"
        SDK["Crawl4aiDockerClient<br/>(crawl4ai/docker_client.py)"]
        Tester["Crawl4AiTester<br/>(docs/examples/docker_example.py)"]
        REST["REST API<br/>(aiohttp, requests)"]
    end
    
    subgraph "Docker Container :11235"
        FastAPI["FastAPI Server"]
        
        subgraph "Route Handlers"
            Crawl["/crawl<br/>(Sync/Batch)"]
            Stream["/crawl/stream<br/>(NDJSON)"]
            Job["/crawl/job<br/>(Async Task)"]
            TaskStatus["/crawl/job/{task_id}<br/>(Polling)"]
        end
        
        C4A_Engine["AsyncWebCrawler Engine"]
        Webhook["WebhookDeliveryService"]
    end
    
    SDK -->|POST| FastAPI
    Tester -->|POST| Job
    Tester -->|GET| TaskStatus
    REST -->|POST| Stream
    
    FastAPI --> Crawl
    FastAPI --> Stream
    FastAPI --> Job
    
    Crawl --> C4A_Engine
    Stream --> C4A_Engine
    Job --> C4A_Engine
    C4A_Engine --> Webhook
```
Sources: [crawl4ai/docker_client.py:28-47](), [docs/examples/docker_example.py:10-60](), [docs/examples/docker_python_rest_api.py:63-95]()

## Using Crawl4aiDockerClient

The `Crawl4aiDockerClient` in `crawl4ai/docker_client.py` is the recommended way to interact with the Docker service from Python. It handles authentication and translates `BrowserConfig` and `CrawlerRunConfig` objects into API-compatible JSON [crawl4ai/docker_client.py:86-90]().

### Authentication
The client supports JWT token-based authentication via the `/token` endpoint [crawl4ai/docker_client.py:49-63]().

```python
from crawl4ai.docker_client import Crawl4aiDockerClient

async with Crawl4aiDockerClient(base_url="http://localhost:8000") as client:
    await client.authenticate(email="user@example.com")
    # Authorization header is now automatically managed
```
Sources: [crawl4ai/docker_client.py:49-59]()

### Execution Modes
The client automatically detects the execution mode based on the `CrawlerRunConfig` [crawl4ai/docker_client.py:162-166]().

| Mode | Configuration | Behavior |
| :--- | :--- | :--- |
| **Batch** | `stream=False` | Returns `List[CrawlResult]` once all URLs are processed [crawl4ai/docker_client.py:178-179](). |
| **Streaming** | `stream=True` | Returns an `AsyncGenerator[CrawlResult, None]` yielding results as they arrive [crawl4ai/docker_client.py:167-176](). |

Sources: [crawl4ai/docker_client.py:162-179]()

## Async Jobs and Polling

For long-running tasks, the `/crawl/job` endpoint is used to submit requests to a background queue. The client must then poll for the status using the returned `task_id` [docs/examples/docker_example.py:14-24]().

### Polling Implementation
A typical polling loop checks the status until it reaches `completed` or `failed` [docs/examples/docker_example.py:28-47]().

```python
# docs/examples/docker_example.py:28-47
start_time = time.time()
while True:
    result = requests.get(f"{base_url}/crawl/job/{task_id}")
    status = result.json()
    if status["status"] == "completed":
        return status
    elif status["status"] == "failed":
        raise Exception(status.get("error"))
    time.sleep(2)
```
Sources: [docs/examples/docker_example.py:28-47](), [tests/test_docker.py:23-41]()

## Structured and LLM Extraction

The Docker API supports complex extraction strategies by passing the strategy configuration within the `crawler_config` [docs/examples/docker_example.py:203-210]().

### CSS Extraction Example
Users can pass a JSON schema and base selector to perform structured data extraction [docs/examples/docker_example.py:161-198]().

```python
request = {
    "urls": ["https://www.coinbase.com/explore"],
    "crawler_config": {
        "extraction_strategy": {
            "type": "JsonCssExtractionStrategy",
            "params": {"schema": schema}
        }
    }
}
```
Sources: [docs/examples/docker_example.py:200-211](), [tests/test_main.py:122-126]()

### LLM Extraction
LLM extraction is triggered by specifying `LLMExtractionStrategy` and providing the necessary `llm_config` (provider, API tokens, etc.) [docs/examples/extraction_strategies_examples.py:63-66]().

## Docker Hooks System

One of the most powerful features of the Docker API is the ability to inject custom Python code (hooks) into the crawling lifecycle [crawl4ai/docker_client.py:141-145]().

### Automatic Hook Conversion
The `Crawl4aiDockerClient` uses `hooks_to_string` to convert local Python function objects into stringified code that the Docker server can execute safely [crawl4ai/docker_client.py:95-97]().

Title: Hook Serialization and Execution
```mermaid
graph LR
    subgraph "Local Environment"
        Func["async def my_hook(...)<br/>(Python Function)"]
        Client["Crawl4aiDockerClient"]
        H2S["hooks_to_string<br/>(crawl4ai/utils.py)"]
    end
    
    subgraph "Network"
        JSON["API Payload<br/>(code: 'async def...')"]
    end
    
    subgraph "Docker Container"
        Server["FastAPI Server"]
        Executor["Hook Executor"]
    end
    
    Func --> Client
    Client --> H2S
    H2S --> JSON
    JSON --> Server
    Server --> Executor
```
Sources: [crawl4ai/docker_client.py:93-107](), [docs/examples/docker_client_hooks_example.py:1-11](), [tests/docker/test_hooks_utility.py:40-46]()

### Example: Custom Viewport Hook
```python
async def viewport_hook(page, context, **kwargs):
    await page.set_viewport_size({"width": 1920, "height": 1080})
    return page

# Pass directly to the client
await client.crawl(
    urls=["https://example.com"],
    hooks={"on_page_context_created": viewport_hook}
)
```
Sources: [docs/examples/docker_client_hooks_example.py:35-36](), [tests/docker/test_hooks_utility.py:72-78]()

## Performance Considerations

When using the Docker API for large-scale tasks, consider the following:

1.  **Streaming**: Use `stream: True` for multi-URL crawls to process results as they finish, rather than waiting for the entire batch [docs/examples/docker_python_rest_api.py:76-89]().
2.  **Cache Control**: Use `CacheMode.BYPASS` in the `crawler_config` to ensure fresh data during testing [docs/examples/arun_vs_arun_many.py:10-11]().
3.  **Memory Adaptive Dispatcher**: The Docker server internally uses dispatchers to manage concurrency and prevent memory exhaustion [docs/examples/arun_vs_arun_many.py:23-26]().

Sources: [crawl4ai/docker_client.py:167-176](), [docs/examples/arun_vs_arun_many.py:20-37](), [crawl4ai/cache_context.py:13-20]()

---

# Page: Advanced Patterns

# Advanced Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crawl4ai/deep_crawling/__init__.py](crawl4ai/deep_crawling/__init__.py)
- [crawl4ai/deep_crawling/bff_strategy.py](crawl4ai/deep_crawling/bff_strategy.py)
- [crawl4ai/deep_crawling/bfs_strategy.py](crawl4ai/deep_crawling/bfs_strategy.py)
- [crawl4ai/deep_crawling/crazy.py](crawl4ai/deep_crawling/crazy.py)
- [crawl4ai/deep_crawling/dfs_strategy.py](crawl4ai/deep_crawling/dfs_strategy.py)
- [crawl4ai/deep_crawling/filters.py](crawl4ai/deep_crawling/filters.py)
- [crawl4ai/deep_crawling/scorers.py](crawl4ai/deep_crawling/scorers.py)
- [docs/examples/assets/audio.mp3](docs/examples/assets/audio.mp3)
- [docs/examples/c4a_script/tutorial/README.md](docs/examples/c4a_script/tutorial/README.md)
- [docs/examples/c4a_script/tutorial/server.py](docs/examples/c4a_script/tutorial/server.py)
- [docs/examples/chainlit.md](docs/examples/chainlit.md)
- [docs/examples/dfs_crawl_demo.py](docs/examples/dfs_crawl_demo.py)
- [docs/examples/research_assistant.py](docs/examples/research_assistant.py)
- [docs/md_v2/advanced/identity-based-crawling.md](docs/md_v2/advanced/identity-based-crawling.md)
- [docs/md_v2/apps/c4a-script/README.md](docs/md_v2/apps/c4a-script/README.md)
- [docs/md_v2/apps/c4a-script/server.py](docs/md_v2/apps/c4a-script/server.py)
- [docs/md_v2/core/c4a-script.md](docs/md_v2/core/c4a-script.md)
- [tests/async_assistant/test_extract_pipeline.py](tests/async_assistant/test_extract_pipeline.py)
- [tests/async_assistant/test_extract_pipeline_v2.py](tests/async_assistant/test_extract_pipeline_v2.py)
- [tests/deep_crawling/__init__.py](tests/deep_crawling/__init__.py)
- [tests/deep_crawling/test_deep_crawl_cancellation.py](tests/deep_crawling/test_deep_crawl_cancellation.py)
- [tests/deep_crawling/test_deep_crawl_resume.py](tests/deep_crawling/test_deep_crawl_resume.py)
- [tests/deep_crawling/test_deep_crawl_resume_integration.py](tests/deep_crawling/test_deep_crawl_resume_integration.py)
- [tests/docker/test_filter_deep_crawl.py](tests/docker/test_filter_deep_crawl.py)
- [tests/general/test_bff_scoring.py](tests/general/test_bff_scoring.py)

</details>



This page demonstrates complex usage patterns that combine multiple Crawl4AI features to solve real-world web crawling challenges. These examples show how to orchestrate browser profiles, deep crawling strategies, custom filters, and intelligent content prioritization.

---

## Deep Crawling with Custom Filters

Deep crawling systematically explores a website by following links up to a specified depth. Crawl4AI provides several strategies to control this traversal, often combined with `FilterChain` to focus on relevant content and avoid crawler traps.

### Strategy Selection and Filter Chains

```mermaid
graph TB
    subgraph "Strategy_Layer [Code: crawl4ai/deep_crawling/]"
        BFS["BFSDeepCrawlStrategy<br/>(Breadth-First)"]
        DFS["DFSDeepCrawlStrategy<br/>(Depth-First)"]
        BestFirst["BestFirstCrawlingStrategy<br/>(Priority-Queue)"]
    end
    
    subgraph "Filter_Pipeline [Code: FilterChain.apply]"
        URLPattern["URLPatternFilter<br/>(Regex/Glob)"]
        Domain["DomainFilter<br/>(Allowed/Blocked)"]
        ContentType["ContentTypeFilter<br/>(MIME types)"]
        Relevance["ContentRelevanceFilter<br/>(LLM/Query based)"]
    end
    
    subgraph "Scoring_System [Code: URLScorer.score]"
        Keyword["KeywordRelevanceScorer<br/>(Keyword weights)"]
        Composite["CompositeScorer<br/>(Multi-signal)"]
    end
    
    StartURL["Start URL"] --> BFS
    StartURL --> DFS
    StartURL --> BestFirst
    
    BFS --> URLPattern
    DFS --> URLPattern
    BestFirst --> URLPattern
    
    URLPattern --> Domain
    Domain --> ContentType
    ContentType --> Relevance
    
    BestFirst --> Keyword
    Keyword --> Composite
    
    Relevance --> CrawlQueue["URL Queue<br/>(Filtered & Scored)"]
```

**Diagram: Deep Crawl Strategy and Filter Architecture**

The deep crawling system uses three core components: strategy selection (BFS/DFS/BestFirst), filter chains that eliminate unwanted URLs via `FilterChain.apply`, and scoring systems defined in `crawl4ai/deep_crawling/scorers.py`.

Sources: [crawl4ai/deep_crawling/bfs_strategy.py:16-24](), [crawl4ai/deep_crawling/dfs_strategy.py:10-18](), [crawl4ai/deep_crawling/bff_strategy.py:22-35](), [crawl4ai/deep_crawling/filters.py:69-91](), [crawl4ai/deep_crawling/__init__.py:1-47]()

### Pattern 1: Documentation Site Crawler (BFS)

This pattern crawls technical documentation sites with breadth-first exploration. `BFSDeepCrawlStrategy` explores all links at the current depth before moving deeper, making it ideal for mapping site structures.

```python
from crawl4ai.deep_crawling import BFSDeepCrawlStrategy
from crawl4ai.deep_crawling.filters import (
    FilterChain,
    URLPatternFilter,
    DomainFilter,
)

# Build filter chain to focus on documentation content
filter_chain = FilterChain([
    # Only crawl documentation paths using glob patterns
    URLPatternFilter(patterns=["*/docs/*", "*/api/*"]),
    
    # Stay on the same domain
    DomainFilter(allowed_domains=["docs.crawl4ai.com"]),
])

# Configure breadth-first strategy with limits
strategy = BFSDeepCrawlStrategy(
    max_depth=2,              # Initial page + 2 levels
    max_pages=50,             # Hard limit on total pages
    include_external=False,   # Stay within domain
    filter_chain=filter_chain
)

config = CrawlerRunConfig(
    deep_crawl_strategy=strategy,
    cache_mode=CacheMode.BYPASS
)

async with AsyncWebCrawler() as crawler:
    results = await crawler.arun(
        url="https://docs.crawl4ai.com",
        config=config
    )
```

Sources: [crawl4ai/deep_crawling/bfs_strategy.py:25-50](), [crawl4ai/deep_crawling/filters.py:119-151](), [tests/docker/test_filter_deep_crawl.py:42-49]()

### Pattern 2: Best-First Crawling with Priority Queue

The `BestFirstCrawlingStrategy` uses a priority queue to visit higher-scoring pages first. It uses a `URLScorer` to evaluate links during discovery.

```python
from crawl4ai.deep_crawling import BestFirstCrawlingStrategy
from crawl4ai.deep_crawling.scorers import KeywordRelevanceScorer

# Create scorer based on target keywords
scorer = KeywordRelevanceScorer(
    keywords=["async", "extraction", "markdown"],
    weight=0.7
)

# Configure best-first strategy to prioritize high-scoring URLs
strategy = BestFirstCrawlingStrategy(
    max_depth=3,
    max_pages=25,
    url_scorer=scorer,
    score_threshold=0.1  # Minimum score to even consider the URL
)

config = CrawlerRunConfig(
    deep_crawl_strategy=strategy,
    stream=True  # Process results as they arrive
)
```

Sources: [crawl4ai/deep_crawling/bff_strategy.py:22-50](), [crawl4ai/deep_crawling/bff_strategy.py:146-185](), [crawl4ai/deep_crawling/__init__.py:16-24]()

### Pattern 3: Crash Recovery and State Persistence

Both `BFSDeepCrawlStrategy` and `DFSDeepCrawlStrategy` support `on_state_change` callbacks and `resume_state` initialization to handle long-running crawls that might be interrupted.

```python
import json
from crawl4ai.deep_crawling import DFSDeepCrawlStrategy

async def on_state_change(state: dict):
    """Persist current crawl state to disk or database"""
    # state contains 'visited', 'stack'/'queue', 'pages_crawled', etc.
    with open("crawl_state.json", "w") as f:
        json.dump(state, f)

# To resume:
with open("crawl_state.json", "r") as f:
    saved_state = json.load(f)

strategy = DFSDeepCrawlStrategy(
    max_depth=5,
    resume_state=saved_state,
    on_state_change=on_state_change
)
```

Sources: [crawl4ai/deep_crawling/dfs_strategy.py:46-55](), [crawl4ai/deep_crawling/dfs_strategy.py:106-121](), [tests/deep_crawling/test_deep_crawl_resume.py:175-211]()

---

## Multi-Step Workflows and Authentication

Advanced workflows often require interacting with a page (logging in, clicking buttons) before performing extraction.

### Pattern 4: Authentication via Managed Browsers

Crawl4AI supports **Managed Browsers** for persistent profiles. These profiles store local storage, cookies, and session data, allowing you to bypass repeated logins or CAPTCHAs.

```mermaid
graph LR
    subgraph "Identity_Persistence [Code: BrowserConfig]"
        CLI["crwl profiles<br/>(Setup)"] --> ProfileDir["~/.crawl4ai/profiles/"]
        ProfileDir --> BConfig["BrowserConfig<br/>(user_data_dir)"]
    end
    
    subgraph "Execution_Flow [Code: AsyncWebCrawler]"
        BConfig --> Crawler["AsyncWebCrawler"]
        Crawler --> PrivateURL["Authenticated Page"]
    end
```

**Diagram: Identity-Based Crawling Workflow**

Sources: [docs/md_v2/advanced/identity-based-crawling.md:10-18](), [docs/md_v2/advanced/identity-based-crawling.md:85-98](), [docs/md_v2/advanced/identity-based-crawling.md:131-137]()

### Pattern 5: Visual Automation with C4A-Script

For complex multi-step workflows like form filling or UI testing, use **C4A-Script**, a human-readable DSL.

```c4a
# Login automation workflow
GO https://myapp.com/login
WAIT `#login-form` 5
TYPE "user@example.com"
PRESS Tab
TYPE "mypassword"
CLICK `button[type="submit"]`
WAIT `.dashboard` 10
```

Sources: [docs/md_v2/core/c4a-script.md:1-27](), [docs/md_v2/core/c4a-script.md:195-213](), [docs/examples/c4a_script/tutorial/server.py:103-187]()

---

## Technical Summary of Advanced Entities

| Code Entity | Role | Implementation File |
| :--- | :--- | :--- |
| `BFSDeepCrawlStrategy` | Level-by-level traversal | [crawl4ai/deep_crawling/bfs_strategy.py:16]() |
| `DFSDeepCrawlStrategy` | Deepest-branch first traversal | [crawl4ai/deep_crawling/dfs_strategy.py:10]() |
| `BestFirstCrawlingStrategy` | Priority-based traversal | [crawl4ai/deep_crawling/bff_strategy.py:22]() |
| `FilterChain` | Concurrent execution of multiple `URLFilter`s | [crawl4ai/deep_crawling/filters.py:69]() |
| `URLPatternFilter` | High-performance Glob/Regex URL matching | [crawl4ai/deep_crawling/filters.py:119]() |
| `KeywordRelevanceScorer` | BM25-style keyword scoring for URLs | [crawl4ai/deep_crawling/scorers.py:17]() |

Sources: [crawl4ai/deep_crawling/bfs_strategy.py:1-20](), [crawl4ai/deep_crawling/dfs_strategy.py:1-15](), [crawl4ai/deep_crawling/bff_strategy.py:1-30](), [crawl4ai/deep_crawling/filters.py:1-150]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [crawl4ai/__version__.py](crawl4ai/__version__.py)
- [docs/md_v2/blog/releases/0.7.1.md](docs/md_v2/blog/releases/0.7.1.md)
- [docs/md_v2/blog/releases/0.7.2.md](docs/md_v2/blog/releases/0.7.2.md)

</details>



This section provides reference information for Crawl4AI developers and contributors, including version numbering conventions, release history structure, documentation system details, and contribution guidelines.

For detailed changelogs, see [Release History](#13.1). For information on the documentation portal, see [Documentation Structure](#13.2). For developer setup, see [Contributing and Development](#13.3).

---

## Version Numbering and Release System

Crawl4AI follows [Semantic Versioning 2.0.0](https://semver.org/) with specific conventions for different distribution channels.

### Version Number Format

```
MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]

Examples:
  0.9.0           # Stable release
  0.9.0-rc1       # Release candidate
  0.9.0+nightly   # Nightly build
```

**Components:**
- **MAJOR**: Incompatible API changes.
- **MINOR**: New functionality, backward compatible.
- **PATCH**: Bug fixes, backward compatible.
- **PRERELEASE**: Optional suffix (alpha, beta, rc).
- **BUILD**: Optional build metadata (nightly).

### Python Package Versioning

The version is defined in `crawl4ai/__version__.py` [crawl4ai/__version__.py:4-7]():

```python
__version__ = "0.9.0"
__nightly_version__ = None
```

**PyPI Distribution:**
- **Stable**: `pip install crawl4ai` [README.md:79-79]()
- **Prerelease**: `pip install crawl4ai --pre` [README.md:82-82]()
- **Post-install**: `crawl4ai-setup` [README.md:85-85]()

### Docker Image Versioning

Docker images use a tagging strategy defined via build arguments in the `Dockerfile` [Dockerfile:4-6]():

```dockerfile
ARG C4AI_VER=0.9.0
ENV C4AI_VERSION=$C4AI_VER
LABEL c4ai.version=$C4AI_VER
```

**Docker Hub Tags** [.github/workflows/docker-release.yml:74-78]():
- `unclecode/crawl4ai:latest` -> Points to the most recent stable version.
- `unclecode/crawl4ai:0.9.0` -> Specific version.
- `unclecode/crawl4ai:0.9` -> Minor version tag.
- `Multi-Architecture`: Supports `linux/amd64` and `linux/arm64` [.github/workflows/docker-release.yml:79-79]().

### Versioning Logic Diagram

The following diagram bridges the release concepts to the specific code entities that manage them.

**System Release Mapping**
```mermaid
graph TD
    subgraph "Code_Entities"
        VFile["crawl4ai/__version__.py"]
        DFile["Dockerfile:ARG_C4AI_VER"]
        CLog["CHANGELOG.md"]
        RWork["release.yml"]
    end

    subgraph "Distribution_Space"
        PyPI["PyPI_Package"]
        DHub["Docker_Hub_Image"]
        GHR["GitHub_Release"]
    end

    VFile -- "defines_version" --> PyPI
    DFile -- "labels_image" --> DHub
    CLog -- "documents_history" --> GHR
    RWork -- "orchestrates_publish" --> PyPI
    RWork -- "creates_tag" --> GHR

    PyPI -- "used_by" --> Pip["pip_install"]
    DHub -- "used_by" --> DRun["docker_run"]
```
Sources: [crawl4ai/__version__.py:1-7](), [Dockerfile:4-6](), [CHANGELOG.md:1-8](), [.github/workflows/release.yml:1-75]()

---

## Release History Structure

### Changelog Format
The project maintains a structured history in `CHANGELOG.md` [CHANGELOG.md:1-6]() based on "Keep a Changelog". Categories include:
- **Security**: Critical patches and hardening (e.g., Docker API hardening in v0.9.0 [CHANGELOG.md:16-28]()).
- **Breaking Changes**: Explicitly listed to warn users (e.g., Auth on by default in Docker [CHANGELOG.md:34-35]()).
- **Added**: New features (e.g., DomainMapper in v0.8.7 [README.md:44-44]()).
- **Fixed**: Bug fixes and stability improvements [CHANGELOG.md:50-51]().

### Release Notes
Detailed release notes with narrative context are maintained for major versions, such as the v0.9.0 security release [CHANGELOG.md:8-15]().

For details, see [Release History](#13.1).

---

## Documentation Structure

### Documentation Portal
The documentation is designed to be "LLM Friendly," providing structured information that can be easily consumed by both humans and AI agents [README.md:38-38]().

**Core Components:**
- **Navigation**: Hierarchical structure covering everything from Quick Start to Core Architecture.
- **Page Actions**: A feature allowing users to interact with page content specifically for AI context ingestion.
- **Reference Material**: Versioned history and technical specifications.

### Documentation Entity Bridge

**Docs to Code Mapping**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserReq["'How_do_I_install_0.9.0?'"]
        UserReq2["'What_changed_in_the_Docker_API?'"]
    end

    subgraph "Code_Entity_Space"
        README["README.md:Quick_Start"]
        CLog["CHANGELOG.md:Breaking_Changes"]
        Migrate["deploy/docker/MIGRATION.md"]
    end

    UserReq --> README
    UserReq2 --> CLog
    CLog -- "references" --> Migrate
```
Sources: [README.md:74-89](), [CHANGELOG.md:30-47]()

For details, see [Documentation Structure](#13.2).

---

## Contributing and Development

### Development Environment
The project supports various installation types for developers, managed through the `Dockerfile` and `requirements.txt` [Dockerfile:143-168]():
- `default`: Core crawling capabilities.
- `torch`: Adds PyTorch support for ML-based tasks [Dockerfile:161-162]().
- `transformer`: Adds NLP and transformer-based model loading [Dockerfile:163-165]().
- `all`: Full suite including `torch`, `transformers`, and `nltk` [Dockerfile:146-156]().

### Project Infrastructure
- **Testing**: Uses `pytest` (indicated by `.pytest_cache` and `tests/` patterns in [.gitignore:61, 277]()).
- **CI/CD**: Automated pipelines for PyPI releases [.github/workflows/release.yml:1-68]() and Docker image builds [.github/workflows/docker-release.yml:1-82]().
- **Health Monitoring**: Integrated health checks for containerized deployments [Dockerfile:208-213]().

For details, see [Contributing and Development](#13.3).

---
**Sources:**
- [crawl4ai/__version__.py:1-9]()
- [CHANGELOG.md:1-60]()
- [Dockerfile:1-213]()
- [README.md:1-124]()
- [.github/workflows/release.yml:1-114]()
- [.github/workflows/docker-release.yml:1-101]()
- [.gitignore:1-314]()

---

# Page: Release History

# Release History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [crawl4ai/__version__.py](crawl4ai/__version__.py)
- [deploy/docker/README.md](deploy/docker/README.md)
- [docs/blog/release-v0.7.0.md](docs/blog/release-v0.7.0.md)
- [docs/blog/release-v0.7.4.md](docs/blog/release-v0.7.4.md)
- [docs/blog/release-v0.8.5.md](docs/blog/release-v0.8.5.md)
- [docs/md_v2/blog/index.md](docs/md_v2/blog/index.md)
- [docs/md_v2/blog/index.md.bak](docs/md_v2/blog/index.md.bak)
- [docs/md_v2/blog/releases/0.7.0.md](docs/md_v2/blog/releases/0.7.0.md)
- [docs/md_v2/blog/releases/v0.8.5.md](docs/md_v2/blog/releases/v0.8.5.md)
- [docs/releases_review/crawl4ai_v0_7_0_showcase.py](docs/releases_review/crawl4ai_v0_7_0_showcase.py)
- [docs/releases_review/demo_v0.8.5.py](docs/releases_review/demo_v0.8.5.py)
- [docs/releases_review/v0_7_0_features_demo.py](docs/releases_review/v0_7_0_features_demo.py)

</details>



This document provides a comprehensive reference for Crawl4AI's version history, release notes, and evolution across major versions. It documents semantic versioning conventions, breaking changes, feature additions, and migration guidance between versions.

## Version Numbering Convention

Crawl4AI follows **Semantic Versioning (SemVer)** as specified in PEP 440. Version numbers use the format `MAJOR.MINOR.PATCH`:

- **MAJOR**: Incompatible API changes or architectural redesigns.
- **MINOR**: New features added in a backward-compatible manner.
- **PATCH**: Backward-compatible bug fixes and minor improvements.

**Nightly builds** are available with a special version suffix for testing pre-release features. The version system is managed through `crawl4ai/__version__.py`, which defines both stable release versions and optional nightly version identifiers [crawl4ai/__version__.py:1-8]().

### Versioning Architecture
Title: Version Distribution Flow
```mermaid
graph LR
    subgraph "Code_Space"
        VersionFile["crawl4ai/__version__.py"]
        StableVar["__version__: '0.9.0'"]
        NightlyVar["__nightly_version__: None"]
    end
    
    subgraph "Distribution_Space"
        DockerBuild["Dockerfile: ARG C4AI_VER"]
        PyPI["PyPI Package: crawl4ai"]
        DockerHub["Docker Hub: unclecode/crawl4ai"]
    end
    
    VersionFile --> StableVar
    VersionFile --> NightlyVar
    StableVar --> DockerBuild
    StableVar --> PyPI
    DockerBuild --> DockerHub
    
    NightlyVar -.->|"Build-time set"| PyPI
```
**Sources:** [crawl4ai/__version__.py:1-8](), [Dockerfile:4-6](), [deploy/docker/README.md:62-70]()

## Current Version and Release Channels

### Stable Release: v0.9.0
The current stable release is **v0.9.0** [crawl4ai/__version__.py:4](). This is a major, secure-by-default release specifically for the Docker API server, hardening it against common vulnerabilities like RCE and SSRF [CHANGELOG.md:8-12]().

### Installation Methods
Users can install Crawl4AI through multiple channels [README.md:74-87](), [deploy/docker/README.md:52-70]():

| Channel | Command | Version Control |
|---------|---------|-----------------|
| Stable (PyPI) | `pip install -U crawl4ai` | Latest stable from PyPI [README.md:77-79]() |
| Pre-release | `pip install crawl4ai --pre` | Access upcoming features [README.md:81-82]() |
| Docker Hub | `docker pull unclecode/crawl4ai:0.9.0` | Pinned stable image [Dockerfile:4-6]() |
| Docker Latest | `docker pull unclecode/crawl4ai:latest` | Points to most recent stable [deploy/docker/README.md:68-70]() |
| Local Build | `docker compose up --build` | Builds from current source [deploy/docker/README.md:191-195]() |

**Sources:** [crawl4ai/__version__.py:4](), [README.md:42-87](), [deploy/docker/README.md:52-195](), [CHANGELOG.md:8-10]()

## Major Release Timeline

Title: Feature Evolution Roadmap
```mermaid
timeline
    title Crawl4AI Release Evolution
    section 0.7.x Era (2025)
        0.7.0 : Adaptive Crawling
             : Virtual Scroll
             : Link Analysis
        0.7.4 : LLM Table Extraction
             : Enhanced Concurrency
        0.7.8 : Stability Release
             : 11 Bug Fixes
    section 0.8.x Era (2026)
        0.8.0 : Crash Recovery
             : Prefetch Mode
        0.8.5 : Anti-Bot Detection
             : Shadow DOM Flattening
        0.8.7 : Security Hardening
             : DomainMapper
    section 0.9.x Era (2026)
        0.9.0 : Secure-by-Default Docker
             : Auth on by Default
             : Request Trust Boundary
             : Declarative Hooks
```
**Sources:** [CHANGELOG.md:8-128](), [README.md:40-51](), [docs/md_v2/blog/index.md:23-75]()

## Version 0.9.0 - Secure-by-Default Docker

Released in June 2026, this version introduces major architectural changes to the self-hosted Docker API to eliminate unauthenticated access and request-supplied code [CHANGELOG.md:8-15]().

### Key Security Features
1.  **Authentication and Loopback Bind**: The server now binds to `127.0.0.1` by default and requires `CRAWL4AI_API_TOKEN` for any non-loopback exposure [CHANGELOG.md:20]().
2.  **Request Trust Boundary**: The API now rejects fields that drive browser internals or execute code (e.g., `js_code`, `proxy_config`, `extra_args`) when sent over the network [CHANGELOG.md:21-22]().
3.  **Declarative Hooks**: Arbitrary Python hook strings are replaced by a fixed set of declarative actions like `block_resources` and `scroll_to_bottom` [CHANGELOG.md:38]().
4.  **SSRF and Path Traversal Fixes**: Strict validation of proxy destinations and confined write paths for artifacts using `O_NOFOLLOW` [CHANGELOG.md:25-26]().

### Version 0.8.7 - Security Hardening
A precursor to v0.9.0 that fixed critical Docker API vulnerabilities (RCE, SSRF, auth bypass) and introduced the `DomainMapper` for subdomain reconnaissance [README.md:44]().

**Sources:** [CHANGELOG.md:8-48](), [README.md:42-45]()

## Version 0.8.5 - Anti-Bot & Shadow DOM

Released in March 2026, this version focused on high-fidelity extraction from protected and complex modern sites [docs/md_v2/blog/index.md:23-26]().

### Key Features
1.  **Anti-Bot Detection & Proxy Escalation**: 3-tier detection system with automatic retry and proxy chain fallback [docs/md_v2/blog/index.md:29]().
2.  **Shadow DOM Flattening**: Ability to extract content hidden inside shadow DOM components [docs/md_v2/blog/index.md:30]().
3.  **Deep Crawl Cancellation**: Graceful termination of long crawls using `cancel()` or `should_cancel` callbacks [docs/md_v2/blog/index.md:31]().

**Sources:** [docs/md_v2/blog/index.md:23-34](), [docs/releases_review/demo_v0.8.5.py:73-126]()

## Version 0.8.0 - Crash Recovery and Prefetch

Released in January 2026, this version introduced state management for long-running crawls [README.md:48]().

- **Crash Recovery**: Use of `resume_state` and `on_state_change` for deep crawl persistence [README.md:48]().
- **Prefetch Mode**: `prefetch=True` enables 5-10x faster URL discovery by separating discovery from processing [README.md:48]().

**Sources:** [README.md:48-49](), [docs/md_v2/blog/index.md:38-48]()

## Breaking Changes Reference (v0.9.0)

Title: Docker API Migration Impact
```mermaid
graph TD
    subgraph "Legacy_v0.8.x"
        OpenAPI["Unauthenticated 0.0.0.0"]
        RawHooks["hooks.code: 'python_string'"]
        DirectFS["output_path: '/tmp/file.png'"]
    end
    
    subgraph "Secure_v0.9.0"
        AuthAPI["Bearer Token + Loopback"]
        DeclHooks["hooks.actions: ['scroll_to_bottom']"]
        ArtifactAPI["GET /artifacts/{id}"]
    end
    
    OpenAPI --"Set CRAWL4AI_API_TOKEN"--> AuthAPI
    RawHooks --"Use GET /hooks/info"--> DeclHooks
    DirectFS --"Fetch via authenticated GET"--> ArtifactAPI
```

| Version | Change | Migration Path |
|---------|--------|----------------|
| 0.9.0 | Auth Default | Set `CRAWL4AI_API_TOKEN` and send Bearer token [CHANGELOG.md:34](). |
| 0.9.0 | Field Rejection | Rejects `js_code`, `proxy`, `extra_args` over network. Configure server-side [CHANGELOG.md:37](). |
| 0.9.0 | Hooks | `hooks.code` removed. Use declarative actions in `hooks` object [CHANGELOG.md:38](). |
| 0.9.0 | Artifacts | `output_path` removed. Use returned `artifact_id` with `/artifacts/{id}` [CHANGELOG.md:39](). |
| 0.8.6 | Dependency | Replaced `litellm` with `unclecode-litellm` due to supply chain issue [README.md:46](). |

**Sources:** [CHANGELOG.md:30-48](), [README.md:42-47]()

## Release Artifacts

- **PyPI**: [crawl4ai](https://pypi.org/project/crawl4ai/) [README.md:10-11]()
- **Docker Hub**: [unclecode/crawl4ai](https://hub.docker.com/r/unclecode/crawl4ai) [deploy/docker/README.md:127-133]()
- **Changelog**: Maintained in `CHANGELOG.md` at project root [CHANGELOG.md:1-7]().

**Sources:** [README.md:10](), [CHANGELOG.md:1-7](), [deploy/docker/README.md:127-133]()

---

# Page: Documentation Structure

# Documentation Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/md_v2/ask_ai/ask-ai.css](docs/md_v2/ask_ai/ask-ai.css)
- [docs/md_v2/ask_ai/ask-ai.js](docs/md_v2/ask_ai/ask-ai.js)
- [docs/md_v2/ask_ai/index.html](docs/md_v2/ask_ai/index.html)
- [docs/md_v2/assets/copy_code.js](docs/md_v2/assets/copy_code.js)
- [docs/md_v2/assets/crawl4ai-skill.zip](docs/md_v2/assets/crawl4ai-skill.zip)
- [docs/md_v2/assets/floating_ask_ai_button.js](docs/md_v2/assets/floating_ask_ai_button.js)
- [docs/md_v2/assets/layout.css](docs/md_v2/assets/layout.css)
- [docs/md_v2/assets/mobile_menu.js](docs/md_v2/assets/mobile_menu.js)
- [docs/md_v2/assets/page_actions.css](docs/md_v2/assets/page_actions.css)
- [docs/md_v2/assets/page_actions.js](docs/md_v2/assets/page_actions.js)
- [docs/md_v2/assets/selection_ask_ai.js](docs/md_v2/assets/selection_ask_ai.js)
- [docs/md_v2/assets/styles.css](docs/md_v2/assets/styles.css)
- [docs/md_v2/blog/releases/0.6.0.md](docs/md_v2/blog/releases/0.6.0.md)
- [docs/md_v2/branding/index.md](docs/md_v2/branding/index.md)
- [docs/md_v2/core/ask-ai.md](docs/md_v2/core/ask-ai.md)
- [docs/md_v2/core/self-hosting.md](docs/md_v2/core/self-hosting.md)
- [docs/md_v2/index.md](docs/md_v2/index.md)
- [mkdocs.yml](mkdocs.yml)

</details>



## Purpose and Scope

This document explains the MkDocs-based documentation system for Crawl4AI, including site configuration, navigation hierarchy, asset management, and interactive page enhancements. It covers how documentation pages are organized, styled, and rendered, as well as the JavaScript features that provide additional functionality like page copying and AI integration.

For information about the interactive web applications (C4A-Script Editor, LLM Context Builder, Marketplace), see the Apps section in the navigation [mkdocs.yml:14-19](). For release history and versioning, see page 13.1 (Release History).

---

## Documentation System Architecture

Crawl4AI documentation uses **MkDocs** with the **terminal theme** (specified as `theme.name: 'terminal'` in `mkdocs.yml` [mkdocs.yml:84]()).

**Documentation Build Pipeline**

```mermaid
graph TB
    subgraph "Source_Files"
        mkdocs["mkdocs.yml<br/>site_name, nav, theme"]
        docs_md_v2["docs/md_v2/<br/>*.md sources"]
        assets["assets/<br/>CSS, JS, fonts"]
    end
    
    subgraph "MkDocs_Processing"
        mkdocs_build["mkdocs build"]
        terminal_theme["theme: terminal<br/>palette: dark"]
        pymdownx["markdown_extensions:<br/>highlight, superfences,<br/>admonition, details"]
        nav_processor["nav: list processor"]
    end
    
    subgraph "Generated_Output"
        site_dir["site/<br/>static HTML output"]
        site_assets["site/assets/<br/>layout.css, styles.css,<br/>page_actions.js, etc."]
        site_pages["site/<br/>index.html,<br/>core/*, advanced/*"]
    end
    
    subgraph "Deployment"
        gh_pages["gh-pages branch"]
        docs_crawl4ai["docs.crawl4ai.com"]
    end
    
    mkdocs --> mkdocs_build
    docs_md_v2 --> mkdocs_build
    assets --> mkdocs_build
    
    terminal_theme --> mkdocs_build
    pymdownx --> mkdocs_build
    nav_processor --> mkdocs_build
    
    mkdocs_build --> site_dir
    mkdocs_build --> site_assets
    mkdocs_build["mkdocs build"] --> site_pages
    
    site_dir --> gh_pages
    gh_pages --> docs_crawl4ai
```

**Sources:** [mkdocs.yml:1-124]()

---

## MkDocs Configuration System

The entire documentation site is controlled by `mkdocs.yml` in the repository root.

### Site Metadata

```yaml
site_name: Crawl4AI Documentation (v0.9.x)
site_description:  🚀🤖 Crawl4AI, Open-source LLM-Friendly Web Crawler & Scraper
site_url: https://docs.crawl4ai.com
repo_url: https://github.com/unclecode/crawl4ai
repo_name: unclecode/crawl4ai
docs_dir: docs/md_v2
```

| Configuration Key | Purpose | Value |
|------------------|---------|-------|
| `site_name` | Browser title and header | "Crawl4AI Documentation (v0.9.x)" [mkdocs.yml:1]() |
| `site_description` | Meta description for SEO | Project tagline [mkdocs.yml:2]() |
| `site_url` | Canonical URL for the site | https://docs.crawl4ai.com [mkdocs.yml:3]() |
| `repo_url` | Link to GitHub repository | https://github.com/unclecode/crawl4ai [mkdocs.yml:4]() |
| `docs_dir` | Source markdown directory | `docs/md_v2` [mkdocs.yml:6]() |

**Sources:** [mkdocs.yml:1-6]()

### Theme Configuration

The `theme` key configures the terminal theme:

```yaml
theme:
  name: 'terminal'
  palette: 'dark'
  favicon: favicon.ico
  custom_dir: docs/md_v2/overrides
  color_mode: 'dark'
```

The `custom_dir` value `docs/md_v2/overrides` [mkdocs.yml:87]() allows template overrides and custom HTML injection.

**Sources:** [mkdocs.yml:83-90]()

---

## Navigation Hierarchy

The `nav` key in `mkdocs.yml` defines the sidebar navigation structure.

**Navigation Structure Association**

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        mk_nav["mkdocs.yml: nav"]
        idx_md["index.md"]
        cli_md["core/cli.md"]
        app_html["apps/c4a-script/index.html"]
    end

    subgraph "Natural_Language_Space"
        home_node["Home"]
        cli_node["Command Line Interface"]
        editor_node["C4A-Script Editor"]
    end

    mk_nav -- "Entry 1" --> home_node
    home_node -- "Points to" --> idx_md
    mk_nav -- "Entry 27" --> cli_node
    cli_node -- "Points to" --> cli_md
    mk_nav -- "Entry 16" --> editor_node
    editor_node -- "Points to" --> app_html
```

### Navigation Structure by Section

| Top-Level Section | Purpose | Key Pages |
|-------------------|---------|-----------|
| **Home** | Landing page | `index.md` [mkdocs.yml:9]() |
| **Apps** | Interactive tools | `C4A-Script Editor`, `Marketplace` [mkdocs.yml:14-19]() |
| **Core** | Fundamental features | `Simple Crawling`, `Markdown Generation`, `CLI` [mkdocs.yml:26-41]() |
| **Advanced** | Complex workflows | `Hooks & Auth`, `Multi-URL Crawling`, `Session Management` [mkdocs.yml:43-59]() |
| **Extraction** | Data retrieval | `LLM Strategies`, `Chunking` [mkdocs.yml:60-64]() |
| **API Reference** | Technical docs | `AsyncWebCrawler`, `arun()`, `CrawlResult` [mkdocs.yml:65-72]() |

**Sources:** [mkdocs.yml:8-81]()

---

## Asset Pipeline

### CSS Loading Order

The `extra_css` list injects CSS files in the specified order to manage overrides [mkdocs.yml:109-115]():

```yaml
extra_css:
  - assets/layout.css              # Grid system and fixed positioning
  - assets/styles.css              # Terminal theme colors and typography
  - assets/highlight.css           # Syntax highlighting styles
  - assets/dmvendor.css            # Font declarations
  - assets/feedback-overrides.css  # Feedback widget styling
  - assets/page_actions.css        # Page Actions UI
```

**Key Layout Constants:**
- `--sidebar-width`: 280px [docs/md_v2/assets/layout.css:5]()
- `--toc-width`: 340px [docs/md_v2/assets/layout.css:6]()
- `--content-max-width`: 90em [docs/md_v2/assets/layout.css:7]()

**Sources:** [mkdocs.yml:109-115](), [docs/md_v2/assets/layout.css:3-10]()

### JavaScript Enhancements

Crawl4AI documentation includes several interactive scripts:

1.  **`page_actions.js`**: Handles "Page Copy" for LLM ingestion [docs/md_v2/assets/page_actions.js:1-129]().
2.  **`selection_ask_ai.js`**: Provides an "Ask AI" context menu on text selection [docs/md_v2/assets/selection_ask_ai.js:3-39]().
3.  **`floating_ask_ai_button.js`**: Persistent AI assistance trigger [mkdocs.yml:127]().
4.  **`toc.js`**: Dynamic right-side Table of Contents generation [mkdocs.yml:123]().
5.  **`mobile_menu.js`**: Manages the hamburger menu for responsive views [docs/md_v2/assets/mobile_menu.js:1-106]().

**Sources:** [mkdocs.yml:117-129]()

---

## Page Actions System

The `page_actions.js` script enables users to copy the raw markdown source of a documentation page, which is optimized for sharing with LLMs.

**Page Action Data Flow**

```mermaid
graph TD
    subgraph "UI_Components"
        btn["page-actions-button"]
        drop["page-actions-dropdown"]
        copy_act["action-copy-markdown"]
    end

    subgraph "Logic_Functions"
        get_path["getCurrentMarkdownPath()"]
        get_url["getGithubRawUrl()"]
        fetch_md["loadMarkdownContent()"]
    end

    subgraph "External_Source"
        gh_raw["raw.githubusercontent.com"]
    end

    btn -- "Click" --> drop
    drop -- "Select Copy" --> copy_act
    copy_act --> get_path
    get_path --> get_url
    get_url --> fetch_md
    fetch_md -- "HTTP GET" --> gh_raw
    gh_raw -- "Markdown Text" --> fetch_md
    fetch_md -- "navigator.clipboard" --> clipboard["User Clipboard"]
```

### Configuration and Visibility

The system is configured via a local object:
- **Repository**: `unclecode/crawl4ai` [docs/md_v2/assets/page_actions.js:7]()
- **Branch**: `main` [docs/md_v2/assets/page_actions.js:8]()
- **Docs Path**: `docs/md_v2` [docs/md_v2/assets/page_actions.js:9]()

The `shouldShowButton()` function [docs/md_v2/assets/page_actions.js:17-45]() ensures the UI only appears on documentation pages, excluding the homepage and interactive apps defined in `config.excludePaths` [docs/md_v2/assets/page_actions.js:10]().

**Sources:** [docs/md_v2/assets/page_actions.js:1-129]()

---

## Brand and Visual Identity

The documentation follows a specific terminal-inspired visual identity defined in `branding/index.md`.

### Color Palette

| Color Name | Hex Value | Usage |
|------------|-----------|-------|
| Background | `#070708` | Main page background [docs/md_v2/assets/styles.css:23]() |
| Primary | `#50ffff` | Accents, borders, links [docs/md_v2/assets/styles.css:32]() |
| Secondary | `#d5cec0` | Sub-text, descriptions [docs/md_v2/assets/styles.css:28]() |
| Accent | `rgb(243, 128, 245)` | Highlights, specific badges [docs/md_v2/assets/styles.css:33]() |

**Sources:** [docs/md_v2/assets/styles.css:23-33](), [docs/md_v2/branding/index.md:167-207]()

### UI Components

- **Terminal Window**: A styled container for code or output demos [docs/md_v2/branding/index.md:279-317]().
- **Badges**: Standardized status indicators (`badge-available`, `badge-beta`, `badge-new`) [docs/md_v2/branding/index.md:216-248]().
- **Buttons**: Monospace font buttons with primary and ghost variants [docs/md_v2/branding/index.md:154-207]().

**Sources:** [docs/md_v2/branding/index.md:154-317]()

---

# Page: Contributing and Development

# Contributing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/DISCUSSION_TEMPLATE/feature-requests.yml](.github/DISCUSSION_TEMPLATE/feature-requests.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/md_v2/CONTRIBUTING.md](docs/md_v2/CONTRIBUTING.md)

</details>



This page provides technical guidance for contributors and developers working on the Crawl4AI codebase. It covers development environment setup, branching strategies, project structure, and the community-driven contribution process.

---

## Development Environment Setup

### Prerequisites

- **Python**: Version 3.10 or higher.
- **Git**: For cloning the repository and managing branches.
- **System Dependencies**: Required for Playwright browser automation.

### Local Development Installation

Crawl4AI is structured to support both local development and Docker-based environments. To set up a local development environment:

```bash
# Clone the repository
git clone https://github.com/unclecode/crawl4ai.git
cd crawl4ai

# Create a branch based on develop
git checkout develop
git checkout -b feature/your-feature-name

# Install in editable mode with development dependencies
pip install -e ".[all]"

# Install Playwright browsers
playwright install
```

### Contributor Workflow

The project follows a structured workflow to ensure predictability and quality.

**Diagram: Contributor Workflow Pipeline**
```mermaid
graph TD
    subgraph "Local_Development"
        ["Fork_Repo"] --> ["Create_Branch_from_develop"]
        ["Create_Branch_from_develop"] --> ["Implement_Changes"]
        ["Implement_Changes"] --> ["Run_Pytest"]
    end

    subgraph "Quality_Control"
        ["Run_Pytest"] --> ["Format_with_Black"]
        ["Format_with_Black"] --> ["Submit_PR_to_develop"]
    end

    subgraph "Review_and_Merge"
        ["Submit_PR_to_develop"] --> ["Maintainer_Review"]
        ["Maintainer_Review"] --> ["Merge_into_develop"]
        ["Merge_into_develop"] --> ["Bi-weekly_Release_to_main"]
    end
```
**Sources:** [[CONTRIBUTING.md:14-40]](), [[docs/md_v2/CONTRIBUTING.md:14-40]]()

---

## Project Structure and Data Flow

### Core Directory Layout

| Path | Purpose |
|:---|:---|
| `crawl4ai/` | Main package source code containing the core logic. |
| `docs/md_v2/` | Documentation source files for the documentation portal. |
| `deploy/docker/` | Docker configuration, FastAPI server, and deployment scripts. |
| `.github/` | CI/CD workflows, issue templates, and PR templates. |
| `examples/` | Demo scripts showcasing new features and common patterns. |

### System Entity Map

The following diagram bridges the natural language concepts of contributing to the specific code and configuration entities.

**Diagram: Contribution to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        [Feature_Request]
        [Bug_Report]
        [Code_Contribution]
        [Documentation_Update]
    end

    subgraph "Code_Entity_Space"
        [Feature_Request] --> [".github/DISCUSSION_TEMPLATE/feature-requests.yml"]
        [Bug_Report] --> [".github/ISSUE_TEMPLATE/bug_report.yml"]
        [Code_Contribution] --> [".github/pull_request_template.md"]
        [Documentation_Update] --> ["docs/md_v2/"]
        [CI_Checks] --> [".github/workflows/main.yml"]
    end
```
**Sources:** [[.github/DISCUSSION_TEMPLATE/feature-requests.yml:1-60]](), [[.github/ISSUE_TEMPLATE/bug_report.yml:1-128]](), [[.github/pull_request_template.md:1-20]](), [[.github/workflows/main.yml:1-47]]()

---

## Branching Strategy

Crawl4AI uses a GitFlow-inspired strategy to manage releases and experimental work [[CONTRIBUTING.md:7]]().

- **`main`**: The stable branch containing production-ready code. It is tagged for releases and should never be the target of a direct PR [[CONTRIBUTING.md:9]]().
- **`develop`**: The primary integration branch. This is where all bug fixes, minor features, and documentation updates are merged [[CONTRIBUTING.md:10]]().
- **`next`**: Reserved for the lead maintainer (`Unclecode`) for major features or experimental refactors [[CONTRIBUTING.md:11]]().
- **`release/vX.Y.Z`**: Temporary branches for final release preparations like version bumps and release notes [[CONTRIBUTING.md:12]]().

---

## Testing and Quality Assurance

### Pre-Submission Checklist
Before submitting a Pull Request, contributors are expected to verify their changes:

1. **Tests**: Run `pytest` to ensure all unit tests pass [[CONTRIBUTING.md:83]]().
2. **Style**: Follow code style guidelines and use `black` for formatting [[CONTRIBUTING.md:32]]().
3. **Documentation**: Update relevant documentation files in `docs/` or `README.md` [[CONTRIBUTING.md:29]]().
4. **Docker**: If changes affect the Docker environment, test builds locally (multi-arch `amd64/arm64`) [[CONTRIBUTING.md:30]](), [[CONTRIBUTING.md:91]]().

### Reporting Issues
The project uses specific templates to streamline bug fixes and feature requests:
- **Bug Reports**: Requires version info, OS, Python version, and steps to reproduce [[.github/ISSUE_TEMPLATE/bug_report.yml:7-128]]().
- **Feature Requests**: Requires a description of the problem solved and proposed implementation ideas [[.github/DISCUSSION_TEMPLATE/feature-requests.yml:11-60]]().

---

## Release Process

Releases occur approximately every two weeks [[CONTRIBUTING.md:5]](). The process involves:
1. Creating a `release/` branch from `develop`.
2. Updating the version in `__version__.py` [[CONTRIBUTING.md:57]]().
3. Writing release notes in `docs/blog/` [[CONTRIBUTING.md:59]]().
4. Merging the release branch into `main` and tagging the commit [[CONTRIBUTING.md:62]]().
5. Publishing to PyPI and pushing Docker images [[CONTRIBUTING.md:63]]().

**Sources:** [[CONTRIBUTING.md:51-66]](), [[docs/md_v2/CONTRIBUTING.md:51-66]]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [crawl4ai/__init__.py](crawl4ai/__init__.py)
- [crawl4ai/__version__.py](crawl4ai/__version__.py)
- [crawl4ai/async_configs.py](crawl4ai/async_configs.py)
- [crawl4ai/async_crawler_strategy.py](crawl4ai/async_crawler_strategy.py)
- [crawl4ai/async_database.py](crawl4ai/async_database.py)
- [crawl4ai/async_logger.py](crawl4ai/async_logger.py)
- [crawl4ai/async_webcrawler.py](crawl4ai/async_webcrawler.py)
- [crawl4ai/browser_manager.py](crawl4ai/browser_manager.py)
- [crawl4ai/chunking_strategy.py](crawl4ai/chunking_strategy.py)
- [crawl4ai/cli.py](crawl4ai/cli.py)
- [crawl4ai/config.py](crawl4ai/config.py)
- [crawl4ai/content_filter_strategy.py](crawl4ai/content_filter_strategy.py)
- [crawl4ai/content_scraping_strategy.py](crawl4ai/content_scraping_strategy.py)
- [crawl4ai/deep_crawling/__init__.py](crawl4ai/deep_crawling/__init__.py)
- [crawl4ai/deep_crawling/bff_strategy.py](crawl4ai/deep_crawling/bff_strategy.py)
- [crawl4ai/deep_crawling/bfs_strategy.py](crawl4ai/deep_crawling/bfs_strategy.py)
- [crawl4ai/deep_crawling/crazy.py](crawl4ai/deep_crawling/crazy.py)
- [crawl4ai/deep_crawling/dfs_strategy.py](crawl4ai/deep_crawling/dfs_strategy.py)
- [crawl4ai/deep_crawling/filters.py](crawl4ai/deep_crawling/filters.py)
- [crawl4ai/deep_crawling/scorers.py](crawl4ai/deep_crawling/scorers.py)
- [crawl4ai/extraction_strategy.py](crawl4ai/extraction_strategy.py)
- [crawl4ai/model_loader.py](crawl4ai/model_loader.py)
- [crawl4ai/models.py](crawl4ai/models.py)
- [crawl4ai/utils.py](crawl4ai/utils.py)
- [deploy/docker/api.py](deploy/docker/api.py)
- [deploy/docker/auth.py](deploy/docker/auth.py)
- [deploy/docker/config.yml](deploy/docker/config.yml)
- [deploy/docker/job.py](deploy/docker/job.py)
- [deploy/docker/schemas.py](deploy/docker/schemas.py)
- [deploy/docker/server.py](deploy/docker/server.py)
- [deploy/docker/tests/test_security_2026_04_b2.py](deploy/docker/tests/test_security_2026_04_b2.py)
- [deploy/docker/utils.py](deploy/docker/utils.py)
- [deploy/docker/webhook.py](deploy/docker/webhook.py)
- [docs/examples/dfs_crawl_demo.py](docs/examples/dfs_crawl_demo.py)
- [docs/examples/llm_markdown_generator.py](docs/examples/llm_markdown_generator.py)
- [docs/examples/quickstart.py](docs/examples/quickstart.py)
- [docs/md_v2/core/fit-markdown.md](docs/md_v2/core/fit-markdown.md)
- [docs/md_v2/core/markdown-generation.md](docs/md_v2/core/markdown-generation.md)
- [docs/md_v2/core/simple-crawling.md](docs/md_v2/core/simple-crawling.md)
- [tests/browser/test_page_reuse_race_condition.py](tests/browser/test_page_reuse_race_condition.py)
- [tests/deep_crawling/__init__.py](tests/deep_crawling/__init__.py)
- [tests/deep_crawling/test_deep_crawl_cancellation.py](tests/deep_crawling/test_deep_crawl_cancellation.py)
- [tests/deep_crawling/test_deep_crawl_resume.py](tests/deep_crawling/test_deep_crawl_resume.py)
- [tests/deep_crawling/test_deep_crawl_resume_integration.py](tests/deep_crawling/test_deep_crawl_resume_integration.py)
- [tests/docker/test_filter_deep_crawl.py](tests/docker/test_filter_deep_crawl.py)
- [tests/general/test_bff_scoring.py](tests/general/test_bff_scoring.py)
- [tests/test_async_logger_stderr.py](tests/test_async_logger_stderr.py)
- [tests/test_issue_1213_bm25_dedup.py](tests/test_issue_1213_bm25_dedup.py)
- [tests/test_issue_1370_1818_1762_1509.py](tests/test_issue_1370_1818_1762_1509.py)

</details>



This page provides definitions for codebase-specific terms, technical jargon, and domain concepts used within the Crawl4AI framework. It serves as a reference for onboarding engineers to understand the underlying architecture and terminology.

## Core Concepts

### AsyncWebCrawler
The primary entry point for the Crawl4AI library. It manages the lifecycle of the crawling process, including browser initialization, content fetching, and processing. It supports both a context manager pattern and explicit start/stop methods [crawl4ai/async_webcrawler.py:58-111](). It includes a `DeepCrawlDecorator` to handle recursive crawling logic [crawl4ai/async_webcrawler.py:169-171]() and integrates with `AsyncUrlSeeder` and `DomainMapper` for discovery [crawl4ai/async_webcrawler.py:173-174]().

### Crawler Strategy
An abstraction layer that defines how a page is actually crawled. The default implementation is `AsyncPlaywrightCrawlerStrategy`, which uses Playwright to interact with web pages [crawl4ai/async_crawler_strategy.py:46-73](). It manages hooks, browser managers, and adapters [crawl4ai/async_crawler_strategy.py:91-118]().

### Browser Configuration (`BrowserConfig`)
A container for settings related to the browser instance itself, such as `headless` mode, `browser_type` (chromium, firefox, webkit), and proxy settings [crawl4ai/async_configs.py:40-114](). It supports class-level defaults via the `_with_defaults` decorator [crawl4ai/async_configs.py:40-51](). In Docker environments, it is often subject to untrusted input clamping [crawl4ai/async_configs.py:187-192]().

### Run Configuration (`CrawlerRunConfig`)
A container for settings that govern a specific crawl execution, including `cache_mode`, extraction strategies, and markdown generation options [crawl4ai/async_configs.py:125-156]().

## System Architecture Mapping

The following diagram bridges the gap between high-level natural language concepts and the specific code entities that implement them.

### Diagram: Concept to Code Mapping
"This diagram maps domain concepts to their respective implementation classes in the Crawl4AI codebase."

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Crawler Engine"]
        B["Browser Settings"]
        C["Execution Settings"]
        D["Content Scraper"]
        E["Data Extractor"]
        F["Deep Crawl Logic"]
        G["Docker API Server"]
    end

    subgraph "Code Entity Space"
        A1["AsyncWebCrawler"]
        B1["BrowserConfig"]
        C1["CrawlerRunConfig"]
        D1["LXMLWebScrapingStrategy"]
        E1["ExtractionStrategy"]
        F1["DeepCrawlDecorator"]
        G1["FastAPI in server.py"]
    end

    A -- "Implemented by" --> A1
    B -- "Defined in" --> B1
    C -- "Defined in" --> C1
    D -- "Logic in" --> D1
    E -- "Base class" --> E1
    F -- "Decorates arun in" --> F1
    G -- "Entry point" --> G1

    A1 --> B1
    A1 --> C1
    A1 --> D1
    A1 --> F1
    G1 --> A1
```
Sources: [crawl4ai/async_webcrawler.py:58-111](), [crawl4ai/async_webcrawler.py:169-171](), [crawl4ai/async_configs.py:40-156](), [crawl4ai/content_scraping_strategy.py:101-110](), [crawl4ai/extraction_strategy.py:86-89](), [deploy/docker/server.py:1-7]()

## Technical Terms & Definitions

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CDP** | Chrome DevTools Protocol. Used by `ManagedBrowser` to communicate with the browser process [crawl4ai/browser_manager.py:44-67](). | `crawl4ai/browser_manager.py` |
| **CacheMode** | An Enum defining how the crawler interacts with the database (e.g., `BYPASS`, `ALWAYS`, `REFRESH`) [crawl4ai/async_configs.py:29-29](). | `crawl4ai/async_configs.py` |
| **Dispatcher** | A component responsible for managing the execution of multiple crawl tasks, handling concurrency and rate limiting [crawl4ai/async_webcrawler.py:40-41](). | `crawl4ai/async_dispatcher.py` |
| **Hook** | A callback mechanism allowing users to inject custom logic at various stages of the crawl lifecycle [crawl4ai/async_crawler_strategy.py:101-111](). | `crawl4ai/async_crawler_strategy.py` |
| **Markdown Generator** | A strategy for converting cleaned HTML into LLM-friendly Markdown format [crawl4ai/async_configs.py:24-24](). | `crawl4ai/markdown_generation_strategy.py` |
| **Stealth Mode** | A set of browser configurations designed to evade bot detection systems [crawl4ai/browser_manager.py:95-100](). | `crawl4ai/browser_manager.py` |
| **Browser Adapter** | An interface that abstracts different browser drivers. `PlaywrightAdapter` is the default [crawl4ai/async_crawler_strategy.py:25-25](). | `crawl4ai/browser_adapter.py` |
| **Provenance** | Enum used to track if a config was created in-process (`TRUSTED`) or via network request (`UNTRUSTED`) [crawl4ai/async_configs.py:166-174](). | `crawl4ai/async_configs.py` |

Sources: [crawl4ai/browser_manager.py:44-100](), [crawl4ai/async_webcrawler.py:40-41](), [crawl4ai/async_crawler_strategy.py:101-111](), [crawl4ai/async_configs.py:24-174]()

## Data Flow and Extraction Pipeline

The extraction pipeline transforms raw web data into structured information. This process involves several strategies that can be chained or selected based on the configuration.

### Diagram: Data Extraction Pipeline
"The flow of data from a URL request to a structured CrawlResult, highlighting key code components."

```mermaid
sequenceDiagram
    participant U as User
    participant C as "AsyncWebCrawler"
    participant S as "AsyncPlaywrightCrawlerStrategy"
    participant SC as "LXMLWebScrapingStrategy"
    participant EX as "ExtractionStrategy"

    U->>C: arun(url, config)
    C->>S: crawl(url)
    S->>S: "Playwright Page Navigation"
    S-->>C: "AsyncCrawlResponse"
    C->>SC: scrap(html)
    SC-->>C: "ScrapingResult (Cleaned HTML, Media, Links)"
    C->>EX: extract(url, html)
    EX-->>C: "Extracted Data (JSON/List)"
    C-->>U: "CrawlResult"
```
Sources: [crawl4ai/async_webcrawler.py:93-110](), [crawl4ai/async_crawler_strategy.py:43-43](), [crawl4ai/content_scraping_strategy.py:122-133](), [crawl4ai/extraction_strategy.py:106-114]()

## Specialized Strategies

### Extraction Strategies
*   **LLMExtractionStrategy**: Uses Large Language Models to extract structured data based on a provided schema or instruction [crawl4ai/extraction_strategy.py:21-21]().
*   **JsonCssExtractionStrategy**: Uses CSS selectors to map HTML elements to a JSON structure [crawl4ai/async_configs.py:131-131]().
*   **CosineStrategy**: Employs semantic similarity and clustering to identify and extract relevant content blocks [crawl4ai/extraction_strategy.py:172-192]().

### Chunking Strategies
Used to break down long text into manageable pieces for LLM processing.
*   **RegexChunking**: Splits text based on regular expression patterns [crawl4ai/async_configs.py:22-22]().
*   **IdentityChunking**: Returns the input text as a single chunk [crawl4ai/async_webcrawler.py:23-23]().
*   **chunk_documents**: A utility function for efficient token-limited chunking with overlap [crawl4ai/utils.py:76-161]().

Sources: [crawl4ai/extraction_strategy.py:21-192](), [crawl4ai/async_configs.py:22-131](), [crawl4ai/async_webcrawler.py:23-23](), [crawl4ai/utils.py:76-161]()

## Deployment and Infrastructure

*   **Managed Browser**: A browser process started and monitored by Crawl4AI, often used for CDP connections [crawl4ai/browser_manager.py:44-48]().
*   **Memory Adaptive Dispatcher**: A dispatcher that monitors system memory and adjusts the concurrency of crawl jobs [crawl4ai/async_webcrawler.py:41-41]().
*   **AsyncDatabaseManager**: Manages the local SQLite database for caching crawl results and metadata [crawl4ai/async_webcrawler.py:21-21]().
*   **Capped Arun**: In Docker deployments, `AsyncWebCrawler.arun` is decorated with a global semaphore to enforce a hard cap on concurrent pages [deploy/docker/server.py:153-156]().

Sources: [crawl4ai/browser_manager.py:44-48](), [crawl4ai/async_webcrawler.py:21-41](), [deploy/docker/server.py:153-156]()