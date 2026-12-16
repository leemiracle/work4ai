<!-- source: DeepWiki mcp.deepwiki.com · repo unclecode/crawl4ai · page 6 Multi-URL Crawling · fetched 2026-11-13 -->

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

