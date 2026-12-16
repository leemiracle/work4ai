<!-- source: DeepWiki mcp.deepwiki.com · repo unclecode/crawl4ai · page 3 Browser Management · fetched 2026-11-17 -->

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

