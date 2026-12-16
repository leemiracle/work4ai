# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent-skill/Scrapling-Skill/references/fetching/static.md](agent-skill/Scrapling-Skill/references/fetching/static.md)
- [agent-skill/Scrapling-Skill/references/fetching/stealthy.md](agent-skill/Scrapling-Skill/references/fetching/stealthy.md)
- [docs/README_AR.md](docs/README_AR.md)
- [docs/README_CN.md](docs/README_CN.md)
- [docs/README_DE.md](docs/README_DE.md)
- [docs/README_ES.md](docs/README_ES.md)
- [docs/README_FR.md](docs/README_FR.md)
- [docs/README_JP.md](docs/README_JP.md)
- [docs/README_KR.md](docs/README_KR.md)
- [docs/README_PT_BR.md](docs/README_PT_BR.md)
- [docs/README_RU.md](docs/README_RU.md)
- [docs/benchmarks.md](docs/benchmarks.md)
- [docs/cli/extract-commands.md](docs/cli/extract-commands.md)
- [docs/cli/interactive-shell.md](docs/cli/interactive-shell.md)
- [docs/cli/overview.md](docs/cli/overview.md)
- [docs/fetching/choosing.md](docs/fetching/choosing.md)
- [docs/fetching/static.md](docs/fetching/static.md)
- [docs/fetching/stealthy.md](docs/fetching/stealthy.md)
- [docs/index.md](docs/index.md)
- [docs/overview.md](docs/overview.md)
- [images/SerpApi.png](images/SerpApi.png)
- [images/SwiftProxy.png](images/SwiftProxy.png)
- [images/TWSC.png](images/TWSC.png)
- [images/TikHub.jpg](images/TikHub.jpg)
- [images/cloro.jpg](images/cloro.jpg)
- [images/evomi.png](images/evomi.png)

</details>



Scrapling is an adaptive web scraping framework for Python 3.10+ that handles everything from single HTTP requests to full-scale concurrent crawls. The framework employs a progressive enhancement philosophy: start with fast static HTTP requests, upgrade to stealthy browser automation when JavaScript or anti-bot bypass is required, and use similarity-based parsing to survive website layout changes. All components share a unified `Response` interface, ensuring consistent code across different fetching strategies.

This page introduces Scrapling's architecture, main features, and design philosophy. For installation instructions, see [Installation and Setup](#1.1). For hands-on examples, see [Quick Start Guide](#1.2). For detailed architectural patterns, see [Architecture Overview](#1.3).

Sources: [README.md:65-70](), [docs/index.md:24-29](), [pyproject.toml:5-9]()

## Core Architecture

Scrapling organizes its functionality into primary subsystems accessed through multiple user entry points. The framework uses lazy imports to minimize memory footprint and load time.

Diagram: Scrapling Entry Points and Subsystems
```mermaid
graph TB
    subgraph EntryPoints["User Entry Points"]
        PythonAPI["Python API<br/>from scrapling import Fetcher"]
        CLI["CLI Commands<br/>scrapling extract/shell/install"]
        Shell["Interactive Shell<br/>scrapling shell"]
        MCP["MCP Server<br/>scrapling-mcp"]
    end
    
    subgraph CoreSystems["Core Subsystems"]
        FetcherSys["Fetcher Subsystem<br/>scrapling.fetchers"]
        ParserSys["Parser Subsystem<br/>scrapling.parser"]
        SpiderSys["Spider Framework<br/>scrapling.spiders"]
    end
    
    subgraph KeyClasses["Primary Classes"]
        Fetcher["Fetcher<br/>Static HTTP + TLS"]
        StealthyFetcher["StealthyFetcher<br/>Browser Automation & Stealth"]
        Selector["Selector<br/>HTML Parsing"]
        Response["Response<br/>Inherits from Selector"]
        Spider["Spider<br/>Crawl Orchestration"]
    end
    
    PythonAPI --> FetcherSys
    PythonAPI --> ParserSys
    PythonAPI --> SpiderSys
    CLI --> FetcherSys
    Shell --> FetcherSys
    Shell --> ParserSys
    MCP --> FetcherSys
    MCP --> ParserSys
    
    FetcherSys --> Fetcher
    FetcherSys --> StealthyFetcher
    ParserSys --> Selector
    FetcherSys --> Response
    SpiderSys --> Spider
    
    Response -.inherits.-> Selector
```
Sources: [scrapling/__init__.py:13-33](), [pyproject.toml:111-113](), [README.md:103-124]()

The `scrapling` package uses lazy imports defined in `scrapling/__init__.py` to defer loading heavy dependencies until needed. The `__getattr__` method dynamically imports classes like `Fetcher`, `StealthyFetcher`, and `Selector` when first accessed, significantly reducing initial import time.

Sources: [scrapling/__init__.py:13-33](), [pyproject.toml:111-113]()

## Progressive Fetcher Hierarchy

Scrapling implements a tiered fetcher system where each level adds capabilities while maintaining the same `Response` interface. Users start with the simplest fetcher and upgrade only when requirements demand it.

Diagram: Progressive Fetcher Hierarchy
```mermaid
graph LR
    subgraph Level1["Level 1: Static HTTP"]
        FetcherClass["Fetcher / AsyncFetcher"]
        FetcherFeatures["• curl_cffi based<br/>• TLS fingerprinting<br/>• HTTP/3 support"]
        FetcherUseCase["Use: Static sites<br/>No JavaScript"]
        FetcherSession["FetcherSession<br/>Connection pooling"]
    end
    
    subgraph Level2["Level 2: Stealthy Browser Automation"]
        StealthyClass["StealthyFetcher / AsyncStealthyFetcher"]
        StealthyFeatures["• Playwright/Patchright backend<br/>• Cloudflare challenge solving<br/>• CDP connection & real Chrome"]
        StealthyUseCase["Use: JS-heavy or protected sites<br/>Anti-bot bypass"]
        StealthySession["StealthySession<br/>AsyncStealthySession"]
    end
    
    FetcherClass --> FetcherFeatures
    FetcherFeatures --> FetcherUseCase
    FetcherUseCase --> FetcherSession
    
    StealthyClass --> StealthyFeatures
    StealthyFeatures --> StealthyUseCase
    StealthyUseCase --> StealthySession
    
    FetcherSession -.upgrade.-> StealthySession
    
    UnifiedResponse["Response Object<br/>Inherits from Selector<br/>Same API across all levels"]
    
    FetcherClass --> UnifiedResponse
    StealthyClass --> UnifiedResponse
```
Sources: [README.md:65-75](), [docs/index.md:25-35](), [scrapling/__init__.py:14-23]()

All fetcher classes return a `Response` object that inherits from `Selector`, ensuring that parsing methods like `css()` and `xpath()` work identically regardless of which fetcher was used. Sessions provide connection or browser reuse, with browser-based sessions supporting tab pooling (`max_pages`) to optimize resource usage.

Sources: [README.md:73-76](), [scrapling/__init__.py:14-23]()

## Key Components and Their Roles

The following table maps high-level system concepts to their concrete implementation classes and configuration objects in the codebase:

| System Component | Primary Classes | Purpose |
|-----------------|-----------------|---------|
| **Static HTTP Fetching** | `Fetcher`, `AsyncFetcher` | Fast HTTP with TLS impersonation, cookies, and HTTP/3 support [README.md:93-94](). |
| **Stealth Automation** | `StealthyFetcher`, `AsyncStealthyFetcher` | Browser automation with Cloudflare challenge solving and CDP leak patching [README.md:94-95](). |
| **Session Management** | `FetcherSession`, `StealthySession` | Persistent state, cookie management, connection pooling, and background API recording [README.md:95-101](). |
| **HTML Parsing** | `Selector`, `Selectors` | DOM traversal using CSS, XPath, similarity matching, and pseudo-elements [README.md:74](). |
| **Response Handling** | `Response` | Unified result object inheriting from `Selector` with status, headers, cookies, and export helpers [docs/index.md:90](). |
| **Spider Framework** | `Spider`, `Request` | Scrapy-like framework for concurrent crawling with AutoThrottle and pause/resume [README.md:78-90](). |
| **Proxy Rotation** | `ProxyRotator` | Built-in cyclic or custom proxy rotation strategies across all session types [README.md:96-97](). |
| **CLI Tools** | `scrapling` command | Terminal interface for extraction, browser binary installation, and interactive shell [README.md:76](). |

Sources: [scrapling/__init__.py:7-23](), [README.md:73-102](), [pyproject.toml:63-95]()

## Design Philosophy

Scrapling follows three core design principles visible throughout the codebase:

1. **Progressive Enhancement**: The fetcher system allows starting with the lightweight `Fetcher` for maximum performance, upgrading to `StealthyFetcher` only when JavaScript rendering or anti-bot challenge solving is required.
2. **Unified Interface**: All fetchers return `Response` objects that inherit from `Selector`. This ensures that parsing logic written for a static request works identically if the request is later upgraded to a browser-based fetcher.
3. **Adaptive Intelligence**: The parser's adaptive mode uses similarity algorithms to relocate elements after website structure changes, minimizing maintenance overhead.

Sources: [README.md:65-76](), [docs/index.md:24-35](), [scrapling/__init__.py:27-33]()

## Installation and Dependency Structure

Scrapling uses a modular installation approach with optional dependency groups defined in `pyproject.toml`. This allows users to install only required components.

Diagram: Installation Dependency Graph
```mermaid
graph TB
    Core["Core Package<br/>pip install scrapling"]
    CoreDeps["Core Dependencies:<br/>• lxml >= 6.1.1<br/>• cssselect >= 1.5.0<br/>• orjson >= 3.11.8<br/>• w3lib >= 2.4.1"]
    
    Fetchers["Fetchers Extra<br/>pip install scrapling[fetchers]"]
    FetchersDeps["Fetcher Dependencies:<br/>• curl_cffi >= 0.16.1<br/>• playwright >= 1.62.0<br/>• patchright >= 1.62.1<br/>• browserforge >= 1.2.4"]
    BrowserInstall["scrapling install<br/>Downloads browsers"]
    
    AI["AI Extra<br/>pip install scrapling[ai]"]
    AIDeps["• mcp >= 2.0.0<br/>• markdownify >= 1.2.0<br/>+ fetchers"]
    
    Shell["Shell Extra<br/>pip install scrapling[shell]"]
    ShellDeps["• IPython >= 8.37<br/>• markdownify >= 1.2.0<br/>+ fetchers"]
    
    All["All Features<br/>pip install scrapling[all]"]
    
    Core --> CoreDeps
    Fetchers --> FetchersDeps
    FetchersDeps --> BrowserInstall
    AI --> AIDeps
    Shell --> ShellDeps
    All --> AIDeps
    All --> ShellDeps
```
Sources: [pyproject.toml:63-100](), [README.md:114-124]()

The core package includes only parsing dependencies. The `fetchers` extra adds browser automation libraries, and the `scrapling install` command handles browser binary setup. For details, see [Installation and Setup](#1.1).

Sources: [pyproject.toml:63-100](), [README.md:114-124]()

## Documentation Navigation

The Scrapling documentation is organized into the following main sections:

* [Installation and Setup](#1.1) — Dependency extras, browser setup via `scrapling install`, and Docker images.
* [Quick Start Guide](#1.2) — Basic code examples for HTTP requests, stealth browser fetching, parsing, and spiders.
* [Architecture Overview](#1.3) — Detailed design of the fetcher subsystem, parser subsystem, spider framework, and AI layer.

Sources: [README.md:41-60](), [docs/index.md:30-50]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [Dockerfile](Dockerfile)
- [agent-skill/Scrapling-Skill/SKILL.md](agent-skill/Scrapling-Skill/SKILL.md)
- [agent-skill/Scrapling-Skill/examples/README.md](agent-skill/Scrapling-Skill/examples/README.md)
- [pyproject.toml](pyproject.toml)
- [scrapling/__init__.py](scrapling/__init__.py)
- [server.json](server.json)
- [setup.cfg](setup.cfg)

</details>



This page guides you through installing Scrapling and its dependencies, including browser components required for dynamic and stealthy fetching. For information about using Scrapling after installation, see the Quick Start Guide ([1.2]()). For details on the different fetcher types, see Fetchers Overview ([2.3]()).

## Overview

Scrapling provides a modular installation approach where core parsing functionality is always included, and additional features (HTTP fetchers, browser automation, AI integration, interactive shell) are installed via optional dependency groups. The installation process consists of two stages:

1. **Python package installation**: Install Scrapling and Python dependencies via `pip` or `uv`.
2. **Browser setup**: Download and configure browser binaries (Chromium and patched versions) required for dynamic and stealthy fetching via the `scrapling install` command.

Sources: [pyproject.toml:5-108](), [scrapling/__init__.py:14-23]()

## Prerequisites

Scrapling requires Python 3.10 or higher. The library is tested against CPython implementations for performance and compatibility with browser automation tools.

```bash
python --version
```

The supported Python versions are: 3.10, 3.11, 3.12, and 3.13.

Sources: [pyproject.toml:35](), [pyproject.toml:54-60]()

## Installation Options

### Dependency Groups

Scrapling organizes optional dependencies into logical groups defined in `pyproject.toml`:

| Group | Purpose | Key Dependencies |
| :--- | :--- | :--- |
| **Core** (default) | HTML/XML parsing and selection | `lxml`, `cssselect`, `orjson`, `tld`, `w3lib` |
| `fetchers` | HTTP and browser-based fetching | `curl_cffi`, `playwright`, `patchright`, `browserforge`, `anyio` |
| `rag` | Markdown conversion and RAG workflows | `markdownify`, plus `fetchers` group |
| `ai` | MCP server for AI agent integration | `mcp`, `markdownify`, plus `fetchers` group |
| `shell` | Interactive shell and CLI tools | `IPython`, `markdownify`, plus `fetchers` group |
| `all` | Complete feature set | Includes `ai` and `shell` groups |

Sources: [pyproject.toml:63-100]()

### Installation Dependency Structure

```mermaid
graph TB
    Core["Core Installation<br/>'pip install scrapling'"]
    Fetchers["Fetchers Group<br/>'pip install scrapling[fetchers]'"]
    AI["AI Group<br/>'pip install scrapling[ai]'"]
    Shell["Shell Group<br/>'pip install scrapling[shell]'"]
    All["All Features<br/>'pip install scrapling[all]'"]
    BrowserSetup["Browser Setup<br/>'scrapling install'"]
    
    subgraph "Code Entity Space"
    Parser["Selector / Selectors<br/>scrapling.parser"]
    Types["AttributesHandler / TextHandler<br/>scrapling.core.custom_types"]
    FetcherClass["Fetcher / AsyncFetcher<br/>scrapling.fetchers.Fetcher"]
    StealthyFetcherClass["StealthyFetcher<br/>scrapling.fetchers.StealthyFetcher"]
    CLI["CLI Entry Point<br/>scrapling.cli:main"]
    MCPServer["MCP Server<br/>scrapling.cli:mcp"]
    end

    Core --> Parser
    Core --> Types
    
    Fetchers --> FetcherClass
    Fetchers --> StealthyFetcherClass
    Fetchers --> CLI
    
    AI --> MCPServer
    AI --> Fetchers
    
    Shell --> Fetchers
    
    All --> AI
    All --> Shell
    
    Fetchers -.->|requires| BrowserSetup
    AI -.->|requires| BrowserSetup
    Shell -.->|requires| BrowserSetup
```

Sources: [pyproject.toml:63-114](), [scrapling/__init__.py:14-23]()

### Base Installation (Parser Only)

For HTML/XML parsing without network fetching capabilities:

```bash
pip install scrapling
```

This installs the parsing engine and core utilities:
*   `lxml>=6.1.1`: High-performance XML and HTML parsing.
*   `cssselect>=1.5.0`: Translates CSS selectors to XPath.
*   `orjson>=3.11.8`: Fast JSON parsing for `TextHandler.json()` and `AttributesHandler.json()`.
*   `tld>=0.13.2`: URL parsing and top-level domain extraction.
*   `w3lib>=2.4.1`: URL and content manipulation utilities.

Sources: [pyproject.toml:63-70]()

### Installation with Fetchers

To use fetcher classes (`Fetcher`, `AsyncFetcher`, `StealthyFetcher`) or the CLI:

```bash
pip install "scrapling[fetchers]"
scrapling install
```

The `scrapling install` command is mandatory for browser-based fetchers as it downloads binaries not included in the PyPI package. This command is routed through the `scrapling.cli:main` entry point.

Sources: [pyproject.toml:73-83](), [pyproject.toml:112]()

## Browser Setup Process

The `scrapling install` command handles the environment preparation for automation engines.

### Installation Command Flow

```mermaid
graph TB
    Start["scrapling install"]
    CheckMarker{"Check for<br/>Dependencies"}
    
    Start --> CheckMarker
    
    subgraph "Code Entity Space"
    CLIEntry["scrapling.cli:main"]
    PlaywrightInstall["playwright install chromium"]
    PatchrightInstall["patchright install chromium"]
    SystemDeps["playwright install-deps"]
    end
    
    CheckMarker --> CLIEntry
    CLIEntry --> PlaywrightInstall
    PlaywrightInstall --> SystemDeps
    SystemDeps --> PatchrightInstall
    PatchrightInstall --> End["Installation Complete"]
```

Sources: [Dockerfile:24-32](), [pyproject.toml:76-77](), [pyproject.toml:112]()

### Components Installed

1.  **Standard Chromium**: Used for general-purpose browser automation.
2.  **Patchright/Stealth Components**: Used by `StealthyFetcher` to bypass anti-bot protections. Scrapling specifically requires `patchright>=1.62.1` and `playwright>=1.62.0`.
3.  **System Dependencies**: Linux-specific libraries required for headless browser execution (e.g., `libgbm`, `libnss3`) via `playwright install-deps`.

Sources: [pyproject.toml:76-77](), [Dockerfile:28-29]()

## Docker Installation

The official Scrapling Docker image provides a pre-configured environment with all browser dependencies and system libraries installed. It uses `python:3.12-slim-trixie` as the base image.

### Docker Image Usage

The image uses `uv` for fast package management and includes the `[all]` extra group.

```bash
# Pull the official image
docker pull ghcr.io/d4vinci/scrapling:latest

# Run the Scrapling shell
docker run -it ghcr.io/d4vinci/scrapling shell

# Start the MCP server for AI agents
docker run -p 8000:8000 ghcr.io/d4vinci/scrapling mcp
```

The Dockerfile is optimized with layer caching, installing dependencies from `pyproject.toml` before copying the source code.

Sources: [Dockerfile:1-41](), [server.json:36-49]()

## Verification

To verify the installation, you can test the core parser and the static fetcher:

```python
from scrapling import Selector, Fetcher

# Verify Parser
sel = Selector("<h1>Scrapling</h1>")
print(sel.css("h1::text").get()) # Output: Scrapling

# Verify Fetcher (requires [fetchers] extra)
response = Fetcher.get("https://www.google.com")
print(response.status) # Output: 200
```

To verify the CLI and interactive shell:

```bash
# Verify CLI
scrapling extract get "https://example.com" page.txt

# Verify Shell (requires [shell] extra)
scrapling shell
```

Sources: [scrapling/__init__.py:14-23](), [pyproject.toml:112-113]()

---
Sources: [pyproject.toml:1-114](), [scrapling/__init__.py:1-37](), [Dockerfile:1-41](), [server.json:1-50]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent-skill/Scrapling-Skill/references/fetching/static.md](agent-skill/Scrapling-Skill/references/fetching/static.md)
- [agent-skill/Scrapling-Skill/references/fetching/stealthy.md](agent-skill/Scrapling-Skill/references/fetching/stealthy.md)
- [docs/README_AR.md](docs/README_AR.md)
- [docs/README_CN.md](docs/README_CN.md)
- [docs/README_DE.md](docs/README_DE.md)
- [docs/README_ES.md](docs/README_ES.md)
- [docs/README_FR.md](docs/README_FR.md)
- [docs/README_JP.md](docs/README_JP.md)
- [docs/README_KR.md](docs/README_KR.md)
- [docs/README_PT_BR.md](docs/README_PT_BR.md)
- [docs/README_RU.md](docs/README_RU.md)
- [docs/benchmarks.md](docs/benchmarks.md)
- [docs/cli/extract-commands.md](docs/cli/extract-commands.md)
- [docs/cli/interactive-shell.md](docs/cli/interactive-shell.md)
- [docs/cli/overview.md](docs/cli/overview.md)
- [docs/fetching/choosing.md](docs/fetching/choosing.md)
- [docs/fetching/static.md](docs/fetching/static.md)
- [docs/fetching/stealthy.md](docs/fetching/stealthy.md)
- [docs/index.md](docs/index.md)
- [docs/overview.md](docs/overview.md)

</details>



This page provides simple examples for common tasks in Scrapling: basic HTTP requests, stealthy browser automation, parsing HTML, and running a basic spider. As a leaf page, it goes into full technical detail on how these components interact, showing the data flow and key classes involved.

For installation instructions, see [Installation and Setup](#1.1). For a comprehensive understanding of the framework's architecture, see [Architecture Overview](#1.3).

Sources: [README.md:64-90](), [docs/index.md:19-45]()

---

## Prerequisites

Before running these examples, ensure you have installed Scrapling and its browser dependencies:

```bash
pip install scrapling
pip install "scrapling[fetchers,shell]"
scrapling install
```

Sources: [README.md:213-219](), [docs/index.md:144-149]()

---

## Parsing HTML Without Fetching

The `scrapling.parser.Selector` class parses HTML strings directly, without making any network requests. This is useful when you already have HTML content from another source or local file.

```python
from scrapling.parser import Selector

html = """
<div class="product">
    <h3>Product Name</h3>
    <span class="price">$29.99</span>
</div>
"""

page = Selector(html)
title = page.css('.product h3::text').get()
price = page.css('.price::text').get()
print(f"{title}: {price}")  # Output: Product Name: $29.99
```

### Natural Language to Code Entity Space: Parsing Subsystem

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Parse["Parse Raw HTML String"]
        NL_Query["Query DOM Elements via CSS/XPath"]
    end
    
    subgraph "CodeEntitySpace"
        CE_Selector["scrapling.parser.Selector"]
        CE_Css["scrapling.parser.Selector.css()"]
        CE_Xpath["scrapling.parser.Selector.xpath()"]
        CE_FindAll["scrapling.parser.Selector.find_all()"]
    end
    
    NL_Parse --> CE_Selector
    NL_Query --> CE_Css
    NL_Query --> CE_Xpath
    NL_Query --> CE_FindAll
    CE_Selector --> CE_Css
    CE_Selector --> CE_Xpath
    CE_Selector --> CE_FindAll
```

Sources: [docs/overview.md:86-91](), [docs/tutorials/migrating_from_beautifulsoup.md:12-27]()

---

## Making HTTP Requests

The `scrapling.fetchers.Fetcher` class makes fast HTTP requests with TLS fingerprint impersonation using `curl_cffi`. It returns a `Response` object that inherits all `Selector` methods.

```python
from scrapling.fetchers import Fetcher

# Basic GET request with Chrome impersonation
response = Fetcher.get('https://quotes.toscrape.com/', impersonate='chrome')
quotes = response.css('.quote .text::text').getall()
authors = response.css('.quote .author::text').getall()

for quote, author in zip(quotes, authors):
    print(f'"{quote}" - {author}')
```

### HTTP Fetcher Data Flow

```mermaid
graph LR
    URL["URL String"] --> Fetcher["scrapling.fetchers.Fetcher.get()"]
    Fetcher --> curl_cffi["curl_cffi HTTP Client"]
    curl_cffi --> Response["scrapling.fetchers.Response"]
    Response --> Parsing["scrapling.parser.Selector.css()"]
    
    Fetcher -.-> stealthy_headers["stealthy_headers"]
    Fetcher -.-> impersonate["impersonate (TLS fingerprint)"]
```

Sources: [docs/fetching/static.md:55-73](), [README.md:63-65]()

---

## Stealthy Browser Automation

For JavaScript-heavy websites or sites protected by anti-bot systems like Cloudflare, use `scrapling.fetchers.StealthyFetcher` (the unified browser fetcher) for full browser automation via Playwright with advanced stealth patches.

### Basic Browser Automation

```python
from scrapling.fetchers import StealthyFetcher

# Fetches page using a stealth browser instance
page = StealthyFetcher.fetch('https://quotes.toscrape.com/', headless=True)
quotes = page.css('.quote .text::text').getall()
```

### Advanced Anti-Bot Bypass

```python
from scrapling.fetchers import StealthyFetcher

# Automatically solves Cloudflare Turnstile and handles stealth waits
page = StealthyFetcher.fetch(
    'https://example.com',
    headless=True,
    network_idle=True,
    solve_cloudflare=True
)
content = page.css('.content').get()
```

### Natural Language to Code Entity Space: Fetching Subsystem

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Static["Static HTTP Request"]
        NL_Stealth["Stealth Browser Automation & Cloudflare Bypass"]
    end
    
    subgraph "CodeEntitySpace"
        CE_Fetcher["scrapling.fetchers.Fetcher"]
        CE_AsyncFetcher["scrapling.fetchers.AsyncFetcher"]
        CE_StealthyFetcher["scrapling.fetchers.StealthyFetcher"]
        CE_AsyncStealthyFetcher["scrapling.fetchers.AsyncStealthyFetcher"]
    end
    
    NL_Static --> CE_Fetcher
    NL_Static --> CE_AsyncFetcher
    NL_Stealth --> CE_StealthyFetcher
    NL_Stealth --> CE_AsyncStealthyFetcher
```

Sources: [README.md:70-76](), [docs/fetching/stealthy.md:8-72]()

---

## Session Management for Multiple Requests

Sessions reuse browser instances or HTTP connections across multiple requests for better performance and state management.

### HTTP Session

```python
from scrapling.fetchers import FetcherSession

# Connection and cookie persistence
with FetcherSession(impersonate='chrome') as session:
    page1 = session.get('https://quotes.toscrape.com/')
    page2 = session.get('https://quotes.toscrape.com/page/2/')
```

### Browser Session with Tab Pooling

```python
from scrapling.fetchers import AsyncStealthySession
import asyncio

async def scrape():
    # max_pages controls the tab pool size for concurrency
    async with AsyncStealthySession(max_pages=3, headless=True) as session:
        tasks = [
            session.fetch('https://example.com/page1'),
            session.fetch('https://example.com/page2'),
            session.fetch('https://example.com/page3'),
        ]
        results = await asyncio.gather(*tasks)
        return results

asyncio.run(scrape())
```

Sources: [docs/index.md:114-120](), [README.md:107-107]()

---

## Running Your First Spider

Spiders coordinate multi-page crawls with concurrent requests, automatic deduplication, and structured output.

```python
from scrapling.spiders import Spider, Response

class QuotesSpider(Spider):
    name = "quotes"
    start_urls = ["https://quotes.toscrape.com/"]
    
    async def parse(self, response: Response):
        # Extract quotes from current page
        for quote in response.css('.quote'):
            yield {
                "text": quote.css('.text::text').get(),
                "author": quote.css('.author::text').get(),
            }
        
        # Follow pagination link
        next_page = response.css('.next a::attr(href)').get()
        if next_page:
            yield response.follow(next_page)

# Run the spider
result = QuotesSpider().start()
print(f"Scraped {len(result.items)} quotes")
result.items.to_json("quotes.json")
```

### Spider Execution Architecture

```mermaid
graph TB
    Spider["scrapling.spiders.Spider"] --> start_method["start()"]
    start_method --> EventLoop["Asyncio Event Loop"]
    EventLoop --> Queue["Request Queue"]
    Queue --> Scheduler["Scheduler & Concurrency Control"]
    Scheduler --> Fetch["Session Fetcher"]
    Fetch --> parse["scrapling.spiders.Spider.parse()"]
    parse --> yield_item["yield Item -> ItemList"]
    parse --> yield_request["yield Request -> Queue"]
```

Sources: [README.md:78-90](), [docs/spiders/getting-started.md:17-48]()

---

## Adaptive Parsing for Website Changes

Scrapling can learn element signatures and relocate them after website redesigns using similarity algorithms.

```python
from scrapling.fetchers import StealthyFetcher

# Enable adaptive mode globally or per fetcher
StealthyFetcher.adaptive = True

# First run: save element signatures to local storage
page = StealthyFetcher.fetch('https://example.com')
products = page.css('.product', auto_save=True)

# Later, after website structure changes:
page = StealthyFetcher.fetch('https://example.com')
# Scrapling will find the elements even if the CSS selector no longer matches
products = page.css('.product', adaptive=True)
```

Sources: [README.md:70-76](), [docs/index.md:26-31]()

---

## Main Code Entities Quick Reference

| Entity | Purpose | Location | Documentation |
|--------|---------|----------|---------------|
| `Selector` | Parse HTML strings | `scrapling.parser` | [HTML Parsing and Selectors](#2.2) |
| `Fetcher` | Static HTTP requests | `scrapling.fetchers` | [Static HTTP Fetchers](#2.3.1) |
| `StealthyFetcher` | Stealth browser automation | `scrapling.fetchers` | [Stealthy Browser Fetcher](#2.3.2) |
| `FetcherSession` | HTTP session state | `scrapling.fetchers` | [Sessions and State Management](#2.4) |
| `Spider` | Crawl framework base | `scrapling.spiders` | [Getting Started with Spiders](#5.1) |
| `Response` | Unified response object | All fetchers | [Response Object](#2.1) |

Sources: [README.md:61-71](), [docs/index.md:106-120]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README_AR.md](docs/README_AR.md)
- [docs/README_CN.md](docs/README_CN.md)
- [docs/README_DE.md](docs/README_DE.md)
- [docs/README_ES.md](docs/README_ES.md)
- [docs/README_FR.md](docs/README_FR.md)
- [docs/README_JP.md](docs/README_JP.md)
- [docs/README_KR.md](docs/README_KR.md)
- [docs/README_PT_BR.md](docs/README_PT_BR.md)
- [docs/README_RU.md](docs/README_RU.md)
- [docs/index.md](docs/index.md)
- [scrapling/core/_shell_signatures.py](scrapling/core/_shell_signatures.py)
- [scrapling/engines/_browsers/_base.py](scrapling/engines/_browsers/_base.py)
- [scrapling/engines/_browsers/_page.py](scrapling/engines/_browsers/_page.py)
- [scrapling/engines/_browsers/_stealth.py](scrapling/engines/_browsers/_stealth.py)
- [scrapling/engines/_browsers/_types.py](scrapling/engines/_browsers/_types.py)
- [scrapling/engines/_browsers/_validators.py](scrapling/engines/_browsers/_validators.py)
- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/fetchers/stealth_chrome.py](scrapling/fetchers/stealth_chrome.py)
- [scrapling/spiders/cache.py](scrapling/spiders/cache.py)
- [scrapling/spiders/checkpoint.py](scrapling/spiders/checkpoint.py)
- [scrapling/spiders/engine.py](scrapling/spiders/engine.py)
- [scrapling/spiders/result.py](scrapling/spiders/result.py)
- [scrapling/spiders/spider.py](scrapling/spiders/spider.py)
- [scrapling/spiders/throttle.py](scrapling/spiders/throttle.py)
- [tests/spiders/test_cache.py](tests/spiders/test_cache.py)
- [tests/spiders/test_force_stop_checkpoint.py](tests/spiders/test_force_stop_checkpoint.py)
- [tests/spiders/test_throttle.py](tests/spiders/test_throttle.py)

</details>



This page details the high-level architecture of Scrapling, breaking down its core subsystems—the fetcher subsystem, the parser subsystem, the spider framework, and the AI layer—along with their interactions, data flows, and supporting components.

## System Overview

Scrapling is organized into a progressive architectural stack where high-level crawling and AI interfaces delegate execution to robust browser and HTTP engines, which in turn feed structured DOM trees into an adaptive parser subsystem.

Title: Scrapling High-Level System Architecture and Code Mapping
```mermaid
graph TB
    subgraph "User Entry Points"
        CLI["CLI Commands<br/>scrapling extract/install/mcp"]
        PythonAPI["Python API<br/>from scrapling import ..."]
        MCP["MCP Server<br/>scrapling mcp"]
    end
    
    subgraph "Core Architecture Tiers"
        Spider["Spider Framework<br/>Class: Spider, Request, Response<br/>scrapling/spiders/spider.py"]
        Fetcher["Fetcher Subsystem<br/>Class: Fetcher, AsyncFetcher, StealthyFetcher<br/>scrapling/fetchers"]
        Parser["Parser Subsystem<br/>Class: Selector, Selectors<br/>scrapling/parser"]
    end
    
    subgraph "Supporting Systems"
        Sessions["Session Management<br/>Class: SyncSession, AsyncSession, FetcherSession"]
        Network["Network Recording<br/>Class: NetworkRecorder"]
        Proxy["Proxy Management<br/>Class: ProxyRotator"]
    end
    
    CLI --> Fetcher
    CLI --> Parser
    PythonAPI --> Spider
    PythonAPI --> Fetcher
    PythonAPI --> Parser
    MCP --> Fetcher
    MCP --> Parser
    
    Spider --> Fetcher
    Spider --> Parser
    Fetcher --> Parser
    
    Fetcher --> Sessions
    Spider --> Sessions
    Spider --> Proxy
    Fetcher --> Proxy
    Sessions --> Network
```

Sources: [README.md:70-80](), [scrapling/engines/_browsers/_base.py:48-63]()

## Fetcher Subsystem Architecture

The fetcher subsystem abstracts network communications into two main execution paths: static HTTP requests via underlying `curl_cffi` integrations and stealthy browser automation managed through Patchright engines. Both paths expose a unified `Response` interface that inherits from the `Selector` class.

Title: Fetcher Subsystem and Session Routing
```mermaid
graph LR
    subgraph "Static Tier"
        F["Fetcher / AsyncFetcher"]
        FS["FetcherSession"]
    end
    
    subgraph "Stealth Browser Tier"
        SF["StealthyFetcher / AsyncStealthyFetcher"]
        SS["SyncSession / AsyncSession"]
        PP["PagePool"]
        NR["NetworkRecorder"]
    end
    
    subgraph "Output"
        Resp["Response Object<br/>Selector Inheritance"]
    end
    
    F --> FS
    FS --> Resp
    SF --> SS
    SS --> PP
    SS --> NR
    SS --> Resp
```

The browser automation tier utilizes `SyncSession` and `AsyncSession` base classes defined in `scrapling/engines/_browsers/_base.py:48-63` [scrapling/engines/_browsers/_base.py:48-63]() to manage tab pools via `PagePool` [scrapling/engines/_browsers/_base.py:57]() and background XHR/API interception via `NetworkRecorder` [scrapling/engines/_browsers/_base.py:56]().

Sources: [README.md:73](), [scrapling/engines/_browsers/_base.py:48-63]()

## Parser and Adaptive Subsystem Architecture

The parser subsystem ingests raw text or binary payloads, instantiating an `lxml` HTML tree wrapped by the `Selector` class. It supports CSS selectors, XPath expressions, text matching, regex queries, and similarity-based element relocation.

Title: Parser Engine and Adaptive Selection Data Flow
```mermaid
graph TB
    subgraph "Input Parsing"
        RawInput["Raw HTML Bytes/String"]
        DOMTree["lxml HTML Tree"]
        RawInput --> DOMTree
    end
    
    subgraph "Selector Engine"
        SelClass["Selector Class"]
        Methods["Query Methods<br/>• css()<br/>• xpath()<br/>• find_by_text()<br/>• find_similar()"]
        DOMTree --> SelClass
        SelClass --> Methods
    end
    subgraph "Adaptive Intelligence"
        AutoSave["auto_save=True"]
        Storage["SQLiteStorageSystem"]
        Adaptive["adaptive=True"]
        Matcher["SequenceMatcher"]
        AutoSave --> Storage
        Storage --> Adaptive
        Adaptive --> Matcher
        Matcher --> Methods
    end
    
    Methods --> Output["Selector / Selectors Collection"]
```

Sources: [README.md:74](), [docs/index.md:105-105]()

## Spider Framework Architecture

The Spider framework coordinates high-throughput concurrent execution. It utilizes an event loop managed by the `Spider` base class, a deduplication scheduler, and a `SessionManager` that routes requests to appropriate session instances.

Title: Spider Execution Loop and Request Routing
```mermaid
graph TB
    subgraph "Spider Class"
        UserSpider["Spider Definition<br/>start_urls, parse()"]
    end
    
    subgraph "Crawler Engine"
        Start["start() / stream()"]
        Sched["Scheduler Queue & Deduplication"]
        SessMgr["Session Manager"]
        UserSpider --> Start
        Start --> Sched
        Sched --> SessMgr
    end
    
    subgraph "Execution Pipeline"
        Req["Request Object"]
        Fetch["Fetcher Subsystem"]
        Parse["parse() Callback Generator"]
        SessMgr --> Req
        Req --> Fetch
        Fetch --> Parse
        Parse --> Sched
    end
```

Sources: [README.md:79-90](), [docs/index.md:78-90]()

## AI Layer and Agent Integration

Scrapling includes native primitives designed to interface with AI agents, LLM toolchains, and Model Context Protocol (MCP) servers. The browser session layer directly implements AI-targeted capabilities such as ARIA tree generation via `_snapshot` [scrapling/engines/_browsers/_base.py:163-174]().

Title: AI Layer and Browser ARIA Snapshot Integration
```mermaid
graph LR
    subgraph "AI Interfaces"
        MCP["MCP Server"]
        Agent["Agent Skill / LLM"]
    end
    
    subgraph "Browser Engine Layer"
        SyncSess["SyncSession / AsyncSession"]
        Snapshot["_snapshot()<br/>scrapling/engines/_browsers/_base.py"]
        Aria["ARIA Accessibility Snapshot"]
    end
    
    MCP --> SyncSess
    Agent --> SyncSess
    SyncSess --> Snapshot
    Snapshot --> Aria
```

Sources: [scrapling/engines/_browsers/_base.py:163-174]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/core/_types.py](scrapling/core/_types.py)
- [scrapling/core/custom_types.py](scrapling/core/custom_types.py)
- [scrapling/core/storage.py](scrapling/core/storage.py)
- [scrapling/core/translator.py](scrapling/core/translator.py)
- [scrapling/engines/toolbelt/custom.py](scrapling/engines/toolbelt/custom.py)
- [scrapling/parser.py](scrapling/parser.py)

</details>



This page documents the fundamental building blocks of Scrapling, focusing on the core components that power the library's functionality. These components form the foundation upon which all other features are built, bridging networking, parsing, and data handling.

## Overview of Core Components

Scrapling's architecture is built around two primary systems:
1. **HTML Parsing System** - Centered on the `Selector` class (`scrapling/parser.py`), it handles HTML tree construction via `lxml` and provides a rich interface for selecting and manipulating elements [scrapling/parser.py:77-107]().
2. **Fetcher System** - Responsible for retrieving content from the web using various strategies, from static HTTP requests via `Fetcher` and `AsyncFetcher` (`scrapling/fetchers/requests.py`) to dynamic and stealthy browser automation (`scrapling/fetchers/__init__.py`).

These components are unified by a common `Response` object (`scrapling/engines/toolbelt/custom.py`) that combines networking metadata with parsing capabilities [scrapling/engines/toolbelt/custom.py:31-86]().

### System Architecture Diagram
The following diagram bridges the high-level concepts to the specific code entities found in the repository.

```mermaid
graph TB
    subgraph "CoreEntities"
        Parser["Selector<br/>(scrapling/parser.py)"]
        Resp["Response<br/>(scrapling/engines/toolbelt/custom.py)"]
        CustomTypes["TextHandler_&_AttributesHandler<br/>(scrapling/core/custom_types.py)"]
    end
    
    subgraph "ExternalInteraction"
        StaticStorage["SQLiteStorageSystem<br/>(scrapling/core/storage.py)"]
        WebContent["TargetWebResource"]
    end
    
    Resp -->|"Inherits_from"| Parser
    WebContent -->|"Data_for"| Resp
    Parser -->|"Uses"| StaticStorage
    Parser -->|"Returns"| CustomTypes
```
Sources: [scrapling/parser.py:77-91](), [scrapling/engines/toolbelt/custom.py:31-42](), [scrapling/core/storage.py:74-79](), [scrapling/core/custom_types.py:29-30]()

---

## Response Object

The `Response` object is the primary result of any fetch operation [scrapling/engines/toolbelt/custom.py:31-33](). It acts as a bridge between the network layer and the parsing layer. It contains networking metadata (status codes, headers, cookies, history) and integrates with the `Selector` class, allowing you to run CSS or XPath queries directly on the returned data [scrapling/engines/toolbelt/custom.py:34-86](). It also provides helper methods like `markdown()` and `follow()` for spider workflows [scrapling/engines/toolbelt/custom.py:92-170]().

For details, see [Response Object](#2.1).

Sources: [scrapling/engines/toolbelt/custom.py:31-86]()

---

## HTML Parsing and Selectors

Scrapling uses a specialized `Selector` class that wraps `lxml.html.HtmlElement` [scrapling/parser.py:165-170](). It supports standard W3C selectors and extends them with powerful features like adaptive parsing and pseudo-elements.

### Key Features
* **Selector Engines**: Supports `css()`, `xpath()`, and `find_all()` for DOM traversal.
* **Pseudo-elements**: Supports `::text` and `::attr(name)` via a custom `HTMLTranslator` and `TranslatorMixin` which extend the standard `cssselect` functionality [scrapling/core/translator.py:80-127]().
* **Adaptive Parsing**: Can relocate elements even if the site structure changes by using the `StorageSystemMixin` and `SQLiteStorageSystem` to compare element similarity [scrapling/core/storage.py:14-16](), [scrapling/core/storage.py:74-79]().

For details, see [HTML Parsing and Selectors](#2.2).

Sources: [scrapling/parser.py:77-94](), [scrapling/core/translator.py:80-84](), [scrapling/core/storage.py:74-79]()

---

## Fetchers Overview

Fetchers are the entry points for making requests. Scrapling provides a unified interface across static HTTP fetching and stealthy browser automation.

For details, see [Fetchers Overview](#2.3).

---

## Sessions and State Management

Sessions allow for persistence across multiple requests. This includes connection and browser reuse, cookie and storage-state persistence, and tab pooling with `max_pages`.

For details, see [Sessions and State Management](#2.4).

---

## Custom Types and Handlers

To make data extraction cleaner, Scrapling returns specialized string-like objects instead of raw Python strings:

### Code Entity Association Diagram
This diagram shows how internal data types map to the user-facing extraction methods within `scrapling/parser.py` and `scrapling/core/custom_types.py`.

```mermaid
graph LR
    subgraph "SelectorAttributes"
        Attrib["Selector.__attributes"]
        Text["Selector.__text"]
    end

    subgraph "CustomTypeEntities"
        AH["AttributesHandler<br/>(scrapling/core/custom_types.py)"]
        TH["TextHandler<br/>(scrapling/core/custom_types.py)"]
        THs["TextHandlers<br/>(scrapling/core/custom_types.py)"]
    end

    Attrib -->|"Mapped_to"| AH
    Text -->|"Mapped_to"| TH
    THs -->|"Collection_of"| TH
```
Sources: [scrapling/core/custom_types.py:29-30](), [scrapling/parser.py:137-138]()

* **TextHandler**: A `str` subclass with built-in `clean()` for whitespace normalization, `re()` for regex matching, and `json()` for direct parsing of JSON strings [scrapling/core/custom_types.py:29-125]().
* **AttributesHandler**: A specialized mapping that provides enhanced access to element attributes [scrapling/core/custom_types.py:37]().

For details, see [Custom Types and Handlers](#2.5).

Sources: [scrapling/core/custom_types.py:29-30](), [scrapling/core/custom_types.py:104-125](), [scrapling/parser.py:137-138]()

---

# Page: Response Object

# Response Object

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/proxy-rotation.md](docs/api-reference/proxy-rotation.md)
- [docs/api-reference/response.md](docs/api-reference/response.md)
- [docs/api-reference/spiders.md](docs/api-reference/spiders.md)
- [scrapling/core/_types.py](scrapling/core/_types.py)
- [scrapling/core/custom_types.py](scrapling/core/custom_types.py)
- [scrapling/core/storage.py](scrapling/core/storage.py)
- [scrapling/core/translator.py](scrapling/core/translator.py)
- [scrapling/engines/toolbelt/custom.py](scrapling/engines/toolbelt/custom.py)
- [scrapling/parser.py](scrapling/parser.py)

</details>



## Purpose and Scope

The `Response` class is Scrapling's unified interface for all HTTP and browser responses, regardless of which fetcher produces them. It bridges the fetching layer and the parsing layer by extending the `Selector` class (`[scrapling/engines/toolbelt/custom.py:31]()`), providing both HTTP metadata (status codes, headers, cookies, history) and full HTML/DOM parsing capabilities through a single consistent API.

This document covers the `Response` class structure, its HTTP metadata attributes, its creation process via `ResponseFactory`, and its core navigation and conversion methods (`follow`, `urljoin`, `markdown`, `json`). For details on HTML selection methods inherited from `Selector`, see **2.2. HTML Parsing and Selectors**. For details on fetcher backends, see **2.3. Fetchers Overview**.

Sources: [scrapling/engines/toolbelt/custom.py:31-42](), [scrapling/engines/toolbelt/custom.py:44-86]()

---

## Class Hierarchy and Relationship to Selector

The `Response` class inherits from `Selector` (`[scrapling/engines/toolbelt/custom.py:31]`). While `Selector` wraps an `lxml.html.HtmlElement` tree to provide CSS, XPath, and text search operations (`[scrapling/parser.py:7-161]()`), `Response` decorates this tree with transport-layer properties (`status`, `headers`, `cookies`) and spider integration features (`follow`, `meta`, `request`).

### System Entity Map: Response and Selector Architecture
```mermaid
graph TB
    subgraph "ParserLayer"
        SelectorClass["Selector <br/>[scrapling/parser.py:77] <br/>━━━━━━━<br/>lxml.HtmlElement wrapper<br/>CSS/XPath selection<br/>DOM navigation"]
    end
    
    subgraph "ResponseLayer"
        ResponseClass["Response <br/>[scrapling/engines/toolbelt/custom.py:31] <br/>━━━━━━━<br/>Extends Selector<br/>+ HTTP metadata<br/>+ follow() method<br/>+ markdown() conversion"]
    end
    
    subgraph "HTTPAttributes"
        StatusAttr["status: int <br/>[scrapling/engines/toolbelt/custom.py:65]"]
        ReasonAttr["reason: str <br/>[scrapling/engines/toolbelt/custom.py:67]"]
        CookiesAttr["cookies: Tuple | Dict <br/>[scrapling/engines/toolbelt/custom.py:68]"]
        HeadersAttr["headers: Dict <br/>[scrapling/engines/toolbelt/custom.py:69]"]
        ReqHeadersAttr["request_headers: Dict <br/>[scrapling/engines/toolbelt/custom.py:70]"]
        HistoryAttr["history: List <br/>[scrapling/engines/toolbelt/custom.py:71]"]
        MetaAttr["meta: Dict <br/>[scrapling/engines/toolbelt/custom.py:84]"]
    end
    
    subgraph "MethodsAndHelpers"
        MarkdownMethod["markdown() <br/>[scrapling/engines/toolbelt/custom.py:92]"]
        FollowMethod["follow() <br/>[scrapling/engines/toolbelt/custom.py:108]"]
        UrlJoinMethod["urljoin() <br/>[scrapling/parser.py:3]"]
        BodyProperty["body property <br/>[scrapling/engines/toolbelt/custom.py:87]"]
    end
    
    SelectorClass --> ResponseClass
    ResponseClass --> StatusAttr
    ResponseClass --> ReasonAttr
    ResponseClass --> CookiesAttr
    ResponseClass --> HeadersAttr
    ResponseClass --> ReqHeadersAttr
    ResponseClass --> HistoryAttr
    ResponseClass --> MetaAttr
    ResponseClass --> MarkdownMethod
    ResponseClass --> FollowMethod
    ResponseClass --> UrlJoinMethod
    ResponseClass --> BodyProperty
```

Sources: [scrapling/parser.py:77-173](), [scrapling/engines/toolbelt/custom.py:31-86]()

---

## HTTP Metadata Properties and Attributes

The `Response` object populates its attributes during initialization (`[scrapling/engines/toolbelt/custom.py:44-86]()`). These properties provide full visibility into the completed network transaction.

### Core Attributes Table

| Attribute | Type | Description | Source Reference |
|-----------|------|-------------|------------------|
| `status` | `int` | HTTP status code (e.g., 200, 404, 500) | [scrapling/engines/toolbelt/custom.py:65]() |
| `method` | `str` | HTTP method used (default "GET") | [scrapling/engines/toolbelt/custom.py:66]() |
| `reason` | `str` | HTTP status reason phrase (e.g., "OK") | [scrapling/engines/toolbelt/custom.py:67]() |
| `cookies` | `Tuple[Dict[str, str], ...] \| Dict[str, str]` | Response cookies extracted from headers/engine | [scrapling/engines/toolbelt/custom.py:68]() |
| `headers` | `Dict` | Response headers dictionary | [scrapling/engines/toolbelt/custom.py:69]() |
| `request_headers` | `Dict` | Request headers sent with the request | [scrapling/engines/toolbelt/custom.py:70]() |
| `history` | `List` | List of redirect responses encountered prior to final response | [scrapling/engines/toolbelt/custom.py:71]() |
| `meta` | `Dict[str, Any]` | User-defined metadata dictionary (e.g., proxy details) | [scrapling/engines/toolbelt/custom.py:84]() |
| `request` | `Optional[Request]` | Associated spider Request object (assigned by crawler) | [scrapling/engines/toolbelt/custom.py:85]() |
| `url` | `str` | Final response URL (inherited from Selector) | [scrapling/parser.py:131]() |
| `encoding` | `str` | Character encoding (default "utf-8") | [scrapling/parser.py:133]() |

### Raw Body Access

The `body` property returns the raw response content as `bytes`, safely casting the underlying internal raw body storage (`[scrapling/engines/toolbelt/custom.py:87-90]()`).

Sources: [scrapling/engines/toolbelt/custom.py:44-90]()

---

## Core Methods

### `follow()` Method

The `follow()` method simplifies creating subsequent spider `Request` objects from links found within the current response (`[scrapling/engines/toolbelt/custom.py:108-170]()`). It automatically resolves relative URLs using `urljoin()`, inherits session configuration from the parent request, and updates referer headers.

#### Logic Flow: Follow Execution
```mermaid
graph LR
    subgraph "InputArguments"
        URLArg["url: str"]
        CallbackArg["callback: Callable"]
        Kwargs["kwargs: Any"]
    end
    
    subgraph "ValidationAndInheritance"
        CheckRequest["Verify self.request exists <br/>[scrapling/engines/toolbelt/custom.py:139]"]
        FilterSession["Filter non-inheritable kwargs <br/>[scrapling/engines/toolbelt/custom.py:143]"]
        MergeKwargs["Merge session kwargs <br/>[scrapling/engines/toolbelt/custom.py:147]"]
    end
    
    subgraph "RefererAndConstruction"
        ApplyReferer["Set referer header to self.url <br/>[scrapling/engines/toolbelt/custom.py:149]"]
        CreateRequest["Instantiate Request <br/>[scrapling/engines/toolbelt/custom.py:162]"]
    end
    
    URLArg --> CheckRequest
    CallbackArg --> CheckRequest
    Kwargs --> CheckRequest
    CheckRequest --> FilterSession
    FilterSession --> MergeKwargs
    MergeKwargs --> ApplyReferer
    ApplyReferer --> CreateRequest
```

Sources: [scrapling/engines/toolbelt/custom.py:108-170]()

### `urljoin()` Method

Inherited from Python's standard `urllib.parse.urljoin` via the `Selector` base class (`[scrapling/parser.py:3]()`), `urljoin()` constructs absolute URLs relative to the response's current `url` attribute. This is utilized internally by `follow()` (`[scrapling/engines/toolbelt/custom.py:163]()`) and available for custom link extraction logic.

Sources: [scrapling/parser.py:3]()

### `markdown()` Method

The `markdown()` method converts the response content (or a scoped CSS selection) into clean Markdown, stripping noise tags like scripts, styles, and prompt-injection vectors (`[scrapling/engines/toolbelt/custom.py:92-106]()`). This format is used for LLM agent integration and RAG workflows.

*   `css_selector`: Optional CSS query to convert only matching elements (`[scrapling/engines/toolbelt/custom.py:98]()`).
*   `main_content_only`: If set to `True`, restricts conversion to the `<body>` element (`[scrapling/engines/toolbelt/custom.py:99]()`).

Sources: [scrapling/engines/toolbelt/custom.py:92-106]()

### JSON Parsing

For API endpoints or JSON responses, raw body data or text can be parsed using JSON helpers. Since `Response` inherits from `Selector`, text extraction properties or direct parsing of `response.body` via `orjson.loads()` (`[scrapling/core/custom_types.py:5]()`) provides high-performance JSON conversion.

Sources: [scrapling/core/custom_types.py:5](), [scrapling/engines/toolbelt/custom.py:31]()

---

## Response Creation via ResponseFactory

Different fetcher backends (Playwright browsers vs. `curl_cffi` HTTP clients) produce distinct native response structures. Scrapling unifies these via `ResponseFactory`, which maps external response objects into standard `Response` instances.

Sources: [scrapling/engines/toolbelt/convertor.py:17-246]()

---

# Page: HTML Parsing and Selectors

# HTML Parsing and Selectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks.py](benchmarks.py)
- [docs/api-reference/selector.md](docs/api-reference/selector.md)
- [docs/development/adaptive_storage_system.md](docs/development/adaptive_storage_system.md)
- [docs/development/scrapling_custom_types.md](docs/development/scrapling_custom_types.md)
- [docs/parsing/adaptive.md](docs/parsing/adaptive.md)
- [docs/parsing/main_classes.md](docs/parsing/main_classes.md)
- [docs/parsing/selection.md](docs/parsing/selection.md)
- [docs/tutorials/migrating_from_beautifulsoup.md](docs/tutorials/migrating_from_beautifulsoup.md)
- [scrapling/core/_types.py](scrapling/core/_types.py)
- [scrapling/core/custom_types.py](scrapling/core/custom_types.py)
- [scrapling/core/mixins.py](scrapling/core/mixins.py)
- [scrapling/core/storage.py](scrapling/core/storage.py)
- [scrapling/core/translator.py](scrapling/core/translator.py)
- [scrapling/engines/toolbelt/custom.py](scrapling/engines/toolbelt/custom.py)
- [scrapling/parser.py](scrapling/parser.py)
- [tests/parser/test_general.py](tests/parser/test_general.py)
- [tests/parser/test_parser_advanced.py](tests/parser/test_parser_advanced.py)
- [tests/parser/test_selector_generation.py](tests/parser/test_selector_generation.py)

</details>



This page documents the HTML parsing and selection system in Scrapling, centered around the `Selector` class defined in `[scrapling/parser.py:77-1051]()`. It covers selection methods (CSS, XPath, BeautifulSoup-style, text-based, similarity-based), DOM navigation, element properties, and enhanced return types. For information about `Response` objects that wrap HTTP/browser responses, see [Response Object](). For adaptive element relocation features, see [Adaptive Parsing and Element Relocation]().

## Selector Class Architecture

The `Selector` class wraps `lxml.html.HtmlElement` objects while maintaining a simpler, more Pythonic interface. It can be instantiated directly with HTML content or used indirectly through `Response` objects. The class avoids inheriting directly from `lxml.html.HtmlElement` to ensure picklability, addressing a known limitation in `lxml` `[scrapling/parser.py:111-114]()`.

Title: Selector System Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        DirectHTML["Direct HTML String Input"]
        HTTPResp["HTTP Response Object"]
        BrowserResp["Browser Response Object"]
    end
    
    subgraph "Code Entity Space"
        SelectorInit["Selector.__init__<br/>[scrapling/parser.py:92-182]"]
        LxmlParser["HTMLParser<br/>lxml.etree"]
        RootElement["_root: HtmlElement<br/>[scrapling/parser.py:82]"]
        CSS["Selector.css()<br/>[scrapling/parser.py:564-623]"]
        XPath["Selector.xpath()<br/>[scrapling/parser.py:624-693]"]
        FindAll["Selector.find_all()<br/>[scrapling/parser.py:694-777]"]
        FindByText["Selector.find_by_text()<br/>[scrapling/parser.py:779-827]"]
        FindByRegex["Selector.find_by_regex()<br/>[scrapling/parser.py:829-877]"]
        FindSimilar["Selector.find_similar()<br/>[scrapling/parser.py:879-942]"]
        SingleElement["Selector<br/>[scrapling/parser.py:77]"]
        MultiElement["Selectors<br/>[scrapling/parser.py:1053-1355]"]
        TextOutput["TextHandler<br/>[scrapling/core/custom_types.py:29-203]"]
        AttribOutput["AttributesHandler<br/>[scrapling/core/custom_types.py:206-275]"]
    end
    
    DirectHTML --> SelectorInit
    HTTPResp --> SelectorInit
    BrowserResp --> SelectorInit
    
    SelectorInit --> LxmlParser
    LxmlParser --> RootElement
    
    RootElement --> CSS
    RootElement --> XPath
    RootElement --> FindAll
    RootElement --> FindByText
    RootElement --> FindByRegex
    RootElement --> FindSimilar
    
    CSS --> MultiElement
    XPath --> MultiElement
    FindAll --> MultiElement
    FindByText --> MultiElement
    FindByRegex --> MultiElement
    FindSimilar --> MultiElement
    
    SingleElement --> TextOutput
    SingleElement --> AttribOutput
    MultiElement --> TextOutput
    MultiElement --> AttribOutput
```
Sources: `[scrapling/parser.py:77-1355]()`, `[scrapling/core/custom_types.py:29-275]()`

### Initialization Parameters

The `Selector` class accepts the following initialization parameters `[scrapling/parser.py:92-105()`]:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `content` | `str \| bytes` | `None` | HTML content to parse `[scrapling/parser.py:143-148]()` |
| `url` | `str` | `""` | Base URL for relative URL resolution `[scrapling/parser.py:131]()` |
| `encoding` | `str` | `"utf-8"` | Character encoding for parsing `[scrapling/parser.py:133]()` |
| `huge_tree` | `bool` | `True` | Enable parsing large HTML documents to protect from memory exhaustion `[scrapling/parser.py:117-119]()` |
| `root` | `HtmlElement` | `None` | Pre-parsed etree object; takes highest priority `[scrapling/parser.py:119-121]()` |
| `keep_comments` | `bool` | `False` | Preserve HTML comments `[scrapling/parser.py:121-122]()` |
| `adaptive` | `bool` | `False` | Enable adaptive element tracking `[scrapling/parser.py:100]()` |
| `storage` | `StorageSystemMixin` | `SQLiteStorageSystem` | Storage backend class for adaptive features `[scrapling/parser.py:102]()` |

Sources: `[scrapling/parser.py:92-182]()`

## Selection Methods

Scrapling provides primary selection methods optimized for different querying intentions:

Title: Selection Method Dispatch and Execution
```mermaid
graph TB
    subgraph "Natural Language Space"
        CSSIntent["Query elements using CSS3 syntax"]
        XPathIntent["Query nodes using XPath 1.0 syntax"]
        BSIntent["Query elements using BeautifulSoup-style filters"]
        TextIntent["Query elements by text content or regex"]
        SimIntent["Query elements similar to target element"]
    end
    
    subgraph "Code Entity Space"
        CSS["Selector.css()<br/>[scrapling/parser.py:564-623]"]
        XPath["Selector.xpath()<br/>[scrapling/parser.py:624-693]"]
        FindAll["Selector.find_all()<br/>[scrapling/parser.py:694-777]"]
        FindByText["Selector.find_by_text()<br/>[scrapling/parser.py:779-827]"]
        FindByRegex["Selector.find_by_regex()<br/>[scrapling/parser.py:829-877]"]
        FindSimilar["Selector.find_similar()<br/>[scrapling/parser.py:879-942]"]
        Translator["css_to_xpath()<br/>[scrapling/core/translator.py:131-134]"]
        Relocate["relocate()<br/>[scrapling/parser.py:519-562]"]
        Score["__calculate_similarity_score<br/>[scrapling/parser.py:944-1050]"]
    end
    
    CSSIntent --> CSS
    XPathIntent --> XPath
    BSIntent --> FindAll
    TextIntent --> FindByText
    TextIntent --> FindByRegex
    SimIntent --> FindSimilar
    
    CSS --> Translator
    Translator --> XPath
    FindAll --> CSS
    FindByText --> XPath
    FindByRegex --> XPath
    FindSimilar --> Relocate
    Relocate --> Score
```
Sources: `[scrapling/parser.py:564-942]()`, `[scrapling/core/translator.py:131-134]()`

### CSS and XPath Selectors

The `css()` method `[scrapling/parser.py:564-623]()` provides CSS3 support via `cssselect`. It includes custom pseudo-elements like `::text` and `::attr(name)` implemented in the `HTMLTranslator` `[scrapling/core/translator.py:80-127]()`. The `xpath()` method `[scrapling/parser.py:624-693]()` supports standard XPath 1.0 with variable binding `[scrapling/parser.py:656]()`.

Sources: `[scrapling/parser.py:564-693]()`, `[scrapling/core/translator.py:80-127]()`

### BeautifulSoup-Style `find_all`

The `find_all()` method `[scrapling/parser.py:694-777]()` provides a familiar interface for users migrating from BeautifulSoup. It handles Python reserved words like `class_` and `for_` by mapping them to their HTML equivalents `[scrapling/parser.py:51-54]()`.

```python
# By tag and class
products = page.find_all('div', class_='product')
# By multiple tags
items = page.find_all(['a', 'button'])
# By regex
import re
headings = page.find_all(re.compile(r'^h[1-6]$'))
```
Sources: `[scrapling/parser.py:694-777]()`, `[scrapling/parser.py:51-54]()`

### Text and Regex Selection

- `find_by_text()`: Finds elements based on direct text content. Supports `partial`, `case_sensitive`, and `clean_match` flags `[scrapling/parser.py:779-827]()`.
- `find_by_regex()`: Finds elements matching a regex pattern or compiled `Pattern` object `[scrapling/parser.py:829-877]()`.

Sources: `[scrapling/parser.py:779-877]()`

### Similarity-Based Selection

The `find_similar()` method `[scrapling/parser.py:879-942]()` locates elements similar to the current one by comparing tag names, attributes, and DOM position using a similarity scoring algorithm `[scrapling/parser.py:944-1050]()`. It is particularly useful for finding list items when only one is known `[scrapling/parser.py:883-890]()`.

Sources: `[scrapling/parser.py:879-1050]()`

## DOM Navigation

`Selector` provides properties for navigating the DOM tree by wrapping `lxml` axis methods `[scrapling/parser.py:386-462]()`:

| Property/Method | Return Type | Description |
|----------------|-------------|-------------|
| `parent` | `Selector \| None` | Parent element `[scrapling/parser.py:386-389]()` |
| `children` | `Selectors` | Direct children `[scrapling/parser.py:400-408]()` |
| `siblings` | `Selectors` | Parent's other children `[scrapling/parser.py:411-415]()` |
| `next` | `Selector \| None` | Next sibling element `[scrapling/parser.py:441-450]()` |
| `previous` | `Selector \| None` | Previous sibling element `[scrapling/parser.py:453-462]()` |
| `iterancestors()` | `Generator` | Generator of ancestors `[scrapling/parser.py:417-422]()` |

Sources: `[scrapling/parser.py:386-462]()`

## Enhanced Return Types

Scrapling uses specialized classes to enhance standard Python types:

### TextHandler and TextHandlers

`TextHandler` `[scrapling/core/custom_types.py:29-203]()` extends `str` with methods like `clean()` `[scrapling/core/custom_types.py:104]()` for whitespace normalization, `re()` `[scrapling/core/custom_types.py:148]()` for regex matching, and `json()` `[scrapling/core/custom_types.py:121]()` for parsing JSON strings. `TextHandlers` `[scrapling/core/custom_types.py:278-345]()` is a list-like collection of these strings.

Sources: `[scrapling/core/custom_types.py:29-345]()`

### AttributesHandler

`AttributesHandler` `[scrapling/core/custom_types.py:206-275]()` provides dictionary-like access to element attributes with extra methods like `search_values()` `[scrapling/core/custom_types.py:229]()` and `json_string()` `[scrapling/core/custom_types.py:249]()` for attributes containing JSON.

Sources: `[scrapling/core/custom_types.py:206-275]()`

### Selectors Collection

The `Selectors` class `[scrapling/parser.py:1053-1355]()` is a list of `Selector` objects. It allows batch operations:
- `css()`/`xpath()`: Applies selection to all contained elements `[scrapling/parser.py:1172-1192]()`.
- `getall()`: Extracts HTML/text from all elements `[scrapling/parser.py:1202-1212]()`.
- `filter()`: Filters the collection using a callable `[scrapling/parser.py:1273-1280]()`.

Sources: `[scrapling/parser.py:1053-1355]()`

## Element Properties

| Property | Return Type | Description |
|----------|-------------|-------------|
| `tag` | `str` | Tag name or `"#text"` for text nodes `[scrapling/parser.py:260-266]()` |
| `text` | `TextHandler` | Direct text content of the element `[scrapling/parser.py:268-277]()` |
| `attrib` | `AttributesHandler` | Element attributes `[scrapling/parser.py:336-342]()` |
| `html_content` | `TextHandler` | Outer HTML string `[scrapling/parser.py:345-352]()` |
| `get_all_text()` | `TextHandler` | Recursive text content with configurable separators and tag filtering `[scrapling/parser.py:279-329]()` |

Sources: `[scrapling/parser.py:260-352]()`

---

# Page: Fetchers Overview

# Fetchers Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-skill/Scrapling-Skill/references/fetching/static.md](agent-skill/Scrapling-Skill/references/fetching/static.md)
- [agent-skill/Scrapling-Skill/references/fetching/stealthy.md](agent-skill/Scrapling-Skill/references/fetching/stealthy.md)
- [docs/benchmarks.md](docs/benchmarks.md)
- [docs/cli/extract-commands.md](docs/cli/extract-commands.md)
- [docs/cli/interactive-shell.md](docs/cli/interactive-shell.md)
- [docs/cli/overview.md](docs/cli/overview.md)
- [docs/fetching/choosing.md](docs/fetching/choosing.md)
- [docs/fetching/static.md](docs/fetching/static.md)
- [docs/fetching/stealthy.md](docs/fetching/stealthy.md)
- [docs/overview.md](docs/overview.md)
- [scrapling/fetchers/__init__.py](scrapling/fetchers/__init__.py)

</details>



This page introduces Scrapling's fetcher subsystem, explaining the differences between static HTTP and stealthy browser fetchers, when to use each, and how they share a unified response interface [docs/fetching/choosing.md:12-27](). 

For information about HTML parsing once content is fetched, see [Response Object](#2.1) and [HTML Parsing and Selectors](#2.2).

## Overview

Fetchers are the primary entry point for web content retrieval in Scrapling. All fetchers have separate session classes to keep sessions running, improving performance by reusing connections or browser instances [docs/fetching/choosing.md:4]().

Scrapling implements a two-tier fetcher architecture balancing speed, capabilities, and stealth [docs/fetching/choosing.md:12-27]():

1. **Static HTTP Fetchers** — Fast HTTP requests using `curl_cffi` with TLS impersonation [docs/fetching/static.md:3]() (`Fetcher` and `AsyncFetcher`) [scrapling/fetchers/__init__.py:11-12]().
2. **Stealthy Browser Fetcher** — Advanced browser automation with anti-detection and Cloudflare bypass capabilities [docs/fetching/stealthy.md:1-8]() (`StealthyFetcher`) [scrapling/fetchers/__init__.py:14]().

Each fetcher returns a unified `Response` object [docs/fetching/choosing.md:85](), which inherits from the `Selector` class [docs/fetching/choosing.md:69-70]().

## Two Fetcher Families

The following diagram bridges the high-level fetcher concepts to their specific code entities in the codebase.

**Fetcher Architecture Map**

```mermaid
graph TB
    subgraph "Static HTTP Engine"
        Fetcher["Fetcher"]
        AsyncFetcher["AsyncFetcher"]
        FetcherSession["FetcherSession"]
        Fetcher --- FetcherSession
        AsyncFetcher --- FetcherSession
        FetcherSession --> CurlCffi["curl_cffi engine"]
    end
    
    subgraph "Stealthy Browser Engine"
        StealthyFetcher["StealthyFetcher"]
        StealthySession["StealthySession"]
        AsyncStealthySession["AsyncStealthySession"]
        StealthyFetcher --- StealthySession
        StealthyFetcher --- AsyncStealthySession
        StealthySession --> Patchright["Playwright / Patchright engine"]
    end
    
    CurlCffi --> Response["Response Object"]
    Patchright --> Response
```

Sources: [scrapling/fetchers/__init__.py:10-17](), [docs/fetching/static.md:3-8](), [docs/fetching/stealthy.md:1-8]()

## Fetcher Type Comparison

The following table compares the available fetcher types across key dimensions:

| Feature | Static HTTP (`Fetcher`/`AsyncFetcher`) | Stealthy Browser (`StealthyFetcher`) |
| :--- | :--- | :--- |
| **Technology** | `curl_cffi` (TLS Impersonation) | Playwright with stealth patches |
| **Relative Speed** | 🐇🐇🐇🐇🐇 (Fastest) | 🐇🐇🐇 (Medium) |
| **Stealth Level** | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| **JavaScript Loading** | ❌ No | ✅ Full support |
| **HTTP/3 Support** | ✅ Yes | Browser default |
| **Anti-Bot Bypass** | TLS Fingerprint Impersonation | Cloudflare Turnstile, CDP/WebRTC leak patching |
| **Best Used For** | APIs, basic scraping, high-throughput | Dynamically loaded websites (SPAs), hard protections |

Sources: [docs/fetching/choosing.md:17-33](), [docs/fetching/static.md:3-8](), [docs/fetching/stealthy.md:1-8]()

## Type 1: Static HTTP Fetchers

Static HTTP Fetchers (`Fetcher` and `AsyncFetcher`) provide rapid and lightweight HTTP requests without browser overhead [docs/fetching/static.md:3](). They use `curl_cffi` for protocol-level browser impersonation, allowing requests to mimic real browser TLS fingerprints and support HTTP/3 [docs/fetching/static.md:8-34]().

### Key Capabilities
- **Browser Impersonation**: Mimic specific browser TLS fingerprints like `"chrome"`, `"firefox"`, or `"safari"` [docs/fetching/static.md:33]().
- **Stealthy Headers**: Automatically generate realistic browser headers matching the impersonated version [docs/fetching/static.md:28]().
- **HTTP Methods**: Full support for `GET`, `POST`, `PUT`, and `DELETE` requests [docs/fetching/static.md:60-116]().

For details, see [Static HTTP Fetchers](#2.3.1).

Sources: [docs/fetching/static.md:1-54](), [scrapling/fetchers/__init__.py:10-13]()

## Type 2: Stealthy Browser Fetcher

The `StealthyFetcher` (along with its asynchronous counterpart) loads JavaScript-heavy web pages and automates Chromium or Google Chrome with built-in anti-detection and evasion patches [docs/fetching/stealthy.md:1-8]().

### Key Capabilities
- **Cloudflare Bypass**: Automatically solves Cloudflare Turnstile and Interstitial challenges using `solve_cloudflare=True` [docs/fetching/stealthy.md:67]().
- **Anti-Detection**: Patches CDP runtime leaks, WebRTC leaks, injects canvas noise, and neutralizes headless detection [docs/fetching/stealthy.md:65-72]().
- **Flexible Execution**: Supports bundled Chromium, local real Chrome (`real_chrome=True`), or remote CDP connections (`cdp_url`) [docs/fetching/stealthy.md:37-60]().

For details, see [Stealthy Browser Fetcher](#2.3.2).

Sources: [docs/fetching/stealthy.md:1-72](), [scrapling/fetchers/__init__.py:14-16]()

## Session Management

Both fetcher families support session-based usage to maintain persistent state (cookies, headers, browser contexts) and improve performance through connection or tab reuse [docs/fetching/choosing.md:9]().

**Entity Relationship: Sessions and Fetchers**

```mermaid
graph LR
    subgraph "Fetcher Classes"
        F1["Fetcher / AsyncFetcher"]
        F2["StealthyFetcher"]
    end

    subgraph "Session Classes"
        S1["FetcherSession"]
        S2["StealthySession / AsyncStealthySession"]
    end

    F1 -- "managed by" --> S1
    F2 -- "managed by" --> S2
    
    S1 -- "persists" --> State1["HTTP Cookies & Headers"]
    S2 -- "persists" --> State2["Browser Context & Tab Pool"]
```

Sources: [scrapling/fetchers/__init__.py:10-17](), [docs/fetching/choosing.md:9]()

### Session Classes
- **Static Sessions**: `FetcherSession` for persistent HTTP connection pooling and cookie tracking [scrapling/fetchers/__init__.py:13]().
- **Stealthy Sessions**: `StealthySession` and `AsyncStealthySession` for browser context and tab reuse [scrapling/fetchers/__init__.py:15-16]().

For details, see [Sessions and State Management](#2.4).

Sources: [scrapling/fetchers/__init__.py:10-17](), [docs/fetching/choosing.md:9]()

## Unified Response Interface

Every fetcher returns a `Response` object [docs/fetching/choosing.md:9](). This object is an extension of the `Selector` class that includes transport metadata and network diagnostic properties [docs/fetching/choosing.md:69-84]().

### Response Attributes and Features
The `Response` object provides direct access to network details alongside parsing methods [docs/fetching/choosing.md:69-92]():
- `status`: HTTP response status code [docs/fetching/choosing.md:75]().
- `reason`: HTTP status message [docs/fetching/choosing.md:76]().
- `headers`: Response headers dictionary [docs/fetching/choosing.md:78]().
- `cookies`: Response cookies dictionary [docs/fetching/choosing.md:77]().
- `body`: Raw response body as `bytes` [docs/fetching/choosing.md:81]().
- `markdown()`: One-line conversion to clean, LLM-ready Markdown [docs/fetching/choosing.md:87-90]().

Because `Response` inherits from `Selector`, parsing methods like `.css()` and `.xpath()` can be invoked directly on the fetch result [docs/fetching/choosing.md:69-70]().

For details, see [Response Object](#2.1).

Sources: [docs/fetching/choosing.md:69-95]()

---

# Page: Static HTTP Fetchers

# Static HTTP Fetchers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-skill/Scrapling-Skill/references/fetching/static.md](agent-skill/Scrapling-Skill/references/fetching/static.md)
- [agent-skill/Scrapling-Skill/references/fetching/stealthy.md](agent-skill/Scrapling-Skill/references/fetching/stealthy.md)
- [docs/benchmarks.md](docs/benchmarks.md)
- [docs/cli/extract-commands.md](docs/cli/extract-commands.md)
- [docs/cli/interactive-shell.md](docs/cli/interactive-shell.md)
- [docs/cli/overview.md](docs/cli/overview.md)
- [docs/fetching/choosing.md](docs/fetching/choosing.md)
- [docs/fetching/static.md](docs/fetching/static.md)
- [docs/fetching/stealthy.md](docs/fetching/stealthy.md)
- [docs/overview.md](docs/overview.md)
- [scrapling/engines/static.py](scrapling/engines/static.py)
- [scrapling/fetchers/requests.py](scrapling/fetchers/requests.py)
- [tests/cli/__init__.py](tests/cli/__init__.py)
- [tests/cli/test_shell_functionality.py](tests/cli/test_shell_functionality.py)
- [tests/fetchers/async/test_requests.py](tests/fetchers/async/test_requests.py)
- [tests/fetchers/async/test_requests_session.py](tests/fetchers/async/test_requests_session.py)
- [tests/fetchers/sync/test_requests.py](tests/fetchers/sync/test_requests.py)
- [tests/fetchers/sync/test_requests_session.py](tests/fetchers/sync/test_requests_session.py)
- [tests/fetchers/test_merge_request_args.py](tests/fetchers/test_merge_request_args.py)

</details>



This document covers the static HTTP fetching engine in Scrapling, which provides rapid, lightweight HTTP requests using the high-performance `curl_cffi` library. This includes the `Fetcher` and `AsyncFetcher` classes for one-off requests, the `FetcherSession` class for persistent connections, and the internal engine architecture that powers them.

Sources: [scrapling/engines/static.py:1-31](), [docs/fetching/static.md:1-4]()

## Architecture Overview

The static HTTP engine is built on `curl_cffi` and organized into internal logic classes that handle configuration, synchronous requests, and asynchronous requests. The public API consists of client classes (`Fetcher`, `AsyncFetcher`) and a session factory (`FetcherSession`).

### Class Hierarchy and Code Entities

```mermaid
graph TB
    subgraph "Public API Layer [scrapling/fetchers/requests.py]"
        Fetcher["Fetcher (BaseFetcher)"]
        AsyncFetcher["AsyncFetcher (BaseFetcher)"]
        FetcherSessionPublic["FetcherSession (Public Alias)"]
    end
    
    subgraph "Internal Engine Layer [scrapling/engines/static.py]"
        ConfigLogic["_ConfigurationLogic (ABC base class)"]
        SyncLogic["_SyncSessionLogic (extends _ConfigurationLogic)"]
        AsyncLogic["_ASyncSessionLogic (extends _ConfigurationLogic)"]
        FetcherClient["FetcherClient (Internal Client)"]
        AsyncFetcherClient["AsyncFetcherClient (Internal Client)"]
        FetcherSessionInternal["FetcherSession (Logic Handler)"]
    end
    
    subgraph "curl_cffi Backend"
        CurlSession["CurlSession (curl_cffi.requests)"]
        AsyncCurlSession["AsyncSession (curl_cffi.requests)"]
    end
    
    subgraph "Response Processing"
        ResponseFactory["ResponseFactory from_http_request()"]
        ResponseObj["Response (extends Selector)"]
    end
    
    Fetcher --> FetcherClient
    AsyncFetcher --> AsyncFetcherClient
    FetcherClient --> SyncLogic
    AsyncFetcherClient --> AsyncLogic
    
    FetcherSessionPublic --> FetcherSessionInternal
    FetcherSessionInternal --> SyncLogic
    FetcherSessionInternal --> AsyncLogic
    
    SyncLogic --> CurlSession
    AsyncLogic --> AsyncCurlSession
    
    SyncLogic --> ResponseFactory
    AsyncLogic --> ResponseFactory
    ResponseFactory --> ResponseObj
```

Sources: [scrapling/engines/static.py:49-619]()

### Request Flow Through Engine Components

```mermaid
sequenceDiagram
    participant User as "User"
    participant Fetcher as "Fetcher.get()"
    participant Client as "FetcherClient.get()"
    participant Logic as "_SyncSessionLogic._make_request()"
    participant Config as "_ConfigurationLogic._merge_request_args()"
    participant Headers as "_headers_job()"
    participant Curl as "CurlSession.request()"
    participant Factory as "ResponseFactory.from_http_request()"
    
    User->>Fetcher: "get(url, **kwargs)"
    Fetcher->>Fetcher: "_merge_selector_config()"
    Fetcher->>Client: "get(url, **merged_kwargs)"
    Client->>Logic: "_make_request('GET', **kwargs)"
    
    loop "For each retry attempt (max_retries)"
        Logic->>Config: "_merge_request_args(**kwargs)"
        Config->>Headers: "_headers_job(url, headers, stealth, impersonate)"
        Headers-->>Config: "final_headers"
        Config-->>Logic: "final_args dict"
        
        Logic->>Curl: "request(method, **final_args)"
        
        alt "Request succeeds"
            Curl-->>Logic: "raw curl response"
            Logic->>Factory: "from_http_request(response, selector_config, meta)"
            Factory-->>Logic: "Response object"
            Logic-->>User: "Response"
        else "CurlError raised"
            Curl-->>Logic: "CurlError"
            Logic->>Logic: "sleep(retry_delay)"
        end
    end
```

Sources: [scrapling/engines/static.py:102-274]()

## Core Classes

### _ConfigurationLogic

The `_ConfigurationLogic` class (ABC base) stores default configuration and implements parameter merging logic. It defines slots for configuration attributes [scrapling/engines/static.py:51-71]().

**Key responsibilities:**
- Initialize default values for all request parameters [scrapling/engines/static.py:73-90]()
- Merge session defaults with per-request overrides [scrapling/engines/static.py:103-169]()
- Generate stealthy headers via `_headers_job()` [scrapling/engines/static.py:168-189]()
- Validate proxy configuration (cannot use `proxy_rotator` with `proxy`/`proxies`) [scrapling/engines/static.py:92-96]()

Sources: [scrapling/engines/static.py:51-189]()

### _SyncSessionLogic

Extends `_ConfigurationLogic` to handle synchronous requests. Implements context manager protocol for session lifecycle [scrapling/engines/static.py:192-220]().

**Key methods:**
- `__enter__()` / `__exit__()`: Create and close `CurlSession` [scrapling/engines/static.py:200-220]()
- `_make_request()`: Core request logic with retry mechanism [scrapling/engines/static.py:221-274]()
- `get()`, `post()`, `put()`, `delete()`: HTTP method wrappers [scrapling/engines/static.py:276-402]()

Sources: [scrapling/engines/static.py:192-402]()

### _ASyncSessionLogic

Parallel implementation for asynchronous requests. Nearly identical to `_SyncSessionLogic` but uses `AsyncSession` and async/await patterns [scrapling/engines/static.py:404-619]().

**Key differences:**
- Uses `AsyncSession` instead of `CurlSession` [scrapling/engines/static.py:416]()
- `async def _make_request()` [scrapling/engines/static.py:434]()
- `await asyncio_sleep(retry_delay)` instead of `time_sleep()` [scrapling/engines/static.py:482]()

Sources: [scrapling/engines/static.py:404-619]()

### Fetchers and Sessions

Public-facing classes defined in `scrapling.fetchers.requests`. They inherit from `BaseFetcher` and delegate actual network work to internal client instances. `FetcherSession` acts as a context manager factory that determines sync or async execution based on usage [scrapling/engines/static.py:621-741]().

Sources: [scrapling/engines/static.py:621-741](), [docs/fetching/static.md:1-20]()

## Parameter Merging and Data Encoding

The `_merge_request_args()` method combines session defaults with per-request overrides while stripping browser-only parameters [scrapling/engines/static.py:103-169]().

### Data and Parameters Handling
- **Form Data Expansion**: When `data` is provided as a dictionary and no JSON or raw content is set, `urlencode` encodes dictionaries into URL-encoded form data with support for repeated keys (lists, tuples, sets) [scrapling/engines/static.py:160-168]().
- **Case-Insensitive Headers**: Header merging ensures per-request headers replace session headers case-insensitively without duplication [tests/fetchers/test_merge_request_args.py:11-63]().
- **Browser-Only Params Stripping**: Browser-specific parameters like `block_ads`, `google_search`, and `extra_headers` are explicitly stripped so they do not leak into `curl_cffi` requests [tests/fetchers/test_merge_request_args.py:65-90]().

Sources: [scrapling/engines/static.py:103-169](), [tests/fetchers/test_merge_request_args.py:1-159]()

## TLS Fingerprinting and HTTP/3

The `impersonate` parameter leverages `curl_cffi` to mimic real browser TLS handshakes and headers [docs/fetching/static.md:33]().

### Browser Selection Logic
- Accepts a single browser string (e.g., `"chrome"`, `"firefox"`, `"safari"`) or a list of browser strings [scrapling/engines/static.py:37-48]().
- If a list is provided, `_select_random_browser()` randomly picks one browser per request [scrapling/engines/static.py:44-48]().
- **HTTP/3 Support**: Setting `http3=True` configures `CurlHttpVersion.V3ONLY` [scrapling/engines/static.py:170-171]().

Sources: [scrapling/engines/static.py:37-48](), [scrapling/engines/static.py:170-173](), [docs/fetching/static.md:33-34]()

## Retry Mechanism and Proxy Rotation

Both session logic classes implement robust retry loops that handle transient failures and proxy rotation [scrapling/engines/static.py:221-274](), [scrapling/engines/static.py:434-490]().

- **Retries**: Configured via `retries` (default: 3) [scrapling/engines/static.py:81](). Values below 1 still execute the request once [tests/fetchers/sync/test_requests.py:156-159]().
- **Proxy Rotation**: If a `ProxyRotator` is bound to the session, a fresh proxy is pulled on every retry attempt [tests/fetchers/sync/test_requests_session.py:75-89]().
- **Error Detection**: `CurlError` exceptions trigger a sleep delay (`retry_delay`) before the next attempt [scrapling/engines/static.py:256-269]().

Sources: [scrapling/engines/static.py:221-274](), [tests/fetchers/sync/test_requests_session.py:75-89]()

---

# Page: Stealthy Browser Fetcher

# Stealthy Browser Fetcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/core/_shell_signatures.py](scrapling/core/_shell_signatures.py)
- [scrapling/engines/_browsers/_base.py](scrapling/engines/_browsers/_base.py)
- [scrapling/engines/_browsers/_page.py](scrapling/engines/_browsers/_page.py)
- [scrapling/engines/_browsers/_stealth.py](scrapling/engines/_browsers/_stealth.py)
- [scrapling/engines/_browsers/_types.py](scrapling/engines/_browsers/_types.py)
- [scrapling/engines/_browsers/_validators.py](scrapling/engines/_browsers/_validators.py)
- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/fetchers/stealth_chrome.py](scrapling/fetchers/stealth_chrome.py)
- [tests/fetchers/async/test_stealth_session.py](tests/fetchers/async/test_stealth_session.py)
- [tests/fetchers/sync/test_stealth_session.py](tests/fetchers/sync/test_stealth_session.py)
- [tests/fetchers/test_cloudflare_optional_widget.py](tests/fetchers/test_cloudflare_optional_widget.py)
- [tests/fetchers/test_cloudflare_solver.py](tests/fetchers/test_cloudflare_solver.py)

</details>



## Purpose and Scope

This page documents `StealthyFetcher` and `AsyncStealthyFetcher`, along with their session managers (`StealthySession`, `AsyncStealthySession`) implemented in `scrapling/engines/_browsers/_stealth.py` [scrapling/engines/_browsers/_stealth.py:1-23]() and exposed via `scrapling/fetchers/stealth_chrome.py` [scrapling/fetchers/stealth_chrome.py:7-8](). Following the removal of the legacy `DynamicFetcher`, `StealthyFetcher` serves as Scrapling's single browser fetcher. It provides fully patched, stealthy browser automation designed to bypass advanced anti-bot protections (such as Cloudflare Turnstile/Interstitial, PerimeterX, and Akamai) through Chrome DevTools Protocol (CDP) leak patching, canvas fingerprint noise injection, WebRTC IP leak prevention, real Chrome integration, automated challenge solvers, and robust page action and wait workflows.

For low-level HTTP requests without a browser engine, see [Static HTTP Fetchers](2.3.1).

Sources: [scrapling/fetchers/stealth_chrome.py:7-11](), [scrapling/engines/_browsers/_stealth.py:23-25]()

---

## Architecture and Class Hierarchy

The stealth browser architecture separates synchronous and asynchronous static fetcher entrypoints from long-lived stateful session managers. It relies on `patchright`, a drop-in fork of Playwright that modifies the browser binary runtime to eliminate CDP detection vectors.

```mermaid
graph TB
    SF["StealthyFetcher"] -->|"instantiates"| SS["StealthySession"]
    ASF["AsyncStealthyFetcher"] -->|"instantiates"| ASS["AsyncStealthySession"]
    SS -->|"inherits"| SSM["StealthySessionMixin"]
    SS -->|"inherits"| SB["SyncSession"]
    ASS -->|"inherits"| SSM
    ASS -->|"inherits"| AB["AsyncSession"]
    SSM -->|"validates config via"| VAL["StealthConfig"]
    SB -->|"manages tabs via"| PP["PagePool"]
    AB -->|"manages tabs via"| PP
    SS -->|"launches via"| PR["patchright"]
    ASS -->|"launches via"| PR
```
**Diagram: StealthyFetcher Class Architecture and Code Entities**

Sources: [scrapling/fetchers/stealth_chrome.py:7-67](), [scrapling/engines/_browsers/_stealth.py:16-24](), [scrapling/engines/_browsers/_base.py:48-61]()

---

## Core Classes and Methods

### Fetcher Entrypoints

- `StealthyFetcher`: Implements synchronous static methods (`fetch()`) in `scrapling/fetchers/stealth_chrome.py` [scrapling/fetchers/stealth_chrome.py:7-64]() to execute one-off stealth browser requests by instantiating a `StealthySession`.
- `AsyncStealthyFetcher`: Implements asynchronous static methods (`async_fetch()`) in `scrapling/fetchers/stealth_chrome.py` [scrapling/fetchers/stealth_chrome.py:67-117]() utilizing `AsyncStealthySession`.

### Session Managers

`StealthySession` and `AsyncStealthySession` manage persistent browser contexts using temporary user profiles or user-specified data directories.

| Class / Method | Description | Source Reference |
| -------------- | ----------- | ---------------- |
| `StealthySession.__init__` | Validates keyword arguments against `StealthConfig` and configures session parameters. | [scrapling/engines/_browsers/_stealth.py:39-75]() |
| `StealthySession.start` | Initializes `patchright`, launches persistent browser contexts, or connects over CDP (`cdp_url`). | [scrapling/engines/_browsers/_stealth.py:83-110]() |
| `StealthySession.fetch` | Navigates to target URLs, applies page setups and actions, runs optional Cloudflare solving, and returns a `Response` object. | [scrapling/engines/_browsers/_stealth.py:107-160]() |

Sources: [scrapling/engines/_browsers/_stealth.py:23-150]()

---

## Stealth and Anti-Detection Implementation

### Cloudflare Challenge Solver

When `solve_cloudflare=True` is passed to the fetcher, `StealthySession._cloudflare_solver` [scrapling/engines/_browsers/_stealth.py:1-166]() automatically detects and interacts with Cloudflare challenges (Turnstile or Interstitial).

```mermaid
graph TD
    NAV["page.goto(url)"] --> WAIT["_wait_for_networkidle()"]
    WAIT --> DETECT{"_challenge_cleared()"}
    DETECT -- "False / Challenge Present" --> LOCATE["Locate Cloudflare Frame & Element Bounding Box"]
    DETECT -- "True / Clean Page" --> RESP["Return Response"]
    LOCATE --> CLICK["page.mouse.click(x, y)"]
    CLICK --> TIMEOUT["page.wait_for_timeout()"]
    TIMEOUT --> DETECT
```
**Diagram: Cloudflare Challenge Solving Flow (`_cloudflare_solver`)**

- **Pattern Matching**: The module defines `__CF_PATTERN__` using regular expressions to identify Cloudflare challenge platform URLs (`scrapling/engines/_browsers/_stealth.py:19-20` [scrapling/engines/_browsers/_stealth.py:19-20]()).
- **Localized Challenge Detection**: Helper method `_challenge_cleared()` evaluates page content against localized strings (e.g., French "Un instant…") to determine if a challenge remains active [tests/fetchers/test_cloudflare_solver.py:16-27]().
- **Retry Capping**: Solves up to `__CF_MAX_SOLVE_ATTEMPTS__` (default 3) before terminating or raising errors [scrapling/engines/_browsers/_stealth.py:20]().

Sources: [scrapling/engines/_browsers/_stealth.py:19-21](), [tests/fetchers/test_cloudflare_solver.py:10-67]()

### Fingerprint Protection Options and CDP Connections

| Feature Flag | Parameter Key | Implementation Role |
| ------------ | ------------- | -------------------- |
| **Canvas Noise** | `hide_canvas` | Injects code to introduce stochastic noise into `HTMLCanvasElement` methods (`toDataURL`, `getImageData`) [scrapling/engines/_browsers/_stealth.py:63](). |
| **WebRTC Blocking** | `block_webrtc` | Overrides WebRTC interfaces to respect proxy routing and prevent raw local IP address disclosures [scrapling/engines/_browsers/_stealth.py:64](). |
| **WebGL Control** | `allow_webgl` | Toggles WebGL and WebGL 2.0 availability. Enabled by default because blocking WebGL entirely flags requests to strict WAFs [scrapling/engines/_browsers/_stealth.py:65](). |
| **Real Chrome Binary** | `real_chrome` | Launches a locally installed Google Chrome browser instance via `patchright` rather than bundled Chromium [scrapling/engines/_browsers/_stealth.py:62](). |
| **CDP Connections** | `cdp_url` | Connects to an external browser instance via Chrome DevTools Protocol (`ws://`, `wss://`, `http://`, `https://`) instead of launching a new instance [scrapling/engines/_browsers/_validators.py:42-50](). |
| **Locale Flags** | `locale` | Configures browser-wide launch arguments (`--lang`, `--accept-lang`) instead of detectable JS context overrides [tests/fetchers/test_cloudflare_solver.py:146-152](). |

Sources: [scrapling/engines/_browsers/_stealth.py:59-68](), [scrapling/engines/_browsers/_validators.py:42-50](), [tests/fetchers/test_cloudflare_solver.py:146-152]()

---

## Page Actions, Setup, and Wait Strategies

`StealthySession` supports lifecycle hooks and precise loading controls for complex web applications:

- **`page_setup`**: A user-defined callable taking the `page` object, executed *before* navigation. Used to register event listeners, custom request interception, or routes [scrapling/fetchers/stealth_chrome.py:31]().
- **`page_action`**: A user-defined callable taking the `page` object, executed *after* navigation and any Cloudflare solving. Used for interaction automation (clicking buttons, filling forms, scrolling) [scrapling/fetchers/stealth_chrome.py:30]().
- **Wait Mechanisms**:
  - `load_dom`: Waits for all JavaScript on the page to fully load and execute (`scrapling/engines/_browsers/_validators.py:66`).
  - `network_idle`: Waits until there are no network connections for at least 500 ms (`scrapling/engines/_browsers/_validators.py:65`).
  - `wait_selector` / `wait_selector_state`: Waits for a specific CSS selector to reach a given state (e.g., `attached`, `visible`) before returning (`scrapling/engines/_browsers/_validators.py:68-69`).
  - `wait`: Additional flat millisecond delay applied before closing the page and returning the `Response` object (`scrapling/engines/_browsers/_validators.py:72`).

Sources: [scrapling/fetchers/stealth_chrome.py:27-37](), [scrapling/engines/_browsers/_validators.py:65-79]()

---

## Configuration Parameters

`StealthySession` configuration is validated using `StealthConfig` definitions in `scrapling/engines/_browsers/_validators.py` [scrapling/engines/_browsers/_validators.py:144-156]().

| Parameter | Type | Default | Description |
| --------- | ---- | ------- | ----------- |
| `headless` | `bool` | `True` | Runs browser in headless or headful mode. |
| `solve_cloudflare` | `bool` | `False` | Automatically solve Cloudflare Turnstile/Interstitial challenges. |
| `hide_canvas` | `bool` | `False` | Apply random noise to canvas APIs. |
| `block_webrtc` | `bool` | `False` | Force WebRTC to obey proxy settings. |
| `allow_webgl` | `bool` | `True` | Keep WebGL and WebGL 2.0 active. |
| `real_chrome` | `bool` | `False` | Use local Google Chrome executable. |
| `cdp_url` | `str` | `None` | Connect to an existing browser via Chrome DevTools Protocol. |
| `page_action` | `Callable` | `None` | Custom automation function executed post-navigation. |
| `page_setup` | `Callable` | `None` | Custom setup function executed pre-navigation. |
| `proxy` | `str \| dict` | `None` | Proxy server URL or authentication dictionary. |
| `useragent` | `str` | `None` | Custom User-Agent string (auto-generated if omitted). |

Sources: [scrapling/engines/_browsers/_stealth.py:39-75](), [scrapling/engines/_browsers/_validators.py:144-156]()

---

## Resource Management and Page Pooling

`StealthySession` and `AsyncStealthySession` inherit page pooling mechanics from `SyncSession` and `AsyncSession` [scrapling/engines/_browsers/_base.py:48-61]().

- **Page Pooling (`PagePool`)**: Reuses open browser tabs up to `max_pages` limit to avoid overhead from reopening contexts (`scrapling/engines/_browsers/_page.py:46-108`).
- **Resource Interception**: When `disable_resources=True`, network routes intercept and drop non-essential assets (`font`, `image`, `media`, `stylesheet`, etc.) to accelerate loading times (`scrapling/engines/_browsers/_base.py:150-151`).
- **Domain Blocking**: `blocked_domains` accepts sets of domain names to block requests across sessions and subdomains (`scrapling/engines/_browsers/_base.py:135-141`).

Sources: [scrapling/engines/_browsers/_base.py:48-152](), [scrapling/engines/_browsers/_page.py:46-108]()

---

# Page: Network Recording and Shadow DOM

# Network Recording and Shadow DOM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/engines/_browsers/_network.py](scrapling/engines/_browsers/_network.py)
- [tests/ai/test_browser_network.py](tests/ai/test_browser_network.py)
- [tests/fetchers/test_network_browser.py](tests/fetchers/test_network_browser.py)
- [tests/fetchers/test_network_cleanup.py](tests/fetchers/test_network_cleanup.py)
- [tests/fetchers/test_network_config.py](tests/fetchers/test_network_config.py)
- [tests/fetchers/test_network_history.py](tests/fetchers/test_network_history.py)
- [tests/fetchers/test_response_handling.py](tests/fetchers/test_response_handling.py)
- [tests/fetchers/test_shadow_browser.py](tests/fetchers/test_shadow_browser.py)
- [tests/fetchers/test_shadow_hidden_slots.py](tests/fetchers/test_shadow_hidden_slots.py)
- [tests/fetchers/test_shadow_order.py](tests/fetchers/test_shadow_order.py)
- [tests/fetchers/test_shadow_roundtrip.py](tests/fetchers/test_shadow_roundtrip.py)
- [tests/fetchers/test_shadow_snapshot.py](tests/fetchers/test_shadow_snapshot.py)
- [tests/fetchers/test_snapshot.py](tests/fetchers/test_snapshot.py)
- [tests/fetchers/test_utils.py](tests/fetchers/test_utils.py)
- [tests/fetchers/test_validator.py](tests/fetchers/test_validator.py)

</details>



## Purpose and Scope

This page documents advanced browser instrumentation features in Scrapling: **Network Recording** via `record_requests` and the `NetworkRecorder` class (`session.network`), and **Shadow DOM snapshotting and piercing** via `pierce_shadow`. These features allow automated sessions to capture background XHR/fetch traffic, inspect stored responses, and traverse shadow DOM boundaries during parsing.

Sources: `scrapling/engines/_browsers/_network.py:13-132`, `tests/fetchers/test_network_browser.py:1-41`

---

## Network Recording Subsystem (`record_requests` & `NetworkRecorder`)

Scrapling browser sessions (`StealthySession`, `AsyncStealthySession`) can record all network traffic occurring within a browser context by setting `record_requests=True`. The underlying component managing this history is `NetworkRecorder` [scrapling/engines/_browsers/_network.py:13-16] exposed on sessions via `session.network`.

### Configuration and Activation

Network recording is configured via `PlaywrightConfig` or `StealthConfig` parameters passed during session initialization [tests/fetchers/test_validator.py:17-19, tests/fetchers/test_validator.py:40-43]:
* `record_requests`: Boolean flag enabling event listeners (`requestfinished`) on the browser context [scrapling/engines/_browsers/_network.py:29-44].
* `max_recorded_requests`: Integer bounding the maximum number of retained network responses (default: `1000`) [tests/fetchers/test_validator.py:18, tests/fetchers/test_network_config.py:9-13].

### Architecture & Data Flow

When a page completes loading resources or executing scripts, the browser context emits events captured by `NetworkRecorder._attach()` [scrapling/engines/_browsers/_network.py:29-44].

```mermaid
graph TD
    BrowserContext["BrowserContext"] -->|"requestfinished event"| NetworkRecorder["NetworkRecorder._attach()"]
    NetworkRecorder -->|"ResponseFactory.from_playwright_response()"| ResponseObj["Response"]
    ResponseObj -->|"Store with network_id"| OrderedDict["OrderedDict self._records"]
    OrderedDict -->|"Enforce bounds"| BoundedHistory["max_recorded_requests / MAX_TOTAL_BODY_BYTES"]

    subCode["Code Entities"]
    subCode -.->|Manages| NetworkRecorder
    subCode -.->|Produces| ResponseObj
```
Sources: `scrapling/engines/_browsers/_network.py:29-81`, `tests/fetchers/test_network_history.py:64-92`

### Querying and Managing History (`session.network`)

`NetworkRecorder` maintains an `OrderedDict` of recorded `Response` objects mapped to incrementing integer IDs (`network_id`) [scrapling/engines/_browsers/_network.py:16-28]. 

Key methods provided by `NetworkRecorder`:
* `get(request_id: int)`: Returns a specific saved `Response` object or `None` if not found [scrapling/engines/_browsers/_network.py:82-84].
* `search(url_pattern=None, method=None, resource_type=None, status=None, after_id=0, limit=100, include_static=True)`: Filters recorded responses using regular expression matching on URLs and metadata filters [scrapling/engines/_browsers/_network.py:86-117].
* `clear()`: Wipes recorded history and increments the internal generation counter [scrapling/engines/_browsers/_network.py:119-125].

Sources: `scrapling/engines/_browsers/_network.py:82-125`, `tests/fetchers/test_network_history.py:96-128`

---

## Shadow DOM Snapshotting and Piercing (`pierce_shadow`)

Web components often encapsulate structure inside Shadow DOM roots, which standard CSS selectors cannot traverse by default. Scrapling provides the `pierce_shadow=True` configuration option to flatten and snapshot shadow trees into standard HTML document streams.

### Piercing Mechanics

When `pierce_shadow=True` is enabled on browser sessions, shadow roots (both open and closed elements where accessible) are rendered and structured into the DOM tree parsed by Scrapling's selector engine [tests/fetchers/test_shadow_browser.py:53-75].

```mermaid
graph TD
    BrowserPage["Page DOM"] -->|"pierce_shadow=True"| ShadowInspector["Shadow DOM Inspector"]
    ShadowInspector -->|"Attach shadow-root elements"| FlattenedHTML["Flattened Response HTML"]
    FlattenedHTML -->|"Parsed by Selector"| Traversal["CSS / XPath Traversal (#host > shadow-root)"]

    subCode["Code Entities"]
    subCode -.->|Configured via| StealthySession["StealthySession / AsyncStealthySession"]
    subCode -.->|Produces| Response["Response Object"]
```
Sources: `tests/fetchers/test_shadow_browser.py:22-41`, `tests/fetchers/test_shadow_hidden_slots.py:31-68`

### Handling Slots and Hidden Attributes

Shadow DOM slots (`<slot>`) and fallback nodes are accurately preserved during transformation. Elements assigned to slots retain attributes, text content, and hierarchy while filtering hidden slots according to specifications [tests/fetchers/test_shadow_hidden_slots.py:18-67].

Sources: `tests/fetchers/test_shadow_hidden_slots.py:10-67`, `tests/fetchers/test_shadow_browser.py:22-41`

---

## Configuration Validation and Limits

Both subsystems enforce validation rules through `PlaywrightConfig` and `StealthConfig` models [tests/fetchers/test_validator.py:16-21].

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `record_requests` | `bool` | `False` | Enables background network request recording [tests/fetchers/test_validator.py:17-19] |
| `max_recorded_requests` | `int` | `1000` | Maximum cap on stored network responses [tests/fetchers/test_validator.py:17-19] |
| `pierce_shadow` | `bool` | `False` | Flattens shadow DOM trees into parser responses [tests/fetchers/test_shadow_browser.py:53-75] |

Sources: `tests/fetchers/test_validator.py:16-139`, `tests/fetchers/test_network_config.py:8-13`

---

# Page: Sessions and State Management

# Sessions and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/core/_shell_signatures.py](scrapling/core/_shell_signatures.py)
- [scrapling/engines/_browsers/_base.py](scrapling/engines/_browsers/_base.py)
- [scrapling/engines/_browsers/_page.py](scrapling/engines/_browsers/_page.py)
- [scrapling/engines/_browsers/_stealth.py](scrapling/engines/_browsers/_stealth.py)
- [scrapling/engines/_browsers/_types.py](scrapling/engines/_browsers/_types.py)
- [scrapling/engines/_browsers/_validators.py](scrapling/engines/_browsers/_validators.py)
- [scrapling/engines/static.py](scrapling/engines/static.py)
- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/fetchers/stealth_chrome.py](scrapling/fetchers/stealth_chrome.py)
- [tests/cli/__init__.py](tests/cli/__init__.py)
- [tests/cli/test_shell_functionality.py](tests/cli/test_shell_functionality.py)
- [tests/fetchers/async/test_requests.py](tests/fetchers/async/test_requests.py)
- [tests/fetchers/async/test_requests_session.py](tests/fetchers/async/test_requests_session.py)
- [tests/fetchers/sync/test_requests.py](tests/fetchers/sync/test_requests.py)
- [tests/fetchers/sync/test_requests_session.py](tests/fetchers/sync/test_requests_session.py)
- [tests/fetchers/test_merge_request_args.py](tests/fetchers/test_merge_request_args.py)
- [tests/fetchers/test_pages.py](tests/fetchers/test_pages.py)

</details>



## Purpose and Scope

This document details Scrapling's session management system, providing technical documentation on resource reuse, connection pooling, cookie and storage-state persistence, and browser tab pooling across multiple requests. Scrapling bifurcates its session subsystem into static HTTP sessions (backed by `curl_cffi` via `FetcherSession`) and stealthy browser sessions (backed by Patchright via `StealthySession` and `AsyncStealthySession`).

---

## Session Architecture Overview

Scrapling implements distinct session classes tailored to the underlying engine type. The following diagram bridges the conceptual session architecture to its concrete code entities (`FetcherSession`, `StealthySession`, `AsyncStealthySession`, and `PagePool`).

Title: Session Entity Mapping
```mermaid
graph TB
    subgraph "scrapling/engines/static.py"
        direction TB
        CL["_ConfigurationLogic"] --> FS["FetcherSession<br/>(curl_cffi)"]
        CL --> AFS["AsyncFetcherSession<br/>(curl_cffi)"]
    end
    
    subgraph "scrapling/engines/_browsers/_stealth.py"
        direction TB
        SS["StealthySession"] --> BS["BrowserContext"]
        ASS["AsyncStealthySession"] --> ASYNC_BS["AsyncBrowserContext"]
    end
    
    subgraph "scrapling/engines/_browsers/_page.py"
        direction TB
        POOL["PagePool"] --> PI["PageInfo<br/>(ready / busy / error)"]
    end

    SS --> POOL
    ASS --> POOL
```

**Session Type Summary**

| Session Class | Engine Implementation | Primary Use Case | State Managed | Concurrency & Pooling |
|---------------|-----------------------|------------------|---------------|-----------------------|
| `FetcherSession` | `scrapling/engines/static.py` | HTTP/1.1, HTTP/2, HTTP/3 requests | Cookies, connection pool, headers | Single session per context [scrapling/engines/static.py:72-89]() |
| `StealthySession` | `scrapling/engines/_browsers/_stealth.py` | Stealthy Chromium automation & anti-detection | Browser context, cookies, storage | Tab pool via `PagePool` (`max_pages`) [scrapling/engines/_browsers/_base.py:54-57]() |
| `AsyncStealthySession` | `scrapling/engines/_browsers/_stealth.py` | Asynchronous Chromium automation | Browser context, cookies, storage | Tab pool via `PagePool` (`max_pages`) [scrapling/engines/_browsers/_base.py:54-57]() |

Sources: [scrapling/engines/static.py:71-90](), [scrapling/engines/_browsers/_stealth.py:23-40](), [scrapling/engines/_browsers/_base.py:48-61](), [scrapling/engines/_browsers/_page.py:46-54]()

---

## Static HTTP Sessions (`FetcherSession`)

`FetcherSession` wraps `curl_cffi` sessions to maintain persistent cookies and connection parameters across multiple requests without launching browser instances.

Title: Static Session Lifecycle and Merging
```mermaid
graph LR
    subgraph "scrapling/engines/static.py"
        ENTER["__enter__ / __aenter__"] --> INIT["_ConfigurationLogic.__init__"]
        INIT --> REQ["get() / post() / put() / delete()"]
        REQ --> MERGE["_merge_request_args()"]
        MERGE --> CURL["CurlSession.request()"]
        CURL --> FACTORY["ResponseFactory.from_http_request()"]
        FACTORY --> EXIT["__exit__ / __aexit__"]
    end
```

### Configuration Hierarchy and Merging

The `_ConfigurationLogic` class initializes default parameters such as `impersonate`, `stealth`, `timeout`, and `retries` [scrapling/engines/static.py:73-90](). When a request is executed, `_merge_request_args` blends these session defaults with per-request overrides [scrapling/engines/static.py:103-131]().

- **Browser Impersonation**: `impersonate` defaults to `"chrome"` and supports random selection via `_select_random_browser` if provided as a list [scrapling/engines/static.py:37-48]().
- **Header Injection**: Realistic headers are generated through `_headers_job` [scrapling/engines/static.py:116-121]().
- **Proxy Management**: Static proxies or `ProxyRotator` instances are integrated during request dispatch [scrapling/engines/static.py:90-96]().

Sources: [scrapling/engines/static.py:37-96](), [scrapling/engines/static.py:103-131]()

---

## Browser Sessions and Tab Pool Architecture

Browser automation sessions (`StealthySession` and `AsyncStealthySession`) coordinate Patchright browser contexts and tab management via `PagePool` and `PageInfo` [scrapling/engines/_browsers/_base.py:48-61](), [scrapling/engines/_browsers/_page.py:46-54]().

Title: Browser Page Pool State Machine
```mermaid
graph TB
    subgraph "scrapling/engines/_browsers/_page.py"
        POOL["PagePool.get_ready_page()"] --> CHECK{"Ready Page Available?"}
        CHECK -->|Yes| READY_PAGE["PageInfo (state='ready')"]
        CHECK -->|No| NEW_PAGE["PagePool.add_page() -> new Page"]
        READY_PAGE --> BUSY["mark_busy() -> state='busy'"]
        NEW_PAGE --> BUSY
        BUSY --> FINISH["Operation Complete"]
        FINISH --> REL["mark_ready() or remove_page()"]
    end
```

### PageInfo State Machine

The `PagePool` class tracks individual tabs through `PageInfo` dataclass instances [scrapling/engines/_browsers/_page.py:14-37]().

| State | Transition Method | Code Pointer & Description |
|-------|-------------------|----------------------------|
| `ready` | `mark_ready()` | `[scrapling/engines/_browsers/_page.py:27-30]()` — Tab is idle and available for reuse. |
| `busy` | `mark_busy()` | `[scrapling/engines/_browsers/_page.py:22-25]()` — Tab is currently executing a navigation or fetch task. |
| `error` | `mark_error()` | `[scrapling/engines/_browsers/_page.py:32-34]()` — Tab encountered an exception and will be evicted. |

Sources: [scrapling/engines/_browsers/_page.py:14-37](), [scrapling/engines/_browsers/_page.py:78-86]()

### Concurrency and `max_pages`

The `max_pages` parameter (validated via `PagesCount` in `scrapling/engines/_browsers/_validators.py:54` [scrapling/engines/_browsers/_validators.py:54]()) establishes the upper bound for open tabs in the `PagePool` [scrapling/engines/_browsers/_page.py:51-67](). When concurrent asynchronous tasks request pages via `_get_page`, the pool reuses ready pages or allocates new ones up to `max_pages`, raising a `RuntimeError` if exceeded [scrapling/engines/_browsers/_page.py:65-66]().

Sources: [scrapling/engines/_browsers/_base.py:130-153](), [scrapling/engines/_browsers/_page.py:62-76](), [scrapling/engines/_browsers/_validators.py:54]()

---

## State Persistence and Storage

`StealthySession` and `AsyncStealthySession` manage cookies, local storage, and IndexedDB through Patchright `BrowserContext` objects [scrapling/engines/_browsers/_base.py:67-84]().

- **Context Initialization**: `_initialize_context` applies initial cookies, runs setup scripts (`init_script`), and attaches network recorders [scrapling/engines/_browsers/_base.py:119-128]().
- **Saving State**: The `save_state(path)` method serializes cookies, local storage, and IndexedDB to a JSON file [scrapling/engines/_browsers/_base.py:67-74]().
- **Loading State**: The `load_state(path)` method restores state into the active browser context [scrapling/engines/_browsers/_base.py:76-84]().

Sources: [scrapling/engines/_browsers/_base.py:67-128]()

---

## Resource Cleanup and Lifecycle Management

Both static and browser sessions implement context manager protocols (`__enter__`/`__exit__` and `__aenter__`/`__aexit__`) to guarantee resource deallocation.

- **Browser Teardown**: `SyncSession.close()` detaches network recorders, closes all pooled pages via `close_pages()`, closes the browser context and browser instance, and stops the Patchright driver [scrapling/engines/_browsers/_base.py:91-110]().
- **HTTP Teardown**: `FetcherSession` closes the underlying `curl_cffi` session upon exiting the context manager [tests/fetchers/sync/test_requests_session.py:23-32](). Attempting to re-enter an active session raises a `RuntimeError` [tests/fetchers/sync/test_requests_session.py:33-40]().

Sources: [scrapling/engines/_browsers/_base.py:91-118](), [scrapling/engines/static.py:184-203](), [tests/fetchers/sync/test_requests_session.py:23-40]()

---

# Page: Custom Types and Handlers

# Custom Types and Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/custom-types.md](docs/api-reference/custom-types.md)
- [docs/api-reference/fetchers.md](docs/api-reference/fetchers.md)
- [docs/donate.md](docs/donate.md)
- [scrapling/core/_types.py](scrapling/core/_types.py)
- [scrapling/core/custom_types.py](scrapling/core/custom_types.py)
- [scrapling/core/storage.py](scrapling/core/storage.py)
- [scrapling/core/translator.py](scrapling/core/translator.py)
- [scrapling/engines/toolbelt/custom.py](scrapling/engines/toolbelt/custom.py)
- [scrapling/parser.py](scrapling/parser.py)

</details>



This page documents Scrapling's custom type system that extends Python primitives (`str`, `list`, `dict`) with web scraping-specific functionality. These types are returned by `Selector` methods and properties, providing enhanced capabilities for text processing, attribute manipulation, and data extraction.

For information about the `Selector` class that returns these types, see [HTML Parsing and Selectors](2.2). For the `Response` object that also uses these types, see [Response Object](2.1).

---

## Overview and Purpose

Scrapling introduces three custom handler classes that wrap Python's built-in types while maintaining full compatibility with their base interfaces. These handlers add methods commonly needed in web scraping workflows—regex matching, text cleaning, JSON parsing, and attribute searching—without requiring manual conversions or helper function calls.

**Design Goals:**
1. Maintain transparent compatibility with standard Python types (`str`, `list`, `dict`).
2. Add web scraping-specific methods to reduce boilerplate code.
3. Enable method chaining for cleaner extraction pipelines.
4. Preserve type consistency across transformations (operations return the same custom type).

### Type Hierarchy and Integration

The following diagram shows how the custom handlers extend Python base types and where they are produced within the system.

**Natural Language to Code Entity Space: Type Mapping**

```mermaid
graph TB
    subgraph "Python_Base_Types"
        PyStr["str"]
        PyList["List"]
        PyDict["Mapping"]
    end
    
    subgraph "Custom_Handler_Types"
        TH["TextHandler<br/>(scrapling.core.custom_types.TextHandler)"]
        THS["TextHandlers<br/>(scrapling.core.custom_types.TextHandlers)"]
        AH["AttributesHandler<br/>(scrapling.core.custom_types.AttributesHandler)"]
    end
    
    subgraph "Selector_Properties"
        SelText["Selector.text<br/>(scrapling.parser.Selector.text)"]
        SelAttrib["Selector.attrib<br/>(scrapling.parser.Selector.attrib)"]
        SelHTML["Selector.html_content<br/>(scrapling.parser.Selector.html_content)"]
        SelGetAll["Selector.getall()<br/>(scrapling.parser.Selector.getall)"]
    end
    
    PyStr --> TH
    PyList --> THS
    PyDict --> AH
    
    TH --> SelText
    TH --> SelHTML
    
    AH --> SelAttrib
    
    THS --> SelGetAll
```

Sources: [scrapling/core/custom_types.py:29-345](), [scrapling/parser.py:37-45](), [scrapling/parser.py:141-143]()

---

## TextHandler

`TextHandler` is a `str` subclass that extends standard string operations with methods for regex matching, text cleaning, JSON parsing, and HTML entity replacement. All string methods return `TextHandler` instances to enable method chaining.

### Class Definition and Core Features

**Class:** `scrapling.core.custom_types.TextHandler`  
**Inherits:** `str`  
**Location:** [scrapling/core/custom_types.py:29-208]()

**TextHandler Internal Flow**

```mermaid
graph LR
    subgraph "TextHandler_Methods"
        direction TB
        
        Standard["Standard_String_Overrides<br/>(strip, split, replace, etc.)"]
        
        RE["Regex_Matching<br/>(TextHandler.re)"]
        
        Clean["Normalization<br/>(TextHandler.clean)"]
        
        JSON["JSON_Parsing<br/>(TextHandler.json)"]
        
        Compat["Scrapy_Aliases<br/>(get, getall, extract)"]
    end
    
    Standard --> RE
    RE --> Clean
    Clean --> JSON
    JSON --> Compat
```

Sources: [scrapling/core/custom_types.py:29-208]()

### Key Methods

#### `.re()` - Regex Matching

Apply regular expressions to extract matching substrings. Returns `TextHandlers` (list of matches) or a boolean check.

**Signature:**
[scrapling/core/custom_types.py:148-154]()
```python
def re(
    self,
    regex: str | Pattern,
    replace_entities: bool = True,
    clean_match: bool = False,
    case_sensitive: bool = True,
    check_match: bool = False,
) -> Union["TextHandlers", bool]
```

**Implementation Details:**
- If `case_sensitive` is `False`, it compiles the regex with `IGNORECASE` and `UNICODE` flags [scrapling/core/custom_types.py:168-169]().
- If `clean_match` is `True`, it calls `.clean()` on the text before matching [scrapling/core/custom_types.py:171]().
- If `check_match` is `True`, it returns a boolean indicating if any match was found [scrapling/core/custom_types.py:173-174]().

#### `.clean()` - Text Normalization

Remove leading/trailing whitespace, normalize consecutive spaces, and optionally replace HTML entities.

**Signature:**
[scrapling/core/custom_types.py:104-104]()
```python
def clean(self, remove_entities=False) -> Union[str, "TextHandler"]
```

**Implementation Details:**
- Replaces tabs, carriage returns, and newlines with spaces using a translation table `__CLEANING_TABLE__` [scrapling/core/custom_types.py:26]().
- Uses `__CONSECUTIVE_SPACES_REGEX__` to collapse multiple spaces into one [scrapling/core/custom_types.py:109]().
- Optionally uses `w3lib.html.replace_entities` if `remove_entities` is `True` [scrapling/core/custom_types.py:108]().

#### `.json()` - JSON Parsing

Parse the string as JSON and return the decoded object.

**Implementation:** [scrapling/core/custom_types.py:121-125]()
```python
def json(self) -> Dict:
    return loads(str(self))
```
**Note:** It converts `self` to a standard `str` before calling `orjson.loads` to avoid issues with `orjson` and string subclasses [scrapling/core/custom_types.py:123-125]().

Sources: [scrapling/core/custom_types.py:29-208]()

---

## TextHandlers

`TextHandlers` is a `List[TextHandler]` subclass that provides collection-level operations. It is typically returned by `Selector.getall()` or `Selector.css(...).getall()`.

### Class Definition

**Class:** `scrapling.core.custom_types.TextHandlers`  
**Inherits:** `List[TextHandler]`  
**Location:** [scrapling/core/custom_types.py:210-283]()

### Key Methods

#### `.__getitem__()` - Smart Indexing

Overrides list indexing to preserve type information. Slices return a `TextHandlers` instance, while single indices return a `TextHandler` [scrapling/core/custom_types.py:225-229]().

#### `.re()` - Bulk Regex Matching

Apply regex to all elements in the list and flatten results into a single `TextHandlers` collection [scrapling/core/custom_types.py:231-247]().

#### `.get()` and `.extract()` - Scrapy Compatibility

For users familiar with Scrapy/Parsel, `TextHandlers` provides these familiar methods:
- `.get(default=None)`: Returns the first element or a default value [scrapling/core/custom_types.py:272-276]().
- `.extract()`: Returns the list itself [scrapling/core/custom_types.py:278-279]().

Sources: [scrapling/core/custom_types.py:210-283]()

---

## AttributesHandler

`AttributesHandler` is an immutable, read-only mapping for HTML element attributes. It wraps `MappingProxyType` and ensures all string values are stored as `TextHandler` instances.

### Class Definition and Architecture

**Class:** `scrapling.core.custom_types.AttributesHandler`  
**Inherits:** `Mapping[str, TextHandler]`  
**Location:** [scrapling/core/custom_types.py:285-345]()

**AttributesHandler Data Flow**

```mermaid
graph TD
    subgraph "Initialization_Phase"
        RawInput["Input Data<br/>(Dict or Kwargs)"]
        Proc["Value Processing<br/>(scrapling.core.custom_types.AttributesHandler.__init__)"]
        Conv["TextHandler Conversion<br/>(scrapling.core.custom_types.TextHandler)"]
    end
    
    subgraph "Storage_Phase"
        Proxy["MappingProxyType<br/>(Immutable Storage)"]
    end
    
    subgraph "Query_Phase"
        Search["AttributesHandler.search_values"]
        JSON["AttributesHandler.json_string"]
    end
    
    RawInput --> Proc
    Proc --> Conv
    Conv --> Proxy
    Proxy --> Search
    Proxy --> JSON
```

Sources: [scrapling/core/custom_types.py:285-345]()

### Key Features

#### `.search_values()` - Attribute Search

Search attributes by value with exact or partial matching. Returns a generator of single-item `AttributesHandler` instances for each match [scrapling/core/custom_types.py:311-322]().

#### `.json_string` - JSON Serialization

A property that serializes the attributes to JSON bytes using `orjson` [scrapling/core/custom_types.py:324-327]().

### Immutability

`AttributesHandler` inherits from `collections.abc.Mapping` [scrapling/core/custom_types.py:285]() and uses `MappingProxyType` for its internal storage [scrapling/core/custom_types.py:305](). This ensures that once a `Selector` extracts attributes, they cannot be accidentally modified.

Sources: [scrapling/core/custom_types.py:285-345]()

---

## Integration with Selector

The custom handler types are tightly integrated with the `Selector` class, returned by various properties and methods.

| Selector Method/Property | Return Type | Purpose |
|-------------------------|-------------|---------|
| `.text` | `TextHandler` | Direct text of the current element [scrapling/parser.py:267-276]() |
| `.attrib` | `AttributesHandler` | Mapping of all element attributes [scrapling/parser.py:321-328]() |
| `.html_content` | `TextHandler` | The inner HTML content of the element [scrapling/parser.py:330-338]() |
| `.getall()` | `TextHandlers` | List of serialized HTML for matched elements [scrapling/parser.py:459-461]() |

Sources: [scrapling/parser.py:267-461]()

---

## Performance Considerations

- **Slots Usage:** `TextHandler` and `TextHandlers` use `__slots__ = ()` to minimize memory footprint when processing thousands of elements [scrapling/core/custom_types.py:32, 215]().
- **Fast Serialization:** `AttributesHandler` uses `orjson` for high-performance JSON serialization of attributes [scrapling/core/custom_types.py:327]().
- **Caching:** `Selector` caches the `TextHandler` and `AttributesHandler` instances internally so repeated access to `.text` or `.attrib` does not re-instantiate the handlers [scrapling/parser.py:272-276, 326-328]().

Sources: [scrapling/core/custom_types.py:1-345](), [scrapling/parser.py:253-328]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/cli.py](scrapling/cli.py)
- [scrapling/core/shell.py](scrapling/core/shell.py)
- [tests/cli/test_cli.py](tests/cli/test_cli.py)
- [tests/fetchers/test_impersonate_list.py](tests/fetchers/test_impersonate_list.py)
- [tests/fetchers/test_response_markdown.py](tests/fetchers/test_response_markdown.py)

</details>



This page provides an overview of Scrapling's user interfaces: the Python API, command-line interface (CLI), interactive shell, Model Context Protocol (MCP) server for AI agents, and agent/RAG workflows. These interfaces offer multiple access patterns to the underlying fetching and parsing engines, supporting everything from quick terminal operations to programmatic pipelines, interactive debugging, and AI-driven automation.

For detailed information about each interface, refer to the corresponding child pages:
- Python API implementation details: see [Python API](#3.1)
- CLI command specifications: see [Command Line Interface (CLI)](#3.2)
- Interactive shell features: see [Interactive Shell](#3.3)
- AI server tools and integration: see [AI Integration (MCP Server)](#3.4)
- Agent skills and RAG workflows: see [Agent Skill and RAG Workflows](#3.5)

---

## Architecture Overview

Scrapling’s interfaces share a unified core engine layer consisting of static fetchers, stealthy browser automations, and a robust parsing system. 

### Interface Layer Architecture

```mermaid
graph TB
    subgraph "User_Interface_Layer"
        CLI["CLI Commands<br/>scrapling/cli.py"]
        Shell["Interactive Shell<br/>scrapling/core/shell.py"]
        MCP["MCP Server<br/>scrapling/cli.py:145"]
    end
    
    subgraph "Core_Parsing_and_Conversion"
        Parser["Selector / Selectors<br/>scrapling/parser"]
        Convertor["Convertor<br/>scrapling/core/shell.py"]
    end
    
    subgraph "Core_Fetching_Subsystem"
        Fetcher["Fetcher / AsyncFetcher"]
        StealthyFetcher["StealthyFetcher / AsyncStealthySession"]
    end
    
    CLI --> Fetcher
    CLI --> StealthyFetcher
    CLI --> Convertor
    
    Shell --> Fetcher
    Shell --> StealthyFetcher
    Shell --> CurlParser["CurlParser<br/>scrapling/core/shell.py:140"]
    
    MCP --> Fetcher
    MCP --> StealthyFetcher
    
    Fetcher --> Parser
    StealthyFetcher --> Parser
    Convertor --> Parser
```

Sources: [scrapling/cli.py:110-189](), [scrapling/core/shell.py:140-174]()

---

## 3.1. Python API

The Python API serves as the primary programmatic interface for building custom scrapers, asynchronous crawling loops, and data extraction scripts. It exposes core classes like `Fetcher`, `AsyncFetcher`, `StealthyFetcher`, and `Selector` directly through clean import paths.

For full details on importing patterns, lazy loading mechanisms, and advanced usage, see [Python API](#3.1).

Sources: [scrapling/core/shell.py:30-32]()

---

## 3.2. Command Line Interface (CLI)

The CLI, built on Click (`scrapling/cli.py`), enables rapid data extraction and environment configuration directly from the terminal. It provides subcommands under `scrapling extract` (`get`, `post`, `put`, `delete`, `fetch`) and supports options for output formatting (`.html`, `.md`, `.txt`) and AI-targeted sanitization (`--ai-targeted`) [scrapling/cli.py:42-62](). Additionally, `scrapling install` automates browser binary installation and dependency checks [scrapling/cli.py:110-144]().

For detailed command references, see [Command Line Interface (CLI)](#3.2).

Sources: [scrapling/cli.py:42-144]()

---

## 3.3. Interactive Shell

The interactive shell (`scrapling shell`) provides an IPython-based debugging and prototyping environment. It features convenience variables (`page`, `pages`), curl command conversion utilities (`CurlParser`), and rapid DOM inspection functions [scrapling/core/shell.py:140-174]().

For detailed shortcut descriptions and shell workflows, see [Interactive Shell](#3.3).

Sources: [scrapling/core/shell.py:140-174]()

---

## 3.4. AI Integration (MCP Server)

Scrapling includes a built-in Model Context Protocol (MCP) server (`scrapling mcp`) designed to expose scraping and browser automation tools to AI agents like Claude Desktop or Cursor [scrapling/cli.py:145-189](). It supports secure transport options, authentication tokens (`--auth-token`), host restrictions, and prompt-injection scrubbing.

For setup instructions and tool definitions, see [AI Integration (MCP Server)](#3.4).

Sources: [scrapling/cli.py:145-189](), [tests/cli/test_cli.py:50-101]()

---

## 3.5. Agent Skill and RAG Workflows

Scrapling supports specialized integration bundles for LLM agent frameworks (such as `Scrapling-Skill`) and Retrieval-Augmented Generation (RAG) pipelines. Features include native Markdown conversion (`Response.markdown()`) and specialized spiders like `SiteToMarkdownSpider` optimized for LLM ingestion.

For implementation guidelines and examples, see [Agent Skill and RAG Workflows](#3.5).

Sources: [tests/fetchers/test_response_markdown.py:64-108]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [agent-skill/Scrapling-Skill/SKILL.md](agent-skill/Scrapling-Skill/SKILL.md)
- [agent-skill/Scrapling-Skill/examples/README.md](agent-skill/Scrapling-Skill/examples/README.md)
- [pyproject.toml](pyproject.toml)
- [scrapling/__init__.py](scrapling/__init__.py)
- [scrapling/fetchers/__init__.py](scrapling/fetchers/__init__.py)
- [server.json](server.json)
- [setup.cfg](setup.cfg)

</details>



This page documents the Python API of Scrapling, covering the programmatic interface, lazy import mechanism, exposed classes, core types, and usage patterns for both synchronous and asynchronous operations.

For detailed documentation on specific components, see:
- HTML parsing and selection methods: [2.2]()
- Individual fetcher types: [2.3.1](), [2.3.2](), [2.3.3]()
- Session management: [2.4]()
- Custom data types: [2.5]()

For alternative interfaces to Scrapling, see [3.2]() (CLI), [3.3]() (Interactive Shell), and [3.4]() (AI Integration).

Sources: [scrapling/__init__.py:1-37]()

## Import System and Lazy Loading

Scrapling implements a lazy import mechanism in `scrapling/__init__.py` to minimize startup overhead and memory consumption. Because Scrapling includes heavy optional backends such as `playwright`, `patchright`, and `curl_cffi`, modules and classes are only imported when explicitly accessed.

### Import Structure and Data Flow

The following diagram bridges user space imports to internal code entities through the lazy import registry.

**System Entity Mapping: User Space to Code Space**

```mermaid
graph TB
    subgraph "User_Space"
        U1["from_scrapling_import_Fetcher"]
        U2["from_scrapling.fetchers_import_StealthyFetcher"]
        U3["from_scrapling.parser_import_Selector"]
    end
    
    subgraph "Registry_And_Resolver"
        GETATTR["scrapling.__init__.__getattr__"]
        LAZY["scrapling.__init__._LAZY_IMPORTS"]
        ALL["scrapling.__init__.__all__"]
    end
    
    subgraph "Internal_Modules"
        FETCHERS["scrapling.fetchers.requests"]
        STEALTH["scrapling.fetchers.stealth_chrome"]
        PARSER["scrapling.parser"]
        CUSTOM["scrapling.core.custom_types"]
    end
    
    subgraph "Code_Entities"
        F["class Fetcher"]
        AF["class AsyncFetcher"]
        SF["class StealthyFetcher"]
        SEL["class Selector"]
        SELS["class Selectors"]
        TH["class TextHandler"]
        AH["class AttributesHandler"]
    end
    
    U1 --> GETATTR
    GETATTR --> LAZY
    LAZY --> FETCHERS
    LAZY --> STEALTH
    
    FETCHERS --> F
    FETCHERS --> AF
    STEALTH --> SF
    PARSER --> SEL
    PARSER --> SELS
    CUSTOM --> TH
    CUSTOM --> AH
```

Sources: [scrapling/__init__.py:14-33](), [scrapling/fetchers/__init__.py:10-27]()

### Lazy Import Mapping

When an attribute is requested from the `scrapling` package, `__getattr__` looks up the target module and class name in `_LAZY_IMPORTS` and imports it dynamically [scrapling/__init__.py:26-33]().

| Exposed Name | Module Path | Target Class |
|--------------|-------------|--------------|
| `Fetcher` | `scrapling.fetchers` | `Fetcher` |
| `AsyncFetcher` | `scrapling.fetchers` | `AsyncFetcher` |
| `StealthyFetcher` | `scrapling.fetchers` | `StealthyFetcher` |
| `Selector` | `scrapling.parser` | `Selector` |
| `Selectors` | `scrapling.parser` | `Selectors` |
| `AttributesHandler` | `scrapling.core.custom_types` | `AttributesHandler` |
| `TextHandler` | `scrapling.core.custom_types` | `TextHandler` |

Sources: [scrapling/__init__.py:14-23]()

## Exposed Classes and Architecture

Scrapling organizes its capabilities into fetcher classes for network retrieval and parser classes for DOM navigation.

### Fetcher Hierarchy

**Fetcher Architecture Mapping**

```mermaid
graph TD
    subgraph "Fetcher_Modules"
        REQ["scrapling.fetchers.requests"]
        STEALTH["scrapling.fetchers.stealth_chrome"]
    end
    
    subgraph "Code_Entities"
        F["class Fetcher"]
        AF["class AsyncFetcher"]
        FS["class FetcherSession"]
        SF["class StealthyFetcher"]
        SS["class StealthySession"]
        ASS["class AsyncStealthySession"]
    end
    
    REQ --> F
    REQ --> AF
    REQ --> FS
    STEALTH --> SF
    STEALTH --> SS
    STEALTH --> ASS
```

Sources: [scrapling/fetchers/__init__.py:11-27]()

## Synchronous and Asynchronous Usage Patterns

### One-Off Requests

Users can perform immediate one-off requests using static or browser fetchers without instantiating sessions manually.

```python
from scrapling import Fetcher, StealthyFetcher

# Static HTTP GET request with TLS impersonation
response = Fetcher.get('https://example.com')

# Stealthy browser fetcher request handling JavaScript and Cloudflare
browser_response = StealthyFetcher.get('https://example.com')
```

Sources: [scrapling/__init__.py:14-23](), [scrapling/fetchers/__init__.py:11-27]()

### Asynchronous Operations

Using `AsyncFetcher` or `AsyncStealthySession` provides non-blocking operations integrated with `asyncio`.

```python
import asyncio
from scrapling import AsyncFetcher

async def main():
    response = await AsyncFetcher.get('https://example.com')
    print(response.status)

asyncio.run(main())
```

Sources: [scrapling/__init__.py:20-20](), [scrapling/fetchers/__init__.py:21-21]()

Sources: [scrapling/__init__.py:1-37](), [scrapling/fetchers/__init__.py:1-41](), [pyproject.toml:63-96]()

---

# Page: Command Line Interface (CLI)

# Command Line Interface (CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/cli.py](scrapling/cli.py)
- [scrapling/core/shell.py](scrapling/core/shell.py)
- [tests/cli/test_cli.py](tests/cli/test_cli.py)
- [tests/cli/test_markdown_blocks.py](tests/cli/test_markdown_blocks.py)
- [tests/cli/test_shadow_cli.py](tests/cli/test_shadow_cli.py)
- [tests/fetchers/test_impersonate_list.py](tests/fetchers/test_impersonate_list.py)
- [tests/fetchers/test_response_markdown.py](tests/fetchers/test_response_markdown.py)

</details>



The Command Line Interface (CLI) provides direct terminal access to Scrapling's core functionality without writing Python code. It exposes top-level commands for browser dependency installation (`install`), interactive debugging sessions (`shell`), AI integration (`mcp`), and one-off web scraping tasks (`extract`) with automatic content conversion to HTML, Markdown, or plain text formats.

For interactive shell features and shortcuts, see [Interactive Shell](3.3). For MCP server details and AI integration, see [AI Integration (MCP Server)](3.4). For programmatic usage of the underlying fetchers, see [Python API](3.1).

Sources: [scrapling/cli.py:1-184]()

## CLI Architecture

The CLI is implemented as a [Click](https://click.palletsprojects.com/) application (`main`) with a main command group and top-level commands (`install`, `shell`, `mcp`, `extract`) [scrapling/cli.py:1-184](). 

### Code Entity Mapping

The following diagram bridges user-facing CLI operations to their internal implementation functions and classes within `scrapling/cli.py` and `scrapling/core/shell.py`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLICommand["CLI Command Group scrapling/cli.py"]
    end

    subgraph "CodeEntitySpace"
        main["main() scrapling/cli.py"]
        install["install() scrapling/cli.py:120"]
        shell["shell() scrapling/core/shell.py"]
        mcp["mcp() scrapling/cli.py:145"]
        extract_group["extract() scrapling/cli.py"]
        
        Execute["__Execute() scrapling/cli.py:25"]
        Request_and_Save["__Request_and_Save() scrapling/cli.py:42"]
        BuildRequest["__BuildRequest() scrapling/cli.py:87"]
        Convertor["Convertor scrapling/core/shell.py"]
    end

    CLICommand --> main
    main --> install
    main --> shell
    main --> mcp
    main --> extract_group
    
    install --> Execute
    extract_group --> Request_and_Save
    Request_and_Save --> BuildRequest
    Request_and_Save --> Convertor
```

Sources: [scrapling/cli.py:1-184](), [scrapling/core/shell.py:1-140]()

## Command Reference

### install Command

The `install` command downloads and installs browser dependencies required by browser-based fetchers [scrapling/cli.py:110-120](). 

```bash
scrapling install [--force]
```

**Options:**

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-f, --force` | flag | `False` | Force reinstallation of all dependencies [scrapling/cli.py:111-119]() |

The installation process executes system commands sequentially [scrapling/cli.py:121-140]():
1. `playwright install chromium` - Installs Chromium via `__Execute` [scrapling/cli.py:122-125]().
2. `playwright install-deps chromium` - Installs system dependencies [scrapling/cli.py:126-135]().
3. `update_tld_names` - Updates Top Level Domain names [scrapling/cli.py:136-138]().

Upon successful completion, a marker file `.scrapling_dependencies_installed` is created in the package directory to prevent redundant installations [scrapling/cli.py:140]().

Sources: [scrapling/cli.py:110-143]()

### shell Command

Launches an interactive IPython-based shell with pre-configured Scrapling objects and shortcuts [scrapling/core/shell.py:1-140]().

```bash
scrapling shell [--code CODE] [--loglevel LEVEL]
```

The shell provides a custom namespace with pre-imported parsing classes (`Selector`, `Selectors`) and utility functions [scrapling/core/shell.py:24-43]().

Sources: [scrapling/core/shell.py:1-45]()

### mcp Command

Starts the Model Context Protocol (MCP) server for AI integration. It supports both standard I/O and streamable HTTP transports [scrapling/cli.py:145-184]().

```bash
scrapling mcp [--http] [--host HOST] [--port PORT] [--executable-path PATH] [--auth-token TOKEN] [--allowed-host HOST] [--no-auth]
```

**Options:**

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--http` | flag | `False` | Use streamable-http transport [scrapling/cli.py:147-151]() |
| `--host` | string | `"127.0.0.1"` | Host address for HTTP mode [scrapling/cli.py:152-157]() |
| `--port` | integer | `8000` | Port number for HTTP mode [scrapling/cli.py:158-160]() |
| `--executable-path` | string | `None` | Custom browser path for tools [scrapling/cli.py:161-167]() |
| `--auth-token` | string | `None` | Authorization token for HTTP transport [scrapling/cli.py:169-174]() |
| `--allowed-host` | string | `()` | Allowed hosts for DNS-rebinding protection [scrapling/cli.py:176-181]() |
| `--no-auth` | flag | `False` | Disable authentication for HTTP transport [scrapling/cli.py:182-184]() |

Sources: [scrapling/cli.py:145-184](), [tests/cli/test_cli.py:50-143]()

## extract Command Group

The `extract` command group provides subcommands for fetching web pages and saving their content to files. The output file extension determines the content extraction format [scrapling/cli.py:21]().

### Output File Formats

| Extension | Format | Processing |
|-----------|--------|------------|
| `.md` | Markdown | HTML converted to Markdown via `Convertor` [scrapling/core/shell.py:1-100]() |
| `.html` | Raw HTML | Direct HTML content output [scrapling/core/shell.py:1-100]() |
| `.txt` | Plain Text | Extracted text content [scrapling/core/shell.py:1-100]() |

Sources: [scrapling/cli.py:21](), [scrapling/core/shell.py:1-100]()

### AI-Targeted Sanitization
All extract commands support an `--ai-targeted` flag [scrapling/cli.py:47](). When enabled in `__Request_and_Save` [scrapling/cli.py:42]():
- It sets `block_ads` to `True` for browser-based fetchers [scrapling/cli.py:58-59]().
- It calls `Convertor.write_content_to_file` with `main_content_only=True` [scrapling/cli.py:61]().
- This triggers sanitization of hidden elements (CSS-hidden declarations, `aria-hidden`, `template` tags) [scrapling/core/shell.py:72-125]() and strips zero-width and control characters [scrapling/core/shell.py:87-89]().

Sources: [scrapling/cli.py:42-63](), [scrapling/core/shell.py:72-125]()

### Subcommand Reference

#### HTTP Methods (`get`, `post`, `put`, `delete`)
These subcommands use the static `Fetcher` engine.

- **get**: `scrapling extract get URL OUTPUT_FILE [OPTIONS]` [scrapling/cli.py:225]()
- **post**: `scrapling extract post URL OUTPUT_FILE [OPTIONS]` [scrapling/cli.py:312]()
- **put**: `scrapling extract put URL OUTPUT_FILE [OPTIONS]` [scrapling/cli.py:410]()
- **delete**: `scrapling extract delete URL OUTPUT_FILE [OPTIONS]` [scrapling/cli.py:504]()

**POST/PUT Specific Options:**
- `-d, --data`: Form data as string [scrapling/cli.py:322]().
- `-j, --json`: JSON payload parsed via `__ParseJSONData` [scrapling/cli.py:31-40]().

Sources: [scrapling/cli.py:31-107](), [scrapling/cli.py:225-504]()

## Data Flow and Implementation

### Request Execution Flow
The following diagram maps the execution pipeline from terminal inputs through request construction and saving logic to the target output file, bridging user invocation concepts to concrete code entities.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserCLI["TerminalExtractCommand"]
    end

    subgraph "CodeEntitySpace"
        build["__BuildRequest() scrapling/cli.py:87"]
        req_save["__Request_and_Save() scrapling/cli.py:42"]
        fetcher["Fetcher.get() scrapling/fetchers"]
        conv["Convertor.write_content_to_file() scrapling/core/shell.py"]
        file["OutputFile html md txt"]
    end

    UserCLI --> build
    build --> req_save
    req_save --> fetcher
    fetcher --> conv
    conv --> file
```

**Implementation Details:**
- **Argument Parsing**: `__ParseExtractArguments` [scrapling/cli.py:65-84]() handles header conversion via `_ParseHeaders` [scrapling/cli.py:9]() and cookie parsing via `_CookieParser` [scrapling/cli.py:9]().
- **JSON Handling**: `__ParseJSONData` [scrapling/cli.py:31-40]() uses `orjson.loads` for high-performance JSON parsing [scrapling/cli.py:12]().

Sources: [scrapling/cli.py:31-107](), [scrapling/core/shell.py:1-140]()

---

# Page: Interactive Shell

# Interactive Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/scrapling_shell_curl.png](docs/assets/scrapling_shell_curl.png)
- [scrapling/cli.py](scrapling/cli.py)
- [scrapling/core/shell.py](scrapling/core/shell.py)
- [tests/cli/test_cli.py](tests/cli/test_cli.py)
- [tests/core/__init__.py](tests/core/__init__.py)
- [tests/core/test_shell_core.py](tests/core/test_shell_core.py)
- [tests/core/test_storage_core.py](tests/core/test_storage_core.py)
- [tests/fetchers/test_impersonate_list.py](tests/fetchers/test_impersonate_list.py)
- [tests/fetchers/test_response_markdown.py](tests/fetchers/test_response_markdown.py)

</details>



## Purpose and Scope

The Interactive Shell is an IPython-based command-line interface for developing and testing web scraping scripts interactively. It provides pre-loaded Scrapling objects, convenient shortcuts for common operations, page history tracking, curl command conversion from browser DevTools, and browser preview capabilities. This document covers the shell's architecture, available commands, and implementation details of the curl conversion engine.

For information about using Scrapling programmatically in Python scripts, see [Python API](#3.1). For command-line extraction without the interactive shell, see [Command Line Interface (CLI)](#3.2).

Sources: [scrapling/core/shell.py:2-685](), [scrapling/cli.py:1-674]()

---

## Launching the Shell

The interactive shell is invoked using the `scrapling shell` command, which is registered in the CLI system:

```bash
# Start the interactive shell
scrapling shell

# Evaluate code and exit (useful for scripting)
scrapling shell -c "get('https://quotes.toscrape.com'); print(len(page.css('.quote')))"

# Set logging level
scrapling shell --loglevel info
```

The shell command accepts options such as `--code`/`-c` for one-shot evaluation and `--loglevel`/`-L` for setting logging levels.

Sources: [scrapling/cli.py:1-198]()

---

## Shell Architecture

The interactive shell is implemented through the `CustomShell` class in `scrapling/core/shell.py`, which wraps IPython's `InteractiveShellEmbed` and pre-configures it with Scrapling-specific objects and utilities.

```mermaid
graph TB
    subgraph "CLI Entry Point"
        CLI["cli.py:install/shell"]
    end
    
    subgraph "Shell Core"
        CustomShell["CustomShell class<br/>scrapling/core/shell.py"]
        IPython["InteractiveShellEmbed<br/>IPython framework"]
        
        CustomShell --> IPython
    end
    
    subgraph "Pre-loaded Components"
        Fetchers["Fetcher classes<br/>Fetcher, AsyncFetcher<br/>StealthyFetcher, AsyncStealthyFetcher"]
        Selector["Selector class<br/>scrapling.parser"]
        CurlParser["CurlParser<br/>scrapling/core/shell.py"]
        Utilities["Utility functions<br/>view, uncurl, curl2fetcher"]
    end
    
    subgraph "State Management"
        Page["page / response<br/>Last fetched page"]
        Pages["pages<br/>Last 5 pages history"]
    end
    
    CLI --> CustomShell
    CustomShell --> Fetchers
    CustomShell --> Selector
    CustomShell --> CurlParser
    CustomShell --> Utilities
    CustomShell --> Page
    CustomShell --> Pages
```

**Diagram: Shell Architecture and Component Relationships**

Sources: [scrapling/core/shell.py:2-685](), [scrapling/cli.py:1-198]()

---

## Shell Namespace and Available Objects

The shell provides a pre-configured namespace with all Scrapling classes and convenience functions.

### Fetcher Classes and Selectors

| Object | Type | Description |
|--------|------|-------------|
| `Fetcher` | Class | Static HTTP fetcher for GET/POST/PUT/DELETE requests |
| `AsyncFetcher` | Class | Asynchronous static HTTP fetcher |
| `StealthyFetcher` | Class | Single stealth browser fetcher combining CDP/stealth capabilities |
| `AsyncStealthyFetcher` | Class | Asynchronous version of `StealthyFetcher` |
| `Selector` | Class | HTML/XML parser for direct use [scrapling/core/shell.py:30-30]() |

### Convenience Shortcuts

The shell wraps common fetcher methods to automatically update page history:

| Shortcut | Equivalent | Description |
|----------|------------|-------------|
| `get(url, **kwargs)` | `Fetcher.get(url, **kwargs)` | Perform HTTP GET request |
| `post(url, **kwargs)` | `Fetcher.post(url, **kwargs)` | Perform HTTP POST request |
| `put(url, **kwargs)` | `Fetcher.put(url, **kwargs)` | Perform HTTP PUT request |
| `delete(url, **kwargs)` | `Fetcher.delete(url, **kwargs)` | Perform HTTP DELETE request |
| `fetch(url, **kwargs)` | `StealthyFetcher.fetch(url, **kwargs)` | Fetch with browser automation and stealth |

### Utility Functions

| Function | Description |
|----------|-------------|
| `uncurl(curl_command)` | Parse curl command into `Request` namedtuple [scrapling/core/shell.py:56-69]() |
| `curl2fetcher(curl_command)` | Execute curl command using `Fetcher` [scrapling/core/shell.py:99-150]() |
| `view(page)` | Open page HTML in default browser [scrapling/core/shell.py:11-11]() |

Sources: [scrapling/core/shell.py:30-685]()

---

## Shortcut Implementation and Page History

The shell implements automatic page tracking by wrapping fetcher methods and maintaining execution history.

```mermaid
graph LR
    UserCall["User calls:<br/>page = get(url)"]
    Wrapper["Wrapper function<br/>scrapling/core/shell.py"]
    FetcherMethod["Fetcher.get(url)"]
    UpdatePage["State updater<br/>scrapling/core/shell.py"]
    
    UserCall --> Wrapper
    Wrapper --> FetcherMethod
    FetcherMethod --> UpdatePage
    
    subgraph "State Updates"
        UpdatePage --> CurrentPage["self.page = result"]
        UpdatePage --> History["self.pages.append(result)<br/>Keep last 5"]
        UpdatePage --> Namespace["shell.user_ns update"]
    end
```

**Diagram: Shortcut Method Wrapping and State Management**

The state manager maintains `page`/`response` for the most recent `Response` object and `pages` containing up to 5 recent responses in FIFO order.

Sources: [scrapling/core/shell.py:2-685]()

---

## Curl Command Conversion

Converting curl commands copied from browser DevTools into Scrapling requests is handled by the `CurlParser` class [scrapling/core/shell.py:140-146]().

```mermaid
graph TB
    subgraph "User Workflow"
        DevTools["Browser DevTools<br/>Copy as cURL"]
        ShellInput["Shell:<br/>uncurl(curl_command)<br/>or<br/>curl2fetcher(curl_command)"]
    end
    
    subgraph "CurlParser Class"
        Parser["CurlParser<br/>scrapling/core/shell.py:140"]
        ArgParser["NoExitArgumentParser<br/>scrapling/core/shell.py:128"]
    end
    
    subgraph "Request Components"
        Method["HTTP method<br/>GET/POST/PUT/DELETE"]
        URL["URL"]
        Headers["Headers<br/>_ParseHeaders"]
        Cookies["Cookies<br/>_CookieParser"]
        Data["Data/JSON payload"]
        Proxy["Proxy configuration"]
    end
    
    DevTools --> ShellInput
    ShellInput --> Parser
    Parser --> ArgParser
    ArgParser --> Method
    ArgParser --> URL
    ArgParser --> Headers
    ArgParser --> Cookies
    ArgParser --> Data
    ArgParser --> Proxy
```

**Diagram: Curl Command Parsing Pipeline**

### Supported Curl Flags

`CurlParser` supports standard curl flags such as `-X`, `-H`, `-d`, `--data-raw`, `-b`, `-x`, and `-G`.

Sources: [scrapling/core/shell.py:56-300](), [tests/core/test_shell_core.py:1-189]()

---

## Browser Preview Feature

The `view` function allows users to open a page's HTML content in their default browser for visual inspection, utilizing Python's `webbrowser` module [scrapling/core/shell.py:11-11] and temporary files [scrapling/core/shell.py:9-9]().

Sources: [scrapling/core/shell.py:9-11]()

---

## Error Handling

`CurlParser` utilizes a custom `NoExitArgumentParser` subclass of `argparse.ArgumentParser` to catch CLI and curl parsing errors and raise a `ValueError` instead of terminating the interpreter session [scrapling/core/shell.py:128-138]().

Sources: [scrapling/core/shell.py:128-138]()

---

# Page: AI Integration (MCP Server)

# AI Integration (MCP Server)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-skill/Scrapling-Skill.zip](agent-skill/Scrapling-Skill.zip)
- [agent-skill/Scrapling-Skill/references/mcp-server.md](agent-skill/Scrapling-Skill/references/mcp-server.md)
- [docs/ai/mcp-server.md](docs/ai/mcp-server.md)
- [docs/api-reference/mcp-server.md](docs/api-reference/mcp-server.md)
- [scrapling/core/ai/__init__.py](scrapling/core/ai/__init__.py)
- [scrapling/core/ai/_browser_actions.py](scrapling/core/ai/_browser_actions.py)
- [scrapling/core/ai/_network_formatting.py](scrapling/core/ai/_network_formatting.py)
- [scrapling/core/ai/_snapshot_search.py](scrapling/core/ai/_snapshot_search.py)
- [scrapling/core/ai/server.py](scrapling/core/ai/server.py)
- [tests/ai/test_ai_mcp.py](tests/ai/test_ai_mcp.py)
- [tests/ai/test_browser_actions.py](tests/ai/test_browser_actions.py)
- [tests/ai/test_browser_evaluate.py](tests/ai/test_browser_evaluate.py)
- [tests/ai/test_browser_fill_fields.py](tests/ai/test_browser_fill_fields.py)
- [tests/ai/test_browser_mouse.py](tests/ai/test_browser_mouse.py)
- [tests/ai/test_browser_press_key.py](tests/ai/test_browser_press_key.py)
- [tests/ai/test_browser_screenshot.py](tests/ai/test_browser_screenshot.py)
- [tests/ai/test_browser_wait.py](tests/ai/test_browser_wait.py)
- [tests/ai/test_browser_wheel.py](tests/ai/test_browser_wheel.py)

</details>



This page documents Scrapling's Model Context Protocol (MCP) server (`ScraplingMCPServer`), which exposes sixteen web scraping tools and browser interaction features to AI agents like Claude Desktop, Cursor, and other MCP-compatible clients [docs/ai/mcp-server.md:10-14](), [scrapling/core/ai/__init__.py:15](). The MCP server provides structured tools that leverage Scrapling's fetchers and browsers to extract targeted content, perform browser actions, and inspect network logs [docs/ai/mcp-server.md:10-69]().

For general usage of Scrapling's fetchers in Python scripts, see [Static HTTP Fetchers](2.3.1), [Stealthy Browser Fetcher](2.3.2), and [Sessions and State Management](2.4). For command-line extraction without AI, see [Command Line Interface (CLI)](3.2).

## Overview

The MCP server transforms Scrapling's underlying HTTP and browser infrastructure into a set of AI-accessible tools. The server features sixteen tools split between one-shot tasks (which close their resources immediately) and persistent session tasks (which maintain cookies, storage state, and open tabs across multiple calls) [docs/ai/mcp-server.md:14](). 

Responses are returned as structured `ResponseModel` objects or via specialized content blocks (such as images for screenshots or text for markdown/HTML/snapshot extraction) [docs/api-reference/mcp-server.md:31-34]().

### MCP Server Architecture

```mermaid
graph TB
    subgraph "AI Clients"
        Claude["ClaudeDesktop"]
        Cursor["CursorIDE"]
        CustomClient["CustomMCPClient"]
    end
    
    subgraph "Transport Layer"
        StdIO["stdioTransport"]
        HTTP["HTTPTransport"]
    end
    
    subgraph "Code Entity Space [scrapling/core/ai/server.py]"
        MCPServer["ScraplingMCPServer"]
        Auth["_StaticTokenVerifier"]
        
        subgraph "Tool Methods"
            MakeReq["make_request()"]
            FetchOnce["browser_fetch_once()"]
            BrowserFetch["browser_fetch()"]
            BrowserActions["browser_actions()"]
            Screenshot["browser_screenshot()"]
            SessionTools["open_request_session() / browser_open()"]
        end
    end
    
    subgraph "Fetcher Subsystem"
        Fetcher["FetcherSession"]
        StealthyS["AsyncStealthySession"]
    end
    
    subgraph "Content Processing"
        Convertor["Convertor._extract_content()"]
        ResponseModel["ResponseModel"]
    end
    
    Claude --> StdIO
    Cursor --> StdIO
    CustomClient --> HTTP
    
    StdIO --> MCPServer
    HTTP --> Auth
    Auth --> MCPServer
    
    MCPServer --> MakeReq
    MCPServer --> FetchOnce
    MCPServer --> BrowserFetch
    MCPServer --> BrowserActions
    MCPServer --> Screenshot
    MCPServer --> SessionTools
    
    MakeReq --> Fetcher
    FetchOnce --> StealthyS
    BrowserFetch --> StealthyS
    BrowserActions --> StealthyS
    Screenshot --> StealthyS
    
    Fetcher --> Convertor
    StealthyS --> Convertor
    
    Convertor --> ResponseModel
```

Sources: [scrapling/core/ai/server.py:113-178](), [docs/ai/mcp-server.md:9-69]()

## Installation and Setup

The MCP server requires the `ai` extra to be installed [docs/ai/mcp-server.md:74-75]():

```bash
pip install "scrapling[ai]"
```

For browser-based tools, you must also install browser dependencies via the CLI [docs/ai/mcp-server.md:77-78]():

```bash
scrapling install
```

Sources: [docs/ai/mcp-server.md:74-78]()

## Starting the Server, Transports, and Authentication

The MCP server can be started using the console script entry point or via the CLI [docs/api-reference/mcp-server.md:10-14]():

```bash
scrapling mcp
```

Or programmatically by instantiating `ScraplingMCPServer` [docs/api-reference/mcp-server.md:19-23]():

```python
from scrapling.core.ai import ScraplingMCPServer

server = ScraplingMCPServer()
server.serve(http=False, host="127.0.0.1", port=8000)
```

To use a custom Chromium executable path, configure `executable_path`:

```python
server = ScraplingMCPServer(executable_path="/path/to/chromium")
```

### Stdio Mode (Default)
The stdio transport is used by local desktop AI clients like Claude Desktop and Cursor. The AI client spawns this process and communicates via JSON-RPC over stdio [docs/ai/mcp-server.md:89-95]().

### HTTP Mode and Authentication
For remote or streamable HTTP transport, Scrapling supports bearer token verification via `_StaticTokenVerifier` when `SCRAPLING_MCP_AUTH_TOKEN` or `--auth-token` is provided [tests/ai/test_ai_mcp.py:32](), [scrapling/core/ai/server.py:72]():

```bash
scrapling mcp --http --auth-token YOUR_TOKEN --host 127.0.0.1 --port 8000
```

Sources: [tests/ai/test_ai_mcp.py:20-35](), [scrapling/core/ai/server.py:70-73](), [docs/api-reference/mcp-server.md:10-29]()

## Available Tools and Mapping

The MCP server exposes 16 tools categorized into one-shot fetchers, persistent session management, state persistence, browser actions, evaluation, and network history inspection [docs/ai/mcp-server.md:12-68](), [tests/ai/test_ai_mcp.py:40-57]().

| Tool Name | Tool Type | Description |
|-----------|-----------|-------------|
| `make_request` | One-shot HTTP | Fast HTTP requests (GET, POST, PUT, DELETE) with TLS impersonation [docs/ai/mcp-server.md:19]() |
| `browser_fetch_once` | One-shot Browser | Render JavaScript, bypass Cloudflare/Turnstile, and close browser [docs/ai/mcp-server.md:22]() |
| `open_request_session` | Session Management | Create persistent static HTTP session [docs/ai/mcp-server.md:28]() |
| `browser_open` | Session Management | Create persistent stealthy browser session [docs/ai/mcp-server.md:27]() |
| `close_session` | Session Management | Close active session and free resources [docs/ai/mcp-server.md:29]() |
| `list_sessions` | Session Management | List active sessions with effective settings [docs/ai/mcp-server.md:30]() |
| `browser_save_state` | Browser State | Save cookies, local storage, and IndexedDB to JSON [docs/ai/mcp-server.md:34]() |
| `browser_load_state` | Browser State | Restore saved JSON state into an active browser session [docs/ai/mcp-server.md:35]() |
| `session_make_request` | Session Fetching | Make HTTP request reusing an open request session [docs/ai/mcp-server.md:41]() |
| `browser_fetch` | Session Fetching | Fetch URL through an open browser session with element snapshots [docs/ai/mcp-server.md:40]() |
| `browser_screenshot` | Visual Capture | Capture page or element as PNG or JPEG image block [docs/ai/mcp-server.md:45]() |
| `browser_extract` | Content Reading | Read page or element as snapshot, HTML, Markdown, or text [docs/ai/mcp-server.md:49]() |
| `browser_actions` | Browser Actions | Chain mouse moves, clicks, typing, dropdowns, and waits [docs/ai/mcp-server.md:53-59]() |
| `browser_evaluate` | JavaScript Execution | Run custom JavaScript and return JSON results [docs/ai/mcp-server.md:63]() |
| `browser_network_requests` | Network History | List completed HTTP requests across tabs and actions [docs/ai/mcp-server.md:67]() |
| `browser_network_request` | Network History | Inspect summary, headers, or response body of a request [docs/ai/mcp-server.md:68]() |

### Tool-to-Fetcher Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        req["make_request()"]
        b_once["browser_fetch_once()"]
        b_fetch["browser_fetch()"]
        actions["browser_actions()"]
        net["browser_network_requests()"]
    end
    
    subgraph "Code Entity Space"
        FetcherSession["FetcherSession"]
        AsyncStealthySession["AsyncStealthySession"]
        MCPServer["ScraplingMCPServer"]
    end
    
    req --> FetcherSession
    b_once --> AsyncStealthySession
    b_fetch --> AsyncStealthySession
    actions --> AsyncStealthySession
    net --> MCPServer
```

Sources: [tests/ai/test_ai_mcp.py:40-57](), [scrapling/core/ai/server.py:41]()

## Browser Actions and Interactions

The `browser_actions` tool allows agents to execute complex interaction chains in a single call [docs/ai/mcp-server.md:53](). It supports twelve discriminative action types:

```mermaid
graph TD
    Actions["browser_actions()"] --> Move["move"]
    Actions --> Click["click"]
    Actions --> Wheel["wheel"]
    Actions --> Textbox["textbox"]
    Actions --> Checkbox["checkbox"]
    Actions --> Radio["radio"]
    Actions --> Combobox["combobox"]
    Actions --> PressKey["press_key"]
    Actions --> Dialog["dialog"]
    Actions --> WaitTime["wait_time"]
    Actions --> WaitElement["wait_element"]
    Actions --> WaitLoad["wait_load"]
```

Sources: [tests/ai/test_browser_mouse.py:78-91](), [tests/ai/test_browser_fill_fields.py:73-86](), [tests/ai/test_browser_wait.py:49-62]()

- **Mouse & Scrolling**: `move`, `click` (supports left, right, middle, double-clicks, and coordinates or snapshot refs like `aria-ref=e4`), and `wheel` [docs/ai/mcp-server.md:55](), [tests/ai/test_browser_mouse.py:113]()
- **Form Fields**: `textbox` (supports clearing or typing), `checkbox`, `radio`, and `combobox` (native dropdown selection by visible label) [docs/ai/mcp-server.md:57](), [tests/ai/test_browser_fill_fields.py:125-135]()
- **Keyboard & Dialogs**: `press_key` for shortcuts (`Enter`, `Tab`, `ControlOrMeta+A`) and `dialog` replies [docs/ai/mcp-server.md:53-57](), [tests/ai/test_browser_press_key.py:69]()
- **Waits**: `wait_time`, `wait_element` (`attached`, `detached`, `visible`, `hidden`), and `wait_load` (`domcontentloaded`, `load`, `networkidle`) [docs/ai/mcp-server.md:59](), [tests/ai/test_browser_wait.py:68-71]()

## Content Extraction and Prompt-Injection Stripping

Content retrieved by fetch tools is processed via `_translate_response`, which extracts requested formats (markdown, HTML, text, or AI snapshots) and sanitizes payloads [scrapling/core/ai/server.py:162-178]().

### Prompt-Injection and Control Character Protection
To prevent prompt injection attacks or parsing crashes caused by control characters (e.g., `U+0008` backspace or vertical tabs), Scrapling strips illegal control characters using `_CONTROL_CHARS_PATTERN` [tests/ai/test_ai_mcp.py:60-78](), [scrapling/core/ai/server.py:169-170]().

### Extraction Data Flow

```mermaid
graph TB
    Response["Response"] --> Strip["_CONTROL_CHARS_PATTERN.sub()"]
    Strip --> Convert["Convertor._extract_content()"]
    Convert --> Translate["_translate_response()"]
    Translate --> Model["ResponseModel"]
```

Sources: [scrapling/core/ai/server.py:162-178](), [tests/ai/test_ai_mcp.py:60-78]()

## Client Integration

### Claude Desktop Integration
Configure `claude_desktop_config.json` to spawn the Scrapling MCP server via `stdio` [docs/ai/mcp-server.md:89-95]():

```json
{
  "mcpServers": {
    "scrapling": {
      "command": "scrapling",
      "args": ["mcp"]
    }
  }
}
```

Sources: [docs/ai/mcp-server.md:89-95]()

## Agent Skill Integration

Scrapling includes an agent skill bundle (`Scrapling-Skill.zip`) containing reference documentation and examples for LLMs [agent-skill/Scrapling-Skill/SKILL.md:1-3](), [agent-skill/Scrapling-Skill/references/mcp-server.md:1-3]().

Sources: [agent-skill/Scrapling-Skill/SKILL.md:1-3](), [agent-skill/Scrapling-Skill/references/mcp-server.md:1-3]()

---

# Page: Agent Skill and RAG Workflows

# Agent Skill and RAG Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-skill/Scrapling-Skill/references/building-rag-systems.md](agent-skill/Scrapling-Skill/references/building-rag-systems.md)
- [agent-skill/Scrapling-Skill/references/spiders/generic-templates.md](agent-skill/Scrapling-Skill/references/spiders/generic-templates.md)
- [docs/ai/agent-skill.md](docs/ai/agent-skill.md)
- [docs/ai/building-rag-systems.md](docs/ai/building-rag-systems.md)
- [docs/spiders/generic-templates.md](docs/spiders/generic-templates.md)
- [docs/tutorials/replacing_ai.md](docs/tutorials/replacing_ai.md)
- [scrapling/spiders/__init__.py](scrapling/spiders/__init__.py)
- [scrapling/spiders/templates/__init__.py](scrapling/spiders/templates/__init__.py)
- [scrapling/spiders/templates/crawler.py](scrapling/spiders/templates/crawler.py)
- [scrapling/spiders/templates/shopify.py](scrapling/spiders/templates/shopify.py)
- [scrapling/spiders/templates/site_to_markdown.py](scrapling/spiders/templates/site_to_markdown.py)
- [tests/spiders/test_shopify.py](tests/spiders/test_shopify.py)
- [tests/spiders/test_site_to_markdown.py](tests/spiders/test_site_to_markdown.py)

</details>



This page documents Scrapling's agent-skill package (`Scrapling-Skill` bundle) and its Retrieval-Augmented Generation (RAG) oriented features. It covers how Scrapling equips AI coding agents with deep domain knowledge through the `SKILL.md` specification, converts raw web responses into sanitized, LLM-ready Markdown via `Response.markdown()`, and automates whole-site corpus generation using `SiteToMarkdownSpider` (aliased as `ContentSpider`) [agent-skill/Scrapling-Skill/references/building-rag-systems.md:1-50](), [scrapling/spiders/templates/site_to_markdown.py:1-50]().

---

## 1. The Scrapling Agent Skill Package

Scrapling includes an official agent skill package (`Scrapling-Skill`) aligned with the [AgentSkill](https://agentskills.io/specification) specification. This bundle allows AI agents and coding assistants—such as [OpenClaw](https://github.com/openclaw/openclaw) and [Claude Code](https://claude.com/product/claude-code)—to reason about Scrapling's APIs, fetchers, and spider framework without requiring external web searches or guesswork [docs/ai/agent-skill.md:1-12]().

The skill package is defined primarily by its manifest and documentation references located under the `agent-skill/` directory [docs/ai/agent-skill.md:10-41]().

```
agent-skill/
├── Scrapling-Skill/
│   ├── SKILL.md
│   ├── references/
│   │   ├── building-rag-systems.md
│   │   ├── fetching/choosing.md
│   │   └── spiders/
│   └── examples/
└── README.md
```

When executing command-line scraping operations via agent tooling, the `--ai-targeted` argument must be supplied [agent-skill/Scrapling-Skill/SKILL.md:37](). This flag enables automatic ad-blocking for browser commands to preserve context tokens and strips malicious prompt-injection payloads from target web pages.

```mermaid
graph TD
    sub5 ["Natural Language Space"]
    sub5 -->| "User Prompt / Agent Request" | node1
    
    sub6 ["Code Entity Space"]
    node1["SKILL.md Metadata & Docs"] -->| "Clawhub / skills.sh" | node2["scrapling-official Skill Bundle"]
    node2 -->| "Execution with --ai-targeted" | node3["scrapling extract CLI"]
    node3 -->| "Sanitized Output" | node4["LLM / Agent Context"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Agent Skill architecture bridging natural language agent commands to executable Scrapling CLI routines [docs/ai/agent-skill.md:1-41]().*

**Sources:** `docs/ai/agent-skill.md:1-41`, `agent-skill/Scrapling-Skill/SKILL.md:1-50`

---

## 2. Response Markdown Conversion

RAG systems depend on clean textual tokens. Raw HTML introduces structural markup, navigation blocks, inline scripts, tracking tags, and hidden content that degrade retrieval quality and waste embedding tokens. Scrapling provides a native Markdown conversion utility directly on its unified `Response` object [agent-skill/Scrapling-Skill/references/fetching/choosing.md:78-83]().

Every fetcher (`Fetcher`, `AsyncFetcher`, `DynamicFetcher`, `StealthyFetcher`) yields a `Response` instance equipped with the `markdown()` method [agent-skill/Scrapling-Skill/references/building-rag-systems.md:15-23]().

```python
from scrapling.fetchers import Fetcher

# Convert a fetched page directly to clean Markdown
markdown_content = Fetcher.get("https://example.com").markdown(main_content_only=True)
```

### Sanitization and Security
Before converting HTML to Markdown, the extraction engine sanitizes the DOM. It strips out:
- JavaScript blocks (`<script>`) and stylesheets (`<style>`)
- HTML comments and `<template>` tags
- CSS-hidden elements and elements carrying `aria-hidden="true"`
- Zero-width characters and invisible tracking elements

This aggressive cleaning prevents prompt-injection payloads embedded in untrusted web pages from reaching downstream LLM context windows [agent-skill/Scrapling-Skill/references/building-rag-systems.md:42-43]().

```mermaid
graph TD
    sub5 ["Natural Language Space"]
    sub5 -->| "Request Markdown Extraction" | node1
    
    sub6 ["Code Entity Space"]
    node1["Fetcher.get() / StealthyFetcher.fetch()"] -->| "Returns" | node2["Response Object"]
    node2 -->| "Invokes markdown()" | node3["Response.markdown()"]
    node3 -->| "Strips Scripts, Styles, Hidden Nodes" | node4["Sanitized DOM Elements"]
    node4 -->| "Generates" | node5["LLM-Ready Markdown Output"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Data flow for converting raw web responses into sanitized Markdown via `Response.markdown()` [agent-skill/Scrapling-Skill/references/building-rag-systems.md:15-43]().*

**Sources:** `agent-skill/Scrapling-Skill/references/building-rag-systems.md:15-43`, `agent-skill/Scrapling-Skill/references/fetching/choosing.md:78-83`

---

## 3. Bulk Ingestion Pipelines (`SiteToMarkdownSpider`)

To ingest entire websites into a Markdown corpus for vector database ingestion, Scrapling provides the `SiteToMarkdownSpider` template (also exported as `ContentSpider`) [scrapling/spiders/__init__.py:15-16](). Built on top of the spider framework (`CrawlSpider`), it inherits automatic concurrency control, `AutoThrottle`, robots.txt compliance, and pause/resume capabilities [agent-skill/Scrapling-Skill/references/building-rag-systems.md:46]().

### Implementation Mechanics
`SiteToMarkdownSpider` is defined in `scrapling/spiders/templates/site_to_markdown.py`. It requires `allowed_domains` to be explicitly configured to constrain the crawl scope [tests/spiders/test_site_to_markdown.py:70-76]().

```python
from scrapling.spiders import ContentSpider

class DocsSpider(ContentSpider):
    name = "docs"
    start_urls = ["https://example.com/docs/"]
    allowed_domains = {"example.com"}
    output_dir = "docs_markdown"
    max_pages = 200

result = DocsSpider().start()
result.items.to_jsonl("docs.jsonl")
```

During execution, `parse()` extracts page titles and Markdown strings, tracking traversal depth via internal counters [tests/spiders/test_site_to_markdown.py:79-93]().

When `output_dir` is specified, `on_scraped_item()` automatically persists individual Markdown files using asynchronous path operations (`AsyncPath`), generating filesystem-safe names through `_filename_for()` [tests/spiders/test_site_to_markdown.py:128-155]().

**Sources:** `scrapling/spiders/__init__.py:15-16`, `tests/spiders/test_site_to_markdown.py:70-155`

---

## 4. Building End-to-End RAG Ingestion Systems

The output generated by `SiteToMarkdownSpider` (via `.jsonl` exports) integrates directly with embedding pipelines and vector stores [agent-skill/Scrapling-Skill/references/building-rag-systems.md:86-98]().

```mermaid
graph TD
    sub5 ["Natural Language Space"]
    sub5 -->| "Specify Target Documentation URL" | node1
    
    sub6 ["Code Entity Space"]
    node1["SiteToMarkdownSpider"] -->| "Crawls & Converts" | node2["docs.jsonl / .md Files"]
    node2 -->| "Parses Lines" | node3["json.loads()"]
    node3 -->| "Chunks Text" | node4["split_into_chunks()"]
    node4 -->| "Embeds & Stores" | node5["Vector Database Index"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 3: End-to-end RAG ingestion pipeline using `SiteToMarkdownSpider` exports [agent-skill/Scrapling-Skill/references/building-rag-systems.md:86-98]().*

### Ingestion Script Example
```python
import json

with open("docs.jsonl") as f:
    for line in f:
        page = json.loads(line)
        # Custom chunking function
        for chunk in split_into_chunks(page["markdown"]):
            vector_store.add(
                text=chunk, 
                metadata={"url": page["url"], "title": page["title"]}
            )
```

By applying `css_selector` rules directly within the spider configuration (e.g., targeting `<article>` or `.documentation-body`), unnecessary site headers, footers, and navigation sidebars are purged prior to chunking, optimizing retrieval relevance and reducing embedding costs [agent-skill/Scrapling-Skill/references/building-rag-systems.md:99-101]().

**Sources:** `agent-skill/Scrapling-Skill/references/building-rag-systems.md:86-101`

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-skill/Scrapling-Skill/references/fetching/static.md](agent-skill/Scrapling-Skill/references/fetching/static.md)
- [agent-skill/Scrapling-Skill/references/fetching/stealthy.md](agent-skill/Scrapling-Skill/references/fetching/stealthy.md)
- [docs/benchmarks.md](docs/benchmarks.md)
- [docs/cli/extract-commands.md](docs/cli/extract-commands.md)
- [docs/cli/interactive-shell.md](docs/cli/interactive-shell.md)
- [docs/cli/overview.md](docs/cli/overview.md)
- [docs/fetching/choosing.md](docs/fetching/choosing.md)
- [docs/fetching/static.md](docs/fetching/static.md)
- [docs/fetching/stealthy.md](docs/fetching/stealthy.md)
- [docs/overview.md](docs/overview.md)

</details>



This page introduces Scrapling's advanced capabilities that distinguish it from traditional web scraping libraries. These features address common production scraping challenges: website structure changes, anti-bot detection, performance optimization, and dynamic content loading.

The advanced features covered here are:
- **Adaptive Parsing** - Automatic element relocation when website structure changes.
- **Stealth and Anti-Detection** - Browser fingerprinting, humanization, and anti-bot bypass.
- **Proxy Management** - Rotation strategies and error detection.
- **Resource Management** - Browser tab pools and resource blocking.
- **Wait Strategies** - Fine-grained control over page loading and dynamic content.

For detailed implementation of the parsing engine that underlies these features, see [HTML Parsing and Selectors](#2.2). For configuration details, see [Browser Configuration](#4.6).

Sources: [docs/fetching/choosing.md:1-95](), [docs/fetching/stealthy.md:1-89]()

## Advanced Feature Architecture

The following diagram shows how Scrapling's advanced features integrate across the fetching and parsing layers, associating system concepts with their code entities.

**Diagram: Advanced Feature Code Mapping**
```mermaid
graph TB
    subgraph "ParsingAndRelocationSpace"
        SELECTOR["Selector (scrapling/parser.py)"]
        STORAGE["SQLiteStorageSystem (scrapling/core/storage.py)"]
        MIXIN["SelectorsGeneration (scrapling/core/mixins.py)"]
        SELECTOR -->|uses| STORAGE
        SELECTOR -->|inherits| MIXIN
    end
    
    subgraph "StealthAndEvasionSpace"
        STEALTH_CONFIG["StealthConfig (scrapling/engines/_browsers/_validators.py)"]
        STEALTH_SESS["StealthySession (scrapling/engines/_browsers/_stealth.py)"]
        STEALTH_SESS -->|validatedBy| STEALTH_CONFIG
        FINGERPRINT["generate_headers (scrapling/engines/toolbelt/fingerprints.py)"]
        STEALTH_SESS -.->|utilizes| FINGERPRINT
    end
    
    subgraph "ResourceAndTrafficSpace"
        POOL["PagePool (scrapling/engines/_browsers/_page.py)"]
        ROTATOR["ProxyRotator (scrapling/engines/toolbelt/proxy_rotation.py)"]
        INTERCEPT["create_intercept_handler (scrapling/engines/toolbelt/navigation.py)"]
        STEALTH_SESS -->|manages| POOL
        STEALTH_SESS -->|rotatesVia| ROTATOR
        STEALTH_SESS -->|filtersVia| INTERCEPT
    end
```
Sources: [scrapling/parser.py:77-107](), [scrapling/core/storage.py:74-77]()

## Adaptive Parsing and Element Relocation

The adaptive parsing system enables scrapers to survive website redesigns by automatically relocating elements based on stored structural properties. When a CSS or XPath selector fails, Scrapling can search the new page structure using similarity algorithms like `SequenceMatcher` [scrapling/parser.py:4]().

The feature is initialized in the `Selector` class [scrapling/parser.py:77-107]() and relies on `SQLiteStorageSystem` [scrapling/core/storage.py:74-77]() to persist element metadata via the `save` [scrapling/core/storage.py:109-126]() and `retrieve` [scrapling/core/storage.py:128-144]() methods. Element properties are converted to dictionary format for storage using `_StorageTools.element_to_dict` [scrapling/core/storage.py:117]().

For details, see [Adaptive Parsing and Element Relocation](#4.1).

Sources: [scrapling/parser.py:102-106](), [scrapling/core/storage.py:97-107]()

## Stealth and Anti-Detection

Scrapling implements multiple layers of stealth. While standard fetchers provide TLS impersonation, browser-based fetchers utilize `StealthConfig` to patch CDP leaks, randomize fingerprints, and handle canvas/WebGL noise.

| Feature | Code Entity | Implementation Detail |
|---------|-------------|-----------------------|
| Fingerprinting | `generate_headers` | Generates OS-matched headers via `browserforge` [scrapling/engines/toolbelt/fingerprints.py:66-90]() |
| CDP Patching | `StealthySession` | Uses automation patching to mitigate detection [scrapling/engines/toolbelt/fingerprints.py:87-90]() |
| Noise Injection | `StealthConfig` | Controls `hide_canvas` and `block_webrtc` options |
| CF Solving | `_cloudflare_solver` | Automatic challenge resolution for protection mechanisms |

For details, see [Stealth and Anti-Detection](#4.2).

Sources: [scrapling/engines/toolbelt/fingerprints.py:66-90]()

## Proxy Management and Rotation

Proxy management is centralized in the `ProxyRotator` class [scrapling/engines/toolbelt/proxy_rotation.py:1](). It supports cyclic and custom rotation strategies and integrates directly with sessions. The engine uses `is_proxy_error` [scrapling/engines/toolbelt/__init__.py:1]() to detect failures and trigger rotations during fetch calls.

**Diagram: Proxy Rotation Flow**
```mermaid
sequenceDiagram
    participant S as "StealthySession"
    participant R as "ProxyRotator"
    participant P as "PlaywrightContext"
    
    S->>R: "get_proxy()"
    R-->>S: "server_config"
    S->>P: "launch_persistent_context"
    Note over S,P: "Request Execution via Proxy"
    P-->>S: "ProxyError"
    S->>R: "is_proxy_error(exception)"
```
Sources: [scrapling/engines/toolbelt/__init__.py:1-3](), [scrapling/engines/toolbelt/navigation.py:97-130]()

For details, see [Proxy Management and Rotation](#4.3).

## Resource Management and Performance

Performance is optimized through page pooling, managed by `PagePool`, which handles concurrent tabs up to specified limits. 

- **Resource Blocking**: `disable_resources` drops requests for unnecessary assets like fonts, images, media, and stylesheets via `create_intercept_handler` [scrapling/engines/toolbelt/navigation.py:43-67]().
- **Domain Blocking**: `blocked_domains` prevents connections to specific hosts using O(1) lookups in `_is_domain_blocked` [scrapling/engines/toolbelt/navigation.py:22-40]().

For details, see [Resource Management and Performance](#4.4).

Sources: [scrapling/engines/toolbelt/navigation.py:22-67]()

## Wait Strategies and Page Loading

Scrapling provides granular control over page lifecycle events. These are validated and executed within session navigation logic to ensure elements or network conditions are fully settled.

| Strategy | Parameter | Logic |
|----------|-----------|-------|
| DOM Ready | `load_dom` | Wait for JavaScript to fully load and execute |
| Network Idle | `network_idle` | Wait for no network connections for a sustained period |
| Selector Wait | `wait_selector` | Wait for a specific CSS selector state |
| Selector State | `wait_selector_state` | Default state configuration |
| Page Action | `page_action` | Custom automation function executed after navigation |

For details, see [Wait Strategies and Page Loading](#4.5).

Sources: [scrapling/parser.py:77-107]()

## Browser Configuration

Configuration classes such as `PlaywrightConfig` and `StealthConfig` serve as the source of truth for all browser settings, ensuring strict validation for features like headless execution, custom arguments, and remote CDP connections.

For details, see [Browser Configuration](#4.6).

Sources: [scrapling/engines/toolbelt/navigation.py:97-130]()

---

# Page: Adaptive Parsing and Element Relocation

# Adaptive Parsing and Element Relocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/core/_types.py](scrapling/core/_types.py)
- [scrapling/core/custom_types.py](scrapling/core/custom_types.py)
- [scrapling/core/storage.py](scrapling/core/storage.py)
- [scrapling/core/translator.py](scrapling/core/translator.py)
- [scrapling/engines/toolbelt/custom.py](scrapling/engines/toolbelt/custom.py)
- [scrapling/parser.py](scrapling/parser.py)
- [tests/core/__init__.py](tests/core/__init__.py)
- [tests/core/test_shell_core.py](tests/core/test_shell_core.py)
- [tests/core/test_storage_core.py](tests/core/test_storage_core.py)
- [tests/parser/test_adaptive.py](tests/parser/test_adaptive.py)
- [tests/parser/test_ancestor_navigation.py](tests/parser/test_ancestor_navigation.py)
- [tests/parser/test_find_similar_advanced.py](tests/parser/test_find_similar_advanced.py)
- [tests/parser/test_selectors_filter.py](tests/parser/test_selectors_filter.py)

</details>



## Purpose and Scope

This document defines the technical implementation of Scrapling's adaptive parsing system. This feature enables scrapers to survive website structural changes by intelligently tracking and relocating elements without manual code updates. It documents the dual-phase lifecycle (Save and Match), the underlying storage architecture, the similarity scoring algorithm, and the integration within the `Selector` class.

Sources: [scrapling/parser.py:77-176](), [scrapling/core/storage.py:14-145]()

## Overview

Adaptive parsing (internally referred to as "automatch") solves the fragility of CSS and XPath selectors. When a website's DOM structure changes, traditional selectors fail. Scrapling addresses this by persisting a "fingerprint" of the target element. If a subsequent search returns no results, the engine retrieves the fingerprint and scans the new DOM to find the element with the highest similarity score.

### High-Level Data Flow

The system transitions from standard selection to adaptive relocation when `adaptive=True` is set and a selector yields no results.

**System Architecture: From Selector to Storage**

```mermaid
graph TD
    subgraph "Phase 1: Save (Initial Run)"
        A["Selector.css/xpath(auto_save=True)"] --> B["Selector._save_element()"]
        B --> C["_StorageTools.element_to_dict()"]
        C --> D["StorageSystemMixin.save()"]
        D --> E[("SQLiteStorageSystem (DB)")]
    end

    subgraph "Phase 2: Relocate (Website Changed)"
        F["Selector.css/xpath(adaptive=True)"] --> G{"Results Found?"}
        G -- "No" --> H["Selector._retrieve_element()"]
        H --> E
        E -- "Stored Dict" --> I["Selector._relocate()"]
        I --> J["Selector.__calculate_similarity_score()"]
        J --> K["Return Best Match"]
    end
```
Sources: [scrapling/parser.py:609-664](), [scrapling/parser.py:936-975](), [scrapling/core/storage.py:109-127]()

---

## The Storage System

Scrapling uses a persistent storage layer to separate adaptive data by domain and identifier.

### Storage Architecture and Implementation

The storage system is governed by the `StorageSystemMixin` abstract class [scrapling/core/storage.py:14-15](). The default implementation is `SQLiteStorageSystem`, which is optimized for concurrency using Write-Ahead Logging (WAL) [scrapling/core/storage.py:74-94]().

| Component | Entity in Code | Role |
| :--- | :--- | :--- |
| **Abstract Interface** | `StorageSystemMixin` | Defines `save` and `retrieve` contracts [scrapling/core/storage.py:41-59](). |
| **Default Backend** | `SQLiteStorageSystem` | Thread-safe SQLite implementation using `RLock` [scrapling/core/storage.py:87-90](). |
| **Serialization** | `orjson` | High-performance JSON serialization for element metadata [scrapling/core/custom_types.py:5](), [scrapling/core/storage.py:7](). |
| **Data Extraction** | `_StorageTools` | Converts `HtmlElement` to a serializable dictionary [scrapling/core/storage.py:10]() |

Sources: [scrapling/core/storage.py:14-145](), [scrapling/core/custom_types.py:5]()

### Element Fingerprinting

When an element is saved, `_StorageTools.element_to_dict` extracts a comprehensive set of features to ensure accurate relocation later [scrapling/core/storage.py:117]().

**Stored Features include:**
- **Tag Name**: The element's own tag accessed via `Selector.__tag` [scrapling/parser.py:143]().
- **Attributes**: A dictionary of all element attributes stored as `AttributesHandler` [scrapling/parser.py:142]().
- **Text Content**: Direct text nodes handled by `TextHandler` [scrapling/parser.py:141]().
- **Contextual Data**: Parent tag, parent attributes, and sibling tag sequences extracted via `_StorageTools` [scrapling/core/storage.py:10-11]().

Sources: [scrapling/core/storage.py:14-145](), [scrapling/parser.py:131-144](), [scrapling/core/custom_types.py:29-30]()

---

## Adaptive Matching Logic

The core of the relocation feature lies in the similarity algorithm implemented within the `Selector` class.

### Similarity Algorithm (`__calculate_similarity_score`)

The method `__calculate_similarity_score` compares a stored element dictionary against a candidate `HtmlElement` from the current page [scrapling/parser.py:861-862](). It returns an integer from 0 to 100 representing the similarity percentage.

1. **Tag Filter**: If the tags do not match, the score is 0 [scrapling/parser.py:869-871]().
2. **Fuzzy Matching**: Uses `difflib.SequenceMatcher` to compare text content and attribute strings [scrapling/parser.py:4](), [scrapling/parser.py:885-895]().
3. **Contextual Scoring**: Evaluates the similarity of the candidate's parent and siblings against the stored metadata [scrapling/parser.py:904-928]().
4. **Weighted Mean**: The final score is the mean of all individual feature ratios multiplied by 100 [scrapling/parser.py:931-934]().

Sources: [scrapling/parser.py:4](), [scrapling/parser.py:861-934]()

### Relocation Flow (`_relocate`)

The `_relocate` method performs a full scan of the DOM tree using the `_find_all_elements` XPath selector [scrapling/parser.py:70](), [scrapling/parser.py:492-493]().

**Sequence: Element Relocation Process**

```mermaid
sequenceDiagram
    participant S as "Selector (parser.py)"
    participant DB as "SQLiteStorageSystem (storage.py)"
    participant SM as "SequenceMatcher (difflib)"

    S->>DB: retrieve(identifier)
    DB-->>S: element_dict (JSON from SQLite)
    loop Every Element in DOM (via _find_all_elements)
        S->>S: __calculate_similarity_score()
        S->>SM: ratio() comparisons
        SM-->>S: float (0.0 - 1.0)
    end
    S->>S: Group candidates by score
    S-->>S: Filter by percentage threshold
```
Sources: [scrapling/parser.py:492-535](), [scrapling/parser.py:861-934](), [scrapling/core/storage.py:129-145]()

---

## Configuration and Usage

### Enabling Adaptive Mode
Adaptive parsing is enabled at the `Selector` or `Fetcher` level.

- **Selector Level**: Pass `adaptive=True` and a `url` (used for domain isolation) to the constructor [scrapling/parser.py:93-107]().
- **Fetcher Level**: Set global configuration via fetcher initialization parameters or attributes.

### Parameters for Selection Methods
Methods like `css()` and `xpath()` in the `Selector` class (via `SelectorsGeneration` mixin) accept several adaptive-specific arguments [scrapling/parser.py:609-614]():

- `identifier`: A unique key for the element in the database. If not provided, the selector string itself is used [scrapling/parser.py:610]().
- `auto_save`: If `True`, Scrapling automatically saves the element properties if the selector succeeds [scrapling/parser.py:612]().
- `adaptive`: Overrides the global adaptive setting for this specific call [scrapling/parser.py:611]().
- `percentage`: The minimum similarity score (0-100) required to accept a relocated element. Defaults to 0 (returns highest match) [scrapling/parser.py:613]().

### Handling URL Changes
If a website changes its domain or structure during a migration, the `adaptive_domain` argument can be used to link new URLs to existing stored data, preventing Scrapling from isolating the data under a new domain key [scrapling/engines/toolbelt/custom.py:64]().

Sources: [scrapling/parser.py:93-176](), [scrapling/parser.py:609-664](), [scrapling/engines/toolbelt/custom.py:64](), [tests/parser/test_adaptive.py:46-57]()

---

## Custom Storage Implementation

Developers can implement custom backends (e.g., Redis, MongoDB) by inheriting from the `StorageSystemMixin` abstract base class [scrapling/core/storage.py:14]().

**Requirements for Custom Backends:**
1. **Singleton Pattern**: Must be wrapped with `@lru_cache` to ensure a single connection instance where applicable [scrapling/core/storage.py:73]().
2. **Interface Compliance**: Must implement `save(element, identifier)` and `retrieve(identifier)` [scrapling/core/storage.py:42-59]().
3. **Data Integrity**: Should utilize `_StorageTools.element_to_dict` to ensure the relocation algorithm receives the expected format [scrapling/core/storage.py:10](), [scrapling/core/storage.py:117]().

**Custom Storage System Architecture**
```mermaid
graph TD
    A["YourCustomStorage"] --> B{"inherits from"}
    B --> C["StorageSystemMixin (storage.py)"]
    C --> D{"implements"}
    D --> E["save(element, identifier)"]
    D --> F["retrieve(identifier)"]
    E --> G["_StorageTools.element_to_dict(element)"]
    F --> H["returns Dict | None"]
    A --> I{"decorated with"}
    I --> J["@lru_cache"]
```
Sources: [scrapling/core/storage.py:14-70](), [scrapling/core/storage.py:117]()

---

# Page: Stealth and Anti-Detection

# Stealth and Anti-Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/core/_shell_signatures.py](scrapling/core/_shell_signatures.py)
- [scrapling/engines/_browsers/_base.py](scrapling/engines/_browsers/_base.py)
- [scrapling/engines/_browsers/_page.py](scrapling/engines/_browsers/_page.py)
- [scrapling/engines/_browsers/_stealth.py](scrapling/engines/_browsers/_stealth.py)
- [scrapling/engines/_browsers/_types.py](scrapling/engines/_browsers/_types.py)
- [scrapling/engines/_browsers/_validators.py](scrapling/engines/_browsers/_validators.py)
- [scrapling/engines/toolbelt/__init__.py](scrapling/engines/toolbelt/__init__.py)
- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/engines/toolbelt/fingerprints.py](scrapling/engines/toolbelt/fingerprints.py)
- [scrapling/engines/toolbelt/navigation.py](scrapling/engines/toolbelt/navigation.py)
- [scrapling/engines/toolbelt/proxy_rotation.py](scrapling/engines/toolbelt/proxy_rotation.py)
- [scrapling/fetchers/stealth_chrome.py](scrapling/fetchers/stealth_chrome.py)
- [tests/fetchers/test_cloudflare_polling.py](tests/fetchers/test_cloudflare_polling.py)
- [tests/fetchers/test_cloudflare_readiness.py](tests/fetchers/test_cloudflare_readiness.py)
- [tests/fetchers/test_proxy_rotation.py](tests/fetchers/test_proxy_rotation.py)

</details>



## Purpose and Scope

This document covers Scrapling's comprehensive stealth and anti-detection mechanisms implemented across all fetcher layers. These features help scrapers avoid detection by web application firewalls (WAFs), bypass anti-bot protections (such as Cloudflare Turnstile/Interstitial challenges), and present legitimate browser fingerprints. Stealth capabilities span from HTTP-level TLS impersonation and header generation to browser-level CDP leak patching, canvas noise injection, WebRTC blocking, and automated challenge resolution.

For adaptive element relocation features that help selectors survive website layout changes, see [4.1 Adaptive Parsing and Element Relocation](). For proxy rotation strategies that complement anti-detection flows, see [4.3 Proxy Management and Rotation]().

Sources: [scrapling/engines/_browsers/_stealth.py:23-75](), [scrapling/engines/_browsers/_validators.py:144-156]()

---

## Multi-Layer Stealth Architecture

Scrapling implements anti-detection mechanisms across distinct architectural layers, mapping natural language concepts directly to engine and toolbelt code entities:

```mermaid
graph TB
    subgraph "LayerSpace [Static HTTP Layer]"
        SF["Fetcher / AsyncFetcher"] -->|Uses| FG["generate_headers<br/>scrapling/engines/toolbelt/fingerprints.py"]
        SF -->|Impersonates| TLS["TLS Fingerprinting<br/>curl_cffi"]
    end

    subgraph "LayerSpace [Browser Automation Layer]"
        ST["StealthyFetcher / AsyncStealthyFetcher"] -->|Manages| SS["StealthySession<br/>scrapling/engines/_browsers/_stealth.py"]
        SS -->|Configured By| SC["StealthConfig<br/>scrapling/engines/_browsers/_validators.py"]
    end

    subgraph "LayerSpace [Toolbelt Mitigation Layer]"
        SC -->|Applies| IH["create_intercept_handler<br/>scrapling/engines/toolbelt/navigation.py"]
        SC -->|Patches| CD["CDP & Fingerprint Flags<br/>scrapling/engines/constants.py"]
    end
```

Sources: [scrapling/engines/toolbelt/fingerprints.py:66-90](), [scrapling/engines/_browsers/_stealth.py:23-39](), [scrapling/engines/_browsers/_validators.py:144-156](), [scrapling/engines/toolbelt/navigation.py:43-67]()

---

## HTTP-Level Stealth (Static Fetchers)

Static fetchers (`Fetcher` and `AsyncFetcher`) utilize `curl_cffi` to perform low-level TLS impersonation, avoiding Python `requests` or `httpx` signatures that are easily flagged by TLS fingerprinting tools (e.g., JA3/JA4 and HTTP/2 fingerprinting).

### Automatic Header Generation

Scrapling integrates with `browserforge` via `generate_headers` to build realistic, environment-consistent HTTP headers:

- **OS Mapping:** `get_os_name()` detects the host platform (Linux, macOS, Windows, Android, iOS) and maps it to `browserforge`-supported configurations [scrapling/engines/toolbelt/fingerprints.py:25-42]().
- **Browser Version Alignment:** `driven_browser_version()` inspects bundled automation drivers (e.g., `patchright`'s `browsers.json`) to extract the exact Chromium major version, injecting it into generated User-Agent strings to maintain version alignment between headers and runtime behavior [scrapling/engines/toolbelt/fingerprints.py:46-63]().
- **Device Targeting:** `generate_headers()` builds desktop or mobile device fingerprints based on operating system detection [scrapling/engines/toolbelt/fingerprints.py:66-90]().

Sources: [scrapling/engines/toolbelt/fingerprints.py:1-93]()

---

## Browser-Level Request Filtering and Resource Blocking

Browser sessions (`StealthySession`) implement route interception and network optimization to strip unnecessary fingerprinting surfaces and accelerate page loading.

### Request Interception Handler

The `create_intercept_handler()` and `create_async_intercept_handler()` functions generate Playwright route interception handlers that filter requests at the network layer [scrapling/engines/toolbelt/navigation.py:43-94]():
- **Resource Type Blocking:** When `disable_resources=True`, requests belonging to `EXTRA_RESOURCES` (such as fonts, images, media, beacons, and stylesheets) are aborted instantly (`route.abort()`) [scrapling/engines/toolbelt/navigation.py:53-56]().
- **Domain Blocking:** Using $O(1)$ frozenset suffix-chain lookups in `_is_domain_blocked()`, any request matching `blocked_domains` is aborted [scrapling/engines/toolbelt/navigation.py:22-40]().
- **Ad Domain Blocking:** When `block_ads=True` is set in `StealthConfig`, Scrapling automatically merges a built-in list of approximately 3,500 tracking and advertising domains (`AD_DOMAINS`) into the `blocked_domains` filter set [scrapling/engines/_browsers/_validators.py:135-142]().

Sources: [scrapling/engines/toolbelt/navigation.py:16-94](), [scrapling/engines/_browsers/_validators.py:135-142]()

---

## Enhanced Anti-Fingerprinting (`StealthySession`)

The `StealthySession` and `AsyncStealthySession` classes operate on top of `patchright`, patching known CDP automation leaks (such as `navigator.webdriver`) that standard Playwright exposes. Configuration parameters defined in `StealthConfig` govern these enhancements [scrapling/engines/_browsers/_validators.py:144-156]():

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `solve_cloudflare` | `bool` | `False` | Automatically detects and solves Cloudflare Turnstile/Interstitial challenges [scrapling/engines/_browsers/_stealth.py:61](). |
| `hide_canvas` | `bool` | `False` | Injects randomized algorithmic noise into HTML5 `canvas` read operations to defeat canvas fingerprinting [scrapling/engines/_browsers/_stealth.py:63](). |
| `block_webrtc` | `bool` | `False` | Forces WebRTC to strictly respect proxy configurations, preventing local IP address leaks via STUN requests [scrapling/engines/_browsers/_stealth.py:64](). |
| `allow_webgl` | `bool` | `True` | Controls WebGL and WebGL 2.0 support. Disabling it completely removes WebGL, though keeping it enabled is recommended to avoid WAF anomalies [scrapling/engines/_browsers/_stealth.py:65](). |
| `real_chrome` | `bool` | `False` | Launches a local installation of Google Chrome rather than bundled Chromium [scrapling/engines/_browsers/_stealth.py:62](). |
| `dns_over_https` | `bool` | `False` | Routes DNS queries through Cloudflare's secure DNS-over-HTTPS resolver to prevent DNS leakage when utilizing proxies [scrapling/engines/_browsers/_validators.py:96](). |

Sources: [scrapling/engines/_browsers/_stealth.py:23-76](), [scrapling/engines/_browsers/_validators.py:144-156]()

---

## Cloudflare Challenge Solving (`_cloudflare_solver`)

When `solve_cloudflare=True` is enabled in `StealthyFetcher` or `AsyncStealthyFetcher`, Scrapling monitors page navigation for Cloudflare challenge patterns (`__CF_PATTERN__`) and executes an automated solving workflow [scrapling/engines/_browsers/_stealth.py:19-20]().

```mermaid
graph TD
    CFStart["Navigation Initiated"] --> CFCurr{"Match __CF_PATTERN__?"}
    CFCurr -- "Yes" --> CFSolve["Execute _cloudflare_solver()"]
    CFSolve --> CFFind["Locate Challenge Frame / Turnstile Element"]
    CFFind --> CFClick["Calculate Coordinates & Click Widget"]
    CFClick --> CFCheck{"Challenge Solved?"}
    CFCheck -- "No (Attempts < 3)" --> CFFind
    CFCheck -- "Yes / Timeout" --> CFReturn["Return Parsed Response"]
    CFCurr -- "No" --> CFReturn
```

- **Pattern Matching:** Network requests are continuously evaluated against `__CF_PATTERN__` (`^https?://challenges\.cloudflare\.com/cdn-cgi/challenge-platform/.*`) [scrapling/engines/_browsers/_stealth.py:19]().
- **Retry Bounds:** The solver attempts resolution up to `__CF_MAX_SOLVE_ATTEMPTS__` (3 attempts) before returning control [scrapling/engines/_browsers/_stealth.py:20]().
- **Timeout Safeguard:** Enabling `solve_cloudflare` automatically extends session and operation timeouts to a minimum of 60,000 ms (`60 seconds`) to accommodate challenge processing delays [scrapling/engines/_browsers/_validators.py:153-156]().

Sources: [scrapling/engines/_browsers/_stealth.py:19-21](), [scrapling/engines/_browsers/_validators.py:153-156]()

---

# Page: Proxy Management and Rotation

# Proxy Management and Rotation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/proxy-rotation.md](docs/api-reference/proxy-rotation.md)
- [docs/api-reference/response.md](docs/api-reference/response.md)
- [docs/api-reference/spiders.md](docs/api-reference/spiders.md)
- [scrapling/engines/toolbelt/__init__.py](scrapling/engines/toolbelt/__init__.py)
- [scrapling/engines/toolbelt/fingerprints.py](scrapling/engines/toolbelt/fingerprints.py)
- [scrapling/engines/toolbelt/navigation.py](scrapling/engines/toolbelt/navigation.py)
- [scrapling/engines/toolbelt/proxy_rotation.py](scrapling/engines/toolbelt/proxy_rotation.py)
- [tests/fetchers/test_proxy_rotation.py](tests/fetchers/test_proxy_rotation.py)

</details>



This page documents Scrapling's proxy management system, including proxy configuration formats, the `ProxyRotator` class (`scrapling/engines/toolbelt/proxy_rotation.py:39-105`) for automatic rotation, per-fetcher proxy handling strategies, and error recovery mechanisms. The system supports both static proxies and dynamic rotation across all fetcher types, with special handling for browser contexts to maintain isolation.

## Proxy Configuration Formats

Scrapling accepts proxies in standardized formats, validated through the `construct_proxy_dict` function (`scrapling/engines/toolbelt/navigation.py:97-130`).

**String Format:**
```python
proxy = "http://username:password@localhost:8030"
proxy = "socks5://user:pass@proxy.example.com:1080"
```

**Dictionary Format (Playwright-compatible):**
```python
proxy = {
    "server": "http://proxy.example.com:8030",
    "username": "user",
    "password": "pass"
}
```

The system uses `ProxyType` as a union of these formats for type safety (`scrapling/core/_types.py`).

### Validation and Construction

The following diagram illustrates the data flow for proxy validation within `construct_proxy_dict` (`scrapling/engines/toolbelt/navigation.py:97-130`):

Title: Proxy Validation and Construction Flow
```mermaid
graph TB
    Input["Input: proxy_string<br/>(str | Dict | Tuple)"]
    
    StringPath["isinstance(proxy_string, str)"]
    DictPath["isinstance(proxy_string, dict)"]
    
    ParseURL["urlparse(proxy_string)<br/>scrapling/engines/toolbelt/navigation.py:105"]
    ValidateScheme["Validate scheme<br/>scrapling/engines/toolbelt/navigation.py:106"]
    ExtractComponents["Extract components:<br/>scheme, hostname, port,<br/>username, password<br/>scrapling/engines/toolbelt/navigation.py:110-116"]
    
    ConvertDict["convert(proxy_string, ProxyDict)<br/>scrapling/engines/toolbelt/navigation.py:124"]
    
    Return["Return validated<br/>Playwright-style dict<br/>scrapling/engines/toolbelt/navigation.py:117,126"]
    
    Error1["ValueError:<br/>Invalid proxy string<br/>scrapling/engines/toolbelt/navigation.py:107,120"]
    Error2["TypeError:<br/>Invalid proxy dictionary<br/>scrapling/engines/toolbelt/navigation.py:128"]
    Error3["TypeError:<br/>Invalid proxy type<br/>scrapling/engines/toolbelt/navigation.py:130"]
    
    Input --> StringPath
    Input --> DictPath
    
    StringPath --> ParseURL
    ParseURL --> ValidateScheme
    ValidateScheme -->|"Invalid"| Error1
    ValidateScheme -->|"Valid"| ExtractComponents
    
    DictPath --> ConvertDict
    ConvertDict -->|"ValidationError"| Error2
    ConvertDict -->|"Success"| Return
    
    Input -->|"Other type"| Error3
    
    ExtractComponents --> Return
```

Sources: `scrapling/engines/toolbelt/navigation.py:16-130`

## ProxyRotator System

The `ProxyRotator` class (`scrapling/engines/toolbelt/proxy_rotation.py:39-105`) provides a thread-safe mechanism for cycling through a list of proxies using pluggable strategies.

### Initialization and Validation
When initializing `ProxyRotator`, the class validates that at least one proxy is provided (`scrapling/engines/toolbelt/proxy_rotation.py:64-65`) and that the rotation strategy is a callable (`scrapling/engines/toolbelt/proxy_rotation.py:67-68`). It maps proxies to unique keys (server + username) via `_get_proxy_key` for efficient internal tracking (`scrapling/engines/toolbelt/proxy_rotation.py:18-24`, `scrapling/engines/toolbelt/proxy_rotation.py:75-81`).

### Rotation Strategies
The system supports custom strategies via the `RotationStrategy` type (`scrapling/engines/toolbelt/proxy_rotation.py:6-6`).

| Strategy | Function Name | Description |
| :--- | :--- | :--- |
| **Cyclic (Default)** | `cyclic_rotation` (`scrapling/engines/toolbelt/proxy_rotation.py:33-36`) | Sequentially iterates through the list, wrapping back to the start using modulo logic. |
| **Custom** | User-defined | Any callable taking `(List[ProxyType], int)` and returning a `(ProxyType, int)` tuple (`scrapling/engines/toolbelt/proxy_rotation.py:6-6`). |

### Thread Safety
The `ProxyRotator` uses a `threading.Lock` (`scrapling/engines/toolbelt/proxy_rotation.py:71-71`) to ensure that `get_proxy()` calls (`scrapling/engines/toolbelt/proxy_rotation.py:88-92`) are atomic, preventing race conditions when multiple threads request the next proxy simultaneously.

Sources: `scrapling/engines/toolbelt/proxy_rotation.py:1-105`

## Static HTTP Fetcher Proxy Handling

Static fetchers (`Fetcher`, `AsyncFetcher`) utilize internal configuration logic to manage proxy state.

### Proxy Selection Logic
During a request, the engine determines which proxy to use based on availability. If a `ProxyRotator` is present, it calls `get_proxy()` to retrieve the next available address (`scrapling/engines/toolbelt/proxy_rotation.py:88-92`).

Title: Static Fetcher Proxy Selection Flow
```mermaid
graph TD
    Start["Request Execution"]
    
    CheckRotator{"Is _proxy_rotator<br/>configured?"}
    CheckOverride{"Request-level<br/>proxy override?"}
    
    GetRotated["proxy = _proxy_rotator.get_proxy()<br/>scrapling/engines/toolbelt/proxy_rotation.py:88"]
    UseOverride["proxy = override_value"]
    UseDefault["proxy = _default_proxy"]
    
    Execute["Execute Request via CurlSession"]
    
    Start --> CheckOverride
    CheckOverride -->|"Yes"| UseOverride
    CheckOverride -->|"No"| CheckRotator
    
    CheckRotator -->|"Yes"| GetRotated
    CheckRotator -->|"No"| UseDefault
    
    UseOverride --> Execute
    GetRotated --> Execute
    UseDefault --> Execute
```

Sources: `scrapling/engines/toolbelt/proxy_rotation.py:88-92`, `tests/fetchers/test_proxy_rotation.py:100-113`

## Browser Fetcher Proxy Handling

Browser fetchers (`StealthyFetcher`, `AsyncStealthyFetcher`) implement specialized handling because Playwright proxy settings are typically bound to the `BrowserContext` at creation time.

### Proxy Rotation in Browsers
For browser sessions using `ProxyRotator`, Scrapling creates a fresh `BrowserContext` for each request when necessary to ensure the new proxy is applied, ensuring that IP rotation is effective across requests.

### Domain Blocking
Proxies are often used alongside domain blocking. The `create_intercept_handler` and `create_async_intercept_handler` functions (`scrapling/engines/toolbelt/navigation.py:43-94`) allow the browser to abort requests to specific domains (like trackers or ads) even when routed through a proxy, saving bandwidth. These handlers use `_is_domain_blocked` for efficient $O(1)$ lookups using `frozenset` (`scrapling/engines/toolbelt/navigation.py:22-40`).

Sources: `scrapling/engines/toolbelt/navigation.py:22-94`

## Proxy Error Detection and Recovery

Scrapling includes specialized logic to detect proxy-specific failures versus general network errors.

### Error Identification
The `is_proxy_error` function checks exception messages against a set of known proxy error indicators (`scrapling/engines/toolbelt/proxy_rotation.py:27-30`).

**Proxy Error Indicators:**
The `_PROXY_ERROR_INDICATORS` set includes (`scrapling/engines/toolbelt/proxy_rotation.py:7-15`):
*   `net::err_proxy`
*   `net::err_tunnel`
*   `connection refused`
*   `connection reset`
*   `connection timed out`
*   `failed to connect`
*   `could not resolve proxy`

### Error Flow in Code
The following diagram maps the error detection logic to code entities:

Title: Proxy Error Detection and Recovery Flow
```mermaid
graph LR
    Error["Exception Instance"]
    Check["is_proxy_error(error)<br/>scrapling/engines/toolbelt/proxy_rotation.py:27"]
    Indicators["_PROXY_ERROR_INDICATORS<br/>scrapling/engines/toolbelt/proxy_rotation.py:7"]
    
    Error --> Check
    Indicators --> Check
    Check -->|"True"| Handle["Trigger Retry/Rotation"]
    Check -->|"False"| Raise["Raise General Error"]
```

Sources: `scrapling/engines/toolbelt/proxy_rotation.py:7-30`

## Summary of Precedence
When multiple proxy configurations exist, the following priority is observed:
1.  **Request-level override:** The `proxy` argument passed directly to a fetch call.
2.  **ProxyRotator:** If a rotator is configured on the session, it provides the proxy for each request (`scrapling/engines/toolbelt/proxy_rotation.py:88-92`).
3.  **Session-level default:** The static `proxy` defined at session initialization.

Sources: `scrapling/engines/toolbelt/proxy_rotation.py:88-92`, `tests/fetchers/test_proxy_rotation.py:100-133`

---

# Page: Resource Management and Performance

# Resource Management and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-skill/Scrapling-Skill/references/fetching/static.md](agent-skill/Scrapling-Skill/references/fetching/static.md)
- [agent-skill/Scrapling-Skill/references/fetching/stealthy.md](agent-skill/Scrapling-Skill/references/fetching/stealthy.md)
- [benchmarks.py](benchmarks.py)
- [docs/benchmarks.md](docs/benchmarks.md)
- [docs/cli/extract-commands.md](docs/cli/extract-commands.md)
- [docs/cli/interactive-shell.md](docs/cli/interactive-shell.md)
- [docs/cli/overview.md](docs/cli/overview.md)
- [docs/fetching/choosing.md](docs/fetching/choosing.md)
- [docs/fetching/static.md](docs/fetching/static.md)
- [docs/fetching/stealthy.md](docs/fetching/stealthy.md)
- [docs/overview.md](docs/overview.md)
- [scrapling/core/_shell_signatures.py](scrapling/core/_shell_signatures.py)
- [scrapling/core/mixins.py](scrapling/core/mixins.py)
- [scrapling/engines/_browsers/_base.py](scrapling/engines/_browsers/_base.py)
- [scrapling/engines/_browsers/_page.py](scrapling/engines/_browsers/_page.py)
- [scrapling/engines/_browsers/_stealth.py](scrapling/engines/_browsers/_stealth.py)
- [scrapling/engines/_browsers/_types.py](scrapling/engines/_browsers/_types.py)
- [scrapling/engines/_browsers/_validators.py](scrapling/engines/_browsers/_validators.py)
- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/fetchers/stealth_chrome.py](scrapling/fetchers/stealth_chrome.py)
- [tests/parser/test_general.py](tests/parser/test_general.py)
- [tests/parser/test_parser_advanced.py](tests/parser/test_parser_advanced.py)
- [tests/parser/test_selector_generation.py](tests/parser/test_selector_generation.py)

</details>



This document covers Scrapling's resource management and performance optimization features. It explains how the library efficiently manages browser instances, HTTP connections, memory usage, and network resources to maximize scraping performance while minimizing resource consumption.

## Overview

Scrapling provides several mechanisms to optimize resource usage and performance:

- **Browser Tab Pooling**: Reuse browser tabs across multiple requests via `PagePool` instead of creating new browser instances [scrapling/engines/_browsers/_base.py:54-57]().
- **Resource Blocking**: Selectively block unnecessary resources (images, fonts, stylesheets) using `disable_resources` to reduce bandwidth and improve speed [scrapling/engines/_browsers/_validators.py:64-64]().
- **Domain Blocking**: Prevent requests to specific domains via `blocked_domains` [scrapling/engines/_browsers/_validators.py:89-89]().
- **Ad Blocking**: Built-in support to block common advertising domains [scrapling/engines/_browsers/_validators.py:135-141]().
- **Session Reuse**: Maintain persistent browser contexts to avoid the overhead of repeatedly launching browser processes [scrapling/engines/_browsers/_base.py:83-110]().
- **Automatic Retry Logic**: Handle transient failures with configurable retry mechanisms [scrapling/engines/_browsers/_validators.py:90-92]().

Sources: [scrapling/engines/_browsers/_base.py:54-110](), [scrapling/engines/_browsers/_validators.py:64-141]()

## Browser Tab Pooling

### PagePool Architecture

Scrapling implements a tab pooling system for browser-based fetchers (`StealthyFetcher`) to reuse browser tabs across multiple requests. This significantly reduces the overhead of browser instantiation and context setup.

Title: Tab Management Logic Flow
```mermaid
graph TB
    subgraph "Code Entity Space: scrapling.engines._browsers"
        SESSION["SyncSession / AsyncSession"]
        CONFIG["PlaywrightConfig / StealthConfig"]
        POOL["PagePool"]
        PINFO["PageInfo"]
    end
    
    subgraph "Natural Language Space: Tab Management"
        MAX["max_pages (Limit)"]
        STATES["Tab States"]
        BUSY["Busy (In Use)"]
        READY["Ready (Available)"]
        ERR["Error (Cleanup)"]
    end

    SESSION -- "uses" --> CONFIG
    SESSION -- "contains" --> POOL
    CONFIG -- "defines" --> MAX
    POOL -- "manages" --> PINFO
    PINFO -- "tracks" --> STATES
    STATES -- "includes" --> BUSY
    STATES -- "includes" --> READY
    STATES -- "includes" --> ERR
```

Sources: [scrapling/engines/_browsers/_base.py:48-61](), [scrapling/engines/_browsers/_validators.py:59-69]()

### PagePool Implementation Details

The `PagePool` class manages a collection of browser tabs with state tracking:

- **`PageInfo`**: A generic dataclass containing the Playwright `Page` object (Sync or Async), its current state, and tracking metadata [scrapling/engines/_browsers/_base.py:20-20]().
- **`PagePool`**: Pool manager used to track total pages against the `max_pages` limit [scrapling/engines/_browsers/_base.py:54-57]().
- **State Management**: Pages are marked as busy when acquired for a fetch and can be marked as error if navigation fails. If a page encounters an unrecoverable error, it is closed and evicted from the pool [scrapling/engines/_browsers/_base.py:85-90]().
- **Tab Reuse**: When a new request arrives, the session attempts to retrieve a "ready" page from the pool. If available, its timeout, headers, and route handlers are reset for the new request [scrapling/engines/_browsers/_base.py:130-152](). If no ready page is available and `max_pages` is not reached, a new page is added [scrapling/engines/_browsers/_base.py:139-143]().

Sources: [scrapling/engines/_browsers/_base.py:20-21](), [scrapling/engines/_browsers/_base.py:54-57](), [scrapling/engines/_browsers/_base.py:85-90](), [scrapling/engines/_browsers/_base.py:130-152]()

### Concurrency and Pool Limits

The `max_pages` parameter (constrained between 1 and 50) controls the concurrency limit of a browser session [scrapling/engines/_browsers/_validators.py:54-62]().

- **Synchronous Handling**: In `SyncSession`, new pages are created on-demand up to the limit via `_get_page`. Since synchronous code blocks during execution, the pool manages sequential reuse [scrapling/engines/_browsers/_base.py:130-152]().
- **Asynchronous Handling**: In `AsyncSession`, the pool manages concurrent async tasks awaiting available page slots.
- **Statistics**: Users can query pool statistics via `get_pool_stats()`, which returns a dictionary containing `total_pages`, `busy_pages`, and `max_pages` [scrapling/engines/_browsers/_base.py:154-160]().

Sources: [scrapling/engines/_browsers/_base.py:130-160](), [scrapling/engines/_browsers/_validators.py:54-62]()

## Resource and Domain Blocking

### Implementation via Interception

Scrapling uses Playwright's routing mechanisms (`page.route`) to intercept and drop requests for specific resource types or blacklisted domains [scrapling/engines/_browsers/_base.py:150-152]().

Title: Request Interception Workflow
```mermaid
graph TD
    subgraph "Code Entity Space: scrapling.engines.toolbelt.navigation"
        HANDLER["create_intercept_handler"]
    end

    subgraph "Code Entity Space: scrapling.engines._browsers._base"
        GETPAGE["_get_page"]
        ROUTE["page.route"]
    end

    subgraph "Code Entity Space: scrapling.engines.constants"
        ER["EXTRA_RESOURCES"]
    end

    GETPAGE -- "calls" --> HANDLER
    HANDLER -- "uses" --> ER
    HANDLER -- "configures" --> ROUTE
    
    subgraph "Natural Language Space: Blocked Types"
        RT["font, image, media, beacon, object, stylesheet, etc."]
    end
    
    ER -- "contains" --> RT
```

Sources: [scrapling/engines/_browsers/_base.py:130-152](), [scrapling/engines/toolbelt/navigation.py:26-27](), [scrapling/engines/constants.py:2-45]()

### Performance Features

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **`disable_resources`** | Drops requests for non-essential types like `font`, `image`, and `stylesheet`. | `EXTRA_RESOURCES` constant used in request interception [scrapling/engines/_browsers/_base.py:150-152](), [scrapling/engines/constants.py:2-45]() |
| **`blocked_domains`** | A set of domain names to block. Subdomains are automatically matched. | Filtered in interception handler during `_get_page` [scrapling/engines/_browsers/_base.py:150-152]() |
| **`block_ads`** | Automatically populates `blocked_domains` with a large list of known ad servers. | `AD_DOMAINS` list imported and merged into `blocked_domains` [scrapling/engines/_browsers/_validators.py:135-141]() |
| **`network_idle`** | Wait for the page until there are no network connections for at least 500 ms. | `page.wait_for_load_state("networkidle")` [scrapling/engines/_browsers/_base.py:176-180]() |

Sources: [scrapling/engines/_browsers/_base.py:150-180](), [scrapling/engines/_browsers/_validators.py:135-141](), [scrapling/engines/constants.py:2-45]()

## Session Management and Persistence

### Persistent Contexts vs. Proxy Rotation

Scrapling manages browser lifecycles according to proxy configuration:

1. **Standard Mode**: Utilizes persistent contexts to store browser session data (cookies, local storage) in a user data directory (`user_data_dir`) [scrapling/engines/_browsers/_base.py:67-84]()
2. **Proxy Rotation Mode**: Launches a browser instance and creates isolated contexts for requests when `ProxyRotator` is active [scrapling/engines/_browsers/_validators.py:77-108]()
3. **CDP Mode**: Connects to an existing browser instance using `connect_over_cdp` [scrapling/engines/_browsers/_base.py:89-90]()

Sources: [scrapling/engines/_browsers/_base.py:67-90](), [scrapling/engines/_browsers/_validators.py:77-108]()

## Performance Benchmarks

Scrapling is optimized for high performance in parsing and network operations.

### Text Extraction Speed Test (5000 nested elements)

| # | Library | Time (ms) | vs Scrapling |
|---|:---:|:---:|:---:|
| 1 | **Scrapling** | 1.99 | 1.0x |
| 2 | Parsel/Scrapy | 2.06 | 1.035x |
| 3 | Raw Lxml | 2.56 | 1.286x |
| 4 | BS4 with Lxml | 1562.1 | ~785.0x |

Sources: [docs/overview.md:1-154](), [docs/fetching/choosing.md:1-33]()

## Summary of Performance Parameters

| Parameter | Type | Default | Impact |
| :--- | :--- | :--- | :--- |
| `max_pages` | `int` | 1 | Controls concurrent tabs in browser sessions [scrapling/engines/_browsers/_validators.py:62](). |
| `timeout` | `float` | 30000 | Milliseconds for browser operations [scrapling/engines/_browsers/_validators.py:79](). |
| `disable_resources` | `bool` | `False` | Disables non-essential assets for speed [scrapling/engines/_browsers/_validators.py:64](). |
| `load_dom` | `bool` | `True` | Whether to wait for full JS execution [scrapling/engines/_browsers/_validators.py:66](). |
| `retries` | `int` | 3 | Number of attempts for failed requests [scrapling/engines/_browsers/_validators.py:91](). |
| `block_ads` | `bool` | `False` | Blocks common ad domains [scrapling/engines/_browsers/_validators.py:90](). |

Sources: [scrapling/engines/_browsers/_validators.py:59-97]()

---

# Page: Wait Strategies and Page Loading

# Wait Strategies and Page Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/core/_shell_signatures.py](scrapling/core/_shell_signatures.py)
- [scrapling/engines/_browsers/_base.py](scrapling/engines/_browsers/_base.py)
- [scrapling/engines/_browsers/_page.py](scrapling/engines/_browsers/_page.py)
- [scrapling/engines/_browsers/_stealth.py](scrapling/engines/_browsers/_stealth.py)
- [scrapling/engines/_browsers/_types.py](scrapling/engines/_browsers/_types.py)
- [scrapling/engines/_browsers/_validators.py](scrapling/engines/_browsers/_validators.py)
- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/fetchers/stealth_chrome.py](scrapling/fetchers/stealth_chrome.py)
- [tests/ai/test_browser_actions.py](tests/ai/test_browser_actions.py)
- [tests/ai/test_browser_evaluate.py](tests/ai/test_browser_evaluate.py)
- [tests/ai/test_browser_press_key.py](tests/ai/test_browser_press_key.py)
- [tests/ai/test_browser_screenshot.py](tests/ai/test_browser_screenshot.py)
- [tests/ai/test_browser_wait.py](tests/ai/test_browser_wait.py)

</details>



This page documents the wait strategies and page loading mechanisms used by browser-based fetchers and session managers (`SyncSession`, `AsyncSession`, `StealthySession`) to control when page rendering is considered complete and ready for data extraction or automation.

## Purpose and Scope

Wait strategies determine when Scrapling should stop waiting for a page to load and return the `Response` object. This page covers the primary wait mechanisms (`load_dom`, `network_idle`, `wait_selector`, `page_action`, and `wait`), their execution order, timeout adjustments, request recording (`record_requests`), and implementation details within the browser validation and session classes.

Sources: [scrapling/engines/_browsers/_validators.py:59-97](), [scrapling/engines/_browsers/_base.py:48-182]()

---

## Wait Strategy Types

Scrapling provides five distinct wait strategies configurable via `PlaywrightConfig` and `StealthConfig`:

| Strategy Parameter | Purpose | Default State | Code Entity / Implementation |
|--------------------|---------|---------------|------------------------------|
| `load_dom` | Wait for DOM content loaded event | `True` | `PlaywrightConfig.load_dom` / `page.wait_for_load_state('domcontentloaded')` |
| `network_idle` | Wait for network idle (no network activity for 500ms) | `False` | `PlaywrightConfig.network_idle` / `SyncSession._wait_for_networkidle` |
| `wait_selector` | Wait for a specific CSS selector to reach a given state | `None` | `PlaywrightConfig.wait_selector` / `locator.wait_for()` |
| `page_action` | Execute custom user automation callable after navigation | `None` | `PlaywrightConfig.page_action` |
| `wait` | Explicit final delay in milliseconds after all other waits | `0` | `PlaywrightConfig.wait` |

Sources: [scrapling/engines/_browsers/_validators.py:59-97](), [scrapling/engines/_browsers/_base.py:175-181]()

### Load DOM Strategy

The `load_dom` parameter controls whether Scrapling waits for the `domcontentloaded` lifecycle event, ensuring the core HTML document has been fully parsed before executing downstream actions or extracting text.

```mermaid
graph TB
    subgraph "Execution Flow"
        Start["PageNavigation"] --> CheckDom{"PlaywrightConfig.load_dom"}
        CheckDom -->|True| WaitDom["page.wait_for_load_state('domcontentloaded')"]
        CheckDom -->|False| Continue["ProceedToNextWait"]
        WaitDom --> Continue
    end
```

Sources: [scrapling/engines/_browsers/_validators.py:66-66]()

### Network Idle Strategy

The `network_idle` parameter instructs the browser session to wait until there are no active network connections for at least 500 milliseconds. 

```mermaid
graph TB
    subgraph "Network Idle Execution"
        CheckIdle{"PlaywrightConfig.network_idle"} -->|True| RunIdle["SyncSession._wait_for_networkidle(page)"]
        RunIdle --> TryBlock["page.wait_for_load_state('networkidle')"]
        TryBlock --> Catch["Suppress Timeout Errors"]
        CheckIdle -->|False| Next["ProceedToNextWait"]
        Catch --> Next
    end
```

Implementation in `SyncSession._wait_for_networkidle` wraps the native Playwright wait call in a suppression block to prevent unhandled timeout exceptions on pages with endless polling or background connections.

Sources: [scrapling/engines/_browsers/_validators.py:65-65](), [scrapling/engines/_browsers/_base.py:175-181]()

### Wait Selector Strategy and States

The `wait_selector` parameter specifies a target CSS selector, accompanied by `wait_selector_state` to dictate the required lifecycle condition.

#### Selector Wait States

| State Value | Description | Common Use Case |
|-------------|-------------|-----------------|
| `attached` | Element exists anywhere in the DOM (default) | Basic presence verification |
| `visible` | Element has non-empty bounding box and is visible | Waiting for rendered content to appear |
| `hidden` | Element is either hidden or detached from DOM | Waiting for loading indicators/spinners to vanish |
| `detached` | Element has been removed entirely from the DOM | Waiting for temporary modal dialogs to close |

Sources: [scrapling/engines/_browsers/_validators.py:68-69]()

### Page Action and Explicit Wait Parameters

- **`page_action`**: Accepts any callable that accepts a Playwright `Page` instance. It executes after navigation and standard stability checks, making it ideal for multi-step interactions like filling forms or clicking buttons before final parsing.
- **`wait`**: An explicit pause (in milliseconds) executed right before capturing page content or returning the response object.

Sources: [scrapling/engines/_browsers/_validators.py:72-74]()

---

## Wait Strategy Execution Order and Data Flow

The following diagram bridges the high-level configuration space (`PlaywrightConfig`) down to concrete execution methods across `SyncSession` and `StealthySession`:

```mermaid
graph TB
    subgraph "Configuration Layer"
        Config["PlaywrightConfig / StealthConfig"]
    end

    subgraph "Session & Controller Layer"
        Session["SyncSession / AsyncSession / StealthySession"]
        PagePool["PagePool.get_ready_page()"]
    end

    subgraph "Wait & Stability Checks"
        LoadDom["load_dom -> domcontentloaded"]
        NetIdle["network_idle -> _wait_for_networkidle()"]
        Cloudflare["solve_cloudflare -> _cloudflare_solver()"]
        PageAction["page_action(page)"]
        WaitSelector["wait_selector -> locator.wait_for()"]
        ExplicitWait["wait -> sleep()"]
    end

    Config --> Session
    Session --> PagePool
    PagePool --> LoadDom
    LoadDom --> NetIdle
    NetIdle --> Cloudflare
    Cloudflare --> PageAction
    PageAction --> WaitSelector
    WaitSelector --> ExplicitWait
```

Sources: [scrapling/engines/_browsers/_validators.py:59-97](), [scrapling/engines/_browsers/_base.py:130-181](), [scrapling/engines/_browsers/_stealth.py:23-107]()

---

## Network Recording and Request Tracking

Scrapling replaces legacy XHR capture parameters with `record_requests=True` backed by the `NetworkRecorder` class attached to browser contexts.

```mermaid
graph LR
    subgraph "Network Subsystem"
        Context["BrowserContext"] --> Recorder["NetworkRecorder._attach(ctx)"]
        Recorder --> Storage["Session.network (History & Search)"]
    end
```

When enabled in `PlaywrightConfig` or `StealthConfig`, completed requests and responses are logged for programmatic inspection without interrupting page load timings or wait strategies.

Sources: [scrapling/engines/_browsers/_validators.py:93-94](), [scrapling/engines/_browsers/_base.py:56-56](), [scrapling/engines/_browsers/_base.py:127-127]()

---

## Timeout Configuration and Validation

Timeout behaviors are governed by `PlaywrightConfig.timeout` (defaulting to `30000` milliseconds):
- Applied universally to navigation limits and locator waits via `page.set_default_navigation_timeout()` and `page.set_default_timeout()`.
- In `StealthConfig`, enabling `solve_cloudflare=True` automatically adjusts minimum timeouts to `60000` milliseconds to ensure sufficient budget for automated challenge resolution.

Sources: [scrapling/engines/_browsers/_validators.py:79-79](), [scrapling/engines/_browsers/_validators.py:154-155]()

---

# Page: Browser Configuration

# Browser Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/core/_shell_signatures.py](scrapling/core/_shell_signatures.py)
- [scrapling/engines/__init__.py](scrapling/engines/__init__.py)
- [scrapling/engines/_browsers/_base.py](scrapling/engines/_browsers/_base.py)
- [scrapling/engines/_browsers/_config_tools.py](scrapling/engines/_browsers/_config_tools.py)
- [scrapling/engines/_browsers/_page.py](scrapling/engines/_browsers/_page.py)
- [scrapling/engines/_browsers/_stealth.py](scrapling/engines/_browsers/_stealth.py)
- [scrapling/engines/_browsers/_types.py](scrapling/engines/_browsers/_types.py)
- [scrapling/engines/_browsers/_validators.py](scrapling/engines/_browsers/_validators.py)
- [scrapling/engines/constants.py](scrapling/engines/constants.py)
- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/fetchers/stealth_chrome.py](scrapling/fetchers/stealth_chrome.py)
- [tests/fetchers/test_constants.py](tests/fetchers/test_constants.py)

</details>



This page documents the browser configuration system used by `StealthyFetcher` and `StealthySession`. The system uses strongly-typed configuration classes (`PlaywrightConfig` and `StealthConfig`) with automatic validation via `msgspec` to ensure all browser parameters are valid before initialization.

For information about wait strategies and page loading behavior, see [Wait Strategies and Page Loading](#4.5). For details about stealth techniques themselves, see [Stealth and Anti-Detection](#4.2). For session usage patterns, see [Stealthy Browser Fetcher](#2.3.2).

## Configuration Architecture

The browser configuration system separates validation logic from session management logic through two main configuration classes that serve as validated data containers.

Title: Browser Configuration Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserParams["User Input Arguments"]
        ValidationRules["Validation Constraints"]
    end

    subgraph "Code Entity Space"
        PlaywrightConfig["class PlaywrightConfig<br/>scrapling/engines/_browsers/_validators.py:59-143"]
        StealthConfig["class StealthConfig<br/>scrapling/engines/_browsers/_validators.py:144-157"]
        validate_fetch["function validate_fetch()<br/>scrapling/engines/_browsers/_validators.py:179-202"]
        SyncSession["class SyncSession<br/>scrapling/engines/_browsers/_base.py:48-182"]
        StealthySession["class StealthySession<br/>scrapling/engines/_browsers/_stealth.py:23-166"]
    end

    UserParams --> validate_fetch
    ValidationRules --> PlaywrightConfig
    validate_fetch --> PlaywrightConfig
    validate_fetch --> StealthConfig
    PlaywrightConfig --> SyncSession
    StealthConfig --> StealthySession
```

Sources: [scrapling/engines/_browsers/_validators.py:59-157](), [scrapling/engines/_browsers/_validators.py:179-202](), [scrapling/engines/_browsers/_base.py:48-182](), [scrapling/engines/_browsers/_stealth.py:23-166]()

## PlaywrightConfig Class

`PlaywrightConfig` is a `msgspec.Struct` that defines all configuration parameters for browser-based fetching. It uses annotated types for automatic validation and provides custom post-initialization checks [scrapling/engines/_browsers/_validators.py:59-143]().

### Configuration Fields by Category

#### Browser Launch Parameters

| Field | Type | Default | Validation | Description |
|-------|------|---------|------------|-------------|
| `headless` | `bool` | `True` | - | Run browser in headless/hidden mode |
| `real_chrome` | `bool` | `False` | - | Use system Chrome instead of Chromium |
| `cdp_url` | `Optional[str]` | `None` | Must use `ws://`, `wss://`, `http://`, or `https://` scheme [scrapling/engines/_browsers/_validators.py:42-50]() | CDP endpoint URL for remote browser control |
| `user_data_dir` | `str` | `""` | - | Path to User Data Directory for persistent sessions |
| `extra_flags` | `Optional[List[str]]` | `[]` | - | Additional browser command-line flags |
| `executable_path`| `Optional[str]`| `None` | Must be absolute path to file [scrapling/engines/_browsers/_validators.py:28-38]() | Path to browser executable |

#### Network and Request Configuration

| Field | Type | Default | Validation | Description |
|-------|------|---------|------------|-------------|
| `proxy` | `Optional[str \| Dict \| Tuple]` | `None` | Converted to dict by `construct_proxy_dict()` [scrapling/engines/_browsers/_validators.py:110]() | Static proxy configuration |
| `proxy_rotator` | `Optional[ProxyRotator]` | `None` | Mutually exclusive with `proxy` [scrapling/engines/_browsers/_validators.py:104-108]() | Automatic proxy rotation instance |
| `timeout` | `Seconds` | `30000` | `>= 0` milliseconds [scrapling/engines/_browsers/_validators.py:56]() | Default timeout for all operations |
| `retries` | `RetriesCount` | `3` | `1-10` inclusive [scrapling/engines/_browsers/_validators.py:55]() | Number of retry attempts on failure |
| `retry_delay` | `Seconds` | `1` | `>= 0` seconds [scrapling/engines/_browsers/_validators.py:56]() | Delay between retry attempts |
| `disable_resources` | `bool` | `False` | - | Drop unnecessary resource requests (fonts, images, etc.) |
| `blocked_domains` | `Optional[Set[str]]` | `None` | - | Set of domains to block (includes subdomains) |
| `block_ads` | `bool` | `False` | Merges with `AD_DOMAINS` [scrapling/engines/_browsers/_validators.py:135-142]() | Automatically block known ad domains |
| `dns_over_https` | `bool` | `False` | - | Route DNS queries through Cloudflare's DoH |

#### Page Loading and Waiting

| Field | Type | Default | Validation | Description |
|-------|------|---------|------------|-------------|
| `load_dom` | `bool` | `True` | - | Wait for `domcontentloaded` state |
| `network_idle` | `bool` | `False` | - | Wait for no network connections for 500ms |
| `wait` | `Seconds` | `0` | `>= 0` milliseconds [scrapling/engines/_browsers/_validators.py:56]() | Additional wait after page load |
| `wait_selector` | `Optional[str]` | `None` | - | CSS selector to wait for |
| `wait_selector_state` | `SelectorWaitStates` | `"attached"` | One of: `attached`, `detached`, `visible`, `hidden` | State to wait for on selector |

#### Browser Context Configuration

| Field | Type | Default | Validation | Description |
|-------|------|---------|------------|-------------|
| `cookies` | `Sequence[SetCookieParam] \| None` | `[]` | Converted to empty list if `None` [scrapling/engines/_browsers/_validators.py:116]() | Initial cookies for context |
| `useragent` | `Optional[str]` | `None` | - | Custom user agent (auto-generated if `None`) |
| `locale` | `str \| None` | `None` | - | Browser locale (e.g., `en-GB`, `de-DE`) |
| `timezone_id` | `str \| None` | `""` | - | Browser timezone (e.g., `America/New_York`) |
| `extra_headers` | `Optional[Dict[str, str]]` | `None` | - | Additional HTTP headers for all requests |
| `google_search` | `bool` | `True` | - | Add Google referer header |

Sources: [scrapling/engines/_browsers/_validators.py:28-143]()

### Custom Validation Rules

The `__post_init__()` method enforces additional validation rules beyond type checking, such as mutually exclusive parameters and path verification [scrapling/engines/_browsers/_validators.py:98-143]().

Title: PlaywrightConfig Validation Logic
```mermaid
graph TB
    subgraph "Post-Initialization Validation"
        Start["__post_init__() called<br/>scrapling/engines/_browsers/_validators.py:98"]
        CheckCallablePageAction{"page_action<br/>is callable?<br/>scrapling/engines/_browsers/_validators.py:100"}
        CheckCallablePageSetup{"page_setup<br/>is callable?<br/>scrapling/engines/_browsers/_validators.py:102"}
        CheckMutualExclusionProxy{"proxy AND<br/>proxy_rotator<br/>both set?<br/>scrapling/engines/_browsers/_validators.py:104"}
        ConstructProxy["construct_proxy_dict(self.proxy)<br/>scrapling/engines/_browsers/_validators.py:110"]
        CheckCDP{"cdp_url<br/>provided?<br/>scrapling/engines/_browsers/_validators.py:111"}
        ValidateCDP["_is_invalid_cdp_url(self.cdp_url)<br/>scrapling/engines/_browsers/_validators.py:112"]
        NormalizeCookies["Normalize cookies<br/>scrapling/engines/_browsers/_validators.py:116"]
        NormalizeExtraFlags["Normalize extra_flags<br/>scrapling/engines/_browsers/_validators.py:118"]
        NormalizeSelectorConfig["Normalize selector_config<br/>scrapling/engines/_browsers/_validators.py:120"]
        NormalizeAdditionalArgs["Normalize additional_args<br/>scrapling/engines/_browsers/_validators.py:122"]
        CheckInitScript{"init_script<br/>provided?<br/>scrapling/engines/_browsers/_validators.py:125"}
        ValidateInitScript["_is_invalid_file_path(self.init_script)<br/>scrapling/engines/_browsers/_validators.py:126"]
        CheckExecutablePath{"executable_path<br/>provided?<br/>scrapling/engines/_browsers/_validators.py:130"}
        ValidateExecutablePath["_is_invalid_file_path(self.executable_path, 'Browser executable')<br/>scrapling/engines/_browsers/_validators.py:131"]
        CheckBlockAds{"block_ads<br/>enabled?<br/>scrapling/engines/_browsers/_validators.py:135"}
        MergeAds["Merge with AD_DOMAINS<br/>scrapling/engines/_browsers/_validators.py:136"]
        Success["Validated Config"]
    end
    
    Start --> CheckCallablePageAction
    CheckCallablePageAction -->|Not callable| RaiseTypeErrorPageAction["Raise TypeError<br/>scrapling/engines/_browsers/_validators.py:100"]
    CheckCallablePageAction --> CheckCallablePageSetup
    CheckCallablePageSetup -->|Not callable| RaiseTypeErrorPageSetup["Raise TypeError<br/>scrapling/engines/_browsers/_validators.py:102"]
    CheckCallablePageSetup --> CheckMutualExclusionProxy
    CheckMutualExclusionProxy -->|Both set| RaiseValueErrorProxy["Raise ValueError<br/>scrapling/engines/_browsers/_validators.py:104"]
    CheckMutualExclusionProxy --> ConstructProxy
    ConstructProxy --> CheckCDP
    CheckCDP -->|Yes| ValidateCDP
    ValidateCDP -->|Invalid| RaiseValueErrorCDP["Raise ValueError<br/>scrapling/engines/_browsers/_validators.py:112"]
    ValidateCDP --> NormalizeCookies
    CheckCDP -->|No| NormalizeCookies
    NormalizeCookies --> NormalizeExtraFlags
    NormalizeExtraFlags --> NormalizeSelectorConfig
    NormalizeSelectorConfig --> NormalizeAdditionalArgs
    NormalizeAdditionalArgs --> CheckInitScript
    CheckInitScript -->|Yes| ValidateInitScript
    ValidateInitScript -->|Invalid| RaiseValueErrorInitScript["Raise ValueError<br/>scrapling/engines/_browsers/_validators.py:127"]
    ValidateInitScript --> CheckExecutablePath
    CheckInitScript -->|No| CheckExecutablePath
    CheckExecutablePath -->|Yes| ValidateExecutablePath
    ValidateExecutablePath -->|Invalid| RaiseValueErrorExecutablePath["Raise ValueError<br/>scrapling/engines/_browsers/_validators.py:132"]
    ValidateExecutablePath --> CheckBlockAds
    CheckExecutablePath -->|No| CheckBlockAds
    CheckBlockAds -->|Yes| MergeAds
    MergeAds --> Success
    CheckBlockAds -->|No| Success
```

Sources: [scrapling/engines/_browsers/_validators.py:98-143]()

### Type Annotations and Constraints

The configuration system uses `msgspec.Meta` annotations to enforce constraints [scrapling/engines/_browsers/_validators.py:54-56]():

```python
# scrapling/engines/_browsers/_validators.py:54-56
PagesCount = Annotated[int, Meta(ge=1, le=50)]      # 1 to 50 pages
RetriesCount = Annotated[int, Meta(ge=1, le=10)]    # 1 to 10 retries  
Seconds = Annotated[float, Meta(ge=0)]              # Non-negative float
```

Sources: [scrapling/engines/_browsers/_validators.py:54-56]()

## StealthConfig Class

`StealthConfig` extends `PlaywrightConfig` with additional fields for stealth and anti-detection features [scrapling/engines/_browsers/_validators.py:144-149]().

### Additional Stealth Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `allow_webgl` | `bool` | `True` | Enable WebGL and WebGL 2.0 (recommended for WAFs) |
| `hide_canvas` | `bool` | `False` | Add random noise to canvas operations to prevent fingerprinting |
| `block_webrtc` | `bool` | `False` | Force WebRTC to respect proxy settings to prevent IP leaks |
| `solve_cloudflare` | `bool` | `False` | Automatically solve Cloudflare Turnstile/Interstitial challenges |

Sources: [scrapling/engines/_browsers/_validators.py:144-149]()

### Stealth-Specific Validation

`StealthConfig` overrides `__post_init__()` to adjust timeouts automatically if Cloudflare solving is enabled, ensuring at least 60 seconds [scrapling/engines/_browsers/_validators.py:150-156]().

```python
# scrapling/engines/_browsers/_validators.py:150-156
def __post_init__(self):
    """Custom validation after msgspec validation"""
    super(StealthConfig, self).__post_init__()
    # Cloudflare timeout adjustment
    if self.solve_cloudflare and self.timeout < 60_000:
        self.timeout = 60_000
```

Sources: [scrapling/engines/_browsers/_validators.py:150-156]()

## Validation System

The validation system uses a two-phase approach: `msgspec` for type validation, followed by custom logic in `__post_init__`.

### Fetch-Time Parameter Validation

The `validate_fetch()` function handles parameter validation for individual `fetch()` calls, allowing per-request overrides of session defaults while preventing defaults from overwriting configured session values [scrapling/engines/_browsers/_validators.py:179-202]().

Title: Fetch Parameter Validation Flow
```mermaid
graph TB
    subgraph "Data Flow: validate_fetch()"
        Start["Input: method_kwargs<br/>scrapling/engines/_browsers/_validators.py:179"]
        IdentifyFields["Identify _fetch_params fields<br/>scrapling/engines/_browsers/_validators.py:188"]
        ExtractOverrides["Extract Overrides from kwargs<br/>scrapling/engines/_browsers/_validators.py:191-192"]
        SessionDefaults["Extract from session._config"]
        ValidateModel["Validate via Config Model<br/>scrapling/engines/_browsers/_validators.py:197"]
        ReturnDataclass["Output: _fetch_params dataclass<br/>scrapling/engines/_browsers/_validators.py:159"]
    end

    Start --> IdentifyFields
    IdentifyFields --> ExtractOverrides
    IdentifyFields --> SessionDefaults
    ExtractOverrides --> ValidateModel
    ValidateModel --> ReturnDataclass
    SessionDefaults --> ReturnDataclass
```

Sources: [scrapling/engines/_browsers/_validators.py:159-202]()

## Browser Initialization Modes

The `SyncSession.start()` and `AsyncSession.start()` methods initialize the browser based on configuration.

Title: Browser Initialization Logic
```mermaid
graph TB
    subgraph "Browser Initialization Logic"
        Start["start() called"]
        InitPW["sync_playwright().start()"]
        CheckCDP{"cdp_url provided?"}
        ConnectCDP["connect_over_cdp()"]
        CheckRotator{"proxy_rotator set?"}
        LaunchBrowser["launch()"]
        LaunchPersistent["launch_persistent_context()"]
        InitContext["_initialize_context()"]
    end
    
    Start --> InitPW
    InitPW --> CheckCDP
    CheckCDP -->|Yes| ConnectCDP
    CheckCDP -->|No| CheckRotator
    ConnectCDP --> InitContext
    CheckRotator -->|Yes| LaunchBrowser
    CheckRotator -->|No| LaunchPersistent
    LaunchPersistent --> InitContext
```

Sources: [scrapling/engines/_browsers/_stealth.py:83-110]()

### Page Pooling and Context Management

Sessions manage a pool of pages via the `PagePool` class to optimize resource usage and support multi-tab operations within a single browser context.

| Method | Role | Source |
|--------|------|--------|
| `_get_page` | Creates a new page and marks it busy in the pool | [scrapling/engines/_browsers/_base.py:130-152]() |
| `add_page` | Adds a new `PageInfo` object to the internal `pages` list | [scrapling/engines/_browsers/_page.py:62-76]() |
| `mark_busy` | Sets page state to `"busy"` and records the target URL | [scrapling/engines/_browsers/_page.py:22-25]() |
| `clear` | Forgets every page and returns them for closing | [scrapling/engines/_browsers/_page.py:93-97]() |

Sources: [scrapling/engines/_browsers/_base.py:130-152](), [scrapling/engines/_browsers/_page.py:22-97]()

## Browser Flags and Constants

Scrapling uses predefined sets of browser flags to optimize performance and stealth [scrapling/engines/constants.py:1-98]().

- **`DEFAULT_ARGS`**: Speed optimizations such as `--no-pings`, `--disable-infobars`, and `--no-first-run` [scrapling/engines/constants.py:24-37]().
- **`HARMFUL_ARGS`**: Flags explicitly ignored (like `--enable-automation`) to avoid detection and browser crashes [scrapling/engines/constants.py:15-22]().
- **`STEALTH_ARGS`**: Extensive list of flags to bypass headless detection and improve speed, including `--disable-blink-features=AutomationControlled` [scrapling/engines/constants.py:39-98]().
- **`EXTRA_RESOURCES`**: Types of resources blocked (fonts, images, media, etc.) when `disable_resources` is active [scrapling/engines/constants.py:2-13]().

Sources: [scrapling/engines/constants.py:1-98]()

---

# Page: Spider Framework

# Spider Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/spiders/architecture.md](docs/spiders/architecture.md)
- [docs/spiders/getting-started.md](docs/spiders/getting-started.md)
- [docs/spiders/proxy-blocking.md](docs/spiders/proxy-blocking.md)
- [scrapling/spiders/cache.py](scrapling/spiders/cache.py)
- [scrapling/spiders/checkpoint.py](scrapling/spiders/checkpoint.py)
- [scrapling/spiders/engine.py](scrapling/spiders/engine.py)
- [scrapling/spiders/result.py](scrapling/spiders/result.py)
- [scrapling/spiders/spider.py](scrapling/spiders/spider.py)
- [scrapling/spiders/throttle.py](scrapling/spiders/throttle.py)
- [tests/spiders/test_cache.py](tests/spiders/test_cache.py)
- [tests/spiders/test_force_stop_checkpoint.py](tests/spiders/test_force_stop_checkpoint.py)
- [tests/spiders/test_throttle.py](tests/spiders/test_throttle.py)

</details>



## Purpose and Scope

The Spider Framework provides a Scrapy-inspired async crawling system for building concurrent, multi-page web scrapers. It orchestrates the entire crawl lifecycle: scheduling requests, managing sessions, handling responses, processing extracted data, and persisting crawl state. The framework integrates Scrapling's fetcher subsystem ([Fetchers Overview](#2.3)) and parser subsystem ([HTML Parsing and Selectors](#2.2)) into a unified crawling API with built-in scheduling, concurrency control, and checkpointing [docs/spiders/architecture.md:8-10]().

This page provides a high-level overview of the spider framework's architecture and core concepts. For implementation details:
- Basic usage and exports: see [Getting Started with Spiders](#5.1)
- Request creation, fingerprinting, and scheduler queueing: see [Requests and Responses in Spiders](#5.2)
- Session configuration, proxy rotation, and blocked-request handling: see [Spider Sessions and Proxy Management](#5.3)
- Concurrency control, pause/resume, and lifecycle hooks: see [Advanced Spider Features](#5.4)
- Specialized spiders and link extractors: see [Spider Templates and Link Extraction](#5.5)
- Using Scrapling inside Scrapy projects: see [Scrapy Integration](#5.6)
- AutoThrottle, robots.txt compliance, and caching: see [Politeness: AutoThrottle, robots.txt, and Caching](#5.7)

Sources: [docs/spiders/architecture.md:8-14]()

## Core Architecture

The spider framework consists of several interconnected components managed by the `CrawlerEngine` [scrapling/spiders/engine.py:29-30]().

Title: Spider Framework Component Architecture
```mermaid
graph TB
    subgraph "User Definition"
        SpiderClass["SpiderClass<br/>scrapling.spiders.spider.Spider"]
        Config["Configuration<br/>name start_urls concurrent_requests allowed_domains download_delay"]
        ParseMethod["parseMethod<br/>AsyncGenerator"]
        ConfigureMethod["configureSessions<br/>Optional"]
    end
    
    subgraph "Execution Engine"
        CrawlerEngine["CrawlerEngine<br/>scrapling.spiders.engine.CrawlerEngine"]
        Scheduler["Scheduler<br/>scrapling.spiders.scheduler.Scheduler"]
        RequestQueue["PriorityQueue<br/>anyio.create_memory_object_stream"]
        SeenSet["SeenSet<br/>set_bytes"]
        Limiters["CapacityLimiter<br/>GlobalAndPerDomain"]
    end
    
    subgraph "Session Layer"
        SessionManager["SessionManager<br/>scrapling.spiders.session.SessionManager"]
        FetcherSessions["FetcherBrowserSessions<br/>StaticDynamicStealthy"]
    end
    
    subgraph "Request Processing"
        RequestObj["RequestObject<br/>scrapling.spiders.request.Request"]
        Fingerprinting["Fingerprint<br/>SHA1"]
        RobotsTxt["RobotsTxtManager<br/>scrapling.spiders.robotstxt.RobotsTxtManager"]
    end
    
    subgraph "Output & Persistence"
        ItemList["ItemList<br/>scrapling.spiders.result.ItemList"]
        CrawlStats["CrawlStats<br/>scrapling.spiders.result.CrawlStats"]
        Checkpoint["CheckpointManager<br/>scrapling.spiders.checkpoint.CheckpointManager"]
        Cache["ResponseCacheManager<br/>scrapling.spiders.cache.ResponseCacheManager"]
    end
    
    SpiderClass --> CrawlerEngine
    CrawlerEngine --> Scheduler
    CrawlerEngine --> SessionManager
    CrawlerEngine --> Checkpoint
    
    Scheduler --> RequestQueue
    Scheduler --> SeenSet
    
    CrawlerEngine --> RobotsTxt
    CrawlerEngine --> Limiters
    
    RequestObj --> Fingerprinting
    Fingerprinting --> SeenSet
    
    SessionManager --> FetcherSessions
    FetcherSessions --> ItemList
    FetcherSessions --> CrawlStats
    
    CrawlerEngine --> Cache
```
Sources: [scrapling/spiders/engine.py:32-95](), [scrapling/spiders/spider.py:65-153](), [docs/spiders/architecture.md:12-27]()

The framework operates across three layers:
1. **User Definition Layer**: The `Spider` class containing configuration attributes and the `parse()` generator [scrapling/spiders/spider.py:65-71]().
2. **Execution Engine**: `CrawlerEngine` orchestrates the crawl loop, enforcing concurrency limits, domain rate limiting, and delays [scrapling/spiders/engine.py:29-30]().
3. **Session & I/O Layer**: `SessionManager` routes requests to the correct fetcher based on the request's `sid` attribute [scrapling/spiders/engine.py:151-153]().

Sources: [scrapling/spiders/engine.py:29-95](), [scrapling/spiders/spider.py:65-153]()

## The Spider Class

A spider is an abstract base class that defines crawling behavior [scrapling/spiders/spider.py:65-69](). Every concrete spider must define a `name` and an asynchronous `parse()` generator method [scrapling/spiders/spider.py:71, 172-175]().

| Attribute | Default | Description |
|-----------|---------|-------------|
| `name` | `None` | Unique identifier for the spider [scrapling/spiders/spider.py:71]() |
| `start_urls` | `[]` | Initial URLs to start crawling from [scrapling/spiders/spider.py:72]() |
| `concurrent_requests` | `4` | Global concurrency limit [scrapling/spiders/spider.py:83]() |
| `download_delay` | `0.0` | Seconds to wait between requests [scrapling/spiders/spider.py:85]() |
| `robots_txt_obey` | `False` | Whether to respect robots.txt rules [scrapling/spiders/spider.py:76]() |

For details on creating spiders, configuration properties, and item exports, see [Getting Started with Spiders](#5.1).

Sources: [scrapling/spiders/spider.py:65-104](), [docs/spiders/getting-started.md:20-44]()

## Request Processing Pipeline

Title: Code Entity Flow: Request to Response
```mermaid
sequenceDiagram
    participant S as "Spider<br/>scrapling.spiders.spider.Spider"
    participant E as "CrawlerEngine<br/>scrapling.spiders.engine.CrawlerEngine"
    participant SCH as "Scheduler<br/>scrapling.spiders.scheduler.Scheduler"
    participant SM as "SessionManager<br/>scrapling.spiders.session.SessionManager"
    participant SES as "Session<br/>FetcherBrowser"

    S->>E: startRequests yields Request
    E->>SCH: enqueue Request [scrapling/spiders/engine.py:162]()
    SCH->>SCH: Fingerprinting and deduplicate
    E->>SCH: dequeue
    E->>E: rateLimiter check [scrapling/spiders/engine.py:138]()
    E->>SM: fetch Request [scrapling/spiders/engine.py:52]()
    SM->>SES: execute fetch based on Request.sid
    SES-->>E: return Response
    E->>S: parse Response callback [scrapling/spiders/engine.py:158]()
    S-->>E: yield New Request or Item dict
```
Sources: [scrapling/spiders/engine.py:154-180](), [docs/spiders/architecture.md:12-27]()

### Fingerprinting and Deduplication
Each `Request` is fingerprinted for deduplication based on its URL, method, body, and session ID [scrapling/spiders/engine.py:145-153](). The `Scheduler` filters duplicate requests automatically [scrapling/spiders/engine.py:41-45]().

### Priority Queue and Domain Filtering
Requests are maintained in a priority queue within the `Scheduler` [scrapling/spiders/engine.py:41-45](). Additionally, domain restrictions via `allowed_domains` ensure offsite requests are intercepted and counted [scrapling/spiders/engine.py:96-105, 161-166]().

For details on request creation, `response.follow()`, metadata, and queueing, see [Requests and Responses in Spiders](#5.2).

Sources: [scrapling/spiders/engine.py:41-105](), [scrapling/spiders/engine.py:155-166]()

## Session Management in Spiders

The `SessionManager` coordinates multiple named session instances [scrapling/spiders/session.py:5](). Spiders configure their sessions by overriding `configure_sessions()` [scrapling/spiders/spider.py:146]().

- **Routing**: Requests are routed to specific fetcher sessions using the `sid` attribute [scrapling/spiders/engine.py:151-153]().
- **Types**: Mix static HTTP sessions and browser-based stealthy sessions within the same crawl [docs/spiders/architecture.md:62-67]().

For detailed session configuration, proxy rotation via `ProxyRotator`, and blocked-request retry policies, see [Spider Sessions and Proxy Management](#5.3).

Sources: [scrapling/spiders/spider.py:143-153](), [scrapling/spiders/engine.py:151-153](), [docs/spiders/architecture.md:58-67]()

## Execution Modes

The framework provides two primary ways to execute a crawl:

### Batch Mode: `start()`
Runs the entire crawl to completion and returns a `CrawlResult` containing collected items and execution statistics [scrapling/spiders/spider.py:228-256]().

### Streaming Mode: `stream()`
An `AsyncGenerator` that yields items in real-time as they are scraped [scrapling/spiders/spider.py:258-289](). 

For advanced features such as concurrency tuning, streaming mode details, and checkpointing, see [Advanced Spider Features](#5.4).

Sources: [scrapling/spiders/spider.py:228-289](), [docs/spiders/architecture.md:52]()

## Results and Statistics

### CrawlResult and ItemList
The `CrawlResult` object encapsulates crawl outputs, holding an `ItemList` of scraped dictionaries [scrapling/spiders/result.py:37-38](). `ItemList` provides built-in methods to export data to JSON, JSON Lines, CSV, and XML formats [scrapling/spiders/result.py:40-118]().

### CrawlStats
The `CrawlStats` dataclass tracks operational metrics including request counts, failed requests, blocked requests, transferred bytes, elapsed time, and log level counts [scrapling/spiders/result.py:122-148]().

Sources: [scrapling/spiders/result.py:37-184]()

## Checkpoint System (Pause & Resume)

Spiders support atomic checkpointing via `CheckpointManager` to allow pausing and resuming crawls [scrapling/spiders/engine.py:89-90]().
- **Activation**: Enabled by passing a `crawldir` path to the spider constructor [scrapling/spiders/spider.py:106-111]().
- **Persistence**: Periodically saves pending requests and seen URL fingerprints to disk [scrapling/spiders/engine.py:88-93]().
- **Graceful Shutdown**: Intercepts `SIGINT` (Ctrl+C) to save a final checkpoint before exiting [scrapling/spiders/spider.py:1-2, docs/spiders/architecture.md:26]().

For details on checkpoint recovery and advanced execution features, see [Advanced Spider Features](#5.4).

Sources: [scrapling/spiders/engine.py:88-93](), [scrapling/spiders/checkpoint.py:23-81](), [docs/spiders/architecture.md:68-71]()

## Lifecycle Hooks and Specialized Spiders

Spiders provide several lifecycle hooks (`on_start`, `on_close`, `on_error`, `on_scraped_item`) for custom setup, error handling, and item filtering [scrapling/spiders/spider.py:178-226](). 

Additionally, the framework supports specialized spider classes (such as `CrawlSpider`, `SitemapSpider`, `ShopifySpider`, and `SiteToMarkdownSpider`), Scrapy integration decorators, and politeness features like AutoThrottle and robots.txt parsing [docs/spiders/architecture.md:8-10](). For details, see:
- [Advanced Spider Features](#5.4)
- [Spider Templates and Link Extraction](#5.5)
- [Scrapy Integration](#5.6)
- [Politeness: AutoThrottle, robots.txt, and Caching](#5.7)

Sources: [scrapling/spiders/spider.py:178-226](), [docs/spiders/architecture.md:8-14]()

---

# Page: Getting Started with Spiders

# Getting Started with Spiders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/spiders/architecture.md](docs/spiders/architecture.md)
- [docs/spiders/getting-started.md](docs/spiders/getting-started.md)
- [docs/spiders/proxy-blocking.md](docs/spiders/proxy-blocking.md)
- [scrapling/spiders/cache.py](scrapling/spiders/cache.py)
- [scrapling/spiders/checkpoint.py](scrapling/spiders/checkpoint.py)
- [scrapling/spiders/engine.py](scrapling/spiders/engine.py)
- [scrapling/spiders/result.py](scrapling/spiders/result.py)
- [scrapling/spiders/spider.py](scrapling/spiders/spider.py)
- [scrapling/spiders/throttle.py](scrapling/spiders/throttle.py)
- [tests/spiders/test_cache.py](tests/spiders/test_cache.py)
- [tests/spiders/test_force_stop_checkpoint.py](tests/spiders/test_force_stop_checkpoint.py)
- [tests/spiders/test_throttle.py](tests/spiders/test_throttle.py)

</details>



This page documents the fundamentals of Scrapling's Scrapy-inspired spider framework (`Spider`), covering class attributes (`name`, `start_urls`), parsing methods (`parse()`), execution methods (`start()` vs `stream()`), and output handling via `CrawlResult` and `ItemList`.

## Spider Class Structure

The `Spider` class serves as the abstract base class for defining web crawlers [scrapling/spiders/spider.py:65-66](). Subclasses must specify a unique `name`, a collection of `start_urls`, and implement the abstract `parse()` method [scrapling/spiders/spider.py:71-72, 172-176]().

| Component | Code Entity / Attribute | Purpose |
|-----------|-------------------------|---------|
| Spider Identifier | `Spider.name` | Unique string identifier used for logging and cache resolution [scrapling/spiders/spider.py:71]() |
| Starting Points | `Spider.start_urls` | Initial URLs parsed by `start_requests()` to bootstrap the crawl [scrapling/spiders/spider.py:72, 155-171]() |
| Parsing Callback | `Spider.parse()` | Abstract async generator method processing `Response` objects [scrapling/spiders/spider.py:172-176]() |
| Session Setup | `Spider.configure_sessions()` | Hook to register and configure fetcher sessions in the `SessionManager` [scrapling/spiders/spider.py:143-146]() |

Title: "Spider Class Architecture Mapping"
```mermaid
graph TB
    NaturalSpider[""User Spider Definition""] --> CodeSpider[""scrapling.spiders.spider.Spider""]
    
    CodeSpider --> Attrs[""Class Attributes""]
    Attrs --> Name[""Spider.name: Optional[str]""]
    Attrs --> Urls[""Spider.start_urls: list[str]""]
    Attrs --> Domains[""Spider.allowed_domains: Set[str]""]
    
    CodeSpider --> CoreMethods[""Core Methods""]
    CoreMethods --> Parse[""Spider.parse(response: Response)""]
    CoreMethods --> StartReqs[""Spider.start_requests()""]
    CoreMethods --> ConfigSessions[""Spider.configure_sessions(manager)""]
    
    CodeSpider --> Execution[""Execution Controls""]
    Execution --> StartMethod[""Spider.start() -> CrawlResult""]
    Execution --> StreamMethod[""Spider.stream() -> AsyncGenerator""]
```
Sources: [scrapling/spiders/spider.py:65-176](), [docs/spiders/getting-started.md:13-38]()

## Minimal Spider Example

To build a functional crawler, subclass `Spider` and implement `parse()` to yield dictionaries (scraped items) or `Request` instances (follow-up targets) [scrapling/spiders/spider.py:65-176](), [docs/spiders/getting-started.md:20-35]():

```python
from scrapling.spiders import Spider, Response

class QuotesSpider(Spider):
    name = "quotes"
    start_urls = ["https://quotes.toscrape.com"]

    async def parse(self, response: Response):
        for quote in response.css("div.quote"):
            yield {
                "text": quote.css("span.text::text").get(""),
                "author": quote.css("small.author::text").get("")
            }
```

Sources: [scrapling/spiders/spider.py:65-176](), [docs/spiders/getting-started.md:20-35]()

## Execution: `start()` vs `stream()`

Spiders are executed using either `start()` or `stream()`, which initialize the internal `CrawlerEngine` [scrapling/spiders/engine.py:29-38]() and manage asynchronous execution via `anyio`.

- **`start()`**: Runs the crawler to completion in a blocking wrapper and returns a `CrawlResult` object containing items and execution statistics [scrapling/spiders/result.py:122-184](), [docs/spiders/getting-started.md:42-66]().
- **`stream()`**: Operates as an async generator, emitting scraped items in real-time as callbacks yield them [scrapling/spiders/engine.py:85-88](), [scrapling/spiders/spider.py:200-201]().

Title: "Crawl Execution Flow and Result Mapping"
```mermaid
graph LR
    UserInvocation[""User Invocation""] -->|spider.start()| Engine[""scrapling.spiders.engine.CrawlerEngine""]
    UserInvocation -->|spider.stream()| EngineStream[""scrapling.spiders.engine.CrawlerEngine""]
    
    Engine --> Sched[""scrapling.spiders.scheduler.Scheduler""]
    Engine --> SM[""scrapling.spiders.session.SessionManager""]
    
    Sched --> Queue[""Priority Queue & Deduplication""]
    SM --> Fetch[""Fetcher Sessions""]
    
    Fetch --> Callback[""Spider.parse()""]
    Callback --> Items[""scrapling.spiders.result.ItemList""]
    
    Engine --> Result[""scrapling.spiders.result.CrawlResult""]
    Result --> Items
    Result --> Stats[""scrapling.spiders.result.CrawlStats""]
```
Sources: [scrapling/spiders/engine.py:29-95](), [scrapling/spiders/result.py:37-184](), [scrapling/spiders/spider.py:155-201]()

## CrawlResult and ItemList Exports

The `CrawlResult` dataclass aggregates the results of a completed crawl run, exposing collected items through `ItemList` and execution metrics via `CrawlStats` [scrapling/spiders/result.py:37-184]().

### ItemList Export Methods

`ItemList` inherits from Python's built-in `list` class and provides robust serialization methods [scrapling/spiders/result.py:37-120]():

| Method | Parameters | Description |
|--------|------------|-------------|
| `to_json()` | `path, *, indent=False` | Serializes items to JSON using `orjson`, supporting optional 2-space pretty-printing [scrapling/spiders/result.py:40-54]() |
| `to_jsonl()` | `path` | Writes items as JSON Lines (one JSON object per line) [scrapling/spiders/result.py:55-65]() |
| `to_csv()` | `path, *, fields=None, delimiter=","` | Exports items to a CSV file, handling missing keys and serializing nested structures [scrapling/spiders/result.py:67-87]() |
| `to_xml()` | `path, *, root_tag="items", item_tag="item", indent=True` | Exports items to an XML document with tag sanitization and serialization [scrapling/spiders/result.py:89-118]() |

Sources: [scrapling/spiders/result.py:37-120]()

### Accessing Crawl Statistics

The `CrawlStats` instance attached to `CrawlResult.stats` tracks metrics including request counts, error types, item tallies, response byte volume, and execution duration [scrapling/spiders/result.py:122-176]():

```python
result = QuotesSpider().start()

# Inspect execution metrics
print(f"Scraped Items: {result.stats.items_scraped}")
print(f"Total Requests: {result.stats.requests_count}")
print(f"Elapsed Time: {result.stats.elapsed_seconds:.2f}s")
print(f"Completion Status: {result.completed}")
```

Sources: [scrapling/spiders/result.py:122-184](), [docs/spiders/getting-started.md:55-71]()

Sources: [scrapling/spiders/spider.py:65-176](), [scrapling/spiders/engine.py:29-95](), [scrapling/spiders/result.py:37-184](), [docs/spiders/getting-started.md:13-179]()

---

# Page: Requests and Responses in Spiders

# Requests and Responses in Spiders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-skill/README.md](agent-skill/README.md)
- [agent-skill/Scrapling-Skill/references/migrating_from_beautifulsoup.md](agent-skill/Scrapling-Skill/references/migrating_from_beautifulsoup.md)
- [agent-skill/Scrapling-Skill/references/spiders/architecture.md](agent-skill/Scrapling-Skill/references/spiders/architecture.md)
- [agent-skill/Scrapling-Skill/references/spiders/getting-started.md](agent-skill/Scrapling-Skill/references/spiders/getting-started.md)
- [agent-skill/Scrapling-Skill/references/spiders/requests-responses.md](agent-skill/Scrapling-Skill/references/spiders/requests-responses.md)
- [agent-skill/Scrapling-Skill/references/spiders/sessions.md](agent-skill/Scrapling-Skill/references/spiders/sessions.md)
- [docs/spiders/requests-responses.md](docs/spiders/requests-responses.md)
- [docs/spiders/sessions.md](docs/spiders/sessions.md)
- [scrapling/spiders/request.py](scrapling/spiders/request.py)
- [scrapling/spiders/scheduler.py](scrapling/spiders/scheduler.py)
- [tests/spiders/test_request.py](tests/spiders/test_request.py)
- [tests/spiders/test_scheduler.py](tests/spiders/test_scheduler.py)

</details>



This page documents the `Request` and `Response` objects that form the foundation of spider crawling. It covers request creation patterns, request processing (fingerprinting, deduplication, domain filtering), callbacks, priority handling, and metadata passing.

For basic spider usage and the `parse()` method, see [5.1 Getting Started with Spiders](). For session management and how requests are routed to sessions, see [5.3 Spider Sessions and Proxy Management]().

## Request and Response Object Model

The `Request` object represents a URL to be fetched by the spider, while the `Response` object wraps the fetched content and inherits all parsing capabilities from `Selector`.

Title: Spider Request and Response Data Model
```mermaid
graph TB
    subgraph "Request Entity [scrapling.spiders.request.Request]"
        Req["Request(url, sid, callback, priority, dont_filter, meta, **kwargs)<br/>Defined in: scrapling/spiders/request.py:33"]
    end
    
    subgraph "Response Entity [scrapling.engines.toolbelt.custom.Response]"
        Resp["Response(url, status, headers, cookies, body, meta, request)<br/>Defined in: scrapling/engines/toolbelt/custom.py"]
    end
    
    subgraph "Engine & Scheduler Subsystem"
        Engine["CrawlerEngine<br/>Orchestrates execution loop"]
        Sched["Scheduler [scrapling.spiders.scheduler.Scheduler]<br/>Manages _queue, _seen, enqueue(), dequeue()"]
    end
    
    Req -->|"Enqueued into"| Sched
    Sched -->|"Dequeued by"| Engine
    Engine -->|"Dispatches via SessionManager"| Resp
    Resp -->|"Follows links via follow()"| Req
```
Sources: [scrapling/spiders/request.py:33-52](), [scrapling/engines/toolbelt/custom.py:9-10](), [scrapling/spiders/scheduler.py:12-62](), [docs/spiders/requests-responses.md:9-37]()

## The Request Object

The `Request` class represents a URL to be fetched. Requests are created either directly or via `response.follow()` (preferred in callbacks).

### Request Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `url` | `str` | *required* | The URL to fetch (absolute or relative when using `response.follow()`) |
| `sid` | `str` | `""` | Session ID to route the request to a specific session |
| `callback` | `callable` | `None` | Async generator method to process the response (defaults to spider's `parse()`) |
| `priority` | `int` | `0` | Request priority; higher values are processed first |
| `dont_filter` | `bool` | `False` | If `True`, bypass deduplication to allow duplicate requests |
| `meta` | `dict` | `{}` | Arbitrary metadata passed through to the response |
| `**kwargs` | `Any` | | Additional arguments forwarded to the session's fetch method (e.g., `headers`, `method`, `data`) |

Sources: [scrapling/spiders/request.py:33-43](), [scrapling/spiders/request.py:44-51](), [docs/spiders/requests-responses.md:27-37]()

### Direct Request Construction

Direct construction is typically used in `start_requests()` or when creating requests that don't originate from a previous page.

```python
from scrapling.spiders import Request

# Basic request
request = Request(
    "https://example.com/page",
    callback=self.parse_page,
)

# Request with additional parameters
request = Request(
    "https://example.com/api",
    method="POST",
    data={"key": "value"},
    headers={"X-Custom": "header"},
    callback=self.parse_result,
    priority=10,
    meta={"category": "products"},
)
```
Sources: [scrapling/spiders/request.py:33-52](), [docs/spiders/requests-responses.md:39-48]()

## Response.follow()

`response.follow()` is the recommended way to create follow-up requests inside callbacks. It offers several advantages over direct construction:

- **Relative URLs**: Automatically resolved against the current page URL [docs/spiders/requests-responses.md:54-54]().
- **Referer Header**: Automatically set to the current page URL unless `referer_flow=False` is passed [docs/spiders/requests-responses.md:87-95]().
- **Inheritance**: Inherits `callback`, `sid`, `priority`, and session keyword arguments from the parent request if not specified [docs/spiders/requests-responses.md:56-57]().

Sources: [docs/spiders/requests-responses.md:50-96]()

## Request Processing Pipeline

When a request is yielded from a callback, it is processed by the `CrawlerEngine`.

Title: Request Processing and Deduplication Pipeline
```mermaid
graph TB
    YieldedReq["Request Yielded from Callback<br/>scrapling.spiders.request.Request"] --> FpCalc["update_fingerprint()<br/>scrapling.spiders.request.Request:72"]
    
    FpCalc --> SchedCheck["Scheduler.enqueue()<br/>scrapling.spiders.scheduler.Scheduler:41"]
    
    SchedCheck --> FilterCheck{"dont_filter=False<br/>AND fingerprint in _seen?"}
    
    FilterCheck -->|"Yes"| DropDup["Drop Duplicate Request<br/>Logged via scrapling.core.utils.log"]
    FilterCheck -->|"No"| DomainCheck["_is_domain_allowed()<br/>CrawlerEngine check"]
    
    DomainCheck --> DomainDecision{"Allowed domain?"}
    DomainDecision -->|"No"| DropOffsite["Drop Offsite Request<br/>Counted in stats.offsite_requests_count"]
    DomainDecision -->|"Yes"| AddQueue["Put into _queue<br/>asyncio.PriorityQueue"]
```
Sources: [scrapling/spiders/request.py:72-128](), [scrapling/spiders/scheduler.py:41-56](), [docs/spiders/requests-responses.md:145-163]()

## Request Fingerprinting and Deduplication

The spider automatically deduplicates requests using a fingerprint computed from multiple request attributes.

### Default Fingerprint Calculation
The fingerprint is generated in `Request.update_fingerprint` [scrapling/spiders/request.py:72-128]() using:
- **Canonicalized URL**: Normalized using `w3lib.url.canonicalize_url` [scrapling/spiders/request.py:103-107]().
- **HTTP Method**: Defaults to "GET" if not specified in `_session_kwargs` [scrapling/spiders/request.py:102-106]().
- **Request Body**: Derived from `data` or `json` parameters in `_session_kwargs` [scrapling/spiders/request.py:85-98]().
- **Session ID (`sid`)**: Ensures requests with the same URL but different sessions are treated uniquely [scrapling/spiders/request.py:104-104]().

The `Scheduler` uses this fingerprint to determine if a request has already been seen. If `request.dont_filter` is `False` and the fingerprint is in `_seen`, the request is dropped [scrapling/spiders/scheduler.py:41-47]().

### Customizing Fingerprinting
The `Scheduler` can be configured to include `kwargs` and `headers` in the fingerprint calculation during initialization [scrapling/spiders/scheduler.py:21-40](). This allows for more granular deduplication, treating requests with different parameters or headers as unique, even if their URL and method are the same.

```python
# Example of Scheduler initialization with custom fingerprinting
scheduler = Scheduler(include_kwargs=True, include_headers=True, keep_fragments=False)
```

### Checkpointing and Persistence
Fingerprints are used by the checkpoint system to track `seen` URLs across spider restarts [scrapling/spiders/scheduler.py:81-85](). When a spider is paused or stopped, the current set of seen fingerprints is serialized alongside pending requests [scrapling/spiders/scheduler.py:81-85]().

Sources: [scrapling/spiders/request.py:72-128](), [scrapling/spiders/scheduler.py:21-85](), [docs/spiders/requests-responses.md:145-163]()

## Callbacks and Item Yielding

Callbacks are async generator methods that process responses.

### Callback Yielding Rules
Spider callbacks must `yield` one of three types [docs/spiders/requests-responses.md:98-105]():
1. **`dict`**: A scraped item, added to the final results.
2. **`Request`**: A follow-up request, added to the queue for processing.
3. **`None`**: Silently ignored.

### Serialization and State
Requests support pickling for pause/resume functionality. During pickling, the `callback` callable is replaced with its name string `_callback_name` [scrapling/spiders/request.py:157-163](). Upon restoration, the spider uses `_restore_callback` to re-bind the callable to the spider instance [scrapling/spiders/request.py:169-178]().

Sources: [scrapling/spiders/request.py:157-178](), [docs/spiders/requests-responses.md:98-125]()

## Request Priority

Requests are prioritized in the scheduler queue.

- Higher `priority` integers are processed first [scrapling/spiders/request.py:137-148](). The `Scheduler` stores requests in an `asyncio.PriorityQueue` where priority is inverted (negative) so that higher user-defined priorities are dequeued first [scrapling/spiders/scheduler.py:30-55]().
- This allows for depth-first or importance-first crawling strategies [docs/spiders/requests-responses.md:127-141]().
- When using `response.follow()`, the priority is inherited from the original request unless overridden [docs/spiders/requests-responses.md:143-144]().

Sources: [scrapling/spiders/request.py:137-148](), [scrapling/spiders/scheduler.py:30-55](), [docs/spiders/requests-responses.md:127-144]()

## Metadata Passing

The `meta` dictionary allows passing data between callbacks.

- Initial metadata is defined in the `Request` constructor [scrapling/spiders/request.py:41-50]().
- When using `response.follow()`, new metadata is merged with the existing `response.meta` [docs/spiders/requests-responses.md:86-86]().
- Session metadata and request attributes persist through the lifecycle of the request-response cycle.

Sources: [scrapling/spiders/request.py:41-50](), [docs/spiders/requests-responses.md:71-77]()

---

# Page: Spider Sessions and Proxy Management

# Spider Sessions and Proxy Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-skill/README.md](agent-skill/README.md)
- [agent-skill/Scrapling-Skill/references/migrating_from_beautifulsoup.md](agent-skill/Scrapling-Skill/references/migrating_from_beautifulsoup.md)
- [agent-skill/Scrapling-Skill/references/spiders/architecture.md](agent-skill/Scrapling-Skill/references/spiders/architecture.md)
- [agent-skill/Scrapling-Skill/references/spiders/getting-started.md](agent-skill/Scrapling-Skill/references/spiders/getting-started.md)
- [agent-skill/Scrapling-Skill/references/spiders/requests-responses.md](agent-skill/Scrapling-Skill/references/spiders/requests-responses.md)
- [agent-skill/Scrapling-Skill/references/spiders/sessions.md](agent-skill/Scrapling-Skill/references/spiders/sessions.md)
- [docs/spiders/requests-responses.md](docs/spiders/requests-responses.md)
- [docs/spiders/sessions.md](docs/spiders/sessions.md)
- [scrapling/spiders/session.py](scrapling/spiders/session.py)
- [tests/spiders/__init__.py](tests/spiders/__init__.py)
- [tests/spiders/test_checkpoint.py](tests/spiders/test_checkpoint.py)
- [tests/spiders/test_result.py](tests/spiders/test_result.py)
- [tests/spiders/test_session.py](tests/spiders/test_session.py)
- [tests/spiders/test_spider.py](tests/spiders/test_spider.py)

</details>



This page documents how spiders manage sessions, route requests across multiple fetcher types, handle proxy rotation, and manage blocked-request retries.

---

## Session Management Overview

Spiders utilize `SessionManager` to coordinate multiple fetcher sessions simultaneously. Each session instance acts as a reusable connection pool or browser context, avoiding the overhead of instantiating fresh network clients for every request.

### Session Architecture and Data Flow

```mermaid
graph TB
    Spider["Spider"] --> ConfigMethod["configure_sessions(manager)"]
    ConfigMethod --> SessionManager["SessionManager"]
    
    subgraph "Session Types"
        FetcherSession["FetcherSession"]
        AsyncStealthySession["AsyncStealthySession"]
    end
    
    SessionManager --> FetcherSession
    SessionManager --> AsyncStealthySession
    
    subgraph "Request Routing"
        DefaultSID["default_session_id"]
        RequestSID["request.sid"]
    end
    
    DefaultSID --> FetcherSession
    RequestSID --> AsyncStealthySession
```
Sources: [scrapling/spiders/session.py:12-149](), [docs/spiders/sessions.md:14-26]()

### The SessionManager Class

The `SessionManager` class handles registering, lazy-loading, starting, closing, and dispatching requests to configured sessions [scrapling/spiders/session.py:12-152]().

| Method / Property | Description |
|-------------------|-------------|
| `add(session_id, session, default=False, lazy=False)` | Registers a named session. If `lazy=True`, the session is initialized only upon first request [scrapling/spiders/session.py:22-41](). |
| `start()` | Starts all non-lazy registered sessions via their async context managers [scrapling/spiders/session.py:83-92](). |
| `close()` | Gracefully closes all active sessions [scrapling/spiders/session.py:94-101](). |
| `fetch(request)` | Dispatches a `Request` to the appropriate session based on `request.sid` or `default_session_id` [scrapling/spiders/session.py:103-136](). |

Sources: [scrapling/spiders/session.py:12-152](), [tests/spiders/test_session.py:34-129]()

### Configuring Sessions in Spiders

Spiders configure their sessions by overriding the `configure_sessions()` method [docs/spiders/sessions.md:28-45]().

```python
from scrapling.spiders import Spider, Response, SessionManager
from scrapling.fetchers import FetcherSession, AsyncStealthySession

class MultiSessionSpider(Spider):
    name = "multi_session"
    start_urls = ["https://example.com"]

    def configure_sessions(self, manager: SessionManager) -> None:
        # Fast HTTP session for regular pages (default)
        manager.add("http", FetcherSession(timeout=20), default=True)
        
        # Stealth browser session for protected pages (lazy loaded)
        manager.add("stealth", AsyncStealthySession(headless=True), lazy=True)
```
Sources: [docs/spiders/sessions.md:28-45](), [scrapling/spiders/session.py:22-41]()

---

## Mixing Session Types

Spiders can seamlessly mix static HTTP fetchers (`FetcherSession`) and browser fetchers (`AsyncStealthySession`) in a single crawl [docs/spiders/sessions.md:64-112]().

### Request Routing via Session IDs

When yielding requests, specify the target session via the `sid` parameter or inherit it using `response.follow()` [docs/spiders/sessions.md:111-112]()`:

```python
async def parse(self, response: Response):
    # Route through default session ("http")
    yield response.follow("/listing-page")

    # Route through the stealth browser session
    yield response.follow("/protected-page", sid="stealth", callback=self.parse_protected)
```
Sources: [docs/spiders/sessions.md:64-112](), [docs/spiders/requests-responses.md:37-42]()

---

## Proxy Rotation

Proxy rotation in Scrapling spiders is handled via `ProxyRotator`, which integrates with session configurations to cycle through proxies across requests [docs/spiders/proxy-blocking.md:46-64]().

### Rotator Integration

```mermaid
graph LR
    subgraph "Code Entity Space"
        Request["Request"]
        SessionManager["SessionManager"]
        FetcherSession["FetcherSession"]
        AsyncStealthySession["AsyncStealthySession"]
        ProxyRotator["ProxyRotator"]
    end

    Request -- "sid" --> SessionManager
    SessionManager -- "get(sid)" --> FetcherSession
    SessionManager -- "get(sid)" --> AsyncStealthySession
    FetcherSession -- "proxy" --> ProxyRotator
    AsyncStealthySession -- "proxy" --> ProxyRotator
```
Sources: [scrapling/spiders/session.py:103-136](), [docs/spiders/proxy-blocking.md:46-64]()

### Per-Request Proxy Overrides

Individual requests can bypass the rotator by passing a specific proxy string via `proxy` in `Request` or `response.follow()` [docs/spiders/proxy-blocking.md:119-134]().

```python
async def parse(self, response: Response):
    # Uses session's ProxyRotator
    yield response.follow("/page", callback=self.parse_page)

    # Overrides proxy for this specific request
    yield response.follow(
        "/restricted",
        callback=self.parse_page,
        proxy="http://dedicated-proxy:8080"
    )
```
Sources: [docs/spiders/requests-responses.md:42-43](), [docs/spiders/proxy-blocking.md:119-134]()

---

## Blocked-Request Handling and Retries

Scrapling includes built-in detection and retry mechanisms for blocked or failed HTTP responses [docs/spiders/proxy-blocking.md:138-153]().

### Default Blocked Status Codes

The framework checks responses against `BLOCKED_CODES`, which includes standard error and anti-bot challenge statuses such as `401`, `403`, `407`, `429`, `444`, `500`, `502`, `503`, and `504` [tests/spiders/test_spider.py:151-164]().

### Retry Flow

```mermaid
sequenceDiagram
    participant Engine as CrawlerEngine
    participant Session as SessionManager
    participant Spider as Spider
    
    Engine->>Session: fetch(request)
    Session-->>Engine: Response
    Engine->>Spider: is_blocked(response)
    Spider-->>Engine: True
    Engine->>Spider: retry_blocked_request(request, response)
    Spider-->>Engine: Modified Request
    Engine->>Engine: Enqueue with dont_filter=True
```
Sources: [agent-skill/Scrapling-Skill/references/spiders/architecture.md:10-14](), [docs/spiders/proxy-blocking.md:138-153]()

### Custom Block Detection

Override `is_blocked()` in your `Spider` subclass to inspect body text or custom headers for bot detection signatures [docs/spiders/proxy-blocking.md:157-177]().

```python
class MySpider(Spider):
    name = "custom_block_spider"
    start_urls = ["https://example.com"]

    async def is_blocked(self, response: Response) -> bool:
        if response.status in {403, 429}:
            return True
        
        # Inspect body content for challenge pages
        body_text = response.body.decode("utf-8", errors="ignore")
        if "captcha" in body_text.lower() or "access denied" in body_text.lower():
            return True
            
        return False
```
Sources: [docs/spiders/proxy-blocking.md:157-177](), [tests/spiders/test_spider.py:151-164]()

---

# Page: Advanced Spider Features

# Advanced Spider Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-skill/Scrapling-Skill/references/spiders/advanced.md](agent-skill/Scrapling-Skill/references/spiders/advanced.md)
- [docs/locales/ar/spiders/advanced.md](docs/locales/ar/spiders/advanced.md)
- [docs/locales/de/spiders/advanced.md](docs/locales/de/spiders/advanced.md)
- [docs/locales/es/spiders/advanced.md](docs/locales/es/spiders/advanced.md)
- [docs/locales/fr/spiders/advanced.md](docs/locales/fr/spiders/advanced.md)
- [docs/locales/ja/spiders/advanced.md](docs/locales/ja/spiders/advanced.md)
- [docs/locales/ko/spiders/advanced.md](docs/locales/ko/spiders/advanced.md)
- [docs/locales/pt-BR/spiders/advanced.md](docs/locales/pt-BR/spiders/advanced.md)
- [docs/locales/ru/spiders/advanced.md](docs/locales/ru/spiders/advanced.md)
- [docs/locales/zh/spiders/advanced.md](docs/locales/zh/spiders/advanced.md)
- [docs/spiders/advanced.md](docs/spiders/advanced.md)
- [scrapling/spiders/cache.py](scrapling/spiders/cache.py)
- [scrapling/spiders/checkpoint.py](scrapling/spiders/checkpoint.py)
- [scrapling/spiders/engine.py](scrapling/spiders/engine.py)
- [scrapling/spiders/result.py](scrapling/spiders/result.py)
- [scrapling/spiders/spider.py](scrapling/spiders/spider.py)
- [scrapling/spiders/throttle.py](scrapling/spiders/throttle.py)
- [tests/spiders/test_cache.py](tests/spiders/test_cache.py)
- [tests/spiders/test_force_stop_checkpoint.py](tests/spiders/test_force_stop_checkpoint.py)
- [tests/spiders/test_throttle.py](tests/spiders/test_throttle.py)

</details>



This page documents sophisticated capabilities of Scrapling's Spider framework: concurrency control, AutoThrottle, checkpoint-based pause/resume, development caching, lifecycle hooks, statistics tracking, and real-time streaming. These features enable production-grade crawlers that handle long-running operations and graceful shutdowns.

---

## Concurrency Control

The spider system uses three class attributes to control crawling intensity. These are enforced by the `CrawlerEngine` class using `anyio.CapacityLimiter` instances [scrapling/spiders/engine.py:29-77]().

### Configuration Attributes

| Attribute | Default | Description |
|-----------|---------|-------------|
| `concurrent_requests` | `4` | Maximum global simultaneous requests [docs/spiders/advanced.md:22]() |
| `concurrent_requests_per_domain` | `0` | Maximum concurrent requests per domain (0 = no limit) [docs/spiders/advanced.md:23]() |
| `download_delay` | `0.0` | Seconds to wait before each request [docs/spiders/advanced.md:24]() |
| `robots_txt_obey` | `False` | Respect robots.txt directives [docs/spiders/advanced.md:25]() |

**Implementation Detail:** If `concurrent_requests_per_domain` is set, the engine creates a separate `CapacityLimiter` for every unique domain encountered via the `_rate_limiter` method [scrapling/spiders/engine.py:139-144]().

Title: Concurrency Limit Enforcement
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["Incoming Request"]
        GLOBAL["Global Concurrency Limit"]
        DOMAIN["Per-Domain Concurrency Limit"]
    end

    subgraph "Code Entity Space [scrapling/spiders/engine.py]"
        CR["CrawlerEngine._rate_limiter()"]
        GL["CrawlerEngine._global_limiter: CapacityLimiter"]
        DL["CrawlerEngine._domain_limiters: dict[str, CapacityLimiter]"]
    end

    REQ --> CR
    CR -->|Per-domain limit set| DL
    CR -->|No domain limit| GL
    DL --> DOMAIN
    GL --> GLOBAL
```
Sources: [docs/spiders/advanced.md:16-25](), [scrapling/spiders/engine.py:29-78](), [scrapling/spiders/engine.py:139-144]()

### Robots.txt Compliance
When `robots_txt_obey` is enabled, the `RobotsTxtManager` fetches and parses `robots.txt` [scrapling/spiders/robotstxt.py:10-41](). The engine resolves the effective delay in `_get_domain_delay` by taking the maximum of the spider's `download_delay` and any `Crawl-delay` or `Request-rate` directives found in the file [scrapling/spiders/engine.py:107-137]().

Sources: [docs/spiders/advanced.md:16-25](), [scrapling/spiders/engine.py:76-78](), [scrapling/spiders/engine.py:107-137](), [scrapling/spiders/robotstxt.py:10-64]()

---

## AutoThrottle

AutoThrottle replaces fixed delays by observing server latency and adjusting the delay per domain dynamically [scrapling/spiders/throttle.py:31-33]().

### Adaptive Logic
The `AutoThrottle` class calculates new delays based on the following rules:
- **Latency Tracking:** The delay moves toward `latency / target_concurrency` [scrapling/spiders/throttle.py:83-84]().
- **Target Concurrency:** Resolved as `autothrottle_target_concurrency` -> `concurrent_requests_per_domain` -> `1.0` [scrapling/spiders/engine.py:69-70]().
- **Blocking Backoff:** If a response is not "healthy" (non-2xx or flagged by `is_blocked`), the delay doubles by default (`BLOCK_BACKOFF_FACTOR = 2.0`) [scrapling/spiders/throttle.py:7-8](), [scrapling/spiders/throttle.py:86-90]().
- **Retry-After Support:** If the server provides a `Retry-After` header (numeric or HTTP-date), AutoThrottle uses that value instead of doubling, capped by `autothrottle_max_delay` [scrapling/spiders/throttle.py:10-28](), [scrapling/spiders/throttle.py:89-92]().

Sources: [scrapling/spiders/throttle.py:7-97](), [scrapling/spiders/engine.py:65-75](), [docs/spiders/advanced.md:51-100]()

---

## Checkpoint System (Pause & Resume)

The checkpoint system enables spiders to save their state to disk and resume later. It is activated by providing a `crawldir` to the spider constructor [docs/spiders/advanced.md:105-115]().

### Data Persistence
The `CheckpointManager` handles atomic serialization of `CheckpointData` using `pickle` [scrapling/spiders/checkpoint.py:23-61](). 
- **Saved State:** Includes the list of pending `Request` objects and the set of seen request fingerprints [scrapling/spiders/checkpoint.py:15-21]().
- **Atomic Writes:** Data is first written to a `.tmp` file and then renamed to `checkpoint.pkl` using `replace()` to prevent corruption [scrapling/spiders/checkpoint.py:43-54]().

### Graceful Shutdown Flow
Scrapling handles `SIGINT` (Ctrl+C) to ensure data is not lost. The engine tracks this via `_pause_requested` and `_force_stop` flags [scrapling/spiders/engine.py:91-94]().

| Action | Result |
|--------|--------|
| **First Ctrl+C** | Sets `_pause_requested`. The engine stops dispatching new requests and waits for in-flight tasks to finish before saving the checkpoint [scrapling/spiders/engine.py:228-243]() |
| **Second Ctrl+C** | Sets `_force_stop`. The engine saves the checkpoint immediately and cancels active task scopes to exit fast without losing progress [scrapling/spiders/engine.py:245-256]() |

Sources: [scrapling/spiders/checkpoint.py:1-90](), [scrapling/spiders/engine.py:89-94](), [scrapling/spiders/engine.py:228-256](), [tests/spiders/test_force_stop_checkpoint.py:131-164]()

---

## Development Mode and Caching

Development mode allows iterating on parsing logic without repeated network requests by replaying previous responses stored on disk [scrapling/spiders/spider.py:78-81]().

### Behavior
When `development_mode = True`, the `ResponseCacheManager` intercepts requests in the engine [scrapling/spiders/engine.py:58-63]().
1. **Cache Key:** Requests are keyed by their fingerprint, calculated by `Request.update_fingerprint()` [scrapling/spiders/request.py:71-124]().
2. **Storage:** Responses are saved as JSON files in the `development_cache_dir`. The body is base64-encoded to preserve binary data integrity [scrapling/spiders/cache.py:13-72]().
3. **Bypass:** On a cache hit, the engine skips the fetcher and `download_delay`, returning the cached response directly to the callback [scrapling/spiders/engine.py:58-63]().

Sources: [scrapling/spiders/spider.py:78-81](), [scrapling/spiders/engine.py:58-63](), [scrapling/spiders/request.py:71-124](), [scrapling/spiders/cache.py:13-72]()

---

## Lifecycle Hooks

The `Spider` class defines hooks that the `CrawlerEngine` invokes during different phases of the crawl [scrapling/spiders/spider.py:178-208]().

### Hook Reference

| Hook | Invocation Point |
|------|------------------|
| `on_start(resuming)` | Called by `engine.crawl()` before the main loop starts. `resuming` is True if a checkpoint was loaded [scrapling/spiders/engine.py:209-212]() |
| `on_scraped_item(item)` | Called for every dictionary yielded by a callback. If it returns `None`, the item is dropped [scrapling/spiders/engine.py:167-168]() |
| `on_error(request, error)` | Called when a request fails or a callback raises an exception [scrapling/spiders/engine.py:193-195]() |
| `on_close()` | Called after the crawl finishes or is paused, but before the engine exits [scrapling/spiders/engine.py:258]() |

Sources: [scrapling/spiders/spider.py:178-208](), [scrapling/spiders/engine.py:167-258]()

---

## Statistics and Results

The engine tracks metrics in a `CrawlStats` dataclass, providing a comprehensive overview of performance and health [scrapling/spiders/result.py:121-147]().

### System Metrics vs. Code Entities

The following diagram maps high-level metrics to the internal `CrawlStats` attributes and the logic that updates them in `CrawlerEngine`.

Title: Statistics Data Flow
```mermaid
graph TD
    subgraph "CrawlerEngine Logic [scrapling/spiders/engine.py]"
        REQ["_process_request()"]
        CB["_run_callbacks()"]
        ROB["_is_domain_allowed()"]
    end

    subgraph "Spider Components"
        LOG["LogCounterHandler [scrapling/spiders/spider.py]"]
    end

    subgraph "CrawlStats Entity [scrapling/spiders/result.py]"
        RC["requests_count"]
        IS["items_scraped"]
        ID["items_dropped"]
        OR["offsite_requests_count"]
        RD["robots_disallowed_count"]
        LLC["log_levels_counter"]
    end

    REQ -->|Success/Fail| RC
    CB -->|Yield dict| IS
    CB -->|on_scraped_item returns None| ID
    CB -->|Request not in allowed_domains| OR
    REQ -->|Robots.txt Disallow| RD
    LOG -->|emit()| LLC
```
Sources: [scrapling/spiders/result.py:121-182](), [scrapling/spiders/engine.py:160-170](), [scrapling/spiders/spider.py:21-56]()

---

## Streaming Mode

For real-time processing, `Spider.stream()` uses `anyio` memory streams to yield items as they are scraped [scrapling/spiders/spider.py:263-293]().

### Implementation
1. `Spider.stream()` creates a task group and a memory object stream via `create_memory_object_stream` [scrapling/spiders/spider.py:278-280]().
2. The `CrawlerEngine` receives the `item_stream` and sends processed items into it inside `_run_callbacks` if active [scrapling/spiders/engine.py:171-172]().
3. The generator iterates over this stream until the crawl finishes and the stream is closed [scrapling/spiders/spider.py:285-291]().

Title: Streaming Architecture
```mermaid
sequenceDiagram
    participant U as User Code
    participant S as Spider.stream() [scrapling/spiders/spider.py]
    participant E as CrawlerEngine [scrapling/spiders/engine.py]
    participant M as MemoryObjectStream [anyio]

    U->>S: Iterate over stream
    S->>E: Initialize with _item_stream
    loop Crawl Loop
        E->>E: Process Response
        E->>M: send(processed_result)
        M-->>S: receive()
        S-->>U: yield item
    end
    E->>M: Close stream (EndOfStream)
    S->>U: Stop Iteration
```
Sources: [scrapling/spiders/spider.py:263-293](), [scrapling/spiders/engine.py:85-86](), [scrapling/spiders/engine.py:171-174]()

---

# Page: Spider Templates and Link Extraction

# Spider Templates and Link Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-skill/Scrapling-Skill/references/building-rag-systems.md](agent-skill/Scrapling-Skill/references/building-rag-systems.md)
- [agent-skill/Scrapling-Skill/references/spiders/generic-templates.md](agent-skill/Scrapling-Skill/references/spiders/generic-templates.md)
- [agent-skill/Scrapling-Skill/references/spiders/platform-templates.md](agent-skill/Scrapling-Skill/references/spiders/platform-templates.md)
- [docs/ai/building-rag-systems.md](docs/ai/building-rag-systems.md)
- [docs/spiders/generic-templates.md](docs/spiders/generic-templates.md)
- [docs/spiders/platform-templates.md](docs/spiders/platform-templates.md)
- [scrapling/spiders/__init__.py](scrapling/spiders/__init__.py)
- [scrapling/spiders/links.py](scrapling/spiders/links.py)
- [scrapling/spiders/robotstxt.py](scrapling/spiders/robotstxt.py)
- [scrapling/spiders/templates/__init__.py](scrapling/spiders/templates/__init__.py)
- [scrapling/spiders/templates/crawler.py](scrapling/spiders/templates/crawler.py)
- [scrapling/spiders/templates/feed.py](scrapling/spiders/templates/feed.py)
- [scrapling/spiders/templates/shopify.py](scrapling/spiders/templates/shopify.py)
- [scrapling/spiders/templates/site_to_markdown.py](scrapling/spiders/templates/site_to_markdown.py)
- [scrapling/spiders/templates/sitemap.py](scrapling/spiders/templates/sitemap.py)
- [tests/spiders/test_engine.py](tests/spiders/test_engine.py)
- [tests/spiders/test_feed.py](tests/spiders/test_feed.py)
- [tests/spiders/test_links.py](tests/spiders/test_links.py)
- [tests/spiders/test_robotstxt.py](tests/spiders/test_robotstxt.py)
- [tests/spiders/test_shopify.py](tests/spiders/test_shopify.py)
- [tests/spiders/test_site_to_markdown.py](tests/spiders/test_site_to_markdown.py)
- [tests/spiders/test_sitemap.py](tests/spiders/test_sitemap.py)
- [tests/spiders/test_templates.py](tests/spiders/test_templates.py)

</details>



Scrapling provides high-level spider templates to automate common crawling patterns, such as following links based on regex patterns, discovering URLs via sitemaps, or scraping specific e-commerce platforms like Shopify. These templates leverage the `LinkExtractor` utility to handle the complexities of URL discovery, filtering, and normalization.

## LinkExtractor

The `LinkExtractor` is the core utility for discovering and filtering URLs within the Scrapling framework. It can be used independently within a standard `Spider` or as a component of `CrawlRule` objects in template-based spiders [scrapling/spiders/__init__.py:7-7]().

### URL Discovery and Scoping
`LinkExtractor` searches for specific HTML tags and attributes (defaulting to `<a>` and `<area>` tags with `href` attributes) [scrapling/spiders/links.py:216-216](). It supports scoping extraction to specific DOM regions using CSS or XPath selectors [scrapling/spiders/links.py:229-234]().

### Filtering Logic
The extractor applies several layers of filtering in a specific order:
1.  **Scheme Filtering**: Only `http`, `https`, and `file` schemes are kept by default; `mailto:` or `javascript:` links are dropped [scrapling/spiders/links.py:28-28]().
2.  **Extension Filtering**: Files matching `IGNORED_EXTENSIONS` (e.g., `.pdf`, `.zip`, `.png`, `.mp4`) are excluded by default to avoid downloading binary assets [scrapling/spiders/links.py:31-129]().
3.  **Domain Filtering**: Links can be restricted to specific domains (`allow_domains`) or explicitly denied (`deny_domains`). This matches the exact host or any subdomain [scrapling/spiders/links.py:198-199]().
4.  **Regex Filtering**: The `allow` and `deny` parameters accept patterns to include or exclude specific URL paths [scrapling/spiders/links.py:196-197]().

### Normalization (Canonicalization)
By default, `LinkExtractor` canonicalizes URLs to ensure deduplication:
*   Sorting query parameters alphabetically [scrapling/spiders/links.py:218-218]().
*   Dropping URL fragments (unless `keep_fragment=True`) [scrapling/spiders/links.py:219-219]().
*   Stripping whitespace and converting relative URLs to absolute URLs using the response URL [scrapling/spiders/links.py:218-219]().

Sources: [scrapling/spiders/links.py:27-237](), [tests/spiders/test_links.py:40-179]()

---

## CrawlSpider and CrawlRule

`CrawlSpider` is a template designed for automated link-following. It relies on a list of `CrawlRule` objects returned by the `rules()` method [scrapling/spiders/templates/crawler.py:60-62]().

### Implementation Detail
The `CrawlSpider.parse` method iterates through the defined rules for every response. For each rule, it uses the associated `LinkExtractor` to find matching URLs and yields new `Request` objects using `response.follow()` [scrapling/spiders/templates/crawler.py:64-72]().

### CrawlRule Configuration
| Parameter | Role |
| :--- | :--- |
| `link_extractor` | An instance of `LinkExtractor` defining which links to follow [scrapling/spiders/templates/crawler.py:46](). |
| `callback` | The spider method to handle the response of the followed link. If `None`, it falls back to the original request's callback (usually `parse`) [scrapling/spiders/templates/crawler.py:47](). |
| `priority` | Integer to override the priority of the generated requests [scrapling/spiders/templates/crawler.py:48](). |
| `process_request` | A callable `(request, response) -> request` to mutate the request (e.g., add headers) before dispatching [scrapling/spiders/templates/crawler.py:49](). |

### Data Flow: CrawlSpider Request Generation
The following diagram illustrates how `CrawlSpider` processes a response to generate new crawl requests, bridging natural language intent to code entities.

"CrawlSpider Logic Flow"
```mermaid
graph TD
    subgraph "Code Entity Space"
        R["Response Object"] --> CS["CrawlSpider.parse()"]
        CS --> RULES["rules()"]
        RULES --> RULE["CrawlRule"]
        RULE --> LE["LinkExtractor.extract(response)"]
        LE --> LOOP["For each URL"]
        LOOP --> FOLLOW["response.follow(url, callback)"]
        FOLLOW --> PROC["process_request(req, response)"]
        PROC --> YIELD["Yield Request"]
    end

    subgraph "Natural Language Space"
        NP1["Input Page"] --> NP2["Engine Dispatch"]
        NP2 --> NP3["Find Rules"]
        NP3 --> NP4["Match Links"]
        NP4 --> NP5["Transform Request"]
        NP5 --> NP6["Next Crawl Step"]
    end
```
Sources: [scrapling/spiders/templates/crawler.py:23-72](), [tests/spiders/test_templates.py:54-194]()

---

## SitemapSpider

`SitemapSpider` automates URL discovery by parsing XML sitemaps or `robots.txt` files [scrapling/spiders/templates/sitemap.py:43-49]().

### Sitemap Processing Features
*   **Automatic Decompression**: Handles gzipped sitemaps (`.xml.gz`) or those served with gzip content-type using the `_decompress` utility [scrapling/spiders/templates/sitemap.py:111-114]().
*   **Sitemap Indexes**: Automatically descends into `<sitemapindex>` files to find child sitemaps [scrapling/spiders/templates/sitemap.py:123-131]().
*   **Robots.txt Integration**: If a `robots.txt` URL is provided in `sitemap_urls`, the spider uses the `Protego` parser to extract all `Sitemap:` directives [scrapling/spiders/templates/sitemap.py:78-86, 139-146]().
*   **Alternate Links**: Set `sitemap_alternate_links = True` to dispatch `<xhtml:link rel="alternate" hreflang="...">` URLs through rules [scrapling/spiders/templates/sitemap.py:59-59, 98-102]().

### URL Dispatching
Unlike `CrawlSpider`, which extracts links from HTML, `SitemapSpider` extracts URLs from XML. It then uses `LinkExtractor.matches(url)` to determine which `CrawlRule` applies to a given sitemap entry [scrapling/spiders/templates/sitemap.py:165-176](). If `rules()` is empty, all URLs are passed to the default `parse` method [scrapling/spiders/templates/sitemap.py:166-167]().

### Data Flow: Sitemap Discovery and Dispatch
The diagram below shows the internal handling of sitemap files and the transition to rule-based dispatching.

"SitemapSpider Internal Data Flow"
```mermaid
graph TD
    subgraph "Code Entity Space"
        SR["SitemapSpider.start_requests()"] --> SU["sitemap_urls"]
        SU --> PS["_parse_sitemap(response)"]
        PS --> RB["_robots_body()"]
        PS --> SMB["_sm_body()"]
        SMB --> DC["_decompress()"]
        DC --> XML["etree.fromstring()"]
        XML --> SMR["SitemapResult"]
        SMR --> DISP["_dispatch(url, rules)"]
        DISP --> MATCH["LinkExtractor.matches(url)"]
        MATCH --> REQ["Yield Request"]
    end

    subgraph "Natural Language Space"
        NL1["Seed URLs"] --> NL2["Fetch Sitemap"]
        NL2 --> NL3["Decompress/Parse XML"]
        NL3 --> NL4["Identify Links"]
        NL4 --> NL5["Apply CrawlRules"]
        NL5 --> NL6["Queue Requests"]
    end
```
Sources: [scrapling/spiders/templates/sitemap.py:31-176](), [tests/spiders/test_sitemap.py:71-190]()

---

## Feed Spiders (XML and CSV)

Scrapling includes specialized templates for iterating over data feeds.

### XMLFeedSpider
`XMLFeedSpider` iterates over nodes in an XML feed (RSS, Atom, etc.). It strips namespaces from nodes to simplify selection via `node.findtext()` or `node.xpath()` [scrapling/spiders/templates/feed.py:32-43]().
*   **`itertag`**: The node name to iterate over (default: `"item"`) [scrapling/spiders/templates/feed.py:45]().
*   **`parse_node()`**: The method to override for processing each `lxml` element [scrapling/spiders/templates/feed.py:67-71]().

### CSVFeedSpider
`CSVFeedSpider` iterates over rows in a CSV file, providing each row as a dictionary [scrapling/spiders/templates/feed.py:106-114]().
*   **`delimiter` / `quotechar`**: Configurable CSV parsing parameters [scrapling/spiders/templates/feed.py:116-117]().
*   **`headers`**: Optional list of column names; if `None`, the first row is used [scrapling/spiders/templates/feed.py:118]().

Sources: [scrapling/spiders/templates/feed.py:32-140](), [scrapling/spiders/templates/__init__.py:4-4]()

---

## ShopifySpider

`ShopifySpider` is a platform-specific template designed to extract product data from Shopify-powered stores using their internal JSON API (`/collections.json` and `/products.json`) [scrapling/spiders/templates/shopify.py:25-29]().

### Extraction Workflow
1.  **Collection Discovery**: Pages through `https://<store>/collections.json` (up to 250 collections per page) [scrapling/spiders/templates/shopify.py:48-52]().
2.  **Product Discovery**: For every collection, it pages through `/collections/<handle>/products.json` [scrapling/spiders/templates/shopify.py:54-63]().
3.  **Data Normalization**: Yields one item per product variant, automatically deduplicating variants that appear in multiple collections [scrapling/spiders/templates/shopify.py:72-77]().

### Default Item Structure
The spider automatically populates fields such as `name`, `price`, `brand`, `sku`, `stock`, and `image_url` from the Shopify JSON response [scrapling/spiders/templates/shopify.py:78-94](). Users can customize this by overriding the `_process_product()` method [scrapling/spiders/templates/shopify.py:72-94]().

Sources: [scrapling/spiders/templates/shopify.py:25-112](), [tests/spiders/test_shopify.py:108-193]()

---

## SiteToMarkdownSpider

`SiteToMarkdownSpider` is a specialized `CrawlSpider` designed for converting entire websites or parts of them into clean, LLM-ready Markdown format [scrapling/spiders/templates/site_to_markdown.py:30-32](). This is particularly useful for building RAG (Retrieval Augmented Generation) systems.

### Key Features
*   **Markdown Conversion**: Uses `response.markdown()` to convert HTML content to Markdown [scrapling/spiders/templates/site_to_markdown.py:72-73]().
*   **Content Scoping**: Allows specifying a `css_selector` to convert only matching elements or `main_content_only` to focus on the `<body>` tag [scrapling/spiders/templates/site_to_markdown.py:45-46]().
*   **Output to Files**: If `output_dir` is set, each converted page is written to a Markdown file, with filenames derived from the URL and made unique to prevent collisions [scrapling/spiders/templates/site_to_markdown.py:48-48, 78-84]().
*   **Page Limit**: `max_pages` can be set to limit the number of pages converted [scrapling/spiders/templates/site_to_markdown.py:49-50, 66-68]().
*   **Domain Restriction**: Requires `allowed_domains` to be set to ensure the crawl stays within the target website(s) [scrapling/spiders/templates/site_to_markdown.py:53-56]().

### Data Flow: SiteToMarkdownSpider
The diagram below illustrates how `SiteToMarkdownSpider` processes pages and generates Markdown output.

"SiteToMarkdownSpider Data Flow"
```mermaid
graph TD
    subgraph "Code Entity Space"
        START["SiteToMarkdownSpider.start_requests()"] --> REQ_URL["Request(start_url)"]
        REQ_URL --> PARSE["SiteToMarkdownSpider.parse(response)"]
        PARSE --> CHECK_MAX_PAGES["max_pages check"]
        CHECK_MAX_PAGES -- "If limit reached" --> RETURN["Return"]
        CHECK_MAX_PAGES -- "If within limit" --> INCREMENT_COUNT["_page_count++"]
        INCREMENT_COUNT --> YIELD_ITEM["Yield {url, title, markdown}"]
        YIELD_ITEM --> ON_SCRAPED["on_scraped_item(item)"]
        ON_SCRAPED -- "If output_dir set" --> WRITE_FILE["Write to .md file"]
        YIELD_ITEM --> SUPER_PARSE["super().parse(response)"]
        SUPER_PARSE --> CRAWL_RULES["CrawlRule (LinkExtractor)"]
        CRAWL_RULES --> NEW_REQUESTS["Yield new Request"]
    end

    subgraph "Natural Language Space"
        M1["Initial Request"] --> M2["Fetch Page"]
        M2 --> M3["Check Page Limit"]
        M3 --> M4["Convert to Markdown"]
        M4 --> M5["Save to File (Optional)"]
        M4 --> M6["Extract Links for Next Pages"]
        M6 --> M7["Queue New Requests"]
    end
```
Sources: [scrapling/spiders/templates/site_to_markdown.py:30-93](), [scrapling/spiders/__init__.py:15-15]()

---

## Technical Summary of Templates

| Feature | CrawlSpider | SitemapSpider | ShopifySpider | SiteToMarkdownSpider |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Source** | HTML Body (`<a>`, `<area>`) | XML Sitemaps / `robots.txt` | JSON API Endpoints | HTML Body |
| **Discovery Method** | `LinkExtractor.extract()` | XML Parsing + `matches()` | JSON Pagination | `LinkExtractor.extract()` |
| **Rule System** | `rules()` (`CrawlRule`) | `rules()` (`CrawlRule`) | N/A (Platform Logic) | `rules()` (`CrawlRule`) |
| **Output** | Requests | Requests | Dict (Product Variants) | Dict (Page Markdown) |
| **Best For** | General Web Crawling | Discovery via SEO metadata | Shopify E-commerce | RAG/LLM Data Ingestion |

Sources: [scrapling/spiders/templates/crawler.py:60-72](), [scrapling/spiders/templates/sitemap.py:43-49](), [scrapling/spiders/templates/shopify.py:25-29](), [scrapling/spiders/templates/site_to_markdown.py:30-32]()

---

# Page: Scrapy Integration

# Scrapy Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-skill/Scrapling-Skill/references/fetching/choosing.md](agent-skill/Scrapling-Skill/references/fetching/choosing.md)
- [agent-skill/Scrapling-Skill/references/integrations/scrapy.md](agent-skill/Scrapling-Skill/references/integrations/scrapy.md)
- [agent-skill/Scrapling-Skill/references/parsing/main_classes.md](agent-skill/Scrapling-Skill/references/parsing/main_classes.md)
- [docs/integrations/scrapy.md](docs/integrations/scrapy.md)
- [scrapling/integrations/__init__.py](scrapling/integrations/__init__.py)
- [scrapling/integrations/scrapy.py](scrapling/integrations/scrapy.py)
- [tests/fetchers/async/test_stealth.py](tests/fetchers/async/test_stealth.py)
- [tests/fetchers/sync/test_stealth.py](tests/fetchers/sync/test_stealth.py)
- [tests/integrations/__init__.py](tests/integrations/__init__.py)
- [tests/integrations/test_scrapy.py](tests/integrations/test_scrapy.py)

</details>



If you have an existing Scrapy project, you don't need to rewrite it to enjoy Scrapling's parsing API. The Scrapy integration converts Scrapy responses to Scrapling `Response` objects right inside your spider callbacks, so Scrapy keeps handling the crawling while Scrapling handles the parsing [docs/integrations/scrapy.md:3-3]().

!!! note "Installation"

    This integration works with the default Scrapling installation (`pip install scrapling`), no extras needed. It only requires Scrapy to be installed, which you already have in a Scrapy project [docs/integrations/scrapy.md:5-7]().

Sources: [docs/integrations/scrapy.md:3-7]()

## Usage

Put the `scrapling_response` decorator on any spider callback, and the `response` argument it receives becomes a Scrapling `Response` [docs/integrations/scrapy.md:11-12]():

```python
import scrapy
from scrapling.integrations.scrapy import scrapling_response


class QuotesSpider(scrapy.Spider):
    name = "quotes"
    start_urls = ["https://quotes.toscrape.com"]

    @scrapling_response
    def parse(self, response):  # `response` is now a Scrapling Response
        first_quote = response.find_by_text("The world as we have created it", partial=True)
        for quote in [first_quote, *first_quote.find_similar()]:
            card = quote.parent
            yield {
                "text": quote.get_all_text(strip=True),
                "author": card.find("small", class_="author").text,
                "tags": [tag.text for tag in card.find_all("a", class_="tag")],
            }
        next_page = response.css("li.next a::attr(href)").get()
        if next_page:
            yield scrapy.Request(response.urljoin(next_page), callback=self.parse)
```
Sources: [docs/integrations/scrapy.md:14-39]()

The decorator works on all the callback kinds Scrapy supports: regular functions, generators, coroutines, and async generators. The wrapper keeps the callback's kind, name, and docstring, so Scrapy's callback introspection and contracts keep working [docs/integrations/scrapy.md:42-42]().

You can also pass [Selector](../parsing/main_classes.md#selector) configuration to the decorator, and it will be forwarded to the generated `Response` [docs/integrations/scrapy.md:44-44]():

```python
    @scrapling_response(adaptive=True, keep_comments=True)
    def parse_product(self, response):
        ...
```
Sources: [docs/integrations/scrapy.md:43-50]()

If you have a Scrapy response at hand outside a callback (middlewares, pipelines, and so on), use the converter directly [docs/integrations/scrapy.md:52-52]():

```python
from scrapling.integrations.scrapy import convert_response

scrapling_response = convert_response(scrapy_response, keep_comments=False)
```
Sources: [docs/integrations/scrapy.md:55-58]()

## Core Components

The integration consists of two primary utilities located in `scrapling/integrations/scrapy.py`:
1.  **`convert_response`**: A utility function that transforms a native Scrapy response into a Scrapling `Response` object [scrapling/integrations/scrapy.py:24-33]().
2.  **`scrapling_response`**: A decorator for Scrapy spider callbacks that automates the conversion process [scrapling/integrations/scrapy.py:59-81]().

### Data Flow: Scrapy to Scrapling Conversion

The conversion process maps Scrapy's internal response attributes to Scrapling's unified `Response` interface. This includes handling edge cases like binary responses (which lack an encoding attribute) and parsing cookies from raw headers to avoid corruption from comma-joining [scrapling/integrations/scrapy.py:35-56]().

**Entity Mapping: Scrapy Integration**

```mermaid
graph TD
    subgraph "ScrapyContext"
        SR["scrapy.http.Response"]
        SQ["scrapy.http.Request"]
    end

    subgraph "ScraplingIntegrationLogic"
        CR["convert_response()"]
        SRD["@scrapling_response"]
        ST["StatusText.get()"]
    end

    subgraph "ScraplingContext"
        R["scrapling.engines.toolbelt.custom.Response"]
    end

    SR --> CR
    SQ -->| "provides headers/method" | CR
    CR -->| "uses" | ST
    CR --> R
    SRD -->| "wraps callback & calls" | CR
```
Sources: [scrapling/integrations/scrapy.py:24-56](), [scrapling/integrations/scrapy.py:85-90](), [scrapling/engines/toolbelt/custom.py:12-12]()

## The `scrapling_response` Decorator

The `@scrapling_response` decorator is the primary interface for spider integration. It identifies the Scrapy response object within the callback arguments (whether passed positionally or as a keyword argument) and replaces it with a Scrapling `Response` [scrapling/integrations/scrapy.py:85-96]().

### Supported Callback Types
The decorator is designed to be transparent to Scrapy's engine. It uses `functools.wraps` and inspection utilities to ensure the wrapped function maintains its original identity (name, docstring) and "kind" (sync, async, generator), which is critical for Scrapy's callback introspection [scrapling/integrations/scrapy.py:99-134]().

| Callback Type | Wrapper Implementation | Source |
| :--- | :--- | :--- |
| **Async Generator** | `async_gen_wrapper` (uses `async for ... yield`) | [scrapling/integrations/scrapy.py:104-109]() |
| **Coroutine** | `async_wrapper` (uses `await`) | [scrapling/integrations/scrapy.py:114-118]() |
| **Generator** | `gen_wrapper` (uses `yield from`) | [scrapling/integrations/scrapy.py:123-127]() |
| **Regular Function** | `wrapper` (direct return) | [scrapling/integrations/scrapy.py:130-132]() |

Sources: [scrapling/integrations/scrapy.py:99-134]()

### Parameterized Configuration
The decorator accepts keyword arguments that are passed directly to the Scrapling `Response` constructor. This allows enabling features like adaptive parsing or keeping HTML comments on a per-callback basis [scrapling/integrations/scrapy.py:77-83]().

```python
@scrapling_response(adaptive=True, keep_comments=True)
def parse_product(self, response):
    # response is a Scrapling Response with adaptive mode enabled
    ...
```
Sources: [scrapling/integrations/scrapy.py:77-83]()

## The `convert_response` Function

For scenarios where a response needs conversion outside of a standard spider callback—such as in Scrapy Middlewares or Pipelines—the `convert_response` function can be used directly [scrapling/integrations/scrapy.py:24-27]().

### Implementation Details
*   **Header Handling**: Scrapy's `headers.to_unicode_dict()` joins duplicate headers with commas. To prevent corrupting `Set-Cookie` headers (which often contain commas in expiry dates), `convert_response` manually parses cookies from the raw header list [scrapling/integrations/scrapy.py:38-42]().
*   **Metadata Persistence**: The Scrapy `response.meta` dictionary is shallow-copied into the Scrapling `Response`. This ensures that data from other Scrapy extensions (like `scrapy-playwright`'s page object) remains accessible [scrapling/integrations/scrapy.py:54-54](), [docs/integrations/scrapy.md:63-63]().
*   **Status Reasoning**: Since Scrapy responses do not always include a status text, Scrapling uses its internal `StatusText` utility to populate the `reason` field [scrapling/integrations/scrapy.py:48-48]().

**Logic Flow: Argument Conversion in `_convert_arguments`**

```mermaid
flowchart TD
    Start["CallWrappedCallback"] --> CheckPos["IteratePositionalArgs"]
    CheckPos -->| "Is ScrapyResponse?" | ConvPos["Call convert_response()"]
    ConvPos --> Execute["ExecuteOriginalFunction"]
    
    CheckPos -->| "No Match" | CheckKW["IterateKeywordArgs"]
    CheckKW -->| "Is ScrapyResponse?" | ConvKW["Call convert_response()"]
    ConvKW --> Execute
    
    CheckKW -->| "No Match" | Error["Raise TypeError: No Scrapy response found"]
```
Sources: [scrapling/integrations/scrapy.py:24-56](), [scrapling/integrations/scrapy.py:85-97]()

## Notes

*   Yield `scrapy.Request(response.urljoin(href))` for the next pages as in the example above. Scrapling's `Response.follow()` method builds requests for Scrapling's spider system, which Scrapy doesn't understand [docs/integrations/scrapy.md:62-62]().
*   The response's `meta` dictionary is shallow-copied, so objects stored by other middlewares stay reachable. For example, with `scrapy-playwright`, the page is still at `response.meta["playwright_page"]` [docs/integrations/scrapy.md:63-63]().
*   Cookies are parsed from the raw `Set-Cookie` headers into the response's `cookies` dictionary [docs/integrations/scrapy.md:64-64]().

Sources: [docs/integrations/scrapy.md:60-64](), [scrapling/integrations/scrapy.py:1-134](), [tests/integrations/test_scrapy.py:38-182]()

---

# Page: Politeness: AutoThrottle, robots.txt, and Caching

# Politeness: AutoThrottle, robots.txt, and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/spiders/cache.py](scrapling/spiders/cache.py)
- [scrapling/spiders/checkpoint.py](scrapling/spiders/checkpoint.py)
- [scrapling/spiders/engine.py](scrapling/spiders/engine.py)
- [scrapling/spiders/result.py](scrapling/spiders/result.py)
- [scrapling/spiders/robotstxt.py](scrapling/spiders/robotstxt.py)
- [scrapling/spiders/spider.py](scrapling/spiders/spider.py)
- [scrapling/spiders/templates/feed.py](scrapling/spiders/templates/feed.py)
- [scrapling/spiders/templates/sitemap.py](scrapling/spiders/templates/sitemap.py)
- [scrapling/spiders/throttle.py](scrapling/spiders/throttle.py)
- [tests/spiders/test_cache.py](tests/spiders/test_cache.py)
- [tests/spiders/test_engine.py](tests/spiders/test_engine.py)
- [tests/spiders/test_feed.py](tests/spiders/test_feed.py)
- [tests/spiders/test_force_stop_checkpoint.py](tests/spiders/test_force_stop_checkpoint.py)
- [tests/spiders/test_robotstxt.py](tests/spiders/test_robotstxt.py)
- [tests/spiders/test_sitemap.py](tests/spiders/test_sitemap.py)
- [tests/spiders/test_templates.py](tests/spiders/test_templates.py)
- [tests/spiders/test_throttle.py](tests/spiders/test_throttle.py)

</details>



This section details the implementation of politeness features in Scrapling's spider framework (`scrapling/spiders`). It covers three crucial mechanisms that ensure spiders behave courteously when crawling web domains: per-domain adaptive throttling of download delays (`AutoThrottle`), respecting website `robots.txt` rules via `RobotsTxtManager`, and the response caching system (`ResponseCacheManager`) that aids development by replaying stored responses.

---

## 1. AutoThrottle: Adaptive Per-Domain Delay Management

To avoid overloading or being banned by websites, Scrapling supports an **AutoThrottle** mechanism that adaptively adjusts the per-domain delay between requests based on observed server response latency and blocking signals.

### Overview

- The `AutoThrottle` class tracks delays per domain, aiming for a target concurrency.
- The delay starts from a configured `autothrottle_start_delay` and is capped at `autothrottle_max_delay` [scrapling/spiders/spider.py:89-94]().
- When a response indicates blocking, the delay is doubled or honors `Retry-After` headers.
- The spider's `concurrent_requests_per_domain` serves as the target concurrency [scrapling/spiders/engine.py:65-75]().

Sources: `scrapling/spiders/engine.py:65-75` [scrapling/spiders/spider.py:89-94](), `tests/spiders/test_throttle.py`

### Code Entity Mapping Diagram
```mermaid
flowchart TD
    SpiderConfig["Spider (scrapling/spiders/spider.py)"] -->|Configures| Engine["CrawlerEngine (scrapling/spiders/engine.py)"]
    Engine -->|Instantiates| Throttle["AutoThrottle (scrapling/spiders/throttle.py)"]
    Throttle -->|Updates per-domain delay| Scheduler["Scheduler (scrapling/spiders/scheduler.py)"]
```
Sources: `scrapling/spiders/spider.py:65-105` [scrapling/spiders/engine.py:65-75]()

---

## 2. robots.txt Management: Obeying Crawl Permissions and Rate Limits

Scrapling incorporates `RobotsTxtManager` to respect the `robots.txt` protocol for web crawling politeness by fetching, parsing, caching, and enforcing rules from host domains.

### Overview

- `RobotsTxtManager` lazily fetches `robots.txt` files on demand using an injected fetch function [scrapling/spiders/robotstxt.py:10-48]().
- Uses the `Protego` parser library to inspect `Disallow`, `Allow`, `Crawl-delay`, and `Request-rate` rules [scrapling/spiders/robotstxt.py:4-67]().
- Caches the parser instance per domain [scrapling/spiders/robotstxt.py:15-22]().
- Exposes async methods `can_fetch(url, sid)` and `get_delay_directives(url, sid)` [scrapling/spiders/robotstxt.py:50-71]().

Sources: `scrapling/spiders/robotstxt.py:10-85` [tests/spiders/test_robotstxt.py:1-190]()

### Robots.txt Resolution Flow
```mermaid
flowchart TD
    Req["Request(url)"] --> CheckRobots["RobotsTxtManager.can_fetch(url, sid)"]
    CheckRobots --> LookupCache["Check domain parser cache"]
    LookupCache -- "Miss" --> FetchRobots["Fetch /robots.txt via SessionManager"]
    FetchRobots --> ParseProtego["Protego.parse(content)"]
    ParseProtego --> StoreCache["Store in _cache"]
    StoreCache --> Decision["Return boolean can_fetch"]
    LookupCache -- "Hit" --> Decision
```
Sources: `scrapling/spiders/robotstxt.py:17-57` [scrapling/spiders/engine.py:49-56]()

---

## 3. Development Response Cache: Caching HTTP Responses for Replay

Scrapling maintains `ResponseCacheManager` to cache HTTP responses to disk during iterative development (`development_mode`), keyed by request fingerprint [tests/spiders/test_cache.py:1-14]().

### Overview

- Stores serialized JSON files per response fingerprint using `orjson` [scrapling/spiders/result.py:12]().
- Preserves response metadata, headers, and cookies polymorphically (supporting both flat dicts and tuple-form browser cookies) [tests/spiders/test_cache.py:57-115]().
- Provides atomic file replacement via `.tmp` temporary files to prevent corruption [scrapling/spiders/cache.py:46-54]().

Sources: `tests/spiders/test_cache.py:1-177` [scrapling/spiders/engine.py:58-63]()

---

## 4. Integration in Crawler Engine and Spider Framework

The politeness features are integrated cohesively into `CrawlerEngine` and the spider execution lifecycle [scrapling/spiders/engine.py:29-84]().

```mermaid
classDiagram
    class CrawlerEngine {
        +spider Spider
        +session_manager SessionManager
        +_robots_manager RobotsTxtManager
        +_cache_manager ResponseCacheManager
        +_autothrottle AutoThrottle
        +_get_domain_delay(request)
        +_is_domain_allowed(request)
    }

    class AutoThrottle {
        +record(domain, latency, ok, floor, retry_after)
    }

    class RobotsTxtManager {
        +can_fetch(url, sid)
        +get_delay_directives(url, sid)
    }

    class ResponseCacheManager {
        +get(fingerprint)
        +put(fingerprint, response, method)
    }

    CrawlerEngine --> AutoThrottle : Controls delay
    CrawlerEngine --> RobotsTxtManager : Enforces rules
    CrawlerEngine --> ResponseCacheManager : Replays/Saves responses
```
Sources: `scrapling/spiders/engine.py:29-84` [scrapling/spiders/spider.py:65-105]()

---

## 5. Summary of Key Functions and Classes

| Class / Method | Description | Source Reference |
|---|---|---|
| `CrawlerEngine` | Orchestrates crawl loop, throttling, and middleware integration | `scrapling/spiders/engine.py:29-84` |
| `RobotsTxtManager.can_fetch()` | Validates URL permission against domain rules | `scrapling/spiders/robotstxt.py:50-57` |
| `RobotsTxtManager.get_delay_directives()` | Extracts `Crawl-delay` and `Request-rate` values | `scrapling/spiders/robotstxt.py:59-71` |
| `ResponseCacheManager` | Manages disk-backed development response caching | `tests/spiders/test_cache.py:36-177` |
| `AutoThrottle` | Adapts per-domain delays based on concurrency and latency | `scrapling/spiders/engine.py:65-75` |

Sources: `scrapling/spiders/engine.py:29-84` [scrapling/spiders/robotstxt.py:10-78]() [tests/spiders/test_cache.py:36-177]()

---

# Page: Engine Architecture

# Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/engines/__init__.py](scrapling/engines/__init__.py)
- [scrapling/engines/_browsers/__init__.py](scrapling/engines/_browsers/__init__.py)
- [scrapling/engines/_browsers/_config_tools.py](scrapling/engines/_browsers/_config_tools.py)
- [scrapling/engines/constants.py](scrapling/engines/constants.py)

</details>



This page provides an architectural overview of Scrapling's internal fetching and processing engines. Scrapling separates its core fetching logic into static HTTP handling (`curl_cffi`-backed) and stealthy browser automation (`patchright`-backed), supported by a shared toolbelt and a unified response generation system.

Because this is a parent overview page, detailed technical breakdowns of individual subsystems are delegated to the dedicated child pages below:
- For static HTTP session architecture, configuration merging, and `curl_cffi` integration, see [Static HTTP Engine](#6.1).
- For browser session bases (`SyncSession`/`AsyncSession`), stealthy sessions, and page pooling (`PagePool`), see [Browser Automation Engines](#6.2).
- For fingerprint generation, interception helpers, proxy construction, and core utilities, see [Engine Toolbelt](#6.3).
- For response conversion logic, history tracking, and `ResponseFactory`, see [Response Factory and Converters](#6.4).

Sources: [scrapling/engines/constants.py:1-98](), [scrapling/engines/_browsers/_config_tools.py:1-4]()

## Engine Subsystems Overview

Scrapling's engine architecture is organized into four primary pillars that collaborate to deliver high-performance static requests and heavily obfuscated browser interactions.

```mermaid
graph TB
    subgraph "Engine Architecture"
        StaticEngine["Static HTTP Engine<br/>(curl_cffi)"]
        BrowserEngine["Browser Automation Engines<br/>(Patchright / Playwright)"]
        Toolbelt["Engine Toolbelt<br/>(Fingerprints, Proxies, Utils)"]
        ResponseFactory["Response Factory & Converters"]
        
        StaticEngine --> ResponseFactory
        BrowserEngine --> ResponseFactory
        Toolbelt --> StaticEngine
        Toolbelt --> BrowserEngine
    end
```

**Engine Subsystems Interaction**

The diagram above illustrates how the engines consume capabilities from the engine toolbelt and channel raw inputs into the response factory to yield a unified selector-compatible response object.

Sources: [scrapling/engines/constants.py:1-98](), [scrapling/engines/_browsers/_config_tools.py:1-4]()

## 1. Static HTTP Engine

The static engine handles high-speed HTTP/1.1, HTTP/2, and HTTP/3 requests using `curl_cffi`. It manages configuration precedence, automatic header enhancement (including stealth headers), proxy routing, and retry loops through synchronous and asynchronous session abstractions.

For deep-dive documentation on session logic, configuration merging, and request execution, see [Static HTTP Engine](#6.1).

Sources: [scrapling/engines/constants.py:1-98]()

## 2. Browser Automation Engines

Browser engines provide full DOM rendering, JavaScript execution, and anti-detection patching via Playwright and Patchright. They manage browser contexts, process initialization flags (such as `DEFAULT_ARGS` and `STEALTH_ARGS` at [scrapling/engines/constants.py:24-98]()), and concurrent tab handling via page pools. Default user agents are generated dynamically using toolbelt fingerprint utilities [scrapling/engines/_browsers/_config_tools.py:1-4]().

For detailed coverage of session bases, stealth patches, and page pooling, see [Browser Automation Engines](#6.2).

Sources: [scrapling/engines/constants.py:24-98](), [scrapling/engines/_browsers/_config_tools.py:1-4]()

## 3. Engine Toolbelt

The engine toolbelt provides foundational utilities shared across all engines. This includes TLS and HTTP header fingerprint generation [scrapling/engines/_browsers/_config_tools.py:1-4](), resource blocking configurations (`EXTRA_RESOURCES` at [scrapling/engines/constants.py:1-13]()), proxy construction helpers, and network interception logic.

For complete details on toolbelt utilities, see [Engine Toolbelt](#6.3).

Sources: [scrapling/engines/constants.py:1-13](), [scrapling/engines/_browsers/_config_tools.py:1-4]()

## 4. Response Factory and Converters

The response layer normalizes raw outputs from `curl_cffi` or Patchright into Scrapling's unified `Response` class. It extracts encodings, tracks redirect history chains, and attaches parsing methods by inheriting from the `Selector` framework.

For information on response conversion and status handling, see [Response Factory and Converters](#6.4).

Sources: [scrapling/engines/constants.py:1-98]()

---

# Page: Static HTTP Engine

# Static HTTP Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/engines/static.py](scrapling/engines/static.py)
- [tests/cli/__init__.py](tests/cli/__init__.py)
- [tests/cli/test_shell_functionality.py](tests/cli/test_shell_functionality.py)
- [tests/fetchers/async/test_requests.py](tests/fetchers/async/test_requests.py)
- [tests/fetchers/async/test_requests_session.py](tests/fetchers/async/test_requests_session.py)
- [tests/fetchers/sync/test_requests.py](tests/fetchers/sync/test_requests.py)
- [tests/fetchers/sync/test_requests_session.py](tests/fetchers/sync/test_requests_session.py)
- [tests/fetchers/test_base.py](tests/fetchers/test_base.py)
- [tests/fetchers/test_merge_request_args.py](tests/fetchers/test_merge_request_args.py)

</details>



The Static HTTP Engine is Scrapling's fastest execution layer for making HTTP requests without JavaScript support. It uses `curl_cffi` to provide TLS impersonation, HTTP/3 support, and sub-second response times for static websites. This engine powers the `Fetcher` and `AsyncFetcher` classes, as well as the `FetcherSession` context manager for connection reuse.

For browser automation capabilities, see [6.2 Browser Automation Engines](). For response object handling, see [6.4 Response Factory and Converters]().

---

## Architecture and Class Hierarchy

The Static HTTP Engine is implemented in `[scrapling/engines/static.py:1-805]()` and consists of three architectural layers: configuration logic, session execution logic, and public-facing session classes.

### Diagram: Class Hierarchy and Code Entities
```mermaid
graph TB
    ConfigLogic["_ConfigurationLogic (scrapling/engines/static.py:51)"]
    SyncLogic["_SyncSessionLogic (scrapling/engines/static.py)"]
    AsyncLogic["_ASyncSessionLogic (scrapling/engines/static.py)"]
    FetcherSession["FetcherSession (scrapling/engines/static.py)"]
    FetcherClient["FetcherClient (scrapling/engines/static.py)"]
    AsyncFetcherClient["AsyncFetcherClient (scrapling/engines/static.py)"]
    
    CurlSession["curl_cffi.requests.Session"]
    AsyncCurlSession["curl_cffi.requests.AsyncSession"]
    
    ConfigLogic --> SyncLogic
    ConfigLogic --> AsyncLogic
    SyncLogic --> FetcherClient
    AsyncLogic --> AsyncFetcherClient
    FetcherSession --> SyncLogic
    FetcherSession --> AsyncLogic
    
    SyncLogic -.->|"creates"| CurlSession
    AsyncLogic -.->|"creates"| AsyncCurlSession
```
Sources: `[scrapling/engines/static.py:50-71]()`, `[scrapling/engines/static.py:191-220]`, `[scrapling/engines/static.py:404-432]()`

### Layer 1: Configuration Logic (`_ConfigurationLogic`)

The `_ConfigurationLogic` base class `[scrapling/engines/static.py:51-189]()` manages all session-level configuration and provides parameter merging utilities. It stores defaults for impersonation, headers, proxies, timeouts, retries, and TLS settings.

| Configuration Slot | Purpose | Default Value |
|-------------------|---------|---------------|
| `_default_impersonate` | Browser version to impersonate | `"chrome"` |
| `_stealth` | Enable stealthy header generation | `True` |
| `_default_proxy` | Static proxy URL | `None` |
| `_default_proxies` | Proxy dictionary | `{}` |
| `_default_timeout` | Request timeout in seconds | `30` |
| `_default_retries` | Maximum retry attempts | `3` |
| `_default_retry_delay` | Delay between retries in seconds | `1` |
| `_default_headers` | Session-level headers | `{}` |
| `_default_http3` | Enable HTTP/3 | `False` |
| `_proxy_rotator` | ProxyRotator instance | `None` |

The class provides two critical methods:
- `_merge_request_args(**method_kwargs)` `[scrapling/engines/static.py:103-166]()` - Merges request parameters with session defaults and filters out browser-specific arguments.
- `_headers_job(url, headers, stealth, impersonate_enabled)` `[scrapling/engines/static.py:168-189]()` (referenced via `[scrapling/engines/static.py:116]()`) - Constructs final headers with optional stealth additions.

Sources: `[scrapling/engines/static.py:50-189]()`

### Layer 2: Session Execution Logic

Two classes implement the actual request execution:

- **`_SyncSessionLogic`** `[scrapling/engines/static.py:191-402]()` provides synchronous HTTP methods (`get`, `post`, `put`, `delete`) and manages a `curl_cffi.requests.Session` instance via context manager protocol (`__enter__`/`__exit__`).
- **`_ASyncSessionLogic`** `[scrapling/engines/static.py:404-618]()` provides asynchronous HTTP methods and manages a `curl_cffi.requests.AsyncSession` instance via async context manager protocol (`__aenter__`/`__aexit__`).

Sources: `[scrapling/engines/static.py:191-402]()`, `[scrapling/engines/static.py:404-618]()`

### Layer 3: Public-Facing Classes

- **`FetcherSession`** `[scrapling/engines/static.py:621-750]()` is a factory context manager that creates configured session instances.
- **`FetcherClient`** `[scrapling/engines/static.py:753-760]()` extends `_SyncSessionLogic` for one-off synchronous requests.
- **`AsyncFetcherClient`** `[scrapling/engines/static.py:763-770]()` extends `_ASyncSessionLogic` for one-off asynchronous requests.

Sources: `[scrapling/engines/static.py:621-750]()`, `[scrapling/engines/static.py:753-770]()`

---

## Request Execution Flow

### Diagram: Request Execution Sequence with Code Entities
```mermaid
graph TB
    Start["HTTP Method Called<br/>(get/post/put/delete)"]
    MakeReq["_make_request() (scrapling/engines/static.py)"]
    GetParams["Extract selector_config,<br/>retries, retry_delay"]
    CheckSession{"Session<br/>Exists?"}
    CreateSession["Create ephemeral<br/>CurlSession"]
    RetryLoop["Retry Loop<br/>(max_retries attempts)"]
    ProxyCheck{"Proxy<br/>Rotator?"}
    GetProxy["proxy_rotator.get_proxy()"]
    UseStatic["Use static proxy<br/>or None"]
    MergeArgs["_merge_request_args()<br/>Merge params with defaults"]
    CurlRequest["curl_session.request()"]
    ResponseFactory["ResponseFactory.from_http_request()"]
    CheckError{"CurlError?"}
    CheckRetries{"Retries<br/>Remaining?"}
    Sleep["Sleep retry_delay"]
    Return["Return Response"]
    Raise["Raise Exception"]
    Cleanup["Close ephemeral session"]
    
    Start --> MakeReq
    MakeReq --> GetParams
    GetParams --> CheckSession
    CheckSession -->|"No & one_off"| CreateSession
    CheckSession -->|"Yes"| RetryLoop
    CreateSession --> RetryLoop
    RetryLoop --> ProxyCheck
    ProxyCheck -->|"Yes"| GetProxy
    ProxyCheck -->|"No"| UseStatic
    GetProxy --> MergeArgs
    UseStatic --> MergeArgs
    MergeArgs --> CurlRequest
    CurlRequest --> CheckError
    CheckError -->|"No"| ResponseFactory
    CheckError -->|"Yes"| CheckRetries
    ResponseFactory --> Cleanup
    CheckRetries -->|"Yes"| Sleep
    CheckRetries -->|"No"| Raise
    Sleep --> RetryLoop
    Cleanup --> Return
    Raise --> Cleanup
```
Sources: `[scrapling/engines/static.py:221-273]()`, `[scrapling/engines/static.py:434-490]()`

---

## Parameter Merging System

The `_merge_request_args()` method `[scrapling/engines/static.py:103-166]()` implements a parameter merging strategy where request-level parameters override session defaults.

### Skip List for Parameter Pass-Through

The merging process explicitly skips certain parameters to prevent browser-specific arguments from leaking into the `curl_cffi` request call `[scrapling/engines/static.py:135-155]()`:
- **HTTP Internal Parameters**: `impersonate`, `headers`, `proxies`, `proxy`, `proxy_auth`, `timeout`, `follow_redirects`, `max_redirects`, `verify`, `cert`.
- **Session Control**: `retries`, `retry_delay`, `selector_config`.
- **Browser-Only Parameters**: `extra_headers`, `google_search`, `block_ads`.

All other valid `curl_cffi` kwargs are passed through `[scrapling/engines/static.py:156-158]()`.

Sources: `[scrapling/engines/static.py:102-166]()`, `[tests/fetchers/test_merge_request_args.py:65-99]()`

---

## Header Management and Stealth Features

The header logic `[scrapling/engines/static.py:168-189]()` ensures session headers merge correctly with request headers, adding automatic Google referer and fallback user-agents when stealth mode is enabled `[scrapling/engines/static.py:75]()`. When `impersonate` is active, header generation is skipped because `curl_cffi` handles browser signatures natively `[scrapling/engines/static.py:115-121]()`.

Sources: `[scrapling/engines/static.py:168-189]()`, `[scrapling/engines/toolbelt/fingerprints.py:32]()`

---

## Retry Mechanism and Error Handling

The retry loop `[scrapling/engines/static.py:244-268]()` catches `CurlError` `[scrapling/engines/static.py:7]`, checks if a proxy error occurred using `is_proxy_error(e)` `[scrapling/engines/static.py:30]`, logs warnings, sleeps (`time_sleep` or `asyncio_sleep`), and rotates proxies if a `ProxyRotator` is bound.

Sources: `[scrapling/engines/static.py:244-268]`, `[scrapling/engines/static.py:459-485]()`

---

## Response Conversion via ResponseFactory

Successful HTTP responses are passed to `ResponseFactory.from_http_request()` `[scrapling/engines/static.py:29]` along with `selector_config` and metadata to generate the standard Scrapling `Response` object `[scrapling/engines/static.py:253-257]()`.

Sources: `[scrapling/engines/static.py:253-257]()`, `[scrapling/engines/toolbelt/convertor.py:28-35]()`

---

# Page: Browser Automation Engines

# Browser Automation Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/core/_shell_signatures.py](scrapling/core/_shell_signatures.py)
- [scrapling/engines/__init__.py](scrapling/engines/__init__.py)
- [scrapling/engines/_browsers/_base.py](scrapling/engines/_browsers/_base.py)
- [scrapling/engines/_browsers/_config_tools.py](scrapling/engines/_browsers/_config_tools.py)
- [scrapling/engines/_browsers/_page.py](scrapling/engines/_browsers/_page.py)
- [scrapling/engines/_browsers/_stealth.py](scrapling/engines/_browsers/_stealth.py)
- [scrapling/engines/_browsers/_types.py](scrapling/engines/_browsers/_types.py)
- [scrapling/engines/_browsers/_validators.py](scrapling/engines/_browsers/_validators.py)
- [scrapling/engines/constants.py](scrapling/engines/constants.py)
- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/fetchers/stealth_chrome.py](scrapling/fetchers/stealth_chrome.py)
- [tests/fetchers/test_pages.py](tests/fetchers/test_pages.py)

</details>



This page documents the internal architecture of browser automation engines that power Scrapling's browser-based fetchers. These engines manage Playwright/Patchright browser instances, persistent contexts, tab pooling via `PagePool`, and configuration validation through `PlaywrightConfig` and `StealthConfig`.

## Architectural Overview

The browser automation subsystem relies on a hierarchical session architecture that separates synchronous and asynchronous execution, configuration validation, and stealth patch injection.

```mermaid
graph TB
    subgraph "Base Sessions"
        SyncSession["SyncSession"]
        AsyncSession["AsyncSession"]
    end

    subgraph "Concrete Implementations"
        StealthySession["StealthySession<br/>(Sync)"]
        AsyncStealthySession["AsyncStealthySession<br/>(Async)"]
    end

    subgraph "Configuration Validators"
        PlaywrightConfig["PlaywrightConfig<br/>(msgspec.Struct)"]
        StealthConfig["StealthConfig<br/>(extends PlaywrightConfig)"]
    end

    subgraph "Resource Management"
        PagePool["PagePool"]
        PageInfo["PageInfo[PageType]"]
        NetworkRecorder["NetworkRecorder"]
    end

    SyncSession --> StealthySession
    AsyncSession --> AsyncStealthySession
    StealthySession --> PlaywrightConfig
    AsyncStealthySession --> StealthConfig
    SyncSession --> PagePool
    AsyncSession --> PagePool
    PagePool --> PageInfo
    SyncSession --> NetworkRecorder
```

Sources: `[scrapling/engines/_browsers/_base.py:48-61](), [scrapling/engines/_browsers/_stealth.py:23-38](), [scrapling/engines/_browsers/_validators.py:59-157]()`

---

## Base Session Infrastructure

`SyncSession` and `AsyncSession` provide the core infrastructure shared by browser session types, including tab/page pooling and request recording.

### Core Attributes and Methods

| Member | Type | Purpose | Citation |
| :--- | :--- | :--- | :--- |
| `max_pages` | `int` | Maximum concurrent tabs in the pool | `[scrapling/engines/_browsers/_base.py:55]()` |
| `network` | `NetworkRecorder` | Captures completed browser requests and responses | `[scrapling/engines/_browsers/_base.py:56]()` |
| `page_pool` | `PagePool` | Manages page allocation and reuse states | `[scrapling/engines/_browsers/_base.py:57]()` |
| `playwright` | `Any` | Playwright driver handle | `[scrapling/engines/_browsers/_base.py:59]()` |
| `context` | `Any` | Browser context handle | `[scrapling/engines/_browsers/_base.py:60]()` |
| `browser` | `Any` | Chromium browser handle | `[scrapling/engines/_browsers/_base.py:61]()` |
| `save_state()` | Method | Save cookies, local storage, and IndexedDB to JSON | `[scrapling/engines/_browsers/_base.py:67-74]()` |
| `load_state()` | Method | Load browser state from a JSON file | `[scrapling/engines/_browsers/_base.py:76-83]()` |
| `close_pages()` | Method | Close all open tabs in the pool | `[scrapling/engines/_browsers/_base.py:85-89]()` |

Sources: `[scrapling/engines/_browsers/_base.py:48-118]()`

### PagePool and PageInfo Architecture

The `PagePool` class manages a collection of browser pages with state tracking (`ready`, `busy`, `error`) to optimize performance and memory usage during scraping tasks.

```mermaid
graph TB
    subgraph "Code Entity Space"
        PagePool["PagePool"]
        PageInfo["PageInfo[PageType]"]
        AddPage["add_page(page)"]
        GetReadyPage["get_ready_page()"]
        Clear["clear()"]
    end

    subgraph "Page States"
        StateReady["ready"]
        StateBusy["busy"]
        StateError["error"]
    end

    PagePool --> PageInfo
    PagePool --> AddPage
    PagePool --> GetReadyPage
    PagePool --> Clear
    PageInfo --> StateReady
    PageInfo --> StateBusy
    PageInfo --> StateError
```

Sources: `[scrapling/engines/_browsers/_page.py:13-108]()`

---

## Stealthy Sessions: StealthySession and AsyncStealthySession

`StealthySession` and `AsyncStealthySession` handle stealth browser operations, automated fingerprint spoofing, proxy rotation, and Cloudflare challenge solving.

### Initialization and Context Setup

When `start()` is invoked on `StealthySession`, it initializes the Patchright instance, establishes a connection over CDP or launches a browser instance (with optional persistent user data directory or proxy rotation), and attaches network interceptors.

```mermaid
graph TB
    Start["start()"]
    CheckCDP{"cdp_url provided?"}
    ConnectCDP["chromium.connect_over_cdp()"]
    CheckRotator{"proxy_rotator provided?"}
    LaunchBrowser["chromium.launch()"]
    LaunchPersistent["chromium.launch_persistent_context()"]
    InitContext["_initialize_context()"]

    Start --> CheckCDP
    CheckCDP -->|Yes| ConnectCDP
    CheckCDP -->|No| CheckRotator
    CheckRotator -->|Yes| LaunchBrowser
    CheckRotator -->|No| LaunchPersistent
    ConnectCDP --> InitContext
    LaunchBrowser --> InitContext
    LaunchPersistent --> InitContext
```

Sources: `[scrapling/engines/_browsers/_stealth.py:83-99]()`

---

## Configuration Validation System

Scrapling validates all browser options using `msgspec.Struct` models defined in `_validators.py`.

### Configuration Structs

```mermaid
graph TB
    PlaywrightConfig["PlaywrightConfig<br/>(msgspec.Struct)"]
    StealthConfig["StealthConfig<br/>(extends PlaywrightConfig)"]
    PostInit["__post_init__()"]
    ValidateFetch["validate_fetch()"]

    PlaywrightConfig --> PostInit
    StealthConfig --> PostInit
    StealthConfig --> PlaywrightConfig
    PostInit --> ValidateFetch
```

Sources: `[scrapling/engines/_browsers/_validators.py:59-157]()`

### Validation Parameters

| Field | Type | Default | Purpose |
| :--- | :--- | :--- | :--- |
| `max_pages` | `int` | `1` | Max concurrent tabs (1–50) |
| `headless` | `bool` | `True` | Run browser in headless mode |
| `disable_resources` | `bool` | `False` | Block images, fonts, stylesheets, etc. |
| `block_ads` | `bool` | `False` | Block ~3,500 ad/tracking domains |
| `solve_cloudflare` | `bool` | `False` | Enable Cloudflare challenge solving |
| `timeout` | `float` | `30000` | Default timeout in milliseconds |

Sources: `[scrapling/engines/_browsers/_validators.py:59-157]()`

---

# Page: Engine Toolbelt

# Engine Toolbelt

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks.py](benchmarks.py)
- [scrapling/core/mixins.py](scrapling/core/mixins.py)
- [scrapling/core/utils/__init__.py](scrapling/core/utils/__init__.py)
- [scrapling/core/utils/_shell.py](scrapling/core/utils/_shell.py)
- [scrapling/core/utils/_utils.py](scrapling/core/utils/_utils.py)
- [scrapling/engines/toolbelt/__init__.py](scrapling/engines/toolbelt/__init__.py)
- [scrapling/engines/toolbelt/fingerprints.py](scrapling/engines/toolbelt/fingerprints.py)
- [scrapling/engines/toolbelt/navigation.py](scrapling/engines/toolbelt/navigation.py)
- [scrapling/engines/toolbelt/proxy_rotation.py](scrapling/engines/toolbelt/proxy_rotation.py)
- [tests/fetchers/test_proxy_rotation.py](tests/fetchers/test_proxy_rotation.py)
- [tests/parser/test_general.py](tests/parser/test_general.py)
- [tests/parser/test_parser_advanced.py](tests/parser/test_parser_advanced.py)
- [tests/parser/test_selector_generation.py](tests/parser/test_selector_generation.py)

</details>



The Engine Toolbelt consists of utility modules that provide the foundational logic for all Scrapling fetchers and parsers. These utilities handle the unification of disparate library responses into a single interface, generate realistic browser fingerprints, manage proxy validation and rotation, implement network-level request interception for resource optimization, and supply core string/logging utilities.

## Fingerprint and Header Generation

Scrapling uses `browserforge` to generate realistic browser fingerprints. This ensures that even static requests appear to come from a real browser by matching OS, browser versions, and device types.

- **OS Detection**: The `get_os_name` utility detects the host platform using `platform.system()` to ensure generated headers match the execution environment, returning specific `OSName` literals like `"linux"`, `"macos"`, or `"windows"` [scrapling/engines/toolbelt/fingerprints.py:18-42]().
- **Automation Version Matching**: The `driven_browser_version` function inspects the `browsers.json` of installed packages (Playwright/Patchright) to determine the exact Chromium major version being driven [scrapling/engines/toolbelt/fingerprints.py:46-63]().
- **Header Generation**: `generate_headers` can operate in `browser_mode` (matching specific Chromium versions) or "standard mode" for static fetchers which includes Firefox and Edge variants [scrapling/engines/toolbelt/fingerprints.py:66-90]().

### Code Entity Mapping: Fingerprinting
The following diagram bridges high-level fingerprinting requirements to internal generation logic entities in code.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Real Browser Headers'"]
        B["'Match Host OS'"]
        C["'Chromium Versioning'"]
    end

    subgraph "Code Entity Space"
        A --> D["generate_headers()"]
        B --> E["get_os_name()"]
        C --> F["driven_browser_version()"]
        D --> G["HeaderGenerator"]
        F -- "re.sub Chrome version" --> D
    end

    style D font-family:monospace
    style E font-family:monospace
    style F font-family:monospace
    style G font-family:monospace
```

Sources:
- [scrapling/engines/toolbelt/fingerprints.py:18-93]()

## Navigation and Interception Helpers

These utilities manage the underlying infrastructure of browser requests, specifically proxy formatting, resource blocking, and domain filtering.

### Proxy Construction
The `construct_proxy_dict` function serves as a validator that converts various input formats (strings, dicts, or tuples) into the specific dictionary format required by Playwright [scrapling/engines/toolbelt/navigation.py:97-130](). It uses `msgspec` for dictionary validation against the `ProxyDict` struct [scrapling/engines/toolbelt/navigation.py:16-19]().

### Request Interception
To improve performance, Scrapling can block non-essential resources and specific domains via Playwright's routing system.
- **Resource Blocking**: `EXTRA_RESOURCES` defines the set of blocked types including `image`, `font`, `media`, and `stylesheet` [scrapling/engines/constants.py:2-13]().
- **Domain Blocking**: `_is_domain_blocked` implements an efficient lookup using a `frozenset` of domains, walking up the hostname's suffix chain (e.g., checking "ads.example.com" then "example.com") [scrapling/engines/toolbelt/navigation.py:22-40]().
- **Handlers**: `create_intercept_handler` (sync) and `create_async_intercept_handler` (async) wrap these checks into Playwright-compatible route handlers [scrapling/engines/toolbelt/navigation.py:43-94]().

### Code Entity Mapping: Navigation Utilities
This diagram bridges the intent of "blocking resources" and "setting proxies" to the internal toolbelt navigation functions.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NP["Proxy Configuration"]
        BR["Block Background Resources"]
        BD["Block Tracker Domains"]
    end

    subgraph "Code Entity Space"
        NP --> CP["construct_proxy_dict()"]
        CP --> PD["ProxyDict Struct"]
        
        BR --> CIH["create_intercept_handler()"]
        CIH --> ER["EXTRA_RESOURCES Set"]
        
        BD --> IDB["_is_domain_blocked()"]
    end

    style CP font-family:monospace
    style PD font-family:monospace
    style CIH font-family:monospace
    style ER font-family:monospace
    style IDB font-family:monospace
```

Sources:
- [scrapling/engines/toolbelt/navigation.py:16-130]()
- [scrapling/engines/constants.py:2-13]()

## Proxy Management and Rotation

Scrapling provides a thread-safe system for managing multiple proxies through the `ProxyRotator` class [scrapling/engines/toolbelt/proxy_rotation.py:39-49]().

### Rotation Strategies
- **Cyclic Rotation**: The default `cyclic_rotation` strategy iterates through proxies sequentially, wrapping around when the end is reached [scrapling/engines/toolbelt/proxy_rotation.py:33-36]().
- **Custom Strategies**: Users can provide any `RotationStrategy` callable that follows the `(List[ProxyType], int) -> Tuple[ProxyType, int]` signature [scrapling/engines/toolbelt/proxy_rotation.py:62-63]().

### Error Detection
The `is_proxy_error` utility checks if an exception message contains known proxy failure indicators like `net::err_proxy` or `could not resolve proxy` [scrapling/engines/toolbelt/proxy_rotation.py:7-30]().

Sources:
- [scrapling/engines/toolbelt/proxy_rotation.py:1-104]()
- [scrapling/engines/toolbelt/__init__.py:1-3]()

## Core Utilities and Logging

The toolbelt also supplies lightweight text manipulation, collection flattening, and context-aware logging utilities used across the parsing and engine subsystems.

- **Whitespace Cleaning**: `clean_spaces` uses translation tables and compiled regular expressions to normalize spaces, tabs, and newlines [scrapling/core/utils/_utils.py:15-16, 117-120]().
- **Flattening**: `flatten` merges nested iterables into a single-level list [scrapling/core/utils/_utils.py:61-62]().
- **Logging Proxy**: `log` utilizes a `ContextVar` backed by `LoggerProxy` to dynamically route log calls to the active logger instance [scrapling/core/utils/_utils.py:40-48]().
- **Storage Tools**: `_StorageTools` assists in serializing elements to dictionaries and tracking element paths [scrapling/core/utils/_utils.py:76-115]().

Sources:
- [scrapling/core/utils/_utils.py:1-120]()

---

# Page: Response Factory and Converters

# Response Factory and Converters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/core/_shell_signatures.py](scrapling/core/_shell_signatures.py)
- [scrapling/core/_types.py](scrapling/core/_types.py)
- [scrapling/core/custom_types.py](scrapling/core/custom_types.py)
- [scrapling/core/storage.py](scrapling/core/storage.py)
- [scrapling/core/translator.py](scrapling/core/translator.py)
- [scrapling/engines/_browsers/_base.py](scrapling/engines/_browsers/_base.py)
- [scrapling/engines/_browsers/_page.py](scrapling/engines/_browsers/_page.py)
- [scrapling/engines/_browsers/_stealth.py](scrapling/engines/_browsers/_stealth.py)
- [scrapling/engines/_browsers/_types.py](scrapling/engines/_browsers/_types.py)
- [scrapling/engines/_browsers/_validators.py](scrapling/engines/_browsers/_validators.py)
- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/engines/toolbelt/custom.py](scrapling/engines/toolbelt/custom.py)
- [scrapling/fetchers/stealth_chrome.py](scrapling/fetchers/stealth_chrome.py)
- [scrapling/parser.py](scrapling/parser.py)

</details>



This document details Scrapling's response conversion and factory system, which standardizes raw responses from heterogeneous fetcher backends (`curl_cffi` for static HTTP, Playwright/Patchright for browser automation) into a unified `Response` object [scrapling/engines/toolbelt/convertor.py:52-60]().

## Purpose and Architecture

The response factory subsystem provides three primary capabilities:
1. **Conversion**: Translates backend-specific response structures (such as `curl_cffi.requests.Response` or Patchright `Response` and `Page` objects) into Scrapling's unified `Response` class [scrapling/engines/toolbelt/convertor.py:52-60]().
2. **Configuration Propagation**: Injects parser configurations (e.g., adaptive selectors, huge tree limits, and comment handling) derived from fetcher settings directly into the resulting `Response` [scrapling/engines/toolbelt/custom.py:31-77]().
3. **Normalization**: Manages content encoding detection, HTTP status text resolution, redirect history unwinding, and auxiliary response metadata [scrapling/engines/toolbelt/convertor.py:62-154]().

### Core Components Summary

| Component | File Location | Role |
| :--- | :--- | :--- |
| `ResponseFactory` | [scrapling/engines/toolbelt/convertor.py:52-154]() | Static factory class providing response builders and history processors. |
| `Response` | [scrapling/engines/toolbelt/custom.py:31-171]() | Unified response entity extending `Selector` with HTTP metadata. |
| `StatusText` | [scrapling/engines/toolbelt/custom.py:1-329]() | Maps HTTP status codes to standard reason phrases. |

Sources: [scrapling/engines/toolbelt/convertor.py:52-154](), [scrapling/engines/toolbelt/custom.py:31-171]()

---

## Response Conversion Pipeline

The conversion pipeline bridges high-level fetch operations (Natural Language Space) to low-level engine execution and Scrapling class instantiations (Code Entity Space).

### Pipeline Flow Diagram

Title: Response Factory Conversion Pipeline
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        HTTPReq["Static HTTP Request"]
        BrowserNav["Browser Navigation / Stealth Fetch"]
    end

    subgraph "CodeEntitySpace"
        CurlResp["curl_cffi.requests.Response"]
        PWResp["patchright.sync_api.Response"]
        AsyncPWResp["patchright.async_api.Response"]
        
        Factory["ResponseFactory"]
        ExtractEnc["ResponseFactory._extract_encoding"]
        ProcessHist["ResponseFactory._process_response_history"]
        
        UnifiedResp["Response (Selector)"]
    end

    HTTPReq --> CurlResp
    BrowserNav --> PWResp
    BrowserNav --> AsyncPWResp
    
    CurlResp --> Factory
    PWResp --> Factory
    AsyncPWResp --> Factory
    
    Factory --> ExtractEnc
    Factory --> ProcessHist
    ExtractEnc --> UnifiedResp
    ProcessHist --> UnifiedResp
```
Sources: [scrapling/engines/toolbelt/convertor.py:52-154](), [scrapling/engines/toolbelt/custom.py:31-77]()

---

## ResponseFactory Class

The `ResponseFactory` class implements methods for decoding bodies, resolving encodings, reconstructing redirect histories, and building finalized `Response` instances [scrapling/engines/toolbelt/convertor.py:52-154]().

### Key Methods

* **`_extract_encoding(content_type, default)`**: Uses `email.message.Message` to parse the `charset` parameter from the `Content-Type` header, falling back to a default encoding (typically `utf-8`) [scrapling/engines/toolbelt/convertor.py:62-69](). Cached via `@lru_cache` [scrapling/engines/toolbelt/convertor.py:63]().
* **`_text_content(headers)`**: Determines whether a response payload is text-based (e.g., HTML, JSON, XML, or JavaScript) based on its MIME type [scrapling/engines/toolbelt/convertor.py:70-85]().
* **`_build_browser_response(arguments, max_body_bytes)`**: Safely constructs a `Response` object from browser data, catching decoding errors or lxml parsing exceptions if body limits are violated [scrapling/engines/toolbelt/convertor.py:97-114]().
* **`_process_response_history(first_response, parser_arguments)`**: Traverses backward through `redirected_from` links on Patchright requests to reconstruct the complete redirect chain as a list of `Response` instances [scrapling/engines/toolbelt/convertor.py:115-154]().

Sources: [scrapling/engines/toolbelt/convertor.py:52-154]()

---

## Response Class and Selector Inheritance

The `Response` class inherits from `Selector`, providing full access to CSS and XPath parsing tools alongside HTTP protocol metadata [scrapling/engines/toolbelt/custom.py:31-77]().

### Response Structure Diagram

Title: Response Class Inheritance and Methods
```mermaid
graph TB
    subgraph "CodeEntitySpace"
        SelectorClass["Selector"]
        ResponseClass["Response"]
        
        SelectorClass -->|"extends"| ResponseClass
        
        ResponseClass -->|"properties"| BodyProp["body: bytes"]
        ResponseClass -->|"methods"| MarkdownMethod["markdown()"]
        ResponseClass -->|"methods"| FollowMethod["follow()"]
    end
```
Sources: [scrapling/engines/toolbelt/custom.py:31-171]()

### Key Attributes and Methods

* **`status` / `reason`**: HTTP status integer and text message [scrapling/engines/toolbelt/custom.py:64-67]().
* **`cookies` / `headers` / `request_headers`**: Dictionaries storing response cookies, headers, and outgoing request headers [scrapling/engines/toolbelt/custom.py:68-70]().
* **`history`**: A list of intermediate `Response` objects representing redirects [scrapling/engines/toolbelt/custom.py:71]().
* **`meta`**: User-defined dictionary for passing metadata (such as proxy details or routing context) [scrapling/engines/toolbelt/custom.py:81-84]().
* **`body`**: Returns the raw response body as `bytes` [scrapling/engines/toolbelt/custom.py:87-90]().
* **`markdown()`**: Sanitizes script/style tags and converts HTML content to clean Markdown (requires `scrapling[rag]`) [scrapling/engines/toolbelt/custom.py:92-106]().
* **`follow()`**: Helper method used in spiders to generate a new `Request` relative to the current response's URL [scrapling/engines/toolbelt/custom.py:108-170]().

Sources: [scrapling/engines/toolbelt/custom.py:31-171]()

---

## StatusText Utility

`StatusText` provides a centralized lookup table for mapping integer HTTP status codes to standard status message strings [scrapling/engines/toolbelt/custom.py:1-329]().

* **Implementation**: Built on an immutable mapping (`MappingProxyType`) to prevent runtime mutation of status definitions.
* **Lookup**: Provides quick string resolution for standard codes (e.g., `200` to `"OK"`, `404` to `"Not Found"`), defaulting to `"Unknown Status Code"` for unrecognized integers [scrapling/engines/toolbelt/custom.py:1-329]().

Sources: [scrapling/engines/toolbelt/custom.py:1-329]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/code-quality.yml](.github/workflows/code-quality.yml)
- [.github/workflows/release-and-publish.yml](.github/workflows/release-and-publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [tests/requirements.txt](tests/requirements.txt)
- [tox.ini](tox.ini)

</details>



This document provides a high-level overview of the development setup, testing strategies, project configuration, CI/CD pipelines, and documentation generation for Scrapling. This guide is intended for contributors who need to understand the development workflow and maintain code quality standards. 

For deep technical details, see the child pages:
- [Testing](#7.1)
- [Project Configuration and Build](#7.2)
- [CI/CD and Release Process](#7.3)
- [Documentation System](#7.4)
- [Contributing and Project Governance](#7.5)

---

## Testing

Scrapling uses `pytest` and `tox` managed via GitHub Actions to execute test suites across Python 3.10 through 3.13 [tox.ini:7-7] [.github/workflows/tests.yml:38-60](). The test suite is divided into sequential browser/asyncio stages and parallel unit tests to prevent race conditions and event loop collisions [tox.ini:17-23]().

### Test Infrastructure Overview

**Diagram: Test Execution and Environment Architecture**
```mermaid
graph TB
    subgraph "Environment_Configuration"
        ToxConfig["tox.ini"]
        TestReqs["tests/requirements.txt"]
    end
    
    subgraph "Execution_Stages"
        BrowserStage["Browser Tests<br/>pytest -m browser"]
        AsyncStage["Asyncio Tests<br/>pytest -m asyncio and not browser"]
        ParallelStage["Unit Tests<br/>pytest -n auto"]
    end
    
    subgraph "Dependencies"
        PlaywrightPkg["playwright==1.62.0"]
        PatchrightPkg["patchright==1.62.1"]
        XDistPkg["pytest-xdist"]
    end
    
    ToxConfig --> BrowserStage
    ToxConfig --> AsyncStage
    ToxConfig --> ParallelStage
    TestReqs --> PlaywrightPkg
    TestReqs --> PatchrightPkg
    TestReqs --> XDistPkg
```
**Sources:**
- [tox.ini:7-23]()
- [tests/requirements.txt:1-9]()

For complete documentation on test layouts, fixture management, and CI caching strategies, see [Testing](#7.1).

---

## Project Configuration and Build

Project metadata, packaging definitions, and dependency extras are managed through modern Python build systems.

### Project Configuration Architecture

**Diagram: Package Configuration and Dependency Layers**
```mermaid
graph TB
    subgraph "Build_System"
        PyProject["pyproject.toml"]
        BuildBackend["setuptools.build_meta"]
    end
    
    subgraph "Dependency_Groups"
        CoreDeps["Core Requirements<br/>lxml, cssselect, orjson"]
        FetchersExtra["[fetchers] Extra<br/>playwright, patchright, curl_cffi"]
        AIExtra["[ai] Extra<br/>mcp, markdownify"]
        ShellExtra["[shell] Extra<br/>IPython, markdownify"]
    end
    
    PyProject --> BuildBackend
    PyProject --> CoreDeps
    PyProject --> FetchersExtra
    PyProject --> AIExtra
    PyProject --> ShellExtra
```
**Sources:**
- [pyproject.toml:1-113]()

For details on static versioning, build extras, linter configurations (`ruff`, `bandit`, `mypy`, `pyright`), and Dockerfile setups, see [Project Configuration and Build](#7.2).

---

## CI/CD and Release Process

Continuous integration is handled by specialized GitHub Actions workflows that validate code quality, test matrix compatibility, and package publishing [:.github/workflows/tests.yml:1-141]() [:.github/workflows/code-quality.yml:1-191]() [:.github/workflows/release-and-publish.yml:1-74]().

### Workflow Pipeline Overview

**Diagram: CI Workflows and Release Automation**
```mermaid
graph TB
    subgraph "Triggers"
        PushEvent["Push / Pull Request to main or dev"]
    end
    
    subgraph "Workflows"
        TestsWorkflow[".github/workflows/tests.yml"]
        QualityWorkflow[".github/workflows/code-quality.yml"]
        ReleaseWorkflow[".github/workflows/release-and-publish.yml"]
    end
    
    subgraph "Validation_Tools"
        BanditTool["bandit"]
        RuffTool["ruff check/format"]
        MypyTool["mypy & pyright"]
        ToxRunner["tox"]
    end
    
    PushEvent --> TestsWorkflow
    PushEvent --> QualityWorkflow
    
    QualityWorkflow --> BanditTool
    QualityWorkflow --> RuffTool
    QualityWorkflow --> MypyTool
    
    TestsWorkflow --> ToxRunner
```
**Sources:**
- [.github/workflows/tests.yml:1-35]()
- [.github/workflows/code-quality.yml:1-40]()
- [.github/workflows/release-and-publish.yml:1-15]()

For comprehensive details on workflow caching, security scans, and PyPI publishing mechanisms, see [CI/CD and Release Process](#7.3).

---

## Documentation System

Scrapling utilizes `mkdocstrings` and localized Markdown templates to compile user guides and API references. 

For information regarding Read the Docs integration, theme overrides, assets, and localization structures under `docs/locales`, see [Documentation System](#7.4).

---

## Contributing and Project Governance

Community contributions are welcomed under defined codes of conduct, AI disclosure policies, and structured PR workflows.

For details on `CONTRIBUTING.md`, issue templates, roadmap tracking, and changelogs, see [Contributing and Project Governance](#7.5).

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bandit.yml](.bandit.yml)
- [.github/workflows/code-quality.yml](.github/workflows/code-quality.yml)
- [.github/workflows/release-and-publish.yml](.github/workflows/release-and-publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [MANIFEST.in](MANIFEST.in)
- [pytest.ini](pytest.ini)
- [tests/ai/test_browser_network.py](tests/ai/test_browser_network.py)
- [tests/fetchers/test_network_browser.py](tests/fetchers/test_network_browser.py)
- [tests/fetchers/test_network_cleanup.py](tests/fetchers/test_network_cleanup.py)
- [tests/fetchers/test_network_config.py](tests/fetchers/test_network_config.py)
- [tests/fetchers/test_network_history.py](tests/fetchers/test_network_history.py)
- [tests/fetchers/test_response_handling.py](tests/fetchers/test_response_handling.py)
- [tests/fetchers/test_utils.py](tests/fetchers/test_utils.py)
- [tests/fetchers/test_validator.py](tests/fetchers/test_validator.py)
- [tests/requirements.txt](tests/requirements.txt)
- [tox.ini](tox.ini)

</details>



This page documents Scrapling's test infrastructure, test runner configuration (`pytest` and `tox`), categorization strategies for browser, asynchronous, and parallel test suites, and the GitHub Actions CI workflow with multi-layer caching.

---

## Test Framework Architecture

Scrapling uses a multi-layered testing infrastructure built on `pytest`, `tox`, and GitHub Actions. The system is designed to handle the unique challenges of testing web scraping software: browser automation conflicts, async event loops, and dependency on external browser binaries.

### Core Testing Stack

The testing stack is composed of several specialized tools that manage different aspects of the verification process:

| Component | Code Entity / File | Role |
|:---|:---|:---|
| **Test Runner** | `pytest` | Core engine for executing test cases. |
| **Environment Manager** | `tox` | Manages isolated virtualenvs for Python 3.10-3.13. |
| **Async Support** | `pytest-asyncio` | Handles event loop management for async fetchers and spiders. |
| **Parallelization** | `pytest-xdist` | Enables multi-core execution for static tests. |
| **Local Server** | `pytest-httpbin` / `werkzeug` | Provides a local HTTP server for integration testing. |
| **Browser Driver** | `playwright` / `patchright` | Powers the dynamic and stealthy browser fetcher tests. |

Sources: [tox.ini:9-16](), [tests/requirements.txt:1-9]()

---

## Pytest and Tox Environment Strategy

Tox manages the testing matrix across all supported Python versions (`py310`, `py311`, `py312`, `py313`) [tox.ini:7](). The configuration in [tox.ini:9-24]() implements a **Three-Stage Test Execution Strategy** using pytest marks (`browser`, `asyncio`) to handle different test categories optimally.

### Execution Flow Diagram

This diagram maps test categories to the specific `pytest` commands and filters used in [tox.ini:17-24]().

```mermaid
graph TD
    subgraph "Tox Execution [tox.ini]"
        [Start] --> [Stage1]
        [Stage1] --> [Stage2]
        [Stage2] --> [Stage3]
    end

    subgraph "Code Entity Space"
        Stage1["Browser Tests (Sequential)"] -->|"-m 'browser'"| Browser_Tests[Browser & Stealth Tests]
        
        Stage2["Asyncio Tests (Sequential)"] -->|"-m 'asyncio and not browser'"| Async_Tests[Async Fetcher & Network Tests]
        
        Stage3["Parallel Static Tests"] -->|"-m 'not asyncio and not browser' -n auto"| Parser_Tests[Selector & Toolbelt Tests]
    end

    Browser_Tests ---|"File: tox.ini:19"| ToxIni_Browser
    Async_Tests ---|"File: tox.ini:21"| ToxIni_Async
    Parser_Tests ---|"File: tox.ini:23"| ToxIni_Parallel
```
Sources: [tox.ini:17-24]()

### The Three Stages Explained

1.  **Browser Tests ([tox.ini:19]())**: Run sequentially without parallelization to avoid browser conflicts, targeting tests marked with `-m "browser"`.
2.  **Asyncio Tests ([tox.ini:21]())**: Run sequentially targeting tests marked with `-m "asyncio and not browser"` to prevent GitHub CI nested event loop issues.
3.  **Parallel Static Tests ([tox.ini:23]())**: Run in parallel using `-n auto` (via `pytest-xdist`) for remaining tests (`-m "not asyncio and not browser"`), maximizing speed for synchronous parsers and utility toolbelts.

Sources: [tox.ini:17-24]()

---

## CI Workflow and Caching

The GitHub Actions workflow in [.github/workflows/tests.yml:37-141]() orchestrates test execution across matrix operating systems (`macos-latest`) and Python versions.

### CI Environment Setup
*   **Dependency Installation**: Installs pinned versions of `playwright==1.62.0` and `patchright==1.62.1` [.github/workflows/tests.yml:76]().
*   **Browser Provisioning**: Automatically installs Chromium binaries and system dependencies if cache misses occur [.github/workflows/tests.yml:98-106]().

### Multi-Layer Caching System

To minimize build times, Scrapling employs three cache layers:

| Cache Layer | Key Composition | Purpose |
|:---|:---|:---|
| **Pip Cache** | `pip` + `os` | Caches Python package installations [.github/workflows/tests.yml:68](). |
| **Playwright Cache** | `${{ runner.os }}-playwright-${{ version }}` | Stores browser binaries in `ms-playwright` [.github/workflows/tests.yml:85-93](). |
| **Tox Cache** | `tox-v1-${{ runner.os }}-py${{ version }}-${{ hashFiles('pyproject.toml', 'tox.ini') }}` | Persists `.tox` virtualenvs across runs [.github/workflows/tests.yml:109-114](). |

Sources: [.github/workflows/tests.yml:64-141]()

---

## Specialized Test Suites

### Configuration Validators and Session Tests
Tests in `tests/fetchers/test_validator.py` verify structural configuration bounds, removing obsolete options (such as `capture_xhr`), and enforcing valid parameters for `PlaywrightConfig` and `StealthConfig` [tests/fetchers/test_validator.py:13-138]().

### Response Handling and Conversion
`tests/fetchers/test_response_handling.py` tests `ResponseFactory` conversion methods from `curl_cffi`, Playwright, and Patchright responses, ensuring correct encoding extraction and HTTP method preservation [tests/fetchers/test_response_handling.py:60-180]().

### Browser Network & AI Tools Integration
`tests/ai/test_browser_network.py` validates MCP server schemas, request recording models (`NetworkRecorder`), and structured network tools for AI agents [tests/ai/test_browser_network.py:113-163]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        ValidatorTesting[Configuration Validation]
        ResponseHandling[Response Factory Conversion]
        NetworkAnalysis[Network Recorder & MCP Tools]
    end
    subgraph "Code Entity Space"
        ValidatorTesting --> validate_func[validate()]
        ValidatorTesting --> PlaywrightConfig_Class[PlaywrightConfig]
        ValidatorTesting --> StealthConfig_Class[StealthConfig]

        ResponseHandling --> ResponseFactory_Class[ResponseFactory]
        ResponseHandling --> from_http_request_meth[from_http_request()]
        ResponseHandling --> from_playwright_resp_meth[from_playwright_response()]

        NetworkAnalysis --> NetworkRecorder_Class[NetworkRecorder]
        NetworkAnalysis --> ScraplingMCPServer_Class[ScraplingMCPServer]
    end

    validate_func ---|"File: tests/fetchers/test_validator.py:13-39"|
    PlaywrightConfig_Class ---|"File: tests/fetchers/test_validator.py:45-131"|
    StealthConfig_Class ---|"File: tests/fetchers/test_validator.py:96-139"|

    ResponseFactory_Class ---|"File: tests/fetchers/test_response_handling.py:60-131"|
    from_http_request_meth ---|"File: tests/fetchers/test_response_handling.py:111-131"|
    from_playwright_resp_meth ---|"File: tests/fetchers/test_response_handling.py:132-169"|

    NetworkRecorder_Class ---|"File: tests/ai/test_browser_network.py:41-46"|
    ScraplingMCPServer_Class ---|"File: tests/ai/test_browser_network.py:20-38"|
```
Sources: [tests/fetchers/test_validator.py:13-138](), [tests/fetchers/test_response_handling.py:60-180](), [tests/ai/test_browser_network.py:20-163]()

---

# Page: Project Configuration and Build

# Project Configuration and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [Dockerfile](Dockerfile)
- [agent-skill/Scrapling-Skill/SKILL.md](agent-skill/Scrapling-Skill/SKILL.md)
- [agent-skill/Scrapling-Skill/examples/README.md](agent-skill/Scrapling-Skill/examples/README.md)
- [cleanup.py](cleanup.py)
- [pyproject.toml](pyproject.toml)
- [ruff.toml](ruff.toml)
- [scrapling/__init__.py](scrapling/__init__.py)
- [server.json](server.json)
- [setup.cfg](setup.cfg)

</details>



This document details the project configuration and build system for Scrapling. It covers the build system setup, dependency management, package metadata, version management, tool configurations, linting, and the lazy import mechanism that optimizes startup performance.

For information about the testing infrastructure and tox environments, see [Testing](#7.1). For CI/CD workflows and release processes, see [CI/CD and Release Process](#7.3).

## Build System

Scrapling uses a modern Python packaging configuration centered around `pyproject.toml` with `setuptools` as the build backend. The build system is specified in [pyproject.toml:1-3]():

```toml
[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"
```

This configuration follows PEP 517/518 standards for declarative build system requirements. The `setuptools>=61.0` requirement ensures support for modern `pyproject.toml` features.

**Build System Flow**

Title: "Scrapling Build and Packaging Flow"
```mermaid
graph TB
    subgraph "Build_Configuration"
        pyproject["pyproject.toml<br/>[build-system]"]
        setuptools["setuptools>=61.0"]
        wheel["wheel"]
    end
    
    subgraph "Build_Process"
        backend["setuptools.build_meta"]
        packages["Package Discovery<br/>[tool.setuptools.packages.find]"]
        metadata["Project Metadata<br/>[project]"]
        deps["Dependencies<br/>[project.dependencies]<br/>[project.optional-dependencies]"]
    end
    
    subgraph "Build_Artifacts"
        sdist["Source Distribution<br/>.tar.gz"]
        bdist["Wheel Distribution<br/>.whl"]
    end
    
    pyproject --> setuptools
    pyproject --> wheel
    setuptools --> backend
    backend --> packages
    backend --> metadata
    backend --> deps
    backend --> sdist
    backend --> bdist
    
    packages --> FindPackages["where=['.']<br/>include=['scrapling*']"]
```

Sources: [pyproject.toml:1-3](), [pyproject.toml:115-122]()

## Project Metadata

The project metadata is defined in the `[project]` table of `pyproject.toml`. This includes basic package information, classification, and URLs.

| Field | Value | Description |
|-------|-------|-------------|
| `name` | `"scrapling"` | Package name on PyPI |
| `version` | `"0.5"` | Static version number |
| `requires-python` | `">=3.10"` | Minimum Python version |
| `license` | `{file = "LICENSE"}` | BSD License |
| `readme` | `{file = "README.md"}` | Markdown readme |

**Key Metadata Fields:**

- **Authors/Maintainers**: Single author/maintainer defined at [pyproject.toml:12-17]()
- **Keywords**: Extensive keywords covering web scraping, automation, and AI at [pyproject.toml:18-34]()
- **Classifiers**: Detailed list covering Python versions 3.10-3.13, development status (Beta), and specific topics like AI and HTML processing at [pyproject.toml:36-62]()
- **URLs**: Project links including Homepage, Documentation, Discord, and Bug Tracker at [pyproject.toml:102-109]()

The `classifiers` field specifies:
- Operating System independence
- Development Status: 4 - Beta
- Target audience: Developers and Information Technology
- Python version support: 3.10 through 3.13
- Scientific/Engineering :: Artificial Intelligence [pyproject.toml:50]()

Sources: [pyproject.toml:5-62](), [pyproject.toml:102-109]()

## Dependency Management

Scrapling uses a modular dependency structure with core dependencies always installed and optional extras for specialized functionality.

**Dependency Architecture**

Title: "Scrapling Dependency Hierarchy"
```mermaid
graph TB
    subgraph "Core_Installation"
        core["pip install scrapling"]
        core_deps["Core Dependencies<br/>[project.dependencies]"]
        lxml["lxml>=6.1.1"]
        cssselect["cssselect>=1.5.0"]
        orjson["orjson>=3.11.8"]
        tld["tld>=0.13.2"]
        w3lib["w3lib>=2.4.1"]
        typing_ext["typing_extensions"]
    end
    
    subgraph "Optional_Extras"
        fetchers["pip install scrapling[fetchers]"]
        rag["pip install scrapling[rag]"]
        ai["pip install scrapling[ai]"]
        shell["pip install scrapling[shell]"]
        all["pip install scrapling[all]"]
    end
    
    subgraph "Fetchers_Extra_Dependencies"
        click["click>=8.3.0"]
        curl_cffi["curl_cffi>=0.16.1"]
        playwright["playwright>=1.62.0"]
        patchright["patchright>=1.62.1"]
        browserforge["browserforge>=1.2.4"]
        apify["apify-fingerprint-datapoints>=0.15.0"]
        msgspec["msgspec>=0.21.1"]
        anyio["anyio>=4.14.0"]
        protego["protego>=0.6.2"]
    end
    
    subgraph "AI_Extra_Dependencies"
        mcp["mcp>=2.0.0"]
        markdownify1["markdownify>=1.2.0"]
        ai_fetchers["scrapling[fetchers]"]
    end
    
    subgraph "Shell_Extra_Dependencies"
        ipython["IPython>=8.37"]
        markdownify2["markdownify>=1.2.0"]
        shell_fetchers["scrapling[fetchers]"]
    end
    
    core --> core_deps
    core_deps --> lxml
    core_deps --> cssselect
    core_deps --> orjson
    core_deps --> tld
    core_deps --> w3lib
    core_deps --> typing_ext
    
    fetchers --> click
    fetchers --> curl_cffi
    fetchers --> playwright
    fetchers --> patchright
    fetchers --> browserforge
    fetchers --> apify
    fetchers --> msgspec
    fetchers --> anyio
    fetchers --> protego
    
    rag --> markdownify1
    rag --> ai_fetchers
    
    ai --> mcp
    ai --> markdownify1
    ai --> ai_fetchers
    
    shell --> ipython
    shell --> markdownify2
    shell --> shell_fetchers
    
    all --> ai
    all --> shell
```

Sources: [pyproject.toml:63-100]()

### Core Dependencies

The core dependencies are required for the parser subsystem and basic utilities:

- **lxml**: HTML/XML parsing (>=6.1.1) [pyproject.toml:64]()
- **cssselect**: CSS selector support (>=1.5.0) [pyproject.toml:65]()
- **orjson**: High-performance JSON parsing (>=3.11.8) [pyproject.toml:66]()
- **tld**: Domain parsing (>=0.13.2) [pyproject.toml:67]()
- **w3lib**: Web utilities (>=2.4.1) [pyproject.toml:68]()
- **typing_extensions**: Type hinting support [pyproject.toml:69]()

### Optional Extras

Optional extras are defined in `[project.optional-dependencies]` [pyproject.toml:72-100]():

#### fetchers Extra
Enables HTTP and browser automation capabilities. Includes `curl_cffi>=0.16.1` for TLS impersonation, `playwright>=1.62.0` for standard automation, and `patchright>=1.62.1` for stealth browser support [pyproject.toml:73-83]().

#### rag / ai Extra
Enables integration with AI agents and Model Context Protocol.
- **rag**: Includes `markdownify` and `fetchers` [pyproject.toml:84-87]().
- **ai**: Includes `mcp>=2.0.0`, `markdownify`, and `fetchers` [pyproject.toml:88-92]().

#### shell Extra
Enables the interactive Scrapling shell. Includes `IPython>=8.37`, `markdownify`, and `fetchers` [pyproject.toml:93-97]().

#### all Extra
A meta-extra that installs both `ai` and `shell` (and thus all other dependencies) [pyproject.toml:98-100]().

Sources: [pyproject.toml:72-100]()

## Package Structure and Discovery

Scrapling uses `setuptools` for package discovery, configured to include all subpackages under the `scrapling` namespace.

**Package Discovery Configuration:**

```toml
[tool.setuptools]
zip-safe = false
include-package-data = true

[tool.setuptools.packages.find]
where = ["."]
include = ["scrapling*"]
```

This configuration [pyproject.toml:115-122]():
- Disables zip-safe installation for easier resource access.
- Enables `include-package-data` to bundle files like package data and resources.
- Restricts discovery to the `scrapling` directory and its children.

**Package Layout**

Title: "Codebase Directory and Configuration Structure"
```mermaid
graph TB
    root["Project Root"]
    scrapling_pkg["scrapling/<br/>(Main Package)"]
    init["__init__.py<br/>Lazy imports"]
    
    core["core/<br/>Custom types"]
    fetchers_mod["fetchers/<br/>Fetcher classes"]
    parser_mod["parser/<br/>Selector classes"]
    cli_mod["cli/<br/>CLI commands"]
    
    root --> scrapling_pkg
    scrapling_pkg --> init
    scrapling_pkg --> core
    scrapling_pkg --> fetchers_mod
    scrapling_pkg --> parser_mod
    scrapling_pkg --> cli_mod
    
    setup_cfg["setup.cfg<br/>(Legacy)"]
    pyproject["pyproject.toml<br/>(Primary Config)"]
    cleanup["cleanup.py<br/>(Dev Cleanup)"]
    
    root --> setup_cfg
    root --> pyproject
    root --> cleanup
```

Sources: [pyproject.toml:115-122](), [scrapling/__init__.py:35-37](), [cleanup.py:6-42]()

## Version Management

Scrapling uses a **static version strategy** to facilitate Docker layer caching [pyproject.toml:7-8](). The version `"0.5"` is synchronized across several files:

| File | Line | Purpose |
|------|------|---------|
| `pyproject.toml` | [8]() | Primary source for build systems |
| `scrapling/__init__.py` | [2]() | Runtime version string (`scrapling.__version__`) |
| `setup.cfg` | [3]() | Legacy metadata compatibility |
| `server.json` | [17]() | MCP server versioning |
| `agent-skill/Scrapling-Skill/SKILL.md` | [4]() | Agent skill versioning |

Sources: [pyproject.toml:7-8](), [scrapling/__init__.py:2](), [setup.cfg:3](), [server.json:17](), [agent-skill/Scrapling-Skill/SKILL.md:4]()

## Entry Points

Scrapling registers two console script entry points for command-line access [pyproject.toml:111-113]():

- `scrapling`: Maps to `scrapling.cli:main` (Primary CLI for extraction and installation).
- `scrapling-mcp`: Maps to `scrapling.cli:mcp` (Direct entry for the Model Context Protocol server).

Sources: [pyproject.toml:111-113]()

## Tool Configurations and Linting

The project defines settings for several development tools within configuration files:

- **mypy**: Configured for Python 3.10 with `check_untyped_defs = true` [pyproject.toml:123-128]().
- **pyright**: Configured for `basic` type checking, excluding `tests` and `benchmarks.py` [pyproject.toml:129-133]().
- **Ruff**: Configured in `ruff.toml` with a line length of 120, target version `py310`, and specific linting rules (`E`, `F`, `W`) [ruff.toml:1-24]().
- **Bandit**: Security linting configured via pre-commit hooks to scan code recursively using `.bandit.yml` [.pre-commit-config.yaml:1-6]().
- **Vermin**: Ensures Python 3.10+ compatibility via pre-commit hooks [.pre-commit-config.yaml:16-20]().

Sources: [pyproject.toml:123-133](), [ruff.toml:1-24](), [.pre-commit-config.yaml:1-20]()

## Lazy Import Mechanism

Scrapling implements a lazy import mechanism in `scrapling/__init__.py` to improve startup time by avoiding the immediate loading of heavy dependencies like Playwright or curl_cffi.

**Lazy Import Architecture**

Title: "Scrapling Lazy Import Resolution"
```mermaid
graph LR
    subgraph "User_Code"
        import_stmt["from scrapling import Fetcher"]
        usage["Fetcher.get(url)"]
    end
    
    subgraph "Init_Module_Execution"
        type_check["TYPE_CHECKING block<br/>Type hints only"]
        lazy_map["_LAZY_IMPORTS dict<br/>Module path mappings"]
        getattr_func["__getattr__(name)"]
        dir_func["__dir__()"]
    end
    
    subgraph "Lazy_Import_Resolution"
        check_name["name in _LAZY_IMPORTS?"]
        get_mapping["Get (module_path, class_name)"]
        import_module["__import__(module_path)"]
        get_class["getattr(module, class_name)"]
        return_class["Return class object"]
        raise_error["raise AttributeError"]
    end
    
    subgraph "Actual_Modules"
        fetchers_mod["scrapling.fetchers module"]
        parser_mod["scrapling.parser module"]
        custom_types["scrapling.core.custom_types module"]
    end
    
    import_stmt --> getattr_func
    getattr_func --> check_name
    check_name -->|Yes| get_mapping
    check_name -->|No| raise_error
    get_mapping --> import_module
    import_module --> fetchers_mod
    import_module --> parser_mod
    import_module --> custom_types
    import_module --> get_class
    get_class --> return_class
    return_class --> usage
```

Sources: [scrapling/__init__.py:1-37]()

### Implementation Details

The mechanism relies on the `__getattr__` function defined at the module level [scrapling/__init__.py:26-32](). When a user accesses an attribute like `Fetcher`, the function looks up the mapping in `_LAZY_IMPORTS` [scrapling/__init__.py:14-22](), imports the target module using `__import__`, and returns the requested class.

The `__dir__` function is also overridden to ensure that `dir(scrapling)` and IDE autocompletion show the lazily imported classes alongside the standard submodules [scrapling/__init__.py:35-37]().

Sources: [scrapling/__init__.py:14-37]()

## MCP Server Metadata

The `server.json` file provides standardized metadata for the Model Context Protocol [server.json:1-50](). It defines the server name as `io.github.D4Vinci/Scrapling` [server.json:3]() and specifies how AI tools should install the package using `uvx` [server.json:23]() or OCI registry packages [server.json:36]().

Sources: [server.json:1-50]()

## Docker Image Configuration

The `Dockerfile` defines the build process for the Scrapling Docker image, targeting a `python:3.12-slim-trixie` base image [Dockerfile:1](). It leverages `uv` for dependency management and `playwright` for browser installation.

**Key Dockerfile Steps:**

- **Base Image**: `python:3.12-slim-trixie` [Dockerfile:1]()
- **`uv` Installation**: Copies `uv` and `uvx` binaries from `ghcr.io/astral-sh/uv:latest` [Dockerfile:4]().
- **Environment Variables**: Sets `DEBIAN_FRONTEND`, `PYTHONUNBUFFERED`, and `PYTHONDONTWRITEBYTECODE` [Dockerfile:7-9]().
- **Dependency Installation**:
    - Copies `pyproject.toml` for layer caching [Dockerfile:14]().
    - Installs all dependencies (including optional extras) using `uv sync --no-install-project --all-extras --compile-bytecode` [Dockerfile:17-18]().
- **Source Code Copy**: Copies the entire project source code [Dockerfile:21]().
- **Browser Installation and Final Sync**:
    - Installs Playwright browser dependencies and Chromium using `uv run playwright install-deps chromium` and `uv run playwright install chromium` [Dockerfile:26-29]().
    - Performs a final `uv sync --all-extras --compile-bytecode` to ensure all project dependencies are installed and compiled [Dockerfile:30]().
    - Cleans up apt caches to reduce image size [Dockerfile:31-32]().
- **MCP Server Exposure**: Exposes port `8000` for the MCP server HTTP transport [Dockerfile:35]().
- **Entrypoint and Command**: Sets `uv run scrapling` as the `ENTRYPOINT` and `["--help"]` as the default `CMD` [Dockerfile:38-41]().

**Docker Build Flow**

Title: "Scrapling Docker Image Build Process"
```mermaid
graph TD
    A[FROM python:3.12-slim-trixie] --> B{COPY uv binaries}
    B --> C[Set ENV variables]
    C --> D[WORKDIR /app]
    D --> E[COPY pyproject.toml]
    E --> F[uv sync --no-install-project --all-extras]
    F --> G[COPY . .]
    G --> H[RUN apt-get update]
    H --> I[uv run playwright install-deps chromium]
    I --> J[uv run playwright install chromium]
    J --> K[uv sync --all-extras]
    K --> L[apt-get clean]
    L --> M[EXPOSE 8000]
    M --> N[ENTRYPOINT ["uv", "run", "scrapling"]]
    N --> O[CMD ["--help"]]
```

Sources: [Dockerfile:1-41]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/code-quality.yml](.github/workflows/code-quality.yml)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/release-and-publish.yml](.github/workflows/release-and-publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [agent-skill/Scrapling-Skill/SKILL.md](agent-skill/Scrapling-Skill/SKILL.md)
- [agent-skill/Scrapling-Skill/examples/README.md](agent-skill/Scrapling-Skill/examples/README.md)
- [pyproject.toml](pyproject.toml)
- [scrapling/__init__.py](scrapling/__init__.py)
- [server.json](server.json)
- [setup.cfg](setup.cfg)
- [tests/requirements.txt](tests/requirements.txt)
- [tox.ini](tox.ini)

</details>



This document details the continuous integration (CI) and continuous delivery (CD) pipelines implemented in Scrapling through GitHub Actions. The system automates cross-version testing, enforces strict code quality standards, builds multi-architecture Docker images, and handles automated releases to PyPI as well as Model Context Protocol (MCP) distribution channels.

## GitHub Actions Workflows

Scrapling uses four primary GitHub Actions workflows defined in `.github/workflows/`:

| Workflow | File | Purpose | Triggers |
|----------|------|---------|----------|
| **Tests** | `tests.yml` | Matrix testing (Python 3.10–3.13) on macOS | Push/PR to main/dev [.github/workflows/tests.yml:1-30]() |
| **Code Quality** | `code-quality.yml` | Security linting, formatting, compatibility, and type checking | Push/PR to main/dev, manual dispatch [.github/workflows/code-quality.yml:1-31]() |
| **Release & Publish** | `release-and-publish.yml` | GitHub Release creation and PyPI publishing | PR merged to main (title `v*`) [.github/workflows/release-and-publish.yml:1-9]() |
| **Docker Build** | `docker-build.yml` | Multi-arch Docker image building and pushing | PR merged to main or manual dispatch [.github/workflows/docker-build.yml:1-14]() |

**Sources:**
- [.github/workflows/tests.yml:1-30]()
- [.github/workflows/code-quality.yml:1-31]()
- [.github/workflows/release-and-publish.yml:1-9]()
- [.github/workflows/docker-build.yml:1-14]()

---

## Tests Workflow

The `tests.yml` workflow executes the test suite across a matrix of Python versions. It utilizes `tox` to manage isolated virtual environments and implements a multi-layer caching strategy.

### Test Matrix and Environment
The workflow runs on `macos-latest` to ensure full compatibility with browser-based automation fetchers in a desktop-like environment [.github/workflows/tests.yml:39-45](). It tests against Python versions 3.10, 3.11, 3.12, and 3.13 [.github/workflows/tests.yml:44-59]().

### Caching Strategy
To minimize execution time and stay within the 60-minute limit, the workflow caches three critical assets:
1. **Pip Dependencies**: Cached via `actions/setup-python@v6` [.github/workflows/tests.yml:64-72]().
2. **Playwright Browsers**: Caches the `ms-playwright` directory based on the installed Playwright version hash [.github/workflows/tests.yml:85-97]().
3. **Tox Environments**: Caches the `.tox` directory to prevent redundant dependency resolution [.github/workflows/tests.yml:109-118]().

### Tox Test Execution Logic
The `tox.ini` file defines how tests are partitioned using pytest markers to avoid resource contention and event-loop conflicts:

| Phase | Command Filter | Reason |
|-------|----------------|--------|
| **Browser Tests** | `pytest -m "browser"` | Run sequentially to avoid browser port and resource collisions [tox.ini:19-19](). |
| **Asyncio Tests** | `pytest -m "asyncio and not browser"` | Run sequentially to avoid nested event loop issues in CI [tox.ini:21-21](). |
| **Standard Tests** | `pytest -m "not asyncio and not browser" -n auto` | Run in parallel using `pytest-xdist` for maximum execution speed [tox.ini:23-23](). |

**Sources:**
- [.github/workflows/tests.yml:37-141]()
- [tox.ini:6-29]()

---

## Code Quality Workflow

The `code-quality.yml` workflow enforces rigorous code standards prior to merging. It executes on `ubuntu-latest` and runs several static analysis tools in parallel using `continue-on-error: true` to consolidate feedback into the `GITHUB_STEP_SUMMARY` [.github/workflows/code-quality.yml:37-111]().

### Static Analysis Suite
- **Bandit**: Scans codebase for common security issues using `.bandit.yml` [.github/workflows/code-quality.yml:63-71]().
- **Ruff**: Performs linting (`ruff check`) and formatting verification (`ruff format --check`) [.github/workflows/code-quality.yml:72-87]().
- **Vermin**: Validates strict Python 3.10+ language compatibility [.github/workflows/code-quality.yml:88-95]().
- **Mypy & Pyright**: Performs dual static type checking to guarantee type safety [.github/workflows/code-quality.yml:96-111]().

**Sources:**
- [.github/workflows/code-quality.yml:37-190]()

---

## Release, Publishing, and Distribution Channels

Scrapling automates releases to PyPI, GitHub Releases, and container registries upon successful merges to the `main` branch.

### PyPI and GitHub Releases
The `release-and-publish.yml` workflow triggers upon PR merges to `main` [.github/workflows/release-and-publish.yml:4-9](). 
1. **Version Extraction**: Extracts the version string from the PR title (must start with `v`, e.g., `v0.5`) [.github/workflows/release-and-publish.yml:36-47]().
2. **GitHub Release**: Uses `softprops/action-gh-release` to create a release tag matching the PR body notes [.github/workflows/release-and-publish.yml:48-58]().
3. **Build & Publish**: Uses Python's `build` to generate source tarballs (`sdist`) and binary wheels, publishing them to PyPI via Trusted Publishers (`pypa/gh-action-pypi-publish`) [.github/workflows/release-and-publish.yml:67-74]().

### Docker Distribution
The `docker-build.yml` workflow builds and pushes multi-architecture images (`linux/amd64`, `linux/arm64`) to Docker Hub (`pyd4vinci/scrapling`) and GitHub Container Registry (`ghcr.io/d4vinci/scrapling`) [.github/workflows/docker-build.yml:15-103](). Images are tagged using semver and branch metadata via `docker/metadata-action` [.github/workflows/docker-build.yml:66-87]().

### MCP Server Distribution (`server.json`)
Scrapling's Model Context Protocol (MCP) server integration is formally defined in `server.json` [server.json:1-49](). It specifies distribution packages for AI agents via two channels:
- **PyPI**: Invokable via `uvx` with package arguments pointing to `scrapling mcp` [server.json:18-34]().
- **OCI / Container Registry**: Invokable via `ghcr.io/d4vinci/scrapling` [server.json:35-48]().

**Sources:**
- [.github/workflows/release-and-publish.yml:1-74]()
- [.github/workflows/docker-build.yml:1-103]()
- [server.json:1-49]()

---

## CI/CD Data Flow and Architecture

### Pipeline to Code Entity Mapping

```mermaid
graph TD
    subgraph "GitHub_Actions_Workflows"
        Tests["tests.yml"]
        Quality["code-quality.yml"]
        Release["release-and-publish.yml"]
        Docker["docker-build.yml"]
    end

    subgraph "Configuration_Files"
        ToxConf["tox.ini"]
        BanditConf[".bandit.yml"]
        PyProj["pyproject.toml"]
        ServerJson["server.json"]
    end

    subgraph "Distribution_Channels"
        PyPI["PyPI (scrapling)"]
        GHCR["ghcr.io/d4vinci/scrapling"]
        DockerHub["docker.io/pyd4vinci/scrapling"]
        GHR["GitHub Releases"]
    end

    Tests --> ToxConf
    Quality --> BanditConf
    Quality --> PyProj
    Release --> PyProj
    Release --> GHR
    Release --> PyPI
    Docker --> GHCR
    Docker --> DockerHub
    ServerJson --> PyPI
    ServerJson --> GHCR
```

**Sources:**
- [.github/workflows/tests.yml:122-124]()
- [.github/workflows/code-quality.yml:68-69]()
- [.github/workflows/release-and-publish.yml:70-74]()
- [.github/workflows/docker-build.yml:16-17]()
- [server.json:18-48]()

### Automated Test Partitioning Logic

```mermaid
graph LR
    subgraph "Tox_Execution_tox_ini"
        Phase1["Phase 1: Browser Tests"]
        Phase2["Phase 2: Asyncio Tests"]
        Phase3["Phase 3: Standard Tests"]
    end

    subgraph "Test_Targets_and_Markers"
        BrowserMark["pytest -m 'browser'"]
        AsyncMark["pytest -m 'asyncio and not browser'"]
        ParallelMark["pytest -m 'not asyncio and not browser' -n auto"]
    end

    Phase1 --> BrowserMark
    Phase2 --> AsyncMark
    Phase3 --> ParallelMark
```

**Sources:**
- [tox.ini:17-23]()
- [.github/workflows/tests.yml:122-124]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/assets/cover_dark.png](docs/assets/cover_dark.png)
- [docs/assets/cover_dark.svg](docs/assets/cover_dark.svg)
- [docs/assets/cover_light.png](docs/assets/cover_light.png)
- [docs/assets/cover_light.svg](docs/assets/cover_light.svg)
- [docs/assets/favicon.ico](docs/assets/favicon.ico)
- [docs/assets/logo.png](docs/assets/logo.png)
- [docs/assets/main_cover.png](docs/assets/main_cover.png)
- [docs/locales/ar/ai/mcp-server.md](docs/locales/ar/ai/mcp-server.md)
- [docs/locales/de/ai/mcp-server.md](docs/locales/de/ai/mcp-server.md)
- [docs/locales/es/ai/mcp-server.md](docs/locales/es/ai/mcp-server.md)
- [docs/locales/fr/ai/mcp-server.md](docs/locales/fr/ai/mcp-server.md)
- [docs/locales/ja/ai/mcp-server.md](docs/locales/ja/ai/mcp-server.md)
- [docs/locales/ko/ai/mcp-server.md](docs/locales/ko/ai/mcp-server.md)
- [docs/locales/ko/cli/interactive-shell.md](docs/locales/ko/cli/interactive-shell.md)
- [docs/locales/ko/donate.md](docs/locales/ko/donate.md)
- [docs/locales/pt-BR/ai/mcp-server.md](docs/locales/pt-BR/ai/mcp-server.md)
- [docs/locales/ru/ai/mcp-server.md](docs/locales/ru/ai/mcp-server.md)
- [docs/locales/ru/cli/interactive-shell.md](docs/locales/ru/cli/interactive-shell.md)
- [docs/locales/ru/donate.md](docs/locales/ru/donate.md)
- [docs/locales/zh/ai/mcp-server.md](docs/locales/zh/ai/mcp-server.md)
- [docs/overrides/main.html](docs/overrides/main.html)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [zensical-base.yml](zensical-base.yml)
- [zensical.ar.yml](zensical.ar.yml)
- [zensical.de.yml](zensical.de.yml)
- [zensical.es.yml](zensical.es.yml)
- [zensical.fr.yml](zensical.fr.yml)
- [zensical.ja.yml](zensical.ja.yml)
- [zensical.ko.yml](zensical.ko.yml)
- [zensical.pt-BR.yml](zensical.pt-BR.yml)
- [zensical.ru.yml](zensical.ru.yml)
- [zensical.yml](zensical.yml)
- [zensical.zh.yml](zensical.zh.yml)

</details>



This page documents Scrapling's documentation architecture, build pipeline, dependency management, configuration files, localized documentation setup under `docs/locales`, API reference generation via `mkdocstrings`, and Read the Docs integration.

## Build System Architecture

Scrapling utilizes `zensical` as the primary documentation build orchestrator, combining MkDocs-based static site generation with localized config resolution for Read the Docs.

### Build and Deployment Pipeline

```mermaid
graph TD
    A["Markdown Files<br/>(docs/locales/)"] --> B["Language Config Selector<br/>(zensical.$READTHEDOCS_LANGUAGE.yml)"]
    B --> C["zensical build"]
    D["Python Source<br/>(scrapling/)"] --> E["mkdocstrings<br/>(Python Handler)"]
    C --> E
    E --> F["Static HTML Output<br/>(site/)"]
    F --> G["Read the Docs Deployment<br/>($READTHEDOCS_OUTPUT/html/)"]
```

**Sources:**
- [.readthedocs.yaml:12-25]()
- [zensical-base.yml:1-12]()

### Read the Docs Integration

The Read the Docs environment is configured via `.readthedocs.yaml`, specifying Ubuntu 24.04, Python 3.13, dependency installation, and dynamic configuration selection based on `$READTHEDOCS_LANGUAGE`.

| Pipeline Step | Configuration / Command | Source Reference |
|---|---|---|
| **OS & Runtime** | `os: ubuntu-24.04`, `python: "3.13"` | [.readthedocs.yaml:7-11]() |
| **Pre-build Install** | `pip install -r docs/requirements.txt`, `pip install ".[all]"` | [.readthedocs.yaml:13-15]() |
| **Config Resolution** | `case "$READTHEDOCS_LANGUAGE"` mapping to `zensical.yml`, `zensical.pt-BR.yml`, etc. | [.readthedocs.yaml:19-24]() |
| **Build Execution** | `zensical build --config-file "$config"` | [.readthedocs.yaml:25]() |
| **Post-build Export** | Copy `site/.` to `$READTHEDOCS_OUTPUT/html/` | [.readthedocs.yaml:26-28]() |

**Sources:**
- [.readthedocs.yaml:6-28]()

## Documentation Dependencies

Documentation build tools and extensions are pinned in `docs/requirements.txt`. These packages handle orchestration, Sphinx/Griffe docstring parsing, code formatting, and image optimization.

| Package | Version Constraint | Role in Documentation System |
|---|---|---|
| **`zensical`** | `>=0.0.70` | Primary orchestrator and theme wrapper [ docs/requirements.txt:1 ]() |
| **`mkdocstrings`** | `>=1.0.6` | Core API documentation generator [ docs/requirements.txt:2 ]() |
| **`mkdocstrings-python`** | `>=2.0.5` | Python AST parser and handler [ docs/requirements.txt:3 ]() |
| **`griffe-inherited-docstrings`** | `>=1.1.3` | Parent class docstring inheritance plugin [ docs/requirements.txt:4 ]() |
| **`griffe-runtime-objects`** | `>=0.3.1` | Runtime object inspection plugin [ docs/requirements.txt:5 ]() |
| **`griffe-sphinx`** | `>=0.2.1` | Sphinx-style docstring format support [ docs/requirements.txt:6 ]() |
| **`black`** | `>=26.1.0` | Code block formatter [ docs/requirements.txt:7 ]() |
| **`pngquant`** | `-` | Lossy PNG compressor for documentation assets [ docs/requirements.txt:8 ]() |

**Sources:**
- [docs/requirements.txt:1-8]()

## Configuration and Localized Documentation

Base configuration is defined in `zensical-base.yml`, which establishes site metadata, repository links, theme configurations (`docs/overrides`), dark/light palette features, and navigation tracking.

### Localization Structure

Scrapling supports multi-language documentation under `docs/locales/` with corresponding language configurations (e.g., `zensical.ko.yml`, `zensical.ru.yml`, `zensical.ja.yml`, `zensical.zh.yml`, `zensical.de.yml`, `zensical.fr.yml`, `zensical.pt-BR.yml`, `zensical.es.yml`, `zensical.ar.yml`). Alternate language mappings are declared within the base configuration.

```mermaid
graph LR
    Base["zensical-base.yml"] --> LangConfig["Language Configs<br/>(zensical.[lang].yml)"]
    LangConfig --> LocaleDir["Localized Markdown<br/>(docs/locales/[lang]/)"]
    LocaleDir --> RTD["Read the Docs Output"]
```

**Sources:**
- [zensical-base.yml:1-12]()
- [zensical-base.yml:116-146]()
- [.readthedocs.yaml:19-25]()

## API Reference Generation and Code Entity Mapping

API documentation is automatically compiled from Python docstrings using `mkdocstrings` configured within `zensical-base.yml`. The Python handler uses Griffe extensions to process Sphinx-style docstrings, resolve runtime objects, and merge class initializers.

### MkDocstrings Pipeline and Options

```mermaid
graph TD
    Config["zensical-base.yml"] --> Handler["plugins: mkdocstrings handlers: python"]
    Handler --> Options["Options:<br/>docstring_style: sphinx<br/>inherited_members: true<br/>merge_init_into_class: true"]
    Options --> Extensions["Griffe Extensions:<br/>griffe_runtime_objects<br/>griffe_sphinx<br/>griffe_inherited_docstrings"]
    Extensions --> Output["Generated API Reference HTML"]
```

**Sources:**
- [zensical-base.yml:70-100]()

### Code Entity Space Bridge

The following diagram bridges natural language API navigation to underlying Python classes and modules within the `scrapling` package:

```mermaid
graph TD
    DocRef["Documentation Reference"] --> SelectorClass["scrapling.parser.Selector"]
    DocRef --> CoreResponse["scrapling.core.Response"]
    DocRef --> FetcherModules["Fetcher Classes:<br/>scrapling.fetchers.Fetcher<br/>scrapling.fetchers.AsyncFetcher<br/>scrapling.fetchers.StealthyFetcher"]
    DocRef --> SpiderFramework["Spider Framework:<br/>scrapling.spiders.Spider<br/>scrapling.spiders.CrawlSpider"]
    
    SelectorClass -.-> ImplSel["scrapling/parser/"]
    CoreResponse -.-> ImplCore["scrapling/core.py"]
    FetcherModules -.-> ImplFetch["scrapling/fetchers/"]
    SpiderFramework -.-> ImplSpider["scrapling/spiders/"]
```

**Sources:**
- [zensical-base.yml:71-78]()

## Custom Overrides and Assets

Custom HTML templates, stylesheets, and assets are housed in `docs/overrides/` and `docs/assets/`.

### Custom Theme Components

- **Announcement Bar**: Configured via `docs/overrides/main.html` to inject sponsor banners (e.g., DataImpulse).
- **Social Metadata**: Injects OpenGraph (`og:title`, `og:image`) and Twitter Card (`twitter:card`, `twitter:image`) metadata into the `extrahead` block.
- **Favicon & Logo**: Stored under `docs/assets/logo.png` and `docs/assets/favicon.ico`.
- **Custom CSS/JS**: Enhanced styling and language routing via `docs/stylesheets/extra.css` and `docs/assets/javascripts/language-links.js`.

**Sources:**
- [docs/overrides/main.html:1-52]()
- [zensical-base.yml:13-20]()

---

# Page: Contributing and Project Governance

# Contributing and Project Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/02-feature_request.yml](.github/ISSUE_TEMPLATE/02-feature_request.yml)
- [.github/ISSUE_TEMPLATE/03-other.yml](.github/ISSUE_TEMPLATE/03-other.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [AI_POLICY.md](AI_POLICY.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/api-reference/custom-types.md](docs/api-reference/custom-types.md)
- [docs/api-reference/fetchers.md](docs/api-reference/fetchers.md)
- [docs/changelog.md](docs/changelog.md)
- [docs/donate.md](docs/donate.md)
- [docs/locales/ar/changelog.md](docs/locales/ar/changelog.md)
- [docs/locales/de/changelog.md](docs/locales/de/changelog.md)
- [docs/locales/es/changelog.md](docs/locales/es/changelog.md)
- [docs/locales/fr/changelog.md](docs/locales/fr/changelog.md)
- [docs/locales/ja/changelog.md](docs/locales/ja/changelog.md)
- [docs/locales/ko/changelog.md](docs/locales/ko/changelog.md)
- [docs/locales/pt-BR/changelog.md](docs/locales/pt-BR/changelog.md)
- [docs/locales/ru/changelog.md](docs/locales/ru/changelog.md)
- [docs/locales/zh/changelog.md](docs/locales/zh/changelog.md)
- [images/SerpApi.png](images/SerpApi.png)
- [images/SwiftProxy.png](images/SwiftProxy.png)
- [images/TWSC.png](images/TWSC.png)
- [images/TikHub.jpg](images/TikHub.jpg)
- [images/cloro.jpg](images/cloro.jpg)
- [images/evomi.png](images/evomi.png)

</details>



This page outlines the guidelines and policies for contributing to the Scrapling project, covering everything from reporting bugs to submitting code. It also details the project's governance, including its AI policy, code of conduct, roadmap, release tracking, and how project sponsorship and image assets are managed.

## Contributing Guidelines

Scrapling welcomes contributions from everyone. Whether you're reporting bugs, suggesting features, improving documentation, or writing code, your input is valuable [CONTRIBUTING.md:3-5]().

### Ways to Contribute

*   **Report Bugs and Request Features**: Use the [GitHub issues](https://github.com/D4Vinci/Scrapling/issues)() to report any issues you encounter or propose new features following the provided issue templates [CONTRIBUTING.md:11-12]().
*   **Blog about Scrapling**: Share your experiences and use cases of Scrapling to help new users and increase project visibility [CONTRIBUTING.md:13-14]().
*   **Join the Community**: Engage with other users and developers on the [Discord community](https://discord.gg/EMgGbDceNQ)() to discuss ideas and improvements [CONTRIBUTING.md:15-16]().
*   **Review Documentation Translations**: If you are not a developer, you can help by reviewing translations of the documentation in `docs/` [CONTRIBUTING.md:17-18]().

Sources: [CONTRIBUTING.md:3-18]()

### Making a Pull Request

To ensure your Pull Request (PR) is accepted, adhere to the following requirements:

*   **Base Branch**: All PRs must be made against the `dev` branch, not `main` [CONTRIBUTING.md:19-20]().
*   **Testing**: Your code must pass all existing unit tests via `tox` across all supported Python versions [CONTRIBUTING.md:21-22]().
*   **Code Quality**: Code must pass `mypy` and `pyright` static type checks, as well as code style checks enforced by GitHub CI [CONTRIBUTING.md:23-24]().
*   **AI Contribution Policy**: If you use AI assistance, you must disclose it in your PR or issue, referencing `AI_POLICY.md` [CONTRIBUTING.md:25-26]().
*   **Code Clarity**: Keep your code clean with explanations for complex parts, and use a separate virtual environment [CONTRIBUTING.md:27-28]().
*   **New Features**: Include tests for any new features you add [CONTRIBUTING.md:29]().
*   **Bug Fixes**: Provide code that reproduces the bug you are fixing [CONTRIBUTING.md:30]().
*   **Spider Templates**: Generic spider templates for platforms with uniform structures are welcome; single-site scrapers are excluded [CONTRIBUTING.md:31-32]().
*   **Coding Style**: Follow the coding style guidelines outlined below [CONTRIBUTING.md:33]().
*   **Avoid Duplication**: Check for existing PRs addressing the same issue [CONTRIBUTING.md:34-35]().
*   **Design Choices**: Discuss proposed changes to design choices prior to implementation [CONTRIBUTING.md:36]().

Sources: [CONTRIBUTING.md:19-36]()

### Finding Work

If you're looking for tasks to contribute, consider these options:

*   **Good First Issues**: Check the [contribution GitHub page](https://github.com/D4Vinci/Scrapling/contribute)() for issues tagged as `good first issue` [CONTRIBUTING.md:36-37]().
*   **Help Wanted Issues**: Explore issues tagged as `help wanted` [CONTRIBUTING.md:38-39]().
*   **Increase Test Coverage**: Target test coverage improvements (currently around 90-92%) [CONTRIBUTING.md:40-41]().
*   **Discord Community**: Ask for guidance in the `#help` channel on Discord [CONTRIBUTING.md:42]().

Sources: [CONTRIBUTING.md:36-42]()

### Coding Style

Scrapling enforces a consistent coding style across the codebase:

*   **Pre-commit Hooks**: Install `pre-commit` and run `pre-commit install` to automatically invoke `ruff`, `bandit`, and `vermin` hooks prior to commits [CONTRIBUTING.md:42-46]().
*   **Type Hints**: Use type hints for clarity, verified statically via `pyright` and `mypy` [CONTRIBUTING.md:47-49]().
*   **Conventional Commits**: Follow conventional commit message prefixes (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`) [CONTRIBUTING.md:50-54]().
*   **Author Information**: Do not include personal names in source files; Git handles authorship metadata [CONTRIBUTING.md:67-68]().

Sources: [CONTRIBUTING.md:42-68]()

### Development Setup

To set up your development environment:

1.  **Fork and Clone**: Fork the repository and clone your fork [CONTRIBUTING.md:73-78]().
2.  **Virtual Environment**: Create a virtual environment and install development extras:
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    pip install -e ".[all]"
    pip install -r tests/requirements.txt
    ```
    [CONTRIBUTING.md:80-85]()
3.  **Browser Dependencies**: Run `scrapling install` to provision browser binaries [CONTRIBUTING.md:88-90]().
4.  **Pre-commit Hooks**: Set up hooks via `pre-commit install` [CONTRIBUTING.md:93-96]().

Sources: [CONTRIBUTING.md:70-96]()

### Testing

Scrapling includes a comprehensive test suite executed via `pytest`. Dependencies and plugins are defined in `tests/requirements.txt` [CONTRIBUTING.md:111-114]().

Sources: [CONTRIBUTING.md:111-114]()

```mermaid
graph TD
    A["Developer Environment"] --> B["git clone (dev branch)"]
    B --> C["python -m venv .venv"]
    C --> D["pip install -e '.[all]'"]
    D --> E["scrapling install"]
    E --> F["pre-commit install"]
    F --> G["pytest tests/ (tox / CI)"]
    
    subgraph "Quality Checks"
        G --> H["ruff / bandit / vermin"]
        G --> I["pyright / mypy"]
    end
```
Sources: [CONTRIBUTING.md:73-114]()

## AI Contribution Policy

The project maintains a strict policy regarding AI-assisted contributions. Any use of AI tools (e.g., LLMs, GitHub Copilot) must be explicitly disclosed in the pull request or issue description, including:

*   The specific AI tool(s) utilized.
*   The extent and scope of assistance (e.g., code generation, docstring creation, refactoring).
*   Confirmation that the resulting code has been thoroughly reviewed by a human contributor for correctness, security vulnerabilities, and adherence to codebase standards.

Sources: [AI_POLICY.md]()

## Code of Conduct

All participants and contributors are expected to uphold the project's Code of Conduct, ensuring an open, inclusive, respectful, and harassment-free community environment across all channels including GitHub and Discord.

Sources: [CODE_OF_CONDUCT.md]()

## Issue and Pull Request Templates

To maintain consistency and issue triage efficiency, Scrapling provides standardized templates:

*   **Bug Report Template (`.github/ISSUE_TEMPLATE/01-bug_report.yml`)**: Captures environment details, reproduction steps, expected/actual behavior, and tracebacks.
*   **Feature Request Template (`.github/ISSUE_TEMPLATE/02-feature_request.yml`)**: Gathers use-case details and proposed API designs.
*   **Pull Request Template (`.github/PULL_REQUEST_TEMPLATE.md`)**: Enforces validation checks, test verification, and AI disclosure statements.

Sources: [.github/ISSUE_TEMPLATE/01-bug_report.yml](), [.github/ISSUE_TEMPLATE/02-feature_request.yml](), [.github/PULL_REQUEST_TEMPLATE.md]()

## Project Roadmap

The project roadmap (`ROADMAP.md`) outlines completed milestones and future engineering objectives:

*   **Completed Milestones**:
    *   Test coverage expansion and directory structuring [ROADMAP.md:2-3]().
    *   Documentation expansion and Read the Docs publishing [ROADMAP.md:4-6]().
    *   Dynamic browser automation fetchers and advanced Selector methods (`find_similar()`, `.filter()`) [ROADMAP.md:5-9]().
*   **Pending Objectives**:
    *   Scrapy plugin/decorator integration to replace `parsel` [ROADMAP.md:7]().
    *   Automated pagination URL detection [ROADMAP.md:10]().
    *   Schema auto-detection and manipulation [ROADMAP.md:11]().
    *   Meta-element based `analyzer` agent [ROADMAP.md:12]().

Sources: [ROADMAP.md:1-14]()

## Sponsor and Image Assets

Scrapling is supported by corporate and individual sponsors through GitHub Sponsors and Buy Me a Coffee [docs/donate.md:5-10]().

### Sponsorship Tiers

| Tier | Monthly Contribution | Placement & Perks |
| :--- | :--- | :--- |
| **Silver** | $100 / month | Logo featured at the top of Scrapling's project page, PyPI page, and Docker image page [docs/donate.md:17-22]() |
| **Gold** | $200 / month | Silver perks + top sponsor logo on the main documentation website [docs/donate.md:23-29]() |
| **Platinum** | $300 / month | Gold perks + prominent top placement with a 25-word description, Discord partner role, social announcements, and release notes shoutouts [docs/donate.md:30-37]() |

Sources: [docs/donate.md:1-37]()

### Image Assets

The `images/` directory stores brand and sponsor logos used across documentation and promotional materials (e.g., `images/SerpApi.png`, `images/evomi.png`, `images/TWSC.png`, `images/TikHub.jpg`) [images/SerpApi.png:1-44](), [images/evomi.png:1-32](), [images/TWSC.png:1-27](), [images/TikHub.jpg:1-34]().

```mermaid
graph TD
    subgraph "Funding Platforms"
        A["GitHub Sponsors"] --> B("Sponsorship Tiers")
        C["Buy Me a Coffee"] --> B
    end

    subgraph "Code & Docs Assets"
        D["images/SerpApi.png"] --> G["Project README & Docs"]
        E["images/evomi.png"] --> G
        F["images/TWSC.png"] --> G
    end

    subgraph "Tiers"
        B --> H["Silver Tier ($100)"]
        B --> I["Gold Tier ($200)"]
        B --> J["Platinum Tier ($300)"]
    end

    H --> G
    I --> G
    J --> G
```
Sources: [docs/donate.md:1-37](), [images/SerpApi.png:1-44](), [images/evomi.png:1-32](), [images/TWSC.png:1-27](), [images/TikHub.jpg:1-34]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README_AR.md](docs/README_AR.md)
- [docs/README_CN.md](docs/README_CN.md)
- [docs/README_DE.md](docs/README_DE.md)
- [docs/README_ES.md](docs/README_ES.md)
- [docs/README_FR.md](docs/README_FR.md)
- [docs/README_JP.md](docs/README_JP.md)
- [docs/README_KR.md](docs/README_KR.md)
- [docs/README_PT_BR.md](docs/README_PT_BR.md)
- [docs/README_RU.md](docs/README_RU.md)
- [docs/index.md](docs/index.md)
- [scrapling/core/_shell_signatures.py](scrapling/core/_shell_signatures.py)
- [scrapling/core/_types.py](scrapling/core/_types.py)
- [scrapling/core/custom_types.py](scrapling/core/custom_types.py)
- [scrapling/core/storage.py](scrapling/core/storage.py)
- [scrapling/core/translator.py](scrapling/core/translator.py)
- [scrapling/engines/_browsers/_base.py](scrapling/engines/_browsers/_base.py)
- [scrapling/engines/_browsers/_page.py](scrapling/engines/_browsers/_page.py)
- [scrapling/engines/_browsers/_stealth.py](scrapling/engines/_browsers/_stealth.py)
- [scrapling/engines/_browsers/_types.py](scrapling/engines/_browsers/_types.py)
- [scrapling/engines/_browsers/_validators.py](scrapling/engines/_browsers/_validators.py)
- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/engines/toolbelt/custom.py](scrapling/engines/toolbelt/custom.py)
- [scrapling/fetchers/stealth_chrome.py](scrapling/fetchers/stealth_chrome.py)
- [scrapling/parser.py](scrapling/parser.py)
- [scrapling/spiders/cache.py](scrapling/spiders/cache.py)
- [scrapling/spiders/checkpoint.py](scrapling/spiders/checkpoint.py)
- [scrapling/spiders/engine.py](scrapling/spiders/engine.py)
- [scrapling/spiders/result.py](scrapling/spiders/result.py)
- [scrapling/spiders/spider.py](scrapling/spiders/spider.py)
- [scrapling/spiders/throttle.py](scrapling/spiders/throttle.py)
- [tests/spiders/test_cache.py](tests/spiders/test_cache.py)
- [tests/spiders/test_force_stop_checkpoint.py](tests/spiders/test_force_stop_checkpoint.py)
- [tests/spiders/test_throttle.py](tests/spiders/test_throttle.py)

</details>



This glossary defines technical terms, internal jargon, and domain-specific concepts used throughout the Scrapling codebase. It serves as a reference for onboarding engineers to understand the implementation details, system boundaries, and data flow of the framework.

## Core Concepts

### Adaptive Parsing
A feature that allows the `Selector` to relocate elements even if the target website's DOM structure has mutated or changed over time. It leverages a similarity algorithm and a persistent storage backend to "remember" elements from previous successful extractions.
*   **Implementation**: Controlled via the `adaptive` and `auto_save` parameters in `Selector` methods like `css` or `xpath` [scrapling/parser.py:915-948]().
*   **Storage**: Defaults to an internal SQLite database managed by `SQLiteStorageSystem` [scrapling/core/storage.py:10-12]().
*   **Logic**: Uses `SequenceMatcher` to compute string and structural similarity between stored element signatures and current candidates [scrapling/parser.py:4-16]().

### Fetcher
The high-level unified interface for making HTTP and browser-based requests. Scrapling provides static HTTP fetchers and browser-driven fetchers.
*   **Base Class**: `BaseFetcher` [scrapling/fetchers.py:64-67]().
*   **Lazy Loading**: Fetchers are lazily imported via module-level loading proxies to maintain a lightweight initial package footprint [scrapling/__init__.py:14-23]().
*   **Unified Interface**: All fetcher implementations yield a `Response` object that integrates seamlessly with `Selector` parsing facilities [scrapling/spiders/request.py:13-18]().

### Stealthy Headers
A mechanism to automatically generate realistic browser headers (such as `User-Agent`, `Sec-CH-UA`, and accept headers) to evade static analysis and fingerprinting tools.
*   **Logic**: Handled by `_headers_job` within the static engine [scrapling/engines/static.py:167-210]() and the `generate_headers` helper utility [scrapling/engines/toolbelt/fingerprints.py:30-33]().
*   **Impersonation**: Static fetchers integrate `curl_cffi` to accurately mimic browser TLS ciphers and protocol handshakes [scrapling/engines/static.py:106-128]().

Sources: [scrapling/parser.py:4-16](), [scrapling/core/storage.py:10-12](), [scrapling/fetchers.py:64-67](), [scrapling/__init__.py:14-23](), [scrapling/spiders/request.py:13-18](), [scrapling/engines/static.py:106-210](), [scrapling/engines/toolbelt/fingerprints.py:30-33]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CDP** | Chrome DevTools Protocol. Used to connect to existing local or remote browser instances via a WebSocket URL. | [scrapling/engines/_browsers/_controllers.py:78-80]() |
| **FP** | Fingerprint. A hash representing request parameters used to deduplicate requests in spiders based on URL, method, and headers. | [scrapling/spiders/scheduler.py:40-44]() |
| **Page Pool** | A resource management mechanism that reuses browser tabs and pages to optimize throughput and limit memory overhead. | [scrapling/engines/_browsers/_page.py:21-40]() |
| **SID** | Session ID. A unique string identifier for a persistent session state (cookies, local storage, browser context) within the Spider framework. | [scrapling/spiders/request.py:13-18]() |
| **TLS Impersonation** | Mimicking the exact cryptographic handshake, ciphers, and TLS extensions of targeted browsers (e.g., Chrome, Safari) to bypass server-side bot detection. | [scrapling/engines/static.py:72-128]() |
| **XHR Capture** | Intercepting and buffering background XMLHttpRequests or Fetch API payloads executed during browser rendering. | [scrapling/engines/_browsers/_base.py:157-187]() |
| **MCP** | Model Context Protocol. A standardized protocol allowing AI agents to interact with tool suites. Scrapling exposes its scraping tools via an MCP server. | [scrapling/core/ai.py:182-185]() |
| **AutoThrottle** | An engine component that dynamically tunes crawl rates per domain based on real-time response latency and rate-limit/blocking signals. | [scrapling/spiders/throttle.py:10-25]() |

Sources: [scrapling/engines/_browsers/_controllers.py:78-80](), [scrapling/spiders/scheduler.py:40-44](), [scrapling/engines/_browsers/_page.py:21-40](), [scrapling/spiders/request.py:13-18](), [scrapling/engines/static.py:72-128](), [scrapling/engines/_browsers/_base.py:157-187](), [scrapling/core/ai.py:182-185](), [scrapling/spiders/throttle.py:10-25]()

---

## System Architecture Mapping

The following diagrams bridge natural language request flows and system concepts to concrete code entities in the codebase.

### Fetcher Subsystem Flow
This diagram maps high-level user request execution down to the underlying `FetcherSession`, network layer, and `ResponseFactory` conversion.

```mermaid
graph TD
    UserCode["UserCode"] -->| "Fetcher.fetch()" | FetcherClass["scrapling.fetchers.Fetcher"]
    FetcherClass -->| "instantiates" | SessionClass["scrapling.engines.static.FetcherSession"]
    SessionClass -->| "merges args" | ConfigLogic["scrapling.engines.static._ConfigurationLogic._merge_request_args"]
    ConfigLogic -->| "request" | CurlClient["curl_cffi.requests.Session"]
    CurlClient -->| "raw response" | ResponseFactory["scrapling.engines.toolbelt.convertor.ResponseFactory"]
    ResponseFactory -->| "wraps" | ResponseObj["scrapling.spiders.request.Response"]
    ResponseObj -->| "returns" | UserCode
```
Sources: [scrapling/fetchers.py:64-120](), [scrapling/engines/static.py:49-164](), [scrapling/engines/toolbelt/convertor.py:16-28](), [scrapling/spiders/request.py:13-18]()

### MCP Server Tool Integration
This diagram maps AI agent tool calls to internal session wrappers and dynamic fetcher implementations.

```mermaid
graph TD
    AIAgent["AI_Agent"] -->| "call_tool('fetch')" | MCPServerFetch["scrapling.core.ai.ScraplingMCPServer.fetch"]
    MCPServerFetch -->| "uses" | AsyncSession["scrapling.fetchers.AsyncDynamicSession"]
    AIAgent -->| "call_tool('open_session')" | MCPServerSession["scrapling.core.ai.ScraplingMCPServer.open_session"]
    MCPServerSession -->| "creates" | SessionEntry["scrapling.core.ai._SessionEntry"]
    SessionEntry -->| "wraps" | FetcherSession["scrapling.fetchers.FetcherSession"]
```
Sources: [scrapling/core/ai.py:182-250](), [scrapling/fetchers.py:130-150]()

---

## Domain Specific Logic

### Text Handlers
Scrapling wraps extracted text strings inside specialized container classes `TextHandler` and `TextHandlers` (a list wrapper) to streamline common extraction post-processing steps.
*   **Methods**: Includes `clean()` for whitespace normalization, `re()` for regular expression matching, and `json()` for deserializing embedded JSON payloads [scrapling/core/custom_types.py:29-183]().
*   **Implementation**: `TextHandler` inherits natively from Python's builtin `str` type while adding specialized operator overrides and convenience extraction methods [scrapling/core/custom_types.py:31-33]().

### Selector Configuration
The `selector_config` structure is a configuration dictionary passed through parsing layers to dictate how `Selector` and `Response` instances parse raw markup.
*   **Parameters**: Encapsulates `huge_tree` (libxml2 memory exhaustion guard), `adaptive` mode switches, and backend `storage` configurations [scrapling/parser.py:80-117]().
*   **Propagation**: Propagated seamlessly from `Fetcher` endpoints [scrapling/fetchers.py:75-80]() through `FetcherSession` [scrapling/engines/static.py:87-90]() into the `ResponseFactory` [scrapling/engines/toolbelt/convertor.py:27-30]().

### Browser Configuration Structs
Browser automation launch settings are strictly validated using `msgspec.Struct` definitions to ensure type safety prior to spawning Playwright processes.
*   **PlaywrightConfig**: Houses standard browser parameters such as `headless`, `timeout`, and `proxy` [scrapling/engines/_browsers/_validators.py:59-91]().
*   **StealthConfig**: Augments standard configurations with anti-detection switches such as `solve_cloudflare`, `block_webrtc`, and `hide_canvas` [scrapling/engines/_browsers/_validators.py:144-156]().
*   **Validation**: Implements `__post_init__` hooks for executable verification and domain blocklist merging [scrapling/engines/_browsers/_validators.py:96-142]().

### MCP Server and AI Integration
The MCP server layer exposes a structured bridge enabling LLMs to execute isolated scraping workflows safely.
*   **Session Management**: Supports `static`, `dynamic`, and `stealthy` session states encapsulated via `_SessionEntry` [scrapling/core/ai.py:131-135]().
*   **Tool Mapping**: Maps natural language instructions directly to underlying execution verbs like `make_request`, `fetch`, or `stealthy_fetch` [scrapling/core/ai.py:21-26]().
*   **Response Translation**: Leverages `_translate_response` to serialize internal `Response` structures into clean `ResponseModel` instances suitable for LLM consumption, complete with control-character sanitization [scrapling/core/ai.py:137-153]().

Sources: [scrapling/core/custom_types.py:29-183](), [scrapling/parser.py:80-117](), [scrapling/fetchers.py:75-80](), [scrapling/engines/static.py:87-90](), [scrapling/engines/toolbelt/convertor.py:27-30](), [scrapling/engines/_browsers/_validators.py:59-156](), [scrapling/core/ai.py:21-153]()