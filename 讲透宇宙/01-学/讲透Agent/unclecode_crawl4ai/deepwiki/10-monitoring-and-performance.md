<!-- source: DeepWiki mcp.deepwiki.com · repo unclecode/crawl4ai · page 10 Monitoring and Performance · fetched 2026-11-13 -->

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

