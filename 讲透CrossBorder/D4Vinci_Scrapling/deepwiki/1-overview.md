<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · page 1 Overview · fetched 2026-11-17 -->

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

