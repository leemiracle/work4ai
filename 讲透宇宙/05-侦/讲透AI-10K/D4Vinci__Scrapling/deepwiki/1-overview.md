<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [README.md](README.md)
- [agent-skill/Scrapling-Skill/SKILL.md](agent-skill/Scrapling-Skill/SKILL.md)
- [agent-skill/Scrapling-Skill/examples/README.md](agent-skill/Scrapling-Skill/examples/README.md)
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
- [pyproject.toml](pyproject.toml)
- [scrapling/__init__.py](scrapling/__init__.py)
- [server.json](server.json)
- [setup.cfg](setup.cfg)

</details>



The purpose of this page is to introduce Scrapling, its core philosophy, main features, and high-level architecture, including static HTTP fetching, stealthy browser automation, HTML parsing, and the concurrent spider framework. Scrapling is designed as an adaptive, high-performance web scraping framework for Python 3.10+ [pyproject.toml:5-35](). 

For installation instructions and dependency groups, see [Installation and Setup](#1.1). For hands-on code examples, see [Quick Start Guide](#1.2). For deep architectural patterns of subsystems, see [Architecture Overview](#1.3).

Sources: [README.md:65-70](), [docs/index.md:24-29](), [pyproject.toml:5-35]()

## Core Architecture and Entry Points

Scrapling organizes its functionality into primary subsystems accessed through multiple user entry points. The framework uses lazy imports in `scrapling/__init__.py` to defer loading heavy dependencies until needed, significantly reducing initial import time and memory footprint.

Diagram: Scrapling Entry Points and Subsystems
```mermaid
graph TB
    subgraph EntryPoints["User Entry Points"]
        PythonAPI["Python API<br/>`from scrapling import Fetcher`"]
        CLI["CLI Commands<br/>`scrapling extract/shell/install`"]
        Shell["Interactive Shell<br/>`scrapling shell`"]
        MCP["MCP Server<br/>`scrapling-mcp`"]
    end
    
    subgraph CoreSystems["Core Subsystems"]
        FetcherSys["Fetcher Subsystem<br/>`scrapling.fetchers`"]
        ParserSys["Parser Subsystem<br/>`scrapling.parser`"]
        SpiderSys["Spider Framework<br/>`scrapling.spiders`"]
    end
    
    subgraph KeyClasses["Primary Classes"]
        Fetcher["`Fetcher` / `AsyncFetcher`<br/>Static HTTP + TLS"]
        StealthyFetcher["`StealthyFetcher` / `AsyncStealthyFetcher`<br/>Browser Automation & Stealth"]
        Selector["`Selector` / `Selectors`<br/>HTML Parsing"]
        Response["`Response`<br/>Inherits from Selector"]
        Spider["`Spider`<br/>Crawl Orchestration"]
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

## Progressive Fetcher Hierarchy

Scrapling implements a tiered fetcher system where each level adds capabilities while maintaining a unified `Response` interface. Users can start with lightweight static HTTP requests and upgrade to full browser automation without changing downstream parsing logic.

Diagram: Progressive Fetcher Hierarchy
```mermaid
graph LR
    subgraph Level1["Level 1: Static HTTP"]
        FetcherClass["`Fetcher` / `AsyncFetcher`"]
        FetcherFeatures["• `curl_cffi` backend<br/>• TLS fingerprinting<br/>• HTTP/3 support"]
        FetcherUseCase["Use: Static sites<br/>No JavaScript"]
        FetcherSession["`FetcherSession`<br/>Connection pooling"]
    end
    
    subgraph Level2["Level 2: Stealthy Browser Automation"]
        StealthyClass["`StealthyFetcher` / `AsyncStealthyFetcher`"]
        StealthyFeatures["• Playwright/Patchright backend<br/>• Cloudflare challenge solving<br/>• CDP connection & real Chrome"]
        StealthyUseCase["Use: JS-heavy or protected sites<br/>Anti-bot bypass"]
        StealthySession["`StealthySession` / `AsyncStealthySession`"]
    end
    
    FetcherClass --> FetcherFeatures
    FetcherFeatures --> FetcherUseCase
    FetcherUseCase --> FetcherSession
    
    StealthyClass --> StealthyFeatures
    StealthyFeatures --> StealthyUseCase
    StealthyUseCase --> StealthySession
    
    FetcherSession -.upgrade.-> StealthySession
    
    UnifiedResponse["`Response` Object<br/>Inherits from `Selector`<br/>Same API across all levels"]
    
    FetcherClass --> UnifiedResponse
    StealthyClass --> UnifiedResponse
```
Sources: [README.md:65-75](), [docs/index.md:25-35](), [scrapling/__init__.py:14-23]()

All fetcher classes return a `Response` instance that inherits from `Selector`, ensuring parsing methods like `css()` and `xpath()` operate identically across fetching tiers [README.md:73-76](), [scrapling/__init__.py:14-23]().

Sources: [README.md:65-76](), [docs/index.md:25-35](), [scrapling/__init__.py:14-23]()

## Key Components and Implementation Classes

The following table maps system concepts to their concrete implementation classes and configuration objects in the codebase:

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

Scrapling relies on three core design principles:
1. **Progressive Enhancement**: Start with lightweight `Fetcher` requests for speed, upgrading to `StealthyFetcher` only when JavaScript execution or anti-bot challenge solving is required [README.md:65-76]().
2. **Unified Interface**: All fetchers return `Response` objects inheriting from `Selector`, guaranteeing consistent downstream parsing logic [docs/index.md:24-35]().
3. **Adaptive Intelligence**: Parsers use similarity algorithms to relocate elements after structural website changes, lowering maintenance burdens [docs/index.md:105]().

Sources: [README.md:65-76](), [docs/index.md:24-35](), [scrapling/__init__.py:27-33]()

## Installation and Dependency Structure

Scrapling uses optional dependency extras configured in `pyproject.toml` to keep core installation lightweight [pyproject.toml:63-100]().

Diagram: Installation Dependency Graph
```mermaid
graph TB
    Core["Core Package<br/>`pip install scrapling`"]
    CoreDeps["Core Dependencies:<br/>• `lxml >= 6.1.1`<br/>• `cssselect >= 1.5.0`<br/>• `orjson >= 3.11.8`<br/>• `w3lib >= 2.4.1`"]
    
    Fetchers["Fetchers Extra<br/>`pip install scrapling[fetchers]`"]
    FetchersDeps["Fetcher Dependencies:<br/>• `curl_cffi >= 0.16.1`<br/>• `playwright >= 1.62.0`<br/>• `patchright >= 1.62.1`<br/>• `browserforge >= 1.2.4`"]
    BrowserInstall["`scrapling install`<br/>Downloads browsers"]
    
    AI["AI Extra<br/>`pip install scrapling[ai]`"]
    AIDeps["• `mcp >= 2.0.0`<br/>• `markdownify >= 1.2.0`<br/>+ fetchers"]
    
    Shell["Shell Extra<br/>`pip install scrapling[shell]`"]
    ShellDeps["• `IPython >= 8.37`<br/>• `markdownify >= 1.2.0`<br/>+ fetchers"]
    
    All["All Features<br/>`pip install scrapling[all]`"]
    
    Core --> CoreDeps
    Fetchers --> FetchersDeps
    FetchersDeps --> BrowserInstall
    AI --> AIDeps
    Shell --> ShellDeps
    All --> AIDeps
    All --> ShellDeps
```
Sources: [pyproject.toml:63-100](), [README.md:114-124]()

For complete setup instructions, see [Installation and Setup](#1.1). For high-level architecture details, see [Architecture Overview](#1.3).

Sources: [README.md:41-60](), [docs/index.md:30-50]()

---

