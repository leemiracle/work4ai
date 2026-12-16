# Page: Overview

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
- [docs/README_AR.md](docs/README_AR.md)
- [docs/README_CN.md](docs/README_CN.md)
- [docs/README_DE.md](docs/README_DE.md)
- [docs/README_ES.md](docs/README_ES.md)
- [docs/README_FR.md](docs/README_FR.md)
- [docs/README_JP.md](docs/README_JP.md)
- [docs/README_KR.md](docs/README_KR.md)
- [docs/README_PT_BR.md](docs/README_PT_BR.md)
- [docs/README_RU.md](docs/README_RU.md)
- [docs/fetching/choosing.md](docs/fetching/choosing.md)
- [docs/index.md](docs/index.md)
- [docs/parsing/adaptive.md](docs/parsing/adaptive.md)
- [docs/parsing/main_classes.md](docs/parsing/main_classes.md)
- [docs/parsing/selection.md](docs/parsing/selection.md)
- [docs/tutorials/migrating_from_beautifulsoup.md](docs/tutorials/migrating_from_beautifulsoup.md)

</details>



## Purpose and scope

This guide introduces Scrapling’s common workflow: fetch a page with HTTP, fetch it with a browser when JavaScript rendering or browser interaction is needed, extract values from a `Response`, and scale from a single page to a spider. Scrapling brings fetching, parsing, and crawling into one Python library. [README.md:65-76]()

Sources: [README.md:65-76]()

---

## Prerequisites

Install Scrapling before running the examples. The browser fetcher uses Playwright; the supplied fetching guide shows `StealthyFetcher.fetch()` as its entry point. For installation steps and browser setup, see [Installation and Setup](#1.1). [README.md:65-76](), [docs/fetching/choosing.md:15-17](), [docs/fetching/choosing.md:36-58]()

Sources: [README.md:65-76](), [docs/fetching/choosing.md:15-17](), [docs/fetching/choosing.md:36-58]()

---

## Parsing HTML Without Fetching

This guide’s documented parsing examples operate on the `Response` returned by a fetcher. The response provides selector methods, including `css()`, so the same extraction pattern can be used after either an HTTP fetch or a browser fetch. Standalone parsing of an HTML string is not covered by the supplied files. [docs/fetching/choosing.md:69-85]()

Sources: [docs/fetching/choosing.md:69-85]()

### Natural Language to Code Entity Space: Parsing Subsystem

The practical operation—select matching page content and obtain its text—is represented by `Response.css()` followed by `getall()` or `get()`. The response’s selector interface is documented as the same as `Selector`, with additional response metadata. [docs/fetching/choosing.md:69-84](), [README.md:78-86]()

**Diagram: Page content to extracted values**

```mermaid
flowchart LR
    NL["Extract matching text from a fetched page"] --> R["Response"]
    R --> CSS["Response.css()"]
    CSS --> GETALL["getall()"]
    CSS --> GET["get()"]
```

Sources: [docs/fetching/choosing.md:69-84](), [README.md:78-86]()

---

## Making HTTP Requests

Use `Fetcher.get()` for a direct HTTP request. The returned page supports CSS selection; in the example below, `.quote .text::text` selects quote text and `getall()` returns all matched values. Fetchers return a `Response` object, which combines selector behavior with response details such as status, headers, cookies, and body. [README.md:78-86](), [docs/fetching/choosing.md:69-85]()

The fetching guide distinguishes HTTP fetchers (`Fetcher` and `AsyncFetcher`) from the browser fetcher. It also notes that fetchers can be used in a single-call style and that separate session classes are available when requests should share a running session. [docs/fetching/choosing.md:8-17]()

### HTTP Fetcher Data Flow

**Diagram: HTTP fetch and extraction entities**

```mermaid
flowchart LR
    URL["Page URL"] --> GET["Fetcher.get()"]
    GET --> RESPONSE["Response"]
    RESPONSE --> CSS["Response.css()"]
    CSS --> VALUES["getall()"]
```

Sources: [README.md:78-86](), [docs/fetching/choosing.md:8-17](), [docs/fetching/choosing.md:69-85]()

---

## Stealthy Browser Automation

Use `StealthyFetcher` when a page requires JavaScript loading or browser automation. The fetching guide identifies it as the browser fetcher and lists dynamically loaded websites and small automation tasks among its use cases. `StealthyFetcher.fetch()` returns a page that can be queried with the same CSS-selection pattern used for HTTP responses. [docs/fetching/choosing.md:15-32](), [docs/fetching/choosing.md:36-44]()

The README describes browser fetching as supporting JavaScript rendering and interactions, as well as Cloudflare Turnstile and Interstitial handling. Those capabilities are browser-fetcher features; this quick start does not imply that every target site or challenge will be handled identically. [README.md:71-76]()

### Natural Language to Code Entity Space: Fetching Subsystem

Choose `Fetcher` for direct HTTP requests, or `StealthyFetcher` when browser execution is required. The fetching guide also names `AsyncFetcher` and `AsyncStealthyFetcher` as the asynchronous counterparts in the fetcher family. [docs/fetching/choosing.md:15-17](), [docs/fetching/choosing.md:36-44]()

**Diagram: Fetching task to fetcher class**

```mermaid
flowchart TD
    NLHTTP["Fetch a page with HTTP"] --> FETCHER["Fetcher"]
    NLASYNCHTTP["Fetch a page asynchronously with HTTP"] --> ASYNCFETCHER["AsyncFetcher"]
    NLBROWSER["Render or automate a page in a browser"] --> STEALTHY["StealthyFetcher"]
    NLASYNCBROWSER["Use browser fetching asynchronously"] --> ASYNCSTEALTHY["AsyncStealthyFetcher"]
    FETCHER --> RESPONSE["Response"]
    ASYNCFETCHER --> RESPONSE
    STEALTHY --> RESPONSE
    ASYNCSTEALTHY --> RESPONSE
```

Sources: [docs/fetching/choosing.md:15-17](), [docs/fetching/choosing.md:36-44](), [docs/fetching/choosing.md:69-85]()

---

## Session Management for Multiple Requests

For repeated requests, Scrapling provides session classes so the underlying HTTP or browser session can be reused. The fetching guide describes these as separate classes for keeping a session running; the README also identifies `FetcherSession` and `StealthySession` as session classes for cookie and state management. [docs/fetching/choosing.md:8-17](), [docs/index.md:92-102]()

The available sources identify the session classes but do not provide a complete session example here. See [Sessions and State Management](#2.4) for the detailed session API. [docs/index.md:92-102]()

Sources: [docs/fetching/choosing.md:8-17](), [docs/index.md:92-102]()

---

## Running Your First Spider

A spider turns the single-page fetch-and-extract workflow into a crawl. Define a subclass of `Spider`, set its `name` and `start_urls`, and implement an asynchronous `parse()` callback. The callback receives a `Response`; it can select repeated elements and yield dictionaries as items. Run the spider with `start()`, inspect `result.items`, and export the items with `to_json()`. [docs/index.md:47-68]()

The example in the project’s documentation extracts each quote’s text and author from `.quote` elements. Its documented result contains 10 items and is written to `quotes.json`. [docs/index.md:52-68]()

### Spider Execution Architecture

The example’s data flow starts at `start_urls`, passes each fetched page to `parse()`, and turns yielded dictionaries into the result’s items. The example then exports those items through `result.items.to_json()`. [docs/index.md:52-68]()

**Diagram: Spider example entities and data flow**

```mermaid
flowchart LR
    STARTURL["start_urls"] --> SPIDER["QuotesSpider"]
    SPIDER --> START["start()"]
    START --> PARSE["parse(response: Response)"]
    PARSE --> CSS["response.css('.quote')"]
    CSS --> ITEM["Yield text and author dictionaries"]
    ITEM --> ITEMS["result.items"]
    ITEMS --> JSON["to_json('quotes.json')"]
```

Sources: [docs/index.md:47-68]()

---

## Adaptive Parsing for Website Changes

Adaptive parsing is not part of the basic examples covered by the supplied source excerpts. The fetching guide notes that `adaptive` is a parser configuration option, disabled by default, and that parser configuration can be set globally or per request using `selector_config`. For element relocation and storage behavior, see [Adaptive Parsing and Element Relocation](#4.1). [docs/fetching/choosing.md:45-67]()

Sources: [docs/fetching/choosing.md:45-67]()

---

## Main Code Entities Quick Reference

| Entity | Role in the quick-start workflow |
|---|---|
| `Fetcher` | Makes HTTP requests. [docs/fetching/choosing.md:15-17]() |
| `StealthyFetcher` | Fetches pages through a browser. [docs/fetching/choosing.md:15-17]() |
| `Response` | Returned by fetchers; provides selector methods and response details. [docs/fetching/choosing.md:69-85]() |
| `Response.css()` | Selects page content for extraction. [README.md:78-86]() |
| `Spider` | Base class for the documented spider example. [docs/index.md:47-57]() |
| `QuotesSpider.parse()` | Extracts quote text and author fields. [docs/index.md:52-61]() |
| `result.items.to_json()` | Exports spider items to a JSON file. [docs/index.md:63-68]() |

Sources: [docs/fetching/choosing.md:15-17](), [docs/fetching/choosing.md:69-85](), [README.md:78-86](), [docs/index.md:47-68]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/spiders/architecture.md](docs/spiders/architecture.md)
- [docs/spiders/getting-started.md](docs/spiders/getting-started.md)
- [docs/spiders/proxy-blocking.md](docs/spiders/proxy-blocking.md)
- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/engines/toolbelt/custom.py](scrapling/engines/toolbelt/custom.py)

</details>



This page describes Scrapling’s fetcher, parser, spider, and AI-facing components, and how data moves between them. It focuses on the interfaces and interactions supported by the available implementation and documentation. [scrapling/engines/toolbelt/custom.py:31-85](), [scrapling/engines/toolbelt/convertor.py:52-60](), [docs/spiders/architecture.md:13-31]()

Sources: [scrapling/engines/toolbelt/custom.py:31-85](), [scrapling/engines/toolbelt/convertor.py:52-60](), [docs/spiders/architecture.md:13-31]()

## System Overview

Scrapling’s spider framework connects request scheduling and callbacks to sessions that fetch pages. Fetcher results use a shared `Response` type that inherits from `Selector`, allowing fetched content to be parsed through the selector interface. The `Response` also provides a Markdown conversion method that sanitizes page content before conversion, forming an AI-facing path from fetched page to text output. [docs/spiders/architecture.md:17-31](), [docs/spiders/architecture.md:55-70](), [scrapling/engines/toolbelt/custom.py:31-32](), [scrapling/engines/toolbelt/custom.py:92-106]()

**Title: Scrapling High-Level System Architecture and Code Mapping**

```mermaid
graph TB
    subgraph "Spider_Framework"
        Spider["Spider"]
        Scheduler["Scheduler"]
        SessionManager["Session Manager"]
        Spider --> Scheduler
        Scheduler --> SessionManager
    end

    subgraph "Fetching_and_Parsing"
        Sessions["Fetcher sessions"]
        Response["Response"]
        Selector["Selector"]
        Sessions --> Response
        Response --> Selector
    end

    subgraph "AI_Facing_Output"
        Markdown["Response.markdown"]
        Sanitize["_sanitize_for_ai"]
        Convert["_convert_to_markdown"]
        Markdown --> Sanitize
        Sanitize --> Convert
    end

    SessionManager --> Sessions
    Selector --> Markdown
```

Sources: [docs/spiders/architecture.md:17-31](), [docs/spiders/architecture.md:55-70](), [scrapling/engines/toolbelt/custom.py:31-32](), [scrapling/engines/toolbelt/custom.py:92-106]()

## Fetcher Subsystem Architecture

The available implementation shows a common response boundary: `Response` is documented as the type returned by engines to unify responses from different libraries, and its constructor accepts URL, content, status, reason, cookies, headers, and request headers. `ResponseFactory` is described as a factory for building these standardized objects from sources including Playwright and raw HTTP responses. [scrapling/engines/toolbelt/custom.py:31-59](), [scrapling/engines/toolbelt/convertor.py:52-60]()

The spider documentation identifies `FetcherSession` and `AsyncStealthySession` as session types that the Session Manager can route requests to by `sid`. It also describes the Session Manager as supporting sessions started at spider startup or lazily on first use. [docs/spiders/architecture.md:63-70]()

**Title: Fetcher Sessions and Unified Response Mapping**

```mermaid
graph LR
    subgraph "Spider_Session_Routing"
        Request["Request.sid"]
        SessionManager["Session Manager"]
        FetcherSession["FetcherSession"]
        AsyncStealthySession["AsyncStealthySession"]
        Request --> SessionManager
        SessionManager --> FetcherSession
        SessionManager --> AsyncStealthySession
    end

    subgraph "Response_Construction"
        CurlResponse["CurlResponse"]
        BrowserResponse["SyncResponse / AsyncResponse"]
        ResponseFactory["ResponseFactory"]
        Response["Response"]
        CurlResponse --> ResponseFactory
        BrowserResponse --> ResponseFactory
        ResponseFactory --> Response
    end

    FetcherSession --> Response
    AsyncStealthySession --> Response
```

Sources: [docs/spiders/architecture.md:63-70](), [scrapling/engines/toolbelt/convertor.py:5-13](), [scrapling/engines/toolbelt/convertor.py:52-60]()

## Parser and Adaptive Subsystem Architecture

`Response` subclasses `Selector`. Its constructor passes response content and URL into the selector initialization, along with encoding and selector configuration. This lets a fetched response serve both as transport metadata (`status`, `headers`, `cookies`, `history`, and `meta`) and as a parsed document. [scrapling/engines/toolbelt/custom.py:31-85]()

The response’s `body` property exposes the raw body as bytes. The `markdown()` method can select the body or a CSS-matched subset, strips noise tags, sanitizes the resulting page, and converts selected HTML content to Markdown. The supplied code also imports `SQLiteStorageSystem` alongside `Selector`, but does not show adaptive-selection behavior, so this page does not infer its operation. [scrapling/engines/toolbelt/custom.py:21-22](), [scrapling/engines/toolbelt/custom.py:87-106]()

**Title: Response Parsing and Markdown Data Flow**

```mermaid
graph TB
    Content["Response content"]
    ResponseInit["Response.__init__"]
    SelectorInit["Selector initialization"]
    ResponseObj["Response"]
    Body["Response.body"]
    Markdown["Response.markdown"]
    BodySelect["body CSS selection"]
    Noise["_strip_noise_tags"]
    Sanitize["_sanitize_for_ai"]
    Convert["_convert_to_markdown"]

    Content --> ResponseInit
    ResponseInit --> SelectorInit
    SelectorInit --> ResponseObj
    ResponseObj --> Body
    ResponseObj --> Markdown
    Markdown --> BodySelect
    BodySelect --> Noise
    Noise --> Sanitize
    Sanitize --> Convert
```

Sources: [scrapling/engines/toolbelt/custom.py:31-85](), [scrapling/engines/toolbelt/custom.py:87-106]()

## Spider Framework Architecture

The documented crawl flow begins with a `Spider` producing requests, which the Scheduler queues and fingerprints. The Crawler Engine obtains requests while respecting configured limits, routes each request through the Session Manager using its `sid`, and receives a `Response` from the selected session. The engine invokes the request callback; callbacks can yield scraped dictionaries or follow-up requests, which return to the Scheduler. [docs/spiders/architecture.md:17-31](), [docs/spiders/architecture.md:55-70]()

`Response.follow()` supports this flow by creating a spider `Request` from a response URL and relative or absolute link. It requires an associated request, inherits prior session keyword arguments except for selected request-specific fields, and by default sets referer headers and disables `google_search` for the follow-up. [scrapling/engines/toolbelt/custom.py:108-170]()

**Title: Spider Execution Loop and Request Routing**

```mermaid
graph TB
    Spider["Spider"]
    StartRequests["start_requests"]
    Scheduler["Scheduler"]
    Engine["Crawler Engine"]
    SessionManager["Session Manager"]
    Session["FetcherSession or AsyncStealthySession"]
    Response["Response"]
    Callback["Request callback"]
    Item["Scraped dictionary"]
    Follow["Response.follow"]
    NextRequest["Request"]

    Spider --> StartRequests
    StartRequests --> Scheduler
    Scheduler --> Engine
    Engine --> SessionManager
    SessionManager --> Session
    Session --> Response
    Response --> Callback
    Callback --> Item
    Callback --> Follow
    Follow --> NextRequest
    NextRequest --> Scheduler
```

Sources: [docs/spiders/architecture.md:17-31](), [docs/spiders/architecture.md:55-70](), [scrapling/engines/toolbelt/custom.py:108-170]()

## AI Layer and Agent Integration

The available code establishes an AI-facing content path through `Response.markdown()`. It calls `Convertor._strip_noise_tags()` and `Convertor._sanitize_for_ai()` before invoking `_convert_to_markdown()` for the selected HTML content. The method documentation states that scripts, styles, and hidden or prompt-injection content are removed before conversion, and that Markdown conversion requires the `markdownify` package. [scrapling/engines/toolbelt/custom.py:92-106]()

The supplied files do not describe MCP server internals, browser ARIA snapshots, or agent-skill execution, so those components are not mapped here. [scrapling/engines/toolbelt/custom.py:92-106]()

**Title: AI-Facing Markdown Conversion and Code Entities**

```mermaid
graph LR
    Response["Response"]
    Markdown["Response.markdown"]
    StripNoise["Convertor._strip_noise_tags"]
    Sanitize["Convertor._sanitize_for_ai"]
    Convert["Convertor._convert_to_markdown"]
    Output["Markdown text"]

    Response --> Markdown
    Markdown --> StripNoise
    StripNoise --> Sanitize
    Sanitize --> Convert
    Convert --> Output
```

Sources: [scrapling/engines/toolbelt/custom.py:92-106]()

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
- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/engines/toolbelt/custom.py](scrapling/engines/toolbelt/custom.py)
- [scrapling/parser.py](scrapling/parser.py)

</details>



This page introduces Scrapling’s core building blocks and how they fit together: fetching produces a `Response`, parsing exposes document content through `Selector`, and custom handler types support extracted values. Details for each topic are covered on the linked child pages. [scrapling/engines/toolbelt/custom.py:31-86](), [scrapling/parser.py:77-107](), [scrapling/core/custom_types.py:29-30]()

Sources: [scrapling/engines/toolbelt/custom.py:31-86](), [scrapling/parser.py:77-107](), [scrapling/core/custom_types.py:29-30]()

## Overview of Core Components

`Response` subclasses `Selector`, bringing response metadata and HTML parsing together in one object. `Selector` wraps parsed HTML and provides the basis for querying document content; the custom handler types provide specialized values used by the parsing layer. [scrapling/engines/toolbelt/custom.py:31-76](), [scrapling/parser.py:77-107](), [scrapling/parser.py:137-140]()

The diagrams below connect these user-facing concepts to code entities. For more on individual components, see the child pages linked in the sections that follow.

Sources: [scrapling/engines/toolbelt/custom.py:31-76](), [scrapling/parser.py:77-107](), [scrapling/parser.py:137-140]()

### System Architecture Diagram

```mermaid
graph TB
    subgraph "FetchedContent"
        Source["Fetched response content"]
    end

    subgraph "ScraplingCore"
        Response["Response"]
        Selector["Selector"]
        Handlers["TextHandler / TextHandlers / AttributesHandler"]
    end

    Source -->|"content passed to"| Response
    Response -->|"inherits from"| Selector
    Selector -->|"uses custom handler types"| Handlers
```

Sources: [scrapling/engines/toolbelt/custom.py:31-76](), [scrapling/parser.py:77-107](), [scrapling/parser.py:137-140](), [scrapling/core/custom_types.py:29-30]()

---

## Response Object

`Response` is the standardized response class described as being returned by the engines. It stores HTTP-related metadata, including status, headers, cookies, and request history, and passes response content and URL into its `Selector` superclass. This inheritance makes response data available alongside the parsing interface. [scrapling/engines/toolbelt/custom.py:31-86]()

For details, see [Response Object](#2.1).

Sources: [scrapling/engines/toolbelt/custom.py:31-86]()

---

## HTML Parsing and Selectors

`Selector` is the HTML wrapper used for parsing. It accepts HTML content or an existing root element, keeps document-related state such as URL and encoding, and initializes the parsed root using `lxml.html`. [scrapling/parser.py:77-107](), [scrapling/parser.py:128-168]()

CSS selector translation is extended to support the `::text` and `::attr()` pseudo-elements. For selector methods, DOM navigation, and adaptive parsing details, see [HTML Parsing and Selectors](#2.2). [scrapling/core/translator.py:80-127]()

Sources: [scrapling/parser.py:77-107](), [scrapling/parser.py:128-168](), [scrapling/core/translator.py:80-127]()

---

## Fetchers Overview

The `Response` class is the shared response type described for the engines, providing a common place for response metadata and parsing access. The fetcher families and their use cases are covered on the child page. [scrapling/engines/toolbelt/custom.py:31-42]()

For details, see [Fetchers Overview](#2.3).

Sources: [scrapling/engines/toolbelt/custom.py:31-42]()

---

## Sessions and State Management

Sessions and state management are covered separately from the response and parsing components on the child page.

For details, see [Sessions and State Management](#2.4).

Sources: [scrapling/engines/toolbelt/custom.py:31-42]()

---

## Custom Types and Handlers

The parser imports `AttributesHandler`, `TextHandler`, and `TextHandlers` as its custom types. `TextHandler` subclasses `str`; its methods include helpers for cleaning text, matching regular expressions, and parsing JSON. [scrapling/parser.py:37-37](), [scrapling/core/custom_types.py:29-30](), [scrapling/core/custom_types.py:104-125](), [scrapling/core/custom_types.py:148-175]()

### Code Entity Association Diagram

```mermaid
graph LR
    subgraph "SelectorState"
        Attributes["Selector.__attributes"]
        Text["Selector.__text"]
    end

    subgraph "CustomTypes"
        AttributesHandler["AttributesHandler"]
        TextHandler["TextHandler"]
        TextHandlers["TextHandlers"]
    end

    Attributes -->|"custom attribute value type"| AttributesHandler
    Text -->|"custom text value type"| TextHandler
    TextHandlers -->|"collection of"| TextHandler
```

Sources: [scrapling/parser.py:137-138](), [scrapling/core/custom_types.py:29-30]()

For details on `TextHandler`, `TextHandlers`, `AttributesHandler`, and their helpers, see [Custom Types and Handlers](#2.5).

Sources: [scrapling/core/custom_types.py:29-30](), [scrapling/core/custom_types.py:104-125](), [scrapling/core/custom_types.py:148-175](), [scrapling/parser.py:137-138]()

---

# Page: Response Object

# Response Object

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-reference/proxy-rotation.md](docs/api-reference/proxy-rotation.md)
- [docs/api-reference/response.md](docs/api-reference/response.md)
- [docs/api-reference/spiders.md](docs/api-reference/spiders.md)
- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/engines/toolbelt/custom.py](scrapling/engines/toolbelt/custom.py)

</details>



## Purpose and Scope

`Response` is the common response type returned by Scrapling’s engines. It combines HTTP response metadata with the parsing interface inherited from `Selector`, so callers can inspect response attributes and parse the response content through one object. [scrapling/engines/toolbelt/custom.py:31-42]()

This page covers the attributes initialized by `Response`, its relationship to `Selector`, and the visible implementations of `body`, `follow()`, and `markdown()`. It also describes the role of `ResponseFactory` in constructing response objects. The supplied implementation excerpt does not include `urljoin()` or a `json()` method, so their behavior cannot be verified here. [scrapling/engines/toolbelt/custom.py:44-106]()

Sources: [scrapling/engines/toolbelt/custom.py:31-42](), [scrapling/engines/toolbelt/custom.py:44-106]()

---

## Class Hierarchy and Relationship to Selector

`Response` is declared as a subclass of `Selector`. Its initializer passes response content, a URL, and an encoding to `Selector.__init__`, along with any selector configuration. When `adaptive_domain` is provided in that configuration, it is used as the URL passed to the base class instead of the response URL. [scrapling/engines/toolbelt/custom.py:31](), [scrapling/engines/toolbelt/custom.py:44-77]()

The `Response` initializer stores HTTP and crawler-related attributes on the same object as the selector state. This makes the response a bridge between the fetched document and the selector interface; details of `Selector`’s parsing methods are outside the supplied source excerpt. [scrapling/engines/toolbelt/custom.py:31-42](), [scrapling/engines/toolbelt/custom.py:64-86]()

### System Entity Map: Response and Selector Architecture

```mermaid
graph TB
    Fetchers["Fetchers"]
    ResponseFactory["ResponseFactory"]
    Response["Response"]
    Selector["Selector"]
    Metadata["status / method / reason / cookies / headers"]
    Body["body"]
    Follow["follow()"]
    Markdown["markdown()"]
    SpiderRequest["spiders.Request"]

    Fetchers --> ResponseFactory
    ResponseFactory --> Response
    Response --> Selector
    Response --> Metadata
    Response --> Body
    Response --> Follow
    Response --> Markdown
    Follow --> SpiderRequest
```

Sources: [scrapling/engines/toolbelt/custom.py:31-42](), [scrapling/engines/toolbelt/custom.py:64-106](), [scrapling/engines/toolbelt/custom.py:108-170](), [scrapling/engines/toolbelt/convertor.py:52-60](), [scrapling/engines/toolbelt/convertor.py:98-114]()

### Natural-Language Concepts Mapped to Code Entities

| Concept | Code entity | Role |
|---|---|---|
| Unified fetched response | `Response` | Subclasses `Selector` and stores response and request metadata. [scrapling/engines/toolbelt/custom.py:31-42]() |
| Parsed response document | `Selector` | Base class initialized with content, URL, encoding, and selector configuration. [scrapling/engines/toolbelt/custom.py:72-77]() |
| Normalize engine-specific results | `ResponseFactory` | Factory for building `Response` objects from different response sources. [scrapling/engines/toolbelt/convertor.py:52-60]() |
| Follow a link in a spider | `Response.follow()` | Builds a `Request` using the response URL and, when available, the associated request. [scrapling/engines/toolbelt/custom.py:108-170]() |
| Convert response content to Markdown | `Response.markdown()` | Sanitizes content and converts selected elements. [scrapling/engines/toolbelt/custom.py:92-106]() |

Sources: [scrapling/engines/toolbelt/custom.py:31-42](), [scrapling/engines/toolbelt/custom.py:72-106](), [scrapling/engines/toolbelt/custom.py:108-170](), [scrapling/engines/toolbelt/convertor.py:52-60]()

---

## HTTP Metadata Properties and Attributes

`Response.__init__` accepts the URL, content, status, reason, cookies, response headers, and request headers, plus optional encoding, method, history, metadata, and selector configuration. String content is encoded as UTF-8 before it is passed to the base selector. [scrapling/engines/toolbelt/custom.py:44-63]()

### Core Attributes Table

| Attribute | Type or default | Description |
|---|---|---|
| `status` | `int` | HTTP status code supplied to the initializer. [scrapling/engines/toolbelt/custom.py:44-49](), [scrapling/engines/toolbelt/custom.py:64-66]() |
| `method` | `str`, default `"GET"` | Request method supplied to the initializer. [scrapling/engines/toolbelt/custom.py:53-54](), [scrapling/engines/toolbelt/custom.py:65-67]() |
| `reason` | `str` | HTTP status message supplied to the initializer. [scrapling/engines/toolbelt/custom.py:47-50](), [scrapling/engines/toolbelt/custom.py:66-68]() |
| `cookies` | Tuple of dictionaries or dictionary | Response cookies supplied to the initializer. [scrapling/engines/toolbelt/custom.py:50-52](), [scrapling/engines/toolbelt/custom.py:67-69]() |
| `headers` | `Dict` | Response headers supplied to the initializer. [scrapling/engines/toolbelt/custom.py:51-52](), [scrapling/engines/toolbelt/custom.py:68-70]() |
| `request_headers` | `Dict` | Headers sent with the request. [scrapling/engines/toolbelt/custom.py:51-53](), [scrapling/engines/toolbelt/custom.py:69-71]() |
| `history` | `List`, default empty list | Redirect-response history; `None` or another false-valued input is normalized to an empty list. [scrapling/engines/toolbelt/custom.py:55-56](), [scrapling/engines/toolbelt/custom.py:70-72]() |
| `meta` | `Dict[str, Any]`, default empty dictionary | Metadata associated with the response. A truthy non-dictionary value raises `TypeError`. [scrapling/engines/toolbelt/custom.py:56](), [scrapling/engines/toolbelt/custom.py:81-85]() |
| `request` | `Optional[Request]`, initially `None` | Slot for the associated spider request; the crawler is expected to set it. [scrapling/engines/toolbelt/custom.py:41](), [scrapling/engines/toolbelt/custom.py:84-86]() |
| `url` | Passed to `Selector` | The base selector receives `adaptive_domain` when supplied; otherwise it receives the response URL. [scrapling/engines/toolbelt/custom.py:64-77]() |
| `encoding` | `str`, default `"utf-8"` | Passed to the base selector for response content handling. [scrapling/engines/toolbelt/custom.py:53-54](), [scrapling/engines/toolbelt/custom.py:72-77]() |

Sources: [scrapling/engines/toolbelt/custom.py:44-86]()

### Raw Body Access

The `body` property exposes the selector’s internal `_raw_body` as `bytes`, using casts in the returned expression. [scrapling/engines/toolbelt/custom.py:87-90]()

Sources: [scrapling/engines/toolbelt/custom.py:87-90]()

---

## Core Methods

### `follow()` Method

`follow()` is a spider helper that constructs a `Request` for a URL relative to the current response. It requires `self.request` to be set to a `Request`; otherwise it raises `TypeError`. [scrapling/engines/toolbelt/custom.py:108-140]()

When constructing the new request, `follow()` starts with the parent request’s session keyword arguments, excluding `method`, `data`, `json`, `params`, `files`, and `multipart`. For inherited `headers` and `extra_headers`, it removes `content-length`. New keyword arguments override inherited values. [scrapling/engines/toolbelt/custom.py:28](), [scrapling/engines/toolbelt/custom.py:142-148]()

With `referer_flow=True`, the method sets the current response URL as the `referer` in both `headers` and `extra_headers`, and sets `google_search` to `False`. It then creates a `Request` using `self.urljoin(url)`, inheriting the parent request’s session ID, callback, and priority unless replacements are supplied. Metadata from the response and the method argument is merged, with the method argument taking precedence. [scrapling/engines/toolbelt/custom.py:149-170]()

#### Logic Flow: Follow Execution

```mermaid
graph LR
    Inputs["url / callback / kwargs"]
    Validate["Require self.request to be Request"]
    Inherit["Copy eligible self.request._session_kwargs"]
    Override["Apply follow kwargs over inherited values"]
    Referer["Set referer and google_search when referer_flow"]
    Join["Resolve URL with self.urljoin(url)"]
    Build["Construct spiders.Request"]
    Result["Return Request"]

    Inputs --> Validate
    Validate --> Inherit
    Inherit --> Override
    Override --> Referer
    Referer --> Join
    Join --> Build
    Build --> Result
```

Sources: [scrapling/engines/toolbelt/custom.py:108-170]()

### `urljoin()` Method

`follow()` calls `self.urljoin(url)` when passing the target URL to the new `Request`. The implementation or definition of `urljoin()` is not included in the supplied source excerpts, so this page does not specify its resolution rules. [scrapling/engines/toolbelt/custom.py:162-165]()

Sources: [scrapling/engines/toolbelt/custom.py:162-165]()

### `markdown()` Method

`markdown()` converts the response or selected elements to Markdown. It imports `Convertor` inside the method, optionally scopes processing to the first `<body>` match when `main_content_only=True`, then strips noise tags and sanitizes the resulting page. If `css_selector` is provided, it converts each matching element and joins the results with two newline characters; otherwise it converts the sanitized page itself. [scrapling/engines/toolbelt/custom.py:92-106]()

The method documentation says scripts, styles, and hidden or prompt-injection content are removed before conversion, and notes that Markdown conversion requires the `markdownify` package installed through the `rag` extra. [scrapling/engines/toolbelt/custom.py:92-100]()

Sources: [scrapling/engines/toolbelt/custom.py:92-106]()

### JSON Parsing

The supplied `Response` implementation excerpt does not show a `json()` method or a JSON-parsing call, so its availability and behavior cannot be documented from these sources. The `follow()` method excludes a session keyword named `json` from inherited request options, but that is request configuration and does not establish a response JSON API. [scrapling/engines/toolbelt/custom.py:28](), [scrapling/engines/toolbelt/custom.py:142-148]()

Sources: [scrapling/engines/toolbelt/custom.py:28](), [scrapling/engines/toolbelt/custom.py:142-148]()

---

## Response Creation via ResponseFactory

`ResponseFactory` is described as a factory for creating standardized `Response` objects from different sources, including Playwright responses and raw HTTP responses. In the supplied excerpt, `_build_browser_response()` passes an argument dictionary to `Response(**arguments)`. If response construction fails with a lookup, value, or lxml error and `max_body_bytes` is set, it constructs a fallback response with empty content and UTF-8 encoding, then restores the original content to `_raw_body`. [scrapling/engines/toolbelt/convertor.py:52-60](), [scrapling/engines/toolbelt/convertor.py:98-114]()

### Response Construction Flow

```mermaid
graph LR
    Source["Engine response source"]
    Factory["ResponseFactory"]
    Arguments["Response constructor arguments"]
    Build["Response(**arguments)"]
    Fallback["Fallback Response with empty parser content"]
    RawBody["Restore original bytes in _raw_body"]
    Unified["Unified Response and Selector interface"]

    Source --> Factory
    Factory --> Arguments
    Arguments --> Build
    Build --> Unified
    Build --> Fallback
    Fallback --> RawBody
    RawBody --> Unified
```

Sources: [scrapling/engines/toolbelt/convertor.py:52-60](), [scrapling/engines/toolbelt/convertor.py:98-114](), [scrapling/engines/toolbelt/custom.py:31-42]()

---

# Page: HTML Parsing and Selectors

# HTML Parsing and Selectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks.py](benchmarks.py)
- [docs/api-reference/selector.md](docs/api-reference/selector.md)
- [scrapling/core/_types.py](scrapling/core/_types.py)
- [scrapling/core/custom_types.py](scrapling/core/custom_types.py)
- [scrapling/core/mixins.py](scrapling/core/mixins.py)
- [scrapling/core/storage.py](scrapling/core/storage.py)
- [scrapling/core/translator.py](scrapling/core/translator.py)
- [scrapling/parser.py](scrapling/parser.py)
- [tests/parser/test_general.py](tests/parser/test_general.py)
- [tests/parser/test_parser_advanced.py](tests/parser/test_parser_advanced.py)
- [tests/parser/test_selector_generation.py](tests/parser/test_selector_generation.py)

</details>



## Purpose and scope

This page documents Scrapling’s HTML parsing entry point, the selector APIs evidenced by the available tests and API reference, and the CSS translator’s support for pseudo-elements. Implementation details below are limited to the supplied source lines; method bodies outside those lines are not described. [scrapling/parser.py:77-170]()

Sources: [scrapling/parser.py:77-170]()

## Selector Class Architecture

`Selector` is the main wrapper for HTML input. It stores a parsed `lxml.html.HtmlElement` as `_root` rather than inheriting from `HtmlElement`; the class documentation explains that this choice avoids an `lxml` pickling limitation. [scrapling/parser.py:77-90] [scrapling/parser.py:106-113]()

When initialized from content, `Selector` accepts a string or bytes, removes null bytes, configures an `HTMLParser`, and calls `fromstring` with the supplied URL as the base URL. Parsing is configured to recover from malformed input, remove blank text, use the requested encoding, and enable or disable comment removal according to `keep_comments`. If parsing returns no root, it retries with an empty HTML element. Alternatively, an existing `root` takes priority over content. [scrapling/parser.py:92-105] [scrapling/parser.py:128-168]()

`Selectors` is also part of the documented public API, but its implementation is not included in the supplied source excerpt. [docs/api-reference/selector.md:18-24]()

**Title: From HTML input to selector queries**

```mermaid
flowchart LR
    subgraph Natural["Natural Language Space"]
        HTML["HTML string or bytes"]
        Existing["Existing parsed root"]
        Query["Select elements or text"]
    end

    subgraph Code["Code Entity Space"]
        Init["Selector.__init__"]
        Parser["HTMLParser"]
        Root["_root"]
        CSS["Selector.css"]
        XPath["Selector.xpath"]
        FindAll["Selector.find_all"]
        Text["Selector.find_by_text"]
        Regex["Selector.find_by_regex"]
        Similar["Selector.find_similar"]
    end

    HTML --> Init
    Existing --> Init
    Init --> Parser
    Parser --> Root
    Root --> CSS
    Root --> XPath
    Root --> FindAll
    Root --> Text
    Root --> Regex
    Root --> Similar
    Query --> CSS
```

Sources: [scrapling/parser.py:77-90] [scrapling/parser.py:92-105] [scrapling/parser.py:128-168] [tests/parser/test_general.py:86-160] [docs/api-reference/selector.md:18-24]()

### Initialization parameters

| Parameter | Role |
|---|---|
| `content` | HTML supplied as a string or bytes; required unless `root` is provided. [scrapling/parser.py:92-105] [scrapling/parser.py:128-148]() |
| `url` | Stored on the selector and passed to `fromstring` as its base URL. [scrapling/parser.py:131-132] [scrapling/parser.py:161-164]() |
| `encoding` | Encoding passed to `HTMLParser`. [scrapling/parser.py:92-99] [scrapling/parser.py:151-160]() |
| `huge_tree` | Parsing option passed to `HTMLParser`. [scrapling/parser.py:97-99] [scrapling/parser.py:151-160]() |
| `root` | Existing `HtmlElement`; when present, takes the initialization path instead of parsing `content`. [scrapling/parser.py:98-105] [scrapling/parser.py:128-129] [scrapling/parser.py:167-168]() |
| `keep_comments` | Controls the parser’s `remove_comments` setting. [scrapling/parser.py:99-100] [scrapling/parser.py:151-160]() |
| `adaptive` | Accepted as an initialization option; the supplied excerpt does not show its setup or query behavior. [scrapling/parser.py:100-104]() |
| `storage`, `storage_args`, `_storage` | Accepted for storage-related configuration; their initialization behavior is outside the supplied excerpt. [scrapling/parser.py:101-104]() |

Sources: [scrapling/parser.py:92-105] [scrapling/parser.py:128-168]()

## Selection Methods

Scrapling’s API reference identifies `Selector` and `Selectors` as the public parsing and selection APIs. Tests demonstrate use of CSS, XPath, `find_all`, text and regex search, and similarity search. The supplied parser excerpt does not include these methods’ definitions, so their internal execution details are not described here. [docs/api-reference/selector.md:6-24] [tests/parser/test_general.py:86-160]()

**Title: User intent mapped to selector APIs**

```mermaid
flowchart LR
    subgraph Natural["Natural Language Space"]
        CSSIntent["Match elements with CSS"]
        XPathIntent["Match nodes with XPath"]
        FilterIntent["Find elements by tag and attributes"]
        TextIntent["Find elements by text"]
        RegexIntent["Find elements by regular expression"]
        SimilarIntent["Find peers like a known element"]
    end

    subgraph Code["Code Entity Space"]
        CSS["Selector.css"]
        XPath["Selector.xpath"]
        FindAll["Selector.find_all"]
        FindText["Selector.find_by_text"]
        FindRegex["Selector.find_by_regex"]
        FindSimilar["Selector.find_similar"]
    end

    CSSIntent --> CSS
    XPathIntent --> XPath
    FilterIntent --> FindAll
    TextIntent --> FindText
    RegexIntent --> FindRegex
    SimilarIntent --> FindSimilar
```

Sources: [tests/parser/test_general.py:86-160]()

### CSS and XPath selectors

Tests exercise `css()` with a compound selector and a `:not(:contains(...))` expression, and exercise `xpath()` with predicates, attribute conditions, and numeric comparisons. These examples establish tested usage, but the supplied excerpt does not show the methods’ implementations or the full set of supported selector syntax. [tests/parser/test_general.py:86-116]()

The parser imports `cssselect` parsing and error types, and imports Scrapling’s `css_to_xpath` translator. The translator defines a cached `css_to_xpath(query)` function that delegates to an `HTMLTranslator`; the cache has a maximum size of 256. [scrapling/parser.py:7-8] [scrapling/parser.py:44-45] [scrapling/core/translator.py:122-134]()

Sources: [tests/parser/test_general.py:86-116] [scrapling/parser.py:7-8] [scrapling/parser.py:44-45] [scrapling/core/translator.py:122-134]()

### `find_all`

Tests demonstrate `find_all()` with a tag and `class_` keyword, multiple class tokens, and a compiled regular expression as the tag argument. They also verify class-token matching when the element has multiple classes. The supplied parser excerpt defines `_whitelisted` mappings for Python-reserved attribute names: `class_` maps to `class`, and `for_` maps to `for`; the `find_all()` implementation itself is not shown. [tests/parser/test_general.py:165-176] [tests/parser/test_parser_advanced.py:141-156] [scrapling/parser.py:48-54]()

Sources: [tests/parser/test_general.py:165-176] [tests/parser/test_parser_advanced.py:141-156] [scrapling/parser.py:48-54]()

### Text and regex selection

Tests show `find_by_text()` used for partial and exact text matching, with `first_match` set both ways. They show `find_by_regex()` used with a pattern string, `first_match` selection, and a `case_sensitive` option. These tests demonstrate expected usage and results; the method implementations are not included in the supplied parser excerpt. [tests/parser/test_general.py:119-143]()

Sources: [tests/parser/test_general.py:119-143]()

### Similarity-based selection

Tests obtain a product element through CSS and call `find_similar()` to retrieve peer products. Another test calls it on a review and filters returned elements by the `data-rating` attribute. The supplied source excerpt does not include the similarity algorithm, so its scoring or candidate-selection details cannot be specified here. [tests/parser/test_general.py:146-162]()

Sources: [tests/parser/test_general.py:146-162]()

## CSS Pseudo-Elements

Scrapling’s translator documents support for `::text` and `::attr(ATTR_NAME)`, in keeping with Parsel/Scrapy-style selector syntax. `TranslatorMixin.xpath_pseudo_element()` dispatches functional pseudo-elements to a method named from the pseudo-element and simple pseudo-elements to a corresponding simple handler. Unknown handlers raise `ExpressionError`. [scrapling/core/translator.py:1-8] [scrapling/core/translator.py:80-107]()

For `::attr()`, the translator accepts one string or identifier argument and records that attribute name on its `XPathExpr`. For `::text`, it marks the expression as selecting text nodes. `XPathExpr.__str__()` appends the appropriate text-node or attribute path when the expression is rendered. [scrapling/core/translator.py:20-51] [scrapling/core/translator.py:109-120]()

Tests demonstrate `page.css("p::text")` returning selector results whose `get()` value is a `TextHandler`, and `page.css("div::attr(class)")` producing class attribute values accessible through `getall()`. [tests/parser/test_parser_advanced.py:105-117]()

Sources: [scrapling/core/translator.py:20-51] [scrapling/core/translator.py:80-120] [tests/parser/test_parser_advanced.py:105-117]()

## DOM Navigation

The supplied parser excerpt ends before the DOM navigation properties and methods, so it does not provide enough source to document their implementation or return types. The API reference identifies the `Selector` class as the API surface for selection and extraction, but does not enumerate navigation details in the provided excerpt. [scrapling/parser.py:1-170] [docs/api-reference/selector.md:6-24]()

Sources: [scrapling/parser.py:1-170] [docs/api-reference/selector.md:6-24]()

## Enhanced Return Types

### `TextHandler` and `TextHandlers`

`TextHandler` subclasses `str`. Its shown methods preserve the specialized type for operations such as slicing, splitting, stripping, case conversion, replacement, and cleaning. `clean()` translates tabs and line breaks to spaces, can optionally replace entities, collapses consecutive spaces, and strips the result. [scrapling/core/custom_types.py:29-49] [scrapling/core/custom_types.py:89-109]()

`TextHandler.json()` parses the string as JSON. Its `re()` method accepts a string or compiled pattern, optionally cleans text before matching, supports case-insensitive compilation, and can return a boolean when `check_match` is enabled. [scrapling/core/custom_types.py:121-125] [scrapling/core/custom_types.py:127-175]()

Tests establish that the value returned by a selector’s `get()` for `::text` is a `TextHandler`. The supplied `custom_types.py` excerpt does not include the `TextHandlers` class definition. [tests/parser/test_parser_advanced.py:105-114] [scrapling/core/custom_types.py:1-175]()

Sources: [scrapling/core/custom_types.py:29-49] [scrapling/core/custom_types.py:89-109] [scrapling/core/custom_types.py:121-175] [tests/parser/test_parser_advanced.py:105-114]()

### `AttributesHandler`

`AttributesHandler` is imported by `scrapling/parser.py`, but its implementation is not included in the supplied `custom_types.py` excerpt. A test demonstrates attribute access through `container.attrib`, then calls `json()` on a JSON-valued attribute and `search_values()` to search attribute values. [scrapling/parser.py:37-38] [tests/parser/test_parser_advanced.py:119-130]()

Sources: [scrapling/parser.py:37-38] [tests/parser/test_parser_advanced.py:119-130]()

### `Selectors` collection

The API reference lists `Selectors` alongside `Selector`. The supplied parser excerpt does not show the collection’s implementation, so collection operations and their return behavior are not detailed here. [docs/api-reference/selector.md:18-24]()

Sources: [docs/api-reference/selector.md:18-24]()

---

# Page: Fetchers Overview

# Fetchers Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/fetching/choosing.md](docs/fetching/choosing.md)
- [docs/parsing/adaptive.md](docs/parsing/adaptive.md)
- [docs/parsing/main_classes.md](docs/parsing/main_classes.md)
- [docs/parsing/selection.md](docs/parsing/selection.md)
- [docs/tutorials/migrating_from_beautifulsoup.md](docs/tutorials/migrating_from_beautifulsoup.md)
- [scrapling/fetchers/requests.py](scrapling/fetchers/requests.py)

</details>



This page introduces Scrapling's fetcher subsystem, explaining the differences between static HTTP and stealthy browser fetchers, when to use each, and how they share a unified response interface [docs/fetching/choosing.md:12-27](). 

For information about HTML parsing once content is fetched, see [Response Object](#2.1) and [HTML Parsing and Selectors](#2.2).

## Overview

Fetchers are the primary entry point for web content retrieval in Scrapling. All fetchers have separate session classes to keep sessions running, improving performance by reusing connections or browser instances [docs/fetching/choosing.md:4]().

Scrapling implements a two-tier fetcher architecture balancing speed, capabilities, and stealth [docs/fetching/choosing.md:12-27]():

1. **Static HTTP Fetchers** — Fast HTTP requests using `curl_cffi` with TLS impersonation (`Fetcher` and `AsyncFetcher`) [scrapling/fetchers/requests.py:28-48]().
2. **Stealthy Browser Fetcher** — Advanced browser automation with anti-detection and Cloudflare bypass capabilities (`StealthyFetcher`).

Each fetcher returns a unified `Response` object [docs/fetching/choosing.md:85](), which inherits from the `Selector` class [docs/fetching/choosing.md:69-70]().

Sources: [docs/fetching/choosing.md:4-27](), [scrapling/fetchers/requests.py:28-48]()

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

Sources: [scrapling/fetchers/requests.py:28-65](), [docs/fetching/choosing.md:12-27]()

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

Sources: [docs/fetching/choosing.md:17-33]()

## Type 1: Static HTTP Fetchers

Static HTTP Fetchers (`Fetcher` and `AsyncFetcher`) provide rapid and lightweight HTTP requests without browser overhead [scrapling/fetchers/requests.py:28-48](). They use `curl_cffi` for protocol-level browser impersonation, allowing requests to mimic real browser TLS fingerprints and support HTTP/3.

### Key Capabilities
- **Browser Impersonation**: Mimic specific browser TLS fingerprints like `"chrome"`, `"firefox"`, or `"safari"`.
- **Stealthy Headers**: Automatically generate realistic browser headers matching the impersonated version.
- **HTTP Methods**: Full support for `GET`, `POST`, `PUT`, and `DELETE` requests [scrapling/fetchers/requests.py:32-45]().

For details, see [Static HTTP Fetchers](#2.3.1).

Sources: [docs/fetching/choosing.md:12-27](), [scrapling/fetchers/requests.py:28-48]()

## Type 2: Stealthy Browser Fetcher

The `StealthyFetcher` (along with its asynchronous counterpart) loads JavaScript-heavy web pages and automates Chromium or Google Chrome with built-in anti-detection and evasion patches.

### Key Capabilities
- **Cloudflare Bypass**: Automatically solves Cloudflare Turnstile and Interstitial challenges.
- **Anti-Detection**: Patches CDP runtime leaks, WebRTC leaks, injects canvas noise, and neutralizes headless detection.
- **Flexible Execution**: Supports bundled Chromium, local real Chrome (`real_chrome=True`), or remote CDP connections (`cdp_url`).

For details, see [Stealthy Browser Fetcher](#2.3.2).

Sources: [docs/fetching/choosing.md:12-33]()

## Network Recording and Shadow DOM

In addition to standard browser automation, Scrapling provides advanced inspection capabilities via network recording (`record_requests`) and shadow DOM piercing (`pierce_shadow`) [docs/fetching/choosing.md:85]().

For details, see [Network Recording and Shadow DOM](#2.3.3).

Sources: [docs/fetching/choosing.md:85]()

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

Sources: [scrapling/fetchers/requests.py:28-48](), [docs/fetching/choosing.md:9]()

### Session Classes
- **Static Sessions**: `FetcherSession` for persistent HTTP connection pooling and cookie tracking.
- **Stealthy Sessions**: `StealthySession` and `AsyncStealthySession` for browser context and tab reuse.

For details, see [Sessions and State Management](#2.4).

Sources: [docs/fetching/choosing.md:9]()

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

- [scrapling/engines/static.py](scrapling/engines/static.py)
- [scrapling/fetchers/requests.py](scrapling/fetchers/requests.py)
- [tests/cli/__init__.py](tests/cli/__init__.py)
- [tests/fetchers/async/test_requests.py](tests/fetchers/async/test_requests.py)
- [tests/fetchers/async/test_requests_session.py](tests/fetchers/async/test_requests_session.py)
- [tests/fetchers/sync/test_requests.py](tests/fetchers/sync/test_requests.py)
- [tests/fetchers/sync/test_requests_session.py](tests/fetchers/sync/test_requests_session.py)
- [tests/fetchers/test_merge_request_args.py](tests/fetchers/test_merge_request_args.py)

</details>



This page documents Scrapling’s static HTTP fetching API: `Fetcher` for synchronous requests, `AsyncFetcher` for asynchronous requests, and the shared request configuration path that prepares arguments for `curl_cffi`. It covers supported HTTP methods, browser impersonation, HTTP/3, headers, retries, proxies, and response construction. [scrapling/fetchers/requests.py:1-65](), [scrapling/engines/static.py:7-32]()

Sources: [scrapling/fetchers/requests.py:1-65](), [scrapling/engines/static.py:7-32]()

## Architecture Overview

The public `Fetcher` and `AsyncFetcher` classes delegate to module-level client instances. Those clients use the static engine, whose configuration logic prepares request arguments for the synchronous or asynchronous `curl_cffi` session. The public methods return a `Response` synchronously or as an awaitable, respectively. [scrapling/fetchers/requests.py:13-14](), [scrapling/fetchers/requests.py:28-65](), [scrapling/engines/static.py:7-13](), [scrapling/engines/static.py:28-32]()

### Class Hierarchy and Code Entities

```mermaid
graph TB
    subgraph "Public API: scrapling/fetchers/requests.py"
        Fetcher["Fetcher"]
        AsyncFetcher["AsyncFetcher"]
        FetcherSession["FetcherSession"]
        MergeConfig["_merge_selector_config"]
    end

    subgraph "Static engine: scrapling/engines/static.py"
        FetcherClient["FetcherClient"]
        AsyncFetcherClient["AsyncFetcherClient"]
        ConfigurationLogic["_ConfigurationLogic"]
        CurlSession["CurlSession"]
        AsyncCurlSession["AsyncCurlSession"]
        ResponseFactory["ResponseFactory"]
        Response["Response"]
    end

    Fetcher --> MergeConfig
    AsyncFetcher --> MergeConfig
    MergeConfig --> FetcherClient
    MergeConfig --> AsyncFetcherClient
    FetcherClient --> ConfigurationLogic
    AsyncFetcherClient --> ConfigurationLogic
    ConfigurationLogic --> CurlSession
    ConfigurationLogic --> AsyncCurlSession
    CurlSession --> ResponseFactory
    AsyncCurlSession --> ResponseFactory
    ResponseFactory --> Response
    FetcherSession --> ConfigurationLogic
```

Sources: [scrapling/fetchers/requests.py:3-14](), [scrapling/fetchers/requests.py:17-65](), [scrapling/engines/static.py:7-32](), [scrapling/engines/static.py:51-90]()

### Request Configuration: Natural Language to Code Entities

A request combines per-call values with session defaults, selects an impersonation value, prepares headers, and forwards supported arguments to the HTTP backend. `http3` is translated to a `curl_cffi` HTTP-version option when enabled. [scrapling/engines/static.py:103-131](), [scrapling/engines/static.py:133-171]()

```mermaid
flowchart LR
    User["Caller: Fetcher.get or AsyncFetcher.post"]
    PublicMethod["Fetcher.get / AsyncFetcher.post"]
    SelectorConfig["_merge_selector_config"]
    Client["FetcherClient / AsyncFetcherClient"]
    MergeArgs["_ConfigurationLogic._merge_request_args"]
    BrowserSelect["_select_random_browser"]
    Headers["_headers_job"]
    Backend["curl_cffi Session.request"]
    HTTP3["CurlHttpVersion.V3ONLY"]

    User --> PublicMethod
    PublicMethod --> SelectorConfig
    SelectorConfig --> Client
    Client --> MergeArgs
    MergeArgs --> BrowserSelect
    MergeArgs --> Headers
    MergeArgs --> Backend
    MergeArgs --> HTTP3
```

Sources: [scrapling/fetchers/requests.py:17-65](), [scrapling/engines/static.py:37-48](), [scrapling/engines/static.py:103-171]()

### Request and Response Data Flow

The public wrapper merges parser configuration into `selector_config` before delegating to its client. The engine’s configuration logic creates backend request arguments, including prepared headers and proxy, timeout, redirect, TLS verification, certificate, and impersonation settings. `ResponseFactory` and `Response` are imported by the engine for response handling; the available source excerpt does not show the request execution or response-conversion call site. [scrapling/fetchers/requests.py:17-65](), [scrapling/engines/static.py:28-32](), [scrapling/engines/static.py:103-131]()

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant API as "Fetcher.get / AsyncFetcher.get"
    participant Merge as "_merge_selector_config"
    participant Client as "FetcherClient / AsyncFetcherClient"
    participant Config as "_ConfigurationLogic._merge_request_args"
    participant Headers as "_headers_job"
    participant Backend as "curl_cffi Session"

    Caller->>API: "get(url, kwargs)"
    API->>Merge: "merge parser arguments"
    Merge->>Client: "url and merged kwargs"
    Client->>Config: "prepare request arguments"
    Config->>Headers: "prepare headers"
    Headers-->>Config: "headers"
    Config->>Backend: "prepared request arguments"
```

Sources: [scrapling/fetchers/requests.py:17-65](), [scrapling/engines/static.py:28-32](), [scrapling/engines/static.py:103-131]()

## Core Classes

### `_ConfigurationLogic`

`_ConfigurationLogic` is the shared configuration base. Its constructor sets defaults for impersonation, stealthy headers, proxies, timeout, headers, retries, retry delay, redirects, TLS verification, certificates, HTTP/3, selector configuration, and an optional proxy rotator. It rejects configurations that combine `proxy_rotator` with `proxy` or `proxies`. [scrapling/engines/static.py:51-96]()

`_merge_request_args()` applies per-request values in preference to stored defaults for the arguments it explicitly handles. It calls `_headers_job()` to prepare headers, and passes through remaining non-`None` arguments except for a defined set of internal or browser-oriented keys. [scrapling/engines/static.py:98-158]()

Sources: [scrapling/engines/static.py:51-158]()

### `Fetcher` and `AsyncFetcher`

`Fetcher` exposes class methods `get`, `post`, `put`, and `delete`; each delegates to the shared synchronous client and returns a `Response`. `AsyncFetcher` exposes the same methods, delegates to the asynchronous client, and returns an awaitable `Response`. Both pass arguments through `_merge_selector_config()`, which combines class-level parser arguments with the request’s `selector_config`; explicit request values override class-level values. [scrapling/fetchers/requests.py:17-65]()

Sources: [scrapling/fetchers/requests.py:17-65]()

### Sessions and Client Instances

The module creates one synchronous and one asynchronous client instance and reuses them for the public `Fetcher` and `AsyncFetcher` methods. `FetcherSession` is imported from the static engine and re-exported by the public requests module. Session lifecycle and request execution details are not included in the provided static-engine excerpt. [scrapling/fetchers/requests.py:3-14]()

Sources: [scrapling/fetchers/requests.py:3-14]()

## HTTP Methods and Request Options

Both public fetcher classes provide `get`, `post`, `put`, and `delete`. The test suite exercises these methods and verifies that status codes are available on returned responses. [scrapling/fetchers/requests.py:28-65](), [tests/fetchers/sync/test_requests.py:40-45](), [tests/fetchers/async/test_requests.py:40-44]()

Configuration defaults in `_ConfigurationLogic` include `timeout=30`, `retries=3`, `retry_delay=1`, `follow_redirects="safe"`, `max_redirects=30`, `verify=True`, `impersonate="chrome"`, `stealthy_headers=True`, and `http3=False`. Request-specific values can override the corresponding configured values during argument merging. [scrapling/engines/static.py:73-90](), [scrapling/engines/static.py:103-131]()

| Option | Default / behavior |
|---|---|
| `impersonate` | Defaults to `"chrome"`; accepts a list that is randomly sampled by `_select_random_browser()`. [scrapling/engines/static.py:37-48](), [scrapling/engines/static.py:73-75]() |
| `stealthy_headers` | Stored as the default stealth setting; request merging reads the request-level `stealth` key or that default. [scrapling/engines/static.py:73-76](), [scrapling/engines/static.py:108-121]() |
| `timeout` | Defaults to `30`; can be overridden per request. [scrapling/engines/static.py:79](), [scrapling/engines/static.py:122-131]() |
| `follow_redirects` | Defaults to `"safe"` and is forwarded as `allow_redirects`; `max_redirects` defaults to `30`. [scrapling/engines/static.py:83-84](), [scrapling/engines/static.py:126-127]() |
| `verify`, `cert` | TLS verification defaults to `True`; certificate configuration defaults to `None`. [scrapling/engines/static.py:85-86](), [scrapling/engines/static.py:128-129]() |
| `proxy`, `proxies`, `proxy_auth` | Defaults are stored and merged into request arguments; `proxy_rotator` cannot be combined with static proxy settings. [scrapling/engines/static.py:76-78](), [scrapling/engines/static.py:90-96](), [scrapling/engines/static.py:122-124]() |
| `selector_config` | Stored by the engine and merged with parser configuration by the public wrappers. [scrapling/engines/static.py:88](), [scrapling/fetchers/requests.py:17-25]() |

Sources: [scrapling/engines/static.py:37-48](), [scrapling/engines/static.py:73-131](), [scrapling/fetchers/requests.py:17-25]()

## Parameter Merging and Data Encoding

`_merge_request_args()` removes `url` from the keyword arguments, resolves request-level values against defaults, assembles the backend argument dictionary, and passes through remaining non-`None` values unless their keys are explicitly excluded. The excluded keys include retry and selector controls and browser-oriented options such as `extra_headers`, `google_search`, and `block_ads`. [scrapling/engines/static.py:103-158]()

When `data` is a dictionary and `json`, `content`, and `multipart` are not set, the engine URL-encodes it with `doseq=True`. This expands sequence values into repeated keys. It adds `Content-Type: application/x-www-form-urlencoded` only when no case-insensitive content-type header is already present. [scrapling/engines/static.py:160-168]()

Header merging is performed by `_headers_job()`. Tests verify that per-request header names replace matching session headers case-insensitively, while unrelated session headers are retained; they also verify that stealth processing does not overwrite caller-supplied headers. [scrapling/engines/static.py:113-121](), [tests/fetchers/test_merge_request_args.py:11-63]()

Sources: [scrapling/engines/static.py:103-168](), [tests/fetchers/test_merge_request_args.py:11-63]()

## TLS Impersonation and HTTP/3

The static engine imports `curl_cffi`’s session classes and browser impersonation type. `_select_random_browser()` returns a single impersonation value unchanged, randomly chooses one item from a non-empty list, and returns `None` for an empty list. The selected value is included in the prepared request arguments. [scrapling/engines/static.py:7-13](), [scrapling/engines/static.py:31-48](), [scrapling/engines/static.py:103-131]()

The engine’s request-argument merging supports `http3`; when enabled, it sets `http_version` to `CurlHttpVersion.V3ONLY`. If impersonation is also selected, the shown code logs a warning. [scrapling/engines/static.py:7-8](), [scrapling/engines/static.py:160-173]()

Sources: [scrapling/engines/static.py:7-13](), [scrapling/engines/static.py:31-48](), [scrapling/engines/static.py:103-131](), [scrapling/engines/static.py:160-173]()

## Retries and Proxy Rotation

The configured retry defaults are `retries=3` and `retry_delay=1`; both names are excluded from the backend argument dictionary because they are engine-level controls. Tests verify that retry values below one still result in one request for both synchronous and asynchronous session logic. [scrapling/engines/static.py:81-82](), [scrapling/engines/static.py:133-155](), [tests/fetchers/sync/test_requests.py:156-159](), [tests/fetchers/sync/test_requests_session.py:90-111](), [tests/fetchers/async/test_requests_session.py:64-87]()

A configured `ProxyRotator` cannot be combined with static `proxy` or `proxies` settings. Session tests verify that a fresh proxy is used on each retry attempt in both synchronous and asynchronous paths. The retry-loop implementation itself is not shown in the available source excerpt. [scrapling/engines/static.py:90-96](), [tests/fetchers/sync/test_requests_session.py:75-88](), [tests/fetchers/async/test_requests_session.py:48-62]()

Sources: [scrapling/engines/static.py:81-96](), [tests/fetchers/sync/test_requests.py:156-159](), [tests/fetchers/sync/test_requests_session.py:75-111](), [tests/fetchers/async/test_requests_session.py:48-87]()

---

# Page: Stealthy Browser Fetcher

# Stealthy Browser Fetcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-skill/Scrapling-Skill/references/fetching/static.md](agent-skill/Scrapling-Skill/references/fetching/static.md)
- [agent-skill/Scrapling-Skill/references/fetching/stealthy.md](agent-skill/Scrapling-Skill/references/fetching/stealthy.md)
- [docs/assets/scrapling_shell_curl.png](docs/assets/scrapling_shell_curl.png)
- [docs/benchmarks.md](docs/benchmarks.md)
- [docs/cli/extract-commands.md](docs/cli/extract-commands.md)
- [docs/cli/interactive-shell.md](docs/cli/interactive-shell.md)
- [docs/cli/overview.md](docs/cli/overview.md)
- [docs/fetching/static.md](docs/fetching/static.md)
- [docs/fetching/stealthy.md](docs/fetching/stealthy.md)
- [docs/overview.md](docs/overview.md)
- [scrapling/core/_shell_signatures.py](scrapling/core/_shell_signatures.py)
- [scrapling/engines/_browsers/_base.py](scrapling/engines/_browsers/_base.py)
- [scrapling/engines/_browsers/_page.py](scrapling/engines/_browsers/_page.py)
- [scrapling/engines/_browsers/_stealth.py](scrapling/engines/_browsers/_stealth.py)
- [scrapling/engines/_browsers/_types.py](scrapling/engines/_browsers/_types.py)
- [scrapling/engines/_browsers/_validators.py](scrapling/engines/_browsers/_validators.py)
- [scrapling/fetchers/__init__.py](scrapling/fetchers/__init__.py)
- [scrapling/fetchers/stealth_chrome.py](scrapling/fetchers/stealth_chrome.py)
- [tests/fetchers/test_cloudflare_polling.py](tests/fetchers/test_cloudflare_polling.py)
- [tests/fetchers/test_cloudflare_readiness.py](tests/fetchers/test_cloudflare_readiness.py)

</details>



## Purpose and Scope

This page documents `StealthyFetcher` and `AsyncStealthyFetcher`, along with their underlying session managers (`StealthySession`, `AsyncStealthySession`, `RemoteSession`, `AsyncRemoteSession`) implemented in `scrapling/engines/_browsers/_stealth.py` [scrapling/engines/_browsers/_stealth.py:1-25]() and exposed via `scrapling/fetchers/stealth_chrome.py` [scrapling/fetchers/stealth_chrome.py:7-115](). `StealthyFetcher` provides fully patched, stealthy browser automation designed to bypass advanced anti-bot protections (such as Cloudflare Turnstile and Interstitial challenges) through Chrome DevTools Protocol (CDP) leak patching, canvas fingerprint noise injection, WebRTC IP leak prevention, real Google Chrome integration, automated challenge solvers, and robust page action and wait workflows.

Sources: [scrapling/fetchers/stealth_chrome.py:7-115](), [scrapling/engines/_browsers/_stealth.py:1-25]()

---

## Architecture and Class Hierarchy

The stealth browser architecture separates synchronous and asynchronous static fetcher entrypoints from long-lived stateful session managers. It relies on `patchright`, a drop-in fork of Playwright that modifies the browser binary runtime to eliminate CDP detection vectors.

```mermaid
graph TB
    SF["StealthyFetcher"] -->|"instantiates"| SS["StealthySession"]
    ASF["AsyncStealthyFetcher"] -->|"instantiates"| ASS["AsyncStealthySession"]
    RS["RemoteSession"] -->|"inherits"| SS
    ARS["AsyncRemoteSession"] -->|"inherits"| ASS
    SS -->|"inherits"| SSM["StealthySessionMixin"]
    SS -->|"inherits"| SB["SyncSession"]
    ASS -->|"inherits"| SSM
    ASS -->|"inherits"| AB["AsyncSession"]
    SSM -->|"validates config via"| VAL["StealthConfig"]
    SB -->|"manages tabs via"| PP["PagePool"]
    AB -->|"manages tabs via"| PP
```
**Diagram: StealthyFetcher Class Architecture and Code Entities**

Sources: [scrapling/fetchers/stealth_chrome.py:7-115](), [scrapling/engines/_browsers/_stealth.py:16-25](), [scrapling/engines/_browsers/_base.py:48-61]()

---

## Core Classes and Methods

### Fetcher Entrypoints

- `StealthyFetcher`: Implements synchronous static methods (`fetch()`) in `scrapling/fetchers/stealth_chrome.py` [scrapling/fetchers/stealth_chrome.py:7-64]() to execute one-off stealth browser requests by instantiating a `StealthySession`.
- `AsyncStealthyFetcher`: Implements asynchronous static methods (`async_fetch()`) in `scrapling/fetchers/stealth_chrome.py` [scrapling/fetchers/stealth_chrome.py:67-115]() utilizing `AsyncStealthySession`.

### Session Managers and Remote CDP Connections

`StealthySession` and `AsyncStealthySession` manage persistent browser contexts using temporary user profiles or user-specified data directories (`scrapling/engines/_browsers/_stealth.py:24-106]`). 

Additionally, `RemoteSession` and `AsyncRemoteSession` connect to an already-running browser instance through the Chrome DevTools Protocol via a WebSocket or HTTP endpoint (`cdp_url`) (`scrapling/engines/_browsers/_validators.py:153-164` [scrapling/engines/_browsers/_validators.py:153-164]()).

| Class / Method | Description | Source Reference |
| -------------- | ----------- | ---------------- |
| `StealthySession.__init__` | Validates keyword arguments against `StealthConfig` and configures session parameters. | [scrapling/engines/_browsers/_stealth.py:40-81]() |
| `StealthySession.start` | Initializes `patchright`, launches persistent browser contexts, or connects over CDP (`cdp_url`). | [scrapling/engines/_browsers/_stealth.py:83-105]() |
| `RemoteSession` | Subclasses `StealthySession` to hook into external CDP endpoints with `new_context` configuration options. | [scrapling/engines/_browsers/_validators.py:153-164]() |

Sources: [scrapling/engines/_browsers/_stealth.py:24-106](), [scrapling/engines/_browsers/_validators.py:153-164]()

---

## Stealth and Anti-Detection Implementation

### Cloudflare Challenge Solver

When `solve_cloudflare=True` is passed to the fetcher, `StealthySession` [scrapling/engines/_browsers/_stealth.py:24-25]() automatically detects and interacts with Cloudflare challenges (Turnstile or Interstitial).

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
**Diagram: Cloudflare Challenge Solving Flow**

- **Pattern Matching**: The module defines `__CF_PATTERN__` using regular expressions to identify Cloudflare challenge platform URLs (`scrapling/engines/_browsers/_stealth.py:19-20` [scrapling/engines/_browsers/_stealth.py:19-20]()).
- **Retry Capping**: Solves up to `__CF_MAX_SOLVE_ATTEMPTS__` (default 3) before terminating or raising errors (`scrapling/engines/_browsers/_stealth.py:21` [scrapling/engines/_browsers/_stealth.py:21]()).

Sources: [scrapling/engines/_browsers/_stealth.py:19-25]()

### Fingerprint Protection Options and CDP Connections

| Feature Flag | Parameter Key | Implementation Role |
| ------------ | ------------- | -------------------- |
| **Canvas Noise** | `hide_canvas` | Injects code to introduce stochastic noise into `HTMLCanvasElement` methods (`scrapling/engines/_browsers/_validators.py:141` [scrapling/engines/_browsers/_validators.py:141]()). |
| **WebRTC Blocking** | `block_webrtc` | Overrides WebRTC interfaces to respect proxy routing and prevent raw local IP address disclosures (`scrapling/engines/_browsers/_validators.py:142` [scrapling/engines/_browsers/_validators.py:142]()). |
| **WebGL Control** | `allow_webgl` | Toggles WebGL and WebGL 2.0 availability (`scrapling/engines/_browsers/_validators.py:140` [scrapling/engines/_browsers/_validators.py:140]()). |
| **Real Chrome Binary** | `real_chrome` | Launches a locally installed Google Chrome browser instance via `patchright` (`scrapling/engines/_browsers/_validators.py:85` [scrapling/engines/_browsers/_validators.py:85]()). |
| **CDP Connections** | `cdp_url` | Connects to an external browser instance via Chrome DevTools Protocol (`scrapling/engines/_browsers/_validators.py:154` [scrapling/engines/_browsers/_validators.py:154]()). |

Sources: [scrapling/engines/_browsers/_validators.py:85-164]()

---

## Page Actions, Setup, and Wait Strategies

`StealthySession` supports lifecycle hooks and precise loading controls for complex web applications:

- **`page_setup`**: A user-defined callable taking the `page` object, executed *before* navigation to register event listeners or route handlers (`scrapling/engines/_browsers/_validators.py:75` [scrapling/engines/_browsers/_validators.py:75]()).
- **`page_action`**: A user-defined callable taking the `page` object, executed *after* navigation and any Cloudflare solving for interaction automation (`scrapling/engines/_browsers/_validators.py:74` [scrapling/engines/_browsers/_validators.py:74]()).
- **Wait Mechanisms**:
  - `load_dom`: Waits for all JavaScript on the page to fully load and execute (`scrapling/engines/_browsers/_validators.py:66` [scrapling/engines/_browsers/_validators.py:66]()).
  - `network_idle`: Waits until there are no network connections for at least 500 ms (`scrapling/engines/_browsers/_validators.py:65` [scrapling/engines/_browsers/_validators.py:65]()).
  - `wait_selector` / `wait_selector_state`: Waits for a specific CSS selector to reach a given state before returning (`scrapling/engines/_browsers/_validators.py:68-69` [scrapling/engines/_browsers/_validators.py:68-69]()).
  - `wait`: Additional flat millisecond delay applied before closing the page (`scrapling/engines/_browsers/_validators.py:72` [scrapling/engines/_browsers/_validators.py:72]()).

Sources: [scrapling/engines/_browsers/_validators.py:65-75]()

---

## Configuration Parameters

`StealthySession` configuration is validated using `StealthConfig` definitions in `scrapling/engines/_browsers/_validators.py` [scrapling/engines/_browsers/_validators.py:139-152]().

| Parameter | Type | Default | Description |
| --------- | ---- | ------- | ----------- |
| `headless` | `bool` | `True` | Runs browser in headless or headful mode. |
| `solve_cloudflare` | `bool` | `False` | Automatically solve Cloudflare Turnstile/Interstitial challenges. |
| `hide_canvas` | `bool` | `False` | Apply random noise to canvas APIs. |
| `block_webrtc` | `bool` | `False` | Force WebRTC to obey proxy settings. |
| `allow_webgl` | `bool` | `True` | Keep WebGL and WebGL 2.0 active. |
| `real_chrome` | `bool` | `False` | Use local Google Chrome executable. |
| `cdp_url` | `str` | `""` | Connect to an existing browser via Chrome DevTools Protocol. |
| `page_action` | `Callable` | `None` | Custom automation function executed post-navigation. |
| `page_setup` | `Callable` | `None` | Custom setup function executed pre-navigation. |
| `proxy` | `str \| dict` | `None` | Proxy server URL or authentication dictionary. |
| `useragent` | `str` | `None` | Custom User-Agent string (auto-generated if omitted). |

Sources: [scrapling/engines/_browsers/_validators.py:59-152]()

---

## Resource Management and Page Pooling

`StealthySession` and `AsyncStealthySession` inherit page pooling mechanics from `SyncSession` and `AsyncSession` [scrapling/engines/_browsers/_base.py:48-61]().

- **Page Pooling (`PagePool`)**: Reuses open browser tabs up to `max_pages` limit to avoid overhead from reopening contexts (`scrapling/engines/_browsers/_base.py:57` [scrapling/engines/_browsers/_base.py:57]()).
- **Resource Interception**: When `disable_resources=True`, network routes intercept and drop non-essential assets (`font`, `image`, `media`, `stylesheet`, etc.) to accelerate loading times (`scrapling/engines/_browsers/_base.py:154-155` [scrapling/engines/_browsers/_base.py:154-155]()).
- **Domain Blocking**: `blocked_domains` accepts sets of domain names to block requests across sessions and subdomains (`scrapling/engines/_browsers/_base.py:139` [scrapling/engines/_browsers/_base.py:139]()).

Sources: [scrapling/engines/_browsers/_base.py:48-156]()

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
- [tests/fetchers/test_utils.py](tests/fetchers/test_utils.py)

</details>



## Purpose and Scope

This page documents advanced browser instrumentation features in Scrapling: **Network Recording** via `record_requests` and the `NetworkRecorder` class (`session.network`), and **Shadow DOM snapshotting and piercing** via `pierce_shadow`. These features allow automated sessions to capture background XHR/fetch traffic, inspect stored responses, and traverse shadow DOM boundaries during parsing.

Sources: `scrapling/engines/_browsers/_network.py:13-132`, `tests/fetchers/test_network_browser.py:1-41`

---

## Network Recording Subsystem (`record_requests` & `NetworkRecorder`)

Scrapling browser sessions (`StealthySession`, `AsyncStealthySession`) can record all network traffic occurring within a browser context by setting `record_requests=True`. The underlying component managing this history is `NetworkRecorder` [scrapling/engines/_browsers._network.py:13-16] exposed on sessions via `session.network`.

### Configuration and Activation

Network recording is configured via configuration models passed during session initialization [tests/fetchers/test_network_config.py:8-32]:
* `record_requests`: Boolean flag enabling event listeners (`requestfinished`) on the browser context [scrapling/engines/_browsers/_network.py:29-44].
* `max_recorded_requests`: Integer bounding the maximum number of retained network responses (default: `1000`) [tests/fetchers/test_network_config.py:9-13].

### Architecture & Data Flow

When a page completes loading resources or executing scripts, the browser context emits events captured by `NetworkRecorder._attach()` [scrapling/engines/_browsers._network.py:29-44].

Title: Network Recording Architecture and Flow
```mermaid
graph TD
    subgraph NaturalSpace["Natural Language Space"]
        BrowserEvent["Background Network Activity"]
    end
    subgraph CodeSpace["Code Entity Space"]
        BrowserContext["BrowserContext"] -->|"requestfinished"| NetworkRecorder["scrapling.engines._browsers._network.NetworkRecorder._attach()"]
        NetworkRecorder -->|"ResponseFactory.from_playwright_response()"| ResponseObj["scrapling.engines.toolbelt.custom.Response"]
        ResponseObj -->|"Store with network_id"| OrderedDict["NetworkRecorder._records"]
        OrderedDict -->|"Enforce bounds"| BoundedHistory["MAX_BODY_BYTES / MAX_TOTAL_BODY_BYTES"]
    end
    BrowserEvent --> BrowserContext
```
Sources: `scrapling/engines/_browsers/_network.py:29-81`, `tests/fetchers/test_network_history.py:64-92`

### Querying and Managing History (`session.network`)

`NetworkRecorder` maintains an `OrderedDict` of recorded `Response` objects mapped to incrementing integer IDs (`network_id`) [scrapling/engines/_browsers._network.py:16-28]. 

Key methods provided by `NetworkRecorder`:
* `get(request_id: int)`: Returns a specific saved `Response` object or `None` if not found [scrapling/engines/_browsers._network.py:82-84].
* `search(url_pattern=None, method=None, resource_type=None, status=None, after_id=0, limit=100, include_static=True)`: Filters recorded responses using regular expression matching on URLs and metadata filters [scrapling/engines/_browsers._network.py:86-117].
* `clear()`: Wipes recorded history and increments the internal generation counter [scrapling/engines/_browsers._network.py:119-125].

Sources: `scrapling/engines/_browsers._network.py:82-125`, `tests/fetchers/test_network_history.py:96-128`

---

## Shadow DOM Snapshotting and Piercing (`pierce_shadow`)

Web components often encapsulate structure inside Shadow DOM roots, which standard CSS selectors cannot traverse by default. Scrapling provides the `pierce_shadow=True` configuration option to flatten and snapshot shadow trees into standard HTML document streams.

### Piercing Mechanics

When `pierce_shadow=True` is enabled on browser sessions, shadow roots (both open and closed elements where accessible) are rendered and structured into the DOM tree parsed by Scrapling's selector engine [tests/fetchers/test_shadow_browser.py:53-75], utilizing snapshot scripts such as `SHADOW_SNAPSHOT_JS` [tests/fetchers/test_shadow_snapshot.py:6].

Title: Shadow DOM Piercing Flow
```mermaid
graph TD
    subgraph NaturalSpace["Natural Language Space"]
        WebComponentsPage["Encapsulated Web Component Page"]
    end
    subgraph CodeSpace["Code Entity Space"]
        StealthySession["scrapling.fetchers.StealthySession"] -->|"pierce_shadow=True"| ResponseFactoryAsync["ResponseFactory.from_async_playwright_response()"]
        ResponseFactoryAsync -->|"executes"| ShadowJS["scrapling.engines.toolbelt.convertor.SHADOW_SNAPSHOT_JS"]
        ShadowJS -->|"flattens roots"| FlattenedHTML["Response.body"]
        FlattenedHTML -->|"Parsed by Selector"| Traversal["Selector.css / XPath Traversal"]
    end
    WebComponentsPage --> StealthySession
```
Sources: `tests/fetchers/test_shadow_browser.py:22-41`, `tests/fetchers/test_shadow_hidden_slots.py:31-68`, `tests/fetchers/test_shadow_snapshot.py:6`

### Handling Slots and Hidden Attributes

Shadow DOM slots (`<slot>`) and fallback nodes are accurately preserved during transformation. Elements assigned to slots retain attributes, text content, and hierarchy while filtering hidden slots according to specifications [tests/fetchers/test_shadow_hidden_slots.py:18-67].

Sources: `tests/fetchers/test_shadow_hidden_slots.py:10-67`, `tests/fetchers/test_shadow_browser.py:22-41`

---

## Configuration Validation and Limits

Both subsystems enforce validation rules through `PlaywrightConfig` and `StealthConfig` models [tests/fetchers/test_network_config.py:4-13].

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `record_requests` | `bool` | `False` | Enables background network request recording [tests/fetchers/test_network_config.py:10-11] |
| `max_recorded_requests` | `int` | `1000` | Maximum cap on stored network responses [tests/fetchers/test_network_config.py:11-12] |
| `pierce_shadow` | `bool` | `False` | Flattens shadow DOM trees into parser responses [tests/fetchers/test_shadow_browser.py:53-75] |

Sources: `tests/fetchers/test_network_config.py:4-13`, `tests/fetchers/test_shadow_browser.py:53-75`

---

# Page: Sessions and State Management

# Sessions and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/engines/_browsers/_remote.py](scrapling/engines/_browsers/_remote.py)
- [scrapling/engines/static.py](scrapling/engines/static.py)
- [tests/cli/__init__.py](tests/cli/__init__.py)
- [tests/fetchers/async/test_requests.py](tests/fetchers/async/test_requests.py)
- [tests/fetchers/async/test_requests_session.py](tests/fetchers/async/test_requests_session.py)
- [tests/fetchers/async/test_stealth_session.py](tests/fetchers/async/test_stealth_session.py)
- [tests/fetchers/sync/test_requests.py](tests/fetchers/sync/test_requests.py)
- [tests/fetchers/sync/test_requests_session.py](tests/fetchers/sync/test_requests_session.py)
- [tests/fetchers/sync/test_stealth_session.py](tests/fetchers/sync/test_stealth_session.py)
- [tests/fetchers/test_merge_request_args.py](tests/fetchers/test_merge_request_args.py)

</details>



## Purpose and Scope

This document details Scrapling's session management system, providing technical documentation on resource reuse, connection pooling, cookie and storage-state persistence, and browser tab pooling across multiple requests. Scrapling bifurcates its session subsystem into static HTTP sessions (backed by `curl_cffi` via `FetcherSession`/`_SyncSessionLogic`) and stealthy browser sessions (backed by Patchright via `StealthySession` and `AsyncStealthySession`).

---

## Session Architecture Overview

Scrapling implements distinct session classes tailored to the underlying engine type. The following diagram bridges the conceptual session architecture to its concrete code entities (`_ConfigurationLogic`, `FetcherSession`, `_SyncSessionLogic`, `_ASyncSessionLogic`, `StealthySession`, `AsyncStealthySession`, and `PagePool`).

Title: Session Entity Mapping
```mermaid
graph TB
    subgraph "scrapling/engines/static.py"
        direction TB
        CL["_ConfigurationLogic"] --> FS["FetcherSession"]
        CL --> AFS["AsyncFetcherSession"]
    end
    
    subgraph "scrapling/engines/_browsers/_stealth.py"
        direction TB
        SS["StealthySession"] --> BS["BrowserContext"]
        ASS["AsyncStealthySession"] --> ASYNC_BS["AsyncBrowserContext"]
    end
    
    subgraph "scrapling/engines/_browsers/_page.py"
        direction TB
        POOL["PagePool"] --> PI["PageInfo"]
    end

    SS --> POOL
    ASS --> POOL
```

**Session Type Summary**

| Session Class | Engine Implementation | Primary Use Case | State Managed | Concurrency & Pooling |
|---------------|-----------------------|------------------|---------------|-----------------------|
| `FetcherSession` | `scrapling/engines/static.py` | HTTP/1.1, HTTP/2, HTTP/3 requests | Cookies, connection pool, headers | Single session per context [scrapling/engines/static.py:73-90]() |
| `StealthySession` | `scrapling/engines/_browsers/_stealth.py` | Stealthy Chromium automation & anti-detection | Browser context, cookies, storage | Tab pool via `PagePool` (`max_pages`) [scrapling/engines/_browsers/_base.py:54-57]() |
| `AsyncStealthySession` | `scrapling/engines/_browsers/_stealth.py` | Asynchronous Chromium automation | Browser context, cookies, storage | Tab pool via `PagePool` (`max_pages`) [scrapling/engines/_browsers/_base.py:54-57]() |

Sources: [scrapling/engines/static.py:73-90](), [scrapling/engines/_browsers/_stealth.py:23-40](), [scrapling/engines/_browsers/_base.py:48-61](), [scrapling/engines/_browsers/_page.py:46-54]()

---

## Static HTTP Sessions (`FetcherSession`)

`FetcherSession` wraps `curl_cffi` sessions to maintain persistent cookies and connection parameters across multiple requests without launching browser instances.

Title: Static Session Lifecycle and Merging
```mermaid
graph LR
    subgraph "scrapling/engines/static.py"
        ENTER["__enter__"] --> INIT["_ConfigurationLogic.__init__"]
        INIT --> REQ["get()"]
        REQ --> MERGE["_merge_request_args()"]
        MERGE --> CURL["CurlSession.request()"]
        CURL --> FACTORY["ResponseFactory.from_http_request()"]
        FACTORY --> EXIT["__exit__"]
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
        POOL["PagePool.get_ready_page()"] --> CHECK["Ready Page Available?"]
        CHECK -->|Yes| READY_PAGE["PageInfo"]
        CHECK -->|No| NEW_PAGE["PagePool.add_page()"]
        READY_PAGE --> BUSY["mark_busy()"]
        NEW_PAGE --> BUSY
        BUSY --> FINISH["Operation Complete"]
        FINISH --> REL["mark_ready()"]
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

The `max_pages` parameter establishes the upper bound for open tabs in the `PagePool` [scrapling/engines/_browsers/_page.py:51-67](). When concurrent asynchronous tasks request pages via `_get_page`, the pool reuses ready pages or allocates new ones up to `max_pages`, raising a `RuntimeError` if exceeded [scrapling/engines/_browsers/_page.py:65-66]().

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

- [docs/development/adaptive_storage_system.md](docs/development/adaptive_storage_system.md)
- [docs/development/scrapling_custom_types.md](docs/development/scrapling_custom_types.md)
- [scrapling/core/_types.py](scrapling/core/_types.py)
- [scrapling/core/custom_types.py](scrapling/core/custom_types.py)
- [scrapling/core/storage.py](scrapling/core/storage.py)
- [scrapling/core/translator.py](scrapling/core/translator.py)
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

- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [agent-skill/Scrapling-Skill/SKILL.md](agent-skill/Scrapling-Skill/SKILL.md)
- [agent-skill/Scrapling-Skill/examples/README.md](agent-skill/Scrapling-Skill/examples/README.md)
- [pyproject.toml](pyproject.toml)
- [scrapling/__init__.py](scrapling/__init__.py)
- [scrapling/cli.py](scrapling/cli.py)
- [scrapling/core/shell.py](scrapling/core/shell.py)
- [server.json](server.json)
- [setup.cfg](setup.cfg)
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

Scrapling’s interfaces share a unified core engine layer consisting of static fetchers, stealthy browser automations, and a robust parsing system. The entry points are exposed via project scripts configured in `pyproject.toml` [pyproject.toml:111-114]() and lazy-loading modules (`scrapling/__init__.py`).

### Interface Layer Architecture

```mermaid
graph TB
    subgraph "User_Interface_Layer"
        CLI["CLI Commands<br/>scrapling.cli:main"]
        Shell["Interactive Shell<br/>scrapling.core.shell:CustomShell"]
        MCP["MCP Server<br/>scrapling.cli:mcp"]
    end
    
    subgraph "Core_Parsing_and_Conversion"
        Parser["Selector / Selectors<br/>scrapling.parser"]
        Convertor["Convertor<br/>scrapling.core.shell:Convertor"]
    end
    
    subgraph "Core_Fetching_Subsystem"
        Fetcher["Fetcher / AsyncFetcher<br/>scrapling.fetchers"]
        StealthyFetcher["StealthyFetcher / AsyncStealthySession<br/>scrapling.fetchers"]
    end
    
    CLI --> Fetcher
    CLI --> StealthyFetcher
    CLI --> Convertor
    
    Shell --> Fetcher
    Shell --> StealthyFetcher
    Shell --> CurlParser["CurlParser<br/>scrapling.core.shell:CurlParser"]
    
    MCP --> Fetcher
    MCP --> StealthyFetcher
    
    Fetcher --> Parser
    StealthyFetcher --> Parser
    Convertor --> Parser
```

Sources: [pyproject.toml:111-114](), [scrapling/cli.py:110-189](), [scrapling/core/shell.py:140-174]()

### Natural Language to Code Entity Space Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_CLI["Command Line Operations"]
        NL_MCP["AI Agent Protocol"]
        NL_Shell["Interactive Debugging"]
        NL_API["Programmatic Imports"]
    end

    subgraph "Code_Entity_Space"
        CE_CLI["scrapling.cli:main<br/>pyproject.toml:112"]
        CE_MCP["scrapling.cli:mcp<br/>pyproject.toml:113"]
        CE_Shell["scrapling.core.shell:CustomShell<br/>scrapling/core/shell.py"]
        CE_API["scrapling.__init__<br/>scrapling/__init__.py:14-22"]
    end

    NL_CLI --> CE_CLI
    NL_MCP --> CE_MCP
    NL_Shell --> CE_Shell
    NL_API --> CE_API
```

Sources: [pyproject.toml:111-114](), [scrapling/__init__.py:14-22](), [scrapling/cli.py:110-189](), [scrapling/core/shell.py:140-174]()

---

## 3.1. Python API

The Python API serves as the primary programmatic interface for building custom scrapers, asynchronous crawling loops, and data extraction scripts. It exposes core classes like `Fetcher`, `AsyncFetcher`, `StealthyFetcher`, and `Selector` directly through clean import paths backed by a lazy import mechanism (`scrapling/__init__.py`).

For full details on importing patterns, lazy loading mechanisms, and advanced usage, see [Python API](#3.1).

Sources: [scrapling/__init__.py:13-33]()

---

## 3.2. Command Line Interface (CLI)

The CLI, built on Click (`scrapling/cli.py`), enables rapid data extraction and environment configuration directly from the terminal. It provides subcommands under `scrapling extract` (`get`, `post`, `put`, `delete`, `fetch`) and supports options for output formatting (`.html`, `.md`, `.txt`) and AI-targeted sanitization (`--ai-targeted`) [scrapling/cli.py:42-62](). Additionally, `scrapling install` automates browser binary installation and dependency checks [scrapling/cli.py:110-144]().

For detailed command references, see [Command Line Interface (CLI)](#3.2).

Sources: [scrapling/cli.py:42-144]()

---

## 3.3. Interactive Shell

The interactive shell (`scrapling shell`) provides an IPython-based debugging and prototyping environment (`scrapling/core/shell.py`). It features convenience variables (`page`, `pages`), curl command conversion utilities (`CurlParser`), and rapid DOM inspection functions [scrapling/core/shell.py:140-174]().

For detailed shortcut descriptions and shell workflows, see [Interactive Shell](#3.3).

Sources: [scrapling/core/shell.py:140-174]()

---

## 3.4. AI Integration (MCP Server)

Scrapling includes a built-in Model Context Protocol (MCP) server (`scrapling-mcp`) defined via `scrapling.cli:mcp` [pyproject.toml:113](). It is designed to expose scraping and browser automation tools to AI agents like Claude Desktop or Cursor [scrapling/cli.py:145-189](). It supports secure transport options, authentication tokens (`--auth-token`), host restrictions, and prompt-injection scrubbing.

For setup instructions and tool definitions, see [AI Integration (MCP Server)](#3.4).

Sources: [pyproject.toml:113](), [scrapling/cli.py:145-189](), [tests/cli/test_cli.py:50-101]()

---

## 3.5. Agent Skill and RAG Workflows

Scrapling supports specialized integration bundles for LLM agent frameworks (such as `Scrapling-Skill`) and Retrieval-Augmented Generation (RAG) pipelines. Features include native Markdown conversion (`Response.markdown()`) with automatic prompt-injection sanitization and specialized spiders like `SiteToMarkdownSpider` optimized for LLM ingestion.

For implementation guidelines and examples, see [Agent Skill and RAG Workflows](#3.5).

Sources: [agent-skill/Scrapling-Skill/SKILL.md:1-38](), [tests/fetchers/test_response_markdown.py:64-108]()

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
- [scrapling/engines/_browsers/__init__.py](scrapling/engines/_browsers/__init__.py)
- [server.json](server.json)
- [setup.cfg](setup.cfg)

</details>



This page documents Scrapling’s top-level Python import interface, its lazy attribute resolution, and the public names registered at the package root. It focuses on what can be established from `scrapling/__init__.py`; detailed behavior of fetchers, parsers, and custom types is outside this page’s scope. [scrapling/__init__.py:5-37]()

For component details, see [2.2](), [2.3.1](), [2.3.2](), [2.3.3](), [2.4](), and [2.5](). Alternative interfaces are covered in [3.2](), [3.3](), and [3.4]().

Sources: [scrapling/__init__.py:5-37]()

## Import System and Lazy Loading

The package root defines `__getattr__` and a `_LAZY_IMPORTS` mapping. When code requests a mapped name from the `scrapling` package, `__getattr__` imports the mapped module using `__import__` and returns the named attribute from that module. A request for an unmapped name raises `AttributeError`. [scrapling/__init__.py:13-32]()

The root module’s `TYPE_CHECKING` block imports parser, custom-type, and fetcher names for static type checking. At runtime, those names are resolved through `_LAZY_IMPORTS` when accessed from the package root. [scrapling/__init__.py:5-10](), [scrapling/__init__.py:13-30]()

### Import Structure and Data Flow

**System entity mapping: package-root names to implementation modules**

```mermaid
flowchart LR
    USER["User requests scrapling.Fetcher"]
    GETATTR["scrapling.__init__.__getattr__"]
    MAP["_LAZY_IMPORTS"]
    IMPORT["__import__(module_path, fromlist=[class_name])"]
    ATTR["getattr(module, class_name)"]
    FETCHERS["scrapling.fetchers"]
    FETCHER["Fetcher"]

    USER --> GETATTR
    GETATTR --> MAP
    MAP --> IMPORT
    IMPORT --> FETCHERS
    FETCHERS --> ATTR
    ATTR --> FETCHER
```

Sources: [scrapling/__init__.py:13-30]()

**System entity mapping: registered names and their target modules**

```mermaid
flowchart TB
    REQUEST["Package-root attribute access"]
    RESOLVER["scrapling.__init__.__getattr__"]
    PARSER["scrapling.parser"]
    TYPES["scrapling.core.custom_types"]
    FETCHERS["scrapling.fetchers"]
    SELECTOR["Selector"]
    SELECTORS["Selectors"]
    ATTRIBUTES["AttributesHandler"]
    TEXT["TextHandler"]
    FETCHER["Fetcher"]
    ASYNC_FETCHER["AsyncFetcher"]
    STEALTHY_FETCHER["StealthyFetcher"]

    REQUEST --> RESOLVER
    RESOLVER --> PARSER
    RESOLVER --> TYPES
    RESOLVER --> FETCHERS
    PARSER --> SELECTOR
    PARSER --> SELECTORS
    TYPES --> ATTRIBUTES
    TYPES --> TEXT
    FETCHERS --> FETCHER
    FETCHERS --> ASYNC_FETCHER
    FETCHERS --> STEALTHY_FETCHER
```

Sources: [scrapling/__init__.py:14-22]()

### Lazy Import Mapping

The mapping below lists the names registered in `_LAZY_IMPORTS`, their destination modules, and the corresponding attributes. The table describes registration at the package root; it does not document the target classes’ internal behavior. [scrapling/__init__.py:14-22]()

| Package-root name | Target module | Target attribute |
|---|---|---|
| `Fetcher` | `scrapling.fetchers` | `Fetcher` |
| `Selector` | `scrapling.parser` | `Selector` |
| `Selectors` | `scrapling.parser` | `Selectors` |
| `AttributesHandler` | `scrapling.core.custom_types` | `AttributesHandler` |
| `TextHandler` | `scrapling.core.custom_types` | `TextHandler` |
| `AsyncFetcher` | `scrapling.fetchers` | `AsyncFetcher` |
| `StealthyFetcher` | `scrapling.fetchers` | `StealthyFetcher` |

When a mapped name is accessed, `__getattr__` reads its `(module_path, class_name)` pair, imports the module, and returns the named attribute. If the name is not in the mapping, it raises `AttributeError` with the package name and requested attribute in the message. [scrapling/__init__.py:26-32]()

Sources: [scrapling/__init__.py:14-32]()

## Exposed Classes and Architecture

The root lazy-import registry includes fetcher names (`Fetcher`, `AsyncFetcher`, `StealthyFetcher`), parser names (`Selector`, `Selectors`), and custom-type names (`AttributesHandler`, `TextHandler`). These are mappings to modules and attributes, not definitions of the classes themselves. [scrapling/__init__.py:14-22]()

One distinction matters for wildcard imports: `_LAZY_IMPORTS` contains seven names, but `__all__` contains only `Selector`, `Fetcher`, `AsyncFetcher`, and `StealthyFetcher`. The `__dir__` implementation likewise uses `__all__` as its base list, then adds selected package-module and metadata names. [scrapling/__init__.py:14-23](), [scrapling/__init__.py:35-37]()

### Fetcher Hierarchy

The package root maps three fetcher attributes to `scrapling.fetchers`. The provided root-module code does not define their inheritance or session relationships, so the diagram shows only the documented import mapping. [scrapling/__init__.py:14-22]()

**Package-root fetcher names and module mapping**

```mermaid
flowchart LR
    ROOT["scrapling package"]
    FETCHERS["scrapling.fetchers"]
    FETCHER["Fetcher"]
    ASYNC_FETCHER["AsyncFetcher"]
    STEALTHY_FETCHER["StealthyFetcher"]

    ROOT --> FETCHERS
    FETCHERS --> FETCHER
    FETCHERS --> ASYNC_FETCHER
    FETCHERS --> STEALTHY_FETCHER
```

Sources: [scrapling/__init__.py:14-22]()

## Synchronous and Asynchronous Usage Patterns

The package root exposes `Fetcher`, `AsyncFetcher`, and `StealthyFetcher` through `_LAZY_IMPORTS`, so requesting those package attributes triggers resolution through `__getattr__`. The supplied package-root implementation does not specify method signatures or usage semantics for these classes. [scrapling/__init__.py:14-22](), [scrapling/__init__.py:26-30]()

### One-Off Requests

`Fetcher` and `StealthyFetcher` are registered as package-root names that resolve from `scrapling.fetchers`. Their request methods and whether they are intended for one-off calls are not specified in the supplied package-root code. [scrapling/__init__.py:14-22]()

Sources: [scrapling/__init__.py:14-22]()

### Asynchronous Operations

`AsyncFetcher` is registered as a package-root name that resolves from `scrapling.fetchers`. The supplied package-root code establishes the import mapping, but does not document its asynchronous methods or execution requirements. [scrapling/__init__.py:14-22]()

Sources: [scrapling/__init__.py:14-22]()

---

# Page: Command Line Interface (CLI)

# Command Line Interface (CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/cli.py](scrapling/cli.py)
- [scrapling/core/shell.py](scrapling/core/shell.py)
- [tests/cli/test_browser_commands.py](tests/cli/test_browser_commands.py)
- [tests/cli/test_cli.py](tests/cli/test_cli.py)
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

#### HTTP Methods (`get`, `post`, `put`, `delete`) and Browser Fetch (`fetch`)
These subcommands use either the static `Fetcher` engine or the stealthy browser `StealthyFetcher`.

- **get**: `scrapling extract get URL OUTPUT_FILE [OPTIONS]` [scrapling/cli.py:225]()
- **post**: `scrapling extract post URL OUTPUT_FILE [OPTIONS]` [scrapling/cli.py:312]()
- **put**: `scrapling extract put URL OUTPUT_FILE [OPTIONS]` [scrapling/cli.py:410]()
- **delete**: `scrapling extract delete URL OUTPUT_FILE [OPTIONS]` [scrapling/cli.py:504]()
- **fetch**: `scrapling extract fetch URL OUTPUT_FILE [OPTIONS]` [tests/cli/test_browser_commands.py:30-48]()

**POST/PUT Specific Options:**
- `-d, --data`: Form data as string [scrapling/cli.py:322]().
- `-j, --json`: JSON payload parsed via `__ParseJSONData` [scrapling/cli.py:31-40]().

Sources: [scrapling/cli.py:31-107](), [scrapling/cli.py:225-504](), [tests/cli/test_browser_commands.py:30-48]()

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

- [.bandit.yml](.bandit.yml)
- [MANIFEST.in](MANIFEST.in)
- [scrapling/cli.py](scrapling/cli.py)
- [scrapling/core/shell.py](scrapling/core/shell.py)
- [tests/ai/test_tool_errors.py](tests/ai/test_tool_errors.py)
- [tests/cli/test_cli.py](tests/cli/test_cli.py)
- [tests/cli/test_shell_functionality.py](tests/cli/test_shell_functionality.py)
- [tests/fetchers/async/test_stealth.py](tests/fetchers/async/test_stealth.py)
- [tests/fetchers/sync/test_stealth.py](tests/fetchers/sync/test_stealth.py)
- [tests/fetchers/test_cloudflare_optional_widget.py](tests/fetchers/test_cloudflare_optional_widget.py)
- [tests/fetchers/test_cloudflare_solver.py](tests/fetchers/test_cloudflare_solver.py)
- [tests/fetchers/test_impersonate_list.py](tests/fetchers/test_impersonate_list.py)
- [tests/fetchers/test_remote_session.py](tests/fetchers/test_remote_session.py)
- [tests/fetchers/test_response_markdown.py](tests/fetchers/test_response_markdown.py)
- [tests/fetchers/test_validator.py](tests/fetchers/test_validator.py)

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
| `uncurl(curl_command)` | Parse curl command into `Request` namedtuple [scrapling/core/shell.py:56-70]() |
| `curl2fetcher(curl_command)` | Execute curl command using `Fetcher` [scrapling/core/shell.py:140-174]() |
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

Sources: [scrapling/core/shell.py:56-174](), [tests/cli/test_shell_functionality.py:11-152]()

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
- [docs/locales/ar/ai/mcp-server.md](docs/locales/ar/ai/mcp-server.md)
- [docs/locales/de/ai/mcp-server.md](docs/locales/de/ai/mcp-server.md)
- [docs/locales/es/ai/mcp-server.md](docs/locales/es/ai/mcp-server.md)
- [docs/locales/fr/ai/mcp-server.md](docs/locales/fr/ai/mcp-server.md)
- [docs/locales/ja/ai/mcp-server.md](docs/locales/ja/ai/mcp-server.md)
- [docs/locales/ko/ai/mcp-server.md](docs/locales/ko/ai/mcp-server.md)
- [docs/locales/ko/api-reference/mcp-server.md](docs/locales/ko/api-reference/mcp-server.md)
- [docs/locales/pt-BR/ai/mcp-server.md](docs/locales/pt-BR/ai/mcp-server.md)
- [docs/locales/pt-BR/api-reference/mcp-server.md](docs/locales/pt-BR/api-reference/mcp-server.md)
- [docs/locales/ru/ai/mcp-server.md](docs/locales/ru/ai/mcp-server.md)
- [docs/locales/ru/api-reference/mcp-server.md](docs/locales/ru/api-reference/mcp-server.md)
- [docs/locales/zh/ai/mcp-server.md](docs/locales/zh/ai/mcp-server.md)
- [docs/locales/zh/api-reference/mcp-server.md](docs/locales/zh/api-reference/mcp-server.md)
- [scrapling/core/ai/__init__.py](scrapling/core/ai/__init__.py)
- [scrapling/core/ai/_browser_actions.py](scrapling/core/ai/_browser_actions.py)
- [scrapling/core/ai/_network_formatting.py](scrapling/core/ai/_network_formatting.py)
- [scrapling/core/ai/server.py](scrapling/core/ai/server.py)
- [tests/ai/test_ai_mcp.py](tests/ai/test_ai_mcp.py)
- [tests/ai/test_browser_actions.py](tests/ai/test_browser_actions.py)
- [tests/ai/test_browser_evaluate.py](tests/ai/test_browser_evaluate.py)
- [tests/ai/test_browser_fill_fields.py](tests/ai/test_browser_fill_fields.py)
- [tests/ai/test_browser_mouse.py](tests/ai/test_browser_mouse.py)
- [tests/ai/test_browser_press_key.py](tests/ai/test_browser_press_key.py)
- [tests/ai/test_browser_screenshot.py](tests/ai/test_browser_screenshot.py)
- [tests/ai/test_browser_wait.py](tests/ai/test_browser_wait.py)

</details>



## Purpose and scope

This page documents Scrapling’s Model Context Protocol (MCP) server, `ScraplingMCPServer`, which exposes HTTP fetching, browser automation, extraction, and network-history tools to MCP-compatible AI clients. The server organizes tools around one-shot requests and persistent sessions. [docs/ai/mcp-server.md:13-17](), [scrapling/core/ai/server.py:69-73]()

Sources: [docs/ai/mcp-server.md:13-17](), [scrapling/core/ai/server.py:69-73]()

## Overview

The MCP server exposes **17 tools** for web scraping and browser interaction. One-shot tools fetch a URL and close the client or browser they use; session tools retain cookies and settings between calls, allowing an agent to continue interacting with a page and inspect captured network history. [docs/ai/mcp-server.md:15-17](), [tests/ai/test_ai_mcp.py:40-58]()

Fetch tools return a `ResponseModel` with `status`, `content`, and `url`. Other tools may return text or structured JSON; screenshots return image content, and session-management tools return session models. [scrapling/core/ai/server.py:114-120](), [docs/api-reference/mcp-server.md:31-43]()

Sources: [docs/ai/mcp-server.md:15-17](), [tests/ai/test_ai_mcp.py:40-58](), [scrapling/core/ai/server.py:114-120](), [docs/api-reference/mcp-server.md:31-43]()

### MCP Server Architecture

**Diagram: From AI client tools to Scrapling code entities**

```mermaid
graph TB
    subgraph "Natural Language Space"
        Client["MCP client"]
        FetchRequest["make_request"]
        BrowserRequest["browser_fetch_once"]
        PersistentFetch["browser_fetch"]
        Interaction["browser_actions"]
        Extract["browser_extract"]
        Network["browser_network_requests"]
    end
    subgraph "Code Entity Space"
        Server["ScraplingMCPServer"]
        MCPServer["MCPServer"]
        StaticSession["FetcherSession"]
        BrowserSession["AsyncStealthySession"]
        ActionRunner["_run_actions"]
        Translator["_translate_response"]
        Model["ResponseModel"]
    end
    Client --> Server
    Server --> MCPServer
    FetchRequest --> StaticSession
    BrowserRequest --> BrowserSession
    PersistentFetch --> BrowserSession
    Interaction --> ActionRunner
    ActionRunner --> BrowserSession
    Extract --> Translator
    FetchRequest --> Translator
    BrowserRequest --> Translator
    PersistentFetch --> Translator
    Translator --> Model
    Network --> Server
```

Sources: [scrapling/core/ai/server.py:16-18](), [scrapling/core/ai/server.py:114-179](), [scrapling/core/ai/server.py:40-43](), [scrapling/core/ai/_browser_actions.py:168-181](), [tests/ai/test_ai_mcp.py:40-58]()

The `ScraplingMCPServer` implementation uses the MCP server library and integrates Scrapling’s `FetcherSession`, `AsyncStealthySession`, response conversion, browser-action execution, and network formatting components. [scrapling/core/ai/server.py:16-23](), [scrapling/core/ai/server.py:30-43]()

**Diagram: MCP tools mapped to implementation entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Request["make_request"]
        OneShot["browser_fetch_once"]
        OpenBrowser["browser_open"]
        OpenHTTP["open_request_session"]
        Actions["browser_actions"]
        Screenshot["browser_screenshot"]
        BrowserHistory["browser_network_request"]
    end
    subgraph "Code Entity Space"
        Server["ScraplingMCPServer"]
        HTTPClient["FetcherSession"]
        BrowserClient["AsyncStealthySession"]
        RemoteClient["AsyncRemoteSession"]
        Runner["_run_actions"]
        Response["ResponseModel"]
    end
    Request --> Server
    OneShot --> Server
    OpenBrowser --> Server
    OpenHTTP --> Server
    Actions --> Runner
    Runner --> Server
    Server --> HTTPClient
    Server --> BrowserClient
    Server --> RemoteClient
    Server --> Response
    Screenshot --> Server
    BrowserHistory --> Server
```

Sources: [scrapling/core/ai/server.py:16-23](), [scrapling/core/ai/server.py:40-43](), [scrapling/core/ai/server.py:114-120](), [tests/ai/test_ai_mcp.py:40-58]()

## Installation and Setup

Install Scrapling with the `ai` extra to use the MCP server. Browser-based tools also require installing browser dependencies. [docs/locales/ko/ai/mcp-server.md:96-106]()

Sources: [docs/locales/ko/ai/mcp-server.md:96-106]()

## Starting the Server, Transports, and Authentication

The server can be started with the `scrapling mcp` CLI command or instantiated through `ScraplingMCPServer`. The API reference documents `serve(http=False, host=..., port=...)` for programmatic startup and an `executable_path` constructor option for selecting a Chromium-compatible browser executable. [docs/api-reference/mcp-server.md:10-29]()

The implementation defines `MCP_AUTH_TOKEN_ENV` as `SCRAPLING_MCP_AUTH_TOKEN` and imports MCP token-verification and authentication-settings interfaces. The server module also defines `_StaticTokenVerifier` and `_normalize_credentials`; tests import these helpers. [scrapling/core/ai/server.py:19-20](), [scrapling/core/ai/server.py:72-73](), [tests/ai/test_ai_mcp.py:28-35]()

Sources: [docs/api-reference/mcp-server.md:10-29](), [scrapling/core/ai/server.py:19-20](), [scrapling/core/ai/server.py:72-73](), [tests/ai/test_ai_mcp.py:28-35]()

## Available Tools and Mapping

The tool inventory comprises 17 names, including one-shot HTTP and browser fetches, persistent session operations, browser actions and observation, screenshots, extraction, JavaScript evaluation, and network inspection. [tests/ai/test_ai_mcp.py:40-58]()

| Tool | Category | Purpose |
|---|---|---|
| `make_request` | One-shot HTTP | Make an HTTP request using a supported method and return extracted response content. [docs/ai/mcp-server.md:19-23](), [tests/ai/test_ai_mcp.py:137-176]() |
| `browser_fetch_once` | One-shot browser | Render and fetch a URL with a browser, then finish the one-shot operation. [docs/ai/mcp-server.md:24-25](), [docs/api-reference/mcp-server.md:77-79]() |
| `browser_open` | Session management | Create a persistent stealth browser session. [docs/ai/mcp-server.md:27-33]() |
| `open_request_session` | Session management | Create a persistent static HTTP session. [docs/ai/mcp-server.md:27-33]() |
| `close_session` | Session management | Close a persistent session and release its resources. [docs/ai/mcp-server.md:29-33]() |
| `list_sessions` | Session management | List active sessions and their effective settings. [docs/ai/mcp-server.md:29-33]() |
| `browser_save_state` | Browser state | Save cookies, local storage, and IndexedDB to a Playwright-compatible JSON file. [docs/ai/mcp-server.md:35-40]() |
| `browser_load_state` | Browser state | Restore saved state into an open browser session. [docs/ai/mcp-server.md:35-40]() |
| `browser_fetch` | Session fetch | Fetch through an open browser session; can provide a structured snapshot. [docs/ai/mcp-server.md:42-44]() |
| `session_make_request` | Session fetch | Make an HTTP request through an open request session. [docs/ai/mcp-server.md:42-44]() |
| `browser_screenshot` | Visual capture | Capture the page or an element as an image. [docs/ai/mcp-server.md:46-49]() |
| `browser_observe` | Visual capture | Return a short sequence of images to help observe page changes. [docs/ai/mcp-server.md:46-49]() |
| `browser_extract` | Content reading | Read current page or element content as snapshot, HTML, Markdown, or text. [docs/ai/mcp-server.md:51-53]() |
| `browser_actions` | Browser interaction | Run a sequence of browser actions. [docs/ai/mcp-server.md:55-65]() |
| `browser_evaluate` | JavaScript | Run JavaScript in the current page and return results. [docs/ai/mcp-server.md:67-69]() |
| `browser_network_requests` | Network history | Search completed browser requests with pagination. [docs/ai/mcp-server.md:71-72](), [docs/api-reference/mcp-server.md:93-94]() |
| `browser_network_request` | Network history | Inspect a recorded request’s summary, headers, sent data, or response text. [docs/api-reference/mcp-server.md:93-94]() |

`ResponseModel` contains a status code, a list of content strings, and the response URL. Session models include `SessionCreatedModel`, `SessionInfo`, and `SessionClosedModel`; `SessionInfo` adds creation time, liveness, and settings. [scrapling/core/ai/server.py:114-120](), [scrapling/core/ai/server.py:131-154]()

Sources: [tests/ai/test_ai_mcp.py:40-58](), [docs/ai/mcp-server.md:19-72](), [docs/api-reference/mcp-server.md:93-94](), [scrapling/core/ai/server.py:114-154]()

### Tool-to-Fetcher Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        Request["make_request"]
        FetchOnce["browser_fetch_once"]
        SessionRequest["session_make_request"]
        SessionBrowser["browser_fetch"]
        Actions["browser_actions"]
    end
    subgraph "Code Entity Space"
        Server["ScraplingMCPServer"]
        Static["FetcherSession"]
        Stealth["AsyncStealthySession"]
        Remote["AsyncRemoteSession"]
        Runner["_run_actions"]
    end
    Request --> Server
    FetchOnce --> Server
    SessionRequest --> Server
    SessionBrowser --> Server
    Actions --> Runner
    Runner --> Server
    Server --> Static
    Server --> Stealth
    Server --> Remote
```

Sources: [scrapling/core/ai/server.py:40-43](), [tests/ai/test_ai_mcp.py:40-58]()

## Sessions and Browser State

`browser_open` creates a reusable stealth browser session for subsequent `browser_fetch` and browser-interaction calls. `open_request_session` creates a static session for `session_make_request`; it retains cookies, connections, and browser impersonation settings between requests. `list_sessions` exposes effective settings, and `close_session` releases the session. [docs/ai/mcp-server.md:27-33](), [docs/ai/mcp-server.md:42-44]()

The server represents an active session with `_SessionEntry`, which holds the session object, a `session_type` (`"stealthy"` or `"static"`), and a creation timestamp. `_session_settings` produces JSON-safe settings for static and browser sessions. [scrapling/core/ai/server.py:69-70](), [scrapling/core/ai/server.py:85-103](), [scrapling/core/ai/server.py:156-161]()

`browser_save_state` saves cookies, local storage, and IndexedDB to a Playwright-compatible JSON file on the server machine. `browser_load_state` restores saved state into an open session; state files do not preserve `sessionStorage`, open tabs, or browser settings. [docs/ai/mcp-server.md:35-40]()

Sources: [docs/ai/mcp-server.md:27-44](), [scrapling/core/ai/server.py:69-70](), [scrapling/core/ai/server.py:85-103](), [scrapling/core/ai/server.py:156-161]()

## Browser Actions and Interactions

`browser_actions` accepts an ordered list of discriminated action objects. `BrowserAction` defines 14 action variants: `move`, `click`, `mouse_down`, `mouse_up`, `wheel`, `textbox`, `checkbox`, `radio`, `combobox`, `press_key`, `dialog`, `wait_time`, `wait_element`, and `wait_load`. [scrapling/core/ai/_browser_actions.py:40-165]()

`_validate_actions` validates target requirements before the action chain runs. In particular, mouse movement and clicks must use either a target or coordinate pair, while form actions require a target. `_run_actions` executes the ordered chain on a browser page. [scrapling/core/ai/_browser_actions.py:168-181]()

| Action group | Types | Behavior |
|---|---|---|
| Mouse | `move`, `click`, `mouse_down`, `mouse_up`, `wheel` | Move or click at an element or coordinate, hold/release a button, or scroll. [scrapling/core/ai/_browser_actions.py:40-81]() |
| Form fields | `textbox`, `checkbox`, `radio`, `combobox` | Enter text, set checkbox/radio state, or choose dropdown option labels. [scrapling/core/ai/_browser_actions.py:119-145]() |
| Keyboard and dialogs | `press_key`, `dialog` | Press a key or shortcut, or accept/dismiss a dialog and optionally provide prompt text. [scrapling/core/ai/_browser_actions.py:106-117]() |
| Waits | `wait_time`, `wait_element`, `wait_load` | Pause, wait for an element state, or wait for a document load state. [scrapling/core/ai/_browser_actions.py:83-104]() |

The documentation describes selectors, snapshot references, and coordinates as ways to target interactions. Waits include element states (`attached`, `detached`, `visible`, `hidden`) and load states (`domcontentloaded`, `load`, `networkidle`). [docs/ai/mcp-server.md:57-65](), [tests/ai/test_ai_mcp.py:47-50](), [tests/ai/test_browser_wait.py:49-75]()

Sources: [scrapling/core/ai/_browser_actions.py:40-181](), [docs/ai/mcp-server.md:57-65](), [tests/ai/test_ai_mcp.py:47-50](), [tests/ai/test_browser_wait.py:49-75]()

## Content Extraction and Prompt-Injection Stripping

`_translate_response` converts a Scrapling response into `ResponseModel`. It delegates extraction to `Convertor._extract_content`, passing the selected extraction type, optional CSS selector, and `main_content_only` setting, then removes control characters from each returned content chunk. [scrapling/core/ai/server.py:163-179]()

The MCP documentation also describes prompt-injection-oriented stripping of hidden page content, including elements hidden with inline styles or `aria-hidden`, hidden slots, zero-width characters, HTML comments, and `template` tags. This content sanitization is distinct from `_translate_response`’s explicit control-character filtering. [docs/locales/ko/ai/mcp-server.md:86-95](), [scrapling/core/ai/server.py:169-179]()

### Extraction Data Flow

```mermaid
graph LR
    Page["Scrapling Response"]
    Extractor["Convertor._extract_content"]
    Chunks["Extracted content chunks"]
    Sanitizer["_CONTROL_CHARS_PATTERN.sub"]
    Translator["_translate_response"]
    Model["ResponseModel"]
    Page --> Translator
    Translator --> Extractor
    Extractor --> Chunks
    Chunks --> Sanitizer
    Sanitizer --> Model
```

Sources: [scrapling/core/ai/server.py:39-41](), [scrapling/core/ai/server.py:163-179](), [tests/ai/test_ai_mcp.py:61-78]()

The control-character test verifies that characters such as backspace and form feed are removed from translated content while tabs and newlines remain permitted. [tests/ai/test_ai_mcp.py:61-78]()

Sources: [tests/ai/test_ai_mcp.py:61-78]()

## Network History

`browser_network_requests` searches completed requests recorded across browser tabs, page loads, and actions; its results support pagination. `browser_network_request` retrieves details for a selected recorded request without repeating the request. The API reference describes request summaries, headers, sent data, and text response bodies, along with notes for missing or partial data. [docs/ai/mcp-server.md:71-72](), [docs/api-reference/mcp-server.md:39-55](), [docs/api-reference/mcp-server.md:93-94]()

Sources: [docs/ai/mcp-server.md:71-72](), [docs/api-reference/mcp-server.md:39-55](), [docs/api-reference/mcp-server.md:93-94]()

## Client Integration

MCP-compatible clients can invoke the server tools through the supported server transport. For Python integrations, the API reference shows importing `ScraplingMCPServer` from `scrapling.core.ai` and calling `serve` with transport and host/port options. [docs/api-reference/mcp-server.md:10-23]()

Sources: [docs/api-reference/mcp-server.md:10-23]()

## Agent Skill Integration

The repository includes a Scrapling agent-skill bundle with an MCP server reference guide. The reference documents the MCP tool workflows for agent use. [agent-skill/Scrapling-Skill/references/mcp-server.md:1-7]()

Sources: [agent-skill/Scrapling-Skill/references/mcp-server.md:1-7]()

---

# Page: Agent Skill and RAG Workflows

# Agent Skill and RAG Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-skill/Scrapling-Skill/references/building-rag-systems.md](agent-skill/Scrapling-Skill/references/building-rag-systems.md)
- [agent-skill/Scrapling-Skill/references/fetching/choosing.md](agent-skill/Scrapling-Skill/references/fetching/choosing.md)
- [agent-skill/Scrapling-Skill/references/integrations/scrapy.md](agent-skill/Scrapling-Skill/references/integrations/scrapy.md)
- [agent-skill/Scrapling-Skill/references/parsing/main_classes.md](agent-skill/Scrapling-Skill/references/parsing/main_classes.md)
- [docs/ai/agent-skill.md](docs/ai/agent-skill.md)
- [docs/ai/building-rag-systems.md](docs/ai/building-rag-systems.md)
- [docs/integrations/scrapy.md](docs/integrations/scrapy.md)
- [scrapling/integrations/scrapy.py](scrapling/integrations/scrapy.py)
- [scrapling/spiders/templates/site_to_markdown.py](scrapling/spiders/templates/site_to_markdown.py)

</details>



This page documents Scrapling's agent-skill package (`Scrapling-Skill` bundle) and its Retrieval-Augmented Generation (RAG) oriented features. It covers how Scrapling equips AI coding agents with deep domain knowledge through the `SKILL.md` specification, converts raw web responses into sanitized, LLM-ready Markdown via `Response.markdown()`, and automates whole-site corpus generation using `SiteToMarkdownSpider` (aliased as `ContentSpider`) [agent-skill/Scrapling-Skill/references/building-rag-systems.md:1-50](), [scrapling/spiders/templates/site_to_markdown.py:30-50]().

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

Title: "Agent Skill Integration Flow"
```mermaid
graph TD
    sub5 ["Natural Language Space"]
    sub5 -->| "User Prompt / Agent Request" | node1
    
    sub6 ["Code Entity Space"]
    node1["SKILL.md"] -->| "Clawhub / skills.sh" | node2["scrapling-official"]
    node2 -->| "Execution with --ai-targeted" | node3["scrapling extract"]
    node3 -->| "Sanitized Output" | node4["Agent Context"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Agent Skill architecture bridging natural language agent commands to executable Scrapling CLI routines [docs/ai/agent-skill.md:1-41]().*

**Sources:** `docs/ai/agent-skill.md:1-41`, `agent-skill/Scrapling-Skill/SKILL.md:1-50`

---

## 2. Response Markdown Conversion

RAG systems depend on clean textual tokens. Raw HTML introduces structural markup, navigation blocks, inline scripts, tracking tags, and hidden content that degrade retrieval quality and waste embedding tokens. Scrapling provides a native Markdown conversion utility directly on its unified `Response` object [agent-skill/Scrapling-Skill/references/fetching/choosing.md:78-83]().

Every fetcher (`Fetcher`, `AsyncFetcher`, `StealthyFetcher`) yields a `Response` instance equipped with the `markdown()` method [agent-skill/Scrapling-Skill/references/building-rag-systems.md:15-23]().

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

Title: "Markdown Conversion Data Flow"
```mermaid
graph TD
    sub5 ["Natural Language Space"]
    sub5 -->| "Request Markdown Extraction" | node1
    
    sub6 ["Code Entity Space"]
    node1["Fetcher.get()"] -->| "Returns" | node2["Response"]
    node2 -->| "Invokes markdown()" | node3["Response.markdown()"]
    node3 -->| "Strips Scripts and Hidden Nodes" | node4["Sanitized DOM"]
    node4 -->| "Generates" | node5["LLM-Ready Markdown Output"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Data flow for converting raw web responses into sanitized Markdown via `Response.markdown()` [agent-skill/Scrapling-Skill/references/building-rag-systems.md:15-43]().*

**Sources:** `agent-skill/Scrapling-Skill/references/building-rag-systems.md:15-43`, `agent-skill/Scrapling-Skill/references/fetching/choosing.md:78-83`

---

## 3. Bulk Ingestion Pipelines (`SiteToMarkdownSpider`)

To ingest entire websites into a Markdown corpus for vector database ingestion, Scrapling provides the `SiteToMarkdownSpider` template (also exported as `ContentSpider`) [scrapling/spiders/templates/site_to_markdown.py:30-96](). Built on top of the spider framework (`CrawlSpider`), it inherits automatic concurrency control, `AutoThrottle`, robots.txt compliance, and pause/resume capabilities [agent-skill/Scrapling-Skill/references/building-rag-systems.md:46-51]().

### Implementation Mechanics
`SiteToMarkdownSpider` is defined in `scrapling/spiders/templates/site_to_markdown.py`. It requires `allowed_domains` to be explicitly configured to constrain the crawl scope [scrapling/spiders/templates/site_to_markdown.py:51-57]().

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

During execution, `parse()` extracts page titles and Markdown strings, tracking traversal depth via internal counters [scrapling/spiders/templates/site_to_markdown.py:64-77]().

When `output_dir` is specified, `on_scraped_item()` automatically persists individual Markdown files using asynchronous path operations (`AsyncPath`), generating filesystem-safe names through `_filename_for()` [scrapling/spiders/templates/site_to_markdown.py:78-94]().

**Sources:** `scrapling/spiders/templates/site_to_markdown.py:30-96`, `agent-skill/Scrapling-Skill/references/building-rag-systems.md:46-51`

---

## 4. Building End-to-End RAG Ingestion Systems

The output generated by `SiteToMarkdownSpider` (via `.jsonl` exports) integrates directly with embedding pipelines and vector stores [agent-skill/Scrapling-Skill/references/building-rag-systems.md:86-98]().

### Ingestion Script Example
```python
import json

with open("docs.jsonl", encoding="utf-8") as f:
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

- [scrapling/engines/__init__.py](scrapling/engines/__init__.py)
- [scrapling/engines/_browsers/_config_tools.py](scrapling/engines/_browsers/_config_tools.py)
- [scrapling/engines/constants.py](scrapling/engines/constants.py)
- [scrapling/engines/toolbelt/__init__.py](scrapling/engines/toolbelt/__init__.py)
- [scrapling/engines/toolbelt/fingerprints.py](scrapling/engines/toolbelt/fingerprints.py)
- [scrapling/engines/toolbelt/navigation.py](scrapling/engines/toolbelt/navigation.py)
- [scrapling/engines/toolbelt/proxy_rotation.py](scrapling/engines/toolbelt/proxy_rotation.py)
- [tests/fetchers/test_proxy_rotation.py](tests/fetchers/test_proxy_rotation.py)

</details>



This page introduces Scrapling's advanced capabilities that distinguish it from traditional web scraping libraries. These features address common production scraping challenges: website structure changes, anti-bot detection, performance optimization, and dynamic content loading.

The advanced features covered here are:
- **Adaptive Parsing** — Automatic element relocation when website structure changes.
- **Stealth and Anti-Detection** — Browser fingerprinting, humanization, and anti-bot bypass.
- **Proxy Management** — Rotation strategies and error detection.
- **Resource Management** — Browser tab pools and resource blocking.
- **Wait Strategies** — Fine-grained control over page loading and dynamic content.

For detailed implementation of the parsing engine that underlies these features, see [HTML Parsing and Selectors](#2.2). For configuration details, see [Browser Configuration](#4.6).

Sources: [scrapling/engines/toolbelt/fingerprints.py:1-93](), [scrapling/engines/toolbelt/navigation.py:1-131]()

## Advanced Feature Architecture

The following diagram maps high-level feature spaces to their underlying code entities, bridging natural language concepts to concrete code symbols.

**Diagram: Advanced Feature Code Mapping**
```mermaid
graph TB
    subgraph "ProxyAndTrafficSpace"
        ROTATOR["ProxyRotator (scrapling/engines/toolbelt/proxy_rotation.py)"]
        INTERCEPT["create_intercept_handler (scrapling/engines/toolbelt/navigation.py)"]
        PROXY_DICT["construct_proxy_dict (scrapling/engines/toolbelt/navigation.py)"]
        ROTATOR -->|uses| PROXY_DICT
    end
    
    subgraph "StealthAndFingerprintSpace"
        FINGERPRINT["generate_headers (scrapling/engines/toolbelt/fingerprints.py)"]
        OS_HELPER["get_os_name (scrapling/engines/toolbelt/fingerprints.py)"]
        VERSION_HELPER["driven_browser_version (scrapling/engines/toolbelt/fingerprints.py)"]
        FINGERPRINT -->|calls| OS_HELPER
        FINGERPRINT -->|calls| VERSION_HELPER
    end
    
    subgraph "NavigationAndInterceptionSpace"
        HANDLER["create_intercept_handler (scrapling/engines/toolbelt/navigation.py)"]
        ASYNC_HANDLER["create_async_intercept_handler (scrapling/engines/toolbelt/navigation.py)"]
        DOMAIN_CHECK["_is_domain_blocked (scrapling/engines/toolbelt/navigation.py)"]
        HANDLER -->|calls| DOMAIN_CHECK
        ASYNC_HANDLER -->|calls| DOMAIN_CHECK
    end
```
Sources: [scrapling/engines/toolbelt/fingerprints.py:24-90](), [scrapling/engines/toolbelt/navigation.py:22-94]()

## Adaptive Parsing and Element Relocation

The adaptive parsing system enables scrapers to survive website redesigns by automatically relocating elements based on stored structural properties. When a selector fails, Scrapling can search the page structure using similarity algorithms.

For details, see [Adaptive Parsing and Element Relocation](#4.1).

Sources: [scrapling/engines/toolbelt/__init__.py:1-3]()

## Stealth and Anti-Detection

Scrapling implements multiple layers of stealth. While standard fetchers provide TLS impersonation, browser-based fetchers utilize advanced configurations to patch CDP leaks, randomize fingerprints, and handle canvas/WebGL noise. Headers are generated using browserforge integration via `generate_headers` [scrapling/engines/toolbelt/fingerprints.py:66-90](), which adapts to the current operating system [scrapling/engines/toolbelt/fingerprints.py:24-43]() and driven browser version [scrapling/engines/toolbelt/fingerprints.py:46-64]().

For details, see [Stealth and Anti-Detection](#4.2).

Sources: [scrapling/engines/toolbelt/fingerprints.py:24-90]()

## Proxy Management and Rotation

Proxy management is centralized in the `ProxyRotator` class [scrapling/engines/toolbelt/proxy_rotation.py:39-104](). It supports thread-safe cyclic rotation [scrapling/engines/toolbelt/proxy_rotation.py:33-37]() and custom rotation strategies via callables, handling both string URLs and dictionary configurations [scrapling/engines/toolbelt/proxy_rotation.py:51-86](). The engine uses `is_proxy_error` [scrapling/engines/toolbelt/proxy_rotation.py:27-31]() to detect proxy-related failures across HTTP and browser errors.

**Diagram: Proxy Rotation Flow**
```mermaid
sequenceDiagram
    participant S as "ProxyRotator"
    participant F as "Strategy"
    participant C as "ClientSession"
    
    C->>S: "get_proxy()"
    S->>F: "cyclic_rotation(proxies, current_index)"
    F-->>S: "proxy, next_index"
    S-->>C: "ProxyType"
    Note over C,S: "Request Execution and Error Detection"
    C->>S: "is_proxy_error(exception)"
```
Sources: [scrapling/engines/toolbelt/proxy_rotation.py:27-93]()

For details, see [Proxy Management and Rotation](#4.3).

## Resource Management and Performance

Performance is optimized through page pooling and background resource filtering. Request interception is handled by `create_intercept_handler` and `create_async_intercept_handler` [scrapling/engines/toolbelt/navigation.py:43-94](), which drop unnecessary resource types defined in `EXTRA_RESOURCES` [scrapling/engines/constants.py:2-13]() and block blacklisted domains using efficient suffix-tree checks via `_is_domain_blocked` [scrapling/engines/toolbelt/navigation.py:22-40]().

For details, see [Resource Management and Performance](#4.4).

Sources: [scrapling/engines/constants.py:2-13](), [scrapling/engines/toolbelt/navigation.py:22-94]()

## Wait Strategies and Page Loading

Scrapling provides granular control over page lifecycle events, network idle states, element conditions, and custom page actions during navigation.

For details, see [Wait Strategies and Page Loading](#4.5).

Sources: [scrapling/engines/constants.py:15-98]()

## Browser Configuration

Configuration classes and validators oversee launch arguments, stealth arguments (`STEALTH_ARGS`, `DEFAULT_ARGS`, `HARMFUL_ARGS`) [scrapling/engines/constants.py:15-98](), context options, and remote CDP connections.

For details, see [Browser Configuration](#4.6).

Sources: [scrapling/engines/constants.py:15-98]()

---

# Page: Adaptive Parsing and Element Relocation

# Adaptive Parsing and Element Relocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/development/adaptive_storage_system.md](docs/development/adaptive_storage_system.md)
- [docs/development/scrapling_custom_types.md](docs/development/scrapling_custom_types.md)
- [scrapling/core/_types.py](scrapling/core/_types.py)
- [scrapling/core/custom_types.py](scrapling/core/custom_types.py)
- [scrapling/core/storage.py](scrapling/core/storage.py)
- [scrapling/core/translator.py](scrapling/core/translator.py)
- [scrapling/parser.py](scrapling/parser.py)
- [tests/parser/test_adaptive.py](tests/parser/test_adaptive.py)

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
        D --> E[("SQLiteStorageSystem (storage.py)")]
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
- **Tag Name**: The element's own tag accessed via `Selector` attributes [scrapling/parser.py:139]().
- **Attributes**: A dictionary of all element attributes stored as `AttributesHandler` [scrapling/parser.py:138]().
- **Text Content**: Direct text nodes handled by `TextHandler` [scrapling/parser.py:137]().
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
If a website changes its domain or structure during a migration, custom storage implementations can normalize or map domain keys to ensure seamless tracking [scrapling/core/storage.py:21-39]().

Sources: [scrapling/parser.py:93-176](), [scrapling/parser.py:609-664](), [scrapling/core/storage.py:21-39](), [tests/parser/test_adaptive.py:46-57]()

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
- [scrapling/engines/toolbelt/fingerprints.py](scrapling/engines/toolbelt/fingerprints.py)
- [scrapling/engines/toolbelt/navigation.py](scrapling/engines/toolbelt/navigation.py)
- [scrapling/engines/toolbelt/proxy_rotation.py](scrapling/engines/toolbelt/proxy_rotation.py)
- [scrapling/fetchers/__init__.py](scrapling/fetchers/__init__.py)
- [scrapling/fetchers/stealth_chrome.py](scrapling/fetchers/stealth_chrome.py)
- [tests/fetchers/test_cloudflare_polling.py](tests/fetchers/test_cloudflare_polling.py)
- [tests/fetchers/test_cloudflare_readiness.py](tests/fetchers/test_cloudflare_readiness.py)
- [tests/fetchers/test_proxy_rotation.py](tests/fetchers/test_proxy_rotation.py)

</details>



## Purpose and Scope

This page describes the stealth-related configuration and mechanisms visible in the supplied code: generated browser-like headers, browser request filtering, configurable fingerprint mitigations, and Cloudflare challenge solving. The supplied excerpts do not show the implementation details for TLS impersonation, CDP leak patching, canvas noise injection, WebRTC blocking, or the challenge-solving algorithm; those are identified below as limits of the available code evidence. [scrapling/engines/toolbelt/fingerprints.py:66-93](), [scrapling/engines/_browsers/_validators.py:139-150](), [scrapling/engines/_browsers/_stealth.py:19-21]()

Sources: [scrapling/engines/toolbelt/fingerprints.py:66-93](), [scrapling/engines/_browsers/_validators.py:139-150](), [scrapling/engines/_browsers/_stealth.py:19-21]()

---

## Multi-Layer Stealth Architecture

The code associates HTTP header generation with `generate_headers`, browser stealth configuration with `StealthConfig`, and browser request filtering with the route handlers in `navigation.py`. The supplied excerpts do not show a TLS impersonation call path or a CDP leak-patching implementation, so neither is represented as an implemented flow here. [scrapling/engines/toolbelt/fingerprints.py:66-93](), [scrapling/engines/_browsers/_validators.py:59-95](), [scrapling/engines/toolbelt/navigation.py:22-94]()

**Diagram: Configuration and request-filtering entities**

```mermaid
graph TB
    subgraph "Natural language: HTTP headers"
        generate_headers["generate_headers"]
        get_os_name["get_os_name"]
        driven_browser_version["driven_browser_version"]
    end
    subgraph "Natural language: browser stealth options"
        StealthConfig["StealthConfig"]
        StealthySession["StealthySession"]
    end
    subgraph "Natural language: browser request filtering"
        create_intercept_handler["create_intercept_handler"]
        create_async_intercept_handler["create_async_intercept_handler"]
        is_domain_blocked["_is_domain_blocked"]
    end
    get_os_name --> generate_headers
    driven_browser_version --> generate_headers
    StealthConfig --> StealthySession
    StealthySession --> create_intercept_handler
    StealthySession --> create_async_intercept_handler
    create_intercept_handler --> is_domain_blocked
    create_async_intercept_handler --> is_domain_blocked
```

Sources: [scrapling/engines/toolbelt/fingerprints.py:24-90](), [scrapling/engines/_browsers/_validators.py:59-95](), [scrapling/engines/_browsers/_stealth.py:24-40](), [scrapling/engines/toolbelt/navigation.py:22-94]()

---

## HTTP-Level Stealth (Static Fetchers)

The supplied code defines static-fetcher request options including `impersonate`, `http3`, and `stealthy_headers`, but does not include the static fetcher implementation or establish how those options are applied to requests. Accordingly, this page does not claim a specific TLS fingerprinting or impersonation data flow. [scrapling/engines/_browsers/_types.py:26-48]()

### Automatic Header Generation

`generate_headers(browser_mode=False)` uses `browserforge`’s `HeaderGenerator` to produce headers. It derives an OS name using `get_os_name()`, chooses a desktop or mobile device category, and configures candidate browser families. When `browser_mode=True`, it limits the browser list to Chrome and, if `driven_browser_version()` can determine the installed Patchright Chromium major version, rewrites the generated User-Agent’s Chrome version to that major version. [scrapling/engines/toolbelt/fingerprints.py:24-90]()

| Function or value | Role |
|---|---|
| `get_os_name()` | Maps the host platform to a `browserforge` OS name; for an unrecognized platform, returns the supported OS set. [scrapling/engines/toolbelt/fingerprints.py:24-43]() |
| `driven_browser_version()` | Reads the Chromium version from the automation package’s bundled `browsers.json`; returns `None` when it cannot determine a version. [scrapling/engines/toolbelt/fingerprints.py:45-63]() |
| `generate_headers()` | Selects OS, device, and browser candidates and calls `HeaderGenerator.generate()`. In browser mode, aligns the generated Chrome User-Agent version when the driven version is available. [scrapling/engines/toolbelt/fingerprints.py:66-90]() |
| `__default_useragent__` | Is initialized from `generate_headers(browser_mode=False)`. [scrapling/engines/toolbelt/fingerprints.py:93-93]() |

The function’s implementation is header generation; the supplied excerpt does not show the static fetcher call site that consumes those headers. [scrapling/engines/toolbelt/fingerprints.py:66-93]()

Sources: [scrapling/engines/toolbelt/fingerprints.py:24-93]()

---

## Browser-Level Request Filtering and Resource Blocking

`SyncSession._get_page()` installs a route handler when resource disabling or domain blocking is requested. The handler is created by `create_intercept_handler()`; the async counterpart is `create_async_intercept_handler()`. Both can abort requests based on resource type or blocked hostname and continue other requests. [scrapling/engines/_browsers/_base.py:134-156](), [scrapling/engines/toolbelt/navigation.py:43-94]()

### Request Interception Handler

- **Resource types:** With `disable_resources=True`, the handlers abort requests whose `resource_type` is in `EXTRA_RESOURCES`. [scrapling/engines/toolbelt/navigation.py:43-56](), [scrapling/engines/toolbelt/navigation.py:70-83]()
- **Domain matching:** `_is_domain_blocked()` checks the hostname and successive parent-domain suffixes against a `frozenset` of configured domains. Matching requests are aborted; other requests continue. [scrapling/engines/toolbelt/navigation.py:22-40](), [scrapling/engines/toolbelt/navigation.py:53-67]()
- **Ad-domain blocking:** `PlaywrightConfig.__post_init__()` merges `AD_DOMAINS` into `blocked_domains` when `block_ads=True`, retaining any domains already supplied by the caller. [scrapling/engines/_browsers/_validators.py:130-136]()

**Diagram: Browser request-filtering flow**

```mermaid
flowchart TD
    _get_page["_get_page"] --> route["page.route"]
    route --> handler["create_intercept_handler"]
    handler --> resource{"resource_type in EXTRA_RESOURCES?"}
    resource -->|"yes"| abortResource["route.abort"]
    resource -->|"no"| domains{"blocked_domains configured?"}
    domains -->|"no"| continueRequest["route.continue_"]
    domains -->|"yes"| hostname["urlparse request hostname"]
    hostname --> match["_is_domain_blocked"]
    match -->|"yes"| abortDomain["route.abort"]
    match -->|"no"| continueRequest
    blockAds["PlaywrightConfig block_ads"] --> AD_DOMAINS["AD_DOMAINS"]
    AD_DOMAINS --> blockedDomains["blocked_domains"]
```

Sources: [scrapling/engines/_browsers/_base.py:134-156](), [scrapling/engines/_browsers/_validators.py:130-136](), [scrapling/engines/toolbelt/navigation.py:22-67]()

---

## Enhanced Anti-Fingerprinting (`StealthySession`)

`StealthConfig` extends `PlaywrightConfig` with `allow_webgl`, `hide_canvas`, `block_webrtc`, and `solve_cloudflare`. These fields establish the available configuration surface, but the supplied excerpts do not show the browser-init-script or CDP code that would implement canvas, WebRTC, or CDP changes. Do not infer specific patch behavior from the option names alone. [scrapling/engines/_browsers/_validators.py:139-150]()

`StealthySession` is a synchronous browser session manager. Its `start()` method starts Patchright, creates a context, and initializes that context; the supplied excerpt does not show the context-construction details that apply individual stealth options. [scrapling/engines/_browsers/_stealth.py:24-25](), [scrapling/engines/_browsers/_stealth.py:83-105]()

| Parameter | Default | What the supplied code establishes |
|---|---:|---|
| `solve_cloudflare` | `False` | Is a `StealthConfig` option; when enabled, validation raises `timeout` to at least 60,000 ms. [scrapling/engines/_browsers/_validators.py:139-150]() |
| `hide_canvas` | `False` | Is a `StealthConfig` option. Its implementation is not shown in the supplied excerpts. [scrapling/engines/_browsers/_validators.py:139-143]() |
| `block_webrtc` | `False` | Is a `StealthConfig` option. Its implementation is not shown in the supplied excerpts. [scrapling/engines/_browsers/_validators.py:139-143]() |
| `allow_webgl` | `True` | Is a `StealthConfig` option. Its implementation is not shown in the supplied excerpts. [scrapling/engines/_browsers/_validators.py:139-143]() |
| `real_chrome` | `False` | Is a `PlaywrightConfig` option. The supplied excerpt does not show how it changes browser launch behavior. [scrapling/engines/_browsers/_validators.py:80-87]() |
| `dns_over_https` | `False` | Is a `PlaywrightConfig` option. The supplied excerpt does not show its implementation or DNS request flow. [scrapling/engines/_browsers/_validators.py:88-96]() |

The fetcher API documentation describes `hide_canvas` as adding random noise to canvas operations and `block_webrtc` as forcing WebRTC to respect proxy settings. These descriptions document the option intent, not the mechanism: the implementation is not present in the supplied fetcher excerpt. [scrapling/fetchers/stealth_chrome.py:38-42]()

Sources: [scrapling/engines/_browsers/_validators.py:59-96](), [scrapling/engines/_browsers/_validators.py:139-150](), [scrapling/engines/_browsers/_stealth.py:24-25](), [scrapling/engines/_browsers/_stealth.py:83-105](), [scrapling/fetchers/stealth_chrome.py:38-42]()

---

## Cloudflare Challenge Solving (`_cloudflare_solver`)

`_stealth.py` defines `__CF_PATTERN__`, matching URLs under Cloudflare’s challenge-platform path, and sets `__CF_MAX_SOLVE_ATTEMPTS__` to `3`. The supplied excerpt does not include the `_cloudflare_solver` implementation or the call site that uses these constants, so the challenge-detection and solving steps cannot be documented in detail from the available code. [scrapling/engines/_browsers/_stealth.py:19-21]()

Enabling `solve_cloudflare` through `StealthConfig` ensures the configured timeout is at least 60,000 ms. The browser-fetcher API describes the option as solving Turnstile and Interstitial challenges before returning a response. [scrapling/engines/_browsers/_validators.py:145-150](), [scrapling/fetchers/stealth_chrome.py:36-42]()

The readiness tests exercise the option in both synchronous and asynchronous sessions, including delayed challenge scripts, delayed frames, an initially present checkbox, and a page with ongoing background requests. They assert that the widget was clicked and that the response contains the resulting page state; these tests demonstrate expected behavior, not the omitted solver algorithm. [tests/fetchers/test_cloudflare_readiness.py:81-108](), [tests/fetchers/test_cloudflare_readiness.py:111-135]()

**Diagram: Cloudflare-related symbols and observable test flow**

```mermaid
flowchart LR
    solveOption["StealthConfig.solve_cloudflare"] --> timeoutRule["timeout at least 60000 ms"]
    CFPattern["__CF_PATTERN__"] --> challengeURLs["Cloudflare challenge-platform URLs"]
    maxAttempts["__CF_MAX_SOLVE_ATTEMPTS__ = 3"] --> solverDetail["solver implementation not shown"]
    readinessTest["test_cloudflare_readiness.py"] --> sessionFetch["StealthySession.fetch"]
    sessionFetch --> response["Response page state asserted"]
```

Sources: [scrapling/engines/_browsers/_validators.py:145-150](), [scrapling/engines/_browsers/_stealth.py:19-21](), [tests/fetchers/test_cloudflare_readiness.py:81-108](), [tests/fetchers/test_cloudflare_readiness.py:111-135]()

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

Sources: `scrapling/engines/toolbelt/proxy_rotation.py:39-105`, `scrapling/engines/toolbelt/navigation.py:97-130`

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
- [docs/assets/scrapling_shell_curl.png](docs/assets/scrapling_shell_curl.png)
- [docs/benchmarks.md](docs/benchmarks.md)
- [docs/cli/extract-commands.md](docs/cli/extract-commands.md)
- [docs/cli/interactive-shell.md](docs/cli/interactive-shell.md)
- [docs/cli/overview.md](docs/cli/overview.md)
- [docs/fetching/static.md](docs/fetching/static.md)
- [docs/fetching/stealthy.md](docs/fetching/stealthy.md)
- [docs/overview.md](docs/overview.md)
- [scrapling/core/mixins.py](scrapling/core/mixins.py)
- [tests/fetchers/test_pages.py](tests/fetchers/test_pages.py)
- [tests/parser/test_general.py](tests/parser/test_general.py)
- [tests/parser/test_parser_advanced.py](tests/parser/test_parser_advanced.py)
- [tests/parser/test_selector_generation.py](tests/parser/test_selector_generation.py)

</details>



This document covers browser tab pooling, browser request blocking, concurrency limits, and the published parser benchmarks. It distinguishes documented fetcher options from what the available pool tests establish about page state and lifecycle. [docs/fetching/stealthy.md:99-107]()

Sources: [docs/fetching/stealthy.md:99-107]()

## Overview

Scrapling exposes `disable_resources` on its browser fetcher to drop selected request types, and its `PagePool` tests specify how pages are tracked, reserved, removed, and cleared. The supplied documentation also publishes parsing benchmarks averaged over 100 timed runs. [docs/fetching/stealthy.md:103-107](), [tests/fetchers/test_pages.py:57-131](), [docs/benchmarks.md:6-33]()

The available excerpts do not establish the pool’s integration with session code, how requests to blocked domains are intercepted, or a network-fetching benchmark. Those details are therefore not inferred here. [tests/fetchers/test_pages.py:57-131](), [docs/fetching/stealthy.md:103-107](), [docs/benchmarks.md:6-33]()

Sources: [docs/fetching/stealthy.md:103-107](), [tests/fetchers/test_pages.py:57-131](), [docs/benchmarks.md:6-33]()

## Browser Tab Pooling

### PagePool Architecture

`PagePool` is imported from `scrapling.engines._browsers._page` in the tests. The tests construct it with `max_pages`, add mock pages, and inspect its page and busy counts. `PageInfo` represents a page together with its state and URL; the tests exercise `ready`, `busy`, and `error` states. [tests/fetchers/test_pages.py:1-3](), [tests/fetchers/test_pages.py:6-32](), [tests/fetchers/test_pages.py:57-79]()

**Diagram: PagePool and PageInfo responsibilities**

```mermaid
graph LR
    Session["Browser session"]
    Pool["PagePool"]
    Info["PageInfo"]
    Page["Page"]
    Limit["max_pages"]
    State["state: ready / busy / error"]
    URL["url"]

    Session -->|"uses pool (integration not shown)"| Pool
    Pool -->|"tracks"| Info
    Info -->|"wraps"| Page
    Pool -->|"limits additions by"| Limit
    Info -->|"records"| State
    Info -->|"records"| URL
```

Sources: [tests/fetchers/test_pages.py:1-3](), [tests/fetchers/test_pages.py:6-32](), [tests/fetchers/test_pages.py:57-90]()

### PagePool Implementation Details

The tests define the observable pool behavior:

- A newly added page is represented by a `PageInfo` in the `busy` state, and increments both `pages_count` and `busy_count`. [tests/fetchers/test_pages.py:68-79]()
- Adding a page beyond the configured `max_pages` raises `RuntimeError`. [tests/fetchers/test_pages.py:81-90]()
- `get_ready_page()` skips busy and error pages. When it returns a ready page, it reserves that page by changing its state to `busy`. [tests/fetchers/test_pages.py:101-112]()
- `remove_page()` reduces the pool’s page count; removing an already-removed entry is harmless. [tests/fetchers/test_pages.py:92-99](), [tests/fetchers/test_pages.py:114-119]()
- `clear()` returns the tracked pages and empties the pool, after which the pool accepts new pages. [tests/fetchers/test_pages.py:121-131]()
- `PageInfo.mark_busy()`, `mark_error()`, and `mark_ready()` update state; marking a page ready also clears its URL. [tests/fetchers/test_pages.py:18-32]()

The supplied tests do not show the production implementation or establish which fetcher/session methods acquire, release, or clean up pages. [tests/fetchers/test_pages.py:1-3](), [tests/fetchers/test_pages.py:57-131]()

Sources: [tests/fetchers/test_pages.py:1-3](), [tests/fetchers/test_pages.py:18-32](), [tests/fetchers/test_pages.py:57-131]()

### Concurrency and Pool Limits

`max_pages` is the pool’s capacity: the tests verify that a pool constructed with a limit of one rejects a second page while the first remains present. A ready page is reserved as busy when obtained, so subsequent `get_ready_page()` calls do not return that same page until it is marked ready again. [tests/fetchers/test_pages.py:81-90](), [tests/fetchers/test_pages.py:101-112]()

These tests specify pool capacity and reservation behavior, but do not demonstrate async waiting, task scheduling, or a session-level concurrency guarantee. [tests/fetchers/test_pages.py:57-112]()

**Diagram: PagePool capacity and reservation flow**

```mermaid
stateDiagram-v2
    [*] --> Busy: "add_page (new page)"
    Busy --> Ready: "mark_ready"
    Ready --> Busy: "get_ready_page (reserve)"
    Busy --> Error: "mark_error"
    Ready --> [*]: "remove_page or clear"
    Busy --> [*]: "remove_page or clear"
    Error --> [*]: "remove_page or clear"
```

Sources: [tests/fetchers/test_pages.py:18-32](), [tests/fetchers/test_pages.py:68-90](), [tests/fetchers/test_pages.py:101-131]()

## Resource and Domain Blocking

### Browser Resource Blocking

The `StealthyFetcher` argument reference describes `disable_resources` as dropping requests for `font`, `image`, `media`, `beacon`, `object`, `imageset`, `texttrack`, `websocket`, `csp_report`, and `stylesheet` resource types. It identifies this option as a way to avoid loading those resources. [docs/fetching/stealthy.md:103-107]()

**Diagram: `disable_resources` scope**

```mermaid
flowchart LR
    Fetch["StealthyFetcher request"]
    Option["disable_resources"]
    Drop["Drop selected requests"]
    Types["font / image / media / beacon / object / imageset / texttrack / websocket / csp_report / stylesheet"]

    Fetch -->|"configured with"| Option
    Option -->|"filters"| Types
    Types -->|"are dropped"| Drop
```

Sources: [docs/fetching/stealthy.md:103-107]()

The supplied excerpts do not document the request-interception function or provide enough evidence to describe domain blocking, ad-domain lists, or how `disable_resources` is implemented internally. [docs/fetching/stealthy.md:103-107]()

Sources: [docs/fetching/stealthy.md:103-107]()

### Performance Features

| Feature | Documented behavior | Evidence |
| :--- | :--- | :--- |
| `disable_resources` | Drops requests for the resource types listed above. | [docs/fetching/stealthy.md:103-107]() |
| `PagePool` | Tracks pages up to `max_pages`; supports ready-page reservation, removal, and clearing. | [tests/fetchers/test_pages.py:57-131]() |
| `blocked_domains` / ad blocking | Not established by the supplied file excerpts. | — |

Sources: [docs/fetching/stealthy.md:103-107](), [tests/fetchers/test_pages.py:57-131]()

## Session Management and Persistence

The provided browser-fetching documentation excerpt describes `StealthyFetcher` as a browser fetcher, but the available lines do not specify how browser sessions persist contexts, reuse tabs, or interact with `PagePool`. The pool tests alone demonstrate pool behavior, not session integration or persistence. [docs/fetching/stealthy.md:6-10](), [tests/fetchers/test_pages.py:57-131]()

Sources: [docs/fetching/stealthy.md:6-10](), [tests/fetchers/test_pages.py:57-131]()

## Performance Benchmarks

The published benchmarks cover parser operations rather than browser tab pooling or network-fetch throughput. They report averages of 100 timed runs and point to `benchmarks.py` for methodology. [docs/benchmarks.md:6-8](), [docs/benchmarks.md:24-33]()

### Text Extraction Speed Test (5000 nested elements)

| Rank | Library | Time (ms) | Relative to Scrapling |
| :---: | :--- | :---: | :---: |
| 1 | Scrapling | 1.99 | 1.0x |
| 2 | Parsel/Scrapy | 2.06 | 1.035x |
| 3 | Raw Lxml | 2.56 | 1.286x |
| 4 | PyQuery | 23.98 | ~12x |
| 5 | Selectolax | 197.02 | ~99x |
| 6 | MechanicalSoup | 1545.15 | ~776.5x |
| 7 | BS4 with Lxml | 1562.1 | ~785.0x |
| 8 | BS4 with html5lib | 3412.73 | ~1714.9x |

Sources: [docs/benchmarks.md:10-21]()

### Element Similarity and Text Search

| Library | Time (ms) | Relative to Scrapling |
| :--- | :---: | :---: |
| Scrapling | 2.3 | 1.0x |
| AutoScraper | 12.58 | 5.47x |

The benchmark page describes this comparison as element similarity and text-search performance and reports the shared methodology of averaging 100 timed runs. [docs/benchmarks.md:24-33]()

Sources: [docs/benchmarks.md:24-33]()

## Summary of Performance Parameters

| Parameter or entity | Evidence-based effect |
| :--- | :--- |
| `max_pages` | Sets the `PagePool` capacity; adding beyond the limit raises `RuntimeError`. [tests/fetchers/test_pages.py:60-90]() |
| `PagePool.get_ready_page()` | Returns a ready page and reserves it by marking it busy; busy and error pages are skipped. [tests/fetchers/test_pages.py:101-112]() |
| `disable_resources` | Drops the documented browser resource types. [docs/fetching/stealthy.md:103-107]() |
| Parser benchmark figures | Reported for text extraction and element similarity/text search; averages are based on 100 timed runs. [docs/benchmarks.md:6-33]() |

Sources: [tests/fetchers/test_pages.py:60-112](), [docs/fetching/stealthy.md:103-107](), [docs/benchmarks.md:6-33]()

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
- [scrapling/fetchers/__init__.py](scrapling/fetchers/__init__.py)
- [scrapling/fetchers/stealth_chrome.py](scrapling/fetchers/stealth_chrome.py)
- [tests/ai/test_browser_buttons.py](tests/ai/test_browser_buttons.py)
- [tests/ai/test_browser_observe.py](tests/ai/test_browser_observe.py)

</details>



This page documents the browser-fetch configuration for page loading and waits. It covers `load_dom`, `network_idle`, `wait_selector` and its state, `page_action`, the final `wait` delay, and the timeout used for browser operations. [scrapling/engines/_browsers/_validators.py:59-80]()

## Purpose and Scope

The browser configuration exposes several independent controls for deciding what to wait for during a fetch. These controls are defined in `PlaywrightConfig`, inherited by `StealthConfig`, and included in the browser session and fetch parameter types. The excerpts available here establish their configuration and some session setup behavior, but do not show the complete fetch implementation or the exact order in which all waits run. [scrapling/engines/_browsers/_validators.py:59-80](), [scrapling/engines/_browsers/_validators.py:139-150](), [scrapling/engines/_browsers/_types.py:63-77](), [scrapling/engines/_browsers/_types.py:104-119]()

Sources: [scrapling/engines/_browsers/_validators.py:59-80](), [scrapling/engines/_browsers/_validators.py:139-150](), [scrapling/engines/_browsers/_types.py:63-77](), [scrapling/engines/_browsers/_types.py:104-119]()

---

## Wait Strategy Types

The browser configuration provides five wait-related parameters. Their defaults are defined by `PlaywrightConfig`; `StealthConfig` inherits that configuration. The public `StealthyFetcher.fetch` method accepts session options and delegates fetching to a `StealthySession`. [scrapling/engines/_browsers/_validators.py:59-80](), [scrapling/engines/_browsers/_validators.py:139-147](), [scrapling/fetchers/stealth_chrome.py:7-14](), [scrapling/fetchers/stealth_chrome.py:54-63]()

| Parameter | Default | Configuration role |
|---|---:|---|
| `load_dom` | `True` | Controls the DOM-loading wait option. |
| `network_idle` | `False` | Controls the network-idle wait option. |
| `wait_selector` | `None` | Optional selector to wait for. |
| `wait_selector_state` | `"attached"` | State used with `wait_selector`. |
| `page_action` | `None` | Optional callable for browser-page automation. |
| `wait` | `0` | Additional wait duration, in seconds according to its `Seconds` annotation. |

The configuration declarations are in `PlaywrightConfig`; the fetch-parameter dataclass carries these values as fields, and the browser `TypedDict` types expose them as session and fetch options. [scrapling/engines/_browsers/_validators.py:53-80](), [scrapling/engines/_validators.py:166-184](), [scrapling/engines/_browsers/_types.py:63-77](), [scrapling/engines/_browsers/_types.py:104-119]()

Sources: [scrapling/engines/_browsers/_validators.py:53-80](), [scrapling/engines/_browsers/_validators.py:166-184](), [scrapling/engines/_browsers/_types.py:63-77](), [scrapling/engines/_browsers/_types.py:104-119](), [scrapling/fetchers/stealth_chrome.py:7-14]()

### Configuration-to-Code Map

This diagram maps the user-facing wait names to the configuration and fetch entities shown in the supplied code. It deliberately does not prescribe a runtime order: the available excerpts do not include the complete fetch methods that apply these options. [scrapling/engines/_browsers/_validators.py:59-80](), [scrapling/engines/_validators.py:166-184](), [scrapling/engines/_browsers/_types.py:104-119](), [scrapling/fetchers/stealth_chrome.py:13-14]()

**Wait option names and their code entities**

```mermaid
flowchart LR
    UserOptions["Browser wait options"] --> FetchParams["PlaywrightFetchParams"]
    UserOptions --> StealthParams["StealthFetchParams"]
    FetchParams --> Validate["validate_fetch"]
    StealthParams --> Validate
    Validate --> FetchFields["_fetch_params"]
    FetchFields --> Config["PlaywrightConfig"]
    Config --> StealthConfig["StealthConfig"]
    Fetcher["StealthyFetcher.fetch"] --> Session["StealthySession"]
```

Sources: [scrapling/engines/_browsers/_types.py:104-119](), [scrapling/engines/_browsers/_types.py:137-138](), [scrapling/engines/_browsers/_validators.py:59-80](), [scrapling/engines/_browsers/_validators.py:166-191](), [scrapling/fetchers/stealth_chrome.py:13-14](), [scrapling/fetchers/stealth_chrome.py:54-63]()

### `load_dom`

`PlaywrightConfig.load_dom` defaults to `True`. The `StealthySession` documentation describes it as waiting for JavaScript on the page to load and execute. `load_dom` is also present in `PlaywrightFetchParams` and `_fetch_params`, so it is represented in both the fetch-parameter type and the validated parameter data structure. [scrapling/engines/_browsers/_validators.py:59-70](), [scrapling/engines/_browsers/_validators.py:166-184](), [scrapling/engines/_browsers/_types.py:104-119](), [scrapling/engines/_stealth.py:50-68]()

The available excerpts do not show the code that implements the `load_dom` wait or specify the exact browser lifecycle event it uses. [scrapling/engines/_browsers/_validators.py:59-70](), [scrapling/engines/_browsers/_validators.py:166-184]()

Sources: [scrapling/engines/_browsers/_validators.py:59-70](), [scrapling/engines/_browsers/_validators.py:166-184](), [scrapling/engines/_browsers/_types.py:104-119](), [scrapling/engines/_browsers/_stealth.py:50-68]()

### `network_idle`

`PlaywrightConfig.network_idle` defaults to `False`. The `StealthySession` documentation describes this option as waiting until there are no network connections for at least 500 ms. The shared browser wait helper `_wait_for_networkidle` is defined on `SyncSession`, but its implementation is beyond the provided excerpt; the excerpt shows only its signature. [scrapling/engines/_browsers/_validators.py:59-70](), [scrapling/engines/_browsers/_base.py:48-65](), [scrapling/engines/_browsers/_base.py:179-180](), [scrapling/engines/_browsers/_stealth.py:50-52]()

**Network-idle configuration and helper**

```mermaid
flowchart LR
    Config["PlaywrightConfig.network_idle"] --> FetchOptions["PlaywrightFetchParams.network_idle"]
    FetchOptions --> Validated["_fetch_params.network_idle"]
    Validated --> Session["SyncSession"]
    Session --> Helper["SyncSession._wait_for_networkidle"]
```

Sources: [scrapling/engines/_browsers/_validators.py:59-70](), [scrapling/engines/_browsers/_validators.py:166-184](), [scrapling/engines/_browsers/_types.py:104-119](), [scrapling/engines/_browsers/_base.py:48-65](), [scrapling/engines/_browsers/_base.py:179-180]()

### `wait_selector` and selector states

`wait_selector` is an optional string and defaults to `None`. `wait_selector_state` defaults to `"attached"` and uses the `SelectorWaitStates` type alias. Both are included in the browser fetch parameter types and `_fetch_params`. The provided excerpts do not include the definition of `SelectorWaitStates` or the code that invokes a locator wait, so they do not establish the complete set of accepted states or the runtime wait behavior. [scrapling/engines/_browsers/_validators.py:59-70](), [scrapling/engines/_browsers/_validators.py:166-184](), [scrapling/engines/_browsers/_types.py:104-119]()

| Field | Type/default | Role |
|---|---|---|
| `wait_selector` | `Optional[str]`, default `None` | Optional selector string supplied to the fetch configuration. |
| `wait_selector_state` | `SelectorWaitStates`, default `"attached"` | State associated with the configured selector. |

The `StealthySession` documentation describes `wait_selector` as waiting for a CSS selector to reach a specific state and identifies `"attached"` as the default state. [scrapling/engines/_browsers/_stealth.py:54-61]()

Sources: [scrapling/engines/_browsers/_validators.py:59-70](), [scrapling/engines/_browsers/_validators.py:166-184](), [scrapling/engines/_browsers/_types.py:104-119](), [scrapling/engines/_browsers/_stealth.py:54-61]()

### `page_action` and `wait`

`page_action` is an optional callable in `PlaywrightConfig` and the browser fetch parameter types. Configuration validation checks that a provided `page_action` is callable. The `StealthySession` documentation describes it as an automation function that receives the page and runs after navigation. [scrapling/engines/_browsers/_validators.py:72-75](), [scrapling/engines/_browsers/_validators.py:97-102](), [scrapling/engines/_browsers/_types.py:104-119](), [scrapling/engines/_browsers/_stealth.py:54-55]()

`wait` defaults to `0` and is annotated as a non-negative number of seconds by `Seconds`. The fetcher documentation describes `wait` as a delay in milliseconds after other work finishes and before the page is closed and the response is returned. The provided excerpts do not show the sleep call or reconcile that documentation with the `Seconds` annotation; callers should check the public API documentation for the unit expected by their version. [scrapling/engines/_browsers/_validators.py:53-73](), [scrapling/engines/_browsers/_stealth.py:50-55](), [scrapling/fetchers/stealth_chrome.py:27-31]()

Sources: [scrapling/engines/_browsers/_validators.py:53-73](), [scrapling/engines/_browsers/_validators.py:97-102](), [scrapling/engines/_browsers/_types.py:104-119](), [scrapling/engines/_browsers/_stealth.py:50-55](), [scrapling/fetchers/stealth_chrome.py:27-31]()

---

## Wait Configuration Data Flow

The browser fetcher’s public method prepares parser configuration, creates a `StealthySession`, and delegates the URL to `engine.fetch`. The validation module defines `validate_fetch` and `_fetch_params`, but the supplied excerpts do not show the complete validation or session-fetch path. Accordingly, the diagram shows the evidenced handoff and parameter representation, not a guaranteed sequence of page waits. [scrapling/fetchers/stealth_chrome.py:54-63](), [scrapling/engines/_browsers/_validators.py:166-191]()

**Public fetch handoff and wait configuration entities**

```mermaid
flowchart LR
    Caller["StealthyFetcher.fetch"] --> Options["StealthSession options"]
    Options --> Session["StealthySession"]
    Session --> EngineFetch["engine.fetch"]
    WaitFields["load_dom network_idle wait_selector wait_selector_state page_action wait"] --> Params["_fetch_params"]
    Params --> Validate["validate_fetch"]
    Validate --> Session
```

Sources: [scrapling/fetchers/stealth_chrome.py:54-63](), [scrapling/engines/_browsers/_types.py:63-77](), [scrapling/engines/_browsers/_types.py:104-119](), [scrapling/engines/_browsers/_validators.py:166-191]()

---

## Timeout Configuration

`PlaywrightConfig.timeout` defaults to `30000` and uses the non-negative `Seconds` annotation. `_get_page` applies its `timeout` argument as both the page’s default navigation timeout and default timeout. The available excerpts do not show the full fetch call site that passes a particular configured timeout to `_get_page`. [scrapling/engines/_browsers/_validators.py:53-80](), [scrapling/engines/_browsers/_base.py:134-152]()

`StealthConfig.__post_init__` raises the timeout to `60000` when `solve_cloudflare` is enabled and the configured timeout is below `60000`. [scrapling/engines/_browsers/_validators.py:139-150]()

Sources: [scrapling/engines/_browsers/_validators.py:53-80](), [scrapling/engines/_browsers/_validators.py:139-150](), [scrapling/engines/_browsers/_base.py:134-152]()

---

## Related Session Setup

`SyncSession` initializes a `NetworkRecorder` and a `PagePool`. When `_get_page` needs a page, it first checks for a ready pooled page unless a context was explicitly supplied; if none is available, it creates a page from the relevant browser context and adds it to the pool. It then applies the supplied timeout as the page’s default navigation and operation timeout. These are page acquisition and setup steps; the shown code does not establish the ordering of the wait strategies relative to navigation or response extraction. [scrapling/engines/_browsers/_base.py:48-65](), [scrapling/engines/_browsers/_base.py:134-156]()

The network recorder is attached to the browser context by `_initialize_context`. Its initialization is separate from the wait-option declarations; the provided excerpts do not show that request recording changes when a wait completes. [scrapling/engines/_browsers/_base.py:123-132](), [scrapling/engines/_browsers/_validators.py:91-94]()

Sources: [scrapling/engines/_browsers/_base.py:48-65](), [scrapling/engines/_browsers/_base.py:123-156](), [scrapling/engines/_browsers/_validators.py:91-94]()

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
- [scrapling/fetchers/__init__.py](scrapling/fetchers/__init__.py)
- [scrapling/fetchers/stealth_chrome.py](scrapling/fetchers/stealth_chrome.py)
- [tests/fetchers/test_constants.py](tests/fetchers/test_constants.py)

</details>



This page documents how `PlaywrightConfig` and `StealthConfig` define and validate browser settings, and how browser launch arguments and context initialization are represented in the codebase. It covers configuration defaults, validation constraints, stealth-specific settings, and the browser argument and resource constants. [scrapling/engines/_browsers/_validators.py:59-150](), [scrapling/engines/constants.py:1-98]()

Sources: [scrapling/engines/_browsers/_validators.py:59-150](), [scrapling/engines/constants.py:1-98]()

## Configuration Architecture

`PlaywrightConfig` is a `msgspec.Struct` for browser configuration, and `StealthConfig` inherits from it with additional stealth settings. `StealthySession` validates its keyword arguments before initializing its shared browser-session machinery. [scrapling/engines/_browsers/_validators.py:7-8](), [scrapling/engines/_browsers/_validators.py:59-60](), [scrapling/engines/_browsers/_validators.py:139-147](), [scrapling/engines/_browsers/_stealth.py:40-81]()

**Diagram: Configuration input mapped to code entities**

```mermaid
graph TB
    subgraph "Natural Language Space"
        BrowserSettings["Browser settings"]
        StealthSettings["Stealth settings"]
        ContextSetup["Browser context setup"]
    end

    subgraph "Code Entity Space"
        PlaywrightConfig["PlaywrightConfig"]
        StealthConfig["StealthConfig"]
        StealthySession["StealthySession"]
        SyncSession["SyncSession"]
        initialize_context["_initialize_context"]
    end

    BrowserSettings --> PlaywrightConfig
    StealthSettings --> StealthConfig
    StealthConfig --> StealthySession
    StealthySession --> SyncSession
    SyncSession --> initialize_context
    ContextSetup --> initialize_context
```

Sources: [scrapling/engines/_browsers/_validators.py:59-150](), [scrapling/engines/_browsers/_stealth.py:24-81](), [scrapling/engines/_browsers/_base.py:48-64](), [scrapling/engines/_browsers/_base.py:123-132]()

A session’s configuration is stored on the session as `_config`; when `StealthySession.start()` creates its context, it passes that configuration to `_initialize_context()`. The initializer installs the configured `init_script`, adds configured cookies, and attaches the session’s network recorder. [scrapling/engines/_browsers/_stealth.py:83-95](), [scrapling/engines/_browsers/_base.py:123-132]()

**Diagram: Configuration data flow into context initialization**

```mermaid
graph LR
    UserInput["Session keyword arguments"] --> Validation["StealthySession.__validate__"]
    Validation --> Config["_config: StealthConfig"]
    Config --> Start["StealthySession.start"]
    Start --> Context["StealthySession._create_context"]
    Context --> Initialize["_initialize_context"]
    Initialize --> Script["config.init_script"]
    Initialize --> Cookies["config.cookies"]
    Initialize --> Recorder["NetworkRecorder._attach"]
```

Sources: [scrapling/engines/_browsers/_stealth.py:40-95](), [scrapling/engines/_browsers/_base.py:19-23](), [scrapling/engines/_browsers/_base.py:123-132]()

## PlaywrightConfig Class

`PlaywrightConfig` is a keyword-only `msgspec.Struct`. Its annotated fields provide type and range constraints, while `__post_init__()` performs additional checks and normalizes selected values. The browser-session `TypedDict` in `_types.py` describes the browser options accepted by session interfaces; the configuration struct supplies defaults and runtime validation. [scrapling/engines/_validators.py:59-97](), [scrapling/engines/_validators.py:97-137](), [scrapling/engines/_types.py:63-102]()

Sources: [scrapling/engines/_browsers/_validators.py:59-137](), [scrapling/engines/_browsers/_types.py:63-102]()

### Configuration Fields by Category

The table lists `PlaywrightConfig`’s declared fields and defaults. “No explicit constraint” means no additional range or format constraint is declared for that field in the shown struct; other validation, such as type checking, still applies. [scrapling/engines/_browsers/_validators.py:59-96]()

| Category | Fields and defaults | Validation or behavior |
|---|---|---|
| Browser launch | `headless=True`, `real_chrome=False`, `user_data_dir=""`, `extra_flags=None`, `executable_path=None` | `executable_path`, if set, is checked as an absolute path to an existing file. `extra_flags=None` is normalized to `[]`. [scrapling/engines/_browsers/_validators.py:63-64](), [scrapling/engines/_browsers/_validators.py:81-87](), [scrapling/engines/_browsers/_validators.py:113-114](), [scrapling/engines/_browsers/_validators.py:125-128]() |
| Capacity and retries | `max_pages=1`, `retries=3`, `retry_delay=1` | `max_pages` must be from 1 to 50; `retries` from 1 to 10; `retry_delay` must be non-negative. [scrapling/engines/_browsers/_validators.py:54-56](), [scrapling/engines/_browsers/_validators.py:62](), [scrapling/engines/_browsers/_validators.py:90-91]() |
| Timeouts and page loading | `timeout=30000`, `wait=0`, `load_dom=True`, `network_idle=False`, `wait_selector=None`, `wait_selector_state="attached"`, `pierce_shadow=False` | `timeout` and `wait` use the non-negative `Seconds` annotation. [scrapling/engines/_browsers/_validators.py:56](), [scrapling/engines/_browsers/_validators.py:64-69](), [scrapling/engines/_browsers/_validators.py:72](), [scrapling/engines/_browsers/_validators.py:79]() |
| Proxy and request configuration | `proxy=None`, `proxy_rotator=None`, `extra_headers=None`, `google_search=True`, `disable_resources=False`, `blocked_domains=None`, `block_ads=False`, `dns_over_https=False` | A static `proxy` and `proxy_rotator` cannot be set together. A static proxy is converted with `construct_proxy_dict()`. `block_ads=True` adds `AD_DOMAINS` to `blocked_domains`, creating the set when necessary. [scrapling/engines/_browsers/_validators.py:65-66](), [scrapling/engines/_browsers/_validators.py:71](), [scrapling/engines/_browsers/_validators.py:76-78](), [scrapling/engines/_browsers/_validators.py:95](), [scrapling/engines/_browsers/_validators.py:103-109](), [scrapling/engines/_browsers/_validators.py:130-136]() |
| Context and identity | `cookies=[]`, `useragent=None`, `locale=None`, `timezone_id=""`, `init_script=None` | Empty or `None` cookies are normalized to `[]`. A supplied `init_script` must be an absolute path to an existing file. [scrapling/engines/_browsers/_validators.py:70-73](), [scrapling/engines/_browsers/_validators.py:80](), [scrapling/engines/_browsers/_validators.py:111-112](), [scrapling/engines/_browsers/_validators.py:120-123]() |
| Callbacks and parser options | `page_action=None`, `page_setup=None`, `selector_config={}`, `additional_args={}` | Each callback must be callable if provided. Empty or `None` values for `selector_config` and `additional_args` are normalized to `{}`. [scrapling/engines/_browsers/_validators.py:74-75](), [scrapling/engines/_browsers/_validators.py:82-83](), [scrapling/engines/_browsers/_validators.py:99-102](), [scrapling/engines/_browsers/_validators.py:115-118]() |
| Request recording | `record_requests=False`, `max_recorded_requests=1000` | `max_recorded_requests` must be at least 1. [scrapling/engines/_browsers/_validators.py:92-93]() |

Sources: [scrapling/engines/_browsers/_validators.py:54-136]()

### Custom Validation Rules

`__post_init__()` performs checks after `msgspec` validation. It rejects non-callable `page_action` and `page_setup`, rejects simultaneous `proxy` and `proxy_rotator`, normalizes the proxy, and fills empty values for cookies, flags, and dictionary options. [scrapling/engines/_browsers/_validators.py:97-118]()

The cached `_is_invalid_file_path()` helper checks that a path exists, is a file, and is absolute. `init_script` and `executable_path` are each checked with this helper when provided. [scrapling/engines/_browsers/_validators.py:28-38](), [scrapling/engines/_browsers/_validators.py:120-128]()

When `block_ads` is enabled, `__post_init__()` imports `AD_DOMAINS` and either unions it with the supplied `blocked_domains` or uses it as the complete blocked-domain set. [scrapling/engines/_browsers/_validators.py:130-136]()

**Diagram: `PlaywrightConfig.__post_init__()` validation and normalization**

```mermaid
flowchart TD
    Start["PlaywrightConfig.__post_init__"] --> Callbacks["Check page_action and page_setup callability"]
    Callbacks --> ProxyPair["Reject proxy and proxy_rotator together"]
    ProxyPair --> Proxy["Normalize proxy with construct_proxy_dict"]
    Proxy --> Defaults["Normalize cookies, extra_flags, selector_config, additional_args"]
    Defaults --> Paths["Validate init_script and executable_path"]
    Paths --> Ads{"block_ads enabled"}
    Ads -->|"Yes"| Merge["Merge AD_DOMAINS into blocked_domains"]
    Ads -->|"No"| Done["Configuration ready"]
    Merge --> Done
```

Sources: [scrapling/engines/_browsers/_validators.py:97-136]()

### Type Annotations and Constraints

The struct uses `Annotated` aliases with `msgspec.Meta` constraints: `PagesCount` is an integer from 1 through 50, `RetriesCount` is an integer from 1 through 10, and `Seconds` is a non-negative float. These aliases are used by `max_pages`, `retries`, and time-valued fields such as `timeout`, `wait`, and `retry_delay`. [scrapling/engines/_browsers/_validators.py:53-56](), [scrapling/engines/_browsers/_validators.py:62](), [scrapling/engines/_browsers/_validators.py:72](), [scrapling/engines/_browsers/_validators.py:79](), [scrapling/engines/_browsers/_validators.py:90-91]()

Sources: [scrapling/engines/_browsers/_validators.py:53-56](), [scrapling/engines/_browsers/_validators.py:62-91]()

## StealthConfig Class

`StealthConfig` inherits all `PlaywrightConfig` fields and validation, then adds four stealth-related options: `allow_webgl`, `hide_canvas`, `block_webrtc`, and `solve_cloudflare`. Its `__post_init__()` calls the parent implementation before applying the Cloudflare timeout adjustment. [scrapling/engines/_browsers/_validators.py:139-150]()

Sources: [scrapling/engines/_browsers/_validators.py:139-150]()

### Additional Stealth Fields

| Field | Type | Default | Description |
|---|---|---:|---|
| `allow_webgl` | `bool` | `True` | Controls whether WebGL is allowed. [scrapling/engines/_browsers/_validators.py:140]() |
| `hide_canvas` | `bool` | `False` | Enables canvas-hiding configuration. [scrapling/engines/_browsers/_validators.py:141]() |
| `block_webrtc` | `bool` | `False` | Enables WebRTC-blocking configuration. [scrapling/engines/_browsers/_validators.py:142]() |
| `solve_cloudflare` | `bool` | `False` | Enables Cloudflare-solving configuration. [scrapling/engines/_browsers/_validators.py:143]() |

Sources: [scrapling/engines/_browsers/_validators.py:139-143]()

### Stealth-Specific Validation

After parent validation, `StealthConfig.__post_init__()` raises `timeout` to `60_000` when `solve_cloudflare` is true and the configured timeout is below `60_000`. It does not lower a timeout that is already at or above that threshold. [scrapling/engines/_browsers/_validators.py:145-150]()

Sources: [scrapling/engines/_browsers/_validators.py:145-150]()

## Validation System

`PlaywrightConfig` and `StealthConfig` are `msgspec.Struct` classes, with constraints expressed through annotated types and additional checks in `__post_init__()`. The browser-session constructor path shown for `StealthySession` calls `self.__validate__(**kwargs)` before initializing its base session with request-recording options from `_config`. [scrapling/engines/_browsers/_validators.py:7-8](), [scrapling/engines/_browsers/_validators.py:59-60](), [scrapling/engines/_browsers/_validators.py:97-150](), [scrapling/engines/_browsers/_stealth.py:40-81]()

**Diagram: Session arguments mapped to validated configuration**

```mermaid
graph LR
    Input["StealthSession keyword arguments"] --> Constructor["StealthySession.__init__"]
    Constructor --> Validate["self.__validate__"]
    Validate --> Config["self._config"]
    Config --> Recording["record_requests and max_recorded_requests"]
    Recording --> BaseInit["SyncSession.__init__"]
```

Sources: [scrapling/engines/_browsers/_stealth.py:40-81](), [scrapling/engines/_browsers/_base.py:48-57]()

The provided validator excerpt also defines `validate_fetch()` and `_fetch_params`, but does not include the function’s full implementation. This page therefore does not infer how per-fetch overrides are merged or applied. [scrapling/engines/_browsers/_validators.py:166-192]()

Sources: [scrapling/engines/_browsers/_validators.py:166-192]()

## Browser Initialization Modes

`StealthySession.start()` starts synchronous Playwright, marks the session alive, and calls `_create_context()`. If a context is created, it passes that context and `_config` to `_initialize_context()`. The shown `_create_context()` implementation launches a browser when a proxy rotator is configured; otherwise it launches a persistent context using the browser options, context options, and user-data directory. [scrapling/engines/_browsers/_stealth.py:83-105]()

Sources: [scrapling/engines/_browsers/_stealth.py:83-105]()

**Diagram: `StealthySession.start()` and context setup**

```mermaid
flowchart TD
    Start["StealthySession.start"] --> Playwright["sync_playwright().start"]
    Playwright --> Create["_create_context"]
    Create --> Rotator{"proxy_rotator configured"}
    Rotator -->|"Yes"| Browser["chromium.launch"]
    Rotator -->|"No"| Persistent["chromium.launch_persistent_context"]
    Browser --> ContextCheck{"context exists"}
    Persistent --> ContextCheck
    ContextCheck -->|"Yes"| Initialize["_initialize_context"]
    ContextCheck -->|"No"| Done["Start complete"]
    Initialize --> Done
```

Sources: [scrapling/engines/_browsers/_stealth.py:83-105](), [scrapling/engines/_browsers/_base.py:123-132]()

### Page Pooling and Context Management

`SyncSession` creates a `PagePool` using `max_pages`. Its `_get_page()` reuses a ready page when no explicit context is supplied; otherwise it creates a page from the supplied or session context and adds it to the pool. It then applies page timeouts and extra headers, clears existing routes, and installs an interception handler when resource disabling or domain blocking is requested. [scrapling/engines/_browsers/_base.py:48-64](), [scrapling/engines/_browsers/_base.py:134-156]()

| Entity or method | Role |
|---|---|
| `PagePool` | Tracks page entries and enforces its configured `max_pages` when adding pages. [scrapling/engines/_browsers/_page.py:46-76]() |
| `PageInfo` | Stores a page’s state and URL; supports marking it busy, ready, or in error. [scrapling/engines/_browsers/_page.py:13-34]() |
| `get_ready_page()` | Returns the first ready page and marks it busy, or returns `None`. [scrapling/engines/_browsers/_page.py:78-85]() |
| `SyncSession._get_page()` | Reuses a ready page or creates and configures a new one. [scrapling/engines/_browsers/_base.py:134-156]() |
| `SyncSession.close_pages()` | Clears the pool and closes the returned pages. [scrapling/engines/_browsers/_base.py:86-90]() |

Sources: [scrapling/engines/_browsers/_base.py:48-64](), [scrapling/engines/_browsers/_base.py:86-90](), [scrapling/engines/_browsers/_base.py:134-156](), [scrapling/engines/_browsers/_page.py:13-34](), [scrapling/engines/_browsers/_page.py:46-97]()

## Browser Flags and Constants

`engines/constants.py` defines four browser-related constants. The shown files establish the constant values and their intended groupings, but do not show where or how launch options consume `DEFAULT_ARGS`, `HARMFUL_ARGS`, or `STEALTH_ARGS`; no merge or filtering order is specified here. [scrapling/engines/constants.py:1-98]()

| Constant | Contents and stated purpose |
|---|---|
| `EXTRA_RESOURCES` | Resource types identified for disabling to improve speed: fonts, images, media, beacons, objects, image sets, text tracks, WebSockets, CSP reports, and stylesheets. [scrapling/engines/constants.py:1-13]() |
| `HARMFUL_ARGS` | Flags called out as potentially harmful or undesirable, including `--enable-automation` and `--disable-popup-blocking`. [scrapling/engines/constants.py:15-22]() |
| `DEFAULT_ARGS` | Browser flags described as speed optimizations, including `--no-pings`, `--no-first-run`, and `--disable-infobars`. [scrapling/engines/constants.py:24-37]() |
| `STEALTH_ARGS` | A longer set of browser flags described as generally improving speed and reducing detectability; it includes `--disable-blink-features=AutomationControlled`. [scrapling/engines/constants.py:39-98]() |

The constant tests check representative entries: `EXTRA_RESOURCES` includes `image`, `font`, `stylesheet`, and `media`; `HARMFUL_ARGS` includes `--enable-automation` and `--disable-popup-blocking`; and the argument tests check `--no-pings` in `DEFAULT_ARGS` and `--disable-blink-features=AutomationControlled` in `STEALTH_ARGS`. [tests/fetchers/test_constants.py:7-23]()

Sources: [scrapling/engines/constants.py:1-98](), [tests/fetchers/test_constants.py:7-23]()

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
- [tests/spiders/test_cache_concurrent_writes.py](tests/spiders/test_cache_concurrent_writes.py)
- [tests/spiders/test_force_stop_checkpoint.py](tests/spiders/test_force_stop_checkpoint.py)
- [tests/spiders/test_throttle.py](tests/spiders/test_throttle.py)

</details>



## Purpose and Scope

The Spider Framework provides a Scrapy-inspired async crawling system for building concurrent, multi-page web scrapers. It orchestrates the entire crawl lifecycle: scheduling requests, managing sessions, handling responses, processing extracted data, and persisting crawl state. The framework integrates Scrapling's fetcher subsystem ([Fetchers Overview](#2.3)) and parser subsystem ([HTML Parsing and Selectors](#2.2)) into a unified crawling API with built-in scheduling, concurrency control, and checkpointing [docs/spiders/architecture.md:8-10]().

This page provides a high-level overview of the spider framework's architecture and core concepts. For implementation details:
- Getting started, basic usage, and exports: see [Getting Started with Spiders](#5.1)
- Request creation, fingerprinting, and scheduler queueing: see [Requests and Responses in Spiders](#5.2)
- Session configuration, proxy rotation, and blocked-request handling: see [Spider Sessions and Proxy Management](#5.3)
- Concurrency control, pause/resume, and lifecycle hooks: see [Advanced Spider Features](#5.4)
- Specialized spiders and link extractors: see [Spider Templates and Link Extraction](#5.5)
- Using Scrapling inside Scrapy projects: see [Scrapy Integration](#5.6)
- AutoThrottle, robots.txt compliance, and caching: see [Politeness: AutoThrottle, robots.txt, and Caching](#5.7)

Sources: [docs/spiders/architecture.md:8-14]()

## Core Architecture

The spider framework consists of several interconnected components managed by the `CrawlerEngine` class defined in `scrapling/spiders/engine.py` [scrapling/spiders/engine.py:29-30]().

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

The framework operates across three core layers:
1. **User Definition Layer**: The `Spider` class containing configuration attributes and the `parse()` generator [scrapling/spiders/spider.py:65-71]().
2. **Execution Engine**: `CrawlerEngine` orchestrates the crawl loop, enforcing concurrency limits, domain rate limiting, and delays [scrapling/spiders/engine.py:29-30]().
3. **Session & I/O Layer**: `SessionManager` routes requests to the correct fetcher based on the request's `sid` attribute [scrapling/spiders/engine.py:151-153]().

Sources: [scrapling/spiders/engine.py:29-95](), [scrapling/spiders/spider.py:65-153]()

## The Spider Class

A spider is an abstract base class (`Spider`) that defines crawling behavior [scrapling/spiders/spider.py:65-69](). Every concrete spider must define a `name` and an asynchronous `parse()` generator method [scrapling/spiders/spider.py:71, 172-175]().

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
- [tests/spiders/test_cache_concurrent_writes.py](tests/spiders/test_cache_concurrent_writes.py)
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



This page documents the `Request` and `Response` objects that form the foundation of spider crawling in Scrapling. It covers request creation patterns, request processing (fingerprinting, deduplication, domain filtering), callbacks, priority handling, and metadata passing.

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
        Resp["Response(url, status, headers, cookies, body, meta, request)<br/>Defined in: scrapling/engines/toolbelt/custom.py:10"]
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
Sources: [scrapling/spiders/request.py:33-52](), [scrapling/engines/toolbelt/custom.py:10-10](), [scrapling/spiders/scheduler.py:12-62](), [docs/spiders/requests-responses.md:9-37]()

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

- [agent-skill/Scrapling-Skill/references/spiders/proxy-blocking.md](agent-skill/Scrapling-Skill/references/spiders/proxy-blocking.md)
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
    subgraph "Spider Framework & Control"
        Spider["Spider"] --> ConfigMethod["configure_sessions(manager: SessionManager)"]
        ConfigMethod --> SessionManager["SessionManager"]
    end
    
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
Sources: [scrapling/spiders/session.py:12-149]()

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

Spiders configure their sessions by overriding the `configure_sessions()` method.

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
Sources: [scrapling/spiders/session.py:22-41]()

---

## Mixing Session Types

Spiders can seamlessly mix static HTTP fetchers (`FetcherSession`) and browser fetchers (`AsyncStealthySession`) in a single crawl.

### Request Routing via Session IDs

When yielding requests, specify the target session via the `sid` parameter or inherit it using `response.follow()`:

```python
async def parse(self, response: Response):
    # Route through default session ("http")
    yield response.follow("/listing-page")

    # Route through the stealth browser session
    yield response.follow("/protected-page", sid="stealth", callback=self.parse_protected)
```
Sources: [scrapling/spiders/session.py:103-136]()

---

## Proxy Rotation

Proxy rotation in Scrapling spiders is handled via `ProxyRotator`, which integrates with session configurations to cycle through proxies across requests.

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
Sources: [scrapling/spiders/session.py:103-136](), [agent-skill/Scrapling-Skill/references/spiders/proxy-blocking.md:10-28]()

### Per-Request Proxy Overrides

Individual requests can bypass the rotator by passing a specific proxy string via `proxy` in `Request` or `response.follow()`.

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
Sources: [agent-skill/Scrapling-Skill/references/spiders/proxy-blocking.md:114-132]()

---

## Blocked-Request Handling and Retries

Scrapling includes built-in detection and retry mechanisms for blocked or failed HTTP responses.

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
Sources: [agent-skill/Scrapling-Skill/references/spiders/proxy-blocking.md:133-143]()

### Custom Block Detection

Override `is_blocked()` in your `Spider` subclass to inspect body text or custom headers for bot detection signatures.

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
Sources: [agent-skill/Scrapling-Skill/references/spiders/proxy-blocking.md:149-169](), [tests/spiders/test_spider.py:151-164]()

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
- [tests/spiders/test_cache_concurrent_writes.py](tests/spiders/test_cache_concurrent_writes.py)
- [tests/spiders/test_force_stop_checkpoint.py](tests/spiders/test_force_stop_checkpoint.py)
- [tests/spiders/test_throttle.py](tests/spiders/test_throttle.py)

</details>



This page documents sophisticated capabilities of Scrapling's Spider framework: concurrency control, AutoThrottle, checkpoint-based pause/resume, development caching, lifecycle hooks, statistics tracking, and real-time streaming. These features enable production-grade crawlers that handle long-running operations and graceful shutdowns.

---

## Concurrency Control

The spider system uses three class attributes to control how aggressively it crawls. These are enforced by the `CrawlerEngine` class using `anyio.CapacityLimiter` instances [scrapling/spiders/engine.py:29-77]().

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

- [agent-skill/Scrapling-Skill/references/spiders/generic-templates.md](agent-skill/Scrapling-Skill/references/spiders/generic-templates.md)
- [agent-skill/Scrapling-Skill/references/spiders/platform-templates.md](agent-skill/Scrapling-Skill/references/spiders/platform-templates.md)
- [docs/spiders/generic-templates.md](docs/spiders/generic-templates.md)
- [docs/spiders/platform-templates.md](docs/spiders/platform-templates.md)
- [scrapling/spiders/__init__.py](scrapling/spiders/__init__.py)
- [scrapling/spiders/links.py](scrapling/spiders/links.py)
- [scrapling/spiders/templates/__init__.py](scrapling/spiders/templates/__init__.py)
- [scrapling/spiders/templates/crawler.py](scrapling/spiders/templates/crawler.py)
- [scrapling/spiders/templates/shopify.py](scrapling/spiders/templates/shopify.py)
- [tests/spiders/test_links.py](tests/spiders/test_links.py)
- [tests/spiders/test_shopify.py](tests/spiders/test_shopify.py)
- [tests/spiders/test_site_to_markdown.py](tests/spiders/test_site_to_markdown.py)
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

Title: "CrawlSpider Logic Flow"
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

Title: "SitemapSpider Internal Data Flow"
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

Title: "SiteToMarkdownSpider Data Flow"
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
- [docs/ai/agent-skill.md](docs/ai/agent-skill.md)
- [docs/integrations/scrapy.md](docs/integrations/scrapy.md)
- [scrapling/integrations/__init__.py](scrapling/integrations/__init__.py)
- [scrapling/integrations/scrapy.py](scrapling/integrations/scrapy.py)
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

You can also pass Selector configuration to the decorator, and it will be forwarded to the generated `Response` [docs/integrations/scrapy.md:44-44]():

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
- [scrapling/spiders/templates/_utils.py](scrapling/spiders/templates/_utils.py)
- [scrapling/spiders/templates/feed.py](scrapling/spiders/templates/feed.py)
- [scrapling/spiders/templates/sitemap.py](scrapling/spiders/templates/sitemap.py)
- [scrapling/spiders/throttle.py](scrapling/spiders/throttle.py)
- [tests/spiders/test_cache.py](tests/spiders/test_cache.py)
- [tests/spiders/test_cache_concurrent_writes.py](tests/spiders/test_cache_concurrent_writes.py)
- [tests/spiders/test_engine.py](tests/spiders/test_engine.py)
- [tests/spiders/test_feed.py](tests/spiders/test_feed.py)
- [tests/spiders/test_force_stop_checkpoint.py](tests/spiders/test_force_stop_checkpoint.py)
- [tests/spiders/test_robotstxt.py](tests/spiders/test_robotstxt.py)
- [tests/spiders/test_sitemap.py](tests/spiders/test_sitemap.py)
- [tests/spiders/test_throttle.py](tests/spiders/test_throttle.py)

</details>



## Purpose and scope

This page documents three spider-framework mechanisms: AutoThrottle configuration and engine setup, `robots.txt` rule and delay handling, and the disk-backed response cache enabled for development. The supplied code excerpts show configuration, manager APIs, and cache serialization; they do not include the throttle implementation or the remainder of the crawler loop, so details that depend on those omitted sections are not inferred here. [scrapling/spiders/spider.py:75-93]() [scrapling/spiders/engine.py:49-82]() [scrapling/spiders/robotstxt.py:10-92]() [scrapling/spiders/cache.py:14-94]()

Sources: [scrapling/spiders/spider.py:75-93]() [scrapling/spiders/engine.py:49-82]() [scrapling/spiders/robotstxt.py:10-92]() [scrapling/spiders/cache.py:14-94]()

---

## 1. AutoThrottle: Adaptive Per-Domain Delay Management

`Spider` exposes AutoThrottle settings, and `CrawlerEngine` constructs an `AutoThrottle` instance when `autothrottle_enabled` is true. The supplied excerpts establish configuration and initialization, but do not show the `AutoThrottle` implementation or the engine call sites that record response latency or apply updated delays. [scrapling/spiders/spider.py:88-94]() [scrapling/spiders/engine.py:65-75]()

### Overview

- `autothrottle_enabled` defaults to `False`; the configured start delay defaults to `5.0` seconds, maximum delay to `60.0` seconds, and block backoff to enabled. [scrapling/spiders/spider.py:88-94]()
- When enabled, `CrawlerEngine` constructs `AutoThrottle` with the spider’s start delay, maximum delay, target concurrency, and block-backoff setting. [scrapling/spiders/engine.py:65-75]()
- Target concurrency resolves to `autothrottle_target_concurrency`, then `concurrent_requests_per_domain`, then `1.0`, using the first truthy value. [scrapling/spiders/engine.py:65-73]()
- `concurrent_requests_per_domain` is also used by `_rate_limiter()` to create or reuse a per-domain `CapacityLimiter`; if it is unset or false, the engine uses its global limiter. This is a concurrency limit, distinct from the AutoThrottle instance configuration. [scrapling/spiders/engine.py:77-78]() [scrapling/spiders/engine.py:139-145]()
- `Spider` declares `download_delay` separately from the AutoThrottle settings. The supplied excerpt does not show how the throttle’s changing delay interacts with that setting. [scrapling/spiders/spider.py:82-93]()

Sources: [scrapling/spiders/spider.py:82-94]() [scrapling/spiders/engine.py:65-78]() [scrapling/spiders/engine.py:139-145]()

### Code Entity Mapping Diagram

**Spider configuration to engine throttle construction**

```mermaid
flowchart TD
    SpiderConfig["Spider.autothrottle_enabled"] -->|"when true"| EngineInit["CrawlerEngine.__init__"]
    SpiderConfig -->|"start_delay, max_delay, target_concurrency, block_backoff"| AutoThrottleInit["AutoThrottle(...)"]
    SpiderConfig -->|"concurrent_requests_per_domain"| DomainLimiter["CrawlerEngine._rate_limiter(domain)"]
    EngineInit -->|"constructs"| AutoThrottleInit
```

Sources: [scrapling/spiders/spider.py:82-94]() [scrapling/spiders/engine.py:65-78]() [scrapling/spiders/engine.py:139-145]()

---

## 2. robots.txt Management: Obeying Crawl Permissions and Rate Limits

`Spider.robots_txt_obey` controls whether `CrawlerEngine` creates a `RobotsTxtManager`. The manager uses an injected fetch function, parses domain policy with `Protego`, and caches parser instances by network location. [scrapling/spiders/spider.py:75-76]() [scrapling/spiders/engine.py:49-56]() [scrapling/spiders/robotstxt.py:10-28]()

### Overview

- `CrawlerEngine` creates `RobotsTxtManager` only when `robots_txt_obey` is enabled. Its injected `_fetch_robots` callback builds a `Request` with the provided session ID and fetches it through `SessionManager.fetch()`. [scrapling/spiders/engine.py:49-56]()
- `RobotsTxtManager._get_parser()` derives the cache key from `urlparse(url).netloc`. It checks the parser cache before and after acquiring a per-domain `Lock`, preventing concurrent cache misses from independently fetching the same domain’s policy. [scrapling/spiders/robotstxt.py:18-28]()
- `_fetch_parser()` requests `<scheme>://<domain>/robots.txt`. A `200` response is decoded using the response encoding; a `4xx` response is treated as empty policy; other statuses and fetch exceptions are treated as `User-agent: *` disallowing all paths. A leading byte-order mark is removed before parsing. The resulting parser, including a deny-all parser produced after a fetch failure, is cached by domain. [scrapling/spiders/robotstxt.py:30-56]()
- `can_fetch(url, sid)` checks the parsed policy for user agent `"*"`. `get_delay_directives(url, sid)` returns the wildcard `Crawl-delay` and `Request-rate` values. [scrapling/spiders/robotstxt.py:58-79]()
- `prefetch(urls, sid)` starts parser lookups concurrently for the supplied URLs. The shown engine excerpt does not establish where or whether the crawler invokes this method. [scrapling/spiders/robotstxt.py:81-92]()
- `CrawlerEngine._get_domain_delay()` returns the spider’s configured `download_delay` when robots handling is disabled. When enabled, it caches the effective delay per request domain, taking the maximum of the configured delay, the `Crawl-delay`, and the interval implied by a positive request count in `Request-rate`. [scrapling/spiders/engine.py:107-137]()

Sources: [scrapling/spiders/spider.py:75-76]() [scrapling/spiders/engine.py:49-56]() [scrapling/spiders/engine.py:107-137]() [scrapling/spiders/robotstxt.py:10-92]()

### Robots.txt Resolution Flow

**`CrawlerEngine` and `RobotsTxtManager` entity flow**

```mermaid
flowchart TD
    SpiderFlag["Spider.robots_txt_obey"] -->|"enabled"| EngineManager["CrawlerEngine._robots_manager"]
    EngineManager -->|"constructs with callback"| RobotsManager["RobotsTxtManager"]
    RobotsManager -->|"cache miss"| GetParser["RobotsTxtManager._get_parser(url, sid)"]
    GetParser -->|"fetches through injected callback"| FetchCallback["CrawlerEngine._fetch_robots(url, sid)"]
    FetchCallback -->|"SessionManager.fetch(Request(...))"| SessionManager["SessionManager"]
    GetParser -->|"domain parser cached"| ParserCache["RobotsTxtManager._cache"]
    ParserCache -->|"policy lookup"| CanFetch["RobotsTxtManager.can_fetch(url, sid)"]
    ParserCache -->|"delay lookup"| DelayDirectives["RobotsTxtManager.get_delay_directives(url, sid)"]
    DelayDirectives -->|"combined with download_delay"| DomainDelay["CrawlerEngine._get_domain_delay(request)"]
    CanFetch -->|"permission result"| Caller["CrawlerEngine caller"]
```

Sources: [scrapling/spiders/spider.py:75-76]() [scrapling/spiders/engine.py:49-56]() [scrapling/spiders/engine.py:107-137]() [scrapling/spiders/robotstxt.py:18-28]() [scrapling/spiders/robotstxt.py:58-79]()

The `CrawlerEngine` excerpt shows manager construction and delay resolution, but not the request-processing call site for `can_fetch()`. The diagram’s final caller node therefore represents the API result rather than asserting a specific enforcement call site. [scrapling/spiders/engine.py:49-56]() [scrapling/spiders/robotstxt.py:58-65]()

Sources: [scrapling/spiders/engine.py:49-56]() [scrapling/spiders/robotstxt.py:58-65]()

---

## 3. Development Response Cache: Caching HTTP Responses for Replay

`CrawlerEngine` creates a `ResponseCacheManager` only when `Spider.development_mode` is enabled. The default directory is `.scrapling_cache/<spider name>` unless `development_cache_dir` is set. The shown engine excerpt does not include cache lookup or write call sites in the request-processing loop. [scrapling/spiders/spider.py:78-80]() [scrapling/spiders/engine.py:58-63]()

### Overview

- `ResponseCacheManager` stores entries under a filename derived from the hexadecimal request fingerprint, with a `.json` suffix. [scrapling/spiders/cache.py:14-21]()
- `put()` serializes response URL, body, status, reason, encoding, cookies, headers, request headers, and method. It base64-encodes the body, writes to a UUID-named temporary file, then replaces the fingerprint’s cache file. [scrapling/spiders/cache.py:55-87]()
- Cookie representation is preserved: tuple-form cookies are serialized as a JSON array and restored to a tuple; mapping-form cookies remain a dictionary. [scrapling/spiders/cache.py:32-38]() [scrapling/spiders/cache.py:67-77]()
- `get()` returns `None` for a missing entry. Read, decode, or response-construction errors are logged and also return `None`. [scrapling/spiders/cache.py:23-53]()
- `clear()` removes `.json` entries from the configured cache directory and logs the operation. [scrapling/spiders/cache.py:88-94]()
- The tests cover round-trip response fields, both cookie shapes, replacement of an existing entry, missing and corrupt entries, directory creation, and clearing. [tests/spiders/test_cache.py:36-177]()

Sources: [scrapling/spiders/spider.py:78-80]() [scrapling/spiders/engine.py:58-63]() [scrapling/spiders/cache.py:14-94]() [tests/spiders/test_cache.py:36-177]()

---

## 4. Integration in Crawler Engine and Spider Framework

`Spider` provides the settings consumed when `CrawlerEngine` initializes its optional managers. The engine separately creates a global concurrency limiter and maintains a map of per-domain limiters; the shown code establishes these resources but does not show the complete crawl-loop ordering among throttle, robots checks, cache access, and network fetches. [scrapling/spiders/spider.py:75-94]() [scrapling/spiders/engine.py:49-82]()

**Optional managers and per-domain controls**

```mermaid
classDiagram
    class Spider {
        +robots_txt_obey
        +development_mode
        +development_cache_dir
        +concurrent_requests_per_domain
        +download_delay
        +autothrottle_enabled
        +autothrottle_start_delay
        +autothrottle_max_delay
        +autothrottle_target_concurrency
        +autothrottle_block_backoff
    }

    class CrawlerEngine {
        +session_manager
        +_robots_manager
        +_cache_manager
        +_autothrottle
        +_global_limiter
        +_domain_limiters
        +_get_domain_delay(request)
        +_rate_limiter(domain)
    }

    class AutoThrottle {
    }

    class RobotsTxtManager {
        +can_fetch(url, sid)
        +get_delay_directives(url, sid)
        +prefetch(urls, sid)
    }

    class ResponseCacheManager {
        +get(fingerprint)
        +put(fingerprint, response, method)
        +clear()
    }

    Spider --> CrawlerEngine : "provides settings"
    CrawlerEngine --> AutoThrottle : "constructs when enabled"
    CrawlerEngine --> RobotsTxtManager : "constructs when robots_txt_obey"
    CrawlerEngine --> ResponseCacheManager : "constructs when development_mode"
```

Sources: [scrapling/spiders/spider.py:75-94]() [scrapling/spiders/engine.py:49-82]() [scrapling/spiders/engine.py:107-145]() [scrapling/spiders/robotstxt.py:58-92]() [scrapling/spiders/cache.py:14-94]()

---

## 5. Summary of Key Functions and Classes

| Class / method | Role established by the supplied code |
|---|---|
| `CrawlerEngine.__init__` | Creates optional `RobotsTxtManager`, `ResponseCacheManager`, and `AutoThrottle` instances based on spider settings; initializes concurrency limiters. [scrapling/spiders/engine.py:29-82]() |
| `CrawlerEngine._get_domain_delay()` | Caches a per-domain delay derived from `download_delay` and available robots delay directives. [scrapling/spiders/engine.py:107-137]() |
| `CrawlerEngine._rate_limiter()` | Returns a per-domain limiter when `concurrent_requests_per_domain` is configured; otherwise returns the global limiter. [scrapling/spiders/engine.py:139-145]() |
| `RobotsTxtManager.can_fetch()` | Returns the `Protego` policy result for a URL using wildcard user-agent rules. [scrapling/spiders/robotstxt.py:58-65]() |
| `RobotsTxtManager.get_delay_directives()` | Returns wildcard `Crawl-delay` and `Request-rate` values from the cached parser. [scrapling/spiders/robotstxt.py:67-79]() |
| `RobotsTxtManager.prefetch()` | Starts concurrent parser lookups for a list of URLs. [scrapling/spiders/robotstxt.py:81-92]() |
| `ResponseCacheManager.get()` | Reads and reconstructs a cached `Response`, or returns `None` when no usable entry is available. [scrapling/spiders/cache.py:23-53]() |
| `ResponseCacheManager.put()` | Serializes a response to a temporary file and replaces the fingerprint-keyed cache entry. [scrapling/spiders/cache.py:55-87]() |
| `ResponseCacheManager.clear()` | Removes JSON cache entries from the cache directory. [scrapling/spiders/cache.py:88-94]() |
| `AutoThrottle` | Is constructed from spider configuration when enabled; its implementation and runtime update call sites are not included in the supplied excerpt. [scrapling/spiders/engine.py:65-75]() |

Sources: [scrapling/spiders/engine.py:29-82]() [scrapling/spiders/engine.py:107-145]() [scrapling/spiders/robotstxt.py:58-92]() [scrapling/spiders/cache.py:14-94]()

---

# Page: Engine Architecture

# Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/engines/__init__.py](scrapling/engines/__init__.py)
- [scrapling/engines/_browsers/_config_tools.py](scrapling/engines/_browsers/_config_tools.py)
- [scrapling/engines/constants.py](scrapling/engines/constants.py)
- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/engines/toolbelt/custom.py](scrapling/engines/toolbelt/custom.py)

</details>



This page provides an architectural overview of Scrapling's internal fetching and processing engines. Scrapling separates its core fetching logic into static HTTP handling (`curl_cffi`-backed) and stealthy browser automation (`patchright`-backed), supported by a shared toolbelt and a unified response generation system defined in `scrapling.engines.toolbelt` [scrapling/engines/toolbelt/convertor.py:52-60]().

Because this is a parent overview page, detailed technical breakdowns of individual subsystems are delegated to the dedicated child pages below:
- For static HTTP session architecture, configuration merging, and `curl_cffi` integration, see [Static HTTP Engine](#6.1).
- For browser session bases (`SyncSession`/`AsyncSession`), stealthy sessions, and page pooling (`PagePool`), see [Browser Automation Engines](#6.2).
- For fingerprint generation, interception helpers, proxy construction, and core utilities, see [Engine Toolbelt](#6.3).
- For response conversion logic, history tracking, and `ResponseFactory`, see [Response Factory and Converters](#6.4).

Sources: [scrapling/engines/constants.py:1-98](), [scrapling/engines/_browsers/_config_tools.py:1-4](), [scrapling/engines/toolbelt/convertor.py:52-60]()

## Engine Subsystems Overview

Scrapling's engine architecture is organized into four primary pillars that collaborate to deliver high-performance static requests and heavily obfuscated browser interactions. The following diagram maps natural language system components to their corresponding code entities.

```mermaid
graph TB
    subgraph "EngineArchitecture"
        StaticEngine["StaticHTTPEngine<br/>scrapling.engines.static"]
        BrowserEngine["BrowserAutomationEngine<br/>scrapling.engines._browsers"]
        Toolbelt["EngineToolbelt<br/>scrapling.engines.toolbelt"]
        ResponseFactory["ResponseFactory<br/>scrapling.engines.toolbelt.convertor.ResponseFactory"]
        
        StaticEngine -->|"_build_response"| ResponseFactory
        BrowserEngine -->|"_build_browser_response<br/>scrapling.engines.toolbelt.convertor.ResponseFactory._build_browser_response"| ResponseFactory
        Toolbelt -->|"generate_headers<br/>scrapling.engines._browsers._config_tools"| BrowserEngine
        Toolbelt -->|"EXTRA_RESOURCES<br/>scrapling.engines.constants"| BrowserEngine
    end
```

**Engine Subsystems Interaction**

Sources: [scrapling/engines/constants.py:1-98](), [scrapling/engines/_browsers/_config_tools.py:1-4](), [scrapling/engines/toolbelt/convertor.py:52-114]()

## 1. Static HTTP Engine

The static engine handles high-speed HTTP/1.1, HTTP/2, and HTTP/3 requests using `curl_cffi`. It manages configuration precedence, automatic header enhancement (including stealth headers), proxy routing, and retry loops through synchronous and asynchronous session abstractions.

For deep-dive documentation on session logic, configuration merging, and request execution, see [Static HTTP Engine](#6.1).

Sources: [scrapling/engines/constants.py:1-98]()

## 2. Browser Automation Engines

Browser engines provide full DOM rendering, JavaScript execution, and anti-detection patching via Playwright and Patchright. They manage browser contexts, process initialization flags (`DEFAULT_ARGS`, `STEALTH_ARGS`, and `HARMFUL_ARGS` at [scrapling/engines/constants.py:15-98]()), and concurrent tab handling via page pools. Default user agents are generated dynamically using fingerprint utilities (`__default_useragent__` at [scrapling/engines/_browsers/_config_tools.py:1-4]()).

For detailed coverage of session bases, stealth patches, and page pooling, see [Browser Automation Engines](#6.2).

Sources: [scrapling/engines/constants.py:15-98](), [scrapling/engines/_browsers/_config_tools.py:1-4]()

## 3. Engine Toolbelt

The engine toolbelt provides foundational utilities shared across all engines. This includes TLS and HTTP header fingerprint generation [scrapling/engines/_browsers/_config_tools.py:1-4](), resource blocking configurations (`EXTRA_RESOURCES` at [scrapling/engines/constants.py:1-13]()), proxy construction helpers, and shadow DOM piercing routines (`SHADOW_SNAPSHOT_JS` at [scrapling/engines/toolbelt/convertor.py:15-49]()).

For complete details on toolbelt utilities, see [Engine Toolbelt](#6.3).

Sources: [scrapling/engines/constants.py:1-13](), [scrapling/engines/_browsers/_config_tools.py:1-4](), [scrapling/engines/toolbelt/convertor.py:15-49]()

## 4. Response Factory and Converters

The response layer normalizes raw outputs from `curl_cffi` or Patchright into Scrapling's unified `Response` class [scrapling/engines/toolbelt/custom.py:31-42](). The `ResponseFactory` class [scrapling/engines/toolbelt/convertor.py:52-60]() handles encoding extraction (`_extract_encoding` at [scrapling/engines/toolbelt/convertor.py:62-68]()), redirect history tracking (`_process_response_history` at [scrapling/engines/toolbelt/convertor.py:115-154]()), and body size constraints (`_check_body_size` at [scrapling/engines/toolbelt/convertor.py:88-96]()).

```mermaid
graph LR
    subgraph "ResponseNormalizationSpace"
        RawInput["RawInputs<br/>(curl_cffi / Patchright)"] --> Factory["ResponseFactory<br/>scrapling.engines.toolbelt.convertor.ResponseFactory"]
        Factory -->|"_extract_encoding"| Enc["EncodingExtraction"]
        Factory -->|"_process_response_history"| Hist["HistoryTracking"]
        Factory -->|"Response"| UnifiedResponse["Response<br/>scrapling.engines.toolbelt.custom.Response"]
        UnifiedResponse -->|"inherits"| Selector["Selector<br/>scrapling.parser.Selector"]
    end
```

**Response Pipeline Architecture**

For information on response conversion, status handling, and selector integration, see [Response Factory and Converters](#6.4).

Sources: [scrapling/engines/toolbelt/custom.py:31-86](), [scrapling/engines/toolbelt/convertor.py:52-154]()

---

# Page: Static HTTP Engine

# Static HTTP Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/engines/static.py](scrapling/engines/static.py)
- [tests/cli/__init__.py](tests/cli/__init__.py)
- [tests/fetchers/async/test_requests.py](tests/fetchers/async/test_requests.py)
- [tests/fetchers/async/test_requests_session.py](tests/fetchers/async/test_requests_session.py)
- [tests/fetchers/sync/test_requests.py](tests/fetchers/sync/test_requests.py)
- [tests/fetchers/sync/test_requests_session.py](tests/fetchers/sync/test_requests_session.py)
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
Sources: `[scrapling/engines/static.py:50-71]()`, `[scrapling/engines/static.py:191-220]()`, `[scrapling/engines/static.py:404-432]()`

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

Sources: `[scrapling/engines/static.py:244-268]()`, `[scrapling/engines/static.py:459-485]()`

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
- [scrapling/engines/_browsers/_remote.py](scrapling/engines/_browsers/_remote.py)
- [scrapling/engines/_browsers/_stealth.py](scrapling/engines/_browsers/_stealth.py)
- [scrapling/engines/_browsers/_types.py](scrapling/engines/_browsers/_types.py)
- [scrapling/engines/_browsers/_validators.py](scrapling/engines/_browsers/_validators.py)
- [scrapling/engines/constants.py](scrapling/engines/constants.py)
- [scrapling/fetchers/__init__.py](scrapling/fetchers/__init__.py)
- [scrapling/fetchers/stealth_chrome.py](scrapling/fetchers/stealth_chrome.py)

</details>



This page documents the internal architecture of browser automation engines that power Scrapling's browser-based fetchers (`StealthyFetcher` and associated session classes). These engines manage Playwright/Patchright browser instances, persistent contexts, tab pooling via `PagePool`, remote CDP connections, and configuration validation through `PlaywrightConfig`, `StealthConfig`, and `RemoteConfig`.

## Architectural Overview

The browser automation subsystem relies on a hierarchical session architecture that separates synchronous and asynchronous execution, configuration validation, stealth patch injection, and remote browser control.

```mermaid
graph TB
    subgraph "Base_Sessions"
        SyncSession["SyncSession"]
        AsyncSession["AsyncSession"]
    end

    subgraph "Concrete_Implementations"
        StealthySession["StealthySession"]
        AsyncStealthySession["AsyncStealthySession"]
        RemoteSession["RemoteSession"]
        AsyncRemoteSession["AsyncRemoteSession"]
    end

    subgraph "Configuration_Validators"
        PlaywrightConfig["PlaywrightConfig"]
        StealthConfig["StealthConfig"]
        RemoteConfig["RemoteConfig"]
    end

    subgraph "Resource_Management"
        PagePool["PagePool"]
        PageInfo["PageInfo"]
        NetworkRecorder["NetworkRecorder"]
    end

    SyncSession --> StealthySession
    AsyncSession --> AsyncStealthySession
    StealthySession --> RemoteSession
    AsyncStealthySession --> AsyncRemoteSession
    StealthySession --> PlaywrightConfig
    AsyncStealthySession --> StealthConfig
    RemoteSession --> RemoteConfig
    SyncSession --> PagePool
    AsyncSession --> PagePool
    PagePool --> PageInfo
    SyncSession --> NetworkRecorder
```

Sources: `[scrapling/engines/_browsers/_base.py:48-61](), [scrapling/engines/_browsers/_stealth.py:24-38](), [scrapling/engines/_browsers/_remote.py:8-55](), [scrapling/engines/_browsers/_validators.py:59-164]()`

---

## Base Session Infrastructure

`SyncSession` and `AsyncSession` provide the core infrastructure shared by browser session types, including tab/page pooling, lifecycle management, state persistence (`save_state`, `load_state`), and network recording via `NetworkRecorder`.

### Core Attributes and Methods

| Member | Type | Purpose | Citation |
| :--- | :--- | :--- | :--- |
| `max_pages` | `int` | Maximum concurrent tabs in the pool | `[scrapling/engines/_browsers/_base.py:55]()` |
| `network` | `NetworkRecorder` | Captures completed browser requests and responses | `[scrapling/engines/_browsers/_base.py:56]()` |
| `page_pool` | `PagePool` | Manages page allocation and reuse states | `[scrapling/engines/_browsers/_base.py:57]()` |
| `playwright` | `Any` | Playwright driver handle | `[scrapling/engines/_browsers/_base.py:59]()` |
| `context` | `Any` | Browser context handle | `[scrapling/engines/_browsers/_base.py:60]()` |
| `browser` | `Any` | Chromium browser handle | `[scrapling/engines/_browsers/_base.py:61]()` |
| `save_state()` | Method | Save cookies, local storage, and IndexedDB to JSON | `[scrapling/engines/_browsers/_base.py:68-75]()` |
| `load_state()` | Method | Replace cookies, local storage, and IndexedDB from JSON | `[scrapling/engines/_browsers/_base.py:77-84]()` |
| `close_pages()` | Method | Close all open tabs in the pool | `[scrapling/engines/_browsers/_base.py:86-90]()` |

Sources: `[scrapling/engines/_browsers/_base.py:48-118]()`

---

## PagePool and PageInfo Architecture

The `PagePool` class manages a collection of browser pages (`SyncPage` or `AsyncPage`) with state tracking (`ready`, `busy`, `error`) via `PageInfo` to optimize performance and memory usage during scraping tasks.

```mermaid
graph TB
    subgraph "Code_Entity_Space"
        PagePool["PagePool"]
        PageInfo["PageInfo"]
        AddPage["add_page"]
        GetReadyPage["get_ready_page"]
        Clear["clear"]
    end

    subgraph "Page_States"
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
    Start["start"]
    CheckCDP{"cdp_url provided?"}
    ConnectCDP["chromium.connect_over_cdp"]
    CheckRotator{"proxy_rotator provided?"}
    LaunchBrowser["chromium.launch"]
    LaunchPersistent["chromium.launch_persistent_context"]
    InitContext["_initialize_context"]

    Start --> CheckCDP
    CheckCDP -->|Yes| ConnectCDP
    CheckCDP -->|No| CheckRotator
    CheckRotator -->|Yes| LaunchBrowser
    CheckRotator -->|No| LaunchPersistent
    ConnectCDP --> InitContext
    LaunchBrowser --> InitContext
    LaunchPersistent --> InitContext
```

Sources: `[scrapling/engines/_browsers/_stealth.py:83-105]()`

---

## Remote Sessions: RemoteSession and AsyncRemoteSession

`RemoteSession` and `AsyncRemoteSession` inherit from `_RemoteSessionMixin` and provide connectivity to existing remote Chromium instances via Chrome DevTools Protocol (CDP) endpoints (`ws://`, `wss://`, `http://`, `https://`).

```mermaid
graph TB
    RemoteInit["RemoteSession.__init__"]
    CheckNewContext{"new_context: bool"}
    ConnectCDP["chromium.connect_over_cdp"]
    NewContext["browser.new_context"]
    BorrowContext["browser.contexts[0]"]

    RemoteInit --> CheckNewContext
    CheckNewContext --> ConnectCDP
    ConnectCDP -->|new_context=True| NewContext
    ConnectCDP -->|new_context=False| BorrowContext
```

Sources: `[scrapling/engines/_browsers/_remote.py:8-50]()`

---

## Configuration Validation System

Scrapling validates all browser options using `msgspec.Struct` models defined in `_validators.py`.

### Configuration Structs and Inheritance

```mermaid
graph TB
    PlaywrightConfig["PlaywrightConfig"]
    StealthConfig["StealthConfig"]
    RemoteConfig["RemoteConfig"]
    PostInit["__post_init__"]
    ValidateFetch["validate_fetch"]

    PlaywrightConfig --> PostInit
    StealthConfig --> PostInit
    RemoteConfig --> PostInit
    StealthConfig --> PlaywrightConfig
    RemoteConfig --> StealthConfig
    PostInit --> ValidateFetch
```

Sources: `[scrapling/engines/_browsers/_validators.py:59-164]()`

### Validation Parameters

| Field | Type | Default | Purpose |
| :--- | :--- | :--- | :--- |
| `max_pages` | `int` | `1` | Max concurrent tabs (1–50) |
| `headless` | `bool` | `True` | Run browser in headless mode |
| `disable_resources` | `bool` | `False` | Block images, fonts, stylesheets, etc. |
| `block_ads` | `bool` | `False` | Block ~3,500 ad/tracking domains |
| `solve_cloudflare` | `bool` | `False` | Enable Cloudflare challenge solving |
| `timeout` | `float` | `30000` | Default timeout in milliseconds |
| `cdp_url` | `str` | `""` | WebSocket or HTTP endpoint for remote CDP sessions |
| `new_context` | `bool` | `True` | Create a separate context for remote CDP sessions |

Sources: `[scrapling/engines/_browsers/_validators.py:59-164]()`

---

# Page: Engine Toolbelt

# Engine Toolbelt

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/core/utils/__init__.py](scrapling/core/utils/__init__.py)
- [scrapling/core/utils/_shell.py](scrapling/core/utils/_shell.py)
- [scrapling/core/utils/_utils.py](scrapling/core/utils/_utils.py)
- [scrapling/engines/toolbelt/__init__.py](scrapling/engines/toolbelt/__init__.py)
- [scrapling/engines/toolbelt/fingerprints.py](scrapling/engines/toolbelt/fingerprints.py)
- [scrapling/engines/toolbelt/navigation.py](scrapling/engines/toolbelt/navigation.py)
- [scrapling/engines/toolbelt/proxy_rotation.py](scrapling/engines/toolbelt/proxy_rotation.py)
- [tests/core/__init__.py](tests/core/__init__.py)
- [tests/core/test_shell_core.py](tests/core/test_shell_core.py)
- [tests/core/test_storage_core.py](tests/core/test_storage_core.py)
- [tests/fetchers/test_proxy_rotation.py](tests/fetchers/test_proxy_rotation.py)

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
        A["RealBrowserHeaders"]
        B["MatchHostOS"]
        C["ChromiumVersioning"]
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
        NP["ProxyConfiguration"]
        BR["BlockBackgroundResources"]
        BD["BlockTrackerDomains"]
    end

    subgraph "Code Entity Space"
        NP --> CP["construct_proxy_dict()"]
        CP --> PD["ProxyDictStruct"]
        
        BR --> CIH["create_intercept_handler()"]
        CIH --> ER["EXTRA_RESOURCESSet"]
        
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
- **Cookie and Header Parsers**: `_CookieParser` and `_ParseHeaders` handle raw HTTP header lines and cookies safely without dropping unconventional syntax [scrapling/core/utils/_shell.py:16-59]().

Sources:
- [scrapling/core/utils/_utils.py:1-120]()
- [scrapling/core/utils/_shell.py:1-59]()

---

# Page: Response Factory and Converters

# Response Factory and Converters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/engines/toolbelt/custom.py](scrapling/engines/toolbelt/custom.py)
- [tests/fetchers/test_snapshot.py](tests/fetchers/test_snapshot.py)

</details>



## Purpose and scope

This page documents the response-normalization boundary between Scrapling’s fetcher engines and its unified `Response` type. The available implementation shows the `ResponseFactory` helpers for content-type handling, browser response construction, and redirect-history processing, along with the `Response` class that carries HTTP metadata while inheriting selector behavior. The factory’s class documentation describes support for Patchright, asynchronous browser responses, and raw HTTP responses; the excerpts provided here do not include the factory’s backend-specific conversion entry points or its callers. [scrapling/engines/toolbelt/convertor.py:52-60]()

Sources: [scrapling/engines/toolbelt/convertor.py:52-60](), [scrapling/engines/toolbelt/custom.py:31-77]()

## Purpose and Architecture

The factory’s documented role is to create standardized `Response` objects from different response sources and manage attributes such as encoding, headers, cookies, and history. [scrapling/engines/toolbelt/convertor.py:52-60]() Its visible helpers parse a charset, classify text-oriented content types, apply an optional body-size check, build a browser response, and reconstruct a browser redirect chain. [scrapling/engines/toolbelt/convertor.py:62-154]()

`Response` is the common result type: it extends `Selector`, stores HTTP and request metadata, and passes content, URL, encoding, and selector configuration to its superclass. [scrapling/engines/toolbelt/custom.py:31-77]() The supplied excerpts do not show `BaseFetcher` or the fetcher call sites that assemble and pass parser configuration, so the exact configuration flow from `BaseFetcher` into `ResponseFactory` cannot be established here.

### Core Components Summary

| Component | Role |
|---|---|
| `ResponseFactory` | Factory documented as creating unified `Response` objects from multiple backend response sources. [scrapling/engines/toolbelt/convertor.py:52-60]() |
| `ResponseFactory._extract_encoding` | Reads a charset from a content type and falls back to a default. [scrapling/engines/toolbelt/convertor.py:62-69]() |
| `ResponseFactory._text_content` | Classifies selected MIME types as text-oriented. [scrapling/engines/toolbelt/convertor.py:70-85]() |
| `ResponseFactory._check_body_size` | Raises `ValueError` when a parseable size exceeds the configured maximum. [scrapling/engines/toolbelt/convertor.py:87-95]() |
| `ResponseFactory._build_browser_response` | Constructs a `Response` from an argument dictionary, with a fallback path when a body limit is set and parsing fails. [scrapling/engines/toolbelt/convertor.py:97-114]() |
| `ResponseFactory._process_response_history` | Walks Patchright redirect links and creates prior-response objects. [scrapling/engines/toolbelt/convertor.py:115-154]() |
| `Response` | Selector-derived unified response type that stores HTTP fields and supports response-oriented helpers. [scrapling/engines/toolbelt/custom.py:31-90]() |
| `StatusText` | Imported by the converter and used as a fallback source for redirect reason phrases; its definition is not included in the supplied excerpts. [scrapling/engines/toolbelt/convertor.py:11-13](), [scrapling/engines/toolbelt/convertor.py:127-138]() |

Sources: [scrapling/engines/toolbelt/convertor.py:11-13](), [scrapling/engines/toolbelt/convertor.py:52-154](), [scrapling/engines/toolbelt/custom.py:31-90]()

---

## Response Conversion Pipeline

The factory’s class documentation names Patchright responses, asynchronous Patchright responses, and raw HTTP responses as source types for standardized `Response` objects. [scrapling/engines/toolbelt/convertor.py:52-60]() The converter imports `curl_cffi`’s `Response`, Patchright sync and async `Page` and `Response` classes, and Scrapling’s own `Response` and `StatusText`. [scrapling/engines/toolbelt/convertor.py:5-13]() The provided excerpt does not show the conversion methods that connect the imported backend response classes to the factory helpers.

### Pipeline Flow Diagram

Title: Response Sources and Visible Factory Helpers

```mermaid
graph LR
    subgraph "Backend response types"
        Curl["curl_cffi.requests.Response"]
        Sync["patchright.sync_api.Response"]
        Async["patchright.async_api.Response"]
    end

    subgraph "Converter entities"
        Factory["ResponseFactory"]
        Encoding["_extract_encoding"]
        Text["_text_content"]
        Limit["_check_body_size"]
        Browser["_build_browser_response"]
        History["_process_response_history"]
    end

    subgraph "Unified response"
        Result["Response"]
        Selector["Selector"]
    end

    Curl --> Factory
    Sync --> Factory
    Async --> Factory
    Factory --> Encoding
    Factory --> Text
    Factory --> Limit
    Factory --> Browser
    Factory --> History
    Browser --> Result
    History --> Result
    Result --> Selector
```

Sources: [scrapling/engines/toolbelt/convertor.py:5-13](), [scrapling/engines/toolbelt/convertor.py:52-154](), [scrapling/engines/toolbelt/custom.py:31-77]()

The visible browser-response helper takes an `arguments` dictionary and passes it to `Response(**arguments)` after optional encoding handling. [scrapling/engines/toolbelt/convertor.py:97-114]() The history helper separately creates `Response` objects for redirect steps and returns them in a list. [scrapling/engines/toolbelt/convertor.py:115-154]() The implementation excerpt does not show how the raw `curl_cffi` response is converted or how callers select between these paths.

Sources: [scrapling/engines/toolbelt/convertor.py:97-154]()

---

## ResponseFactory Class

`ResponseFactory` is a class for building standardized `Response` objects from diverse input sources; its class documentation explicitly mentions Playwright responses, asynchronous Playwright responses, raw HTTP responses, and response history. [scrapling/engines/toolbelt/convertor.py:52-60]() The methods visible in the supplied excerpt are encoding extraction, content-type classification, body-size checking, browser-response construction, and redirect-history processing. [scrapling/engines/toolbelt/convertor.py:62-154]()

### Encoding and content-type helpers

- **`_extract_encoding(content_type, default)`**: Creates an email `Message`, assigns its `content-type`, reads the `charset` parameter, and uses the supplied default when no charset is present. It is decorated with `@lru_cache(maxsize=16)`. [scrapling/engines/toolbelt/convertor.py:62-69]()
- **`_text_content(headers)`**: Reads the `content-type` header, removes parameters after `;`, lowercases and trims the media type, then returns true for `text/*`, `+json`, `+xml`, and a fixed set of application media types including JSON, XML, JavaScript, GraphQL, and URL-encoded form data. [scrapling/engines/toolbelt/convertor.py:70-85]()
- **`_check_body_size(size, max_body_bytes)`**: Does nothing when no maximum is configured. Otherwise, it attempts to convert `size` to an integer; an unparsable size is ignored, and a size above the maximum raises `ValueError`. [scrapling/engines/toolbelt/convertor.py:87-95]()

Sources: [scrapling/engines/toolbelt/convertor.py:62-95]()

### Browser response construction

`_build_browser_response(arguments, max_body_bytes)` optionally tests whether the content decodes as UTF-8 and, when it does, sets `arguments["encoding"]` to `"utf-8"`. [scrapling/engines/toolbelt/convertor.py:97-106]() It then constructs `Response(**arguments)`. [scrapling/engines/toolbelt/convertor.py:107]()

If construction raises `LookupError`, `ValueError`, or `LxmlError`, the helper re-raises when no body limit is configured. [scrapling/engines/toolbelt/convertor.py:107-110]() When a limit is configured, it instead constructs a response with empty content and UTF-8 encoding, then assigns the original content to `_raw_body` before returning. [scrapling/engines/toolbelt/convertor.py:111-113]()

Sources: [scrapling/engines/toolbelt/convertor.py:97-114]()

### Redirect history

`_process_response_history(first_response, parser_arguments)` starts from `first_response.request.redirected_from` and follows each request’s `redirected_from` link. [scrapling/engines/toolbelt/convertor.py:115-123](), [scrapling/engines/toolbelt/convertor.py:150-154]() For each prior request, it attempts to obtain the associated response and inserts a constructed `Response` at the start of the history list, preserving redirect order. [scrapling/engines/toolbelt/convertor.py:121-145]()

Redirect response bodies are set to an empty string; the implementation comment explains that reading redirect response text can fail because the body is unavailable. [scrapling/engines/toolbelt/convertor.py:125-132]() When an associated response exists, the history entry uses its status, status text (or a `StatusText.get` fallback), content-type-derived encoding, and response headers; it also uses the prior request’s URL and request headers. [scrapling/engines/toolbelt/convertor.py:127-142]() If the response is unavailable, the helper uses status `301`, `StatusText.get(301)`, UTF-8, and empty response headers. [scrapling/engines/toolbelt/convertor.py:132-142]()

An exception while processing an individual redirect is logged and stops that traversal; an exception around the traversal is also logged. [scrapling/engines/toolbelt/convertor.py:146-153]() The method returns the collected list of prior-response objects. [scrapling/engines/toolbelt/convertor.py:154]()

Sources: [scrapling/engines/toolbelt/convertor.py:115-154]()

### Redirect history flow diagram

Title: `_process_response_history` Traversal

```mermaid
flowchart TD
    Start["first_response"]
    Request["first_response.request.redirected_from"]
    Loop{"current_request exists"}
    GetResponse["current_request.response()"]
    Build["Build prior Response"]
    Insert["Insert at history start"]
    Previous["current_request.redirected_from"]
    Return["Return history"]
    LogStop["Log error and stop"]

    Start --> Request
    Request --> Loop
    Loop -->|"yes"| GetResponse
    GetResponse --> Build
    Build --> Insert
    Insert --> Previous
    Previous --> Loop
    Loop -->|"no"| Return
    GetResponse -->|"exception"| LogStop
    Build -->|"exception"| LogStop
    LogStop --> Return
```

Sources: [scrapling/engines/toolbelt/convertor.py:115-154]()

---

## Response Class and Selector Inheritance

`Response` subclasses `Selector`, making the unified HTTP response also a parser selector. [scrapling/engines/toolbelt/custom.py:31-32]() Its constructor accepts URL, content, status, reason, cookies, response headers, request headers, encoding, method, history, metadata, and additional selector configuration. [scrapling/engines/toolbelt/custom.py:44-60]()

The constructor encodes string content as UTF-8 bytes, extracts an optional `adaptive_domain` from selector configuration, stores the HTTP fields, and invokes the `Selector` initializer with content, the adaptive domain or response URL, encoding, and remaining selector configuration. [scrapling/engines/toolbelt/custom.py:61-77]() It initializes missing history to an empty list and, when enabled, logs the fetched status, method, URL, and referer. [scrapling/engines/toolbelt/custom.py:71-79]() Metadata must be a dictionary when supplied; otherwise construction raises `TypeError`. [scrapling/engines/toolbelt/custom.py:81-85]()

### Response Structure Diagram

Title: `Response` Inheritance and Data

```mermaid
classDiagram
    class Selector
    class Response {
        status
        method
        reason
        cookies
        headers
        request_headers
        history
        meta
        request
        body
        markdown()
        follow()
    }
    Selector <|-- Response
```

Sources: [scrapling/engines/toolbelt/custom.py:31-90](), [scrapling/engines/toolbelt/custom.py:92-170]()

### Key attributes and methods

| Member | Behavior |
|---|---|
| `status`, `method`, `reason` | Store the HTTP status, request method, and reason string supplied to the constructor. [scrapling/engines/toolbelt/custom.py:44-70]() |
| `cookies`, `headers`, `request_headers` | Store response cookies, response headers, and the headers sent with the request. [scrapling/engines/toolbelt/custom.py:44-70]() |
| `history` | Stores the supplied redirect history, or an empty list when no history is provided. [scrapling/engines/toolbelt/custom.py:55-71]() |
| `meta` | Stores metadata, defaulting to an empty dictionary; a non-dictionary value raises `TypeError`. [scrapling/engines/toolbelt/custom.py:81-85]() |
| `request` | Starts as `None` and is documented as being set by the crawler. [scrapling/engines/toolbelt/custom.py:41-42](), [scrapling/engines/toolbelt/custom.py:84-85]() |
| `body` | Returns the raw response body as bytes. [scrapling/engines/toolbelt/custom.py:87-90]() |
| `markdown()` | Sanitizes content and converts selected or full response content to Markdown through `Convertor`; its docstring notes the `markdownify` package requirement. [scrapling/engines/toolbelt/custom.py:92-106]() |
| `follow()` | Builds a spider `Request` for a URL joined to the response URL; it requires an associated spider request and inherits selected request/session context. [scrapling/engines/toolbelt/custom.py:108-170]() |

Sources: [scrapling/engines/toolbelt/custom.py:31-90](), [scrapling/engines/toolbelt/custom.py:92-170]()

### Response construction and parser configuration diagram

Title: `Response.__init__` Data Flow

```mermaid
flowchart LR
    Inputs["url content status reason cookies headers request_headers encoding method history meta selector_config"]
    Convert["Encode string content as UTF-8"]
    Adaptive["Pop adaptive_domain"]
    Fields["Store HTTP fields and history"]
    Init["Selector.__init__(content, url, encoding, selector_config)"]
    Validate["Validate meta dictionary"]
    Ready["Response instance"]

    Inputs --> Convert
    Convert --> Adaptive
    Adaptive --> Fields
    Fields --> Init
    Init --> Validate
    Validate --> Ready
```

Sources: [scrapling/engines/toolbelt/custom.py:44-85]()

---

## BaseFetcher Configuration Boundary

`Response.__init__` accepts arbitrary `selector_config` keyword arguments and forwards the remaining values to `Selector` after removing `adaptive_domain`. [scrapling/engines/toolbelt/custom.py:57-77]() The browser builder passes its supplied `arguments` dictionary directly to `Response`, so any response and selector configuration must already be represented in that dictionary. [scrapling/engines/toolbelt/convertor.py:97-113]()

The supplied files do not include `BaseFetcher` or the factory call sites, so they do not establish which BaseFetcher options are converted into selector arguments, how those options are merged, or whether static and browser fetchers pass configuration identically.

Sources: [scrapling/engines/toolbelt/convertor.py:97-113](), [scrapling/engines/toolbelt/custom.py:44-77]()

---

## StatusText Utility

The converter imports `StatusText` and uses `StatusText.get(...)` while constructing redirect-history entries. [scrapling/engines/toolbelt/convertor.py:11-13](), [scrapling/engines/toolbelt/convertor.py:127-138]() When a redirect response is available, its `status_text` is preferred, with `StatusText.get(current_response.status)` as the fallback. [scrapling/engines/toolbelt/convertor.py:132-135]() When the response is unavailable, the history entry uses `StatusText.get(301)` as its reason. [scrapling/engines/toolbelt/convertor.py:132-138]()

The supplied excerpts do not include the `StatusText` definition, so its mapping contents, unknown-code behavior, and mutability cannot be verified from the available code.

Sources: [scrapling/engines/toolbelt/convertor.py:11-13](), [scrapling/engines/toolbelt/convertor.py:127-138]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/01-bug_report.yml](.github/ISSUE_TEMPLATE/01-bug_report.yml)
- [.github/ISSUE_TEMPLATE/02-feature_request.yml](.github/ISSUE_TEMPLATE/02-feature_request.yml)
- [.github/ISSUE_TEMPLATE/03-other.yml](.github/ISSUE_TEMPLATE/03-other.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/code-quality.yml](.github/workflows/code-quality.yml)
- [.github/workflows/release-and-publish.yml](.github/workflows/release-and-publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [AI_POLICY.md](AI_POLICY.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [pytest.ini](pytest.ini)
- [tests/requirements.txt](tests/requirements.txt)
- [tox.ini](tox.ini)

</details>



This page provides a high-level map of Scrapling’s development workflow: setting up a local environment, validating changes, and contributing through the project’s review process. It links to child pages for detailed guidance on testing, project configuration, CI/CD, documentation, and governance.

For details, see:
- [Testing](#7.1)
- [Project Configuration and Build](#7.2)
- [CI/CD and Release Process](#7.3)
- [Documentation System](#7.4)
- [Contributing and Project Governance](#7.5)

Sources: [CONTRIBUTING.md:16-29]()

## Testing

The test workflow uses `tox` to run test environments for Python 3.10–3.13. Within each environment, `tox` runs browser-marked tests, then asyncio tests, and then the remaining tests with parallelization; the workflow also installs browser dependencies and caches browser and tox environments. [tox.ini:6-23]() [ .github/workflows/tests.yml:36-60]() [ .github/workflows/tests.yml:73-124]() [ .github/workflows/tests.yml:126-141]()

### Test infrastructure overview

**Diagram: From test configuration to CI execution**

```mermaid
graph TD
    Tox["tox.ini"] --> Browser["pytest browser stage"]
    Tox --> Async["pytest asyncio stage"]
    Tox --> Parallel["pytest parallel stage"]
    Requirements["tests/requirements.txt"] --> Pytest["pytest dependencies"]
    Workflow[".github/workflows/tests.yml"] --> Matrix["Python 3.10 to 3.13"]
    Matrix --> Tox
    Workflow --> BrowserCache["Playwright browser cache"]
    Workflow --> ToxCache[".tox cache"]
```

Sources: [tox.ini:6-23]() [tests/requirements.txt:1-9]() [.github/workflows/tests.yml:36-60]() [.github/workflows/tests.yml:73-124]() [.github/workflows/tests.yml:126-141]()

For details on test configuration, categories, layout, and CI caching, see [Testing](#7.1).

## Project Configuration and Build

Contributor setup is documented in `CONTRIBUTING.md`: it recommends a separate virtual environment, installing the project and test requirements, installing browser dependencies with `scrapling install`, and enabling pre-commit hooks. [CONTRIBUTING.md:69-97]() The code-quality workflow runs checks including Bandit, Ruff, Vermin, Mypy, and Pyright. [.github/workflows/code-quality.yml:56-109]()

**Diagram: Contributor setup and quality-check entities**

```mermaid
graph TD
    Guide["CONTRIBUTING.md"] --> Venv[".venv"]
    Guide --> Install["pip install -e .[all]"]
    Guide --> BrowserSetup["scrapling install"]
    Guide --> Hooks["pre-commit install"]
    Hooks --> PreCommit["pre-commit run --all-files"]
    Workflow[".github/workflows/code-quality.yml"] --> Bandit["bandit"]
    Workflow --> Ruff["ruff check and format"]
    Workflow --> Vermin["vermin"]
    Workflow --> Mypy["mypy"]
    Workflow --> Pyright["pyright"]
```

Sources: [CONTRIBUTING.md:69-97]() [CONTRIBUTING.md:41-44]() [.github/workflows/code-quality.yml:56-109]()

For details on package metadata, dependency extras, build configuration, linting settings, and Docker, see [Project Configuration and Build](#7.2).

## CI/CD and Release Process

GitHub Actions provides separate workflows for tests, code-quality checks, and release publishing. The test and quality workflows target pushes and pull requests involving `main` and `dev`; the release workflow runs when an eligible pull request is merged to `main`, creates a GitHub release, builds distributions, and publishes them to PyPI. [.github/workflows/tests.yml:1-30]() [.github/workflows/code-quality.yml:1-30]() [.github/workflows/release-and-publish.yml:1-19]() [.github/workflows/release-and-publish.yml:48-74]()

**Diagram: Validation and release workflow entities**

```mermaid
graph TD
    PushPR["Push or pull request to main or dev"] --> Tests[".github/workflows/tests.yml"]
    PushPR --> Quality[".github/workflows/code-quality.yml"]
    Tests --> Tox["tox"]
    Quality --> Checks["Bandit Ruff Vermin Mypy Pyright"]
    Merge["Eligible pull request merged to main"] --> Release[".github/workflows/release-and-publish.yml"]
    Release --> GitHubRelease["GitHub release"]
    Release --> Build["python -m build"]
    Build --> PyPI["PyPI publish"]
```

Sources: [.github/workflows/tests.yml:1-30]() [.github/workflows/tests.yml:122-124]() [.github/workflows/code-quality.yml:1-30]() [.github/workflows/code-quality.yml:56-109]() [.github/workflows/release-and-publish.yml:4-19]() [.github/workflows/release-and-publish.yml:48-74]()

For workflow-specific triggers, checks, publishing, and distribution details, see [CI/CD and Release Process](#7.3).

## Documentation System

Documentation build configuration, localization, API reference generation, and hosting are covered in the child page. For those details, see [Documentation System](#7.4).

Sources: [CONTRIBUTING.md:9-14]()

## Contributing and Project Governance

`CONTRIBUTING.md` describes contribution expectations, including basing pull requests on `dev`, adding tests for new features, and following the project’s AI contribution policy. [CONTRIBUTING.md:16-29]() The pull request template asks contributors to categorize their changes and complete a checklist, while issue templates collect bug-report and general-issue details. [.github/PULL_REQUEST_TEMPLATE.md:6-51]() [.github/ISSUE_TEMPLATE/01-bug_report.yml:1-39]() [.github/ISSUE_TEMPLATE/03-other.yml:1-11]()

For details on contribution policies, templates, and other governance materials, see [Contributing and Project Governance](#7.5).

Sources: [CONTRIBUTING.md:16-29]() [.github/PULL_REQUEST_TEMPLATE.md:6-51]() [.github/ISSUE_TEMPLATE/01-bug_report.yml:1-39]() [.github/ISSUE_TEMPLATE/03-other.yml:1-11]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/code-quality.yml](.github/workflows/code-quality.yml)
- [.github/workflows/release-and-publish.yml](.github/workflows/release-and-publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [pytest.ini](pytest.ini)
- [tests/fetchers/test_base.py](tests/fetchers/test_base.py)
- [tests/parser/__init__.py](tests/parser/__init__.py)
- [tests/requirements.txt](tests/requirements.txt)
- [tox.ini](tox.ini)

</details>



## Purpose and Scope

This page documents Scrapling's test infrastructure, test runner configuration (`pytest` and `tox`), categorization strategies for browser, asynchronous, and parallel test suites, code quality verification workflows, and GitHub Actions CI caching mechanisms.

Sources: [tox.ini:1-29](), [pytest.ini:1-8]()

---

## Test Framework Architecture

Scrapling utilizes a multi-layered testing stack built around `pytest`, `tox`, and GitHub Actions. This architecture is designed to address the specific demands of web scraping software, such as managing asynchronous event loops, avoiding browser automation conflicts, and interfacing with headless browser binaries.

### Core Testing Stack

| Component | Code Entity / File | Role |
|:---|:---|:---|
| **Test Runner** | `pytest` | Core execution engine for unit and integration tests [pytest.ini:1-8](). |
| **Environment Manager** | `tox` | Manages isolated virtual environments for Python 3.10 through 3.13 [tox.ini:6-7](). |
| **Async Support** | `pytest-asyncio` | Manages asynchronous event loops for async fetchers and spiders [tests/requirements.txt:6](). |
| **Parallelization** | `pytest-xdist` | Enables multi-core execution (`-n auto`) for static test suites [tests/requirements.txt:8](). |
| **Local Server** | `pytest-httpbin` / `werkzeug` | Provides local HTTP routing and responses for integration testing [tests/requirements.txt:4-5](). |
| **Browser Drivers** | `playwright` / `patchright` | Powers dynamic and stealthy browser automation tests [tox.ini:13-14](). |

Sources: [tox.ini:6-16](), [tests/requirements.txt:1-9](), [pytest.ini:1-8]()

---

## Pytest and Tox Environment Strategy

Tox coordinates the test execution matrix across supported Python versions (`py310`, `py311`, `py312`, `py313`) [tox.ini:7](). The command configuration in [tox.ini:17-24]() implements a **Three-Stage Test Execution Strategy** leveraging pytest markers (`browser`, `asyncio`) defined in [pytest.ini:5-7]().

### Diagram: Tox Execution Flow

```mermaid
graph TD
    subgraph "Tox Environment [tox.ini]"
        Start["tox run"] --> Stage1
        Stage1 --> Stage2
        Stage2 --> Stage3
    end

    subgraph "Code Entity Space"
        Stage1["pytest -m 'browser'"] -->|"tox.ini:19"| BrowserTests["Browser & Stealth Tests (Sequential)"]
        Stage2["pytest -m 'asyncio and not browser'"] -->|"tox.ini:21"| AsyncTests["Async Fetcher Tests (Sequential)"]
        Stage3["pytest -m 'not asyncio and not browser' -n auto"] -->|"tox.ini:23"| ParallelTests["Static Selector & Toolbelt Tests (Parallel)"]
    end

    BrowserTests ---|"File: tox.ini:19"| PytestIni[pytest.ini]
    AsyncTests ---|"File: tox.ini:21"| PytestIni
    ParallelTests ---|"File: tox.ini:23"| PytestIni
```

Sources: [tox.ini:17-24](), [pytest.ini:1-8]()

### The Three Execution Stages

1. **Browser Tests ([tox.ini:19]())**: Executes tests marked with `-m "browser"` sequentially without parallelization to prevent browser instance conflicts.
2. **Asyncio Tests ([tox.ini:21]())**: Executes tests marked with `-m "asyncio and not browser"` sequentially to avoid nested event loop issues within GitHub CI runners.
3. **Parallel Static Tests ([tox.ini:23]())**: Executes remaining tests (`-m "not asyncio and not browser"`) in parallel using `pytest-xdist` (`-n auto`) to maximize test suite throughput for static parsers and utility toolbelts.

Sources: [tox.ini:17-24]()

---

## CI Workflow and Caching

The GitHub Actions workflow defined in [.github/workflows/tests.yml:37-141]() manages automated verification across matrix operating systems (`macos-latest`) and Python versions.

### CI Environment Setup
* **Python Setup**: Configures Python versions with pip caching enabled via `pyproject.toml` and `tox.ini` dependency hashes [.github/workflows/tests.yml:64-72]().
* **Browser Provisioning**: Installs explicit versions of `playwright==1.62.0` and `patchright==1.62.1` [.github/workflows/tests.yml:76](), downloading Chromium binaries and OS-level dependencies if cache misses occur [.github/workflows/tests.yml:98-106]().

### Multi-Layer Caching Architecture

To reduce build times, Scrapling utilizes three distinct cache layers:

| Cache Layer | Cache Path / Target | Key Composition | Source Reference |
|:---|:---|:---|:---|
| **Pip Cache** | Python package cache | `pip` + OS | [.github/workflows/tests.yml:68]() |
| **Playwright Cache** | `~/.cache/ms-playwright` / `~/Library/Caches/ms-playwright` | `${{ runner.os }}-playwright-${{ version }}` | [.github/workflows/tests.yml:85-93]() |
| **Tox Cache** | `.tox` directory | `tox-v1-${{ runner.os }}-py${{ version }}-${{ hashFiles('pyproject.toml', 'tox.ini') }}` | [.github/workflows/tests.yml:109-114]() |

Sources: [.github/workflows/tests.yml:64-141]()

---

## Code Quality and Static Analysis

Code quality checks are executed independently via GitHub Actions in [.github/workflows/code-quality.yml:37-182](). These checks enforce strict security, linting, formatting, and type-checking standards:

* **Bandit**: Scans codebase security vulnerabilities using configuration rules in `.bandit.yml` [.github/workflows/code-quality.yml:63-69]().
* **Ruff**: Performs linter checks and enforces code formatting standards [.github/workflows/code-quality.yml:72-86]().
* **Vermin**: Verifies Python 3.10+ compatibility across the codebase [.github/workflows/code-quality.yml:88-94]().
* **Mypy & Pyright**: Performs static type checking across `scrapling/` [.github/workflows/code-quality.yml:96-110]().

Sources: [.github/workflows/code-quality.yml:37-182]()

---

## Test Layout and Unit Verification

Unit tests are organized by subsystem. For example, parser and fetcher configuration tests validate core behavior such as `BaseFetcher` options management in `tests/fetchers/test_base.py` [tests/fetchers/test_base.py:6-83]().

### Diagram: Natural Language Space to Code Entity Space (Fetcher Configuration Tests)

```mermaid
graph LR
    subgraph "Natural Language Space"
        DefaultConfig["Default Configuration Verification"]
        ParameterConfig["Single and Multiple Parameter Configuration"]
        ErrorValidation["Invalid Parameter Error Handling"]
        ArgumentGen["Parser Arguments Generation"]
    end

    subgraph "Code Entity Space"
        DefaultConfig --> TestBaseFetcher["TestBaseFetcher"]
        DefaultConfig --> test_default_configuration["test_default_configuration()"]
        
        ParameterConfig --> test_configure_single_parameter["test_configure_single_parameter()"]
        ParameterConfig --> test_configure_multiple_parameters["test_configure_multiple_parameters()"]
        
        ErrorValidation --> test_configure_invalid_parameter["test_configure_invalid_parameter()"]
        ErrorValidation --> test_configure_no_parameters["test_configure_no_parameters()"]
        
        ArgumentGen --> test_generate_parser_arguments["test_generate_parser_arguments()"]
        ArgumentGen --> BaseFetcher["BaseFetcher"]
    end

    TestBaseFetcher ---|"File: tests/fetchers/test_base.py:6-84"| BaseFetcher
    test_default_configuration ---|"File: tests/fetchers/test_base.py:9-15"| BaseFetcher
    test_configure_single_parameter ---|"File: tests/fetchers/test_base.py:17-26"| BaseFetcher
    test_configure_multiple_parameters ---|"File: tests/fetchers/test_base.py:27-46"| BaseFetcher
    test_configure_invalid_parameter ---|"File: tests/fetchers/test_base.py:47-51"| BaseFetcher
    test_generate_parser_arguments ---|"File: tests/fetchers/test_base.py:64-84"| BaseFetcher
```

Sources: [tests/fetchers/test_base.py:1-83]()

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
| `version` | `"0.5.1"` | Static version number |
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
        curl_cffi["curl_cffi>=0.16.3"]
        playwright["playwright>=1.62.0"]
        patchright["patchright>=1.62.1"]
        browserforge["browserforge>=1.2.4"]
        apify["apify-fingerprint-datapoints>=0.15.0"]
        msgspec["msgspec>=0.21.1"]
        anyio["anyio>=4.14.0"]
        protego["protego>=0.7.0"]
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
Enables HTTP and browser automation capabilities. Includes `curl_cffi>=0.16.3` for TLS impersonation, `playwright>=1.62.0` for standard automation, and `patchright>=1.62.1` for stealth browser support [pyproject.toml:73-83]().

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

Scrapling uses a **static version strategy** to facilitate Docker layer caching [pyproject.toml:7-8](). The version `"0.5.1"` is synchronized across several files:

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
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [agent-skill/Scrapling-Skill/SKILL.md](agent-skill/Scrapling-Skill/SKILL.md)
- [agent-skill/Scrapling-Skill/examples/README.md](agent-skill/Scrapling-Skill/examples/README.md)
- [pyproject.toml](pyproject.toml)
- [pytest.ini](pytest.ini)
- [scrapling/__init__.py](scrapling/__init__.py)
- [server.json](server.json)
- [setup.cfg](setup.cfg)
- [tests/requirements.txt](tests/requirements.txt)
- [tox.ini](tox.ini)

</details>



## Purpose and scope

This page documents Scrapling’s GitHub Actions workflows for tests, code quality, Docker images, releases and publishing, and stale-item handling. It also describes the distribution metadata in `server.json`. The available workflow contents specify the first four workflows in detail; `.github/workflows/stale.yml` is identified as an additional workflow, but its contents were not provided, so its triggers and behavior cannot be described here.

Sources: [.github/workflows/tests.yml:1-141]() [.github/workflows/code-quality.yml:1-190]() [.github/workflows/docker-build.yml:1-103]() [.github/workflows/release-and-publish.yml:1-74]() [server.json:1-50]()

## GitHub Actions Workflows

The provided workflow definitions cover tests, code quality, Docker image builds, and release publishing. Tests and code quality run for pushes and pull requests targeting `main` and `dev`, subject to their path filters. Docker builds and releases are associated with pull requests closed on `main`, with additional conditions described below. Code quality also supports manual dispatch, as does Docker image publishing. [.github/workflows/tests.yml:1-30]() [.github/workflows/code-quality.yml:1-30]() [.github/workflows/docker-build.yml:3-22]() [.github/workflows/release-and-publish.yml:4-13]()

| Workflow | File | Purpose and trigger summary |
|---|---|---|
| **Tests** | `.github/workflows/tests.yml` | Runs `tox` for Python 3.10–3.13 on `macos-latest`; push and pull-request triggers target `main` and `dev`. [.github/workflows/tests.yml:1-5]() [.github/workflows/tests.yml:17-30]() [.github/workflows/tests.yml:36-60]() |
| **Code Quality** | `.github/workflows/code-quality.yml` | Runs security, lint, formatting, compatibility, and type checks; push and pull-request triggers target `main` and `dev`, and manual dispatch is enabled. [.github/workflows/code-quality.yml:1-30]() [.github/workflows/code-quality.yml:36-43]() |
| **Docker Build** | `.github/workflows/docker-build.yml` | Builds and pushes multi-platform images after qualifying merged pull requests or a manual dispatch. [.github/workflows/docker-build.yml:3-22]() |
| **Release and Publish** | `.github/workflows/release-and-publish.yml` | Creates a GitHub Release and publishes Python distributions to PyPI after a qualifying pull request merge to `main`. [.github/workflows/release-and-publish.yml:1-19]() |
| **Stale** | `.github/workflows/stale.yml` | The workflow file is identified as present, but its contents were not supplied; triggers and behavior are therefore not documented here. |

The tests workflow uses concurrency groups keyed by workflow and Git reference, cancelling an in-progress run in the same group. The code-quality workflow uses the same cancellation pattern. [.github/workflows/tests.yml:32-34]() [.github/workflows/code-quality.yml:32-34]()

Sources: [.github/workflows/tests.yml:1-60]() [.github/workflows/code-quality.yml:1-43]() [.github/workflows/docker-build.yml:3-22]() [.github/workflows/release-and-publish.yml:1-19]()

## Tests Workflow

The `Tests` workflow runs a matrix of `tox` environments for Python 3.10, 3.11, 3.12, and 3.13 on `macos-latest`. Each matrix entry sets `TOXENV` to the matching environment name, such as `py310` or `py313`. The job has a 60-minute timeout and sets `fail-fast: false`, so a failure in one matrix entry does not stop the other entries. [.github/workflows/tests.yml:36-60]()

### Test matrix and setup

Each job checks out the repository and configures the matrix Python version with pip caching. The cache dependency path includes `pyproject.toml` and `tox.ini`. The workflow installs pinned Playwright and Patchright versions, obtains the installed Playwright version, and uses that version in the browser-cache key. [.github/workflows/tests.yml:61-83]()

The browser cache includes common Playwright browser directories on macOS and Linux-style paths. On a cache miss, the workflow installs Chromium; it then runs `playwright install-deps chromium`. [.github/workflows/tests.yml:85-106]()

### Caching

The workflow restores and conditionally saves two explicit caches in addition to setup-python’s pip cache:

| Cache | Cached path and key inputs | Behavior |
|---|---|---|
| **Playwright browsers** | Browser cache directories; key includes runner OS and installed Playwright version. [.github/workflows/tests.yml:85-97]() | Installs Chromium only when there is no cache hit; saves the cache on `main` when there was no hit. [.github/workflows/tests.yml:98-106]() [.github/workflows/tests.yml:126-135]() |
| **Tox environments** | `.tox`; key includes runner OS, Python version, and hashes of `pyproject.toml` and `tox.ini`. [.github/workflows/tests.yml:108-118]() | Restores the environment before running tests and saves it on `main` when there was no cache hit. [.github/workflows/tests.yml:136-141]() |

### Tox test execution

The workflow installs `tox` and invokes it with the matrix-selected `TOXENV`. In `tox.ini`, the general test environment runs from `tests`, installs the `ai` and `shell` extras, and divides pytest execution into three sequential commands. Browser tests and asyncio tests run without parallelization; other tests use `pytest-xdist` with `-n auto`. Coverage is written to XML and appended across the phases after the first. [.github/workflows/tests.yml:108-124]() [tox.ini:9-23]()

| Phase | Pytest selection | Execution detail |
|---|---|---|
| Browser | `-m "browser"` | Runs without `-n auto`. [tox.ini:17-20]() |
| Asyncio, excluding browser tests | `-m "asyncio and not browser"` | Runs without `-n auto`; the configuration comments cite avoiding nested event-loop issues in GitHub CI. [tox.ini:20-21]() |
| Remaining tests | `-m "not asyncio and not browser"` | Runs with `-n auto` for parallel execution. [tox.ini:22-23]() |

The `pre-commit` tox environment is separate from the three test phases. It installs `pre-commit`, skips package installation, and runs `pre-commit run --all-files --show-diff-on-failure`. [tox.ini:25-29]()

Sources: [.github/workflows/tests.yml:36-141]() [tox.ini:6-29]()

## Code Quality Workflow

The `Code Quality` job runs on `ubuntu-latest`, checks out full Git history, sets up Python 3.10, and installs Bandit, Ruff, Vermin, Mypy, and Pyright. It also installs Scrapling’s `all` extra, `lxml-stubs`, and Scrapy. [.github/workflows/code-quality.yml:36-61]()

The individual analysis steps use `continue-on-error: true`, allowing the workflow to collect outcomes for all checks before deciding whether the job succeeds. The final summary step runs with `if: always()`, writes each tool’s result to `GITHUB_STEP_SUMMARY`, and exits with status 1 if any check failed. [.github/workflows/code-quality.yml:63-112]() [.github/workflows/code-quality.yml:112-182]()

### Static analysis suite

| Check | Workflow command or purpose |
|---|---|
| **Bandit** | Scans `scrapling/` using `.bandit.yml`; also writes a JSON report to `bandit-report.json`. [.github/workflows/code-quality.yml:63-71]() |
| **Ruff lint** | Runs `ruff check scrapling/ --output-format=github`. [.github/workflows/code-quality.yml:72-78]() |
| **Ruff format** | Runs `ruff format --check scrapling/ --diff`. [.github/workflows/code-quality.yml:80-86]() |
| **Vermin** | Checks compatibility with Python 3.10 and later using `vermin -t=3.10-`. [.github/workflows/code-quality.yml:88-94]() |
| **Mypy** | Runs `mypy scrapling/`. [.github/workflows/code-quality.yml:96-102]() |
| **Pyright** | Runs `pyright scrapling/`. [.github/workflows/code-quality.yml:104-110]() |

The Bandit report is uploaded as an artifact whenever the Bandit step was not skipped, with a retention period of 30 days. [.github/workflows/code-quality.yml:184-190]()

Sources: [.github/workflows/code-quality.yml:36-190]()

## Release, Publishing, and Distribution Channels

### PyPI and GitHub Releases

The release workflow listens for pull requests closed against `main`, but its job proceeds only when the pull request was merged and its author login matches the repository owner. It declares a `PyPI` environment and requests `contents: write` and `id-token: write` permissions. [.github/workflows/release-and-publish.yml:4-19]()

The workflow reads the pull-request title and body. The title must start with `v`; otherwise, the version-extraction step exits with an error. The pull-request body is saved as `pr_body.md` and used as the GitHub Release body. The extracted title is used as the release tag and release name. [.github/workflows/release-and-publish.yml:25-57]()

After creating the release, the workflow sets up Python 3.12, installs `build`, `twine`, and `setuptools`, builds both an sdist and a wheel into `dist/`, and invokes `pypa/gh-action-pypi-publish@release/v1` to publish them to PyPI. [.github/workflows/release-and-publish.yml:59-74]()

The project metadata declares the package name as `scrapling` and the current static version as `0.5.1`; the package initializer also declares `__version__ = "0.5.1"`. These values are separate from the workflow’s release-version input, which comes from the pull-request title. [pyproject.toml:5-8]() [scrapling/__init__.py:1-3]() [.github/workflows/release-and-publish.yml:36-47]()

### Docker distribution

The Docker workflow runs after a pull request is closed on `main` or through `workflow_dispatch`. Its job condition permits manual runs, or merged pull requests whose author login matches the repository owner. It publishes to Docker Hub as `pyd4vinci/scrapling` and to GHCR using `ghcr.io/${{ github.repository_owner }}/scrapling`. [.github/workflows/docker-build.yml:3-26]()

For a merged pull request, the workflow uses the pull-request title as the candidate version; for a manual run, it uses the optional `inputs.version`. It emits a version output only when the chosen value begins with `v` followed by a digit. Docker Buildx builds for `linux/amd64` and `linux/arm64`. [.github/workflows/docker-build.yml:31-50]()

The workflow logs in to Docker Hub using `DOCKER_USERNAME` and `DOCKER_PASSWORD`, and to GHCR using `github.actor` and `GITHUB_TOKEN`. Docker metadata is generated for both image names, including branch and pull-request reference tags, semver tags when a version was resolved, and `latest` for the default branch. The build-and-push step uses GitHub Actions cache import and export and prints the resulting image digest. [.github/workflows/docker-build.yml:52-103]()

The release workflow and Docker workflow both use the merged pull-request title as their version source, but apply different validation: release requires a title beginning with `v`, while Docker emits a semver version output only for a value matching its `v`-and-digit check. [.github/workflows/release-and-publish.yml:36-47]() [.github/workflows/docker-build.yml:31-45]()

### MCP server distribution (`server.json`)

`server.json` declares the MCP server name `io.github.D4Vinci/Scrapling`, title `Scrapling MCP Server`, and version `0.5.1`. Its package list describes two registry entries, both using `stdio` transport and a fixed positional argument whose value hint is `mcp`. [server.json:1-18]() [server.json:24-48]()

| Registry entry | Package identifier | Runtime or transport metadata |
|---|---|---|
| PyPI | `scrapling` | Runtime hint `uvx`; fixed positional `mcp` argument; `stdio` transport. [server.json:18-34]() |
| OCI | `ghcr.io/d4vinci/scrapling` | Fixed positional `mcp` argument; `stdio` transport. [server.json:35-48]() |

Sources: [.github/workflows/release-and-publish.yml:1-74]() [.github/workflows/docker-build.yml:1-103]() [pyproject.toml:5-8]() [scrapling/__init__.py:1-3]() [server.json:1-50]()

## CI/CD Data Flow and Architecture

### Pipeline to code-entity mapping

The diagram maps workflow names and repository configuration files to the build, test, and distribution entities named in the provided files. The mapping represents workflow configuration and declared package metadata; it does not imply that every workflow is a prerequisite for every other workflow. [.github/workflows/tests.yml:108-124]() [.github/workflows/code-quality.yml:63-110]() [.github/workflows/release-and-publish.yml:48-74]() [.github/workflows/docker-build.yml:66-103]() [server.json:18-48]()

**Diagram: Workflow files to configured checks and distribution targets**

```mermaid
graph TD
    subgraph "GitHub_Actions"
        Tests[".github/workflows/tests.yml"]
        Quality[".github/workflows/code-quality.yml"]
        Release[".github/workflows/release-and-publish.yml"]
        Docker[".github/workflows/docker-build.yml"]
        Stale[".github/workflows/stale.yml"]
    end

    subgraph "Repository_Configuration"
        Tox["tox.ini"]
        PyProject["pyproject.toml"]
        Init["scrapling/__init__.py"]
        Server["server.json"]
    end

    subgraph "Checks_and_Builds"
        Pytest["pytest"]
        Bandit["Bandit"]
        Ruff["Ruff"]
        Vermin["Vermin"]
        Mypy["Mypy"]
        Pyright["Pyright"]
        Build["python3 -m build"]
    end

    subgraph "Distribution_Targets"
        PyPI["PyPI scrapling"]
        GitHubRelease["GitHub Release"]
        DockerHub["pyd4vinci/scrapling"]
        GHCR["ghcr.io/d4vinci/scrapling"]
        MCP["server.json MCP packages"]
    end

    Tests --> Tox
    Tox --> Pytest
    Quality --> Bandit
    Quality --> Ruff
    Quality --> Vermin
    Quality --> Mypy
    Quality --> Pyright
    Quality --> PyProject
    Release --> Build
    Release --> GitHubRelease
    Build --> PyPI
    Docker --> DockerHub
    Docker --> GHCR
    PyProject --> Build
    Init --> PyProject
    Server --> PyPI
    Server --> GHCR
```

Sources: [.github/workflows/tests.yml:108-124]() [tox.ini:9-23]() [.github/workflows/code-quality.yml:56-110]() [.github/workflows/release-and-publish.yml:48-74]() [.github/workflows/docker-build.yml:15-17]() [.github/workflows/docker-build.yml:66-103]() [pyproject.toml:5-8]() [scrapling/__init__.py:1-3]() [server.json:18-48]()

### Automated test partitioning

The `tests.yml` job invokes `tox`; `tox.ini` defines the three ordered pytest phases shown below. The diagram associates these phase names with their exact pytest marker selections and parallelization settings. [.github/workflows/tests.yml:119-124]() [tox.ini:17-23]()

**Diagram: `tox` phases and pytest selections**

```mermaid
graph LR
    Tox["tox"]
    Browser["pytest -m browser"]
    Asyncio["pytest -m asyncio and not browser"]
    Other["pytest -m not asyncio and not browser -n auto"]

    Tox --> Browser
    Browser --> Asyncio
    Asyncio --> Other
```

Sources: [.github/workflows/tests.yml:119-124]() [tox.ini:17-23]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/locales/ar/migrating-to-v0.5.md](docs/locales/ar/migrating-to-v0.5.md)
- [docs/locales/de/migrating-to-v0.5.md](docs/locales/de/migrating-to-v0.5.md)
- [docs/locales/es/migrating-to-v0.5.md](docs/locales/es/migrating-to-v0.5.md)
- [docs/locales/fr/migrating-to-v0.5.md](docs/locales/fr/migrating-to-v0.5.md)
- [docs/locales/ja/migrating-to-v0.5.md](docs/locales/ja/migrating-to-v0.5.md)
- [docs/locales/ko/cli/interactive-shell.md](docs/locales/ko/cli/interactive-shell.md)
- [docs/locales/ko/donate.md](docs/locales/ko/donate.md)
- [docs/locales/ko/migrating-to-v0.5.md](docs/locales/ko/migrating-to-v0.5.md)
- [docs/locales/pt-BR/migrating-to-v0.5.md](docs/locales/pt-BR/migrating-to-v0.5.md)
- [docs/locales/ru/cli/interactive-shell.md](docs/locales/ru/cli/interactive-shell.md)
- [docs/locales/ru/donate.md](docs/locales/ru/donate.md)
- [docs/locales/ru/migrating-to-v0.5.md](docs/locales/ru/migrating-to-v0.5.md)
- [docs/locales/zh/migrating-to-v0.5.md](docs/locales/zh/migrating-to-v0.5.md)
- [docs/migrating-to-v0.5.md](docs/migrating-to-v0.5.md)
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



This page documents Scrapling's documentation architecture, build pipeline, dependency management, configuration files, localized documentation setup under `docs/locales`, API reference generation via `mkdocstrings`, Read the Docs integration, and theme overrides.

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
| **`zensical`** | `>=0.0.70` | Primary orchestrator and theme wrapper [docs/requirements.txt:1-1]() |
| **`mkdocstrings`** | `>=1.0.6` | Core API documentation generator [docs/requirements.txt:2-2]() |
| **`mkdocstrings-python`** | `>=2.0.5` | Python AST parser and handler [docs/requirements.txt:3-3]() |
| **`griffe-inherited-docstrings`** | `>=1.1.3` | Parent class docstring inheritance plugin [docs/requirements.txt:4-4]() |
| **`griffe-runtime-objects`** | `>=0.3.1` | Runtime object inspection plugin [docs/requirements.txt:5-5]() |
| **`griffe-sphinx`** | `>=0.2.1` | Sphinx-style docstring format support [docs/requirements.txt:6-6]() |
| **`black`** | `>=26.1.0` | Code block formatter [docs/requirements.txt:7-7]() |
| **`pngquant`** | `-` | Lossy PNG compressor for documentation assets [docs/requirements.txt:8-8]() |

**Sources:**
- [docs/requirements.txt:1-8]()

## Configuration and Localized Documentation

Base configuration is defined in `zensical-base.yml`, which establishes site metadata, repository links, theme configurations (`docs/overrides`), dark/light palette features, and navigation tracking.

### Localization Structure

Scrapling supports multi-language documentation under `docs/locales/` with corresponding language configurations (e.g., `zensical.ko.yml`, `zensical.ru.yml`, `zensical.ja.yml`, `zensical.zh.yml`, `zensical.de.yml`, `zensical.fr.yml`, `zensical.pt-BR.yml`, `zensical.es.yml`, `zensical.ar.yml`). Alternate language mappings are declared within the base configuration under `extra.alternate`.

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

### Code Entity Space Bridge: Core Parsing & Responses

The following diagram bridges natural language documentation references to underlying parser and response modules within the `scrapling` package:

```mermaid
graph TD
    DocRefParser["Documentation Reference: Selectors & Responses"] --> SelectorClass["scrapling.parser.Selector"]
    DocRefParser --> CoreResponse["scrapling.core.Response"]
    
    SelectorClass -.-> ImplSel["scrapling/parser/"]
    CoreResponse -.-> ImplCore["scrapling/core.py"]
```

**Sources:**
- [zensical-base.yml:71-78]()

### Code Entity Space Bridge: Fetchers & Spiders

This second diagram bridges natural language documentation references for fetchers and spiders to their respective execution modules:

```mermaid
graph TD
    DocRefEngine["Documentation Reference: Fetchers & Spiders"] --> FetcherModules["Fetcher Classes:<br/>scrapling.fetchers.Fetcher<br/>scrapling.fetchers.AsyncFetcher<br/>scrapling.fetchers.StealthyFetcher"]
    DocRefEngine --> SpiderFramework["Spider Framework:<br/>scrapling.spiders.Spider<br/>scrapling.spiders.CrawlSpider"]
    
    FetcherModules -.-> ImplFetch["scrapling/fetchers/"]
    SpiderFramework -.-> ImplSpider["scrapling/spiders/"]
```

**Sources:**
- [zensical-base.yml:71-78]()

## Custom Overrides and Assets

Custom HTML templates, stylesheets, and assets are housed in `docs/overrides/` and `docs/assets/`.

### Custom Theme Components

- **Announcement Bar**: Configured via `docs/overrides/main.html` to inject sponsor banners (e.g., DataImpulse) [docs/overrides/main.html:3-7]().
- **Social Metadata**: Injects OpenGraph (`og:title`, `og:image`) and Twitter Card (`twitter:card`, `twitter:image`) metadata into the `extrahead` block [docs/overrides/main.html:17-52]().
- **Favicon & Logo**: Stored under `docs/assets/logo.png` and `docs/assets/favicon.ico` [zensical-base.yml:19-20]().
- **Custom CSS/JS**: Enhanced styling and language routing via `docs/stylesheets/extra.css` and `docs/assets/javascripts/language-links.js` [zensical-base.yml:13-16](), [docs/stylesheets/extra.css:1-62]().

**Sources:**
- [docs/overrides/main.html:1-52]()
- [docs/stylesheets/extra.css:1-62]()
- [zensical-base.yml:13-20]()

---

# Page: Contributing and Project Governance

# Contributing and Project Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/01-bug_report.yml](.github/ISSUE_TEMPLATE/01-bug_report.yml)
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
- [images/TWSC.png](images/TWSC.png)
- [images/cloro.jpg](images/cloro.jpg)
- [images/evomi.png](images/evomi.png)
- [includes/sponsors.html](includes/sponsors.html)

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
    "DeveloperEnvironment" --> "gitclone[devbranch]"
    "gitclone[devbranch]" --> "venv[.venv]"
    "venv[.venv]" --> "pipinstall[all]"
    "pipinstall[all]" --> "scraplinginstall"
    "scraplinginstall" --> "precommitinstall"
    "precommitinstall" --> "pytesttests[tox]"
    
    subgraph "QualityChecks"
        "pytesttests[tox]" --> "ruff_bandit_vermin"
        "pytesttests[tox]" --> "pyright_mypy"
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
    subgraph "FundingPlatforms"
        "GitHubSponsors" --> "SponsorshipTiers"
        "BuyMeACoffee" --> "SponsorshipTiers"
    end

    subgraph "CodeAndDocsAssets"
        "SerpApiImage[images/SerpApi.png]" --> "ProjectREADME_Docs"
        "EvomiImage[images/evomi.png]" --> "ProjectREADME_Docs"
        "TWSCImage[images/TWSC.png]" --> "ProjectREADME_Docs"
    end

    subgraph "Tiers"
        "SponsorshipTiers" --> "SilverTier[$100]"
        "SponsorshipTiers" --> "GoldTier[$200]"
        "SponsorshipTiers" --> "PlatinumTier[$300]"
    end

    "SilverTier[$100]" --> "ProjectREADME_Docs"
    "GoldTier[$200]" --> "ProjectREADME_Docs"
    "PlatinumTier[$300]" --> "ProjectREADME_Docs"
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
- [scrapling/core/_types.py](scrapling/core/_types.py)
- [scrapling/core/custom_types.py](scrapling/core/custom_types.py)
- [scrapling/core/storage.py](scrapling/core/storage.py)
- [scrapling/core/translator.py](scrapling/core/translator.py)
- [scrapling/parser.py](scrapling/parser.py)
- [scrapling/spiders/cache.py](scrapling/spiders/cache.py)
- [scrapling/spiders/checkpoint.py](scrapling/spiders/checkpoint.py)
- [scrapling/spiders/engine.py](scrapling/spiders/engine.py)
- [scrapling/spiders/result.py](scrapling/spiders/result.py)
- [scrapling/spiders/spider.py](scrapling/spiders/spider.py)
- [scrapling/spiders/throttle.py](scrapling/spiders/throttle.py)
- [tests/spiders/test_cache.py](tests/spiders/test_cache.py)
- [tests/spiders/test_cache_concurrent_writes.py](tests/spiders/test_cache_concurrent_writes.py)
- [tests/spiders/test_force_stop_checkpoint.py](tests/spiders/test_force_stop_checkpoint.py)
- [tests/spiders/test_throttle.py](tests/spiders/test_throttle.py)

</details>



This glossary defines key Scrapling terms and maps user-facing concepts to code entities. It focuses on the parsing and crawling workflow and on names visible in the provided source excerpts. [README.md:65-76]()

Sources: [README.md:65-76]()

## Core Concepts

### Adaptive Parsing

Adaptive parsing refers to tracking elements across changes to a page’s structure. `Selector` is the parser’s HTML wrapper; its constructor accepts an `adaptive` option and a storage backend, defaulting to `SQLiteStorageSystem`. The parser imports `SequenceMatcher`, but the provided source excerpt does not show where or how that algorithm is applied, so its precise role is not defined here. [scrapling/parser.py:4-5](), [scrapling/parser.py:37-45](), [scrapling/parser.py:77-105]()

Sources: [scrapling/parser.py:4-5](), [scrapling/parser.py:37-45](), [scrapling/parser.py:77-105]()

### Fetcher

A fetcher retrieves a page for parsing. The README’s example uses `Fetcher.get(...)` and then calls `css(...).getall()` on the returned page. Scrapling also describes browser-based fetching for JavaScript-rendered pages and interaction, alongside HTTP requests; the provided excerpts do not expose the fetcher class definitions or their internal call chain. [README.md:78-86](), [README.md:71-76]()

Sources: [README.md:71-86]()

### Selector

`Selector` is the main HTML wrapper in `scrapling/parser.py`. It accepts HTML content or an existing element root, stores URL and encoding information, and parses string or byte content with `lxml.html.HTMLParser`. Its constructor also accepts options for comment handling, large trees, adaptive behavior, and storage. The class deliberately wraps rather than inherits from `lxml.html.HtmlElement`. [scrapling/parser.py:7-17](), [scrapling/parser.py:77-127](), [scrapling/parser.py:128-168]()

Sources: [scrapling/parser.py:7-17](), [scrapling/parser.py:77-127](), [scrapling/parser.py:128-168]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code pointer |
|---|---|---|
| **Adaptive parsing** | Element tracking intended to accommodate changes to page structure; `Selector` exposes an `adaptive` constructor option and accepts a storage backend. | [scrapling/parser.py:92-105]() |
| **CSS** | A selector syntax supported by the parser; the module imports `cssselect` parsing helpers and a CSS-to-XPath translator. | [scrapling/parser.py:7-8](), [scrapling/parser.py:44-45]() |
| **XPath** | A query syntax supported by the parser; the module imports `XPath` and defines precompiled XPath expressions for element and text-node selection. | [scrapling/parser.py:9-16](), [scrapling/parser.py:69-74]() |
| **HTML parser** | The `lxml` parser configured by `Selector` to recover from malformed input, remove blank text, optionally remove comments, and support large trees. | [scrapling/parser.py:150-164]() |
| **Storage system** | The backend supplied to `Selector` for adaptive functionality; the constructor defaults to `SQLiteStorageSystem`. | [scrapling/parser.py:37-42](), [scrapling/parser.py:92-105]() |
| **Spider** | A crawling abstraction whose documented example defines `name`, `start_urls`, and an async `parse` method that extracts fields from a `Response`. | [README.md:88-100]() |
| **MCP** | Model Context Protocol, identified by the README as an interface for using Scrapling through an MCP server and AI agent. The provided excerpts do not show its implementation. | [README.md:69-76]() |

Sources: [scrapling/parser.py:7-16](), [scrapling/parser.py:37-45](), [scrapling/parser.py:69-74](), [scrapling/parser.py:92-105](), [scrapling/parser.py:150-164](), [README.md:69-100]()

---

## System Architecture Mapping

These diagrams connect common workflow descriptions to the code entities visible in the supplied excerpts. They show the documented public-level flow, not internal fetcher or spider implementation details.

### Fetch and Parse: User Workflow to Code Entities

A user fetches a page, receives a page object, and applies a CSS selection. The README documents the call sequence; `Selector` is the parser class that wraps HTML input. [README.md:78-86](), [scrapling/parser.py:77-105]()

```mermaid
flowchart LR
    User["User code"] --> Fetcher["Fetcher.get"]
    Fetcher --> Page["Fetched page"]
    Page --> CSS["css"]
    CSS --> Results["getall"]
    HTML["HTML content"] --> Selector["scrapling.parser.Selector"]
    Selector --> DOM["lxml HTML tree"]
```

Sources: [README.md:78-86](), [scrapling/parser.py:77-105](), [scrapling/parser.py:128-168]()

### Spider Extraction: Natural Language Workflow to Code Entities

The README’s spider example maps “crawl a starting page and extract fields” to `Spider`, `start_urls`, `parse`, `Response`, and `response.css(...)`. [README.md:88-100]()

```mermaid
flowchart TD
    Crawl["Crawl starting page"] --> Spider["Spider"]
    Spider --> StartURLs["start_urls"]
    StartURLs --> Parse["parse"]
    Parse --> Response["Response"]
    Response --> CSS["response.css"]
    CSS --> Items["Extracted fields"]
    Items --> Result["result.items"]
```

Sources: [README.md:88-100]()

---

## Domain Specific Logic

### Text and Attribute Handlers

The parser imports `TextHandler`, `TextHandlers`, and `AttributesHandler` from `scrapling.core.custom_types`, and uses them as types for cached text and attribute state on `Selector`. The provided excerpts identify these classes and their role in the parser’s state, but do not include their method implementations. [scrapling/parser.py:37-38](), [scrapling/parser.py:136-140]()

Sources: [scrapling/parser.py:37-38](), [scrapling/parser.py:136-140]()

### Selector Initialization and HTML Tree

`Selector` requires either HTML `content` or a `root`; it raises a `ValueError` if neither is supplied. For content, it accepts `str` or `bytes`, strips leading/trailing whitespace from strings, removes null bytes, and constructs an `lxml` HTML tree with the configured encoding and parser options. When a `root` is supplied, it wraps that element instead. [scrapling/parser.py:92-105](), [scrapling/parser.py:128-168]()

Sources: [scrapling/parser.py:92-105](), [scrapling/parser.py:128-168]()

### Selector Query Support

The parser imports `cssselect` helpers, XPath support, and Scrapling’s CSS-to-XPath translator. It also defines reusable XPath expressions for selecting descendant elements, elements with text, and text nodes. These module-level definitions support the parser’s selection machinery; method-level query behavior is outside the provided excerpt. [scrapling/parser.py:7-16](), [scrapling/parser.py:44-45](), [scrapling/parser.py:69-74]()

Sources: [scrapling/parser.py:7-16](), [scrapling/parser.py:44-45](), [scrapling/parser.py:69-74]()

### Adaptive Storage Configuration

The `Selector` constructor exposes `adaptive`, `storage`, and `storage_args` parameters. The default storage class is `SQLiteStorageSystem`; `_storage` can also be supplied internally. The parser defines `__DEFAULT_DB_FILE__` as a path named `elements_storage.db` beside `parser.py`, but the provided excerpt does not show how that constant is used. [scrapling/parser.py:39-47](), [scrapling/parser.py:92-105]()

Sources: [scrapling/parser.py:39-47](), [scrapling/parser.py:92-105]()