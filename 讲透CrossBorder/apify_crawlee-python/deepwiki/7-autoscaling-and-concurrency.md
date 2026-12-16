<!-- source: DeepWiki mcp.deepwiki.com · repo apify/crawlee-python · page 7 Autoscaling and Concurrency · fetched 2026-11-17 -->

# Autoscaling and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/scaling_crawlers.mdx](docs/guides/scaling_crawlers.mdx)
- [src/crawlee/_autoscaling/autoscaled_pool.py](src/crawlee/_autoscaling/autoscaled_pool.py)
- [src/crawlee/_utils/context.py](src/crawlee/_utils/context.py)
- [src/crawlee/_utils/recurring_task.py](src/crawlee/_utils/recurring_task.py)
- [tests/unit/_autoscaling/test_autoscaled_pool.py](tests/unit/_autoscaling/test_autoscaled_pool.py)
- [tests/unit/_utils/test_recurring_task.py](tests/unit/_utils/test_recurring_task.py)

</details>



## Purpose and Scope

This document describes Crawlee's autoscaling and concurrency management system, which dynamically adjusts the number of concurrent tasks based on system resources and configuration. The autoscaling system is implemented through the `AutoscaledPool` class and related components in the execution layer.

For information about the crawler lifecycle and request processing, see [Request System](#3). For storage and queue management, see [Storage System](#4).

---

## Overview

Crawlee's autoscaling system automatically manages the number of concurrent tasks (request handlers) running at any given time. Instead of manually setting a fixed concurrency level, the system monitors available system resources (CPU, memory) and adjusts concurrency dynamically to optimize throughput while preventing system overload.

### Key Benefits

- **Adaptive resource utilization**: Scales up when resources are available, scales down when constrained
- **Prevents system overload**: Monitors CPU and memory to avoid crashes
- **Maximizes throughput**: Automatically finds optimal concurrency for the current workload
- **Configurable limits**: Allows setting minimum and maximum concurrency bounds

---

## Architecture

### Component Overview

```mermaid
graph TB
    subgraph "BasicCrawler Integration"
        BC[BasicCrawler]
        RF["__run_task_function()"]
        IF["__is_task_ready_function()"]
        FF["__is_finished_function()"]
    end
    
    subgraph "AutoscaledPool Core"
        ASP[AutoscaledPool<br/>━━━━━━━━<br/>Task orchestrator<br/>Concurrency manager]
        CS[ConcurrencySettings<br/>━━━━━━━━<br/>desired_concurrency<br/>min_concurrency<br/>max_concurrency]
    end
    
    subgraph "System Monitoring"
        SS[SystemStatus<br/>━━━━━━━━<br/>Resource monitor<br/>Scale decisions]
        SNAP[Snapshotter<br/>━━━━━━━━<br/>CPU sampling<br/>Memory tracking]
    end
    
    subgraph "Task Execution"
        TF[run_task_function]
        RQ[(RequestQueue)]
        Handler[Request Handler]
    end
    
    BC -->|creates| ASP
    BC -->|provides callbacks| RF
    BC -->|provides callbacks| IF
    BC -->|provides callbacks| FF
    
    ASP -->|uses| CS
    ASP -->|queries| SS
    ASP -->|calls| RF
    ASP -->|calls| IF
    ASP -->|calls| FF
    
    SS -->|monitors via| SNAP
    
    RF -->|fetches from| RQ
    RF -->|executes| Handler
    
    ASP -.scales based on.-> SS
    
    style ASP fill:#e1f5ff,stroke:#333,stroke-width:3px
    style SS fill:#fff4e1,stroke:#333,stroke-width:2px
    style BC fill:#e8f5e9,stroke:#333,stroke-width:2px
```

**Diagram 1: AutoscaledPool Component Architecture**

This diagram shows how the autoscaling components integrate with `BasicCrawler`. The `AutoscaledPool` orchestrates task execution while `SystemStatus` monitors resources through `Snapshotter`.

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:27]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:465-472]()

---

## Core Components

### AutoscaledPool

The `AutoscaledPool` class is the central component responsible for managing concurrent task execution. It maintains a pool of running tasks and dynamically adjusts their count based on system status and configuration. For details, see [AutoscaledPool](#7.1).

**Location:** Imported from `crawlee._autoscaling` [src/crawlee/_autoscaling/autoscaled_pool.py:15]()

**Key Responsibilities:**
- Execute tasks concurrently within configured limits [src/crawlee/_autoscaling/autoscaled_pool.py:40-45]()
- Monitor system resources via `SystemStatus` [src/crawlee/_autoscaling/autoscaled_pool.py:91]()
- Scale concurrency up or down based on resource availability [src/crawlee/_autoscaling/autoscaled_pool.py:101]()
- Coordinate task lifecycle (creation, execution, completion) [src/crawlee/_autoscaling/autoscaled_pool.py:122-155]()
- Handle task queuing when at capacity

**Initialization in BasicCrawler:**

```python
# From src/crawlee/crawlers/_basic/_basic_crawler.py:465-472
self._autoscaled_pool = AutoscaledPool(
    system_status=SystemStatus(self._snapshotter),
    concurrency_settings=concurrency_settings,
    is_finished_function=self.__is_finished_function,
    is_task_ready_function=self.__is_task_ready_function,
    run_task_function=self.__run_task_function,
)
```

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:465-472]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:752]()
- [src/crawlee/_autoscaling/autoscaled_pool.py:15]()
- [src/crawlee/_autoscaling/autoscaled_pool.py:40-45]()
- [src/crawlee/_autoscaling/autoscaled_pool.py:91]()
- [src/crawlee/_autoscaling/autoscaled_pool.py:101]()
- [src/crawlee/_autoscaling/autoscaled_pool.py:122-155]()

### ConcurrencySettings

The `ConcurrencySettings` type (imported from `crawlee._types`) configures the boundaries and targets for concurrent task execution.

**Configuration Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `desired_concurrency` | `int` | Target concurrency level the pool aims to maintain | Varies by crawler |
| `min_concurrency` | `int` | Minimum concurrent tasks (lower bound) | Configuration-dependent |
| `max_concurrency` | `int` | Maximum concurrent tasks (upper bound) | Configuration-dependent |
| `max_tasks_per_minute` | `int` | Maximum tasks processed per minute | `Infinity` |

**Default Behavior:**
- HTTP-based crawlers: No default restrictions (scales based on system resources)
- Browser-based crawlers (Playwright): Default `desired_concurrency=1` due to browser resource requirements

**Example Usage:**

```python
# From tests showing various concurrency configurations
crawler = ParselCrawler(
    concurrency_settings=ConcurrencySettings(
        desired_concurrency=1,
        max_concurrency=1,
    )
)
```

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:160-161]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:328]()
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py:201-203]()
- [tests/unit/crawlers/_parsel/test_parsel_crawler.py:106]()
- [src/crawlee/_autoscaling/autoscaled_pool.py:95-98]()

### SystemStatus

The `SystemStatus` class monitors system resource usage (CPU, memory) to inform scaling decisions. It uses `Snapshotter` to collect resource metrics and determines whether the system can handle more concurrent tasks or needs to scale down. For details, see [System Monitoring](#7.2).

**Location:** Imported from `crawlee._autoscaling` [src/crawlee/_autoscaling/autoscaled_pool.py:19]()

**Responsibilities:**
- Monitor CPU utilization
- Track memory consumption
- Provide scaling recommendations (scale up, maintain, scale down)
- Prevent system overload

**Integration:**

```python
# From src/crawlee/crawlers/_basic/_basic_crawler.py:467
system_status=SystemStatus(self._snapshotter)
```

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:27]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:467]()
- [src/crawlee/_autoscaling/autoscaled_pool.py:19]()

### Snapshotter

The `Snapshotter` class performs periodic sampling of system resources to provide data for `SystemStatus`. It tracks CPU and memory metrics over time windows. For details, see [System Monitoring](#7.2).

**Location:** Created from configuration in `BasicCrawler`

**Initialization:**

```python
# From src/crawlee/crawlers/_basic/_basic_crawler.py:465
self._snapshotter = Snapshotter.from_config(config)
```

The `Snapshotter` is also registered as a context manager that the crawler enters during its lifecycle:

```python
# From src/crawlee/crawlers/_basic/_basic_crawler.py:738
self._snapshotter,
```

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:465]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:738]()

---

## Task Execution Flow

### Request Processing with Autoscaling

```mermaid
sequenceDiagram
    participant BC as BasicCrawler
    participant ASP as AutoscaledPool
    participant SS as SystemStatus
    participant TF as __run_task_function
    participant RQ as RequestQueue
    participant Handler as Request Handler
    
    BC->>ASP: run()
    
    loop Until finished
        ASP->>ASP: Check is_finished_function()
        ASP->>ASP: Check is_task_ready_function()
        
        ASP->>SS: getCurrentStatus()
        SS-->>ASP: Resource metrics
        
        alt Resources available & below max_concurrency
            ASP->>ASP: Scale up (create new task)
        else Resources constrained or at max
            ASP->>ASP: Maintain current level
        end
        
        ASP->>TF: Execute task
        TF->>RQ: fetch_next_request()
        RQ-->>TF: Request
        
        TF->>Handler: Process request
        Handler-->>TF: Complete
        
        TF-->>ASP: Task complete
        
        ASP->>ASP: Update active task count
    end
    
    ASP-->>BC: All tasks complete
```

**Diagram 2: Autoscaled Request Processing Sequence**

This sequence diagram illustrates how `AutoscaledPool` coordinates task execution, checking system status and managing concurrency dynamically.

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:752]()

### Callback Functions

The `AutoscaledPool` uses three callback functions provided by `BasicCrawler` to coordinate task execution:

#### run_task_function

**Purpose:** Execute a single task (process one request)

**Implementation:** `BasicCrawler.__run_task_function`

This function:
1. Fetches the next request from the request manager
2. Executes the request handler
3. Handles errors and retries
4. Updates statistics

#### is_task_ready_function

**Purpose:** Determine if a new task can be started

**Implementation:** `BasicCrawler.__is_task_ready_function`

Checks:
- Are there pending requests in the queue?
- Has `max_requests_per_crawl` been reached?
- Is the crawler stopping?

#### is_finished_function

**Purpose:** Determine if the crawl is complete

**Implementation:** `BasicCrawler.__is_finished_function`

Returns true when:
- No pending requests remain
- All active tasks have completed
- OR `max_requests_per_crawl` limit reached
- OR crawler stop was called

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:469-471]()

---

## Concurrency Configuration

### Configuring ConcurrencySettings

#### Method 1: Pass to Crawler Constructor

```python
from crawlee import ConcurrencySettings
from crawlee.crawlers import BeautifulSoupCrawler

crawler = BeautifulSoupCrawler(
    concurrency_settings=ConcurrencySettings(
        desired_concurrency=10,
        min_concurrency=5,
        max_concurrency=20
    )
)
```

#### Method 2: Use Crawler Defaults

Different crawler types have different default concurrency behaviors:

**HTTP-based crawlers** (BeautifulSoupCrawler, ParselCrawler, HttpCrawler):
- No explicit default concurrency settings
- AutoscaledPool scales based on system resources
- Generally allows higher concurrency due to lower resource requirements

**Browser-based crawlers** (PlaywrightCrawler):
- Default `desired_concurrency=1`
- Browser instances consume significant memory and CPU
- More conservative scaling to prevent system overload

```python
# From src/crawlee/crawlers/_playwright/_playwright_crawler.py:201-203
if 'concurrency_settings' not in kwargs or kwargs['concurrency_settings'] is None:
    kwargs['concurrency_settings'] = ConcurrencySettings(desired_concurrency=1)
```

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:160-161]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:280]()
- [src/crawlee/crawlers/_playwright/_playwright_crawler.py:201-203]()

### Concurrency and max_requests_per_crawl

The `max_requests_per_crawl` parameter limits the total number of requests processed, working in conjunction with concurrency settings:

```python
crawler = BeautifulSoupCrawler(
    concurrency_settings=ConcurrencySettings(max_concurrency=1),
    max_requests_per_crawl=3
)
```

**Interaction:**
- `max_concurrency` controls how many requests run simultaneously
- `max_requests_per_crawl` stops the crawler after processing N requests total
- Due to concurrency, the actual requests processed may slightly exceed `max_requests_per_crawl`

**Example from tests:**

```python
# From tests/unit/crawlers/_parsel/test_parsel_crawler.py:104-121
crawler = ParselCrawler(
    concurrency_settings=ConcurrencySettings(desired_concurrency=1, max_concurrency=1),
    max_requests_per_crawl=3,
)
# Only 3 out of 5 possible requests are processed
```

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:135-138]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:523-531]()
- [tests/unit/crawlers/_parsel/test_parsel_crawler.py:104-121]()

---

## Autoscaling Lifecycle

### Crawler Lifecycle Integration

```mermaid
stateDiagram-v2
    [*] --> Initialization
    
    Initialization --> ContextManagers: Enter context managers
    note right of ContextManagers
        - Snapshotter.__aenter__()
        - Statistics.__aenter__()
        - SessionPool.__aenter__()
    end note
    
    ContextManagers --> PoolRun: AutoscaledPool.run()
    
    state PoolRun {
        [*] --> CheckFinished
        
        CheckFinished --> Finished: is_finished_function() == True
        CheckFinished --> CheckReady: is_finished_function() == False
        
        CheckReady --> Wait: is_task_ready_function() == False
        CheckReady --> CheckSystem: is_task_ready_function() == True
        
        CheckSystem --> ScaleDecision: Query SystemStatus
        
        ScaleDecision --> ScaleUp: Resources available,<br/>below max_concurrency
        ScaleDecision --> Maintain: At limits or<br/>resources constrained
        
        ScaleUp --> ExecuteTask: Create new task
        Maintain --> ExecuteTask: Use existing capacity
        
        ExecuteTask --> CheckFinished: Task completes
        
        Wait --> CheckFinished: Delay
    }
    
    PoolRun --> EmitPersist: Emit PERSIST_STATE event
    EmitPersist --> ExitContexts: Exit context managers
    ExitContexts --> [*]
    
    note left of EmitPersist
        Allow components to
        persist state before
        shutdown
    end note
```

**Diagram 3: Autoscaling Lifecycle State Machine**

This state diagram shows how `AutoscaledPool` integrates into the crawler lifecycle, from initialization through shutdown.

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:729-756]()

### Context Manager Integration

The `AutoscaledPool` lifecycle is managed through async context managers in the crawler's `_run_crawler` method:

```python
# From src/crawlee/crawlers/_basic/_basic_crawler.py:734-752
contexts_to_enter = [
    cm
    for cm in (
        event_manager,
        self._snapshotter,
        self._statistics,
        self._session_pool if self._use_session_pool else None,
        self._http_client,
        self._crawler_state_rec_task,
        *self._additional_context_managers,
    )
    if cm and getattr(cm, 'active', False) is False
]

async with AsyncExitStack() as exit_stack:
    for context in contexts_to_enter:
        await exit_stack.enter_async_context(context)

    await self._autoscaled_pool.run()
```

**Key Points:**
- `Snapshotter` is entered as a context manager before the pool runs
- This ensures resource monitoring is active throughout the crawl
- All context managers are properly exited even if errors occur
- The pool's `run()` method blocks until all tasks complete

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:729-756]()

---

## Recurring Task Management

The crawler uses `RecurringTask` to periodically log crawler status during execution. For details, see [Event System](#7.3).

```python
# From src/crawlee/crawlers/_basic/_basic_crawler.py:473-475
self._crawler_state_rec_task = RecurringTask(
    func=self._crawler_state_task, delay=status_message_logging_interval
)
```

### RecurringTask Implementation

```mermaid
graph LR
    RT[RecurringTask] -->|start| CreateTask["asyncio.create_task()"]
    CreateTask --> Loop[Infinite Loop]
    Loop --> Execute["Execute func()"]
    Execute --> Sleep["asyncio.sleep(delay)"]
    Sleep --> Loop
    
    RT -->|stop| Cancel["task.cancel()"]
    Cancel --> Gather["await asyncio.gather()"]
    
    style RT fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Diagram 4: RecurringTask Execution Pattern**

The `RecurringTask` class provides a reusable pattern for periodic execution:

**Key Features:**
- Wraps a function to execute repeatedly with a fixed delay [src/crawlee/_utils/recurring_task.py:30-31]()
- Supports both sync and async functions [src/crawlee/_utils/recurring_task.py:55-56]()
- Context manager protocol for lifecycle management [src/crawlee/_utils/recurring_task.py:34-44]()
- Proper cancellation handling [src/crawlee/_utils/recurring_task.py:67-72]()

**Implementation highlights:**

```python
# From src/crawlee/_utils/recurring_task.py:44-54
async def _wrapper(self) -> None:
    sleep_time_secs = self.delay.total_seconds()
    while True:
        await self.func() if inspect.iscoroutinefunction(self.func) else self.func()
            except Exception:
                logger.exception('Recurring task `%s` failed; it will run again after the delay.', self._func_name)
        await asyncio.sleep(sleep_time_secs)
```

**Sources:**
- [src/crawlee/_utils/recurring_task.py:17-65]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:473-475]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:742]()
- [src/crawlee/_utils/recurring_task.py:30-31]()
- [src/crawlee/_utils/recurring_task.py:34-44]()
- [src/crawlee/_utils/recurring_task.py:55-56]()
- [src/crawlee/_utils/recurring_task.py:67-72]()

---

## System Resource Monitoring

### Snapshotter Configuration

The `Snapshotter` is created from the crawler's configuration:

```python
# From src/crawlee/crawlers/_basic/_basic_crawler.py:465
self._snapshotter = Snapshotter.from_config(config)
```

**Configuration Source:**
The `config` object is obtained from the service locator:

```python
# From src/crawlee/crawlers/_basic/_basic_crawler.py:366
config = self._service_locator.get_configuration()
```

**Purpose:**
- Sample CPU usage at regular intervals
- Track memory consumption trends
- Provide historical data for scaling decisions
- Enable `SystemStatus` to make informed recommendations

**Integration Flow:**

```mermaid
graph TD
    Config[Configuration] -->|from_config| Snapshotter
    Snapshotter -->|passed to| SystemStatus
    SystemStatus -->|queries| Snapshotter
    Snapshotter -->|provides| Metrics["CPU & Memory Metrics"]
    SystemStatus -->|uses metrics| ScaleDecision["Scaling Decision"]
    ScaleDecision -->|informs| AutoscaledPool
    
    style Snapshotter fill:#fff4e1,stroke:#333,stroke-width:2px
    style SystemStatus fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Diagram 5: Resource Monitoring Flow**

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:366]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:465]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:467]()

---

## Practical Examples

### Example 1: Low Concurrency for Browser Crawling

Browser-based crawling with strict concurrency limits to conserve memory:

```python
from crawlee import ConcurrencySettings
from crawlee.crawlers import PlaywrightCrawler

crawler = PlaywrightCrawler(
    concurrency_settings=ConcurrencySettings(
        desired_concurrency=1,
        max_concurrency=1
    )
)
```

**Use Case:** Prevents multiple browser instances from overwhelming system resources.

**Sources:**
- [tests/unit/crawlers/_playwright/test_playwright_crawler.py:335-339]()

### Example 2: High Concurrency for HTTP Crawling

HTTP-based crawling with higher concurrency for throughput:

```python
from crawlee import ConcurrencySettings
from crawlee.crawlers import HttpCrawler

crawler = HttpCrawler(
    concurrency_settings=ConcurrencySettings(
        desired_concurrency=10,
        max_concurrency=20
    )
)
```

**Use Case:** Maximizes throughput for lightweight HTTP requests without browser overhead.

### Example 3: Testing with Fixed Concurrency

Testing scenarios often use `max_concurrency=1` to ensure deterministic execution:

```python
from crawlee import ConcurrencySettings
from crawlee.crawlers import ParselCrawler

crawler = ParselCrawler(
    concurrency_settings=ConcurrencySettings(
        desired_concurrency=1,
        max_concurrency=1
    ),
    max_requests_per_crawl=3
)
```

**Use Case:** Ensures requests are processed sequentially for accurate test assertions.

**Sources:**
- [tests/unit/crawlers/_parsel/test_parsel_crawler.py:104-109]()
- [tests/unit/crawlers/_beautifulsoup/test_beautifulsoup_crawler.py:84-88]()
- [tests/unit/crawlers/_http/test_http_crawler.py:383-385]()

---

## Summary

### Component Responsibilities

| Component | Responsibility | Key Methods/Properties |
|-----------|---------------|------------------------|
| `AutoscaledPool` | Task orchestration, concurrency management | `run()`, callbacks |
| `ConcurrencySettings` | Configuration bounds | `desired_concurrency`, `min_concurrency`, `max_concurrency`, `max_tasks_per_minute` |
| `SystemStatus` | Resource monitoring, scaling decisions | Status queries |
| `Snapshotter` | Resource metric collection | `from_config()`, sampling |
| `RecurringTask` | Periodic execution | `start()`, `stop()` |

### Integration Points

1. **BasicCrawler Construction** ([src/crawlee/crawlers/_basic/_basic_crawler.py:465-472]())
   - Creates `Snapshotter` from configuration
   - Instantiates `AutoscaledPool` with system status and callbacks
   - Registers recurring tasks for status logging

2. **Crawler Execution** ([src/crawlee/crawlers/_basic/_basic_crawler.py:752]())
   - Enters context managers (including `Snapshotter`)
   - Calls `AutoscaledPool.run()` to begin task orchestration
   - Waits for completion or cancellation

3. **Task Processing** (via callback functions)
   - `run_task_function`: Fetches and processes individual requests
   - `is_task_ready_function`: Checks if new tasks can be started
   - `is_finished_function`: Determines crawl completion

**Sources:**
- [src/crawlee/crawlers/_basic/_basic_crawler.py:27]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:465-475]()
- [src/crawlee/crawlers/_basic/_basic_crawler.py:729-756]()

---

