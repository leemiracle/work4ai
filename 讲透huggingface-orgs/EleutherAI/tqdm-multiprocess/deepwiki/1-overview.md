<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/tqdm-multiprocess · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to the **tqdm-multiprocess** library, explaining its purpose, architecture, and core mechanisms. The library solves the problem of displaying multiple `tqdm` progress bars across Python multiprocessing worker processes while maintaining clean, corruption-free console output and centralized logging.

For installation instructions and a quick start guide, see [Getting Started](#2). For detailed architectural explanations, see [Architecture](#5). For API documentation, see [API Reference](#4).

**Sources**: [README.md:1-8](), [setup.py:31]()

---

## What is tqdm-multiprocess?

**tqdm-multiprocess** is a Python library that extends the standard `multiprocessing.Pool` to support:

- Multiple `tqdm` progress bars across worker processes
- Clean, synchronized display of all progress bars in the main process
- Centralized logging from all worker processes to the main process root logger
- A shared global `tqdm` progress bar for aggregate tracking

The library prevents the console corruption that normally occurs when multiple processes attempt to write `tqdm` progress bars or log messages simultaneously.

**Sources**: [README.md:1-4](), [setup.py:31]()

---

## Core Problem Being Solved

### The Multiprocessing Output Corruption Problem

When using Python's `multiprocessing` module with `tqdm` progress bars or logging, multiple processes writing to the console simultaneously causes:

1. **Progress bar corruption**: Progress bars from different processes overwrite each other unpredictably
2. **Log message interleaving**: Log messages appear in the middle of progress bars
3. **Terminal state corruption**: The terminal display becomes garbled and difficult to read

### The tqdm-multiprocess Solution

This library solves these problems by:

1. **Centralized rendering**: All visual output (progress bars and logs) is rendered exclusively in the main process
2. **Queue-based IPC**: Worker processes send progress updates and log messages through dedicated queues
3. **Proxy pattern**: Worker processes use proxy objects (`MultiProcessTqdm`, `GlobalMultiProcessTqdm`) that serialize method calls into queue messages
4. **Event loop**: The main process continuously polls queues and updates actual `tqdm` instances

**Sources**: [README.md:1-8]()

---

## Key Components and Code Entities

The library consists of the following primary components:

| Component | Code Entity | Location | Purpose |
|-----------|-------------|----------|---------|
| **Pool Manager** | `TqdmMultiProcessPool` | [tqdm_multiprocess/std.py]() | Extends `multiprocessing.Pool` with tqdm and logging support |
| **Logger Setup** | `setup_logger_tqdm()` | [tqdm_multiprocess/logger.py]() | Configures logging to use `tqdm.write()` for output |
| **Tqdm Proxy** | `MultiProcessTqdm` | [tqdm_multiprocess/std.py]() | Proxy object that redirects worker tqdm calls to main process |
| **Global Tqdm Proxy** | `GlobalMultiProcessTqdm` | [tqdm_multiprocess/std.py]() | Proxy for shared global progress bar across workers |
| **Task Wrapper** | `task_wrapper()` | [tqdm_multiprocess/std.py]() | Wraps user task functions with proxy injection |
| **Queue Infrastructure** | `Manager.Queue` objects | Created in `TqdmMultiProcessPool.__init__()` | Three queues for tqdm, global tqdm, and logging messages |

**Sources**: [README.md:16-24](), [tqdm_multiprocess/__init__.py](), [tqdm_multiprocess/std.py](), [tqdm_multiprocess/logger.py]()

---

## System Architecture Overview

The following diagram shows the main components and their relationships in code entity terms:

```mermaid
graph TB
    subgraph UserCode["User Code Space"]
        UserScript["user_script.py"]
    end
    
    subgraph PublicAPI["Public API - tqdm_multiprocess/__init__.py"]
        TqdmMultiProcessPool["TqdmMultiProcessPool"]
        setup_logger_tqdm["setup_logger_tqdm()"]
    end
    
    subgraph CoreImpl["Core Implementation - tqdm_multiprocess/std.py"]
        PoolClass["TqdmMultiProcessPool class"]
        map_method["TqdmMultiProcessPool.map()"]
        task_wrapper["task_wrapper()"]
        MultiProcessTqdm["MultiProcessTqdm class"]
        GlobalMultiProcessTqdm["GlobalMultiProcessTqdm class"]
        get_multi_tqdm["get_multi_tqdm()"]
    end
    
    subgraph LoggingImpl["Logging Implementation - tqdm_multiprocess/logger.py"]
        setup_func["setup_logger_tqdm()"]
        TqdmLoggingFormatter["TqdmLoggingFormatter class"]
        ChildProcessHandler["ChildProcessHandler class"]
    end
    
    subgraph ProcessInfra["Process Infrastructure"]
        Pool["multiprocessing.Pool"]
        Manager["multiprocessing.Manager"]
        Queue["Manager.Queue instances"]
    end
    
    subgraph Workers["Worker Processes"]
        W1["Worker Process 1<br/>executes task_wrapper()"]
        W2["Worker Process 2<br/>executes task_wrapper()"]
        WN["Worker Process N<br/>executes task_wrapper()"]
    end
    
    UserScript -->|"imports"| TqdmMultiProcessPool
    UserScript -->|"imports"| setup_logger_tqdm
    
    TqdmMultiProcessPool -.->|"implemented by"| PoolClass
    setup_logger_tqdm -.->|"implemented by"| setup_func
    
    PoolClass -->|"creates"| Pool
    PoolClass -->|"creates"| Manager
    PoolClass -->|"defines"| map_method
    
    Manager -->|"creates"| Queue
    
    map_method -->|"calls Pool.apply_async()"| task_wrapper
    
    Pool -->|"spawns"| W1
    Pool -->|"spawns"| W2
    Pool -->|"spawns"| WN
    
    task_wrapper -->|"calls"| get_multi_tqdm
    get_multi_tqdm -->|"returns instance of"| MultiProcessTqdm
    task_wrapper -->|"creates instance of"| GlobalMultiProcessTqdm
    
    W1 & W2 & WN -->|"use"| MultiProcessTqdm
    W1 & W2 & WN -->|"use"| GlobalMultiProcessTqdm
    W1 & W2 & WN -->|"use"| ChildProcessHandler
    
    MultiProcessTqdm -.->|"sends to"| Queue
    GlobalMultiProcessTqdm -.->|"sends to"| Queue
    ChildProcessHandler -.->|"sends to"| Queue
```

**Sources**: [tqdm_multiprocess/__init__.py](), [tqdm_multiprocess/std.py](), [tqdm_multiprocess/logger.py](), [README.md:16-24]()

---

## Process and Queue Architecture

The following diagram shows the runtime process architecture and queue communication:

```mermaid
graph TB
    subgraph MainProcess["Main Process"]
        main_script["main_script.py execution"]
        pool_instance["TqdmMultiProcessPool instance"]
        event_loop["event loop in map() method"]
        
        subgraph Queues["Manager.Queue objects"]
            tqdm_queue["tqdm_queue"]
            global_tqdm_queue["global_tqdm_queue"]
            logging_queue["logging_queue"]
        end
        
        subgraph TqdmInstances["Actual tqdm instances"]
            worker_tqdm_1["tqdm for Worker 1"]
            worker_tqdm_2["tqdm for Worker 2"]
            worker_tqdm_n["tqdm for Worker N"]
            global_tqdm_inst["global_tqdm instance"]
        end
        
        root_logger["root logger"]
        console["Console stdout"]
    end
    
    subgraph WorkerProcs["Worker Processes"]
        subgraph Worker1["Worker 1"]
            w1_task["task_wrapper() execution"]
            w1_proxy["MultiProcessTqdm proxies"]
            w1_global["GlobalMultiProcessTqdm proxy"]
            w1_logger["ChildProcessHandler"]
        end
        
        subgraph Worker2["Worker 2"]
            w2_task["task_wrapper() execution"]
            w2_proxy["MultiProcessTqdm proxies"]
            w2_global["GlobalMultiProcessTqdm proxy"]
            w2_logger["ChildProcessHandler"]
        end
        
        subgraph WorkerN["Worker N"]
            wn_task["task_wrapper() execution"]
            wn_proxy["MultiProcessTqdm proxies"]
            wn_global["GlobalMultiProcessTqdm proxy"]
            wn_logger["ChildProcessHandler"]
        end
    end
    
    main_script -->|"creates"| pool_instance
    pool_instance -->|"spawns via multiprocessing.Pool"| Worker1
    pool_instance -->|"spawns via multiprocessing.Pool"| Worker2
    pool_instance -->|"spawns via multiprocessing.Pool"| WorkerN
    pool_instance -->|"runs"| event_loop
    
    w1_proxy -.->|"put() messages"| tqdm_queue
    w2_proxy -.->|"put() messages"| tqdm_queue
    wn_proxy -.->|"put() messages"| tqdm_queue
    
    w1_global -.->|"put() messages"| global_tqdm_queue
    w2_global -.->|"put() messages"| global_tqdm_queue
    wn_global -.->|"put() messages"| global_tqdm_queue
    
    w1_logger -.->|"put() messages"| logging_queue
    w2_logger -.->|"put() messages"| logging_queue
    wn_logger -.->|"put() messages"| logging_queue
    
    event_loop -->|"get_nowait() poll"| tqdm_queue
    event_loop -->|"get_nowait() poll"| global_tqdm_queue
    event_loop -->|"get_nowait() poll"| logging_queue
    
    tqdm_queue -->|"updates"| worker_tqdm_1
    tqdm_queue -->|"updates"| worker_tqdm_2
    tqdm_queue -->|"updates"| worker_tqdm_n
    
    global_tqdm_queue -->|"updates"| global_tqdm_inst
    
    logging_queue -->|"forwards to"| root_logger
    
    worker_tqdm_1 & worker_tqdm_2 & worker_tqdm_n & global_tqdm_inst -->|"render via tqdm"| console
    root_logger -->|"tqdm.write()"| console
```

**Sources**: [tqdm_multiprocess/std.py:66-169](), [README.md:16-24]()

---

## How It Works: Simplified Flow

### Initialization Phase

1. User calls `setup_logger_tqdm(logfile_path)` to configure logging with `tqdm.write()` [tqdm_multiprocess/logger.py]()
2. User creates `TqdmMultiProcessPool(process_count)` instance [tqdm_multiprocess/std.py]()
3. `TqdmMultiProcessPool.__init__()` creates:
   - `multiprocessing.Manager()` instance
   - Three `Manager.Queue()` objects: `tqdm_queue`, `global_tqdm_queue`, `logging_queue`
   - `multiprocessing.Pool` with specified process count

### Task Execution Phase

4. User calls `pool.map(global_tqdm, tasks, error_callback, done_callback)` [tqdm_multiprocess/std.py]()
5. For each task, `map()` calls `Pool.apply_async(task_wrapper, ...)` to schedule execution
6. `task_wrapper()` executes in worker process and:
   - Creates `tqdm_func` partial using `get_multi_tqdm()` to return `MultiProcessTqdm` proxies
   - Creates `GlobalMultiProcessTqdm` proxy for global progress
   - Injects these into user's task function call
7. User's task function executes, calling methods on proxy objects (e.g., `tqdm_func()`, `progress.update()`, `global_tqdm.update()`)
8. Proxy objects serialize method calls and send messages via `Queue.put()` to respective queues

### Display Phase (Concurrent with Execution)

9. Main process event loop continuously polls all three queues using `Queue.get_nowait()`
10. Messages from `tqdm_queue` update corresponding worker-specific `tqdm` instances
11. Messages from `global_tqdm_queue` update the shared global `tqdm` instance
12. Messages from `logging_queue` forward log records to the root logger
13. All `tqdm` instances render to console via `tqdm`'s display mechanism
14. All log messages write via `tqdm.write()` to avoid corrupting progress bars

### Completion Phase

15. When all tasks complete, `map()` returns list of results
16. All `tqdm` instances are closed
17. Pool is ready for reuse or shutdown

**Sources**: [README.md:16-98](), [tqdm_multiprocess/std.py:66-169]()

---

## Key Dependencies

The library depends on the following external packages:

| Dependency | Purpose | Version Requirement |
|------------|---------|---------------------|
| **tqdm** | Progress bar display and `tqdm.write()` for logging | Not specified |
| **colorama** | Cross-platform colored terminal output | Not specified |
| **multiprocessing** | Standard library - process spawning and IPC | Python 3.6+ |
| **logging** | Standard library - logging infrastructure | Python 3.6+ |

**Sources**: [setup.py:24](), [setup.py:41]()

---

## Important Limitations

### Current Limitations

1. **No iterator support**: `tqdm(iterator)` syntax is not supported. Users must initialize with `total=N` and call `update()` manually [README.md:6]()

2. **Queue flooding**: Default Python `multiprocessing.Queue` has performance limits. Users must update progress bars infrequently to avoid flooding the main process [README.md:8]()

3. **Manual update required**: All progress tracking must use explicit `progress.update()` calls rather than automatic iteration tracking

### Design Constraints

The queue-based architecture introduces latency between worker progress updates and main process display updates. High-frequency updates can saturate queue bandwidth and degrade performance.

**Sources**: [README.md:6-8]()

---

## Package Structure

The package is organized as follows:

```
tqdm_multiprocess/
├── __init__.py          # Public API exports: TqdmMultiProcessPool, setup_logger_tqdm
├── std.py              # Core implementation: TqdmMultiProcessPool, proxy classes
└── logger.py           # Logging configuration: setup_logger_tqdm, handlers, formatters

examples/
├── __init__.py
└── basic_example.py    # Complete working example demonstrating usage
```

**Sources**: [setup.py:44-45](), [tqdm_multiprocess/__init__.py](), [README.md:26-98]()

---

## Next Steps

To begin using tqdm-multiprocess:

- **Installation**: See [Installation](#2.1) for pip installation instructions
- **Quick Start**: See [Quick Start Example](#2.2) for a complete working example
- **Core Concepts**: See [Core Concepts](#3) for detailed explanations of key abstractions
- **API Reference**: See [API Reference](#4) for complete method and parameter documentation

**Sources**: [README.md:10-98]()

---

