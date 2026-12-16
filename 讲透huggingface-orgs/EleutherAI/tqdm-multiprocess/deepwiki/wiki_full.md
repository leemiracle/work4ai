# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/basic_example.py](examples/basic_example.py)
- [setup.py](setup.py)

</details>



This page guides you through installing tqdm-multiprocess and running your first multiprocess program with progress bars and logging. It covers the prerequisites, installation steps, and a minimal working example that demonstrates the core workflow. For detailed explanations of the underlying architecture and advanced usage patterns, see [Core Concepts](#3) and [Advanced Topics](#6).

---

## 2.1 Installation

### Prerequisites

tqdm-multiprocess requires **Python 3.6 or higher** as specified in [setup.py:41]().

### Installing via pip

Install tqdm-multiprocess from PyPI using pip:

```bash
pip install tqdm-multiprocess
```

This command installs the package along with its required dependencies.

### Dependencies

The package has two runtime dependencies declared in [setup.py:24]():

| Dependency | Purpose | Version Requirement |
|------------|---------|---------------------|
| `tqdm` | Provides the core progress bar functionality | Latest compatible |
| `colorama` | Enables colored log output on Windows and other platforms | Latest compatible |

The installation process automatically resolves and installs these dependencies.

### Dependency Structure

```mermaid
graph TB
    User["User Application"]
    TMP["tqdm_multiprocess<br/>(main package)"]
    Tqdm["tqdm<br/>(progress bars)"]
    Colorama["colorama<br/>(colored output)"]
    Multiprocessing["multiprocessing<br/>(stdlib)"]
    Logging["logging<br/>(stdlib)"]
    
    User -->|"imports"| TMP
    TMP -->|"requires"| Tqdm
    TMP -->|"requires"| Colorama
    TMP -->|"uses"| Multiprocessing
    TMP -->|"uses"| Logging
    
    style TMP fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Dependency Installation Flow**: The user installs `tqdm-multiprocess`, which automatically pulls in `tqdm` and `colorama` as defined in the `install_requires` list in setup.py. The package also uses standard library modules `multiprocessing` and `logging` which require no separate installation.

**Sources**: [setup.py:24](), [setup.py:41]()

---

## 2.2 Quick Start Example

### Minimal Working Example

This section demonstrates the essential components needed to use tqdm-multiprocess. The complete example is available at [examples/basic_example.py]().

### Step 1: Import Required Modules

```python
import multiprocessing
import tqdm
import logging
from tqdm_multiprocess.logger import setup_logger_tqdm
from tqdm_multiprocess import TqdmMultiProcessPool
```

The key imports are:
- `TqdmMultiProcessPool`: The main pool class from [tqdm_multiprocess/__init__.py]()
- `setup_logger_tqdm`: Logger configuration function from [tqdm_multiprocess/logger.py]()

**Sources**: [examples/basic_example.py:1-9]()

### Step 2: Configure Logging

```python
logfile_path = "tqdm_multiprocessing_example.log"
setup_logger_tqdm(logfile_path)
logger = logging.getLogger(__name__)
```

The `setup_logger_tqdm()` function configures the root logger to write messages using `tqdm.write()`, preventing log output from interfering with progress bars. This must be called before creating the pool.

**Sources**: [examples/basic_example.py:67-68](), [README.md:4]()

### Step 3: Define Task Functions

Task functions must accept two special trailing parameters: `tqdm_func` and `global_tqdm`.

```python
def example_multiprocessing_function(some_input, tqdm_func, global_tqdm):
    logger.info(f"Processing input: {some_input}")
    
    # Create worker-specific progress bar
    with tqdm_func(total=100, dynamic_ncols=True) as progress:
        for i in range(100):
            # Do work here
            progress.update(1)
            global_tqdm.update(1)
    
    return True
```

Key requirements:
- **`tqdm_func`**: Use this instead of `tqdm.tqdm()` to create progress bars in workers
- **`global_tqdm`**: Proxy for updating the shared global progress bar
- Task functions should return a truthy value on success; falsy values trigger `error_callback`

**Sources**: [README.md:20](), [examples/basic_example.py:42-46]()

### Step 4: Create the Pool and Task List

```python
process_count = 4
pool = TqdmMultiProcessPool(process_count)

task_count = 10
tasks = [(example_multiprocessing_function, (i,)) for i in range(task_count)]
```

Each task is a tuple: `(function, args_tuple)`. The pool spawns the specified number of worker processes.

**Sources**: [examples/basic_example.py:55-59]()

### Step 5: Execute Tasks with Global Progress

```python
with tqdm.tqdm(total=task_count * 100, dynamic_ncols=True) as global_progress:
    global_progress.set_description("global")
    results = pool.map(
        global_progress,
        tasks,
        error_callback=lambda result: print("Error!"),
        done_callback=lambda result: print("Done:", result)
    )
    print(results)
```

The `pool.map()` method:
- Accepts the global `tqdm` instance (or `None` if not needed)
- Distributes tasks to workers
- Returns results in the original task order
- Calls `error_callback` when tasks return falsy values
- Calls `done_callback` when tasks complete successfully

**Sources**: [examples/basic_example.py:61-64](), [README.md:22-24]()

### Complete Workflow Diagram

```mermaid
sequenceDiagram
    participant Main as "Main Process"
    participant Logger as "setup_logger_tqdm()"
    participant Pool as "TqdmMultiProcessPool"
    participant Workers as "Worker Processes"
    participant Queues as "Manager Queues"
    
    Main->>Logger: "setup_logger_tqdm(logfile)"
    Note over Logger: "Configures root logger<br/>to use tqdm.write()"
    
    Main->>Pool: "TqdmMultiProcessPool(4)"
    Pool->>Queues: "Create tqdm_queue,<br/>global_tqdm_queue,<br/>logging_queue"
    Pool->>Workers: "Spawn 4 worker processes"
    
    Main->>Main: "tasks = [(func, args), ...]"
    Main->>Main: "global_tqdm = tqdm.tqdm(total=N)"
    
    Main->>Pool: "pool.map(global_tqdm, tasks,<br/>error_cb, done_cb)"
    
    loop "For each task"
        Pool->>Workers: "async_apply(task_wrapper, ...)"
        Workers->>Workers: "Inject tqdm_func,<br/>global_tqdm proxies"
        Workers->>Workers: "Execute user function"
        
        loop "During execution"
            Workers->>Queues: "Send progress updates"
            Queues->>Main: "Event loop processes messages"
            Main->>Main: "Update progress bars,<br/>write logs"
        end
        
        Workers->>Pool: "Return result"
        Pool->>Main: "Invoke callback"
    end
    
    Pool->>Main: "Return results list"
```

**Workflow Overview**: The main process configures logging, creates the pool and queues, then calls `pool.map()` which distributes tasks to workers. Workers execute task functions with injected proxy objects that send progress updates and log messages back through queues. The main process's event loop continuously processes these messages and updates the display.

**Sources**: [README.md:18-24](), [examples/basic_example.py:54-69]()

### Key Components Mapping

The following table maps conceptual components to their code entities:

| Concept | Code Entity | Location | Purpose |
|---------|-------------|----------|---------|
| Process pool manager | `TqdmMultiProcessPool` | [tqdm_multiprocess/std.py]() | Manages worker processes and event loop |
| Logger configuration | `setup_logger_tqdm()` | [tqdm_multiprocess/logger.py]() | Redirects logs to tqdm.write |
| Task wrapper | `task_wrapper()` | [tqdm_multiprocess/std.py:74-90]() | Injects proxy objects into worker functions |
| Worker progress proxy | `MultiProcessTqdm` | [tqdm_multiprocess/std.py:15-46]() | Sends tqdm updates to main process |
| Global progress proxy | `GlobalMultiProcessTqdm` | [tqdm_multiprocess/std.py:48-63]() | Updates shared global progress bar |
| Main task executor | `pool.map()` | [tqdm_multiprocess/std.py:134-169]() | Distributes tasks and collects results |

**Sources**: [tqdm_multiprocess/std.py](), [tqdm_multiprocess/logger.py](), [README.md:18-24]()

### Component Interaction Flow

```mermaid
graph LR
    UserCode["User Code<br/>(examples/basic_example.py)"]
    SetupLogger["setup_logger_tqdm()<br/>(logger.py)"]
    PoolClass["TqdmMultiProcessPool<br/>(std.py)"]
    MapMethod["pool.map()<br/>(std.py:134-169)"]
    TaskWrapper["task_wrapper()<br/>(std.py:74-90)"]
    
    UserFunc["User Task Function<br/>(example_multiprocessing_function)"]
    TqdmFunc["tqdm_func parameter<br/>(creates MultiProcessTqdm)"]
    GlobalTqdm["global_tqdm parameter<br/>(GlobalMultiProcessTqdm proxy)"]
    
    Queues["Manager.Queue instances<br/>(tqdm_queue, global_tqdm_queue,<br/>logging_queue)"]
    EventLoop["Event Loop<br/>(std.py:142-163)"]
    
    UserCode -->|"1. calls"| SetupLogger
    UserCode -->|"2. instantiates"| PoolClass
    PoolClass -->|"creates"| Queues
    
    UserCode -->|"3. calls"| MapMethod
    MapMethod -->|"wraps tasks with"| TaskWrapper
    
    TaskWrapper -->|"injects into"| UserFunc
    UserFunc -->|"receives"| TqdmFunc
    UserFunc -->|"receives"| GlobalTqdm
    
    TqdmFunc -->|"sends messages to"| Queues
    GlobalTqdm -->|"sends messages to"| Queues
    
    MapMethod -->|"runs"| EventLoop
    EventLoop -->|"polls"| Queues
    EventLoop -->|"updates displays"| UserCode
    
    style UserCode fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MapMethod fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Queues fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Code Entity Flow**: User code calls `setup_logger_tqdm()` to configure logging, then creates a `TqdmMultiProcessPool` instance which initializes the queue infrastructure. When `pool.map()` is called, it wraps each task with `task_wrapper()` which injects `tqdm_func` and `global_tqdm` parameters. The user's task function uses these to create progress bars that send updates through the queues. The event loop in `pool.map()` continuously polls these queues and updates the displays in the main process.

**Sources**: [examples/basic_example.py:54-69](), [tqdm_multiprocess/std.py:74-169](), [README.md:16-24]()

### Important Usage Notes

Based on [README.md:6-8]():

1. **Iterator Support**: The package does not support `tqdm(iterator)` syntax. Always initialize with `total=N` and call `update()` manually.

2. **Update Frequency**: Due to Python multiprocessing queue performance limits, update progress bars infrequently to avoid flooding the main process. Excessive updates can cause performance degradation.

3. **Required Parameters**: Task functions **must** accept `tqdm_func` and `global_tqdm` as their final two parameters, even if not used.

4. **Return Values**: Task functions should return truthy values on success. Falsy return values (False, None, 0, etc.) trigger the `error_callback`.

**Sources**: [README.md:6](), [README.md:8](), [README.md:20](), [README.md:22]()

---

## Next Steps

After completing this quick start:

- **Understand Core Concepts**: See [Core Concepts](#3) for detailed explanations of `TqdmMultiProcessPool`, worker task functions, progress bar management, and logging integration
- **Explore API Details**: See [API Reference](#4) for comprehensive documentation of all classes and methods
- **Learn Advanced Patterns**: See [Advanced Topics](#6) for performance optimization, error handling, and nested progress bars
- **Study Complete Examples**: See [Examples](#7) for fully-commented working code demonstrating various usage patterns

**Sources**: [README.md](), [examples/basic_example.py]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



This page describes how to install the `tqdm-multiprocess` package, including its dependencies and system requirements. For usage instructions and your first example, see [Quick Start Example](#2.2). For detailed dependency purposes and version management, see [Dependencies](#8.2).

## Installation Method

The `tqdm-multiprocess` package is distributed via PyPI and can be installed using pip:

```bash
pip install tqdm-multiprocess
```

This command installs the latest stable version of the package along with all required runtime dependencies.

### Verification

After installation, verify that the package is available by importing it in Python:

```python
import tqdm_multiprocess
from tqdm_multiprocess import TqdmMultiProcessPool
```

If no errors are raised, the installation was successful.

**Sources:** [README.md:10-14](), [setup.py:26-28]()

## Dependencies

### Runtime Dependencies

The `tqdm-multiprocess` package requires two external packages that are automatically installed when you install `tqdm-multiprocess`:

| Package | Purpose | Defined In |
|---------|---------|------------|
| `tqdm` | Provides the core progress bar functionality that is extended for multiprocess use | [setup.py:24]() |
| `colorama` | Enables cross-platform colored terminal output for logging | [setup.py:24]() |

### Dependency Installation Flow

```mermaid
flowchart TB
    User["User executes:<br/>pip install tqdm-multiprocess"]
    PyPI["PyPI Repository"]
    PipResolver["pip Dependency Resolver"]
    
    MainPkg["tqdm-multiprocess package"]
    TqdmPkg["tqdm package"]
    ColoramaPkg["colorama package"]
    
    UserEnv["User Python Environment"]
    
    User -->|"requests package"| PyPI
    PyPI -->|"returns package metadata"| PipResolver
    
    PipResolver -->|"reads install_requires"| MainPkg
    MainPkg -->|"declares dependency"| TqdmPkg
    MainPkg -->|"declares dependency"| ColoramaPkg
    
    PipResolver -->|"downloads & installs"| MainPkg
    PipResolver -->|"downloads & installs"| TqdmPkg
    PipResolver -->|"downloads & installs"| ColoramaPkg
    
    MainPkg -->|"installed to"| UserEnv
    TqdmPkg -->|"installed to"| UserEnv
    ColoramaPkg -->|"installed to"| UserEnv
```

**Sources:** [setup.py:24](), [setup.py:43]()

### Development Dependencies

For contributors developing or building the package, additional dependencies are specified in `requirements-dev.txt`. These are not installed by default but can be installed using:

```bash
pip install tqdm-multiprocess[dev]
```

The development dependencies include tools like `twine` for package publishing to PyPI.

**Sources:** [setup.py:11-15](), [setup.py:42]()

## System Requirements

### Python Version

The package requires **Python 3.6 or higher**. This requirement is enforced during installation by pip.

**Sources:** [setup.py:41]()

### Platform Compatibility

The package uses Python's standard `multiprocessing` module, which is available on all major platforms. The `colorama` dependency ensures that colored output works correctly across:

- **Linux** - Native ANSI color support
- **macOS** - Native ANSI color support  
- **Windows** - `colorama` translates ANSI codes to Windows console API calls

**Sources:** [setup.py:24](), [setup.py:36-39]()

## Package Structure After Installation

Once installed, the package provides the following importable modules:

```mermaid
graph TB
    subgraph "Installed Package: tqdm_multiprocess"
        Init["__init__.py<br/>(Public API)"]
        Std["std.py<br/>(Core Implementation)"]
        Logger["logger.py<br/>(Logging Utilities)"]
    end
    
    subgraph "External Dependencies"
        Tqdm["tqdm library"]
        Colorama["colorama library"]
        MP["multiprocessing<br/>(Python stdlib)"]
        Logging["logging<br/>(Python stdlib)"]
    end
    
    Init -->|"exposes"| Std
    Init -->|"exposes"| Logger
    
    Std -->|"imports from"| Tqdm
    Std -->|"imports from"| MP
    Std -->|"uses"| Logger
    
    Logger -->|"imports from"| Tqdm
    Logger -->|"imports from"| Colorama
    Logger -->|"imports from"| Logging
```

**Sources:** [setup.py:44](), [setup.py:24]()

## Installation from Source

For development or testing unreleased versions, you can install directly from the GitHub repository:

```bash
pip install git+https://github.com/EleutherAI/tqdm-multiprocess.git
```

Or clone the repository and install in editable mode:

```bash
git clone https://github.com/EleutherAI/tqdm-multiprocess.git
cd tqdm-multiprocess
pip install -e .
```

The editable mode (`-e` flag) allows you to modify the source code and immediately see changes without reinstalling.

**Sources:** [setup.py:34]()

## Version Information

The current version of the package is defined in [setup.py:28](). At the time of this documentation, the version is `0.0.11`. You can check the installed version using:

```python
import pkg_resources
version = pkg_resources.get_distribution("tqdm-multiprocess").version
print(version)
```

**Sources:** [setup.py:28]()

---

# Page: Quick Start Example

# Quick Start Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/basic_example.py](examples/basic_example.py)

</details>



This page walks through a complete working example demonstrating the basic usage of `TqdmMultiProcessPool` and `setup_logger_tqdm`. The example shows how to execute parallel tasks with progress bars and logging across multiple worker processes.

For installation instructions, see [Installation](#2.1). For detailed explanations of the core concepts used in this example, see [Core Concepts](#3).

## Example Overview

The complete example is located in [examples/basic_example.py:1-69](). It demonstrates:
- Logger configuration for multiprocess-safe output
- Pool initialization with worker processes
- Task function definition with required `tqdm_func` and `global_tqdm` parameters
- Nested progress bars within worker processes
- Global progress tracking across all workers
- Error and completion callbacks

**Sources**: examples/basic_example.py, README.md:26-98

## Example Structure

The example consists of the following key components:

```mermaid
graph TB
    Main["main execution<br/>(line 66-69)"]
    Setup["setup_logger_tqdm()<br/>(line 68)"]
    Example["example() function<br/>(line 54-64)"]
    Pool["TqdmMultiProcessPool<br/>(line 56)"]
    Tasks["task list creation<br/>(line 59)"]
    GlobalBar["global tqdm instance<br/>(line 61)"]
    PoolMap["pool.map()<br/>(line 63)"]
    
    TaskFunc["example_multiprocessing_function<br/>(line 42-46)"]
    HelperFunc["some_other_function<br/>(line 14-38)"]
    
    Callbacks["error_callback & done_callback<br/>(line 48-52)"]
    
    Main --> Setup
    Main --> Example
    Example --> Pool
    Example --> Tasks
    Example --> GlobalBar
    Example --> PoolMap
    
    Tasks --> TaskFunc
    TaskFunc --> HelperFunc
    PoolMap --> Callbacks
    
    style Pool fill:#f9f,stroke:#333,stroke-width:2px
    style PoolMap fill:#f9f,stroke:#333,stroke-width:2px
```

**Sources**: examples/basic_example.py:1-69

## Step-by-Step Walkthrough

### 1. Imports and Dependencies

The example begins with necessary imports [examples/basic_example.py:1-9]():

| Import | Purpose |
|--------|---------|
| `time.sleep` | Simulate work in tasks |
| `multiprocessing` | Access current process information |
| `tqdm` | Create global progress bar |
| `logging` | Standard logging functionality |
| `tqdm_multiprocess.logger.setup_logger_tqdm` | Configure logging for tqdm compatibility |
| `tqdm_multiprocess.TqdmMultiProcessPool` | Main pool class |

**Sources**: examples/basic_example.py:1-9

### 2. Logger Configuration

Before creating the pool, logging must be configured [examples/basic_example.py:67-68]():

```mermaid
graph LR
    Main["if __name__ == '__main__'"]
    LogPath["logfile_path = 'tqdm_multiprocessing_example.log'"]
    Setup["setup_logger_tqdm(logfile_path)"]
    Ready["Logger configured for all processes"]
    
    Main --> LogPath
    LogPath --> Setup
    Setup --> Ready
```

The `setup_logger_tqdm()` function configures the root logger to write messages using `tqdm.write()`, preventing log output from corrupting progress bar displays. This must be called before pool creation.

**Sources**: examples/basic_example.py:67-68, README.md:96

### 3. Pool Creation

The pool is created with a specified number of worker processes [examples/basic_example.py:55-56]():

```python
process_count = 4    
pool = TqdmMultiProcessPool(process_count)
```

This initializes:
- 4 worker processes
- Internal queue infrastructure for tqdm messages
- Internal queue for global tqdm updates
- Internal queue for logging messages

**Sources**: examples/basic_example.py:55-56, README.md:18

### 4. Task Function Definition

Task functions must accept two special parameters at the end of their signature [examples/basic_example.py:42-46]():

```mermaid
graph TB
    Signature["example_multiprocessing_function(some_input, tqdm_func, global_tqdm)"]
    
    UserParam["some_input<br/>(user-defined parameters)"]
    TqdmFunc["tqdm_func<br/>(injected by pool)"]
    GlobalTqdm["global_tqdm<br/>(injected by pool)"]
    
    Signature --> UserParam
    Signature --> TqdmFunc
    Signature --> GlobalTqdm
    
    TqdmFunc --> ProxyNote["Proxy function for creating<br/>worker-specific progress bars"]
    GlobalTqdm --> GlobalNote["Proxy object for updating<br/>global progress bar"]
    
    style TqdmFunc fill:#f9f,stroke:#333,stroke-width:2px
    style GlobalTqdm fill:#f9f,stroke:#333,stroke-width:2px
```

The `tqdm_func` parameter is used to create progress bars that work across processes [examples/basic_example.py:17,22,27](). The `global_tqdm` parameter updates the shared global progress bar [examples/basic_example.py:35]().

**Sources**: examples/basic_example.py:14-46, README.md:20

### 5. Creating Nested Progress Bars

Within task functions, use `tqdm_func` to create worker-specific progress bars [examples/basic_example.py:17-35]():

```mermaid
graph TB
    Outer["outer progress bar<br/>with tqdm_func(total=1000)"]
    Middle["middle progress bar<br/>with tqdm_func(total=500)"]
    Inner["inner progress bar<br/>with tqdm_func(total=100)"]
    Global["global_tqdm.update()"]
    
    Outer --> Middle
    Middle --> Inner
    Inner --> Update["All bars update together<br/>in work loop"]
    Update --> Global
    
    Note["All updates sent via queues<br/>to main process for rendering"]
    Update -.-> Note
```

Key points:
- Use `with tqdm_func(total=...) as progress:` context managers
- Must specify `total` parameter (iterators not supported)
- Call `.update()` manually on each progress bar
- All updates are non-blocking and queued

**Sources**: examples/basic_example.py:17-35, README.md:6,20

### 6. Task List Creation

Tasks are defined as tuples of function and arguments [examples/basic_example.py:58-59]():

```python
task_count = 10
initial_tasks = [(example_multiprocessing_function, (i,)) for i in range(task_count)]
```

Each task is a tuple: `(function, args_tuple)` where `args_tuple` contains only the user-defined parameters (not `tqdm_func` or `global_tqdm`, which are injected automatically).

**Sources**: examples/basic_example.py:58-59, README.md:20

### 7. Global Progress Bar

Create a global progress bar to track aggregate progress [examples/basic_example.py:60-62]():

```python
total_iterations = iterations1 * iterations2 * iterations3 * task_count
with tqdm.tqdm(total=total_iterations, dynamic_ncols=True) as global_progress:
    global_progress.set_description("global")
```

This is a regular `tqdm.tqdm` object (not `tqdm_func`) created in the main process.

**Sources**: examples/basic_example.py:60-62

### 8. Executing Tasks

The `map()` method executes all tasks and returns results [examples/basic_example.py:63-64]():

```python
results = pool.map(global_progress, initial_tasks, error_callback, done_callback)
print(results)
```

**Parameters**:

| Parameter | Type | Description |
|-----------|------|-------------|
| `global_progress` | `tqdm.tqdm` | Global progress bar instance (or `None`) |
| `initial_tasks` | `list` | List of `(function, args)` tuples |
| `error_callback` | `function` | Called when task returns falsy value |
| `done_callback` | `function` | Called when task completes successfully |

**Sources**: examples/basic_example.py:63-64, README.md:22-24

### 9. Callback Functions

Callbacks provide notifications about task completion [examples/basic_example.py:48-52]():

```mermaid
graph LR
    TaskComplete["Task completes"]
    CheckResult{"Result evaluates<br/>as truthy?"}
    ErrorCB["error_callback(result)<br/>(line 48-49)"]
    DoneCB["done_callback(result)<br/>(line 51-52)"]
    
    TaskComplete --> CheckResult
    CheckResult -->|No| ErrorCB
    CheckResult -->|Yes| DoneCB
```

- `error_callback`: Triggered if task returns `False`, `None`, `0`, etc.
- `done_callback`: Triggered if task returns a truthy value

**Sources**: examples/basic_example.py:48-52, README.md:22

## Complete Execution Flow

The following diagram shows the complete execution flow from start to finish:

```mermaid
sequenceDiagram
    participant Main as "Main Process"
    participant Logger as "setup_logger_tqdm"
    participant Pool as "TqdmMultiProcessPool"
    participant Tasks as "Task List"
    participant Global as "Global tqdm"
    participant Map as "pool.map()"
    participant Workers as "Worker Processes"
    participant Callbacks as "Callbacks"
    
    Main->>Logger: setup_logger_tqdm(logfile_path)
    Logger-->>Main: Logger configured
    
    Main->>Pool: TqdmMultiProcessPool(4)
    Pool-->>Main: Pool with 4 workers ready
    
    Main->>Tasks: Create task list
    Tasks-->>Main: [(func, (args,)), ...]
    
    Main->>Global: tqdm.tqdm(total=10000)
    Global-->>Main: Global progress bar
    
    Main->>Map: pool.map(global_progress, tasks, error_cb, done_cb)
    
    loop For each task
        Map->>Workers: Distribute task
        Workers->>Workers: Execute with tqdm_func, global_tqdm
        Workers-->>Map: Return result
        
        alt Result is truthy
            Map->>Callbacks: done_callback(result)
        else Result is falsy
            Map->>Callbacks: error_callback(result)
        end
    end
    
    Map-->>Main: List of all results
    Main->>Main: print(results)
```

**Sources**: examples/basic_example.py:1-69, README.md:26-98

## Key Patterns and Requirements

The following table summarizes critical requirements for using `TqdmMultiProcessPool`:

| Requirement | Description | Location |
|-------------|-------------|----------|
| Logger setup first | Call `setup_logger_tqdm()` before pool creation | [examples/basic_example.py:68]() |
| Task signature | Functions must end with `tqdm_func, global_tqdm` parameters | [examples/basic_example.py:42]() |
| Use `tqdm_func` | Create all worker progress bars with `tqdm_func()`, not `tqdm.tqdm()` | [examples/basic_example.py:17,22,27]() |
| Specify `total` | Must set `total=...` when creating progress bars (iterators unsupported) | [examples/basic_example.py:17]() |
| Manual updates | Call `.update()` explicitly; automatic iteration not supported | [examples/basic_example.py:32-35]() |
| Task format | Tasks as `(function, args_tuple)` pairs | [examples/basic_example.py:59]() |
| Return values | Return truthy values for success, falsy for errors | [examples/basic_example.py:46]() |
| Update frequency | Update progress bars infrequently to avoid queue flooding | README.md:8 |

**Sources**: examples/basic_example.py:1-69, README.md:6,8,20

## Running the Example

To run the complete example:

```bash
python examples/basic_example.py
```

Expected behavior:
- Creates log file `tqdm_multiprocessing_example.log`
- Displays multiple nested progress bars for each worker
- Displays one global progress bar
- Logs messages appear cleanly without corrupting progress bars
- Prints "Done. Result: True" for each completed task
- Prints final results list: `[True, True, True, True, True, True, True, True, True, True]`

**Sources**: examples/basic_example.py:66-69

## Next Steps

- For detailed explanation of `TqdmMultiProcessPool` internals, see [TqdmMultiProcessPool](#3.1)
- For task function requirements and patterns, see [Worker Task Functions](#3.2)
- For logging configuration details, see [Logging Integration](#3.4)
- For complete API reference, see [API Reference](#4)

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [tqdm_multiprocess/logger.py](tqdm_multiprocess/logger.py)
- [tqdm_multiprocess/std.py](tqdm_multiprocess/std.py)

</details>



## Purpose and Scope

This document explains the fundamental architectural concepts and components that enable tqdm-multiprocess to coordinate progress bars and logging across multiple worker processes. Understanding these concepts is essential for effective use of the library.

The core concepts covered are:
- The three-queue inter-process communication architecture
- Process separation between the main orchestrator and worker processes
- The proxy pattern that redirects tqdm operations from workers to the main process
- Task wrapping and parameter injection mechanisms
- The event loop that processes queue messages

For detailed API documentation of specific classes and methods, see [API Reference](#4). For implementation details and internal architecture, see [Architecture](#5).

---

## The Three-Queue Communication Architecture

The tqdm-multiprocess system uses three distinct `multiprocessing.Manager.Queue` instances to enable communication from worker processes back to the main process. This architecture ensures that all console output (progress bars and log messages) is rendered exclusively in the main process, preventing corruption from concurrent writes.

```mermaid
graph TB
    subgraph MainProcess["Main Process"]
        EventLoop["Event Loop<br/>Non-blocking polling"]
        TqdmInstances["Worker tqdm Instances<br/>Dict[process_id][tqdm_id]"]
        GlobalTqdm["Global tqdm Instance<br/>User-provided"]
        RootLogger["Root Logger<br/>Uses tqdm.write"]
    end
    
    subgraph WorkerProcesses["Worker Processes (N processes)"]
        Worker1["Worker Process 1"]
        Worker2["Worker Process 2"]
        WorkerN["Worker Process N"]
    end
    
    subgraph QueueInfrastructure["Queue Infrastructure"]
        TqdmQueue["self.tqdm_queue<br/>Manager.Queue()"]
        GlobalQueue["self.global_tqdm_queue<br/>Manager.Queue()"]
        LogQueue["self.logging_queue<br/>Manager.Queue()"]
    end
    
    Worker1 -.->|"(tqdm_id, message)"| TqdmQueue
    Worker2 -.->|"(tqdm_id, message)"| TqdmQueue
    WorkerN -.->|"(tqdm_id, message)"| TqdmQueue
    
    Worker1 -.->|"(0, message)"| GlobalQueue
    Worker2 -.->|"(0, message)"| GlobalQueue
    WorkerN -.->|"(0, message)"| GlobalQueue
    
    Worker1 -.->|"LogRecord"| LogQueue
    Worker2 -.->|"LogRecord"| LogQueue
    WorkerN -.->|"LogRecord"| LogQueue
    
    EventLoop -->|"poll & process"| TqdmQueue
    EventLoop -->|"poll & process"| GlobalQueue
    EventLoop -->|"poll & process"| LogQueue
    
    TqdmQueue -->|"update"| TqdmInstances
    GlobalQueue -->|"update"| GlobalTqdm
    LogQueue -->|"emit"| RootLogger
```

**Queue Message Formats:**

| Queue | Message Format | Purpose |
|-------|----------------|---------|
| `tqdm_queue` | `(tqdm_id, (process_name, method_name, args, kwargs))` | Worker-specific progress bar operations |
| `global_tqdm_queue` | `(0, (process_name, method_name, args, kwargs))` | Global aggregate progress operations |
| `logging_queue` | `LogRecord` object | Log messages from worker processes |

The queues are created in [tqdm_multiprocess/std.py:68-71]():

```
self.mp_manager = multiprocessing.Manager()
self.logging_queue = self.mp_manager.Queue()
self.tqdm_queue = self.mp_manager.Queue()
self.global_tqdm_queue = self.mp_manager.Queue()
```

**Sources:** [tqdm_multiprocess/std.py:66-131](), [README.md:1-8]()

---

## Process Separation Model

The system operates with a strict separation between the main orchestrator process and worker processes:

```mermaid
graph TB
    subgraph MainProcessRole["Main Process Responsibilities"]
        CreatePool["Create TqdmMultiProcessPool"]
        SpawnWorkers["Spawn worker processes"]
        RunEventLoop["Run event loop"]
        RenderOutput["Render all visual output"]
        CollectResults["Collect task results"]
    end
    
    subgraph WorkerProcessRole["Worker Process Responsibilities"]
        ExecuteTasks["Execute user task functions"]
        SendProgress["Send progress updates via proxies"]
        SendLogs["Send log messages"]
        ReturnResults["Return task results"]
    end
    
    subgraph Initialization["Initialization Sequence"]
        UserCode["User Code"]
        PoolInit["TqdmMultiProcessPool.__init__"]
        ManagerCreate["Manager()"]
        QueueCreate["Create 3 queues"]
        PoolCreate["multiprocessing.Pool()"]
        WorkerInit["init_worker() in each worker"]
    end
    
    UserCode --> PoolInit
    PoolInit --> ManagerCreate
    ManagerCreate --> QueueCreate
    PoolInit --> PoolCreate
    PoolCreate --> WorkerInit
    
    WorkerInit -->|"Sets up"| WorkerProcessRole
    PoolInit -->|"Enables"| MainProcessRole
    
    WorkerProcessRole -.->|"Messages via queues"| MainProcessRole
```

**Main Process:** Instantiates `TqdmMultiProcessPool` [tqdm_multiprocess/std.py:66-74](), which creates the `multiprocessing.Manager`, three queues, and the `multiprocessing.Pool`. The main process maintains actual `tqdm.tqdm` instances in a nested dictionary structure `tqdms[process_id][tqdm_id]` [tqdm_multiprocess/std.py:80]() and controls all console rendering.

**Worker Processes:** Each worker is initialized with `init_worker(logging_queue)` [tqdm_multiprocess/std.py:56-58](), which configures child process logging and signal handling. Workers execute user tasks but do not create actual tqdm instances. Instead, they use proxy objects that send messages.

**Sources:** [tqdm_multiprocess/std.py:66-74](), [tqdm_multiprocess/std.py:56-58](), [README.md:18-24]()

---

## Proxy Pattern for Progress Bars

Worker processes cannot directly manipulate tqdm instances in the main process. The system uses the proxy pattern to intercept tqdm method calls and serialize them into queue messages.

```mermaid
graph LR
    subgraph WorkerProcess["Worker Process"]
        UserCode["User task code"]
        ProxyInstance["MultiProcessTqdm instance"]
        GetAttr["__getattr__ interceptor"]
    end
    
    subgraph MessageQueue["Queue"]
        TqdmQueue["tqdm_queue"]
    end
    
    subgraph MainProcess["Main Process"]
        EventLoop["Event loop"]
        ActualTqdm["Actual tqdm.tqdm instance"]
    end
    
    UserCode -->|"progress.update()"| ProxyInstance
    ProxyInstance --> GetAttr
    GetAttr -.->|"(tqdm_id, (process, 'update', args, kwargs))"| TqdmQueue
    EventLoop -->|"poll"| TqdmQueue
    TqdmQueue -->|"message"| EventLoop
    EventLoop -->|"getattr(tqdm, 'update')(*args, **kwargs)"| ActualTqdm
```

**MultiProcessTqdm Class** [tqdm_multiprocess/std.py:13-34]():

The `MultiProcessTqdm` class implements the proxy pattern with three key mechanisms:

1. **Initialization proxy** [tqdm_multiprocess/std.py:14-18](): `__init__` sends initialization parameters to the queue
2. **Context manager proxy** [tqdm_multiprocess/std.py:20-27](): `__enter__` and `__exit__` are proxied for `with` statement support
3. **Dynamic method proxy** [tqdm_multiprocess/std.py:29-33](): `__getattr__` catches all other method calls (e.g., `update()`, `set_description()`) and sends them to the queue

**GlobalMultiProcessTqdm Class** [tqdm_multiprocess/std.py:35-40]():

Inherits from `MultiProcessTqdm` but overrides `__init__` to avoid sending an initialization message, since the global tqdm instance already exists in the main process. Uses a fixed `tqdm_id` of 0.

**Message Processing** [tqdm_multiprocess/std.py:98-117]():

The main process event loop deserializes messages and invokes methods on actual tqdm instances:

```
tqdm_id, tqdm_message = self.tqdm_queue.get_nowait()
process_id, method_name, args, kwargs = tqdm_message
if method_name == "__init__":
    tqdms[process_id][tqdm_id] = tqdm.tqdm(*args, **kwargs)
else:
    getattr(tqdms[process_id][tqdm_id], method_name)(*args, **kwargs)
```

**Sources:** [tqdm_multiprocess/std.py:13-40](), [tqdm_multiprocess/std.py:98-117]()

---

## Task Wrapping and Parameter Injection

User task functions cannot directly receive proxy objects. The system uses a wrapper function to inject the necessary tqdm and logging infrastructure.

```mermaid
flowchart TB
    subgraph UserSpace["User Code"]
        TaskList["Task list: [(func, args), ...]"]
        UserFunc["def user_func(input, tqdm_func, global_tqdm)"]
    end
    
    subgraph PoolMap["TqdmMultiProcessPool.map()"]
        MapMethod["map(global_tqdm, tasks, on_error, on_done)"]
        AsyncApply["pool.apply_async(task_wrapper, ...)"]
    end
    
    subgraph Wrapper["task_wrapper (in worker)"]
        CreateList["tqdms_list = []"]
        CreatePartial["tqdm_partial = partial(get_multi_tqdm, ...)"]
        CreateGlobal["global_tqdm = GlobalMultiProcessTqdm(...)"]
        CallUser["operation(*args, tqdm_partial, global_tqdm)"]
    end
    
    subgraph Helper["get_multi_tqdm function"]
        GetID["tqdm_id = len(tqdms_list)"]
        CreateProxy["multi_tqdm = MultiProcessTqdm(...)"]
        AppendList["tqdms_list.append(multi_tqdm)"]
        ReturnProxy["return multi_tqdm"]
    end
    
    TaskList --> MapMethod
    MapMethod --> AsyncApply
    AsyncApply -->|"(tqdm_queue, global_tqdm_queue, operation, *args)"| CreateList
    CreateList --> CreatePartial
    CreatePartial --> CreateGlobal
    CreateGlobal --> CallUser
    CallUser -->|"Calls with injected params"| UserFunc
    UserFunc -->|"tqdm_func(total=100)"| GetID
    GetID --> CreateProxy
    CreateProxy --> AppendList
    AppendList --> ReturnProxy
    ReturnProxy -->|"Returns proxy"| UserFunc
```

**task_wrapper Function** [tqdm_multiprocess/std.py:60-64]():

This function executes in the worker process and performs three operations:

1. Creates an empty list `tqdms_list` to track all tqdm instances created during the task
2. Creates a partial function `tqdm_partial` by binding `get_multi_tqdm` with the queue and list
3. Creates a `GlobalMultiProcessTqdm` proxy for the global progress bar
4. Calls the user's task function with the original args plus `tqdm_partial` and `global_tqdm`

**get_multi_tqdm Function** [tqdm_multiprocess/std.py:41-46]():

This helper function is called whenever the user invokes `tqdm_func()` in their task. It:

1. Assigns a unique `tqdm_id` based on the current length of `tqdms_list`
2. Creates a `MultiProcessTqdm` proxy with this ID
3. Appends the proxy to the list for tracking
4. Returns the proxy to the user code

**Invocation** [tqdm_multiprocess/std.py:82-85]():

The map method constructs wrapper arguments and uses `apply_async`:

```
wrapper_args = tuple([self.tqdm_queue, self.global_tqdm_queue, operation] + list(args))
async_results.append(self.mp_pool.apply_async(task_wrapper, wrapper_args))
```

**Sources:** [tqdm_multiprocess/std.py:60-64](), [tqdm_multiprocess/std.py:41-46](), [tqdm_multiprocess/std.py:82-85](), [README.md:20-22]()

---

## Event Loop Message Processing

The main process continuously polls all three queues in a non-blocking event loop, processing messages and updating visual displays.

```mermaid
flowchart TB
    Start["Enter map() method"]
    InitLoop["countdown = len(tasks)<br/>completion_status = [False, ...]"]
    CheckTerminate{"countdown > 0<br/>AND<br/>not terminate?"}
    
    PollLog["Try: logging_queue.get_nowait()"]
    LogSuccess["Forward record to root logger"]
    LogEmpty["Catch EmptyQueue"]
    
    PollTqdm["Try: tqdm_queue.get_nowait() loop"]
    TqdmProcess["Process tqdm message<br/>Update or create tqdm instance"]
    TqdmFlood{"count > 1000?"}
    TqdmFloodLog["logger.info('Tqdm worker queue flood')"]
    TqdmEmpty["Catch EmptyQueue"]
    
    PollGlobal["Try: global_tqdm_queue.get_nowait() loop"]
    GlobalProcess["getattr(global_tqdm, method_name)(...)"]
    GlobalFlood{"count > 1000?"}
    GlobalFloodLog["logger.info('Tqdm global queue flood')"]
    GlobalEmpty["Catch EmptyQueue"]
    
    CheckTasks["For each async_result"]
    TaskReady{"ready()?"}
    GetResult["result = async_result.get()"]
    UpdateStatus["completion_status[i] = True<br/>countdown -= 1"]
    CheckError{"result is False?"}
    ErrorCallback["on_error(result)"]
    DoneCallback["on_done(result)"]
    
    ReturnResults["return task_results"]
    
    Start --> InitLoop
    InitLoop --> CheckTerminate
    CheckTerminate -->|"Yes"| PollLog
    CheckTerminate -->|"No"| ReturnResults
    
    PollLog --> LogSuccess
    PollLog --> LogEmpty
    LogSuccess --> PollTqdm
    LogEmpty --> PollTqdm
    
    PollTqdm --> TqdmProcess
    TqdmProcess --> TqdmFlood
    TqdmFlood -->|"Yes"| TqdmFloodLog
    TqdmFlood -->|"No"| PollTqdm
    TqdmFloodLog --> PollTqdm
    PollTqdm --> TqdmEmpty
    TqdmEmpty --> PollGlobal
    
    PollGlobal --> GlobalProcess
    GlobalProcess --> GlobalFlood
    GlobalFlood -->|"Yes"| GlobalFloodLog
    GlobalFlood -->|"No"| PollGlobal
    GlobalFloodLog --> PollGlobal
    PollGlobal --> GlobalEmpty
    GlobalEmpty --> CheckTasks
    
    CheckTasks --> TaskReady
    TaskReady -->|"No"| CheckTasks
    TaskReady -->|"Yes"| GetResult
    GetResult --> UpdateStatus
    UpdateStatus --> CheckError
    CheckError -->|"Yes"| ErrorCallback
    CheckError -->|"No"| DoneCallback
    ErrorCallback --> DoneCallback
    DoneCallback --> CheckTerminate
```

**Event Loop Implementation** [tqdm_multiprocess/std.py:90-147]():

The event loop executes continuously while tasks remain incomplete:

1. **Logging Queue Processing** [tqdm_multiprocess/std.py:92-96](): Single non-blocking `get_nowait()` call. If a message exists, forwards it to the root logger using `getattr(logger, logger_record.levelname.lower())(logger_record.getMessage())`

2. **Tqdm Queue Processing** [tqdm_multiprocess/std.py:98-117](): Drains up to 1000 messages per iteration. For `__init__` messages, creates new `tqdm.tqdm` instances. For other messages, invokes methods on existing instances. Logs a warning if queue flooding is detected (>1000 messages).

3. **Global Tqdm Queue Processing** [tqdm_multiprocess/std.py:119-131](): Similar to tqdm queue processing but operates on the single global tqdm instance. Also includes flood detection.

4. **Task Completion Checking** [tqdm_multiprocess/std.py:133-147](): Iterates through all async results, checking if tasks are ready. When a task completes, retrieves the result, invokes error callback if result is falsy, and always invokes done callback.

**Queue Flood Detection:**

The flood detection mechanism [tqdm_multiprocess/std.py:114-115, 128-129]() warns when more than 1000 messages are processed in a single iteration. This indicates workers are updating progress too frequently, which can degrade performance. See [Performance Considerations](#6.1) for mitigation strategies.

**Sources:** [tqdm_multiprocess/std.py:90-147](), [README.md:8]()

---

## Logging Integration

The logging system redirects all worker process log messages to the root logger in the main process, which uses `tqdm.write()` to avoid corrupting progress bar displays.

```mermaid
graph TB
    subgraph MainProcessSetup["Main Process - Setup Phase"]
        UserSetup["User calls setup_logger_tqdm(logfile)"]
        CreateRootLogger["Configure root logger"]
        FileHandler["FileHandler (DEBUG level)"]
        TqdmHandler["TqdmHandler (INFO level)"]
    end
    
    subgraph WorkerProcessSetup["Worker Process - Initialization"]
        InitWorker["init_worker(logging_queue)"]
        ChildSetup["setup_logger_child_process(queue)"]
        ChildHandler["ChildProcessHandler"]
    end
    
    subgraph Runtime["Runtime - Logging Flow"]
        WorkerLog["Worker: logger.info('message')"]
        EmitRecord["ChildProcessHandler.emit(record)"]
        QueuePut["logging_queue.put(record)"]
        MainPoll["Main: logging_queue.get_nowait()"]
        ForwardLog["getattr(logger, levelname.lower())(message)"]
        TqdmWrite["TqdmHandler.emit() -> tqdm.write()"]
        FileWrite["FileHandler -> append to file"]
    end
    
    UserSetup --> CreateRootLogger
    CreateRootLogger --> FileHandler
    CreateRootLogger --> TqdmHandler
    
    InitWorker --> ChildSetup
    ChildSetup --> ChildHandler
    
    WorkerLog --> EmitRecord
    EmitRecord --> QueuePut
    QueuePut -.->|"LogRecord"| MainPoll
    MainPoll --> ForwardLog
    ForwardLog --> TqdmWrite
    ForwardLog --> FileWrite
```

**setup_logger_tqdm Function** [tqdm_multiprocess/logger.py:78-98]():

Configures the root logger in the main process with two handlers:
- `FileHandler`: Writes all DEBUG and above messages to a log file
- `TqdmHandler`: Writes INFO and above messages to console using `tqdm.write()`

**TqdmHandler Class** [tqdm_multiprocess/logger.py:70-76]():

Custom logging handler that overrides `emit()` to use `tqdm.write(msg)` instead of direct stdout writes. This ensures log messages don't corrupt progress bar displays.

**ChildProcessHandler Class** [tqdm_multiprocess/logger.py:49-55]():

Worker process logging handler that serializes `LogRecord` objects directly to the logging queue rather than formatting and writing them locally.

**setup_logger_child_process Function** [tqdm_multiprocess/logger.py:57-68]():

Called during worker initialization [tqdm_multiprocess/std.py:57](). Configures the worker's root logger with a single `ChildProcessHandler` that sends all log records to the queue.

**Message Flow:** Worker logs → `ChildProcessHandler.emit()` → `logging_queue.put(record)` → Main process event loop → `getattr(logger, levelname.lower())(message)` → `TqdmHandler.emit()` → `tqdm.write()`

**Sources:** [tqdm_multiprocess/logger.py:49-98](), [tqdm_multiprocess/std.py:56-58](), [tqdm_multiprocess/std.py:92-96](), [README.md:4]()

---

# Page: TqdmMultiProcessPool

# TqdmMultiProcessPool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [tqdm_multiprocess/std.py](tqdm_multiprocess/std.py)

</details>



**Purpose**: This page explains the `TqdmMultiProcessPool` class, which is the core interface of tqdm-multiprocess. It describes what the class is, how it wraps Python's `multiprocessing.Pool`, its internal components, and its execution lifecycle.

For detailed API documentation of methods and parameters, see [TqdmMultiProcessPool Class](#4.1). For information about writing task functions that work with this pool, see [Worker Task Functions](#3.2). For details on progress bar mechanics, see [Progress Bar Management](#3.3).

---

## What is TqdmMultiProcessPool?

`TqdmMultiProcessPool` is a wrapper around Python's `multiprocessing.Pool` that enables clean display of multiple progress bars and logging output from worker processes. It solves the problem of console corruption that occurs when multiple processes attempt to write progress bars or log messages simultaneously.

The class is implemented in [tqdm_multiprocess/std.py:66-196]() and serves as the single entry point for creating and managing multiprocess workloads with progress tracking.

**Sources**: [tqdm_multiprocess/std.py:66-196](), [README.md:1-99]()

---

## Core Components

`TqdmMultiProcessPool` creates and manages several components during initialization:

### Component Architecture

```mermaid
graph TB
    TqdmPool["TqdmMultiProcessPool"]
    
    subgraph "Initialization (line 68-74)"
        Manager["multiprocessing.Manager()"]
        LogQueue["logging_queue<br/>(Manager.Queue)"]
        TqdmQueue["tqdm_queue<br/>(Manager.Queue)"]
        GlobalQueue["global_tqdm_queue<br/>(Manager.Queue)"]
        Pool["multiprocessing.Pool<br/>(process_count workers)"]
        InitWorker["init_worker function<br/>(partial with logging_queue)"]
    end
    
    subgraph "Map Execution (line 76-196)"
        SignalHandler["handler function<br/>(SIGINT handling)"]
        EventLoop["Event Loop<br/>(line 90-147)"]
        AsyncResults["async_results list<br/>(ApplyResult objects)"]
        TqdmDict["tqdms dict<br/>(process_id -> tqdm_id -> tqdm instance)"]
    end
    
    TqdmPool -->|creates| Manager
    Manager -->|provides| LogQueue
    Manager -->|provides| TqdmQueue
    Manager -->|provides| GlobalQueue
    
    TqdmPool -->|creates with| Pool
    TqdmPool -->|passes to Pool| InitWorker
    InitWorker -->|receives| LogQueue
    
    TqdmPool -->|map() installs| SignalHandler
    TqdmPool -->|map() runs| EventLoop
    TqdmPool -->|map() manages| AsyncResults
    TqdmPool -->|map() maintains| TqdmDict
    
    EventLoop -->|polls| LogQueue
    EventLoop -->|polls| TqdmQueue
    EventLoop -->|polls| GlobalQueue
    EventLoop -->|checks| AsyncResults
    EventLoop -->|updates| TqdmDict
```

**Sources**: [tqdm_multiprocess/std.py:66-74]()

### Component Roles

| Component | Type | Purpose | Code Reference |
|-----------|------|---------|----------------|
| `mp_manager` | `multiprocessing.Manager` | Provides inter-process queue infrastructure | [std.py:68]() |
| `logging_queue` | `Manager.Queue` | Transmits log records from workers to main process | [std.py:69]() |
| `tqdm_queue` | `Manager.Queue` | Transmits worker-specific tqdm method calls to main process | [std.py:70]() |
| `global_tqdm_queue` | `Manager.Queue` | Transmits global tqdm updates to main process | [std.py:71]() |
| `mp_pool` | `multiprocessing.Pool` | Manages worker process pool | [std.py:74]() |
| `process_count` | `int` | Number of worker processes in the pool | [std.py:72]() |

**Sources**: [tqdm_multiprocess/std.py:66-74]()

---

## Initialization Process

When you create a `TqdmMultiProcessPool` instance, the following sequence occurs:

```mermaid
sequenceDiagram
    participant User
    participant TqdmPool as "TqdmMultiProcessPool"
    participant Manager as "multiprocessing.Manager()"
    participant Pool as "multiprocessing.Pool"
    participant Workers as "Worker Processes"
    
    User->>TqdmPool: "__init__(process_count=4)"
    activate TqdmPool
    
    TqdmPool->>Manager: "Create Manager()"
    activate Manager
    Manager-->>TqdmPool: "Manager instance"
    deactivate Manager
    
    TqdmPool->>Manager: "Create logging_queue"
    TqdmPool->>Manager: "Create tqdm_queue"
    TqdmPool->>Manager: "Create global_tqdm_queue"
    
    Note over TqdmPool: "Create partial(init_worker, logging_queue)"
    
    TqdmPool->>Pool: "Pool(process_count, init_worker)"
    activate Pool
    
    Pool->>Workers: "Spawn worker 1"
    Pool->>Workers: "Spawn worker 2"
    Pool->>Workers: "Spawn worker N"
    
    Workers->>Workers: "Call init_worker(logging_queue)"
    Note over Workers: "setup_logger_child_process()"<br/>"signal.signal(SIGINT, SIG_IGN)"
    
    Pool-->>TqdmPool: "Pool ready"
    deactivate Pool
    
    TqdmPool-->>User: "TqdmMultiProcessPool ready"
    deactivate TqdmPool
```

**Sources**: [tqdm_multiprocess/std.py:67-74](), [tqdm_multiprocess/std.py:56-58]()

### Worker Initialization Details

Each worker process is initialized with the `init_worker` function [tqdm_multiprocess/std.py:56-58](), which:

1. Calls `setup_logger_child_process(logging_queue)` to redirect logging to the queue
2. Sets the `SIGINT` signal handler to `SIG_IGN`, preventing worker processes from handling Ctrl-C directly

This ensures that only the main process handles interrupt signals, maintaining clean shutdown behavior.

**Sources**: [tqdm_multiprocess/std.py:56-58]()

---

## Map Method Execution Flow

The `map()` method [tqdm_multiprocess/std.py:76-196]() is where the actual work happens. It orchestrates task distribution, progress monitoring, and result collection.

### Method Signature

```python
def map(self, global_tqdm, tasks, on_error, on_done):
```

**Parameters**:
- `global_tqdm`: A `tqdm.tqdm` instance for aggregate progress across all tasks (or `None`)
- `tasks`: List of `(function, args_tuple)` tuples representing work to be done
- `on_error`: Callback function called when a task returns a falsy value
- `on_done`: Callback function called when any task completes (success or failure)

**Sources**: [tqdm_multiprocess/std.py:76]()

### Execution Phases

```mermaid
graph TB
    Start["map() called"]
    
    subgraph "Phase 1: Setup (line 78-85)"
        InstallHandler["Install SIGINT handler"]
        InitStructures["Initialize tqdms dict,<br/>async_results list,<br/>completion_status list"]
        SubmitTasks["Submit all tasks via<br/>mp_pool.apply_async(task_wrapper)"]
    end
    
    subgraph "Phase 2: Event Loop (line 90-147)"
        CheckTerminate{"terminate<br/>flag?"}
        PollLog["Poll logging_queue<br/>(line 92-96)"]
        PollTqdm["Poll tqdm_queue<br/>(line 99-117)"]
        PollGlobal["Poll global_tqdm_queue<br/>(line 120-131)"]
        CheckResults["Check async_results<br/>for completion<br/>(line 134-147)"]
    end
    
    subgraph "Phase 3: Cleanup (line 149-194)"
        CheckSigInt{"SIGINT<br/>received?"}
        ClosePool["Close pool"]
        DrainQueues["Drain remaining<br/>queue messages<br/>(line 156-184)"]
        Terminate["Close all tqdms,<br/>sys.exit(0)"]
        RestoreSignal["Restore previous<br/>SIGINT handler"]
        Return["Return task_results"]
    end
    
    Start --> Phase1
    InstallHandler --> InitStructures
    InitStructures --> SubmitTasks
    SubmitTasks --> CheckTerminate
    
    CheckTerminate -->|"False"| PollLog
    CheckTerminate -->|"True"| CheckSigInt
    
    PollLog --> PollTqdm
    PollTqdm --> PollGlobal
    PollGlobal --> CheckResults
    CheckResults --> CheckTerminate
    
    CheckSigInt -->|"Yes"| ClosePool
    CheckSigInt -->|"No"| DrainQueues
    ClosePool --> DrainQueues
    DrainQueues --> Terminate
    DrainQueues --> RestoreSignal
    RestoreSignal --> Return
```

**Sources**: [tqdm_multiprocess/std.py:76-196]()

### Event Loop Processing

The event loop [tqdm_multiprocess/std.py:90-147]() runs continuously until all tasks complete or a `SIGINT` is received. In each iteration, it performs four non-blocking operations:

#### 1. Logging Queue Processing (lines 92-96)

```python
try:
    logger_record = self.logging_queue.get_nowait()
    getattr(logger, logger_record.levelname.lower())(logger_record.getMessage())
except (EmptyQueue, InterruptedError):
    pass
```

Retrieves log records from workers and forwards them to the root logger in the main process.

**Sources**: [tqdm_multiprocess/std.py:92-96]()

#### 2. Worker Tqdm Queue Processing (lines 99-117)

Processes messages from worker-specific progress bars:

- Extracts `(tqdm_id, (process_id, method_name, args, kwargs))` tuples
- For `__init__` messages, creates new `tqdm.tqdm` instances in the main process
- For other methods, invokes them on existing tqdm instances
- Maintains a nested dictionary: `tqdms[process_id][tqdm_id]` -> tqdm instance
- Detects queue flooding if more than 1000 messages are processed in one iteration

**Sources**: [tqdm_multiprocess/std.py:99-117]()

#### 3. Global Tqdm Queue Processing (lines 120-131)

Similar to worker tqdm processing, but calls methods directly on the `global_tqdm` object passed to `map()`. Does not need to track separate instances.

**Sources**: [tqdm_multiprocess/std.py:120-131]()

#### 4. Task Completion Checking (lines 134-147)

Checks each `AsyncResult` for completion:
- Retrieves result with `async_result.get()`
- Calls `on_error(result)` if result is falsy
- Calls `on_done(result)` for any completed task
- Decrements `countdown` to track when all tasks finish

**Sources**: [tqdm_multiprocess/std.py:134-147]()

---

## Task Submission Mechanism

Tasks are submitted via the `task_wrapper` function [tqdm_multiprocess/std.py:60-64]():

```mermaid
graph LR
    UserTask["User task function"]
    Wrapper["task_wrapper function"]
    GetMultiTqdm["get_multi_tqdm function"]
    MultiProcessTqdm["MultiProcessTqdm proxy"]
    GlobalProxy["GlobalMultiProcessTqdm proxy"]
    
    Wrapper -->|"creates partial of"| GetMultiTqdm
    Wrapper -->|"creates"| GlobalProxy
    Wrapper -->|"calls with injected args"| UserTask
    
    GetMultiTqdm -->|"returns"| MultiProcessTqdm
    MultiProcessTqdm -->|"passed as tqdm_func"| UserTask
    GlobalProxy -->|"passed as global_tqdm"| UserTask
```

The `task_wrapper`:
1. Creates a partial function `tqdm_partial` that binds `tqdm_queue` and `tqdms_list` to `get_multi_tqdm`
2. Creates a `GlobalMultiProcessTqdm` proxy with `global_tqdm_queue`
3. Calls the user's task function: `operation(*args, tqdm_partial, global_tqdm)`

This injects the special `tqdm_func` and `global_tqdm` parameters that worker tasks must accept.

**Sources**: [tqdm_multiprocess/std.py:60-64](), [tqdm_multiprocess/std.py:41-46]()

---

## Signal Handling

`TqdmMultiProcessPool` implements graceful shutdown for `SIGINT` (Ctrl-C):

| Phase | Handler | Behavior | Code Reference |
|-------|---------|----------|----------------|
| Before `map()` | Default | Normal Python SIGINT behavior | N/A |
| During `map()` | `handler` function | Sets global `terminate = True` | [std.py:78](), [std.py:49-51]() |
| Worker processes | `SIG_IGN` | Workers ignore SIGINT entirely | [std.py:58]() |
| After `map()` | Restored | Restores previous handler | [std.py:194]() |

When `terminate` becomes `True`:
1. Event loop exits [std.py:90]()
2. Pool is closed [std.py:151]()
3. Remaining queue messages are drained [std.py:156-184]()
4. All tqdm instances are closed [std.py:188-191]()
5. Process exits with `sys.exit(0)` [std.py:192]()

**Sources**: [tqdm_multiprocess/std.py:48-51](), [tqdm_multiprocess/std.py:78](), [tqdm_multiprocess/std.py:149-192]()

---

## Relationship to multiprocessing.Pool

```mermaid
graph TB
    subgraph "Standard multiprocessing.Pool"
        StdPool["multiprocessing.Pool"]
        StdApply["apply_async()"]
        StdWorkers["Worker processes<br/>(isolated)"]
        StdConsole["Console output<br/>(corrupted when concurrent)"]
    end
    
    subgraph "TqdmMultiProcessPool"
        TqdmPool["TqdmMultiProcessPool"]
        WrapperFunc["task_wrapper()<br/>(injected automatically)"]
        Queues["Three Manager.Queue<br/>channels"]
        EventLoop["Event loop in main process<br/>(polls queues)"]
        UnifiedOutput["Unified console output<br/>(clean display)"]
    end
    
    TqdmPool -->|"contains"| StdPool
    TqdmPool -->|"wraps calls to"| StdApply
    TqdmPool -->|"injects"| WrapperFunc
    
    WrapperFunc -->|"communicates via"| Queues
    Queues -->|"polled by"| EventLoop
    EventLoop -->|"renders to"| UnifiedOutput
```

### Key Differences

| Aspect | `multiprocessing.Pool` | `TqdmMultiProcessPool` |
|--------|----------------------|----------------------|
| Progress bars | Each process writes to stdout (corruption) | Proxy objects send messages to main process |
| Logging | Each process writes to stderr (corruption) | Logging queue forwards to root logger |
| Task signature | User-defined | Must accept `tqdm_func` and `global_tqdm` parameters |
| Result collection | `get()` on `AsyncResult` objects | Automatic via event loop polling |
| Interrupt handling | Default behavior | Custom handler, graceful shutdown |
| API method | `apply_async()`, `map()`, `imap()`, etc. | Single `map()` method |

**Sources**: [tqdm_multiprocess/std.py:66-196](), [README.md:1-99]()

---

## When to Use TqdmMultiProcessPool

**Use `TqdmMultiProcessPool` when**:
- You need progress bars that update from multiple worker processes
- You want clean console output with logs and progress bars together
- You want a single global progress bar tracking aggregate completion
- You need nested progress bars within worker tasks
- You're willing to modify task functions to accept `tqdm_func` and `global_tqdm` parameters

**Use standard `multiprocessing.Pool` when**:
- You don't need progress visualization
- You can't modify task function signatures
- You need advanced Pool methods like `imap()`, `starmap()`, etc.
- You need maximum performance and can't afford queue message overhead
- Tasks complete very quickly (queue overhead may dominate)

**Important limitations** (see [README.md:6-8]()):
- `tqdm(iterator)` syntax is not supported; must use `total=` and `update()` manually
- Frequent updates can flood queues and slow down the main process event loop
- Task functions must be modified to accept the two additional parameters

**Sources**: [README.md:1-99](), [tqdm_multiprocess/std.py:66-196]()

---

# Page: Worker Task Functions

# Worker Task Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/basic_example.py](examples/basic_example.py)
- [tqdm_multiprocess/std.py](tqdm_multiprocess/std.py)

</details>



## Purpose and Scope

This page explains the required signature and structure for task functions used with `TqdmMultiProcessPool`. Worker task functions must follow specific conventions to integrate with the multiprocessing progress bar and logging system.

For information about the pool itself and the `map()` method, see [TqdmMultiProcessPool](#3.1). For details on how progress bars are managed and updated, see [Progress Bar Management](#3.3).

---

## Function Signature Requirements

All task functions executed in the worker process pool must accept two special parameters at the end of their parameter list: `tqdm_func` and `global_tqdm`. These parameters are automatically injected by the `task_wrapper` function in the main process.

### Required Signature Pattern

```mermaid
graph LR
    UserArgs["User-defined parameters"] --> TqdmFunc["tqdm_func parameter"]
    TqdmFunc --> GlobalTqdm["global_tqdm parameter"]
    
    subgraph "Task Function Signature"
        UserArgs
        TqdmFunc
        GlobalTqdm
    end
```

**Sources:** [tqdm_multiprocess/std.py:60-64](), [examples/basic_example.py:42-46]()

### Parameter Details

| Parameter | Type | Purpose | Injected By |
|-----------|------|---------|-------------|
| User arguments | Any | Task-specific data passed by the caller | User in task tuple |
| `tqdm_func` | `functools.partial` | Factory function for creating worker-specific progress bars | `task_wrapper` |
| `global_tqdm` | `GlobalMultiProcessTqdm` | Proxy for updating the shared global progress bar | `task_wrapper` |

**Sources:** [tqdm_multiprocess/std.py:60-64](), [README.md:20]()

---

## The tqdm_func Parameter

### What It Is

The `tqdm_func` parameter is a `functools.partial` object created by `task_wrapper` that wraps the `get_multi_tqdm` function. When called, it creates a `MultiProcessTqdm` proxy object that serializes all method calls into messages sent to the main process via a queue.

```mermaid
graph TB
    TaskWrapper["task_wrapper()"] --> CreatePartial["Create tqdm_partial"]
    CreatePartial --> PartialDef["partial(get_multi_tqdm, tqdm_queue, tqdms_list)"]
    PartialDef --> PassToTask["Pass as tqdm_func to user task"]
    
    UserTask["User Task Function"] --> CallTqdmFunc["Call tqdm_func(total=100, ...)"]
    CallTqdmFunc --> GetMultiTqdm["get_multi_tqdm()"]
    GetMultiTqdm --> CreateProxy["Create MultiProcessTqdm proxy"]
    CreateProxy --> SendInit["Send __init__ message to tqdm_queue"]
    
    style CreatePartial fill:#f9f9f9
    style CreateProxy fill:#f9f9f9
```

**Sources:** [tqdm_multiprocess/std.py:60-64](), [tqdm_multiprocess/std.py:41-46]()

### How to Use It

Call `tqdm_func` just like you would call `tqdm.tqdm`, but **you must set `total`** explicitly rather than passing an iterator. The current implementation does not support wrapping iterators.

**Valid usage:**
```python
def my_task(data_item, tqdm_func, global_tqdm):
    with tqdm_func(total=100, desc="Processing", dynamic_ncols=True) as progress:
        for i in range(100):
            # Do work
            progress.update()
    return result
```

**Invalid usage (not supported):**
```python
def my_task(data_item, tqdm_func, global_tqdm):
    # This will NOT work - iterators not supported
    for item in tqdm_func(my_list):
        process(item)
```

**Sources:** [README.md:6](), [README.md:20](), [examples/basic_example.py:17-35]()

### Why You Cannot Use tqdm Directly

If you call `tqdm.tqdm()` directly instead of using `tqdm_func`, the progress bar will be rendered in the worker process's console output, which will corrupt the display managed by the main process. The `tqdm_func` proxy ensures all rendering happens in the main process through queue-based message passing.

**Sources:** [tqdm_multiprocess/std.py:13-33](), [README.md:18-20]()

---

## The global_tqdm Parameter

### What It Is

The `global_tqdm` parameter is a `GlobalMultiProcessTqdm` proxy object that provides access to a single shared progress bar displayed in the main process. Unlike worker-specific progress bars created with `tqdm_func`, there is only one global progress bar shared across all workers.

```mermaid
graph TB
    TaskWrapper["task_wrapper()"] --> CreateGlobal["Create GlobalMultiProcessTqdm(global_tqdm_queue)"]
    CreateGlobal --> PassToTask["Pass as global_tqdm to user task"]
    
    Worker1["Worker Process 1"] --> Update1["global_tqdm.update()"]
    Worker2["Worker Process 2"] --> Update2["global_tqdm.update()"]
    WorkerN["Worker Process N"] --> UpdateN["global_tqdm.update()"]
    
    Update1 & Update2 & UpdateN --> Queue["global_tqdm_queue"]
    Queue --> MainProcess["Main Process Event Loop"]
    MainProcess --> ActualGlobal["Actual tqdm instance<br/>passed to map()"]
    
    style CreateGlobal fill:#f9f9f9
    style ActualGlobal fill:#f9f9f9
```

**Sources:** [tqdm_multiprocess/std.py:35-39](), [tqdm_multiprocess/std.py:63]()

### How to Use It

Call methods on `global_tqdm` just like a regular tqdm object. The most common operation is `update()` to increment the global progress counter.

**Example:**
```python
def my_task(item, tqdm_func, global_tqdm):
    with tqdm_func(total=50, desc=f"Item {item}") as local_progress:
        for i in range(50):
            process_step()
            local_progress.update(1)  # Update this worker's progress
            global_tqdm.update(1)     # Update shared global progress
```

The global progress bar is typically initialized with a total that represents the aggregate work across all tasks (e.g., `total_steps * task_count`).

**Sources:** [examples/basic_example.py:88-91](), [examples/basic_example.py:35]()

---

## Task Argument Structure

### How Tasks Are Defined

Tasks are passed to `TqdmMultiProcessPool.map()` as a list of tuples, where each tuple contains:
1. The task function reference
2. A tuple of arguments for that function (excluding `tqdm_func` and `global_tqdm`)

```mermaid
graph LR
    TaskList["Task List"] --> Task1["(function, args_tuple)"]
    TaskList --> Task2["(function, args_tuple)"]
    TaskList --> TaskN["(function, args_tuple)"]
    
    Task1 --> Func1["Function Reference"]
    Task1 --> Args1["(arg1, arg2, ...)"]
    
    MapMethod["pool.map()"] --> UnpackTask["for operation, args in tasks"]
    UnpackTask --> CreateWrapper["wrapper_args = (tqdm_queue, global_tqdm_queue, operation, *args)"]
    CreateWrapper --> ApplyAsync["apply_async(task_wrapper, wrapper_args)"]
    
    style TaskList fill:#f9f9f9
    style CreateWrapper fill:#f9f9f9
```

**Sources:** [tqdm_multiprocess/std.py:83-85](), [examples/basic_example.py:59]()

### Argument Flow Diagram

```mermaid
graph TB
    UserCode["User Code"] --> CreateTask["tasks = [(my_func, (arg1, arg2)), ...]"]
    CreateTask --> CallMap["pool.map(global_tqdm, tasks, ...)"]
    
    CallMap --> IterateTasks["For each (operation, args)"]
    IterateTasks --> BuildWrapper["wrapper_args = [tqdm_queue, global_tqdm_queue, operation] + list(args)"]
    BuildWrapper --> ApplyAsync["apply_async(task_wrapper, wrapper_args)"]
    
    ApplyAsync --> TaskWrapper["task_wrapper(tqdm_queue, global_tqdm_queue, operation, *args)"]
    TaskWrapper --> CreateProxies["Create tqdm_partial and global_tqdm proxies"]
    CreateProxies --> CallUserFunc["operation(*args, tqdm_partial, global_tqdm)"]
    
    CallUserFunc --> UserFunction["my_func(arg1, arg2, tqdm_func, global_tqdm)"]
    
    style CreateTask fill:#f9f9f9
    style TaskWrapper fill:#f9f9f9
    style UserFunction fill:#f9f9f9
```

**Sources:** [tqdm_multiprocess/std.py:60-64](), [tqdm_multiprocess/std.py:83-85]()

### Example Task List Creation

```python
# Task function definition
def process_item(item_id, config_dict, tqdm_func, global_tqdm):
    # Function body
    pass

# Create task list
tasks = [
    (process_item, (1, {"key": "value"})),
    (process_item, (2, {"key": "value"})),
    (process_item, (3, {"key": "value"})),
]

# Execute
results = pool.map(global_tqdm, tasks, error_callback, done_callback)
```

**Sources:** [examples/basic_example.py:59](), [README.md:87-91]()

---

## Return Values

Task functions should return a value that will be collected into the results list. The return value is also used to determine task success:

- If the return value evaluates to `False` (e.g., `False`, `None`, `0`, empty containers), the `error_callback` is invoked
- The `done_callback` is always invoked regardless of the return value

```mermaid
graph TB
    TaskComplete["Task Completes"] --> GetResult["async_result.get()"]
    GetResult --> StoreResult["task_results[i] = task_result"]
    StoreResult --> CheckResult{"if not task_result"}
    CheckResult -->|True| ErrorCB["on_error(task_result)"]
    CheckResult -->|False| DoneCB["on_done(task_result)"]
    ErrorCB --> DoneCB
    
    DoneCB --> Countdown["countdown -= 1"]
```

**Sources:** [tqdm_multiprocess/std.py:137-147]()

### Return Value Behavior Table

| Return Value | error_callback Called? | done_callback Called? | In results List? |
|--------------|------------------------|----------------------|------------------|
| `True` | No | Yes | Yes |
| `False` | Yes | Yes | Yes |
| `None` | Yes | Yes | Yes |
| `"result"` | No | Yes | Yes |
| `0` | Yes | Yes | Yes |
| `42` | No | Yes | Yes |

**Sources:** [tqdm_multiprocess/std.py:143-147]()

---

## Complete Function Examples

### Simple Task Function

```python
def simple_task(item_id, tqdm_func, global_tqdm):
    """Process a single item with progress tracking."""
    steps = 100
    with tqdm_func(total=steps, desc=f"Task {item_id}") as progress:
        for i in range(steps):
            # Simulate work
            time.sleep(0.01)
            progress.update(1)
            global_tqdm.update(1)
    return True
```

**Sources:** [examples/basic_example.py:70-74]()

### Task Function Calling Helper Functions

```python
def helper_function(data, tqdm_func, global_tqdm):
    """Helper that also needs tqdm_func and global_tqdm."""
    with tqdm_func(total=50, desc="Helper") as progress:
        for i in range(50):
            process(data[i])
            progress.update(1)
            global_tqdm.update(1)

def main_task(data_source, tqdm_func, global_tqdm):
    """Main task that calls helpers."""
    logger.info("Starting main task")
    
    # Load data
    data = load_data(data_source)
    
    # Pass tqdm_func and global_tqdm to helpers
    helper_function(data, tqdm_func, global_tqdm)
    
    return True
```

**Sources:** [examples/basic_example.py:14-38](), [examples/basic_example.py:42-46]()

---

## Common Patterns

### Nested Progress Bars

Worker processes can create multiple nested progress bars by calling `tqdm_func` multiple times. Each call creates a separate `MultiProcessTqdm` proxy with a unique ID.

```mermaid
graph TB
    TaskFunc["Task Function"] --> CreateOuter["tqdm_func(total=N) creates tqdm_id=0"]
    CreateOuter --> CreateMiddle["tqdm_func(total=M) creates tqdm_id=1"]
    CreateMiddle --> CreateInner["tqdm_func(total=K) creates tqdm_id=2"]
    
    CreateOuter --> SendInit0["Send (0, __init__) to queue"]
    CreateMiddle --> SendInit1["Send (1, __init__) to queue"]
    CreateInner --> SendInit2["Send (2, __init__) to queue"]
    
    SendInit0 & SendInit1 & SendInit2 --> MainProcess["Main Process"]
    MainProcess --> CreateActual["tqdms[process_id][tqdm_id] = tqdm.tqdm(...)"]
    CreateActual --> Display["Display nested bars"]
    
    style CreateOuter fill:#f9f9f9
    style CreateActual fill:#f9f9f9
```

**Sources:** [tqdm_multiprocess/std.py:41-46](), [examples/basic_example.py:17-35]()

**Example with three nested levels:**

```python
def task_with_nested_progress(data, tqdm_func, global_tqdm):
    outer_iterations = 2
    middle_iterations = 5
    inner_iterations = 100
    
    total_outer = outer_iterations * middle_iterations * inner_iterations
    with tqdm_func(total=total_outer, desc="outer") as progress3:
        for i in range(outer_iterations):
            
            total_middle = middle_iterations * inner_iterations
            with tqdm_func(total=total_middle, desc="middle") as progress2:
                for j in range(middle_iterations):
                    
                    with tqdm_func(total=inner_iterations, desc="inner") as progress1:
                        for k in range(inner_iterations):
                            # Do work
                            progress1.update()
                            progress2.update()
                            progress3.update()
                            global_tqdm.update()
    
    return True
```

**Sources:** [examples/basic_example.py:14-38]()

### Logging from Task Functions

Task functions can use the standard Python `logging` module. If `setup_logger_tqdm()` was called before creating the pool, log messages are automatically routed through the logging queue to the main process and written using `tqdm.write()` to prevent display corruption.

```python
import logging
logger = logging.getLogger(__name__)

def task_with_logging(item, tqdm_func, global_tqdm):
    logger.info(f"Processing item {item}")
    
    with tqdm_func(total=100) as progress:
        for i in range(100):
            if i % 25 == 0:
                logger.debug(f"Checkpoint at {i}")
            progress.update(1)
    
    logger.warning("Task completed with warnings")
    return True
```

**Sources:** [examples/basic_example.py:37-38](), [examples/basic_example.py:71-72](), [README.md:4]()

---

## Task Wrapper Implementation Details

The `task_wrapper` function is the bridge between user code and the multiprocessing infrastructure. Understanding its implementation helps clarify the parameter injection mechanism.

```mermaid
graph TB
    PoolMap["pool.map()"] --> AsyncApply["apply_async(task_wrapper, wrapper_args)"]
    
    AsyncApply --> TaskWrapper["task_wrapper(tqdm_queue, global_tqdm_queue, operation, *args)"]
    
    subgraph "Inside task_wrapper"
        InitList["tqdms_list = []"]
        InitList --> CreatePartial["tqdm_partial = partial(get_multi_tqdm, tqdm_queue, tqdms_list)"]
        CreatePartial --> CreateGlobal["global_tqdm = GlobalMultiProcessTqdm(global_tqdm_queue)"]
        CreateGlobal --> CallOp["return operation(*args, tqdm_partial, global_tqdm)"]
    end
    
    CallOp --> UserTask["User's task function executes"]
    
    style TaskWrapper fill:#f9f9f9
    style CallOp fill:#f9f9f9
```

**Sources:** [tqdm_multiprocess/std.py:60-64]()

### Implementation Reference

The complete `task_wrapper` implementation:

```python
def task_wrapper(tqdm_queue, global_tqdm_queue, operation, *args):
    tqdms_list = []
    tqdm_partial = partial(get_multi_tqdm, tqdm_queue, tqdms_list)
    global_tqdm = GlobalMultiProcessTqdm(global_tqdm_queue)
    return operation(*args, tqdm_partial, global_tqdm)
```

This shows that:
1. A fresh `tqdms_list` is created for each task execution
2. `tqdm_partial` is bound to this list and the `tqdm_queue`
3. `global_tqdm` is a new proxy instance for each task
4. The user's function is called with its original args plus the two special parameters

**Sources:** [tqdm_multiprocess/std.py:60-64]()

---

# Page: Progress Bar Management

# Progress Bar Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/basic_example.py](examples/basic_example.py)
- [tqdm_multiprocess/std.py](tqdm_multiprocess/std.py)

</details>



## Purpose and Scope

This document explains how progress bars work in the tqdm-multiprocess library's multiprocessing context. It covers the two types of progress bars available (worker-specific and global), how to create and update them, and the requirements and limitations imposed by the queue-based architecture.

For information about the task function signature that receives these progress bars, see [Worker Task Functions](#3.2). For details on the underlying queue communication mechanism, see [Queue-Based Communication](#5.2).

---

## Two Types of Progress Bars

The tqdm-multiprocess library provides two distinct types of progress bars, each serving a different purpose in the multiprocessing context:

```mermaid
graph TB
    subgraph MainProcess["Main Process"]
        GlobalTqdmInstance["Global tqdm Instance<br/>(created by user)"]
        
        subgraph WorkerBars["Worker-Specific tqdm Instances<br/>(created by main process)"]
            Worker1Bar1["Worker 1: Progress Bar 1"]
            Worker1Bar2["Worker 1: Progress Bar 2"]
            Worker2Bar1["Worker 2: Progress Bar 1"]
            WorkerNBarM["Worker N: Progress Bar M"]
        end
    end
    
    subgraph WorkerProcesses["Worker Processes"]
        subgraph W1["Worker Process 1"]
            W1Proxy1["MultiProcessTqdm Proxy 1"]
            W1Proxy2["MultiProcessTqdm Proxy 2"]
        end
        
        subgraph W2["Worker Process 2"]
            W2Proxy1["MultiProcessTqdm Proxy 1"]
        end
        
        subgraph WN["Worker Process N"]
            WNProxyM["MultiProcessTqdm Proxy M"]
        end
        
        W1Global["GlobalMultiProcessTqdm Proxy"]
        W2Global["GlobalMultiProcessTqdm Proxy"]
        WNGlobal["GlobalMultiProcessTqdm Proxy"]
    end
    
    subgraph Queues["Communication Queues"]
        TqdmQueue["tqdm_queue<br/>(worker-specific updates)"]
        GlobalTqdmQueue["global_tqdm_queue<br/>(global updates)"]
    end
    
    W1Proxy1 -.->|"update() calls"| TqdmQueue
    W1Proxy2 -.->|"update() calls"| TqdmQueue
    W2Proxy1 -.->|"update() calls"| TqdmQueue
    WNProxyM -.->|"update() calls"| TqdmQueue
    
    W1Global -.->|"update() calls"| GlobalTqdmQueue
    W2Global -.->|"update() calls"| GlobalTqdmQueue
    WNGlobal -.->|"update() calls"| GlobalTqdmQueue
    
    TqdmQueue -->|"processed by event loop"| Worker1Bar1
    TqdmQueue -->|"processed by event loop"| Worker1Bar2
    TqdmQueue -->|"processed by event loop"| Worker2Bar1
    TqdmQueue -->|"processed by event loop"| WorkerNBarM
    
    GlobalTqdmQueue -->|"processed by event loop"| GlobalTqdmInstance
```

**Sources:** [tqdm_multiprocess/std.py:13-39](), [README.md:2-3]()

### Worker-Specific Progress Bars

Worker-specific progress bars are created by individual worker processes to track their own task progress. Key characteristics:

| Characteristic | Description |
|---------------|-------------|
| **Creation** | Created using the `tqdm_func` parameter passed to task functions |
| **Scope** | Local to a specific worker process |
| **Multiplicity** | Each worker can create multiple progress bars (including nested bars) |
| **Display** | Rendered in the main process, organized by worker process ID |
| **Implementation** | `MultiProcessTqdm` proxy class [tqdm_multiprocess/std.py:13-33]() |
| **Queue** | Updates sent via `tqdm_queue` [tqdm_multiprocess/std.py:70]() |

**Sources:** [tqdm_multiprocess/std.py:13-33](), [tqdm_multiprocess/std.py:60-64]()

### Global Progress Bar

The global progress bar aggregates progress across all worker processes. Key characteristics:

| Characteristic | Description |
|---------------|-------------|
| **Creation** | Created by user in main process, passed to `pool.map()` |
| **Scope** | Shared across all worker processes |
| **Multiplicity** | Single instance per pool execution |
| **Display** | Rendered in the main process alongside worker bars |
| **Implementation** | `GlobalMultiProcessTqdm` proxy class [tqdm_multiprocess/std.py:35-39]() |
| **Queue** | Updates sent via `global_tqdm_queue` [tqdm_multiprocess/std.py:71]() |

**Sources:** [tqdm_multiprocess/std.py:35-39](), [examples/basic_example.py:61-63]()

---

## Creating Worker Progress Bars

Worker progress bars are created using the `tqdm_func` parameter that is automatically injected into task functions by the `task_wrapper` [tqdm_multiprocess/std.py:60-64]().

### Using tqdm_func

The `tqdm_func` parameter is a partial function bound to `get_multi_tqdm` [tqdm_multiprocess/std.py:41-46](). When called, it creates a `MultiProcessTqdm` proxy object:

```mermaid
sequenceDiagram
    participant TaskFunc as "Task Function"
    participant TqdmFunc as "tqdm_func<br/>(partial)"
    participant GetMultiTqdm as "get_multi_tqdm"
    participant MultiProcessTqdm as "MultiProcessTqdm"
    participant TqdmQueue as "tqdm_queue"
    participant MainProcess as "Main Process<br/>Event Loop"
    participant ActualTqdm as "Actual tqdm<br/>Instance"
    
    TaskFunc->>TqdmFunc: "tqdm_func(total=100, ...)"
    TqdmFunc->>GetMultiTqdm: "get_multi_tqdm(message_queue, tqdms_list, ...)"
    GetMultiTqdm->>GetMultiTqdm: "tqdm_id = len(tqdms_list)"
    GetMultiTqdm->>MultiProcessTqdm: "__init__(message_queue, tqdm_id, ...)"
    MultiProcessTqdm->>TqdmQueue: "put((tqdm_id, ('__init__', args, kwargs)))"
    MultiProcessTqdm-->>GetMultiTqdm: "multi_tqdm proxy"
    GetMultiTqdm->>GetMultiTqdm: "tqdms_list.append(multi_tqdm)"
    GetMultiTqdm-->>TqdmFunc: "multi_tqdm proxy"
    TqdmFunc-->>TaskFunc: "multi_tqdm proxy"
    
    Note over MainProcess: "Event loop polling..."
    MainProcess->>TqdmQueue: "get_nowait()"
    TqdmQueue-->>MainProcess: "(tqdm_id, message)"
    MainProcess->>ActualTqdm: "tqdm.tqdm(*args, **kwargs)"
    MainProcess->>MainProcess: "tqdms[process_id][tqdm_id] = tqdm_instance"
```

**Sources:** [tqdm_multiprocess/std.py:41-46](), [tqdm_multiprocess/std.py:60-64]()

### Initialization Requirements

**Critical:** Worker progress bars do **not** support iterator-based initialization. You must use the `total` parameter and update manually:

```python
# ❌ NOT SUPPORTED
for item in tqdm_func(items):
    process(item)

# ✅ CORRECT USAGE
with tqdm_func(total=len(items), dynamic_ncols=True) as progress:
    for item in items:
        process(item)
        progress.update()
```

All standard tqdm initialization parameters work except iterators:

| Parameter | Support | Notes |
|-----------|---------|-------|
| `total` | ✅ Required | Must be set explicitly |
| `desc` | ✅ Supported | Set description text |
| `dynamic_ncols` | ✅ Supported | Recommended for responsive display |
| `position` | ✅ Supported | Control vertical positioning |
| Iterator | ❌ Not Supported | Must use manual updates |

**Sources:** [README.md:6](), [README.md:20]()

### Context Manager Usage

Worker progress bars support context manager usage via `__enter__` and `__exit__` methods [tqdm_multiprocess/std.py:20-27]():

```mermaid
graph LR
    Enter["Worker: with tqdm_func(...)"] --> EnterProxy["MultiProcessTqdm.__enter__()"]
    EnterProxy --> EnterQueue["Queue: ('__enter__', args, kwargs)"]
    EnterQueue --> EnterMain["Main: tqdm_instance.__enter__()"]
    
    Exit["Worker: context exit"] --> ExitProxy["MultiProcessTqdm.__exit__()"]
    ExitProxy --> ExitQueue["Queue: ('__exit__', args, kwargs)"]
    ExitQueue --> ExitMain["Main: tqdm_instance.__exit__()"]
```

**Sources:** [tqdm_multiprocess/std.py:20-27](), [examples/basic_example.py:17-35]()

### Manual Updates

After creating a progress bar, update it manually using the `update()` method:

```python
def task_function(data, tqdm_func, global_tqdm):
    with tqdm_func(total=100, desc="Processing") as progress:
        for i in range(100):
            # Do work
            progress.update(1)  # Increment by 1
```

The `update()` method call is intercepted by `MultiProcessTqdm.__getattr__` [tqdm_multiprocess/std.py:29-33]() and sent as a queue message.

**Sources:** [tqdm_multiprocess/std.py:29-33](), [examples/basic_example.py:32-34]()

---

## Using the Global Progress Bar

The global progress bar is created in the main process and passed to all workers via the `global_tqdm` parameter.

### Global Progress Bar Lifecycle

```mermaid
flowchart TB
    CreateGlobal["Main Process:<br/>global_progress = tqdm.tqdm(total=N)"]
    PassToMap["pool.map(global_progress, tasks, ...)"]
    TaskWrapper["task_wrapper creates<br/>GlobalMultiProcessTqdm proxy"]
    InjectedParam["global_tqdm parameter<br/>injected into task"]
    WorkerUpdate["Worker calls:<br/>global_tqdm.update()"]
    QueueMessage["Message sent to<br/>global_tqdm_queue"]
    EventLoop["Event loop processes<br/>global queue"]
    ActualUpdate["Actual global_progress.update()<br/>called in main process"]
    
    CreateGlobal --> PassToMap
    PassToMap --> TaskWrapper
    TaskWrapper --> InjectedParam
    InjectedParam --> WorkerUpdate
    WorkerUpdate --> QueueMessage
    QueueMessage --> EventLoop
    EventLoop --> ActualUpdate
```

**Sources:** [examples/basic_example.py:61-63](), [tqdm_multiprocess/std.py:63](), [tqdm_multiprocess/std.py:119-131]()

### GlobalMultiProcessTqdm Proxy

The `GlobalMultiProcessTqdm` class [tqdm_multiprocess/std.py:35-39]() is a specialized proxy that:

- Does not send an `__init__` message (global bar already exists in main process)
- Uses a fixed `tqdm_id` of 0 (not process-specific)
- Forwards all method calls to the actual global tqdm instance via `global_tqdm_queue`

```mermaid
classDiagram
    class MultiProcessTqdm {
        +message_queue
        +tqdm_id
        +__init__(message_queue, tqdm_id, *args, **kwargs)
        +__enter__(*args, **kwargs)
        +__exit__(*args, **kwargs)
        +__getattr__(method_name)
    }
    
    class GlobalMultiProcessTqdm {
        +message_queue
        +tqdm_id = 0
        +__init__(message_queue)
    }
    
    MultiProcessTqdm <|-- GlobalMultiProcessTqdm : "Inherits from"
    
    note for GlobalMultiProcessTqdm "No initialization message sent<br/>Fixed tqdm_id = 0<br/>Does not call parent __init__"
```

**Sources:** [tqdm_multiprocess/std.py:35-39]()

### Common Global Progress Bar Patterns

**Pattern 1: Simple Aggregate Progress**
```python
# Main process
total_items = len(tasks) * items_per_task
with tqdm.tqdm(total=total_items) as global_progress:
    results = pool.map(global_progress, tasks, error_cb, done_cb)

# Worker process
def task(data, tqdm_func, global_tqdm):
    for item in data:
        process(item)
        global_tqdm.update()  # Increment global bar
```

**Pattern 2: Combined Worker and Global Updates**
```python
# Worker process - both bars updated simultaneously
def task(data, tqdm_func, global_tqdm):
    with tqdm_func(total=len(data), desc="Worker") as worker_progress:
        for item in data:
            process(item)
            worker_progress.update()  # Worker-specific progress
            global_tqdm.update()      # Global aggregate
```

**Sources:** [examples/basic_example.py:60-63](), [examples/basic_example.py:14-35]()

---

## Multiple and Nested Progress Bars

Each worker process can create multiple progress bars, including nested progress bars that track different levels of iteration.

### Creating Multiple Progress Bars

The `get_multi_tqdm` function [tqdm_multiprocess/std.py:41-46]() assigns a unique `tqdm_id` to each progress bar based on the length of `tqdms_list`:

```mermaid
graph TB
    Worker["Worker Process"] --> TqdmsList["tqdms_list = []"]
    
    TqdmsList --> Call1["tqdm_func(...)"]
    Call1 --> ID1["tqdm_id = 0"]
    ID1 --> Proxy1["MultiProcessTqdm(queue, 0, ...)"]
    Proxy1 --> Append1["tqdms_list.append(proxy)"]
    
    Append1 --> Call2["tqdm_func(...)"]
    Call2 --> ID2["tqdm_id = 1"]
    ID2 --> Proxy2["MultiProcessTqdm(queue, 1, ...)"]
    Proxy2 --> Append2["tqdms_list.append(proxy)"]
    
    Append2 --> Call3["tqdm_func(...)"]
    Call3 --> ID3["tqdm_id = 2"]
    ID3 --> Proxy3["MultiProcessTqdm(queue, 2, ...)"]
    Proxy3 --> Append3["tqdms_list.append(proxy)"]
```

**Sources:** [tqdm_multiprocess/std.py:41-46]()

### Nested Progress Bar Example

The basic example demonstrates three levels of nested progress bars [examples/basic_example.py:14-35]():

```mermaid
flowchart TB
    subgraph OuterLoop["Outer Loop (iterations3 = 2)"]
        Progress3["progress3: outer<br/>total = 100 * 5 * 2 = 1000"]
        
        subgraph MiddleLoop["Middle Loop (iterations2 = 5)"]
            Progress2["progress2: middle<br/>total = 100 * 5 = 500"]
            
            subgraph InnerLoop["Inner Loop (iterations1 = 100)"]
                Progress1["progress1: inner<br/>total = 100"]
                Work["sleep(0.01)<br/>progress1.update()<br/>progress2.update()<br/>progress3.update()<br/>global_tqdm.update()"]
            end
        end
    end
    
    Progress3 --> Progress2
    Progress2 --> Progress1
    Progress1 --> Work
```

Each nested level creates its own progress bar with `tqdm_func`, and all bars (including the global bar) are updated on each iteration of the innermost loop.

**Sources:** [examples/basic_example.py:14-35]()

### Display Organization by Process ID

In the main process event loop, worker progress bars are organized by process ID [tqdm_multiprocess/std.py:104-111]():

```python
# Data structure: tqdms[process_id][tqdm_id] = tqdm_instance
tqdms = {}

# When processing messages:
process_id = int(process_id[-1])  # Extract from process name
if process_id not in tqdms:
    tqdms[process_id] = {}

if method_name == "__init__":
    tqdms[process_id][tqdm_id] = tqdm.tqdm(*args, **kwargs)
else:
    getattr(tqdms[process_id][tqdm_id], method_name)(*args, **kwargs)
```

This creates a hierarchical structure:
- Level 1: Process ID (e.g., 0, 1, 2, 3)
- Level 2: Progress bar ID within that process (e.g., 0, 1, 2)

**Sources:** [tqdm_multiprocess/std.py:104-111]()

---

## Progress Bar Display and Updates

### Queue-Based Update Mechanism

All progress bar updates are transmitted through queues and processed by the main process event loop:

```mermaid
sequenceDiagram
    participant Worker as "Worker Process"
    participant Proxy as "MultiProcessTqdm Proxy"
    participant Queue as "tqdm_queue"
    participant EventLoop as "Event Loop"
    participant TqdmInstance as "Actual tqdm Instance"
    participant Console as "Console Display"
    
    Worker->>Proxy: "progress.update(1)"
    Proxy->>Proxy: "__getattr__('update')"
    Proxy->>Queue: "put((tqdm_id, (process_name, 'update', (1,), {})))"
    
    Note over EventLoop: "Non-blocking poll loop"
    EventLoop->>Queue: "get_nowait()"
    Queue-->>EventLoop: "(tqdm_id, message)"
    EventLoop->>EventLoop: "Extract process_id, method_name, args, kwargs"
    EventLoop->>TqdmInstance: "getattr(tqdm_instance, 'update')(1)"
    TqdmInstance->>Console: "Render updated progress bar"
```

**Sources:** [tqdm_multiprocess/std.py:29-33](), [tqdm_multiprocess/std.py:98-117]()

### Event Loop Processing

The main process runs a continuous event loop [tqdm_multiprocess/std.py:90-131]() that:

1. **Polls worker tqdm queue** [tqdm_multiprocess/std.py:98-117]():
   - Processes up to 1000 messages before checking other queues
   - Creates new tqdm instances on `__init__` messages
   - Forwards method calls to existing instances

2. **Polls global tqdm queue** [tqdm_multiprocess/std.py:119-131]():
   - Processes up to 1000 messages before checking other queues
   - Forwards all method calls to the global tqdm instance

3. **Checks task completion** [tqdm_multiprocess/std.py:134-147]():
   - Monitors `async_result.ready()` status
   - Triggers callbacks on completion

The loop continues until all tasks complete or termination is requested.

**Sources:** [tqdm_multiprocess/std.py:90-147]()

### Process Isolation and Main Process Rendering

**Critical architectural principle:** All actual `tqdm.tqdm` instances exist only in the main process. Worker processes only have proxy objects.

| Aspect | Worker Process | Main Process |
|--------|---------------|--------------|
| **Objects** | `MultiProcessTqdm` and `GlobalMultiProcessTqdm` proxies | Actual `tqdm.tqdm` instances |
| **Method calls** | Serialized to queue messages | Executed on real tqdm objects |
| **Display rendering** | None (no console access) | All progress bars rendered to console |
| **State** | Stateless (just message forwarders) | Maintains all progress bar state |

This architecture prevents console corruption that would occur if multiple processes wrote directly to the terminal.

**Sources:** [tqdm_multiprocess/std.py:13-46](), [tqdm_multiprocess/std.py:104-111]()

---

## Limitations and Performance Considerations

### Iterator Support

**Not Supported:** Direct iterator wrapping with `tqdm_func`:

```python
# ❌ This will NOT work
for item in tqdm_func(items):
    process(item)

# ❌ This will also NOT work
for item in tqdm_func(range(100)):
    process(item)
```

**Required Pattern:** Manual total and updates:

```python
# ✅ Correct approach
with tqdm_func(total=100, dynamic_ncols=True) as progress:
    for i in range(100):
        process(i)
        progress.update()
```

**Sources:** [README.md:6](), [README.md:20]()

### Queue Flooding and Performance

The Python multiprocessing queue has performance limitations. The event loop includes flood detection [tqdm_multiprocess/std.py:113-115](), [tqdm_multiprocess/std.py:127-129]():

```python
count = 0
while True:
    # Process message...
    count += 1
    if count > 1000:
        logger.info("Tqdm worker queue flood.")
```

**Best Practices to Avoid Queue Flooding:**

| Strategy | Description |
|----------|-------------|
| **Infrequent updates** | Update progress bars only periodically, not on every iteration |
| **Batch updates** | Call `update(n)` with larger increments less frequently |
| **Minimize nested updates** | Avoid updating all nested bars on innermost loop iterations |
| **Control update frequency** | Consider using `mininterval` parameter to throttle updates |

**Example of inefficient vs. efficient updates:**

```python
# ❌ Inefficient: Updates every iteration (10,000 queue messages)
with tqdm_func(total=10000) as progress:
    for i in range(10000):
        work()
        progress.update(1)

# ✅ Efficient: Batched updates (100 queue messages)
with tqdm_func(total=10000) as progress:
    for i in range(10000):
        work()
        if i % 100 == 0:
            progress.update(100)
```

**Sources:** [README.md:8](), [tqdm_multiprocess/std.py:113-115](), [tqdm_multiprocess/std.py:127-129]()

### Supported tqdm Methods

The `MultiProcessTqdm` proxy forwards any method call via `__getattr__` [tqdm_multiprocess/std.py:29-33](). All standard tqdm methods are supported:

| Method | Support | Usage |
|--------|---------|-------|
| `update(n)` | ✅ Fully supported | Increment progress |
| `set_description(desc)` | ✅ Fully supported | Change description text |
| `set_postfix(**kwargs)` | ✅ Fully supported | Add trailing information |
| `close()` | ✅ Fully supported | Explicitly close (context manager does this) |
| `refresh()` | ✅ Fully supported | Force display refresh |
| `reset(total)` | ✅ Fully supported | Reset progress to 0 |
| `clear()` | ✅ Fully supported | Clear display |
| `write(s)` | ✅ Fully supported | Write message without breaking bar |

**Sources:** [tqdm_multiprocess/std.py:29-33]()

---

## Summary

Progress bar management in tqdm-multiprocess operates through a queue-based proxy pattern:

1. **Worker-specific bars** are created with `tqdm_func` and tracked per-process with unique IDs
2. **Global bar** is created in main process and shared across all workers
3. All method calls are serialized to queue messages and processed by the main process event loop
4. Actual rendering occurs only in the main process, preventing console corruption
5. Manual updates with explicit `total` are required; iterator support is not available
6. Performance considerations require infrequent updates to avoid queue flooding

**Sources:** [tqdm_multiprocess/std.py:13-196](), [README.md:1-98](), [examples/basic_example.py:1-69]()

---

# Page: Logging Integration

# Logging Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/basic_example.py](examples/basic_example.py)
- [tqdm_multiprocess/logger.py](tqdm_multiprocess/logger.py)

</details>



## Purpose and Scope

This document explains how logging works across processes in tqdm-multiprocess and how to configure it to prevent console output corruption. The logging system enables worker processes to send log messages to the main process, where they are written to the console using `tqdm.write()` to avoid interfering with active progress bars.

For general progress bar management concepts, see [Progress Bar Management](#3.3). For detailed API documentation of logging functions, see [Logging Functions](#4.2). For the underlying queue architecture that enables logging, see [Queue-Based Communication](#5.2).

**Sources:** [README.md:1-98](), [tqdm_multiprocess/logger.py:1-98]()

## The Console Corruption Problem

When multiple processes write to the console simultaneously, output becomes garbled and progress bars are overwritten. Standard Python logging writes directly to stdout/stderr, which causes two problems in multiprocess environments:

1. **Direct writes bypass tqdm's display management**, causing log messages to overwrite progress bar lines
2. **Concurrent writes from multiple processes** produce interleaved, unreadable output

The tqdm-multiprocess logging system solves this by:
- Redirecting all worker process log messages through a queue to the main process
- Using `tqdm.write()` in the main process, which temporarily clears progress bars, writes the message, and redraws the bars

**Sources:** [README.md:4](), [tqdm_multiprocess/logger.py:70-98]()

## Logging Architecture Overview

The logging system uses a queue-based architecture where worker processes send log records to the main process for rendering:

```mermaid
graph TB
    subgraph MainProcess["Main Process"]
        RootLogger["Root Logger<br/>(logging.getLogger())"]
        TqdmHandler["TqdmHandler<br/>logging.StreamHandler"]
        FileHandler["FileHandler<br/>(optional)"]
        TqdmWrite["tqdm.write()"]
        Console["Console Output"]
        LogFile["Log File"]
    end
    
    subgraph LoggingQueue["Logging Queue Infrastructure"]
        LogQueue["logging_queue<br/>Manager.Queue()"]
    end
    
    subgraph WorkerProcess1["Worker Process 1"]
        W1Logger["Worker Logger<br/>(logging.getLogger())"]
        W1Handler["ChildProcessHandler"]
    end
    
    subgraph WorkerProcess2["Worker Process 2"]
        W2Logger["Worker Logger<br/>(logging.getLogger())"]
        W2Handler["ChildProcessHandler"]
    end
    
    subgraph WorkerProcessN["Worker Process N"]
        WNLogger["Worker Logger<br/>(logging.getLogger())"]
        WNHandler["ChildProcessHandler"]
    end
    
    W1Logger -->|"emit(record)"| W1Handler
    W2Logger -->|"emit(record)"| W2Handler
    WNLogger -->|"emit(record)"| WNHandler
    
    W1Handler -.->|"put(record)"| LogQueue
    W2Handler -.->|"put(record)"| LogQueue
    WNHandler -.->|"put(record)"| LogQueue
    
    LogQueue -.->|"get_nowait()"| RootLogger
    
    RootLogger -->|"handle(record)"| TqdmHandler
    RootLogger -->|"handle(record)"| FileHandler
    
    TqdmHandler -->|"format & write"| TqdmWrite
    TqdmWrite --> Console
    FileHandler --> LogFile
```

**Diagram: Logging Message Flow Architecture**

The main process event loop continuously polls the logging queue and forwards received records to the root logger, which dispatches them to configured handlers.

**Sources:** [tqdm_multiprocess/logger.py:49-98](), [tqdm_multiprocess/std.py:74-169]()

## Core Components

### Main Process Components

#### `setup_logger_tqdm(filepath, formatter)`

[tqdm_multiprocess/logger.py:78-98]()

Configures the root logger in the main process with:
- A `TqdmHandler` for console output (INFO level and above)
- An optional `FileHandler` for persistent logging (DEBUG level and above)
- A custom `LogFormatter` for timestamps and elapsed time

```python
# Usage
from tqdm_multiprocess.logger import setup_logger_tqdm
setup_logger_tqdm(logfile_path="app.log")
```

**Sources:** [tqdm_multiprocess/logger.py:78-98](), [examples/basic_example.py:67-68]()

#### `TqdmHandler`

[tqdm_multiprocess/logger.py:70-76]()

A custom `logging.StreamHandler` subclass that overrides `emit()` to use `tqdm.write()` instead of writing directly to stdout. This ensures log messages don't corrupt progress bars.

| Method | Behavior |
|--------|----------|
| `emit(record)` | Formats the log record and writes it using `tqdm.write()` |

**Sources:** [tqdm_multiprocess/logger.py:70-76]()

#### `LogFormatter`

[tqdm_multiprocess/logger.py:6-24]()

Formats log records with:
- Log level (INFO, WARNING, ERROR, etc.)
- Current timestamp
- Elapsed time since logger initialization
- The log message with proper indentation for multi-line messages

Example output format:
```
INFO - 12/25/23 14:30:15 - 0:00:05 - Info test message. ForkPoolWorker-1
```

**Sources:** [tqdm_multiprocess/logger.py:6-24]()

### Worker Process Components

#### `setup_logger_child_process(message_queue)`

[tqdm_multiprocess/logger.py:57-68]()

Called automatically by `TqdmMultiProcessPool` in each worker process during initialization. Configures the worker's root logger with a `ChildProcessHandler` that sends log records to the logging queue.

**Sources:** [tqdm_multiprocess/logger.py:57-68](), [tqdm_multiprocess/std.py:66-73]()

#### `ChildProcessHandler`

[tqdm_multiprocess/logger.py:49-55]()

A custom `logging.StreamHandler` subclass that intercepts log records and puts them onto the logging queue instead of writing them to stdout.

| Attribute | Type | Purpose |
|-----------|------|---------|
| `message_queue` | `multiprocessing.Queue` | The queue where log records are sent |

| Method | Behavior |
|--------|----------|
| `emit(record)` | Places the log record object onto the queue |

**Sources:** [tqdm_multiprocess/logger.py:49-55]()

## Logging Setup and Initialization

The following sequence diagram shows how logging is configured during pool initialization:

```mermaid
sequenceDiagram
    participant UserCode as "User Code"
    participant SetupFunc as "setup_logger_tqdm()"
    participant RootLogger as "Root Logger"
    participant Pool as "TqdmMultiProcessPool"
    participant Worker as "Worker Process"
    participant ChildSetup as "setup_logger_child_process()"
    participant LogQueue as "logging_queue"
    
    UserCode->>SetupFunc: "setup_logger_tqdm(filepath)"
    SetupFunc->>RootLogger: "Configure handlers"
    SetupFunc->>RootLogger: "Add TqdmHandler"
    SetupFunc->>RootLogger: "Add FileHandler (optional)"
    SetupFunc-->>UserCode: "Logger configured"
    
    UserCode->>Pool: "TqdmMultiProcessPool(process_count)"
    Pool->>LogQueue: "Create Manager.Queue()"
    Pool->>Worker: "Spawn worker process"
    
    Worker->>ChildSetup: "setup_logger_child_process(logging_queue)"
    ChildSetup->>Worker: "Create ChildProcessHandler"
    ChildSetup->>Worker: "Configure logger"
    Worker-->>Pool: "Worker ready"
    
    Note over Worker,LogQueue: Worker logs go to queue
    Note over LogQueue,RootLogger: Main process reads queue
```

**Diagram: Logging Configuration Sequence**

The main process must call `setup_logger_tqdm()` before creating the pool. The pool automatically configures worker process logging during worker initialization.

**Sources:** [examples/basic_example.py:66-69](), [tqdm_multiprocess/std.py:66-73]()

## Message Flow During Execution

### Worker Process Logging

Worker processes use standard Python logging:

```python
import logging
logger = logging.getLogger(__name__)

def worker_task(input_data, tqdm_func, global_tqdm):
    logger.debug("Debug message")   # Not shown (below INFO level)
    logger.info("Info message")      # Shown in console
    logger.warning("Warning")        # Shown in console
    logger.error("Error occurred")   # Shown in console
```

When a worker calls `logger.info()`, the following occurs:

```mermaid
flowchart LR
    LoggerCall["logger.info()"]
    CreateRecord["Create LogRecord"]
    ChildHandler["ChildProcessHandler.emit()"]
    QueuePut["message_queue.put(record)"]
    LoggingQueue["logging_queue"]
    
    LoggerCall --> CreateRecord
    CreateRecord --> ChildHandler
    ChildHandler --> QueuePut
    QueuePut -.-> LoggingQueue
```

**Diagram: Worker Logging Flow**

**Sources:** [examples/basic_example.py:43-44](), [tqdm_multiprocess/logger.py:54-55]()

### Main Process Log Processing

The main process event loop polls the logging queue and processes records:

[tqdm_multiprocess/std.py:132-136]()

```mermaid
flowchart TB
    EventLoop["Event Loop"]
    PollQueue["logging_queue.get_nowait()"]
    CheckEmpty{"Queue Empty?"}
    GetRecord["Retrieve LogRecord"]
    HandleRecord["root_logger.handle(record)"]
    TqdmHandler["TqdmHandler.emit()"]
    TqdmWrite["tqdm.write(message)"]
    FileHandler["FileHandler.emit()"]
    
    EventLoop --> PollQueue
    PollQueue --> CheckEmpty
    CheckEmpty -->|Yes| EventLoop
    CheckEmpty -->|No| GetRecord
    GetRecord --> HandleRecord
    HandleRecord --> TqdmHandler
    HandleRecord --> FileHandler
    TqdmHandler --> TqdmWrite
```

**Diagram: Main Process Log Processing**

The event loop runs continuously during `pool.map()` execution, processing log records as they arrive.

**Sources:** [tqdm_multiprocess/std.py:132-136](), [tqdm_multiprocess/logger.py:74-76]()

## Usage Example

Complete example showing logging integration with multiprocessing:

```python
import logging
from tqdm_multiprocess.logger import setup_logger_tqdm
from tqdm_multiprocess import TqdmMultiProcessPool

# Get logger instance
logger = logging.getLogger(__name__)

def worker_function(input_value, tqdm_func, global_tqdm):
    """Worker task with logging."""
    logger.info(f"Processing {input_value}")
    
    # Do work...
    
    logger.warning("Warning condition detected")
    return True

if __name__ == '__main__':
    # Step 1: Configure logging BEFORE creating pool
    setup_logger_tqdm(filepath="app.log")
    
    # Step 2: Create pool (automatically sets up worker logging)
    pool = TqdmMultiProcessPool(process_count=4)
    
    # Step 3: Run tasks (logs appear in console without corruption)
    tasks = [(worker_function, (i,)) for i in range(10)]
    results = pool.map(None, tasks, None, None)
```

**Sources:** [examples/basic_example.py:66-69](), [README.md:94-97]()

## Component Interaction Table

| Component | Location | Role | Communicates With |
|-----------|----------|------|-------------------|
| `setup_logger_tqdm()` | [tqdm_multiprocess/logger.py:78-98]() | Configures main process logger | Root logger |
| `TqdmHandler` | [tqdm_multiprocess/logger.py:70-76]() | Writes logs using tqdm.write() | tqdm library |
| `LogFormatter` | [tqdm_multiprocess/logger.py:6-24]() | Formats log messages | Handlers |
| `setup_logger_child_process()` | [tqdm_multiprocess/logger.py:57-68]() | Configures worker logger | Worker logger, ChildProcessHandler |
| `ChildProcessHandler` | [tqdm_multiprocess/logger.py:49-55]() | Sends log records to queue | `logging_queue` |
| Event Loop | [tqdm_multiprocess/std.py:132-136]() | Polls and processes log records | `logging_queue`, root logger |

**Sources:** [tqdm_multiprocess/logger.py:1-98](), [tqdm_multiprocess/std.py:132-136]()

## Log Levels

The logging system uses standard Python logging levels with the following defaults:

| Level | Worker Process | Main Process Console | Main Process File |
|-------|----------------|---------------------|-------------------|
| DEBUG | Captured | Not shown | Logged |
| INFO | Captured | Shown | Logged |
| WARNING | Captured | Shown | Logged |
| ERROR | Captured | Shown | Logged |
| CRITICAL | Captured | Shown | Logged |

Worker processes capture all log levels (DEBUG and above) via `ChildProcessHandler`, but the main process `TqdmHandler` filters to INFO and above for console output. File logging (if configured) captures all DEBUG and above.

**Sources:** [tqdm_multiprocess/logger.py:67](), [tqdm_multiprocess/logger.py:90](), [tqdm_multiprocess/logger.py:96]()

## Best Practices

### Setup Order

Always call `setup_logger_tqdm()` before creating `TqdmMultiProcessPool`:

```python
# CORRECT
setup_logger_tqdm("app.log")
pool = TqdmMultiProcessPool(4)

# INCORRECT - pool workers won't have proper logging
pool = TqdmMultiProcessPool(4)
setup_logger_tqdm("app.log")
```

**Sources:** [examples/basic_example.py:66-69]()

### Logging Frequency

Similar to progress bar updates, excessive logging can flood the queue and degrade performance. Avoid logging inside tight inner loops:

```python
# Avoid this
for i in range(1000000):
    logger.info(f"Iteration {i}")  # Too frequent

# Better
for i in range(1000000):
    if i % 10000 == 0:
        logger.info(f"Progress: {i}/1000000")  # Reasonable frequency
```

**Sources:** [README.md:8](), [examples/basic_example.py:29]()

### Custom Formatters

You can provide a custom formatter to `setup_logger_tqdm()`:

```python
from tqdm_multiprocess.logger import LogFormatter, setup_logger_tqdm

class CustomFormatter(LogFormatter):
    def format(self, record):
        # Custom formatting logic
        return f"[{record.levelname}] {record.getMessage()}"

setup_logger_tqdm(filepath="app.log", formatter=CustomFormatter())
```

**Sources:** [tqdm_multiprocess/logger.py:78](), [tqdm_multiprocess/logger.py:6-24]()

## Summary

The logging integration system provides:

1. **Queue-based message passing** from workers to main process
2. **Console corruption prevention** via `tqdm.write()`
3. **Automatic worker configuration** during pool initialization
4. **Dual output support** (console via `TqdmHandler`, file via `FileHandler`)
5. **Standard logging API** - workers use normal Python logging

The system requires only a single setup call (`setup_logger_tqdm()`) in user code. All other configuration happens automatically when the pool is created and workers are spawned.

**Sources:** [README.md:4](), [tqdm_multiprocess/logger.py:1-98](), [tqdm_multiprocess/std.py:66-73]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [tqdm_multiprocess/logger.py](tqdm_multiprocess/logger.py)
- [tqdm_multiprocess/std.py](tqdm_multiprocess/std.py)

</details>



This document provides comprehensive reference documentation for all public classes, methods, and functions in the tqdm-multiprocess library. It covers the main `TqdmMultiProcessPool` class, logging configuration functions, proxy classes, and internal helper functions.

For conceptual explanations of how these components work together, see [Core Concepts](#3). For architectural details about the queue-based communication system, see [Architecture](#5).

---

## Public API Overview

The tqdm-multiprocess library exposes a small, focused public API consisting of two primary entry points and several supporting classes:

```mermaid
graph TB
    subgraph PublicAPI["Public API (Exported via __init__.py)"]
        TMP["TqdmMultiProcessPool<br/>(from std.py)"]
        SLT["setup_logger_tqdm()<br/>(from logger.py)"]
    end
    
    subgraph ProxyClasses["Proxy Classes (Used Internally)"]
        MPT["MultiProcessTqdm<br/>(std.py:13-33)"]
        GMPT["GlobalMultiProcessTqdm<br/>(std.py:35-39)"]
    end
    
    subgraph HelperFunctions["Helper Functions"]
        GMF["get_multi_tqdm()<br/>(std.py:41-46)"]
        TW["task_wrapper()<br/>(std.py:60-64)"]
        IW["init_worker()<br/>(std.py:56-58)"]
        SH["handler()<br/>(std.py:49-51)"]
    end
    
    subgraph LoggingClasses["Logging Infrastructure"]
        LF["LogFormatter<br/>(logger.py:6-24)"]
        TH["TqdmHandler<br/>(logger.py:70-76)"]
        CPH["ChildProcessHandler<br/>(logger.py:49-55)"]
        SLCP["setup_logger_child_process()<br/>(logger.py:57-68)"]
    end
    
    TMP -->|creates| MPT
    TMP -->|creates| GMPT
    TMP -->|uses| TW
    TMP -->|uses| IW
    TMP -->|uses| SH
    
    TW -->|uses| GMF
    IW -->|uses| SLCP
    
    SLT -->|uses| LF
    SLT -->|uses| TH
    
    SLCP -->|uses| CPH
    
    style TMP fill:#e1f5ff,stroke:#333,stroke-width:3px
    style SLT fill:#e1f5ff,stroke:#333,stroke-width:3px
    style MPT fill:#fff4e1,stroke:#333,stroke-width:2px
    style GMPT fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Sources**: [tqdm_multiprocess/__init__.py](), [tqdm_multiprocess/std.py:1-196](), [tqdm_multiprocess/logger.py:1-98]()

---

## 4.1 TqdmMultiProcessPool Class

The `TqdmMultiProcessPool` class is the primary interface for creating and managing a multiprocess pool with integrated tqdm progress bars and logging.

### Class Definition

Defined in [tqdm_multiprocess/std.py:66-196]()

```mermaid
classDiagram
    class TqdmMultiProcessPool {
        +mp_manager: Manager
        +logging_queue: Queue
        +tqdm_queue: Queue
        +global_tqdm_queue: Queue
        +process_count: int
        +mp_pool: Pool
        +previous_signal_int: signal
        +__init__(process_count)
        +map(global_tqdm, tasks, on_error, on_done)
    }
    
    class Manager {
        +Queue()
    }
    
    class Pool {
        +apply_async()
        +close()
    }
    
    TqdmMultiProcessPool --> Manager : "creates"
    TqdmMultiProcessPool --> Pool : "manages"
    Manager --> Queue : "provides"
```

**Sources**: [tqdm_multiprocess/std.py:66-196]()

### Constructor

**Signature**: `__init__(self, process_count)`

**Location**: [tqdm_multiprocess/std.py:67-74]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `process_count` | `int` | Number of worker processes to spawn in the pool |

**Behavior**:
1. Creates a `multiprocessing.Manager()` instance and stores it in `self.mp_manager`
2. Creates three queues via the manager:
   - `self.logging_queue` - for log records from workers
   - `self.tqdm_queue` - for worker-specific tqdm updates
   - `self.global_tqdm_queue` - for global tqdm updates
3. Stores `process_count` in `self.process_count`
4. Creates a partial function wrapping `init_worker` with the logging queue
5. Creates a `multiprocessing.Pool` with the specified process count and worker initialization function

**Example**:
```python
pool = TqdmMultiProcessPool(process_count=4)
```

**Sources**: [tqdm_multiprocess/std.py:67-74]()

### map() Method

**Signature**: `map(self, global_tqdm, tasks, on_error, on_done)`

**Location**: [tqdm_multiprocess/std.py:76-196]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `global_tqdm` | `tqdm.tqdm` or `None` | A tqdm instance for aggregate progress across all tasks |
| `tasks` | `list[tuple]` | List of tuples in format `(function, args_tuple)` where function has signature `func(*args, tqdm_func, global_tqdm)` |
| `on_error` | `callable` | Callback function invoked when a task returns a falsy value; receives the task result as argument |
| `on_done` | `callable` | Callback function invoked when a task completes; receives the task result as argument |

**Returns**: `list` - Results from all tasks in the same order as the input task list

**Behavior Flow**:

```mermaid
flowchart TD
    Start["map() called"] --> SetupSignal["Save previous SIGINT handler<br/>Install custom handler()<br/>(std.py:78)"]
    SetupSignal --> InitStructures["Initialize tqdms dict<br/>async_results list<br/>completion_status list<br/>task_results list<br/>(std.py:80-89)"]
    
    InitStructures --> SubmitTasks["For each task:<br/>Create wrapper_args tuple<br/>Call apply_async(task_wrapper)<br/>(std.py:83-85)"]
    
    SubmitTasks --> EventLoop["Enter event loop<br/>while countdown > 0 and not terminate<br/>(std.py:90)"]
    
    EventLoop --> PollLogging["Try get_nowait() from logging_queue<br/>Forward to logger<br/>(std.py:92-96)"]
    
    PollLogging --> PollTqdm["Try get_nowait() from tqdm_queue<br/>Parse (tqdm_id, message)<br/>Update or create tqdm instances<br/>(std.py:99-117)"]
    
    PollTqdm --> PollGlobal["Try get_nowait() from global_tqdm_queue<br/>Call methods on global_tqdm<br/>(std.py:120-131)"]
    
    PollGlobal --> CheckCompletion["Check async_results for completion<br/>Call on_error if falsy result<br/>Call on_done always<br/>(std.py:134-147)"]
    
    CheckCompletion --> CheckTerminate{"terminate flag?"}
    CheckTerminate -->|Yes| ClosePool["Close pool<br/>(std.py:150-151)"]
    CheckTerminate -->|No| CheckCountdown{"countdown > 0?"}
    CheckCountdown -->|Yes| EventLoop
    CheckCountdown -->|No| DrainQueues
    
    ClosePool --> DrainQueues["Drain remaining messages<br/>from all queues<br/>(std.py:156-184)"]
    
    DrainQueues --> CheckTerminate2{"terminate flag?"}
    CheckTerminate2 -->|Yes| Shutdown["Close all tqdm instances<br/>sys.exit(0)<br/>(std.py:186-192)"]
    CheckTerminate2 -->|No| RestoreSignal["Restore previous SIGINT<br/>(std.py:194)"]
    
    RestoreSignal --> Return["Return task_results<br/>(std.py:196)"]
    Shutdown --> End["Exit"]
    Return --> End
```

**Key Implementation Details**:

1. **Signal Handling**: Installs a custom `SIGINT` handler to enable graceful shutdown on Ctrl-C [tqdm_multiprocess/std.py:78]()
2. **Queue Flooding Detection**: Logs a warning if more than 1000 messages are processed in a single polling cycle [tqdm_multiprocess/std.py:114-115, 128-129]()
3. **Process ID Extraction**: Extracts process number from process name (e.g., "ForkPoolWorker-3" → 3) using `int(process_id[-1])` [tqdm_multiprocess/std.py:104]()
4. **Error vs. Done Callbacks**: `on_error` is only called if `task_result` is falsy; `on_done` is always called [tqdm_multiprocess/std.py:144-147]()
5. **Queue Draining**: After task completion, drains all queues to process remaining messages [tqdm_multiprocess/std.py:156-184]()

**Sources**: [tqdm_multiprocess/std.py:76-196]()

---

## 4.2 Logging Functions

The logging subsystem provides tqdm-compatible logging handlers and configuration functions.

### setup_logger_tqdm()

**Signature**: `setup_logger_tqdm(filepath=None, formatter=LogFormatter())`

**Location**: [tqdm_multiprocess/logger.py:78-98]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `filepath` | `str` or `None` | `None` | Optional path to a log file; if provided, creates a file handler |
| `formatter` | `LogFormatter` | `LogFormatter()` | Formatter instance for log messages |

**Returns**: `None`

**Behavior**:
1. Gets the root logger via `logging.getLogger()`
2. Sets logger level to `DEBUG`
3. Disables propagation (`logger.propagate = False`)
4. Clears existing handlers
5. If `filepath` is provided, creates a `FileHandler` at `DEBUG` level
6. Creates a `TqdmHandler` at `INFO` level for console output
7. Applies the formatter to both handlers

**Usage**:
```python
from tqdm_multiprocess.logger import setup_logger_tqdm
setup_logger_tqdm("my_log_file.log")
```

**Sources**: [tqdm_multiprocess/logger.py:78-98]()

### LogFormatter Class

**Location**: [tqdm_multiprocess/logger.py:6-24]()

Custom formatter that adds elapsed time information to log messages.

| Attribute | Type | Description |
|-----------|------|-------------|
| `start_time` | `float` | Timestamp when formatter was created (via `time.time()`) |

| Method | Description |
|--------|-------------|
| `format(record)` | Formats a log record with levelname, timestamp, elapsed time, and message |
| `reset_time()` | Resets `start_time` to current time |

**Format Output**: `{LEVELNAME} - {DATE TIME} - {ELAPSED_TIMEDELTA} - {MESSAGE}`

**Example Output**: `INFO - 12/25/23 14:30:45 - 0:02:15 - Task completed`

**Sources**: [tqdm_multiprocess/logger.py:6-24]()

### TqdmHandler Class

**Location**: [tqdm_multiprocess/logger.py:70-76]()

Logging handler that uses `tqdm.write()` to output messages without interfering with progress bars.

| Method | Description |
|--------|-------------|
| `emit(record)` | Formats the record and writes it using `tqdm.write()` |

**Sources**: [tqdm_multiprocess/logger.py:70-76]()

### ChildProcessHandler Class

**Location**: [tqdm_multiprocess/logger.py:49-55]()

Logging handler used in worker processes to send log records through a queue to the main process.

| Attribute | Type | Description |
|-----------|------|-------------|
| `message_queue` | `Queue` | Queue for sending log records |

| Method | Description |
|--------|-------------|
| `emit(record)` | Puts the log record onto the message queue |

**Sources**: [tqdm_multiprocess/logger.py:49-55]()

### setup_logger_child_process()

**Signature**: `setup_logger_child_process(message_queue)`

**Location**: [tqdm_multiprocess/logger.py:57-68]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `message_queue` | `Queue` | Queue for sending log records to main process |

**Behavior**:
1. Gets the root logger
2. Sets level to `DEBUG`
3. Disables propagation
4. Clears existing handlers
5. Creates a `ChildProcessHandler` with the provided queue
6. Sets handler level to `INFO`
7. Adds handler to logger

Called automatically by `init_worker()` when worker processes are initialized.

**Sources**: [tqdm_multiprocess/logger.py:57-68]()

### Logging Communication Architecture

```mermaid
flowchart LR
    subgraph MainProcess["Main Process"]
        RootLogger["Root Logger<br/>(configured by setup_logger_tqdm)"]
        TqdmHndlr["TqdmHandler<br/>(logger.py:70-76)"]
        FileHndlr["FileHandler<br/>(optional)"]
        Console["Console<br/>(via tqdm.write)"]
        LogFile["Log File"]
    end
    
    subgraph WorkerProcess["Worker Process"]
        ChildLogger["Child Logger<br/>(configured by setup_logger_child_process)"]
        CPHndlr["ChildProcessHandler<br/>(logger.py:49-55)"]
    end
    
    subgraph IPC["Inter-Process Communication"]
        LogQueue["logging_queue<br/>(Manager.Queue)"]
    end
    
    ChildLogger --> CPHndlr
    CPHndlr -->|"emit() puts LogRecord"| LogQueue
    LogQueue -->|"get_nowait() in event loop<br/>(std.py:93-94)"| RootLogger
    RootLogger --> TqdmHndlr
    RootLogger --> FileHndlr
    TqdmHndlr -->|"tqdm.write()"| Console
    FileHndlr --> LogFile
```

**Sources**: [tqdm_multiprocess/logger.py:1-98](), [tqdm_multiprocess/std.py:56-58, 92-96]()

---

## 4.3 Proxy Classes

The proxy classes implement the proxy pattern to redirect tqdm method calls from worker processes to the main process through queues.

### MultiProcessTqdm Class

**Location**: [tqdm_multiprocess/std.py:13-33]()

Proxy class that mimics a tqdm instance but sends method calls through a queue.

| Attribute | Type | Description |
|-----------|------|-------------|
| `message_queue` | `Queue` | Queue for sending tqdm method calls |
| `tqdm_id` | `int` | Unique identifier for this tqdm instance |

**Constructor**: `__init__(self, message_queue, tqdm_id, *args, **kwargs)`
- Stores `message_queue` and `tqdm_id`
- Sends an `__init__` message with args and kwargs to the queue

**Special Methods**:

| Method | Behavior |
|--------|----------|
| `__enter__(*args, **kwargs)` | Sends `__enter__` message to queue, returns `self` |
| `__exit__(*args, **kwargs)` | Sends `__exit__` message to queue |
| `__getattr__(method_name)` | Returns a function that sends method calls to queue |

**Message Format**:

Each message placed on the queue is a tuple: `(tqdm_id, (process_name, method_name, args, kwargs))`

**Example Message Sequence**:
```python
# In worker process:
with tqdm_func(total=100, desc="Progress") as pbar:
    pbar.update(10)
    pbar.set_description("Processing")

# Messages sent to tqdm_queue:
# (0, ("ForkPoolWorker-1", "__init__", (), {"total": 100, "desc": "Progress"}))
# (0, ("ForkPoolWorker-1", "__enter__", (), {}))
# (0, ("ForkPoolWorker-1", "update", (10,), {}))
# (0, ("ForkPoolWorker-1", "set_description", ("Processing",), {}))
# (0, ("ForkPoolWorker-1", "__exit__", (None, None, None), {}))
```

**Sources**: [tqdm_multiprocess/std.py:13-33]()

### GlobalMultiProcessTqdm Class

**Location**: [tqdm_multiprocess/std.py:35-39]()

Specialized proxy for the global tqdm instance, inherits from `MultiProcessTqdm`.

```mermaid
classDiagram
    class MultiProcessTqdm {
        +message_queue
        +tqdm_id
        +__init__(message_queue, tqdm_id, *args, **kwargs)
        +__enter__()
        +__exit__()
        +__getattr__(method_name)
    }
    
    class GlobalMultiProcessTqdm {
        +message_queue
        +tqdm_id = 0
        +__init__(message_queue)
    }
    
    GlobalMultiProcessTqdm --|> MultiProcessTqdm : "inherits"
```

**Key Differences from MultiProcessTqdm**:
1. Does not call parent `__init__`, so no initialization message is sent
2. Always sets `tqdm_id` to `0` (not applicable since there's only one global instance)
3. Constructor only takes `message_queue`, not `tqdm_id` or tqdm arguments

**Rationale**: The global tqdm instance is created in the main process before workers start, so workers only need to send update messages, not create the instance.

**Sources**: [tqdm_multiprocess/std.py:35-39]()

### Proxy Method Call Flow

```mermaid
sequenceDiagram
    participant Worker as Worker Process
    participant Proxy as MultiProcessTqdm/GlobalMultiProcessTqdm
    participant Queue as tqdm_queue/global_tqdm_queue
    participant EventLoop as Event Loop (Main Process)
    participant RealTqdm as Real tqdm Instance
    
    Worker->>Proxy: proxy.update(10)
    Proxy->>Proxy: __getattr__("update")
    Proxy->>Proxy: _missing(10)
    Proxy->>Queue: put((tqdm_id, (process_name, "update", (10,), {})))
    
    Note over EventLoop: Polling loop iteration
    EventLoop->>Queue: get_nowait()
    Queue-->>EventLoop: (tqdm_id, message)
    EventLoop->>EventLoop: Parse message
    EventLoop->>RealTqdm: getattr(real_tqdm, "update")(10)
    RealTqdm->>RealTqdm: Execute actual update
    
    Note over RealTqdm: Display updated on console
```

**Sources**: [tqdm_multiprocess/std.py:13-39, 99-117, 120-131]()

---

## 4.4 Task Wrapper and Helper Functions

These internal functions support the core multiprocessing functionality.

### task_wrapper()

**Signature**: `task_wrapper(tqdm_queue, global_tqdm_queue, operation, *args)`

**Location**: [tqdm_multiprocess/std.py:60-64]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `tqdm_queue` | `Queue` | Queue for worker-specific tqdm updates |
| `global_tqdm_queue` | `Queue` | Queue for global tqdm updates |
| `operation` | `callable` | User's task function |
| `*args` | tuple | Arguments to pass to the user's task function |

**Returns**: Return value from `operation(*args, tqdm_partial, global_tqdm)`

**Behavior**:
1. Creates an empty list `tqdms_list` to track tqdm instances
2. Creates a partial function `tqdm_partial` by binding `get_multi_tqdm` with `tqdm_queue` and `tqdms_list`
3. Creates a `GlobalMultiProcessTqdm` instance with `global_tqdm_queue`
4. Calls `operation(*args, tqdm_partial, global_tqdm)` and returns the result

**Purpose**: This wrapper is called by `apply_async()` in worker processes. It injects the `tqdm_func` and `global_tqdm` parameters that user task functions expect.

**Sources**: [tqdm_multiprocess/std.py:60-64]()

### get_multi_tqdm()

**Signature**: `get_multi_tqdm(message_queue, tqdms_list, *args, **kwargs)`

**Location**: [tqdm_multiprocess/std.py:41-46]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `message_queue` | `Queue` | Queue for sending tqdm messages |
| `tqdms_list` | `list` | List to track created tqdm instances |
| `*args` | tuple | Arguments to pass to tqdm constructor |
| `**kwargs` | dict | Keyword arguments to pass to tqdm constructor |

**Returns**: `MultiProcessTqdm` instance

**Behavior**:
1. Assigns `tqdm_id = len(tqdms_list)` to generate a unique ID
2. Creates a `MultiProcessTqdm(message_queue, tqdm_id, *args, **kwargs)`
3. Appends the created instance to `tqdms_list`
4. Returns the instance

**Purpose**: This function is used as `tqdm_func` in user code. It creates unique proxy instances for each tqdm progress bar.

**Sources**: [tqdm_multiprocess/std.py:41-46]()

### Function Call Chain

```mermaid
flowchart TD
    MapMethod["TqdmMultiProcessPool.map()<br/>(std.py:76)"] --> ApplyAsync["mp_pool.apply_async()<br/>(std.py:85)"]
    
    ApplyAsync --> TaskWrapper["task_wrapper() executes<br/>in worker process<br/>(std.py:60-64)"]
    
    TaskWrapper --> CreatePartial["Create tqdm_partial<br/>= partial(get_multi_tqdm, tqdm_queue, tqdms_list)<br/>(std.py:62)"]
    
    TaskWrapper --> CreateGlobal["Create global_tqdm<br/>= GlobalMultiProcessTqdm(global_tqdm_queue)<br/>(std.py:63)"]
    
    CreatePartial --> CallOperation["Call operation(*args, tqdm_partial, global_tqdm)<br/>(std.py:64)"]
    CreateGlobal --> CallOperation
    
    CallOperation --> UserCode["User task function executes"]
    
    UserCode --> CallTqdmFunc["Calls tqdm_func(total=100)<br/>(i.e., tqdm_partial)"]
    
    CallTqdmFunc --> GetMultiTqdm["get_multi_tqdm() executes<br/>(std.py:41-46)"]
    
    GetMultiTqdm --> CreateProxy["Creates MultiProcessTqdm<br/>with unique tqdm_id<br/>(std.py:44)"]
    
    CreateProxy --> ReturnProxy["Returns proxy to user code"]
```

**Sources**: [tqdm_multiprocess/std.py:41-64, 76-85]()

### init_worker()

**Signature**: `init_worker(logging_queue)`

**Location**: [tqdm_multiprocess/std.py:56-58]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `logging_queue` | `Queue` | Queue for sending log records to main process |

**Returns**: `None`

**Behavior**:
1. Calls `setup_logger_child_process(logging_queue)` to configure logging
2. Sets the `SIGINT` signal handler to `SIG_IGN` (ignore)

**Purpose**: This function is called once when each worker process starts (passed to `multiprocessing.Pool` constructor). It:
- Configures logging to use the queue-based handler
- Prevents worker processes from handling Ctrl-C (only main process handles it)

**Sources**: [tqdm_multiprocess/std.py:56-58, 73-74]()

### handler()

**Signature**: `handler(signal_received, frame)`

**Location**: [tqdm_multiprocess/std.py:49-51]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `signal_received` | `int` | Signal number |
| `frame` | `frame` | Current stack frame |

**Returns**: `None`

**Behavior**: Sets the global `terminate` flag to `True`

**Purpose**: Custom signal handler installed by `map()` method to handle `SIGINT` (Ctrl-C). When triggered, it sets the terminate flag, which causes the event loop to exit gracefully.

**Global Variable**: `terminate` (module-level boolean, initialized to `False` at [tqdm_multiprocess/std.py:48]())

**Sources**: [tqdm_multiprocess/std.py:48-51, 78]()

---

## Message Format Specifications

### Tqdm Queue Message Format

Messages on `tqdm_queue` and `global_tqdm_queue` follow this structure:

```mermaid
graph LR
    Message["(tqdm_id, tqdm_message)"]
    TqdmMessage["(process_name, method_name, args, kwargs)"]
    
    Message --> TqdmID["tqdm_id: int"]
    Message --> TqdmMessage
    TqdmMessage --> ProcessName["process_name: str<br/>e.g., 'ForkPoolWorker-1'"]
    TqdmMessage --> MethodName["method_name: str<br/>e.g., '__init__', 'update', 'set_description'"]
    TqdmMessage --> Args["args: tuple<br/>positional arguments"]
    TqdmMessage --> Kwargs["kwargs: dict<br/>keyword arguments"]
```

**Examples**:

| Method Call in Worker | Message Tuple |
|----------------------|---------------|
| `tqdm_func(total=100, desc="Progress")` | `(0, ("ForkPoolWorker-1", "__init__", (), {"total": 100, "desc": "Progress"}))` |
| `progress.update(5)` | `(0, ("ForkPoolWorker-1", "update", (5,), {}))` |
| `progress.set_description("Loading")` | `(0, ("ForkPoolWorker-1", "set_description", ("Loading",), {}))` |
| `global_tqdm.update(1)` | `(0, ("ForkPoolWorker-2", "update", (1,), {}))` |

**Processing in Main Process**: See [tqdm_multiprocess/std.py:99-117]() for tqdm_queue processing and [tqdm_multiprocess/std.py:120-131]() for global_tqdm_queue processing.

**Sources**: [tqdm_multiprocess/std.py:13-39, 99-131]()

### Logging Queue Message Format

Messages on `logging_queue` are `LogRecord` objects from Python's logging module.

| Attribute | Type | Description |
|-----------|------|-------------|
| `levelname` | `str` | Log level name (e.g., "INFO", "WARNING", "ERROR") |
| `created` | `float` | Timestamp when record was created |
| Message content | `str` | Retrieved via `getMessage()` method |

**Processing in Main Process**: Log records are retrieved and forwarded to the root logger using:
```python
logger_record = self.logging_queue.get_nowait()
getattr(logger, logger_record.levelname.lower())(logger_record.getMessage())
```

See [tqdm_multiprocess/std.py:92-96]()

**Sources**: [tqdm_multiprocess/logger.py:49-55](), [tqdm_multiprocess/std.py:92-96]()

---

## Parameter Reference Tables

### TqdmMultiProcessPool.map() Parameters

| Parameter | Type | Required | Default | Constraints |
|-----------|------|----------|---------|-------------|
| `global_tqdm` | `tqdm.tqdm` | Yes* | N/A | Must be a tqdm instance or `None` |
| `tasks` | `list[tuple]` | Yes | N/A | Each tuple: `(function, args_tuple)` |
| `on_error` | `callable` | Yes | N/A | Signature: `func(result)` |
| `on_done` | `callable` | Yes | N/A | Signature: `func(result)` |

*Required in function signature, but can pass `None`

### Task Function Signature Requirements

User task functions passed to `map()` must have the following signature:

```python
def task_function(arg1, arg2, ..., argN, tqdm_func, global_tqdm):
    # Implementation
    pass
```

| Parameter | Position | Type | Description |
|-----------|----------|------|-------------|
| User arguments | First N positions | Any | User-defined task-specific arguments |
| `tqdm_func` | Second-to-last | `callable` | Function to create worker-specific tqdm instances |
| `global_tqdm` | Last | `GlobalMultiProcessTqdm` | Proxy for the global progress bar |

**Sources**: [README.md:20-23](), [tqdm_multiprocess/std.py:60-64]()

---

## Queue Behavior and Performance

### Queue Polling Strategy

The `map()` method uses a tight polling loop with non-blocking queue reads:

```python
while countdown > 0 and not terminate:
    try:
        logger_record = self.logging_queue.get_nowait()
        # Process...
    except (EmptyQueue, InterruptedError):
        pass
    
    try:
        while True:  # Drain all available messages
            tqdm_id, tqdm_message = self.tqdm_queue.get_nowait()
            # Process...
    except (EmptyQueue, InterruptedError):
        pass
    
    # Repeat for global_tqdm_queue and task completion checks...
```

**Key Characteristics**:
- Non-blocking (`get_nowait()` raises `EmptyQueue` if no messages available)
- Inner loops drain all available messages before moving to next queue
- Flood detection: warns if more than 1000 messages processed in one cycle

**Sources**: [tqdm_multiprocess/std.py:90-147]()

### Performance Warnings

From [README.md:8]():
> Due to the performance limits of the default Python multiprocess queue you need to update your global and worker process tqdms infrequently to avoid flooding the main process.

**Flood Detection Thresholds**:

| Queue | Threshold | Warning Message |
|-------|-----------|-----------------|
| `tqdm_queue` | 1000 messages/cycle | "Tqdm worker queue flood." |
| `global_tqdm_queue` | 1000 messages/cycle | "Tqdm global queue flood." |

See [tqdm_multiprocess/std.py:114-115, 128-129]()

**Sources**: [README.md:8](), [tqdm_multiprocess/std.py:114-115, 128-129]()

---

# Page: TqdmMultiProcessPool Class

# TqdmMultiProcessPool Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [tqdm_multiprocess/std.py](tqdm_multiprocess/std.py)

</details>



This page provides comprehensive API reference documentation for the `TqdmMultiProcessPool` class, which is the primary public interface for creating and managing multiprocess progress bars. It covers the class constructor, the `map()` method, all parameters, and internal attributes.

For conceptual understanding of how `TqdmMultiProcessPool` fits into the overall system, see [3.1](#3.1). For implementation details of the proxy pattern and queue infrastructure, see [5.3](#5.3) and [5.2](#5.2).

---

## Class Overview

`TqdmMultiProcessPool` wraps Python's `multiprocessing.Pool` to provide progress bar and logging support across worker processes. The class implements an event loop pattern that continuously polls three queues to process messages from workers and update progress bars in the main process.

**Class Declaration Diagram**

```mermaid
classDiagram
    class TqdmMultiProcessPool {
        -Manager mp_manager
        -Queue logging_queue
        -Queue tqdm_queue
        -Queue global_tqdm_queue
        -int process_count
        -Pool mp_pool
        -signal previous_signal_int
        +__init__(process_count)
        +map(global_tqdm, tasks, on_error, on_done) list
    }
    
    class Manager {
        +Queue() Queue
    }
    
    class Pool {
        +apply_async(func, args) AsyncResult
        +close()
    }
    
    class Queue {
        +put(item)
        +get_nowait() item
    }
    
    TqdmMultiProcessPool --> Manager : creates
    TqdmMultiProcessPool --> Pool : wraps
    TqdmMultiProcessPool --> Queue : manages 3 instances
```

**Sources**: [tqdm_multiprocess/std.py:66-74]()

---

## Constructor

### Signature

```python
TqdmMultiProcessPool(process_count)
```

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `process_count` | `int` | Yes | Number of worker processes to spawn in the pool |

### Behavior

The constructor initializes the multiprocessing infrastructure:

1. Creates a `multiprocessing.Manager` instance stored in `self.mp_manager`
2. Creates three `Manager.Queue` instances for inter-process communication:
   - `self.logging_queue` - Routes log records from workers to main process
   - `self.tqdm_queue` - Routes worker-specific progress bar updates
   - `self.global_tqdm_queue` - Routes global progress bar updates
3. Stores `process_count` in `self.process_count`
4. Creates a worker initialization function via `partial(init_worker, self.logging_queue)`
5. Creates a `multiprocessing.Pool` with the specified process count and initialization function

**Queue Creation Flow**

```mermaid
graph TD
    Constructor["TqdmMultiProcessPool.__init__()"] --> CreateManager["Create mp_manager = Manager()"]
    CreateManager --> CreateLoggingQ["Create logging_queue = mp_manager.Queue()"]
    CreateLoggingQ --> CreateTqdmQ["Create tqdm_queue = mp_manager.Queue()"]
    CreateTqdmQ --> CreateGlobalQ["Create global_tqdm_queue = mp_manager.Queue()"]
    CreateGlobalQ --> CreateInitFunc["Create worker_init_function = partial(init_worker, logging_queue)"]
    CreateInitFunc --> CreatePool["Create mp_pool = Pool(process_count, worker_init_function)"]
    CreatePool --> SpawnWorkers["Workers spawned and initialized"]
    
    SpawnWorkers -.-> WorkerInit["Each worker calls init_worker()"]
    WorkerInit -.-> SetupLogger["setup_logger_child_process(logging_queue)"]
    WorkerInit -.-> IgnoreSIGINT["signal.signal(SIGINT, SIG_IGN)"]
```

**Sources**: [tqdm_multiprocess/std.py:67-74](), [tqdm_multiprocess/std.py:56-58]()

### Example

```python
from tqdm_multiprocess import TqdmMultiProcessPool

# Create pool with 4 worker processes
pool = TqdmMultiProcessPool(process_count=4)
```

**Sources**: [README.md:84]()

---

## map() Method

### Signature

```python
map(global_tqdm, tasks, on_error, on_done) -> list
```

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `global_tqdm` | `tqdm.tqdm` or `None` | Yes | Global progress bar instance that all workers can update, or `None` if not needed |
| `tasks` | `list[tuple]` | Yes | List of task tuples, where each tuple is `(function, args_tuple)` |
| `on_error` | `callable` | Yes | Callback function invoked when a task returns a falsy value. Receives the task result as argument |
| `on_done` | `callable` | Yes | Callback function invoked when a task completes successfully. Receives the task result as argument |

### Return Value

Returns a `list` containing the results from all tasks in the same order as the `tasks` parameter.

**Sources**: [tqdm_multiprocess/std.py:76](), [README.md:22-24]()

### Behavior

The `map()` method orchestrates task distribution and result collection through an event loop:

**Event Loop Architecture**

```mermaid
graph TB
    MapEntry["map() method entry"] --> SetupSignal["signal.signal(SIGINT, handler)"]
    SetupSignal --> InitState["Initialize: tqdms={}, async_results=[], completion_status=[], task_results=[]"]
    InitState --> SubmitTasks["Submit all tasks via apply_async(task_wrapper, ...)"]
    
    SubmitTasks --> EventLoop["Enter event loop: while countdown > 0 and not terminate"]
    
    EventLoop --> PollLogging["Try: logging_queue.get_nowait()"]
    PollLogging --> LoggingAction["If message: logger.<level>(message)"]
    LoggingAction --> PollTqdm
    PollLogging -.->|"Empty/Interrupted"| PollTqdm
    
    PollTqdm["Try: tqdm_queue.get_nowait() in loop"] --> TqdmAction["Process worker tqdm messages:<br/>- Create tqdm instances on __init__<br/>- Call methods on existing instances"]
    TqdmAction --> PollGlobal
    PollTqdm -.->|"Empty/Interrupted"| PollGlobal
    
    PollGlobal["Try: global_tqdm_queue.get_nowait() in loop"] --> GlobalAction["Call global_tqdm.<method>(*args, **kwargs)"]
    GlobalAction --> CheckComplete
    PollGlobal -.->|"Empty/Interrupted"| CheckComplete
    
    CheckComplete["Check async_result.ready() for each task"] --> TaskDone{"Task ready?"}
    TaskDone -->|Yes| GetResult["result = async_result.get()"]
    GetResult --> StoreResult["task_results[i] = result<br/>completion_status[i] = True<br/>countdown -= 1"]
    StoreResult --> CheckError{"result is falsy?"}
    CheckError -->|Yes| CallError["on_error(result)"]
    CheckError -->|No| CallDone
    CallError --> CallDone["on_done(result)"]
    CallDone --> EventLoop
    TaskDone -->|No| EventLoop
    
    EventLoop --> CheckTerminate{"terminate or<br/>countdown == 0?"}
    CheckTerminate -->|No| PollLogging
    CheckTerminate -->|Yes| CleanupQueues["Drain all queues: logging, global_tqdm, tqdm"]
    
    CleanupQueues --> CheckTerminateAgain{"terminate?"}
    CheckTerminateAgain -->|Yes| ClosePool["mp_pool.close()<br/>Close all tqdm instances<br/>sys.exit(0)"]
    CheckTerminateAgain -->|No| RestoreSignal["signal.signal(SIGINT, previous_signal_int)"]
    RestoreSignal --> Return["return task_results"]
```

**Sources**: [tqdm_multiprocess/std.py:76-196]()

### Task Submission Details

Each task in the `tasks` list is wrapped and submitted asynchronously:

1. Task tuple is unpacked: `operation, args = task`
2. Wrapper arguments are constructed: `[tqdm_queue, global_tqdm_queue, operation] + list(args)`
3. Task is submitted: `mp_pool.apply_async(task_wrapper, wrapper_args)`
4. AsyncResult is stored in `async_results` list

**Sources**: [tqdm_multiprocess/std.py:83-85]()

### Event Loop Details

The event loop polls three queues non-blockingly using `get_nowait()`:

**Queue Processing Table**

| Queue | Message Format | Processing Action | Flood Detection |
|-------|---------------|-------------------|-----------------|
| `logging_queue` | `LogRecord` | `logger.<levelname>(message)` | None |
| `tqdm_queue` | `(tqdm_id, (process_id, method_name, args, kwargs))` | Create tqdm on `__init__`, call method on existing instance | Warns after 1000 messages per poll |
| `global_tqdm_queue` | `(tqdm_id, (process_id, method_name, args, kwargs))` | `global_tqdm.<method>(*args, **kwargs)` | Warns after 1000 messages per poll |

**Sources**: [tqdm_multiprocess/std.py:92-131]()

### Signal Handling

The method registers a custom `SIGINT` handler at entry and restores the previous handler before return:

- **On entry**: `signal.signal(SIGINT, handler)` where `handler` sets global `terminate = True`
- **During loop**: If `terminate` is True, closes pool and exits
- **On normal exit**: `signal.signal(SIGINT, self.previous_signal_int)` restores original handler

**Sources**: [tqdm_multiprocess/std.py:78](), [tqdm_multiprocess/std.py:49-51](), [tqdm_multiprocess/std.py:194]()

### Queue Cleanup

After the event loop exits, the method drains all remaining messages from queues:

1. Drains `logging_queue` and logs messages
2. Drains `global_tqdm_queue` and updates global tqdm
3. Drains `tqdm_queue` and processes worker tqdm messages

This ensures no pending updates are lost when tasks complete rapidly.

**Sources**: [tqdm_multiprocess/std.py:153-184]()

### Error Handling

The method considers a task to have "failed" if its return value is falsy (`if not task_result`). Both `on_error` and `on_done` callbacks are invoked for all completed tasks, regardless of success or failure.

**Sources**: [tqdm_multiprocess/std.py:144-147]()

---

## Internal Attributes

| Attribute | Type | Visibility | Description |
|-----------|------|------------|-------------|
| `mp_manager` | `multiprocessing.Manager` | Private | Manager instance providing queue creation |
| `logging_queue` | `multiprocessing.Queue` | Private | Queue for log records from workers |
| `tqdm_queue` | `multiprocessing.Queue` | Private | Queue for worker-specific tqdm updates |
| `global_tqdm_queue` | `multiprocessing.Queue` | Private | Queue for global tqdm updates |
| `process_count` | `int` | Private | Number of worker processes |
| `mp_pool` | `multiprocessing.Pool` | Private | Underlying process pool |
| `previous_signal_int` | `signal handler` | Private | Previous SIGINT handler, restored after map() completes |

**Sources**: [tqdm_multiprocess/std.py:67-74](), [tqdm_multiprocess/std.py:78]()

---

## Usage Pattern

**Complete Usage Example with Code Entities**

```mermaid
sequenceDiagram
    participant User as User Code
    participant Pool as TqdmMultiProcessPool
    participant MPPool as mp_pool
    participant Worker as Worker Process
    participant TQQ as tqdm_queue
    participant GQQ as global_tqdm_queue
    participant LQ as logging_queue
    
    User->>Pool: pool = TqdmMultiProcessPool(4)
    Pool->>Pool: Create mp_manager, queues
    Pool->>MPPool: Create Pool with init_worker
    MPPool->>Worker: Spawn workers
    Worker->>Worker: init_worker(logging_queue)
    
    User->>User: tasks = [(func1, (arg1,)), (func2, (arg2,)), ...]
    User->>User: global_tqdm = tqdm.tqdm(total=N)
    User->>Pool: results = pool.map(global_tqdm, tasks, on_error, on_done)
    
    Pool->>Pool: signal.signal(SIGINT, handler)
    
    loop For each task
        Pool->>MPPool: apply_async(task_wrapper, [tqdm_queue, global_tqdm_queue, func, args])
    end
    
    Pool->>Pool: Enter event loop
    
    loop while countdown > 0
        MPPool->>Worker: Execute task_wrapper
        Worker->>Worker: tqdm_partial = partial(get_multi_tqdm, tqdm_queue, [])
        Worker->>Worker: global_tqdm = GlobalMultiProcessTqdm(global_tqdm_queue)
        Worker->>Worker: result = func(*args, tqdm_partial, global_tqdm)
        
        Worker->>TQQ: Send tqdm update messages
        Worker->>GQQ: Send global_tqdm update messages
        Worker->>LQ: Send log records
        
        Pool->>LQ: get_nowait()
        LQ-->>Pool: LogRecord
        Pool->>Pool: logger.<level>(message)
        
        Pool->>TQQ: get_nowait()
        TQQ-->>Pool: (tqdm_id, message)
        Pool->>Pool: Create or update worker tqdm
        
        Pool->>GQQ: get_nowait()
        GQQ-->>Pool: (0, message)
        Pool->>Pool: global_tqdm.<method>()
        
        Worker-->>MPPool: Return result
        
        Pool->>MPPool: async_result.ready()?
        MPPool-->>Pool: True
        Pool->>MPPool: async_result.get()
        MPPool-->>Pool: result
        
        alt result is falsy
            Pool->>User: on_error(result)
        end
        
        Pool->>User: on_done(result)
    end
    
    Pool->>Pool: Drain remaining queue messages
    Pool->>Pool: signal.signal(SIGINT, previous_signal_int)
    Pool-->>User: return task_results
```

**Sources**: [README.md:28-97](), [tqdm_multiprocess/std.py:76-196]()

### Typical Usage Code Pattern

```python
# 1. Create pool
pool = TqdmMultiProcessPool(process_count=4)

# 2. Define tasks - each must accept tqdm_func and global_tqdm
def my_task(input_data, tqdm_func, global_tqdm):
    with tqdm_func(total=100) as progress:
        for i in range(100):
            # Do work
            progress.update()
            global_tqdm.update()
    return result

# 3. Create task list
tasks = [(my_task, (data1,)), (my_task, (data2,)), ...]

# 4. Create global progress bar (or None)
global_progress = tqdm.tqdm(total=len(tasks) * 100)

# 5. Define callbacks
def on_error(result):
    print(f"Task failed: {result}")

def on_done(result):
    print(f"Task completed: {result}")

# 6. Execute
results = pool.map(global_progress, tasks, on_error, on_done)
```

**Sources**: [README.md:82-92]()

---

## Implementation Notes

### Worker Process Initialization

Each worker process is initialized by calling `init_worker(logging_queue)`, which:
- Calls `setup_logger_child_process(logging_queue)` to configure logging
- Sets `SIGINT` handler to `SIG_IGN` to ignore Ctrl-C in workers

This ensures workers ignore interrupt signals and allows the main process to handle shutdown gracefully.

**Sources**: [tqdm_multiprocess/std.py:56-58]()

### Task Wrapper Function

Worker processes don't execute user tasks directly. Instead, they execute `task_wrapper()`, which:
1. Creates an empty `tqdms_list` to track tqdm instances
2. Creates `tqdm_partial = partial(get_multi_tqdm, tqdm_queue, tqdms_list)`
3. Creates `global_tqdm = GlobalMultiProcessTqdm(global_tqdm_queue)`
4. Calls `operation(*args, tqdm_partial, global_tqdm)` with injected proxies

**Sources**: [tqdm_multiprocess/std.py:60-64]()

### Process ID Extraction

Worker tqdm messages are organized by process ID, extracted from `multiprocessing.current_process().name`:
```python
process_id = int(process_id[-1])  # Extracts digit from "ForkPoolWorker-1"
```

This allows the main process to maintain separate tqdm instances per worker in the `tqdms` dictionary.

**Sources**: [tqdm_multiprocess/std.py:104](), [tqdm_multiprocess/std.py:178]()

---

# Page: Logging Functions

# Logging Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [tqdm_multiprocess/logger.py](tqdm_multiprocess/logger.py)

</details>



## Purpose and Scope

This document covers the logging functions and classes provided by tqdm-multiprocess to handle log messages in multiprocess environments with progress bars. These functions ensure that log output does not corrupt tqdm progress bar displays by routing all log messages through appropriate handlers.

For information about the overall logging integration architecture, see [Logging Integration](#3.4). For details on queue-based communication that underpins the logging system, see [Queue-Based Communication](#5.2).

**Sources:** [tqdm_multiprocess/logger.py:1-98]()

---

## Overview

In multiprocess environments with tqdm progress bars, directly writing log messages to stdout/stderr causes visual corruption of the progress bar display. The tqdm-multiprocess logging functions solve this problem through two mechanisms:

1. **In the main process**: Log messages are written using `tqdm.write()`, which properly coordinates with tqdm's display refresh cycle
2. **In worker processes**: Log records are serialized and sent through a queue to the main process, where they are handled by the main process's logger

The `tqdm_multiprocess/logger.py` module provides three primary functions and four custom classes to implement this logging infrastructure.

**Sources:** [README.md:4-4](), [tqdm_multiprocess/logger.py:1-98]()

---

## Main Process Logging Setup

### setup_logger_tqdm Function

The `setup_logger_tqdm()` function is the primary entry point for configuring logging in the main process. It configures the root logger with handlers that are tqdm-aware.

```mermaid
graph TB
    UserCode["User Code"]
    SetupFunc["setup_logger_tqdm(filepath, formatter)"]
    RootLogger["logging.getLogger()"]
    
    FileHandler["FileHandler"]
    TqdmHandler["TqdmHandler"]
    
    LogFile["Log File"]
    TqdmWrite["tqdm.write()"]
    Console["Console Output"]
    
    UserCode -->|"calls"| SetupFunc
    SetupFunc -->|"configures"| RootLogger
    SetupFunc -->|"creates and adds"| FileHandler
    SetupFunc -->|"creates and adds"| TqdmHandler
    
    RootLogger -->|"routes DEBUG+ to"| FileHandler
    RootLogger -->|"routes INFO+ to"| TqdmHandler
    
    FileHandler -->|"writes to"| LogFile
    TqdmHandler -->|"calls"| TqdmWrite
    TqdmWrite -->|"renders to"| Console
```

**Function Signature:**
- **Location:** [tqdm_multiprocess/logger.py:78-98]()
- **Parameters:**
  - `filepath` (str, optional): Path to log file. If `None`, no file logging occurs
  - `formatter` (LogFormatter, optional): Custom formatter instance. Defaults to new `LogFormatter()`
- **Returns:** None (configures global root logger)

**Behavior:**
1. Obtains the root logger via `logging.getLogger()`
2. Sets logger level to `DEBUG` and disables propagation
3. Clears existing handlers
4. If `filepath` provided, creates a `FileHandler` with level `DEBUG` [tqdm_multiprocess/logger.py:88-92]()
5. Creates a `TqdmHandler` with level `INFO` [tqdm_multiprocess/logger.py:95-98]()

**Sources:** [tqdm_multiprocess/logger.py:78-98](), [README.md:96-96]()

### TqdmHandler Class

The `TqdmHandler` is a custom logging handler that writes log messages using `tqdm.write()` instead of directly to stdout, preventing progress bar corruption.

| Property | Value |
|----------|-------|
| **Location** | [tqdm_multiprocess/logger.py:70-76]() |
| **Base Class** | `logging.StreamHandler` |
| **Key Method** | `emit(record)` |

**Implementation Details:**
- Inherits from `logging.StreamHandler` [tqdm_multiprocess/logger.py:70]()
- Overrides `emit()` method to use `tqdm.write()` [tqdm_multiprocess/logger.py:74-76]()
- Formats the record using the handler's formatter before writing

**Sources:** [tqdm_multiprocess/logger.py:70-76]()

---

## Child Process Logging Setup

### setup_logger_child_process Function

This function configures logging in worker processes to send log records to a queue instead of writing directly to any stream.

```mermaid
graph LR
    WorkerInit["Worker Process Initialization"]
    SetupChild["setup_logger_child_process(message_queue)"]
    WorkerLogger["Worker Logger"]
    CPHandler["ChildProcessHandler"]
    Queue["message_queue"]
    
    WorkerInit -->|"calls"| SetupChild
    SetupChild -->|"configures"| WorkerLogger
    SetupChild -->|"creates and adds"| CPHandler
    CPHandler -->|"puts records into"| Queue
```

**Function Signature:**
- **Location:** [tqdm_multiprocess/logger.py:57-68]()
- **Parameters:**
  - `message_queue` (multiprocessing.Manager.Queue): Queue for sending log records to main process
- **Returns:** None (configures global root logger in worker process)

**Behavior:**
1. Obtains the root logger
2. Sets level to `DEBUG` and disables propagation
3. Clears existing handlers
4. Creates a `ChildProcessHandler` with the provided queue [tqdm_multiprocess/logger.py:66]()
5. Sets handler level to `INFO` [tqdm_multiprocess/logger.py:67]()

**Note:** This function is called internally by the `TqdmMultiProcessPool` during worker initialization and is not typically called by user code.

**Sources:** [tqdm_multiprocess/logger.py:57-68]()

### ChildProcessHandler Class

The `ChildProcessHandler` serializes log records and sends them to a queue for processing by the main process.

| Property | Value |
|----------|-------|
| **Location** | [tqdm_multiprocess/logger.py:49-55]() |
| **Base Class** | `logging.StreamHandler` |
| **Key Method** | `emit(record)` |

**Implementation Details:**
- Stores reference to message queue in `__init__` [tqdm_multiprocess/logger.py:50-52]()
- `emit()` method puts the entire log record object into the queue [tqdm_multiprocess/logger.py:54-55]()
- Log records are Python objects that can be pickled and sent across process boundaries

**Sources:** [tqdm_multiprocess/logger.py:49-55]()

---

## LogFormatter Class

The `LogFormatter` class provides custom formatting for log messages with elapsed time tracking.

### Format Structure

**Location:** [tqdm_multiprocess/logger.py:6-24]()

The formatter produces log messages in the following format:
```
LEVELNAME - DATE TIME - ELAPSED - MESSAGE
```

**Example Output:**
```
INFO - 12/25/23 14:30:45 - 0:00:23 - Info test message. ForkPoolWorker-1
```

### Class Members

| Member | Type | Purpose |
|--------|------|---------|
| `start_time` | float | Timestamp when formatter was created, used to calculate elapsed time |

### Methods

#### __init__(self)
- **Location:** [tqdm_multiprocess/logger.py:8-9]()
- Initializes `start_time` to current time via `time.time()`

#### format(self, record)
- **Location:** [tqdm_multiprocess/logger.py:11-21]()
- **Parameters:** `record` (logging.LogRecord)
- **Returns:** Formatted log message string

**Formatting Logic:**
1. Calculates elapsed seconds: `round(record.created - self.start_time)` [tqdm_multiprocess/logger.py:12]()
2. Creates prefix with level name, timestamp, and elapsed time [tqdm_multiprocess/logger.py:14-18]()
3. Retrieves message from record
4. Replaces newlines with indented newlines to align multi-line messages [tqdm_multiprocess/logger.py:20]()
5. Returns combined prefix and message [tqdm_multiprocess/logger.py:21]()

#### reset_time(self)
- **Location:** [tqdm_multiprocess/logger.py:23-24]()
- Resets `start_time` to current time, useful for resetting elapsed time counter

**Sources:** [tqdm_multiprocess/logger.py:6-24]()

---

## Logging Data Flow

The following diagram shows how log messages flow from worker processes to the main process and ultimately to output destinations.

```mermaid
sequenceDiagram
    participant Worker as "Worker Process"
    participant WLogger as "Worker Logger"
    participant CPH as "ChildProcessHandler"
    participant Queue as "logging_queue"
    participant ELoop as "Event Loop (Main)"
    participant MLogger as "Main Logger"
    participant TH as "TqdmHandler"
    participant FH as "FileHandler"
    participant Console as "Console"
    participant File as "Log File"
    
    Note over Worker,Queue: Worker Process Logging
    Worker->>WLogger: logger.info("message")
    WLogger->>CPH: emit(record)
    CPH->>Queue: put(record)
    
    Note over Queue,Console: Main Process Polling
    ELoop->>Queue: get_nowait()
    Queue-->>ELoop: LogRecord
    ELoop->>MLogger: handle(record)
    
    par Main Logger Dispatch
        MLogger->>TH: emit(record)
        TH->>Console: tqdm.write(formatted_msg)
    and
        MLogger->>FH: emit(record)
        FH->>File: write(formatted_msg)
    end
```

**Flow Description:**

1. **Worker Process:** Worker code calls `logger.info()` or similar logging method
2. **ChildProcessHandler:** Intercepts the log record and puts it in `logging_queue` [tqdm_multiprocess/logger.py:54-55]()
3. **Event Loop:** Main process event loop polls the queue and retrieves log records
4. **Main Logger:** Dispatches the log record to its handlers
5. **TqdmHandler:** Formats and writes to console via `tqdm.write()` [tqdm_multiprocess/logger.py:74-76]()
6. **FileHandler:** Formats and writes to log file if configured

**Sources:** [tqdm_multiprocess/logger.py:49-98](), [README.md:4-4]()

---

## Class Relationships

```mermaid
classDiagram
    class LogFormatter {
        -float start_time
        +__init__()
        +format(record) str
        +reset_time()
    }
    
    class StreamHandler {
        <<standard library>>
        +emit(record)
        +setFormatter(formatter)
        +setLevel(level)
    }
    
    class TqdmHandler {
        +__init__()
        +emit(record)
    }
    
    class ChildProcessHandler {
        -Queue message_queue
        +__init__(message_queue)
        +emit(record)
    }
    
    class FileHandler {
        <<standard library>>
    }
    
    StreamHandler <|-- TqdmHandler
    StreamHandler <|-- ChildProcessHandler
    StreamHandler <|-- FileHandler
    
    TqdmHandler ..> tqdm_write : uses
    ChildProcessHandler ..> Queue : puts records
    LogFormatter ..> LogRecord : formats
    
    class tqdm_write {
        <<tqdm library>>
        +write(msg)
    }
    
    class Queue {
        <<multiprocessing>>
        +put(item)
        +get()
    }
    
    class LogRecord {
        <<logging library>>
        +created
        +levelname
        +getMessage()
    }
```

**Relationships:**
- `TqdmHandler` and `ChildProcessHandler` both extend `logging.StreamHandler`
- `LogFormatter` is used by all handlers for message formatting
- `ChildProcessHandler` depends on `multiprocessing.Manager.Queue`
- `TqdmHandler` depends on `tqdm.write()` function

**Sources:** [tqdm_multiprocess/logger.py:6-98]()

---

## Additional Utility Function

### setup_logger Function

A simpler logging setup function that doesn't use tqdm integration, provided for compatibility.

**Location:** [tqdm_multiprocess/logger.py:26-47]()

**Function Signature:**
```python
setup_logger(filepath=None, to_console=True, formatter=LogFormatter())
```

**Parameters:**
- `filepath` (str, optional): Path to log file
- `to_console` (bool): If True, adds console handler (regular StreamHandler)
- `formatter` (LogFormatter): Custom formatter instance

**Behavior:**
- Similar to `setup_logger_tqdm` but uses standard `StreamHandler` instead of `TqdmHandler` [tqdm_multiprocess/logger.py:44]()
- Suitable for non-tqdm contexts or debugging purposes
- Not typically used in tqdm-multiprocess workflows

**Sources:** [tqdm_multiprocess/logger.py:26-47]()

---

## Usage Example

The typical usage pattern for logging functions in tqdm-multiprocess is shown below:

```python
# Main process setup
from tqdm_multiprocess.logger import setup_logger_tqdm
import logging

# Configure logging before creating pool
setup_logger_tqdm("application.log")
logger = logging.getLogger(__name__)

# Worker processes (configured automatically by TqdmMultiProcessPool)
# Use logging normally
logger.info("This message appears via tqdm.write()")
logger.warning("This warning won't corrupt progress bars")
```

**Key Points:**
- Call `setup_logger_tqdm()` in main process before creating `TqdmMultiProcessPool` [README.md:96]()
- Worker process logging is configured automatically by the pool
- Use standard `logging` module methods in worker code [README.md:48, 65-66, 71-72]()
- All log output will be coordinated with tqdm progress bar rendering

**Sources:** [README.md:95-97](), [tqdm_multiprocess/logger.py:78-98]()

---

## Function Summary Table

| Function | Location | Purpose | Call Context |
|----------|----------|---------|--------------|
| `setup_logger_tqdm()` | [tqdm_multiprocess/logger.py:78-98]() | Configure main process logger with tqdm integration | User code, before pool creation |
| `setup_logger_child_process()` | [tqdm_multiprocess/logger.py:57-68]() | Configure worker logger to send to queue | Called internally by pool |
| `setup_logger()` | [tqdm_multiprocess/logger.py:26-47]() | Configure logger without tqdm integration | Alternative setup for non-tqdm use |

**Sources:** [tqdm_multiprocess/logger.py:1-98]()

---

# Page: Proxy Classes

# Proxy Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [tqdm_multiprocess/std.py](tqdm_multiprocess/std.py)

</details>



## Purpose and Scope

This page documents the proxy classes that enable worker processes to interact with progress bars in the main process. The proxy classes intercept method calls and serialize them as messages that are sent through message queues to be executed by actual tqdm instances in the main process.

For information about how these proxies are created and injected into worker tasks, see [Task Wrapper and Helper Functions](#4.4). For details on how messages are processed in the main process, see [Event Loop and Message Processing](#5.4).

**Sources**: [tqdm_multiprocess/std.py:13-46]()

---

## Overview

The tqdm-multiprocess library uses the **Proxy Pattern** to allow worker processes to control tqdm progress bars that exist in the main process. Since tqdm instances cannot be directly shared across processes (they would interfere with each other's console output), proxy objects are created in worker processes that forward all method calls to the main process via message queues.

Two proxy classes are provided:

| Class | Purpose | Queue Used | ID Assignment |
|-------|---------|------------|---------------|
| `MultiProcessTqdm` | Worker-specific progress bars | `tqdm_queue` | Unique per tqdm instance |
| `GlobalMultiProcessTqdm` | Shared aggregate progress bar | `global_tqdm_queue` | Always 0 |

**Sources**: [tqdm_multiprocess/std.py:13-39]()

---

## Message Format

All proxy method calls are serialized into messages with the following structure:

```python
(tqdm_id, (process_name, method_name, args, kwargs))
```

| Field | Type | Description |
|-------|------|-------------|
| `tqdm_id` | `int` | Unique identifier for the tqdm instance |
| `process_name` | `str` | Name of the worker process (e.g., "ForkPoolWorker-3") |
| `method_name` | `str` | Name of the tqdm method to invoke |
| `args` | `tuple` | Positional arguments for the method |
| `kwargs` | `dict` | Keyword arguments for the method |

### Message Flow Diagram

```mermaid
sequenceDiagram
    participant Worker as "Worker Process"
    participant Proxy as "MultiProcessTqdm Proxy"
    participant Queue as "message_queue"
    participant EventLoop as "Main Process Event Loop"
    participant RealTqdm as "Actual tqdm Instance"
    
    Worker->>Proxy: "progress.update(5)"
    Proxy->>Proxy: "Serialize call"
    Proxy->>Queue: "put((tqdm_id, (process, 'update', (5,), {})))"
    EventLoop->>Queue: "get_nowait()"
    Queue-->>EventLoop: "(tqdm_id, message)"
    EventLoop->>EventLoop: "Extract process_id, method, args, kwargs"
    EventLoop->>RealTqdm: "getattr(tqdm_instance, 'update')(5)"
    RealTqdm->>RealTqdm: "Update display"
```

**Sources**: [tqdm_multiprocess/std.py:17-18](), [tqdm_multiprocess/std.py:102-111]()

---

## MultiProcessTqdm Class

The `MultiProcessTqdm` class is a proxy that intercepts all method calls and serializes them to a message queue. It is designed to mimic the interface of a real tqdm instance but operates by sending messages rather than executing directly.

### Class Definition

Located at [tqdm_multiprocess/std.py:13-33]()

### Constructor

```python
MultiProcessTqdm(message_queue, tqdm_id, *args, **kwargs)
```

**Parameters**:
- `message_queue` (`multiprocessing.Queue`): Queue for sending method call messages
- `tqdm_id` (`int`): Unique identifier for this tqdm instance within its worker process
- `*args`: Positional arguments passed to tqdm constructor
- `**kwargs`: Keyword arguments passed to tqdm constructor

**Behavior**: Immediately sends an `__init__` message containing the tqdm constructor arguments to the queue.

**Sources**: [tqdm_multiprocess/std.py:14-18]()

### Context Manager Support

The class implements `__enter__` and `__exit__` to support the `with` statement:

```python
def __enter__(self, *args, **kwargs):
    message = (multiprocessing.current_process().name, "__enter__", args, kwargs)
    self.message_queue.put((self.tqdm_id, message))
    return self

def __exit__(self, *args, **kwargs):
    message = (multiprocessing.current_process().name, "__exit__", args, kwargs)
    self.message_queue.put((self.tqdm_id, message))
```

These methods allow workers to use the standard tqdm context manager pattern:

```python
with tqdm_func(total=100) as progress:
    progress.update(1)
```

**Sources**: [tqdm_multiprocess/std.py:20-27]()

### Method Interception via __getattr__

The `__getattr__` method intercepts all attribute access and method calls:

```python
def __getattr__(self, method_name):
    def _missing(*args, **kwargs):
        message = (multiprocessing.current_process().name, method_name, args, kwargs)
        self.message_queue.put((self.tqdm_id, message))
    return _missing
```

**How It Works**:
1. When code calls `progress.update(5)`, Python looks for an `update` attribute
2. Since it doesn't exist, `__getattr__('update')` is called
3. `__getattr__` returns a closure function `_missing`
4. The closure is immediately invoked with `(5,)` as arguments
5. Inside `_missing`, a message is created and sent to the queue

This pattern allows the proxy to support **any** tqdm method without explicitly implementing them.

**Sources**: [tqdm_multiprocess/std.py:29-33]()

### Proxy Class Hierarchy Diagram

```mermaid
classDiagram
    class MultiProcessTqdm {
        +message_queue: Queue
        +tqdm_id: int
        +__init__(message_queue, tqdm_id, *args, **kwargs)
        +__enter__(*args, **kwargs)
        +__exit__(*args, **kwargs)
        +__getattr__(method_name)
    }
    
    class GlobalMultiProcessTqdm {
        +__init__(message_queue)
    }
    
    class RealTqdm {
        <<tqdm.tqdm>>
        +update()
        +set_description()
        +close()
        +refresh()
    }
    
    MultiProcessTqdm <|-- GlobalMultiProcessTqdm : "inherits"
    MultiProcessTqdm ..|> RealTqdm : "mimics interface via __getattr__"
    
    note for MultiProcessTqdm "Sends all method calls\nas queue messages"
    note for GlobalMultiProcessTqdm "No __init__ message sent\nAlways uses tqdm_id=0"
```

**Sources**: [tqdm_multiprocess/std.py:13-39]()

---

## GlobalMultiProcessTqdm Class

`GlobalMultiProcessTqdm` is a specialized proxy for the global aggregate progress bar. It inherits from `MultiProcessTqdm` but overrides the constructor to prevent sending an initialization message.

### Class Definition

Located at [tqdm_multiprocess/std.py:35-39]()

```python
class GlobalMultiProcessTqdm(MultiProcessTqdm):
    def __init__(self, message_queue):
        self.message_queue = message_queue
        self.tqdm_id = 0
```

### Key Differences from MultiProcessTqdm

| Aspect | MultiProcessTqdm | GlobalMultiProcessTqdm |
|--------|------------------|------------------------|
| Constructor args | `message_queue, tqdm_id, *args, **kwargs` | `message_queue` only |
| Sends `__init__` message | Yes | No |
| `tqdm_id` value | Assigned dynamically (unique per instance) | Always 0 |
| Purpose | Worker-specific progress bars | Single shared global progress bar |

### Why No __init__ Message?

The global tqdm instance is created in the main process **before** workers start, so it already exists. Workers only need to send update messages to it, not create it. The comment at [tqdm_multiprocess/std.py:36]() explains: "We don't want to init so no message is passed. Also the id is not applicable."

**Sources**: [tqdm_multiprocess/std.py:35-39]()

---

## get_multi_tqdm Helper Function

The `get_multi_tqdm` function is a factory that creates `MultiProcessTqdm` instances with automatically assigned IDs.

### Function Signature

```python
get_multi_tqdm(message_queue, tqdms_list, *args, **kwargs)
```

**Parameters**:
- `message_queue` (`multiprocessing.Queue`): Queue for sending tqdm messages
- `tqdms_list` (`list`): List tracking all tqdm instances created in this worker
- `*args`: Positional arguments for tqdm constructor
- `**kwargs`: Keyword arguments for tqdm constructor

**Returns**: `MultiProcessTqdm` instance

### Behavior

1. Assigns a unique `tqdm_id` based on the current length of `tqdms_list`
2. Creates a new `MultiProcessTqdm` instance with this ID
3. Appends the instance to `tqdms_list` (for tracking)
4. Returns the instance

```python
def get_multi_tqdm(message_queue, tqdms_list, *args, **kwargs):
    tqdm_id = len(tqdms_list)
    multi_tqdm = MultiProcessTqdm(message_queue, tqdm_id, *args, **kwargs)
    tqdms_list.append(multi_tqdm)
    return multi_tqdm
```

### Usage in task_wrapper

The function is typically wrapped in a `partial` to create a `tqdm_func` callable:

```python
from functools import partial

tqdms_list = []
tqdm_func = partial(get_multi_tqdm, tqdm_queue, tqdms_list)

# User code can now call tqdm_func like regular tqdm
with tqdm_func(total=100) as progress:
    progress.update(1)
```

This allows worker tasks to create multiple nested progress bars, each with a unique ID.

**Sources**: [tqdm_multiprocess/std.py:41-46](), [tqdm_multiprocess/std.py:61-62]()

---

## Proxy Instantiation Flow

The following diagram shows how proxy instances are created when a worker task executes:

```mermaid
flowchart TB
    Start["Task execution begins"]
    
    CreateList["Create empty tqdms_list = []"]
    CreatePartial["Create tqdm_func = partial(get_multi_tqdm, tqdm_queue, tqdms_list)"]
    CreateGlobal["Create global_tqdm = GlobalMultiProcessTqdm(global_tqdm_queue)"]
    
    CallTask["Call user task function with (args, tqdm_func, global_tqdm)"]
    
    UserCode["User code executes"]
    
    CallTqdmFunc["User calls: tqdm_func(total=100)"]
    CallGetMulti["get_multi_tqdm is invoked"]
    AssignID["Assign tqdm_id = len(tqdms_list)"]
    CreateProxy["Create MultiProcessTqdm(message_queue, tqdm_id, total=100)"]
    SendInit["Send __init__ message to queue"]
    AppendList["Append proxy to tqdms_list"]
    ReturnProxy["Return proxy to user code"]
    
    UseProxy["User calls proxy methods"]
    SendMessages["Each method call sends message to queue"]
    
    End["Task completes"]
    
    Start --> CreateList
    CreateList --> CreatePartial
    CreatePartial --> CreateGlobal
    CreateGlobal --> CallTask
    CallTask --> UserCode
    UserCode --> CallTqdmFunc
    CallTqdmFunc --> CallGetMulti
    CallGetMulti --> AssignID
    AssignID --> CreateProxy
    CreateProxy --> SendInit
    SendInit --> AppendList
    AppendList --> ReturnProxy
    ReturnProxy --> UseProxy
    UseProxy --> SendMessages
    SendMessages --> End
```

**Sources**: [tqdm_multiprocess/std.py:60-64](), [tqdm_multiprocess/std.py:41-46]()

---

## Message Processing in Main Process

When the main process receives messages from the queue, it reconstructs the method calls on actual tqdm instances:

### Worker-Specific tqdm Messages

```python
tqdm_id, tqdm_message = self.tqdm_queue.get_nowait()
process_id, method_name, args, kwargs = tqdm_message
process_id = int(process_id[-1])  # Extract number from "ForkPoolWorker-3"

if process_id not in tqdms:
    tqdms[process_id] = {}

if method_name == "__init__":
    tqdms[process_id][tqdm_id] = tqdm.tqdm(*args, **kwargs)
else:
    getattr(tqdms[process_id][tqdm_id], method_name)(*args, **kwargs)
```

The main process maintains a nested dictionary structure:
- Outer key: `process_id` (int)
- Inner key: `tqdm_id` (int)
- Value: actual `tqdm.tqdm` instance

**Sources**: [tqdm_multiprocess/std.py:102-111]()

### Global tqdm Messages

```python
tqdm_id, tqdm_message = self.global_tqdm_queue.get_nowait()
process_id, method_name, args, kwargs = tqdm_message
getattr(global_tqdm, method_name)(*args, **kwargs)
```

Global messages are simpler because there's only one global tqdm instance, so the `tqdm_id` is ignored.

**Sources**: [tqdm_multiprocess/std.py:123-125]()

### Process ID to tqdm Instance Mapping

```mermaid
graph TB
    subgraph MainProcess["Main Process tqdms Dictionary"]
        direction TB
        Root["tqdms = {}"]
        
        P1["tqdms[1] = {}"]
        P1T0["tqdms[1][0] = tqdm instance"]
        P1T1["tqdms[1][1] = tqdm instance"]
        
        P2["tqdms[2] = {}"]
        P2T0["tqdms[2][0] = tqdm instance"]
        
        P3["tqdms[3] = {}"]
        P3T0["tqdms[3][0] = tqdm instance"]
        P3T1["tqdms[3][1] = tqdm instance"]
        P3T2["tqdms[3][2] = tqdm instance"]
        
        Root --> P1
        Root --> P2
        Root --> P3
        
        P1 --> P1T0
        P1 --> P1T1
        
        P2 --> P2T0
        
        P3 --> P3T0
        P3 --> P3T1
        P3 --> P3T2
    end
    
    subgraph Workers["Worker Processes"]
        W1["Worker 1: 2 nested progress bars"]
        W2["Worker 2: 1 progress bar"]
        W3["Worker 3: 3 nested progress bars"]
    end
    
    W1 -.->|"sends messages for tqdm_id 0, 1"| P1
    W2 -.->|"sends messages for tqdm_id 0"| P2
    W3 -.->|"sends messages for tqdm_id 0, 1, 2"| P3
```

**Sources**: [tqdm_multiprocess/std.py:104-111]()

---

## Supported tqdm Methods

Because `MultiProcessTqdm` uses `__getattr__` to intercept all method calls, it supports **any** method that exists on the real `tqdm.tqdm` class. Common methods include:

| Method | Description | Example Usage |
|--------|-------------|---------------|
| `update(n=1)` | Increment progress by n | `progress.update(5)` |
| `set_description(desc)` | Set progress bar description | `progress.set_description("Processing...")` |
| `set_postfix(**kwargs)` | Set postfix statistics | `progress.set_postfix(loss=0.5)` |
| `refresh()` | Force redraw | `progress.refresh()` |
| `reset(total=None)` | Reset progress to 0 | `progress.reset()` |
| `close()` | Clean up and finalize | `progress.close()` |

**Note**: The `tqdm(iterator)` pattern is **not supported** because iterators cannot be serialized and sent through queues. Workers must use `total=n` and call `update()` manually.

**Sources**: [README.md:6](), [tqdm_multiprocess/std.py:29-33]()

---

## Limitations and Considerations

### No Return Values

Since proxy methods only send messages and don't wait for responses, they cannot return values. For example:

```python
# This will NOT work as expected:
n_items = len(progress)  # Returns the _missing function, not the tqdm length
```

Most tqdm methods are setters rather than getters, so this limitation rarely affects normal usage.

### Queue Message Overhead

Every method call creates a queue message. Excessive updates (e.g., calling `update()` in a tight loop millions of times) can flood the queue and degrade performance. See [Performance Considerations](#6.1) for guidance.

### Process Name Parsing

The main process extracts `process_id` by parsing the process name string (e.g., "ForkPoolWorker-3" → 3). This assumes a specific naming convention and may break if the multiprocessing library changes its naming scheme.

```python
process_id = int(process_id[-1])  # Fragile: assumes single digit
```

**Sources**: [tqdm_multiprocess/std.py:104](), [README.md:8]()

---

## Example: Nested Progress Bars

The example below demonstrates how multiple proxy instances are created for nested progress bars:

```python
def worker_task(input_data, tqdm_func, global_tqdm):
    # First call to tqdm_func creates tqdm_id=0
    with tqdm_func(total=10) as outer:
        outer.set_description("Outer")
        for i in range(10):
            # Second call creates tqdm_id=1
            with tqdm_func(total=5) as inner:
                inner.set_description("Inner")
                for j in range(5):
                    inner.update()
                    global_tqdm.update()
            outer.update()
```

**Message flow**:
1. `tqdm_func(total=10)` → calls `get_multi_tqdm` → creates `MultiProcessTqdm(queue, 0, total=10)` → sends `__init__` message
2. `outer.set_description("Outer")` → sends `set_description` message with `tqdm_id=0`
3. `tqdm_func(total=5)` → creates `MultiProcessTqdm(queue, 1, total=5)` → sends `__init__` message
4. `inner.update()` → sends `update` message with `tqdm_id=1`
5. `global_tqdm.update()` → sends `update` message to global queue with `tqdm_id=0`
6. `outer.update()` → sends `update` message with `tqdm_id=0`

**Sources**: [README.md:42-63](), [tqdm_multiprocess/std.py:41-46]()

---

# Page: Task Wrapper and Helper Functions

# Task Wrapper and Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tqdm_multiprocess/std.py](tqdm_multiprocess/std.py)

</details>



## Purpose and Scope

This page documents the internal helper functions and wrapper mechanisms used by `TqdmMultiProcessPool` to execute user tasks in worker processes. These functions handle task wrapping, progress bar proxy creation, worker initialization, and signal handling. While these functions are internal implementation details, understanding them is valuable for advanced users who need to debug issues, customize behavior, or extend the library.

For information about the proxy classes that these functions create, see [Proxy Classes](#4.3). For details about the `TqdmMultiProcessPool` class that orchestrates these functions, see [TqdmMultiProcessPool Class](#4.1).

**Sources:** [tqdm_multiprocess/std.py:41-64]()

---

## Overview

The task wrapper and helper functions serve as the bridge between user-defined task functions and the multiprocessing infrastructure. They are responsible for:

1. Wrapping user tasks with progress bar injection
2. Creating worker-specific progress bar proxies
3. Initializing worker processes with logging configuration
4. Handling graceful shutdown via signal handling

These functions operate transparently to the user, being called automatically by `TqdmMultiProcessPool.map()`.

**Sources:** [tqdm_multiprocess/std.py:1-196]()

---

## Function Reference

### task_wrapper

```python
def task_wrapper(tqdm_queue, global_tqdm_queue, operation, *args):
```

The `task_wrapper` function is the core wrapper that executes in each worker process. It wraps the user's task function and injects the required `tqdm_func` and `global_tqdm` parameters.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `tqdm_queue` | `multiprocessing.Manager.Queue` | Queue for worker-specific progress bar messages |
| `global_tqdm_queue` | `multiprocessing.Manager.Queue` | Queue for global progress bar messages |
| `operation` | `callable` | The user's task function to execute |
| `*args` | `tuple` | Arguments to pass to the user's task function |

#### Return Value

Returns the result of calling `operation(*args, tqdm_partial, global_tqdm)`.

#### Implementation Details

The function performs the following steps:

1. **Creates an empty tqdm list** (`tqdms_list = []`) to track progress bars created during task execution
2. **Creates a partial function** (`tqdm_partial`) by binding `get_multi_tqdm` with the tqdm queue and list
3. **Creates a global progress proxy** (`global_tqdm`) as a `GlobalMultiProcessTqdm` instance
4. **Invokes the user operation** with original args plus the injected `tqdm_func` and `global_tqdm` parameters

```mermaid
flowchart TB
    TaskWrapper["task_wrapper()"]
    CreateList["tqdms_list = []"]
    CreatePartial["tqdm_partial = partial(get_multi_tqdm, ...)"]
    CreateGlobal["global_tqdm = GlobalMultiProcessTqdm(...)"]
    CallOperation["operation(*args, tqdm_partial, global_tqdm)"]
    ReturnResult["Return operation result"]
    
    TaskWrapper --> CreateList
    CreateList --> CreatePartial
    CreatePartial --> CreateGlobal
    CreateGlobal --> CallOperation
    CallOperation --> ReturnResult
    
    CreatePartial -.->|"binds"| GetMultiTqdm["get_multi_tqdm function"]
    CreatePartial -.->|"binds"| TqdmQueue["tqdm_queue"]
    CreatePartial -.->|"binds"| TqdmsList["tqdms_list"]
    
    CreateGlobal -.->|"creates"| GlobalProxy["GlobalMultiProcessTqdm instance"]
    CreateGlobal -.->|"uses"| GlobalQueue["global_tqdm_queue"]
```

**Sources:** [tqdm_multiprocess/std.py:60-64]()

---

### get_multi_tqdm

```python
def get_multi_tqdm(message_queue, tqdms_list, *args, **kwargs):
```

This helper function creates a `MultiProcessTqdm` proxy instance for a worker process. It is never called directly by user code; instead, it is exposed to user task functions as the `tqdm_func` parameter via partial application.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `message_queue` | `multiprocessing.Manager.Queue` | Queue to send progress bar messages to |
| `tqdms_list` | `list` | List tracking all tqdm instances created in this task |
| `*args` | `tuple` | Positional arguments to pass to `MultiProcessTqdm.__init__` |
| `**kwargs` | `dict` | Keyword arguments to pass to `MultiProcessTqdm.__init__` |

#### Return Value

Returns a new `MultiProcessTqdm` instance.

#### Implementation Details

1. **Assigns a unique ID** - Uses `len(tqdms_list)` as the tqdm_id for this progress bar
2. **Creates the proxy** - Instantiates `MultiProcessTqdm` with the queue, ID, and user arguments
3. **Tracks the instance** - Appends the proxy to `tqdms_list` for reference tracking
4. **Returns the proxy** - User code receives the proxy and can call methods on it

The commented-out line `# kwargs["mininterval"] = 1 # Slow it down` indicates that update frequency can be controlled by modifying kwargs before proxy creation.

```mermaid
flowchart LR
    UserTask["User Task Function"]
    TqdmFunc["tqdm_func (partial)"]
    GetMultiTqdm["get_multi_tqdm()"]
    AssignID["Assign tqdm_id = len(tqdms_list)"]
    CreateProxy["Create MultiProcessTqdm(queue, id, *args, **kwargs)"]
    AppendList["Append to tqdms_list"]
    ReturnProxy["Return proxy"]
    
    UserTask -->|"calls"| TqdmFunc
    TqdmFunc -->|"invokes"| GetMultiTqdm
    GetMultiTqdm --> AssignID
    AssignID --> CreateProxy
    CreateProxy --> AppendList
    AppendList --> ReturnProxy
    ReturnProxy -->|"proxy instance"| UserTask
```

**Sources:** [tqdm_multiprocess/std.py:41-46]()

---

### init_worker

```python
def init_worker(logging_queue):
```

This function initializes each worker process when the process pool is created. It is passed to `multiprocessing.Pool` via the `initializer` parameter.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `logging_queue` | `multiprocessing.Manager.Queue` | Queue for sending log records to the main process |

#### Return Value

None. This function performs side effects only.

#### Implementation Details

The function performs two critical initialization steps:

1. **Configures logging** - Calls `setup_logger_child_process(logging_queue)` to configure the logging system in the worker process to send all log records to the queue
2. **Ignores SIGINT** - Sets the SIGINT signal handler to `SIG_IGN`, preventing worker processes from handling Ctrl-C directly

The SIGINT handling is crucial for graceful shutdown. By ignoring SIGINT in workers, only the main process handles the signal, allowing it to coordinate a controlled shutdown.

**Sources:** [tqdm_multiprocess/std.py:56-58]()

---

### Signal Handling Functions

#### handler

```python
def handler(signal_received, frame):
```

This is the SIGINT signal handler installed in the main process during `TqdmMultiProcessPool.map()` execution.

#### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `signal_received` | `int` | The signal number received (typically SIGINT) |
| `frame` | `frame` | Current stack frame (unused) |

#### Implementation Details

Sets the global `terminate` variable to `True`, which causes the main event loop in `TqdmMultiProcessPool.map()` to exit gracefully.

**Sources:** [tqdm_multiprocess/std.py:49-51]()

---

#### terminate

```python
terminate = False
```

This global boolean flag indicates whether a SIGINT signal has been received. The event loop in `TqdmMultiProcessPool.map()` checks this flag in its main loop condition: `while countdown > 0 and not terminate:`.

When set to `True` by the `handler` function, it triggers graceful shutdown:
- The event loop exits
- Remaining queue messages are processed
- The process pool is closed
- The program exits via `sys.exit(0)`

**Sources:** [tqdm_multiprocess/std.py:48]()

---

## Task Execution Flow

The following diagram shows how these helper functions interact during task execution:

```mermaid
sequenceDiagram
    participant Pool as TqdmMultiProcessPool
    participant Worker as Worker Process
    participant TaskWrap as task_wrapper
    participant GetTqdm as get_multi_tqdm
    participant UserTask as User Task Function
    participant TqdmProxy as MultiProcessTqdm
    participant Queue as tqdm_queue
    
    Pool->>Worker: spawn with init_worker(logging_queue)
    Worker->>Worker: setup_logger_child_process()
    Worker->>Worker: signal(SIGINT, SIG_IGN)
    
    Pool->>Worker: apply_async(task_wrapper, args)
    Worker->>TaskWrap: task_wrapper(tqdm_queue, global_tqdm_queue, operation, *args)
    
    TaskWrap->>TaskWrap: Create tqdms_list = []
    TaskWrap->>TaskWrap: Create tqdm_partial = partial(get_multi_tqdm, ...)
    TaskWrap->>TaskWrap: Create global_tqdm = GlobalMultiProcessTqdm(...)
    
    TaskWrap->>UserTask: operation(*args, tqdm_partial, global_tqdm)
    
    UserTask->>GetTqdm: tqdm_func(total=100, desc="Processing")
    GetTqdm->>GetTqdm: tqdm_id = len(tqdms_list)
    GetTqdm->>TqdmProxy: MultiProcessTqdm(queue, tqdm_id, total=100, desc="Processing")
    TqdmProxy->>Queue: Put (__init__ message)
    GetTqdm->>GetTqdm: Append to tqdms_list
    GetTqdm-->>UserTask: Return proxy
    
    UserTask->>TqdmProxy: update(1)
    TqdmProxy->>Queue: Put (update message)
    
    UserTask-->>TaskWrap: Return result
    TaskWrap-->>Worker: Return result
    Worker-->>Pool: Async result ready
```

**Sources:** [tqdm_multiprocess/std.py:60-64](), [tqdm_multiprocess/std.py:41-46](), [tqdm_multiprocess/std.py:56-58]()

---

## Wrapper Argument Injection

The `task_wrapper` function transforms user task signatures by injecting two additional parameters. This table shows the transformation:

| User Definition | Actual Invocation by task_wrapper |
|----------------|-----------------------------------|
| `def my_task(arg1, arg2, tqdm_func, global_tqdm)` | `my_task(arg1, arg2, tqdm_partial, global_tqdm)` |
| User provides: `(my_task, (value1, value2))` | Wrapper calls: `my_task(value1, value2, tqdm_partial, global_tqdm)` |

The following diagram shows the argument flow:

```mermaid
flowchart TB
    subgraph UserCode["User Code"]
        DefineTask["def my_task(a, b, tqdm_func, global_tqdm):<br/>    progress = tqdm_func(total=10)<br/>    progress.update(1)<br/>    global_tqdm.update(1)"]
        CreateTasks["tasks = [(my_task, (val1, val2)), ...]"]
    end
    
    subgraph PoolMap["TqdmMultiProcessPool.map()"]
        Iterate["For each (operation, args) in tasks"]
        BuildArgs["wrapper_args = (tqdm_queue, global_tqdm_queue, operation) + args"]
        AsyncApply["pool.apply_async(task_wrapper, wrapper_args)"]
    end
    
    subgraph WorkerExec["Worker Process Execution"]
        TaskWrapperCall["task_wrapper(tqdm_queue, global_tqdm_queue, my_task, val1, val2)"]
        CreatePartial["tqdm_partial = partial(get_multi_tqdm, tqdm_queue, tqdms_list)"]
        CreateGlobal["global_tqdm = GlobalMultiProcessTqdm(global_tqdm_queue)"]
        CallUser["my_task(val1, val2, tqdm_partial, global_tqdm)"]
    end
    
    CreateTasks --> Iterate
    Iterate --> BuildArgs
    BuildArgs --> AsyncApply
    AsyncApply --> TaskWrapperCall
    TaskWrapperCall --> CreatePartial
    CreatePartial --> CreateGlobal
    CreateGlobal --> CallUser
    CallUser -.->|"uses"| DefineTask
```

**Sources:** [tqdm_multiprocess/std.py:60-64](), [tqdm_multiprocess/std.py:82-85]()

---

## Worker Initialization Sequence

When `TqdmMultiProcessPool` creates its process pool, each worker is initialized with the `init_worker` function. The initialization chain is:

```mermaid
flowchart TD
    Constructor["TqdmMultiProcessPool.__init__(process_count)"]
    CreateQueues["Create Manager queues:<br/>- logging_queue<br/>- tqdm_queue<br/>- global_tqdm_queue"]
    CreatePartial["worker_init_function = partial(init_worker, logging_queue)"]
    CreatePool["multiprocessing.Pool(process_count, worker_init_function)"]
    
    subgraph EachWorker["For Each Worker Process"]
        CallInit["init_worker(logging_queue)"]
        SetupLogger["setup_logger_child_process(logging_queue)"]
        IgnoreSigint["signal.signal(SIGINT, SIG_IGN)"]
        Ready["Worker Ready"]
    end
    
    Constructor --> CreateQueues
    CreateQueues --> CreatePartial
    CreatePartial --> CreatePool
    CreatePool --> CallInit
    CallInit --> SetupLogger
    SetupLogger --> IgnoreSigint
    IgnoreSigint --> Ready
```

**Sources:** [tqdm_multiprocess/std.py:66-74](), [tqdm_multiprocess/std.py:56-58]()

---

## Signal Handling Architecture

The signal handling mechanism ensures graceful shutdown when the user presses Ctrl-C:

```mermaid
flowchart TB
    subgraph MainProcess["Main Process"]
        MapStart["map() starts"]
        InstallHandler["signal.signal(SIGINT, handler)<br/>Store previous_signal_int"]
        EventLoop["Event loop: while countdown > 0 and not terminate"]
        CheckTerm{"terminate == True?"}
        ClosePool["mp_pool.close()"]
        CleanupQueues["Process remaining queue messages"]
        CloseTqdms["Close all tqdm instances"]
        RestoreHandler["signal.signal(SIGINT, previous_signal_int)"]
        Exit["sys.exit(0)"]
    end
    
    subgraph WorkerProcess["Worker Process"]
        InitWorker["init_worker(logging_queue)"]
        SetIgnore["signal.signal(SIGINT, SIG_IGN)"]
        WorkerLoop["Execute tasks"]
    end
    
    subgraph GlobalState["Global State"]
        TermVar["terminate = False"]
    end
    
    UserSigint["User presses Ctrl-C<br/>(SIGINT)"]
    HandlerFunc["handler(signal, frame)<br/>Sets terminate = True"]
    
    MapStart --> InstallHandler
    InstallHandler --> EventLoop
    EventLoop --> CheckTerm
    CheckTerm -->|"No"| EventLoop
    CheckTerm -->|"Yes"| ClosePool
    ClosePool --> CleanupQueues
    CleanupQueues --> CloseTqdms
    CloseTqdms --> Exit
    
    InitWorker --> SetIgnore
    SetIgnore --> WorkerLoop
    WorkerLoop -.->|"SIGINT ignored"| UserSigint
    
    UserSigint -->|"Delivered to main process"| HandlerFunc
    HandlerFunc -->|"Sets"| TermVar
    TermVar -.->|"Checked by"| EventLoop
```

**Sources:** [tqdm_multiprocess/std.py:48-51](), [tqdm_multiprocess/std.py:56-58](), [tqdm_multiprocess/std.py:78](), [tqdm_multiprocess/std.py:90](), [tqdm_multiprocess/std.py:149-192]()

---

## Usage Notes

### Custom Task Signatures

User task functions **must** accept `tqdm_func` and `global_tqdm` as their final two parameters. The `task_wrapper` always appends these two arguments when calling the user function.

**Correct:**
```python
def my_task(data, index, tqdm_func, global_tqdm):
    progress = tqdm_func(total=len(data))
    # ... process data ...
```

**Incorrect:**
```python
def my_task(data, index):  # Missing required parameters
    # This will cause TypeError when task_wrapper calls it
```

### Progress Bar Tracking

The `tqdms_list` created in `task_wrapper` serves as a registry of all progress bars created during a single task execution. This list is local to each task invocation and is discarded when the task completes. The main process maintains its own separate dictionary of tqdm instances keyed by worker process ID and tqdm ID.

### Signal Handling Limitations

The signal handling approach using a global `terminate` flag has a documented race condition (see comment at [tqdm_multiprocess/std.py:53-55]()). If SIGINT is received in the brief window before the handler is installed, it may not be caught properly. This is a known limitation of Windows-compatible signal handling in Python multiprocessing.

**Sources:** [tqdm_multiprocess/std.py:53-55](), [tqdm_multiprocess/std.py:60-64](), [tqdm_multiprocess/std.py:41-46]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [tqdm_multiprocess/logger.py](tqdm_multiprocess/logger.py)
- [tqdm_multiprocess/std.py](tqdm_multiprocess/std.py)

</details>



## Purpose and Scope

This document explains the internal architecture and design patterns used in tqdm-multiprocess. It describes how the system coordinates between processes, manages progress bars, and handles logging through a queue-based communication infrastructure.

For detailed API documentation of public classes and methods, see [API Reference](#4). For implementation details of specific subsystems, see the child pages: [System Architecture Overview](#5.1), [Queue-Based Communication](#5.2), [Proxy Pattern Implementation](#5.3), and [Event Loop and Message Processing](#5.4).

## Architectural Overview

The tqdm-multiprocess library solves the problem of displaying multiple progress bars from worker processes without console output corruption. It achieves this through process separation: all display rendering occurs exclusively in the main process, while worker processes send progress updates and log messages through inter-process communication queues.

The architecture consists of four primary layers:

| Layer | Components | Responsibility |
|-------|-----------|----------------|
| **Main Process** | `TqdmMultiProcessPool`, event loop | Orchestrates workers, polls queues, renders all output |
| **IPC Infrastructure** | `Manager.Queue` instances | Provides thread-safe, process-safe message passing |
| **Worker Processes** | `multiprocessing.Pool` workers | Execute user tasks with proxy objects |
| **Proxy Layer** | `MultiProcessTqdm`, `GlobalMultiProcessTqdm` | Redirect tqdm calls to queue messages |

Sources: [README.md:1-98](), [tqdm_multiprocess/std.py:1-196]()

## Process Model

### Main Process Architecture

```mermaid
graph TB
    UserCode["User Code"]
    TqdmPool["TqdmMultiProcessPool instance"]
    Manager["multiprocessing.Manager"]
    Pool["multiprocessing.Pool"]
    
    subgraph "Queue Objects"
        TqdmQ["tqdm_queue<br/>(Manager.Queue)"]
        GlobalQ["global_tqdm_queue<br/>(Manager.Queue)"]
        LogQ["logging_queue<br/>(Manager.Queue)"]
    end
    
    subgraph "Event Loop (map method)"
        PollLoop["while countdown > 0"]
        PollTqdm["get_nowait() from tqdm_queue"]
        PollGlobal["get_nowait() from global_tqdm_queue"]
        PollLog["get_nowait() from logging_queue"]
    end
    
    subgraph "Display Renderers"
        WorkerTqdms["tqdms dict<br/>process_id -> tqdm_id -> tqdm instance"]
        GlobalTqdm["global_tqdm parameter"]
        Logger["logger (root)"]
    end
    
    UserCode -->|"__init__(process_count)"| TqdmPool
    TqdmPool -->|creates| Manager
    Manager -->|"Queue()"| TqdmQ
    Manager -->|"Queue()"| GlobalQ
    Manager -->|"Queue()"| LogQ
    
    TqdmPool -->|"Pool(process_count, init_worker)"| Pool
    
    TqdmPool -->|"map(global_tqdm, tasks, ...)"| PollLoop
    PollLoop -->|continuously| PollTqdm
    PollLoop -->|continuously| PollGlobal
    PollLoop -->|continuously| PollLog
    
    PollTqdm -->|"tqdm_id, (process_id, method_name, args, kwargs)"| WorkerTqdms
    PollGlobal -->|"tqdm_id, (process_id, method_name, args, kwargs)"| GlobalTqdm
    PollLog -->|"logger_record"| Logger
    
    WorkerTqdms -->|"getattr(tqdm_instance, method_name)(*args, **kwargs)"| Display["Console Output"]
    GlobalTqdm -->|"getattr(global_tqdm, method_name)(*args, **kwargs)"| Display
    Logger -->|"tqdm.write(message)"| Display
```

The main process instantiates `TqdmMultiProcessPool` at [tqdm_multiprocess/std.py:66-74](), which creates a `multiprocessing.Manager` and three queues. The `map` method at [tqdm_multiprocess/std.py:76-196]() implements an event loop that continuously polls these queues using non-blocking `get_nowait()` calls.

Sources: [tqdm_multiprocess/std.py:66-196]()

### Worker Process Architecture

```mermaid
graph TB
    PoolWorker["Pool worker process"]
    InitWorker["init_worker(logging_queue)"]
    TaskWrapper["task_wrapper(tqdm_queue, global_tqdm_queue, operation, *args)"]
    
    subgraph "Proxy Creation"
        TqdmsList["tqdms_list = []"]
        TqdmPartial["tqdm_partial = partial(get_multi_tqdm, tqdm_queue, tqdms_list)"]
        GlobalProxy["global_tqdm = GlobalMultiProcessTqdm(global_tqdm_queue)"]
    end
    
    subgraph "User Task Execution"
        UserFunc["operation(*args, tqdm_partial, global_tqdm)"]
        CreateTqdm["tqdm_partial(total=N, ...)"]
        UpdateProgress["progress.update()"]
        UpdateGlobal["global_tqdm.update()"]
        LogMessage["logger.info(msg)"]
    end
    
    subgraph "Message Serialization"
        MultiProcessTqdm["MultiProcessTqdm proxy"]
        GlobalMulti["GlobalMultiProcessTqdm proxy"]
        ChildHandler["ChildProcessHandler"]
    end
    
    PoolWorker -->|"at spawn time"| InitWorker
    InitWorker -->|"setup_logger_child_process(logging_queue)"| ChildHandler
    
    PoolWorker -->|"apply_async"| TaskWrapper
    TaskWrapper --> TqdmsList
    TaskWrapper --> TqdmPartial
    TaskWrapper --> GlobalProxy
    
    TaskWrapper -->|"calls"| UserFunc
    UserFunc -->|"create progress bar"| CreateTqdm
    CreateTqdm -->|"returns"| MultiProcessTqdm
    
    UserFunc -->|"update progress"| UpdateProgress
    UpdateProgress -->|"__getattr__ redirect"| MultiProcessTqdm
    MultiProcessTqdm -.->|"message_queue.put((tqdm_id, message))"| TqdmQueue["tqdm_queue"]
    
    UserFunc -->|"update global"| UpdateGlobal
    UpdateGlobal -->|"__getattr__ redirect"| GlobalMulti
    GlobalMulti -.->|"message_queue.put((tqdm_id, message))"| GlobalQueue["global_tqdm_queue"]
    
    UserFunc -->|"log message"| LogMessage
    LogMessage -->|"emit(record)"| ChildHandler
    ChildHandler -.->|"message_queue.put(record)"| LogQueue["logging_queue"]
```

Worker processes are initialized with `init_worker` at [tqdm_multiprocess/std.py:56-58](), which sets up child process logging. Each task executes through `task_wrapper` at [tqdm_multiprocess/std.py:60-64](), which creates proxy objects and injects them into the user's task function.

Sources: [tqdm_multiprocess/std.py:56-64](), [tqdm_multiprocess/logger.py:49-68]()

## Communication Infrastructure

The system uses three `multiprocessing.Manager.Queue` instances for inter-process communication:

| Queue | Created At | Purpose | Message Format |
|-------|-----------|---------|----------------|
| `tqdm_queue` | [std.py:70]() | Worker-specific progress bars | `(tqdm_id, (process_id, method_name, args, kwargs))` |
| `global_tqdm_queue` | [std.py:71]() | Aggregate global progress | `(tqdm_id, (process_id, method_name, args, kwargs))` |
| `logging_queue` | [std.py:69]() | Log records from workers | `logging.LogRecord` object |

### Message Flow Diagram

```mermaid
sequenceDiagram
    participant Worker as "Worker Process"
    participant Proxy as "MultiProcessTqdm"
    participant Queue as "tqdm_queue"
    participant Loop as "Event Loop (main)"
    participant Tqdm as "Actual tqdm instance"
    participant Console as "Console"
    
    Worker->>Proxy: "with tqdm_partial(total=100):"
    Proxy->>Proxy: "__init__(message_queue, tqdm_id, total=100)"
    Proxy->>Queue: "put((tqdm_id, (process_name, '__init__', (100,), {})))"
    
    Worker->>Proxy: "__enter__()"
    Proxy->>Queue: "put((tqdm_id, (process_name, '__enter__', (), {})))"
    
    Loop->>Queue: "get_nowait()"
    Queue-->>Loop: "(tqdm_id, (process_id, '__init__', args, kwargs))"
    Loop->>Tqdm: "tqdms[process_id][tqdm_id] = tqdm.tqdm(*args, **kwargs)"
    
    Loop->>Queue: "get_nowait()"
    Queue-->>Loop: "(tqdm_id, (process_id, '__enter__', (), {}))"
    Loop->>Tqdm: "tqdms[process_id][tqdm_id].__enter__()"
    
    Worker->>Proxy: "progress.update()"
    Proxy->>Proxy: "__getattr__('update')"
    Proxy->>Queue: "put((tqdm_id, (process_name, 'update', (), {})))"
    
    Loop->>Queue: "get_nowait()"
    Queue-->>Loop: "(tqdm_id, (process_id, 'update', (), {}))"
    Loop->>Tqdm: "getattr(tqdms[process_id][tqdm_id], 'update')()"
    Tqdm->>Console: "render progress bar"
```

The proxy pattern enables workers to use a tqdm-like interface while all actual rendering happens in the main process. This prevents console corruption from multiple processes writing simultaneously.

Sources: [tqdm_multiprocess/std.py:13-46](), [tqdm_multiprocess/std.py:98-117]()

## Core Components and Their Responsibilities

### TqdmMultiProcessPool Class

Defined at [tqdm_multiprocess/std.py:66-196](), this class encapsulates the entire multiprocessing infrastructure:

| Method/Attribute | Lines | Responsibility |
|-----------------|-------|----------------|
| `__init__(process_count)` | 67-74 | Creates Manager, three queues, and Pool with worker initialization |
| `map(global_tqdm, tasks, on_error, on_done)` | 76-196 | Event loop: polls queues, updates displays, collects results |

The `map` method implements the core event loop that:
1. Submits tasks via `apply_async` at [std.py:83-85]()
2. Polls logging queue at [std.py:92-96]()
3. Polls tqdm queue at [std.py:98-117]()
4. Polls global tqdm queue at [std.py:119-131]()
5. Checks task completion at [std.py:133-147]()

Sources: [tqdm_multiprocess/std.py:66-196]()

### Proxy Classes

```mermaid
classDiagram
    class MultiProcessTqdm {
        -message_queue
        -tqdm_id
        +__init__(message_queue, tqdm_id, *args, **kwargs)
        +__enter__(*args, **kwargs)
        +__exit__(*args, **kwargs)
        +__getattr__(method_name)
    }
    
    class GlobalMultiProcessTqdm {
        -message_queue
        -tqdm_id
        +__init__(message_queue)
    }
    
    class get_multi_tqdm {
        <<function>>
        +get_multi_tqdm(message_queue, tqdms_list, *args, **kwargs)
    }
    
    MultiProcessTqdm <|-- GlobalMultiProcessTqdm
    get_multi_tqdm ..> MultiProcessTqdm : creates
```

**`MultiProcessTqdm`** at [tqdm_multiprocess/std.py:13-33]():
- Intercepts all method calls via `__getattr__` at [std.py:29-33]()
- Serializes method calls into tuples: `(process_name, method_name, args, kwargs)`
- Sends messages to `message_queue` with format: `(tqdm_id, message)`

**`GlobalMultiProcessTqdm`** at [tqdm_multiprocess/std.py:35-39]():
- Inherits from `MultiProcessTqdm` but overrides `__init__` to skip initialization message
- Fixed `tqdm_id = 0` since there's only one global instance
- Used for aggregate progress tracking across all tasks

**`get_multi_tqdm`** at [tqdm_multiprocess/std.py:41-46]():
- Factory function that creates `MultiProcessTqdm` instances with unique IDs
- Tracks created instances in `tqdms_list`
- Returns proxy object that behaves like tqdm but sends messages to queue

Sources: [tqdm_multiprocess/std.py:13-46]()

### Logging Infrastructure

```mermaid
graph LR
    WorkerLogger["Worker Logger"]
    ChildHandler["ChildProcessHandler"]
    LogQueue["logging_queue"]
    MainLoop["Main Event Loop"]
    RootLogger["Root Logger"]
    TqdmWrite["tqdm.write()"]
    
    WorkerLogger -->|"logger.info(msg)"| ChildHandler
    ChildHandler -->|"emit(record)<br/>put(record)"| LogQueue
    MainLoop -->|"get_nowait()"| LogQueue
    MainLoop -->|"getattr(logger, levelname.lower())(getMessage())"| RootLogger
    RootLogger -->|"TqdmHandler"| TqdmWrite
    TqdmWrite -->|"writes without corruption"| Console["Console"]
```

**`ChildProcessHandler`** at [tqdm_multiprocess/logger.py:49-55]():
- Custom logging handler that redirects log records to a queue
- `emit(record)` method puts the entire `LogRecord` object into the queue

**`setup_logger_child_process`** at [tqdm_multiprocess/logger.py:57-68]():
- Called by `init_worker` at [std.py:56-58]()
- Replaces worker's logging handlers with `ChildProcessHandler`

**`setup_logger_tqdm`** at [tqdm_multiprocess/logger.py:78-98]():
- Configures main process logger to use `tqdm.write()` via `TqdmHandler`
- Prevents log messages from interfering with progress bar rendering

Sources: [tqdm_multiprocess/logger.py:49-98](), [tqdm_multiprocess/std.py:56-58]()

## Data Structures

### Worker tqdms Dictionary

The main process maintains a nested dictionary structure at [tqdm_multiprocess/std.py:80]():

```
tqdms = {
    process_id: {
        tqdm_id: actual_tqdm_instance,
        tqdm_id: actual_tqdm_instance,
        ...
    },
    process_id: {
        ...
    }
}
```

This structure allows multiple progress bars per worker process. The `process_id` is extracted from `multiprocessing.current_process().name` at [std.py:104](), which has format `"PoolWorker-N"`.

### Task Wrapper Arguments

The `task_wrapper` function at [tqdm_multiprocess/std.py:60-64]() receives arguments in this order:

1. `tqdm_queue` - Queue for worker-specific progress
2. `global_tqdm_queue` - Queue for global progress
3. `operation` - User's task function
4. `*args` - User's task arguments

It then creates proxy objects and calls: `operation(*args, tqdm_partial, global_tqdm)`

Sources: [tqdm_multiprocess/std.py:60-64](), [tqdm_multiprocess/std.py:80-85](), [tqdm_multiprocess/std.py:104]()

## Signal Handling

The system handles SIGINT (Ctrl-C) through a global flag at [tqdm_multiprocess/std.py:48-51]():

```python
terminate = False
def handler(signal_received, frame):
    global terminate
    terminate = True
```

The event loop checks `terminate` in its condition at [std.py:90]() and performs cleanup:
- Closes the pool at [std.py:150-151]()
- Drains remaining queue messages at [std.py:153-184]()
- Closes all tqdm instances at [std.py:188-191]()
- Calls `sys.exit(0)` at [std.py:192]()

Worker processes ignore SIGINT via `signal.signal(SIGINT, SIG_IGN)` at [std.py:58]() to prevent premature termination.

Sources: [tqdm_multiprocess/std.py:48-58](), [tqdm_multiprocess/std.py:78](), [tqdm_multiprocess/std.py:90](), [tqdm_multiprocess/std.py:149-192]()

---

# Page: System Architecture Overview

# System Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [tqdm_multiprocess/std.py](tqdm_multiprocess/std.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the tqdm-multiprocess system architecture, explaining how the main process, worker processes, queues, and proxy objects interact to enable multi-process progress bar display without console corruption. For detailed information about specific subsystems, see:

- Queue-based message passing: [5.2](#5.2)
- Proxy pattern mechanics: [5.3](#5.3)
- Event loop implementation: [5.4](#5.4)

## Process Architecture

The tqdm-multiprocess system operates with two distinct process types:

### Main Process Responsibilities

The main process, orchestrated by the `TqdmMultiProcessPool` class, handles:

- **Process pool management**: Creates and manages worker processes via `multiprocessing.Pool`
- **Display rendering**: Maintains actual `tqdm.tqdm` instances and renders all progress bars
- **Event loop execution**: Continuously polls message queues to process updates
- **Result aggregation**: Collects task results and invokes callbacks

### Worker Process Responsibilities

Worker processes, spawned by the pool, handle:

- **Task execution**: Run user-defined task functions with provided arguments
- **Progress reporting**: Send progress updates via proxy objects
- **Logging delegation**: Forward log messages to the main process
- **Isolated execution**: Operate independently without direct console access

```mermaid
graph TB
    MainProcess["Main Process<br/>(TqdmMultiProcessPool)"]
    Worker1["Worker Process 1"]
    Worker2["Worker Process 2"]
    WorkerN["Worker Process N"]
    
    Pool["multiprocessing.Pool"]
    Manager["multiprocessing.Manager"]
    
    MainProcess -->|"creates"| Pool
    MainProcess -->|"creates"| Manager
    Pool -->|"spawns"| Worker1
    Pool -->|"spawns"| Worker2
    Pool -->|"spawns"| WorkerN
    
    Manager -.->|"provides queues to"| MainProcess
    Manager -.->|"provides queues to"| Worker1
    Manager -.->|"provides queues to"| Worker2
    Manager -.->|"provides queues to"| WorkerN
```

**Sources**: [tqdm_multiprocess/std.py:66-74]()

## Communication Infrastructure

The system uses three `multiprocessing.Manager.Queue` instances for inter-process communication:

| Queue Variable | Purpose | Message Source | Message Destination |
|----------------|---------|----------------|---------------------|
| `self.tqdm_queue` | Worker-specific progress bar updates | Worker processes via `MultiProcessTqdm` | Main process event loop |
| `self.global_tqdm_queue` | Global progress bar updates | Worker processes via `GlobalMultiProcessTqdm` | Main process event loop |
| `self.logging_queue` | Log record forwarding | Worker processes via `ChildProcessHandler` | Main process logger |

These queues are created in `TqdmMultiProcessPool.__init__()` at [tqdm_multiprocess/std.py:68-71]():

```python
self.logging_queue = self.mp_manager.Queue()
self.tqdm_queue = self.mp_manager.Queue()
self.global_tqdm_queue = self.mp_manager.Queue()
```

**Sources**: [tqdm_multiprocess/std.py:66-74](), [README.md:1-8]()

## Component Mapping

This diagram maps architectural components to their concrete implementations:

```mermaid
graph TB
    subgraph "Main Process Components"
        PoolClass["TqdmMultiProcessPool<br/>(tqdm_multiprocess/std.py:66)"]
        MapMethod["TqdmMultiProcessPool.map()<br/>(std.py:76)"]
        EventLoopCode["Event Loop<br/>(std.py:90-148)"]
        TqdmInstances["tqdms dict<br/>(std.py:80)"]
    end
    
    subgraph "Worker Process Components"
        TaskWrapperFunc["task_wrapper()<br/>(std.py:60)"]
        TqdmPartial["tqdm_partial<br/>(std.py:62)"]
        ProxyClass["MultiProcessTqdm<br/>(std.py:13)"]
        GlobalProxyClass["GlobalMultiProcessTqdm<br/>(std.py:35)"]
        GetMultiFunc["get_multi_tqdm()<br/>(std.py:41)"]
    end
    
    subgraph "Queue Infrastructure"
        TqdmQ["self.tqdm_queue<br/>(std.py:70)"]
        GlobalQ["self.global_tqdm_queue<br/>(std.py:71)"]
        LoggingQ["self.logging_queue<br/>(std.py:69)"]
    end
    
    subgraph "Initialization"
        InitWorker["init_worker()<br/>(std.py:56)"]
        SetupLogger["setup_logger_child_process()<br/>(logger.py)"]
    end
    
    PoolClass -->|"contains"| MapMethod
    MapMethod -->|"runs"| EventLoopCode
    EventLoopCode -->|"updates"| TqdmInstances
    
    PoolClass -->|"spawns via Pool.apply_async"| TaskWrapperFunc
    TaskWrapperFunc -->|"creates"| TqdmPartial
    TaskWrapperFunc -->|"creates"| GlobalProxyClass
    TqdmPartial -->|"wraps"| GetMultiFunc
    GetMultiFunc -->|"returns"| ProxyClass
    
    ProxyClass -.->|"sends messages to"| TqdmQ
    GlobalProxyClass -.->|"sends messages to"| GlobalQ
    
    EventLoopCode -->|"polls"| TqdmQ
    EventLoopCode -->|"polls"| GlobalQ
    EventLoopCode -->|"polls"| LoggingQ
    
    InitWorker -->|"configures"| SetupLogger
```

**Sources**: [tqdm_multiprocess/std.py:13-196]()

## System Execution Flow

The following diagram shows the complete flow from pool initialization to task completion:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Pool as TqdmMultiProcessPool
    participant Manager as mp.Manager
    participant Worker as Worker Process
    participant Queue as Message Queues
    participant EventLoop as Event Loop
    
    User->>Pool: __init__(process_count=4)
    Pool->>Manager: Manager()
    Manager-->>Pool: manager instance
    Pool->>Manager: create Queue() x3
    Manager-->>Pool: tqdm_queue, global_tqdm_queue, logging_queue
    Pool->>Pool: create Pool(process_count, init_worker)
    
    User->>Pool: map(global_tqdm, tasks, on_error, on_done)
    
    loop For each task
        Pool->>Worker: apply_async(task_wrapper, args)
        Worker->>Worker: create tqdm_partial from get_multi_tqdm
        Worker->>Worker: create GlobalMultiProcessTqdm
        Worker->>Worker: execute user task function
        
        loop During execution
            Worker->>Queue: put((tqdm_id, message))
            EventLoop->>Queue: get_nowait()
            Queue-->>EventLoop: (tqdm_id, message)
            EventLoop->>EventLoop: process message, update tqdm instance
        end
        
        Worker-->>Pool: task result
        Pool->>User: on_done(result) or on_error(result)
    end
    
    Pool-->>User: return task_results list
```

**Sources**: [tqdm_multiprocess/std.py:66-196](), [README.md:16-24]()

## Key Architectural Patterns

### Separation of Display and Execution

All progress bar and logging display occurs exclusively in the main process. Worker processes never write to the console directly, preventing output corruption and ensuring clean visual display.

**Implementation**: Worker processes use proxy objects (`MultiProcessTqdm`, `GlobalMultiProcessTqdm`) that serialize method calls into queue messages [tqdm_multiprocess/std.py:13-33]().

### Message-Based Communication

All inter-process communication uses message passing through queues rather than shared memory or direct IPC mechanisms.

**Message format**: Each message is a tuple containing:
- `tqdm_id`: Integer identifier for the specific progress bar
- `message`: Tuple of `(process_name, method_name, args, kwargs)`

This format is unpacked at [tqdm_multiprocess/std.py:102-103]():

```python
tqdm_id, tqdm_message = self.tqdm_queue.get_nowait()
process_id, method_name, args, kwargs = tqdm_message
```

### Non-Blocking Event Loop

The main process event loop uses non-blocking queue operations (`get_nowait()`) to continuously process messages from all three queues without blocking on any single queue [tqdm_multiprocess/std.py:90-148]().

**Flood detection**: The event loop includes safeguards to detect queue flooding (>1000 messages in one poll cycle) and log warnings [tqdm_multiprocess/std.py:114-115](), [tqdm_multiprocess/std.py:128-129]().

### Lazy Progress Bar Creation

Progress bars are created in the main process only when a worker sends an `__init__` message, allowing dynamic creation during task execution [tqdm_multiprocess/std.py:108-109]():

```python
if method_name == "__init__":
    tqdms[process_id][tqdm_id] = tqdm.tqdm(*args, **kwargs)
```

**Sources**: [tqdm_multiprocess/std.py:90-148]()

## Data Flow Summary

```mermaid
flowchart LR
    UserTask["User Task Function"]
    TqdmFunc["tqdm_func parameter<br/>(partial of get_multi_tqdm)"]
    Proxy["MultiProcessTqdm proxy"]
    Queue["tqdm_queue"]
    EventLoop["Main Process Event Loop"]
    TqdmInstance["Actual tqdm.tqdm instance"]
    Console["Console Display"]
    
    UserTask -->|"calls"| TqdmFunc
    TqdmFunc -->|"creates & returns"| Proxy
    Proxy -->|"serializes method calls to"| Queue
    Queue -->|"polled by"| EventLoop
    EventLoop -->|"updates"| TqdmInstance
    TqdmInstance -->|"renders to"| Console
```

This unidirectional flow ensures that all console output originates from a single process, preventing corruption and enabling clean, synchronized display of multiple progress bars.

**Sources**: [tqdm_multiprocess/std.py:41-64](), [README.md:16-24]()

---

# Page: Queue-Based Communication

# Queue-Based Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [tqdm_multiprocess/std.py](tqdm_multiprocess/std.py)

</details>



## Purpose and Scope

This page documents the queue-based inter-process communication (IPC) infrastructure in tqdm-multiprocess. It explains the three-queue system used to transmit progress updates and logging messages from worker processes to the main process, including queue creation, message formats, and communication patterns.

For the high-level architecture context, see [System Architecture Overview](#5.1). For details on how the main process consumes these queues, see [Event Loop and Message Processing](#5.4). For how proxy objects generate queue messages, see [Proxy Pattern Implementation](#5.3).

---

## Three-Queue System

tqdm-multiprocess uses three separate `multiprocessing.Manager.Queue` instances to segregate different types of messages flowing from worker processes to the main process:

| Queue Name | Purpose | Message Source | Message Consumer |
|------------|---------|----------------|------------------|
| `tqdm_queue` | Worker-specific progress bar updates | `MultiProcessTqdm` proxy instances | Main process event loop |
| `global_tqdm_queue` | Global aggregate progress updates | `GlobalMultiProcessTqdm` proxy instances | Main process event loop |
| `logging_queue` | Log messages from workers | Child process logging handlers | Main process event loop |

This separation enables the main process to handle different message types with appropriate logic while maintaining clean isolation between concerns.

**Sources:** [tqdm_multiprocess/std.py:66-74](), [README.md:1-8]()

---

## Queue Creation and Lifecycle

### Queue Instantiation

All three queues are created in the `TqdmMultiProcessPool.__init__` constructor using `multiprocessing.Manager`:

```mermaid
graph TB
    TqdmPool["TqdmMultiProcessPool.__init__()"]
    Manager["multiprocessing.Manager()"]
    LogQ["self.logging_queue"]
    TqdmQ["self.tqdm_queue"]
    GlobalQ["self.global_tqdm_queue"]
    
    TqdmPool -->|"creates"| Manager
    Manager -->|"Manager.Queue()"| LogQ
    Manager -->|"Manager.Queue()"| TqdmQ
    Manager -->|"Manager.Queue()"| GlobalQ
    
    LogQ -->|"passed to"| InitWorker["init_worker()"]
    TqdmQ -->|"passed to"| TaskWrapper["task_wrapper()"]
    GlobalQ -->|"passed to"| TaskWrapper
    
    InitWorker -->|"configures"| ChildLogger["Child process logger"]
    TaskWrapper -->|"creates proxies with"| ProxyObjects["MultiProcessTqdm instances"]
```

The `multiprocessing.Manager` provides a server process that hosts shared objects. `Manager.Queue()` returns a proxy to a queue object managed by this server, enabling safe cross-process communication.

**Sources:** [tqdm_multiprocess/std.py:67-71]()

### Queue Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: TqdmMultiProcessPool.__init__
    Created --> Active: pool.map() called
    Active --> Active: Workers put messages
    Active --> Active: Main process polls
    Active --> Draining: All tasks complete or SIGINT
    Draining --> Draining: Clear remaining messages
    Draining --> [*]: Return from pool.map()
```

During the draining phase, the main process consumes all remaining messages from the queues to ensure no updates are lost before the method returns.

**Sources:** [tqdm_multiprocess/std.py:153-184]()

---

## Message Formats

### tqdm_queue Message Format

Messages in `tqdm_queue` follow this structure:

```python
(tqdm_id, (process_name, method_name, args, kwargs))
```

| Field | Type | Description |
|-------|------|-------------|
| `tqdm_id` | `int` | Unique identifier for the tqdm instance within the worker |
| `process_name` | `str` | Name of the worker process (e.g., "ForkPoolWorker-1") |
| `method_name` | `str` | Name of the tqdm method being called (e.g., "update", "__init__", "set_description") |
| `args` | `tuple` | Positional arguments to the method |
| `kwargs` | `dict` | Keyword arguments to the method |

Example message for creating a new progress bar:

```python
(0, ("ForkPoolWorker-2", "__init__", (), {"total": 100, "dynamic_ncols": True}))
```

Example message for updating progress:

```python
(0, ("ForkPoolWorker-2", "update", (1,), {}))
```

**Sources:** [tqdm_multiprocess/std.py:14-33](), [tqdm_multiprocess/std.py:99-117]()

### global_tqdm_queue Message Format

Messages in `global_tqdm_queue` use the same structure as `tqdm_queue`:

```python
(tqdm_id, (process_name, method_name, args, kwargs))
```

However, the `tqdm_id` is always `0` for global messages since there is only one global tqdm instance. The `process_name` field is included but not used by the main process when processing global updates.

Example global update message:

```python
(0, ("ForkPoolWorker-3", "update", (5,), {}))
```

**Sources:** [tqdm_multiprocess/std.py:35-39](), [tqdm_multiprocess/std.py:120-131]()

### logging_queue Message Format

The `logging_queue` contains `logging.LogRecord` objects created by the Python logging system:

```python
LogRecord(name, level, pathname, lineno, msg, args, exc_info, func, sinfo)
```

The main process receives these complete `LogRecord` objects and processes them through the root logger using the appropriate level method:

```python
getattr(logger, logger_record.levelname.lower())(logger_record.getMessage())
```

**Sources:** [tqdm_multiprocess/std.py:92-96](), [tqdm_multiprocess/logger.py]()

---

## Queue Operations

### Put Operations (Worker Processes)

Worker processes write to queues through proxy objects. The `MultiProcessTqdm` class implements `__getattr__` to intercept all method calls and convert them to queue messages:

```mermaid
sequenceDiagram
    participant Worker as "Worker Process Code"
    participant Proxy as "MultiProcessTqdm Proxy"
    participant Queue as "tqdm_queue"
    
    Worker->>Proxy: progress.update(1)
    Proxy->>Proxy: __getattr__("update")
    Proxy->>Proxy: Create message tuple
    Note over Proxy: (process_name, "update", (1,), {})
    Proxy->>Queue: put((tqdm_id, message))
    Queue-->>Proxy: (non-blocking)
    Proxy-->>Worker: (returns immediately)
```

The `put()` operation is non-blocking - worker processes never wait for the main process to consume messages. This prevents deadlocks but can lead to queue flooding if updates are too frequent.

**Sources:** [tqdm_multiprocess/std.py:29-33]()

### Get Operations (Main Process)

The main process polls all three queues using non-blocking `get_nowait()` calls within the event loop:

```mermaid
graph LR
    EventLoop["Event Loop Iteration"]
    
    EventLoop -->|"try get_nowait()"| LogQ["logging_queue"]
    EventLoop -->|"try get_nowait()"| TqdmQ["tqdm_queue"]
    EventLoop -->|"try get_nowait()"| GlobalQ["global_tqdm_queue"]
    
    LogQ -->|EmptyQueue| Continue["Continue loop"]
    LogQ -->|LogRecord| ProcessLog["Process log message"]
    
    TqdmQ -->|EmptyQueue| Continue
    TqdmQ -->|Message| ProcessTqdm["Update worker tqdm"]
    
    GlobalQ -->|EmptyQueue| Continue
    GlobalQ -->|Message| ProcessGlobal["Update global tqdm"]
    
    ProcessLog --> EventLoop
    ProcessTqdm --> EventLoop
    ProcessGlobal --> EventLoop
    Continue --> EventLoop
```

The event loop processes up to 1000 messages per queue per iteration, logging a warning if this limit is reached to detect queue flooding.

**Sources:** [tqdm_multiprocess/std.py:90-131]()

---

## Message Flow Architecture

The following diagram shows the complete message flow through the queue system, mapping natural language concepts to actual code entities:

```mermaid
graph TB
    subgraph WorkerProcess["Worker Process"]
        UserTask["User task function"]
        TqdmFunc["tqdm_func (partial of get_multi_tqdm)"]
        GlobalTqdmProxy["GlobalMultiProcessTqdm instance"]
        ChildLogger["Child process logger"]
        
        MultiTqdm["MultiProcessTqdm instance"]
        
        UserTask -->|"calls"| TqdmFunc
        UserTask -->|"calls .update()"| GlobalTqdmProxy
        UserTask -->|"logger.info()"| ChildLogger
        
        TqdmFunc -->|"creates"| MultiTqdm
    end
    
    subgraph QueuesLayer["Manager.Queue Objects"]
        TqdmQueue["self.tqdm_queue"]
        GlobalQueue["self.global_tqdm_queue"]
        LogQueue["self.logging_queue"]
    end
    
    subgraph MainProcess["Main Process"]
        EventLoop["map() event loop"]
        
        TqdmGet["get_nowait() at line 102"]
        GlobalGet["get_nowait() at line 123"]
        LogGet["get_nowait() at line 93"]
        
        TqdmInstances["tqdms[process_id][tqdm_id]"]
        GlobalInstance["global_tqdm parameter"]
        RootLogger["logger (root logger)"]
    end
    
    MultiTqdm -.->|"put((tqdm_id, message))"| TqdmQueue
    GlobalTqdmProxy -.->|"put((0, message))"| GlobalQueue
    ChildLogger -.->|"put(LogRecord)"| LogQueue
    
    EventLoop -->|"polls"| TqdmGet
    EventLoop -->|"polls"| GlobalGet
    EventLoop -->|"polls"| LogGet
    
    TqdmGet -->|"reads"| TqdmQueue
    GlobalGet -->|"reads"| GlobalQueue
    LogGet -->|"reads"| LogQueue
    
    TqdmGet -->|"getattr(tqdms[pid][tid], method)"| TqdmInstances
    GlobalGet -->|"getattr(global_tqdm, method)"| GlobalInstance
    LogGet -->|"getattr(logger, level)"| RootLogger
```

**Sources:** [tqdm_multiprocess/std.py:60-64](), [tqdm_multiprocess/std.py:90-131]()

---

## Queue Message Processing Logic

### Worker tqdm Processing

The main process maintains a nested dictionary `tqdms[process_id][tqdm_id]` to store actual tqdm instances:

```mermaid
flowchart TD
    GetMessage["Get message from tqdm_queue"]
    ExtractTuple["Extract (tqdm_id, tqdm_message)"]
    ExtractMessage["Extract (process_id, method_name, args, kwargs)"]
    ParsePID["Parse process_id from name"]
    
    CheckProcess{"process_id in tqdms?"}
    CreateDict["tqdms[process_id] = {}"]
    
    CheckMethod{"method_name == '__init__'?"}
    CreateTqdm["tqdms[process_id][tqdm_id] = tqdm.tqdm(*args, **kwargs)"]
    CallMethod["getattr(tqdms[process_id][tqdm_id], method_name)(*args, **kwargs)"]
    
    GetMessage --> ExtractTuple
    ExtractTuple --> ExtractMessage
    ExtractMessage --> ParsePID
    ParsePID --> CheckProcess
    
    CheckProcess -->|No| CreateDict
    CheckProcess -->|Yes| CheckMethod
    CreateDict --> CheckMethod
    
    CheckMethod -->|Yes| CreateTqdm
    CheckMethod -->|No| CallMethod
```

The `process_id` is extracted from the process name string (e.g., "ForkPoolWorker-1" → process_id 1) and used as the first-level dictionary key. The `tqdm_id` serves as the second-level key, allowing multiple progress bars per worker.

**Sources:** [tqdm_multiprocess/std.py:99-117]()

### Global tqdm Processing

Global tqdm messages bypass the nested dictionary structure and directly call methods on the `global_tqdm` parameter:

```python
tqdm_id, tqdm_message = self.global_tqdm_queue.get_nowait()
process_id, method_name, args, kwargs = tqdm_message
getattr(global_tqdm, method_name)(*args, **kwargs)
```

The `tqdm_id` is not used for global messages. All workers update the same shared global tqdm instance.

**Sources:** [tqdm_multiprocess/std.py:120-131]()

### Logging Queue Processing

Logging messages are forwarded directly to the root logger using the record's level name:

```python
logger_record = self.logging_queue.get_nowait()
getattr(logger, logger_record.levelname.lower())(logger_record.getMessage())
```

This preserves the original log level (DEBUG, INFO, WARNING, ERROR, etc.) while consolidating all output in the main process.

**Sources:** [tqdm_multiprocess/std.py:92-96]()

---

## Performance Characteristics

### Queue Flooding Detection

The event loop monitors queue depth by counting messages processed per iteration:

```python
count = 0
while True:
    tqdm_id, tqdm_message = self.tqdm_queue.get_nowait()
    # ... process message ...
    count += 1
    if count > 1000:
        logger.info("Tqdm worker queue flood.")
```

When more than 1000 messages accumulate in a single queue during one event loop iteration, a flood warning is logged. This indicates workers are updating too frequently relative to the main process's ability to consume messages.

**Sources:** [tqdm_multiprocess/std.py:113-115](), [tqdm_multiprocess/std.py:127-129]()

### Queue Performance Limitations

The README notes: "Due to the performance limits of the default Python multiprocess queue you need to update your global and worker process tqdms infrequently to avoid flooding the main process."

The `multiprocessing.Queue` implementation uses pickling for serialization, which has overhead. High-frequency updates (e.g., updating on every iteration of a tight loop) can saturate the queue and cause the main process to fall behind, resulting in delayed or choppy progress bar rendering.

Recommended mitigation: Update progress bars in batches (e.g., every N iterations) rather than on every loop iteration.

**Sources:** [README.md:8]()

---

## Queue Cleanup and Draining

After all tasks complete or on SIGINT, the main process drains remaining messages from all queues to ensure no updates are lost:

```mermaid
flowchart TD
    TasksDone["All tasks complete or terminate flag set"]
    
    DrainLog["Drain logging_queue"]
    DrainGlobal["Drain global_tqdm_queue"]
    DrainTqdm["Drain tqdm_queue"]
    
    TasksDone --> DrainLog
    DrainLog --> DrainGlobal
    DrainGlobal --> DrainTqdm
    
    DrainLog -->|"try/except EmptyQueue"| LogLoop["while True: process log records"]
    DrainGlobal -->|"try/except EmptyQueue"| GlobalLoop["while True: process global updates"]
    DrainTqdm -->|"try/except EmptyQueue"| TqdmLoop["while True: process tqdm updates"]
    
    LogLoop -->|"EmptyQueue raised"| DrainGlobal
    GlobalLoop -->|"EmptyQueue raised"| DrainTqdm
    TqdmLoop -->|"EmptyQueue raised"| Return["Return from map()"]
```

This ensures that even if workers generated messages just before termination, those messages are processed and reflected in the final progress bar state.

**Sources:** [tqdm_multiprocess/std.py:153-184]()

---

# Page: Proxy Pattern Implementation

# Proxy Pattern Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tqdm_multiprocess/std.py](tqdm_multiprocess/std.py)

</details>



## Purpose and Scope

This page explains the proxy pattern implementation used in tqdm-multiprocess to redirect tqdm method calls from worker processes to the main process. The proxy classes (`MultiProcessTqdm` and `GlobalMultiProcessTqdm`) serialize method invocations and send them via message queues to the main process, where actual tqdm instances execute the methods.

For information about how queues are managed and polled, see [Queue-Based Communication](#5.2). For information about how the main process processes these messages, see [Event Loop and Message Processing](#5.4).

**Sources:** [tqdm_multiprocess/std.py:13-64]()

---

## Proxy Pattern Overview

The proxy pattern solves a fundamental problem in multiprocess progress bar management: worker processes cannot directly update tqdm instances in the main process. The solution is to create proxy objects in worker processes that mimic the tqdm API but serialize method calls into messages and send them through queues.

```mermaid
graph LR
    subgraph WorkerProcess["Worker Process"]
        ProxyObj["MultiProcessTqdm Proxy"]
        UserCode["User Task Code"]
    end
    
    subgraph IPCLayer["IPC Layer"]
        Queue["message_queue<br/>(Manager.Queue)"]
    end
    
    subgraph MainProcess["Main Process"]
        EventLoop["Event Loop"]
        ActualTqdm["tqdm.tqdm Instance"]
    end
    
    UserCode -->|"proxy.update(1)"| ProxyObj
    ProxyObj -->|"serialize & enqueue"| Queue
    Queue -->|"poll & dequeue"| EventLoop
    EventLoop -->|"actual_tqdm.update(1)"| ActualTqdm
```

**Diagram: Proxy Pattern Message Flow**

**Sources:** [tqdm_multiprocess/std.py:13-33](), [tqdm_multiprocess/std.py:99-111]()

---

## Message Format

All proxy method calls are serialized into a standardized message tuple format before being placed in the queue. Each message is a two-element tuple: `(tqdm_id, tqdm_message)`.

| Component | Type | Description |
|-----------|------|-------------|
| `tqdm_id` | `int` | Unique identifier for the tqdm instance within a worker |
| `tqdm_message` | `tuple` | Four-element tuple containing method call details |

The `tqdm_message` component contains:

| Index | Field | Type | Description |
|-------|-------|------|-------------|
| 0 | `process_id` | `str` | Name of the worker process (from `multiprocessing.current_process().name`) |
| 1 | `method_name` | `str` | Name of the method being invoked (e.g., `"__init__"`, `"update"`, `"close"`) |
| 2 | `args` | `tuple` | Positional arguments passed to the method |
| 3 | `kwargs` | `dict` | Keyword arguments passed to the method |

**Example message:**
```python
(0, ("SpawnProcess-1", "update", (1,), {}))
```

This represents a call to `update(1)` on tqdm instance 0 from process "SpawnProcess-1".

**Sources:** [tqdm_multiprocess/std.py:17-18](), [tqdm_multiprocess/std.py:102-103]()

---

## MultiProcessTqdm Class

The `MultiProcessTqdm` class is the primary proxy implementation, located at [tqdm_multiprocess/std.py:13-33](). It intercepts all tqdm method calls and converts them to queue messages.

### Class Structure

```mermaid
classDiagram
    class MultiProcessTqdm {
        -message_queue: Queue
        -tqdm_id: int
        +__init__(message_queue, tqdm_id, *args, **kwargs)
        +__enter__(*args, **kwargs)
        +__exit__(*args, **kwargs)
        +__getattr__(method_name)
    }
    
    class Queue {
        +put(item)
        +get()
        +get_nowait()
    }
    
    MultiProcessTqdm --> Queue : "sends messages"
    
    note for MultiProcessTqdm "Uses Python's __getattr__ magic method\nto intercept all method calls dynamically"
```

**Diagram: MultiProcessTqdm Class Architecture**

### Constructor Implementation

The `__init__` method at [tqdm_multiprocess/std.py:14-18]() performs two critical operations:

1. **Store queue reference:** Saves the `message_queue` and `tqdm_id` for use in all subsequent method calls
2. **Send initialization message:** Immediately places an `"__init__"` message in the queue with the provided args and kwargs

```python
# Pseudo-code representation of what happens in worker:
proxy = MultiProcessTqdm(queue, 0, total=100, desc="Processing")
# This sends: (0, ("SpawnProcess-1", "__init__", (), {'total': 100, 'desc': "Processing"}))
```

The main process receives this message and creates the actual tqdm instance: `tqdm.tqdm(total=100, desc="Processing")`.

**Sources:** [tqdm_multiprocess/std.py:14-18]()

### Context Manager Protocol

The proxy implements the context manager protocol to support `with` statements at [tqdm_multiprocess/std.py:20-27]():

- `__enter__`: Sends an `"__enter__"` message and returns `self`
- `__exit__`: Sends an `"__exit__"` message with exception information

This allows worker code to use:
```python
with tqdm_func(total=100) as pbar:
    pbar.update(1)
```

**Sources:** [tqdm_multiprocess/std.py:20-27]()

### Dynamic Method Interception

The core of the proxy pattern is the `__getattr__` method at [tqdm_multiprocess/std.py:29-33](). This Python magic method is called whenever an attribute that doesn't exist on the object is accessed.

```mermaid
sequenceDiagram
    participant Code as "User Code"
    participant Proxy as "MultiProcessTqdm Instance"
    participant GetAttr as "__getattr__"
    participant Missing as "_missing closure"
    participant Queue as "message_queue"
    
    Code->>Proxy: "proxy.update(5)"
    Proxy->>GetAttr: "attribute 'update' not found"
    GetAttr->>Missing: "create closure with method_name='update'"
    GetAttr-->>Proxy: "return _missing function"
    Proxy->>Missing: "call _missing(5)"
    Missing->>Queue: "put((tqdm_id, (process_id, 'update', (5,), {})))"
    Missing-->>Code: "return None"
```

**Diagram: Dynamic Method Interception Flow**

The implementation creates a closure (`_missing`) that captures the `method_name` and returns a callable. When that callable is invoked, it constructs and enqueues the message.

This approach allows the proxy to support **any** tqdm method without explicitly implementing each one:
- `update(n)`
- `set_description(desc)`
- `set_postfix(**kwargs)`
- `refresh()`
- `close()`
- Any future tqdm methods

**Sources:** [tqdm_multiprocess/std.py:29-33]()

---

## GlobalMultiProcessTqdm Specialization

The `GlobalMultiProcessTqdm` class at [tqdm_multiprocess/std.py:35-39]() is a specialized variant that inherits from `MultiProcessTqdm` but overrides the constructor.

### Key Differences

| Aspect | MultiProcessTqdm | GlobalMultiProcessTqdm |
|--------|------------------|------------------------|
| Constructor sends message | Yes | No |
| `tqdm_id` value | Assigned sequentially | Always 0 |
| Purpose | Worker-specific progress bars | Global aggregate progress tracking |
| Queue | `tqdm_queue` | `global_tqdm_queue` |

### Implementation Details

The overridden `__init__` at [tqdm_multiprocess/std.py:37-39]():

```python
def __init__(self, message_queue):
    self.message_queue = message_queue
    self.tqdm_id = 0
```

**Why skip the init message?**

The global tqdm instance is created **before** the pool starts in the main process (by user code). The `GlobalMultiProcessTqdm` proxy only needs to send update messages to an existing instance, not create a new one. All workers share the same global tqdm instance in the main process.

**Why `tqdm_id = 0`?**

The ID is not used for routing global messages since there is only one global tqdm instance. The main process at [tqdm_multiprocess/std.py:125]() calls methods directly on the `global_tqdm` parameter without looking up by ID:

```python
getattr(global_tqdm, method_name)(*args, **kwargs)
```

**Sources:** [tqdm_multiprocess/std.py:35-39](), [tqdm_multiprocess/std.py:123-125]()

---

## Proxy Creation and Injection

Worker processes create proxy instances and inject them into user task functions through a two-step mechanism.

### Step 1: get_multi_tqdm Factory Function

The `get_multi_tqdm` function at [tqdm_multiprocess/std.py:41-46]() serves as a factory:

```python
def get_multi_tqdm(message_queue, tqdms_list, *args, **kwargs):
    tqdm_id = len(tqdms_list)  # Auto-increment ID
    multi_tqdm = MultiProcessTqdm(message_queue, tqdm_id, *args, **kwargs)
    tqdms_list.append(multi_tqdm)
    return multi_tqdm
```

**Key behaviors:**
- Automatically assigns sequential `tqdm_id` values based on list length
- Maintains a list of all proxies created in the worker (for cleanup purposes)
- Forwards all args/kwargs to the proxy constructor

**Sources:** [tqdm_multiprocess/std.py:41-46]()

### Step 2: task_wrapper Injection

The `task_wrapper` function at [tqdm_multiprocess/std.py:60-64]() runs in each worker process before the user's task:

```mermaid
graph TB
    TaskWrapper["task_wrapper(tqdm_queue, global_tqdm_queue, operation, *args)"]
    CreateList["Create empty tqdms_list = []"]
    CreatePartial["Create tqdm_partial = partial(get_multi_tqdm, tqdm_queue, tqdms_list)"]
    CreateGlobal["Create global_tqdm = GlobalMultiProcessTqdm(global_tqdm_queue)"]
    CallUser["Call operation(*args, tqdm_partial, global_tqdm)"]
    Return["Return result"]
    
    TaskWrapper --> CreateList
    CreateList --> CreatePartial
    CreatePartial --> CreateGlobal
    CreateGlobal --> CallUser
    CallUser --> Return
```

**Diagram: task_wrapper Execution Flow**

The function creates:

1. **`tqdm_partial`**: A partial function that pre-fills the first two arguments of `get_multi_tqdm`. User code calls this as `tqdm_func(total=100)`.
2. **`global_tqdm`**: A proxy instance connected to the global tqdm queue

These are passed as the last two positional arguments to the user's operation function.

**Sources:** [tqdm_multiprocess/std.py:60-64]()

---

## Complete Method Call Flow

The following diagram traces a complete method call from user code to final execution:

```mermaid
sequenceDiagram
    participant UserTask as "User Task Function"
    participant TqdmFunc as "tqdm_func (partial)"
    participant GetMulti as "get_multi_tqdm"
    participant Proxy as "MultiProcessTqdm Instance"
    participant Queue as "tqdm_queue (Manager.Queue)"
    participant EventLoop as "Main Process Event Loop"
    participant TqdmDict as "tqdms[process_id][tqdm_id]"
    participant ActualTqdm as "Actual tqdm.tqdm Instance"
    
    Note over UserTask: "Worker process execution"
    UserTask->>TqdmFunc: "pbar = tqdm_func(total=100)"
    TqdmFunc->>GetMulti: "get_multi_tqdm(queue, list, total=100)"
    GetMulti->>Proxy: "MultiProcessTqdm(queue, 0, total=100)"
    Proxy->>Queue: "put((0, ('SpawnProcess-1', '__init__', (), {'total': 100})))"
    GetMulti-->>UserTask: "return proxy instance"
    
    UserTask->>Proxy: "pbar.update(5)"
    Proxy->>Proxy: "__getattr__('update') -> _missing closure"
    Proxy->>Queue: "put((0, ('SpawnProcess-1', 'update', (5,), {})))"
    
    Note over EventLoop: "Main process event loop"
    EventLoop->>Queue: "get_nowait()"
    Queue-->>EventLoop: "(0, ('SpawnProcess-1', 'update', (5,), {}))"
    EventLoop->>EventLoop: "Extract: process_id=1, method='update', args=(5,)"
    EventLoop->>TqdmDict: "Look up tqdms[1][0]"
    TqdmDict-->>EventLoop: "Return tqdm instance"
    EventLoop->>ActualTqdm: "tqdm_instance.update(5)"
    ActualTqdm->>ActualTqdm: "Update progress display"
```

**Diagram: Complete Method Call Flow from Worker to Main Process**

**Sources:** [tqdm_multiprocess/std.py:41-46](), [tqdm_multiprocess/std.py:13-33](), [tqdm_multiprocess/std.py:99-111]()

---

## Process ID Extraction

The main process extracts the worker process ID from the process name at [tqdm_multiprocess/std.py:104]():

```python
process_id = int(process_id[-1])  # "SpawnProcess-1" -> 1
```

This assumes process names follow the pattern `"[Prefix]-[ID]"`. The extracted ID is used to organize tqdm instances in a nested dictionary structure:

```python
tqdms[process_id][tqdm_id] = tqdm.tqdm(...)
```

This allows each worker process to have multiple independent progress bars.

**Sources:** [tqdm_multiprocess/std.py:104-106]()

---

## Proxy Lifecycle

The proxy objects have a well-defined lifecycle that differs between worker-specific and global proxies:

| Phase | MultiProcessTqdm | GlobalMultiProcessTqdm |
|-------|------------------|------------------------|
| **Creation** | In worker via `get_multi_tqdm` | In worker via `task_wrapper` |
| **Initialization** | Sends `__init__` message to create tqdm instance | No message sent; instance pre-exists |
| **Usage** | Sends method call messages | Sends method call messages |
| **Cleanup** | Worker may send `close()` or `__exit__()` | Workers send `update()` to increment shared bar |
| **Destruction** | Proxy garbage collected in worker | Proxy garbage collected in worker |

The actual tqdm instances in the main process persist for the duration of the pool's `map()` method and are cleaned up when the method returns or on SIGINT at [tqdm_multiprocess/std.py:186-192]().

**Sources:** [tqdm_multiprocess/std.py:41-46](), [tqdm_multiprocess/std.py:60-64](), [tqdm_multiprocess/std.py:186-192]()

---

## Limitations and Considerations

### No Return Values

The proxy pattern as implemented **does not support methods that return values**. All proxy method calls return `None` because:

1. Messages are sent asynchronously to the queue
2. The worker does not wait for the main process to execute the method
3. There is no response queue for return values

**Impact:** Methods like `tqdm.format_meter()` that return strings cannot be used through the proxy. Only side-effect methods (update, set_description, etc.) are supported.

**Sources:** [tqdm_multiprocess/std.py:29-33]()

### Queue Flooding

Excessive method calls can flood the queue, as detected at [tqdm_multiprocess/std.py:114-115]():

```python
if count > 1000:
    logger.info("Tqdm worker queue flood.")
```

**Recommendation:** Avoid calling `update(1)` in tight loops. Instead, batch updates or use larger increments.

**Sources:** [tqdm_multiprocess/std.py:114-115]()

### Serialization Requirements

All arguments and keyword arguments passed to proxy methods must be **pickle-serializable** because they are sent through `multiprocessing.Manager.Queue`. Non-serializable objects (like file handles, locks, or lambdas) will cause errors.

**Sources:** [tqdm_multiprocess/std.py:17-18]()

### Process Name Assumptions

The process ID extraction at [tqdm_multiprocess/std.py:104]() assumes a specific naming pattern. Custom process names or different multiprocessing start methods may break this assumption.

**Sources:** [tqdm_multiprocess/std.py:104]()

---

## Code Entity Reference

| Entity | Type | Location | Purpose |
|--------|------|----------|---------|
| `MultiProcessTqdm` | class | [tqdm_multiprocess/std.py:13-33]() | Main proxy class for worker-specific progress bars |
| `GlobalMultiProcessTqdm` | class | [tqdm_multiprocess/std.py:35-39]() | Specialized proxy for global progress tracking |
| `get_multi_tqdm` | function | [tqdm_multiprocess/std.py:41-46]() | Factory function for creating proxy instances |
| `task_wrapper` | function | [tqdm_multiprocess/std.py:60-64]() | Wrapper that injects proxies into user tasks |
| `message_queue` | attribute | [tqdm_multiprocess/std.py:15]() | Queue reference stored in proxy |
| `tqdm_id` | attribute | [tqdm_multiprocess/std.py:16]() | Unique identifier for tqdm instance |
| `__getattr__` | method | [tqdm_multiprocess/std.py:29-33]() | Magic method for dynamic method interception |
| `_missing` | closure | [tqdm_multiprocess/std.py:30-32]() | Dynamically created function that enqueues messages |

**Sources:** [tqdm_multiprocess/std.py:13-64]()

---

# Page: Event Loop and Message Processing

# Event Loop and Message Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [tqdm_multiprocess/std.py](tqdm_multiprocess/std.py)

</details>



## Purpose and Scope

This document explains the event loop implementation in tqdm-multiprocess and how it processes messages from worker processes. The event loop is the core mechanism in the main process that continuously polls three message queues and updates visual displays. This page covers the event loop lifecycle, queue polling strategies, message deserialization, and flood detection.

For information about the queue infrastructure and message serialization in worker processes, see [Queue-Based Communication](#5.2). For details on the proxy pattern that generates these messages, see [Proxy Pattern Implementation](#5.3).

## Event Loop Overview

The event loop is implemented in the `map()` method of `TqdmMultiProcessPool` and runs in the main process while worker processes execute tasks. It performs four primary operations in each iteration:

1. Poll the logging queue and forward records to the root logger
2. Poll the worker tqdm queue and update worker-specific progress bars
3. Poll the global tqdm queue and update the global progress bar
4. Check for task completion and invoke callbacks

The event loop uses non-blocking queue operations (`get_nowait()`) to avoid blocking on empty queues, allowing it to continuously service all three queues while monitoring task completion.

**Sources:** [tqdm_multiprocess/std.py:76-196](), [README.md:1-99]()

## Event Loop Lifecycle

### Initialization Phase

The event loop begins when `TqdmMultiProcessPool.map()` is called. Before entering the loop, the following initialization occurs:

| Initialization Step | Code Location | Purpose |
|-------------------|---------------|---------|
| Set up signal handler | [tqdm_multiprocess/std.py:78]() | Install `SIGINT` handler for graceful shutdown |
| Create tqdms dictionary | [tqdm_multiprocess/std.py:80]() | Store actual tqdm instances indexed by process ID and tqdm ID |
| Submit tasks to pool | [tqdm_multiprocess/std.py:82-85]() | Use `apply_async` to queue all tasks |
| Initialize completion tracking | [tqdm_multiprocess/std.py:87-89]() | Create status arrays to track task completion |

```mermaid
sequenceDiagram
    participant UserCode as "User Code"
    participant MapMethod as "TqdmMultiProcessPool.map()"
    participant SignalHandler as "signal.signal()"
    participant Pool as "multiprocessing.Pool"
    participant EventLoop as "Event Loop"
    
    UserCode->>MapMethod: "map(global_tqdm, tasks, on_error, on_done)"
    MapMethod->>SignalHandler: "signal(SIGINT, handler)"
    MapMethod->>MapMethod: "tqdms = {}"
    MapMethod->>MapMethod: "async_results = []"
    
    loop "For each (operation, args) in tasks"
        MapMethod->>Pool: "apply_async(task_wrapper, wrapper_args)"
        Pool-->>MapMethod: "AsyncResult"
        MapMethod->>MapMethod: "async_results.append(result)"
    end
    
    MapMethod->>MapMethod: "completion_status = [False, ...]"
    MapMethod->>MapMethod: "countdown = len(tasks)"
    MapMethod->>MapMethod: "task_results = [None, ...]"
    
    MapMethod->>EventLoop: "Enter while loop"
```

**Sources:** [tqdm_multiprocess/std.py:76-90]()

### Main Loop Execution

The event loop runs while `countdown > 0 and not terminate` [tqdm_multiprocess/std.py:90](). Each iteration processes messages from all three queues and checks task completion:

```mermaid
flowchart TB
    Start["while countdown > 0 and not terminate"]
    
    LogQueue["Poll logging_queue.get_nowait()"]
    LogProcess["Forward log record to root logger"]
    LogEmpty["EmptyQueue exception"]
    
    TqdmQueue["Poll tqdm_queue.get_nowait()"]
    TqdmProcess["Deserialize and dispatch to tqdm instance"]
    TqdmEmpty["EmptyQueue exception"]
    TqdmFlood["Check flood: count > 1000"]
    
    GlobalQueue["Poll global_tqdm_queue.get_nowait()"]
    GlobalProcess["Dispatch to global_tqdm"]
    GlobalEmpty["EmptyQueue exception"]
    GlobalFlood["Check flood: count > 1000"]
    
    CheckCompletion["Check async_result.ready() for all tasks"]
    InvokeCallback["Invoke on_done or on_error callback"]
    UpdateStatus["completion_status[i] = True, countdown -= 1"]
    
    Continue["Continue to next iteration"]
    Exit["Exit loop"]
    
    Start --> LogQueue
    LogQueue -->|"Has message"| LogProcess
    LogQueue -->|"Queue empty"| LogEmpty
    LogProcess --> TqdmQueue
    LogEmpty --> TqdmQueue
    
    TqdmQueue -->|"Has message"| TqdmProcess
    TqdmQueue -->|"Queue empty"| TqdmEmpty
    TqdmProcess --> TqdmFlood
    TqdmFlood -->|"Loop continues"| TqdmQueue
    TqdmFlood -->|"count <= 1000"| GlobalQueue
    TqdmEmpty --> GlobalQueue
    
    GlobalQueue -->|"Has message"| GlobalProcess
    GlobalQueue -->|"Queue empty"| GlobalEmpty
    GlobalProcess --> GlobalFlood
    GlobalFlood -->|"Loop continues"| GlobalQueue
    GlobalFlood -->|"count <= 1000"| CheckCompletion
    GlobalEmpty --> CheckCompletion
    
    CheckCompletion -->|"Task ready"| InvokeCallback
    CheckCompletion -->|"No tasks ready"| Continue
    InvokeCallback --> UpdateStatus
    UpdateStatus --> Continue
    
    Continue --> Start
    Start -->|"countdown == 0 or terminate"| Exit
```

**Sources:** [tqdm_multiprocess/std.py:90-147]()

## Queue Polling Mechanism

### Non-Blocking Queue Operations

The event loop uses `Queue.get_nowait()` for non-blocking message retrieval. This method immediately raises `EmptyQueue` if no messages are available, allowing the loop to continue servicing other queues:

| Queue Operation | Blocking Behavior | Exception on Empty |
|----------------|-------------------|-------------------|
| `queue.get()` | Blocks until message available | Never (blocks indefinitely) |
| `queue.get(timeout=N)` | Blocks up to N seconds | `EmptyQueue` after timeout |
| `queue.get_nowait()` | Never blocks | `EmptyQueue` immediately |

The implementation uses `get_nowait()` exclusively to prevent any queue from starving the others of processing time.

**Sources:** [tqdm_multiprocess/std.py:93, 102, 123]()

### Inner Polling Loops

Each queue is polled using an inner `while True` loop that drains all available messages before moving to the next queue:

```python
# Pattern used for tqdm_queue
try:
    count = 0
    while True:
        tqdm_id, tqdm_message = self.tqdm_queue.get_nowait()
        # Process message
        count += 1
        if count > 1000:
            logger.info("Tqdm worker queue flood.")
except (EmptyQueue, InterruptedError):
    pass
```

This ensures that message bursts are processed efficiently, but includes flood detection to prevent infinite loops if a misbehaving worker continuously enqueues messages.

**Sources:** [tqdm_multiprocess/std.py:99-117, 120-131]()

## Message Processing by Queue Type

### Logging Queue Processing

The logging queue carries `LogRecord` objects from worker processes. The event loop deserializes these records and forwards them to the root logger:

```mermaid
flowchart LR
    Worker["Worker Process<br/>logger.info/warning/error"]
    LogHandler["ChildProcessHandler"]
    LogQueue["logging_queue"]
    EventLoop["Event Loop"]
    RootLogger["Root Logger"]
    Console["Console via tqdm.write"]
    
    Worker --> LogHandler
    LogHandler -->|"Serialize LogRecord"| LogQueue
    LogQueue --> EventLoop
    EventLoop -->|"get_nowait()"| LogQueue
    EventLoop -->|"getattr(logger, levelname.lower())(message)"| RootLogger
    RootLogger --> Console
```

The processing logic extracts the log level dynamically and invokes the corresponding logger method:

```python
logger_record = self.logging_queue.get_nowait()
getattr(logger, logger_record.levelname.lower())(logger_record.getMessage())
```

This pattern allows `DEBUG`, `INFO`, `WARNING`, `ERROR`, and `CRITICAL` levels to be handled uniformly.

**Sources:** [tqdm_multiprocess/std.py:91-96]()

### Worker Tqdm Queue Processing

The worker tqdm queue carries tuples of `(tqdm_id, tqdm_message)` where each message is `(process_id, method_name, args, kwargs)`. The event loop maintains a nested dictionary `tqdms[process_id][tqdm_id]` to store actual tqdm instances:

| Message Field | Type | Purpose | Example |
|--------------|------|---------|---------|
| `tqdm_id` | `int` | Unique identifier for tqdm within a worker | `0`, `1`, `2` |
| `process_id` | `str` | Process name from `multiprocessing.current_process().name` | `"ForkPoolWorker-1"` |
| `method_name` | `str` | Method to invoke on tqdm instance | `"__init__"`, `"update"`, `"set_description"` |
| `args` | `tuple` | Positional arguments for method | `()`, `(1,)` |
| `kwargs` | `dict` | Keyword arguments for method | `{"total": 100, "dynamic_ncols": True}` |

The processing logic handles initialization specially:

```python
process_id = int(process_id[-1])  # Extract numeric suffix
if process_id not in tqdms:
    tqdms[process_id] = {}

if method_name == "__init__":
    tqdms[process_id][tqdm_id] = tqdm.tqdm(*args, **kwargs)
else:
    getattr(tqdms[process_id][tqdm_id], method_name)(*args, **kwargs)
```

**Sources:** [tqdm_multiprocess/std.py:98-117]()

### Global Tqdm Queue Processing

The global tqdm queue has a simpler structure since there's only one global progress bar. Messages have the same format `(tqdm_id, tqdm_message)`, but the `tqdm_id` is ignored:

```python
tqdm_id, tqdm_message = self.global_tqdm_queue.get_nowait()
process_id, method_name, args, kwargs = tqdm_message
getattr(global_tqdm, method_name)(*args, **kwargs)
```

The `global_tqdm` object is passed to `map()` by the user and methods are invoked directly without maintaining a dictionary.

**Sources:** [tqdm_multiprocess/std.py:119-131]()

## Message Deserialization and Dispatch

### Tqdm Method Dispatch Pattern

All tqdm operations use Python's `getattr()` for dynamic method dispatch. This allows the proxy pattern to support any tqdm method without explicit enumeration:

```mermaid
classDiagram
    class MultiProcessTqdm {
        +message_queue
        +tqdm_id
        +__init__()
        +__enter__()
        +__exit__()
        +__getattr__(method_name)
    }
    
    class EventLoop {
        +tqdms: dict
        +process_message()
    }
    
    class TqdmInstance {
        +update()
        +set_description()
        +close()
        +...any tqdm method
    }
    
    MultiProcessTqdm -->|"Serializes to queue"| EventLoop
    EventLoop -->|"getattr(tqdm, method_name)(*args, **kwargs)"| TqdmInstance
    
    note for MultiProcessTqdm "Worker Process"
    note for EventLoop "Main Process"
    note for TqdmInstance "Actual tqdm.tqdm instance"
```

The `__getattr__` magic method in `MultiProcessTqdm` [tqdm_multiprocess/std.py:29-33]() captures all method calls, and the event loop uses `getattr()` to replay them on the actual instance [tqdm_multiprocess/std.py:111]().

**Sources:** [tqdm_multiprocess/std.py:29-33, 111, 125]()

### Process ID Extraction

The event loop extracts a numeric process ID from the process name string to use as a dictionary key:

```python
process_id = int(process_id[-1])  # "ForkPoolWorker-1" -> 1
```

This assumes process names end with a numeric suffix, which is standard for `multiprocessing.Pool` workers. The numeric ID is used to organize tqdm instances by worker:

```
tqdms = {
    1: {0: <tqdm instance>, 1: <tqdm instance>},  # Worker 1's progress bars
    2: {0: <tqdm instance>},                       # Worker 2's progress bars
    3: {},                                          # Worker 3 (no bars yet)
}
```

**Sources:** [tqdm_multiprocess/std.py:104]()

## Flood Detection and Handling

### Flood Detection Logic

To prevent workers from overwhelming the main process with too many messages in a single event loop iteration, the implementation tracks message counts and logs warnings:

```python
count = 0
while True:
    # Process message
    count += 1
    if count > 1000:
        logger.info("Tqdm worker queue flood.")
```

The threshold of 1000 messages per queue per iteration is a hardcoded limit. If exceeded, a warning is logged but processing continues. This prevents infinite loops while still draining the queue.

**Sources:** [tqdm_multiprocess/std.py:113-115, 127-129]()

### Performance Implications

The README warns about queue flooding:

> "Due to the performance limits of the default Python multiprocess queue you need to update your global and worker process tqdms infrequently to avoid flooding the main process."

Each queue operation has overhead, and Python's `multiprocessing.Queue` (implemented with pipes and locks) has limited throughput. High-frequency updates (e.g., updating progress on every iteration of a tight loop) can:

1. Fill the queue faster than the event loop can drain it
2. Cause blocking in worker processes when the queue buffer fills
3. Reduce overall throughput as workers spend time serializing messages

Best practice is to update progress bars infrequently (e.g., every 100 iterations rather than every iteration).

**Sources:** [README.md:8]()

## Task Completion Checking

### Completion Status Tracking

The event loop maintains parallel arrays to track task completion:

```python
completion_status = [False for _ in async_results]
countdown = len(completion_status)
task_results = [None for _ in async_results]
```

Each iteration checks all tasks for completion:

```python
for i, async_result in enumerate(async_results):
    if completion_status[i]:
        continue
    if async_result.ready():
        task_result = async_result.get()
        task_results[i] = task_result
        completion_status[i] = True
        countdown -= 1
```

The `countdown` variable determines when the event loop exits. The loop terminates when `countdown == 0` (all tasks complete) or `terminate == True` (SIGINT received).

**Sources:** [tqdm_multiprocess/std.py:87-89, 133-147]()

### Callback Invocation

When a task completes, the event loop invokes user-provided callbacks:

| Condition | Callback | Invocation Logic |
|-----------|----------|------------------|
| Task returns falsy value | `on_error(result)` | `if not task_result: on_error(task_result)` |
| Always on completion | `on_done(result)` | `on_done(task_result)` invoked after error check |

Note that both callbacks may be invoked for the same task if it returns a falsy value (e.g., `False`, `None`, `0`, `""`). This allows error handling while still tracking completion.

**Sources:** [tqdm_multiprocess/std.py:143-147]()

## Cleanup and Termination

### Normal Termination

When all tasks complete normally (`countdown == 0` with `terminate == False`), the event loop performs a final queue drain to process any remaining messages:

```mermaid
flowchart TD
    ExitLoop["Exit main while loop"]
    DrainLog["Drain logging_queue"]
    DrainGlobal["Drain global_tqdm_queue"]
    DrainTqdm["Drain tqdm_queue"]
    RestoreSignal["Restore previous SIGINT handler"]
    Return["Return task_results"]
    
    ExitLoop --> DrainLog
    DrainLog --> DrainGlobal
    DrainGlobal --> DrainTqdm
    DrainTqdm --> RestoreSignal
    RestoreSignal --> Return
```

The cleanup phase uses the same queue polling logic but ignores all exceptions:

```python
try:
    while True:
        logger_record = self.logging_queue.get_nowait()
        getattr(logger, logger_record.levelname.lower())(logger_record.getMessage())
except (EmptyQueue, InterruptedError):
    pass
except Exception:
    pass  # Ignore any other errors during cleanup
```

This ensures residual messages are processed without failing if queues return corrupted data.

**Sources:** [tqdm_multiprocess/std.py:149-185]()

### SIGINT Termination

When `terminate == True` (set by the signal handler), the event loop enters graceful shutdown:

```python
if terminate:
    logger.info('SIGINT or CTRL-C detected, closing pool. Please wait.')
    self.mp_pool.close()
```

After draining queues, all tqdm instances are explicitly closed:

```python
if terminate:
    logger.info('Terminating.')
    for key, process_tqdms in tqdms.items():
        for key, tqdm_instance in process_tqdms.items():
            if tqdm_instance:
                tqdm_instance.close()
    sys.exit(0)
```

This prevents incomplete progress bars from remaining on screen and ensures clean terminal state before exit.

**Sources:** [tqdm_multiprocess/std.py:149-152, 186-192]()

### Signal Handler Restoration

The event loop temporarily installs a custom `SIGINT` handler during execution and restores the previous handler on normal completion:

```python
self.previous_signal_int = signal.signal(SIGINT, handler)
# ... event loop runs ...
signal.signal(SIGINT, self.previous_signal_int)
```

This ensures that signal handling behavior is not permanently modified by using `TqdmMultiProcessPool`.

**Sources:** [tqdm_multiprocess/std.py:78, 194]()

## Complete Event Loop Flow

```mermaid
stateDiagram-v2
    [*] --> Initialization
    
    Initialization --> SetupSignals: "Install SIGINT handler"
    SetupSignals --> CreateDataStructures: "Initialize tqdms, async_results"
    CreateDataStructures --> SubmitTasks: "apply_async for each task"
    SubmitTasks --> EventLoopEntry: "countdown = task_count"
    
    EventLoopEntry --> PollLogging
    
    state EventLoopIteration {
        PollLogging --> PollWorkerTqdm: "Process log messages"
        PollWorkerTqdm --> PollGlobalTqdm: "Process worker tqdm messages"
        PollGlobalTqdm --> CheckCompletion: "Process global tqdm messages"
        CheckCompletion --> PollLogging: "Update countdown, invoke callbacks"
    }
    
    EventLoopIteration --> ExitCheck: "After each iteration"
    
    ExitCheck --> PollLogging: "countdown > 0 and not terminate"
    ExitCheck --> DrainQueues: "countdown == 0 or terminate"
    
    DrainQueues --> NormalCleanup: "if not terminate"
    DrainQueues --> SIGINTCleanup: "if terminate"
    
    NormalCleanup --> RestoreSignal
    SIGINTCleanup --> ClosePool: "mp_pool.close()"
    ClosePool --> CloseTqdms: "Close all tqdm instances"
    CloseTqdms --> Exit: "sys.exit(0)"
    
    RestoreSignal --> ReturnResults
    ReturnResults --> [*]
    Exit --> [*]
```

**Sources:** [tqdm_multiprocess/std.py:76-196]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/basic_example.py](examples/basic_example.py)
- [tqdm_multiprocess/std.py](tqdm_multiprocess/std.py)

</details>



This page covers advanced usage patterns, performance optimization, signal handling, error callbacks, and nested progress bar management in tqdm-multiprocess. These topics are important for production use and handling edge cases.

For basic usage of `TqdmMultiProcessPool` and progress bars, see [Core Concepts](#3). For API details, see [API Reference](#4). For architectural details about the queue system, see [Architecture](#5).

---

## Performance Considerations

### Queue Flooding Problem

The tqdm-multiprocess library uses Python's `multiprocessing.Manager().Queue()` for inter-process communication. These queues have performance limitations that can cause bottlenecks when messages are sent too frequently.

**Queue Flooding** occurs when worker processes send progress updates faster than the main process can consume them from the queue. This manifests as:

- Degraded progress bar responsiveness
- Increased memory consumption in the queue buffers
- Overall slowdown of the application

The library includes built-in flood detection at [tqdm_multiprocess/std.py:114-115]() for worker queues and [tqdm_multiprocess/std.py:128-129]() for the global queue.

### Queue Message Flow During Flooding

```mermaid
sequenceDiagram
    participant W1 as "Worker Process 1"
    participant W2 as "Worker Process 2"
    participant TQ as "tqdm_queue"
    participant GQ as "global_tqdm_queue"
    participant EL as "Event Loop"
    participant Log as "Logger"
    
    Note over W1,W2: Workers updating too frequently
    
    loop High frequency updates
        W1->>TQ: progress.update() message
        W2->>TQ: progress.update() message
        W1->>GQ: global_tqdm.update() message
        W2->>GQ: global_tqdm.update() message
    end
    
    Note over TQ,GQ: Queue buffers fill up
    
    EL->>TQ: get_nowait() in loop
    EL->>TQ: get_nowait()
    EL->>TQ: get_nowait()
    
    Note over EL: Count > 1000 messages
    
    EL->>Log: logger.info("Tqdm worker queue flood.")
    
    EL->>GQ: get_nowait() in loop
    EL->>GQ: get_nowait()
    EL->>GQ: get_nowait()
    
    Note over EL: Count > 1000 messages
    
    EL->>Log: logger.info("Tqdm global queue flood.")
```

**Sources**: [tqdm_multiprocess/std.py:98-117](), [tqdm_multiprocess/std.py:119-131](), [README.md:8]()

### Update Frequency Recommendations

To avoid queue flooding, follow these guidelines:

| Update Pattern | Recommended Frequency | Rationale |
|----------------|----------------------|-----------|
| Worker progress bars (`tqdm_func`) | Every 100-1000 iterations | Balance responsiveness vs queue traffic |
| Global progress bar (`global_tqdm`) | Every 10-100 worker task completions | Aggregate view doesn't need granular updates |
| Nested progress bars | Outer bars update less frequently | Only innermost bar needs frequent updates |
| Logging statements | Use sparingly in tight loops | Log queue has same limitations |

Example from the codebase showing appropriate update frequency:

At [examples/basic_example.py:27-35](), the innermost loop updates all progress bars on each iteration. With `iterations1 = 100`, this means 100 updates per inner loop completion. For production workloads with thousands or millions of iterations, you should update less frequently:

```python
# Instead of updating every iteration:
for i in range(1000000):
    do_work(i)
    progress.update()  # 1M queue messages!

# Update every N iterations:
for i in range(1000000):
    do_work(i)
    if i % 1000 == 0:  # Only 1000 queue messages
        progress.update(1000)
```

### Flood Detection Implementation

The event loop at [tqdm_multiprocess/std.py:90-131]() processes queues in a non-blocking manner and counts messages processed per polling cycle. When the count exceeds 1000 for either queue, it logs a warning:

```python
count = 0
while True:
    tqdm_id, tqdm_message = self.tqdm_queue.get_nowait()
    # ... process message ...
    count += 1
    if count > 1000:
        logger.info("Tqdm worker queue flood.")
```

This threshold of 1000 messages per cycle indicates that workers are producing updates significantly faster than the main process can render them.

**Sources**: [tqdm_multiprocess/std.py:98-131](), [README.md:8]()

---

## Signal Handling and Graceful Shutdown

### SIGINT (Ctrl-C) Handling Architecture

The tqdm-multiprocess library implements cross-platform signal handling to enable graceful shutdown when users interrupt execution with Ctrl-C (SIGINT).

```mermaid
graph TB
    UserCtrlC["User presses Ctrl-C"]
    MainSigHandler["Main process signal handler<br/>tqdm_multiprocess/std.py:49-51"]
    GlobalFlag["Global 'terminate' flag<br/>set to True"]
    EventLoop["Event loop checks terminate<br/>line 90"]
    PoolClose["mp_pool.close()<br/>line 151"]
    QueueCleanup["Drain remaining queues<br/>lines 156-184"]
    TqdmClose["Close all tqdm instances<br/>lines 188-191"]
    SysExit["sys.exit(0)<br/>line 192"]
    
    WorkerInit["Worker init_worker()<br/>line 56-58"]
    WorkerIgnore["signal.signal(SIGINT, SIG_IGN)<br/>Workers ignore SIGINT"]
    
    UserCtrlC -->|"SIGINT"| MainSigHandler
    MainSigHandler -->|"sets"| GlobalFlag
    GlobalFlag -->|"checked by"| EventLoop
    EventLoop -->|"if terminate"| PoolClose
    PoolClose --> QueueCleanup
    QueueCleanup --> TqdmClose
    TqdmClose --> SysExit
    
    WorkerInit -->|"configures"| WorkerIgnore
    
    style GlobalFlag fill:#ffe1e1
    style EventLoop fill:#fff4e1
    style PoolClose fill:#ffe8cc
```

**Sources**: [tqdm_multiprocess/std.py:48-58](), [tqdm_multiprocess/std.py:78](), [tqdm_multiprocess/std.py:149-192]()

### Signal Handler Implementation

The signal handling mechanism uses a global flag to coordinate shutdown:

**Global Handler**: At [tqdm_multiprocess/std.py:48-51](), a module-level `terminate` flag and handler function are defined:

```python
terminate = False
def handler(signal_received, frame):
    global terminate
    terminate = True
```

**Main Process Registration**: At [tqdm_multiprocess/std.py:78](), the `map()` method registers this handler and saves the previous handler:

```python
self.previous_signal_int = signal.signal(SIGINT, handler)
```

**Worker Process Configuration**: At [tqdm_multiprocess/std.py:56-58](), workers are initialized to ignore SIGINT entirely:

```python
def init_worker(logging_queue):
    setup_logger_child_process(logging_queue)    
    signal.signal(SIGINT, SIG_IGN)
```

This prevents workers from responding to Ctrl-C, allowing only the main process to coordinate shutdown.

### Graceful Shutdown Sequence

When SIGINT is received, the shutdown sequence proceeds as follows:

1. **Event Loop Termination** ([tqdm_multiprocess/std.py:90]()): The main event loop checks `terminate` on each iteration and exits when `True`.

2. **Pool Closure** ([tqdm_multiprocess/std.py:149-151]()): The pool is closed to prevent new tasks from starting:
   ```python
   if terminate:
       logger.info('SIGINT or CTRL-C detected, closing pool. Please wait.')
       self.mp_pool.close()
   ```

3. **Queue Drainage** ([tqdm_multiprocess/std.py:153-184]()): All three queues are drained to process remaining messages:
   - Logging queue: Lines 156-163
   - Global tqdm queue: Lines 165-171  
   - Worker tqdm queue: Lines 173-184

4. **Resource Cleanup** ([tqdm_multiprocess/std.py:186-192]()): All tqdm instances are properly closed and the process exits.

5. **Signal Restoration** ([tqdm_multiprocess/std.py:194]()): If shutdown completes normally (not via SIGINT), the original signal handler is restored.

**Sources**: [tqdm_multiprocess/std.py:76-196]()

### Windows Compatibility Note

The comment at [tqdm_multiprocess/std.py:53-55]() notes that the "correct" cross-platform solution doesn't work on Windows, so this implementation uses a global flag with an acknowledged race condition. Users should avoid pressing Ctrl-C during the brief window between worker spawn and signal handler registration.

**Sources**: [tqdm_multiprocess/std.py:53-55]()

---

## Error Handling and Callbacks

### Callback Mechanism

The `TqdmMultiProcessPool.map()` method accepts two callback functions that are invoked based on task completion status:

| Parameter | Type | Purpose | Invocation Condition |
|-----------|------|---------|---------------------|
| `on_error` | `Callable[[Any], None]` | Handle task failures | Task returns falsy value |
| `on_done` | `Callable[[Any], None]` | Handle task completion | Task completes (always called) |

### Callback Execution Flow

```mermaid
graph TB
    TaskSubmit["Task submitted via<br/>apply_async()"]
    EventLoop["Event loop iteration<br/>line 90"]
    CheckReady["async_result.ready()?<br/>line 137"]
    GetResult["task_result = async_result.get()<br/>line 138"]
    StoreResult["task_results[i] = task_result<br/>line 139"]
    CheckTruthy["if not task_result<br/>line 144"]
    ErrorCallback["on_error(task_result)<br/>line 145"]
    DoneCallback["on_done(task_result)<br/>line 147"]
    Continue["Continue loop"]
    
    TaskSubmit --> EventLoop
    EventLoop --> CheckReady
    CheckReady -->|"False"| Continue
    CheckReady -->|"True"| GetResult
    GetResult --> StoreResult
    StoreResult --> CheckTruthy
    CheckTruthy -->|"Falsy"| ErrorCallback
    CheckTruthy -->|"Truthy"| DoneCallback
    ErrorCallback --> DoneCallback
    DoneCallback --> Continue
    
    style CheckTruthy fill:#ffe1e1
    style ErrorCallback fill:#ffcccc
    style DoneCallback fill:#ccffcc
```

**Sources**: [tqdm_multiprocess/std.py:133-147]()

### Task Result Convention

The error detection at [tqdm_multiprocess/std.py:144]() uses Python's truthiness evaluation:

```python
if not task_result:
    on_error(task_result)
```

This means:
- `False`, `None`, `0`, `""`, `[]`, `{}` are treated as errors
- `True`, non-zero numbers, non-empty containers are treated as success

**Best Practice**: Have task functions return `True` on success and `False` or `None` on failure, as shown in [examples/basic_example.py:46]():

```python
def example_multiprocessing_function(some_input, tqdm_func, global_tqdm):  
    logger.debug(f"Debug test message...")
    logger.info(f"Info test message...")
    some_other_function(tqdm_func, global_tqdm)
    return True  # Explicit success
```

### Callback Implementation Example

From [examples/basic_example.py:48-52]():

```python
def error_callback(result):
    print("Error!")

def done_callback(result):
    print("Done. Result: ", result)
```

### Important Callback Behaviors

1. **Both callbacks always execute**: The `on_done` callback is called for every completed task, regardless of success or failure ([tqdm_multiprocess/std.py:147]()).

2. **Error callback executes first**: When a task fails, `on_error` is called before `on_done` ([tqdm_multiprocess/std.py:145-147]()).

3. **Callbacks execute in main process**: Both callbacks run in the event loop of the main process, not in worker processes.

4. **Callback execution is synchronous**: The event loop blocks on callback execution. Avoid long-running operations in callbacks.

5. **No exception handling**: The code does not wrap callback invocations in try-except blocks. Exceptions in callbacks will propagate and potentially crash the event loop.

**Sources**: [tqdm_multiprocess/std.py:133-147](), [examples/basic_example.py:48-52]()

---

## Nested Progress Bars

### Multi-Level Progress Bar Support

The tqdm-multiprocess library supports arbitrary nesting of progress bars within worker processes. Each worker can create multiple tqdm instances that are all tracked independently.

### Tqdm Tracking Architecture

```mermaid
graph TB
    subgraph "Worker Process"
        TaskFunc["Task function"]
        TqdmFunc["tqdm_func parameter<br/>(partial of get_multi_tqdm)"]
        CreateOuter["Create outer tqdm<br/>tqdm_func(total=X)"]
        CreateMiddle["Create middle tqdm<br/>tqdm_func(total=Y)"]
        CreateInner["Create inner tqdm<br/>tqdm_func(total=Z)"]
        TqdmsList["tqdms_list = []<br/>(task_wrapper local)"]
    end
    
    subgraph "Main Process"
        TqdmsDict["tqdms = {}<br/>process_id -> tqdm_id -> instance"]
        ProcessTqdms["tqdms[process_id] = {}<br/>worker-specific dict"]
        TqdmInstance0["tqdms[pid][0] = tqdm instance"]
        TqdmInstance1["tqdms[pid][1] = tqdm instance"]
        TqdmInstance2["tqdms[pid][2] = tqdm instance"]
    end
    
    TaskFunc -->|"receives"| TqdmFunc
    TqdmFunc -->|"appends to"| TqdmsList
    
    CreateOuter -->|"tqdm_id=0"| TqdmsList
    CreateMiddle -->|"tqdm_id=1"| TqdmsList
    CreateInner -->|"tqdm_id=2"| TqdmsList
    
    TqdmsList -.->|"messages via queue"| ProcessTqdms
    ProcessTqdms -->|"stores"| TqdmInstance0
    ProcessTqdms -->|"stores"| TqdmInstance1
    ProcessTqdms -->|"stores"| TqdmInstance2
    
    style TqdmsList fill:#fff4e1
    style TqdmsDict fill:#e1f5ff
```

**Sources**: [tqdm_multiprocess/std.py:41-46](), [tqdm_multiprocess/std.py:60-64](), [tqdm_multiprocess/std.py:104-111]()

### Tqdm ID Assignment

The `get_multi_tqdm()` function at [tqdm_multiprocess/std.py:41-46]() assigns sequential IDs:

```python
def get_multi_tqdm(message_queue, tqdms_list, *args, **kwargs):
    tqdm_id = len(tqdms_list)  # Sequential ID based on list length
    multi_tqdm = MultiProcessTqdm(message_queue, tqdm_id, *args, **kwargs)
    tqdms_list.append(multi_tqdm)
    return multi_tqdm
```

Each worker process has its own `tqdms_list` created in `task_wrapper` at [tqdm_multiprocess/std.py:61](), so tqdm IDs start at 0 for each worker.

### Main Process Tqdm Management

The main process maintains a nested dictionary structure at [tqdm_multiprocess/std.py:80]():

```python
tqdms = {}  # process_id -> tqdm_id -> tqdm_instance
```

When initializing tqdms, the code at [tqdm_multiprocess/std.py:104-111]() creates the nested structure:

```python
process_id = int(process_id[-1])
if process_id not in tqdms:
    tqdms[process_id] = {}  # Create dict for this process

if method_name == "__init__":
    tqdms[process_id][tqdm_id] = tqdm.tqdm(*args, **kwargs)
else:
    getattr(tqdms[process_id][tqdm_id], method_name)(*args, **kwargs)
```

### Nested Progress Bar Example

The example at [examples/basic_example.py:14-38]() demonstrates three levels of nesting:

**Outer Progress Bar** (lines 16-18):
```python
total_iterations = iterations1 * iterations2 * iterations3
with tqdm_func(total=total_iterations, dynamic_ncols=True) as progress3:
    progress3.set_description("outer")
```

**Middle Progress Bar** (lines 21-22):
```python
total_iterations = iterations1 * iterations2
with tqdm_func(total=total_iterations, dynamic_ncols=True) as progress2:
    progress2.set_description("middle")
```

**Inner Progress Bar** (lines 26-27):
```python
with tqdm_func(total=iterations1, dynamic_ncols=True) as progress1:
    for j in range(iterations1):
        progress1.set_description("inner")
```

All three progress bars are updated in the innermost loop at [examples/basic_example.py:32-35]():

```python
progress1.update()
progress2.update()
progress3.update()
global_tqdm.update()
```

### Best Practices for Nested Progress Bars

1. **Use context managers**: Always use `with tqdm_func(...) as progress:` to ensure proper cleanup.

2. **Set meaningful descriptions**: Use `set_description()` to distinguish nested bars, as shown at [examples/basic_example.py:18,23,30]().

3. **Update outer bars less frequently**: Only the innermost bar needs to update on every iteration. Outer bars can update less frequently to reduce queue traffic.

4. **Avoid excessive nesting**: While arbitrary nesting is supported, more than 3-4 levels becomes visually cluttered and hard to track.

5. **Manage totals carefully**: Ensure outer progress bar totals match the actual number of inner iterations, or updates will overshoot/undershoot the total.

**Sources**: [examples/basic_example.py:14-38](), [tqdm_multiprocess/std.py:41-46](), [tqdm_multiprocess/std.py:60-64]()

### Tqdm Instance Lifecycle

| Phase | Worker Process | Main Process |
|-------|---------------|--------------|
| **Creation** | `MultiProcessTqdm.__init__()` sends init message | Receives message, creates actual `tqdm.tqdm()` instance |
| **Context Entry** | `__enter__()` sends enter message | Calls `__enter__()` on actual instance |
| **Updates** | `update()` sends update message | Calls `update()` on actual instance |
| **Context Exit** | `__exit__()` sends exit message | Calls `__exit__()` on actual instance, closes bar |
| **Cleanup** | Proxy object discarded | Instance removed from `tqdms` dict |

The proxy pattern at [tqdm_multiprocess/std.py:13-33]() ensures all tqdm operations are serialized to the queue and executed on the actual tqdm instance in the main process.

**Sources**: [tqdm_multiprocess/std.py:13-33](), [tqdm_multiprocess/std.py:104-111]()

---

# Page: Performance Considerations

# Performance Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [tqdm_multiprocess/std.py](tqdm_multiprocess/std.py)

</details>



## Purpose and Scope

This page explains the performance characteristics of tqdm-multiprocess, focusing on queue-based communication bottlenecks, update frequency optimization, and best practices to avoid performance degradation. Understanding these considerations is critical for using tqdm-multiprocess effectively in high-throughput scenarios.

For architectural details about the queue system itself, see [Queue-Based Communication](#5.2). For general usage patterns, see [Core Concepts](#3).

---

## Queue Architecture and Performance Bottlenecks

### Communication Infrastructure

The tqdm-multiprocess system relies on three `multiprocessing.Manager().Queue()` instances for inter-process communication:

| Queue Name | Purpose | Source Process | Destination Process | Message Frequency |
|------------|---------|----------------|---------------------|-------------------|
| `tqdm_queue` | Worker-specific progress bar updates | Worker processes | Main process | High (per progress update) |
| `global_tqdm_queue` | Global progress bar updates | Worker processes | Main process | High (per global update) |
| `logging_queue` | Log record transmission | Worker processes | Main process | Variable (per log call) |

**Message Flow Architecture**

```mermaid
flowchart TB
    subgraph WorkerProcesses["Worker Processes (N workers)"]
        W1["Worker 1"]
        W2["Worker 2"]
        WN["Worker N"]
    end
    
    subgraph IPCQueues["IPC Queue Infrastructure<br/>(Manager.Queue instances)"]
        TQ["tqdm_queue<br/>(Worker progress updates)"]
        GQ["global_tqdm_queue<br/>(Global progress updates)"]
        LQ["logging_queue<br/>(Log records)"]
    end
    
    subgraph MainProcess["Main Process Event Loop"]
        direction TB
        EventLoop["Event Loop<br/>(map method, lines 90-131)"]
        
        TQPoll["Tqdm Queue Poll<br/>(lines 99-117)"]
        GQPoll["Global Queue Poll<br/>(lines 120-131)"]
        LQPoll["Logging Queue Poll<br/>(lines 92-96)"]
        
        FloodDetect1["Flood Detection<br/>threshold: 1000 msgs<br/>(line 114)"]
        FloodDetect2["Flood Detection<br/>threshold: 1000 msgs<br/>(line 128)"]
    end
    
    W1 -.->|"progress.update()"| TQ
    W2 -.->|"progress.update()"| TQ
    WN -.->|"progress.update()"| TQ
    
    W1 -.->|"global_tqdm.update()"| GQ
    W2 -.->|"global_tqdm.update()"| GQ
    WN -.->|"global_tqdm.update()"| GQ
    
    W1 -.->|"logger.info/warning/error()"| LQ
    W2 -.->|"logger.info/warning/error()"| LQ
    WN -.->|"logger.info/warning/error()"| LQ
    
    EventLoop --> TQPoll
    EventLoop --> GQPoll
    EventLoop --> LQPoll
    
    TQPoll -->|"reads with get_nowait()"| TQ
    GQPoll -->|"reads with get_nowait()"| GQ
    LQPoll -->|"reads with get_nowait()"| LQ
    
    TQPoll --> FloodDetect1
    GQPoll --> FloodDetect2
```

**Sources:** [tqdm_multiprocess/std.py:66-131](), [README.md:8]()

### Performance Bottleneck Analysis

Python's `multiprocessing.Manager().Queue()` has inherent performance limitations:

1. **Serialization Overhead**: Each message must be pickled (serialized) in the worker process and unpickled (deserialized) in the main process
2. **Network Communication**: Manager queues use socket-based IPC, adding latency compared to shared memory
3. **Thread Synchronization**: Manager queues use locks internally, creating contention under high load
4. **Single-Threaded Processing**: The main process event loop polls queues sequentially and processes messages synchronously

These limitations mean that **high-frequency updates can saturate the queue system**, causing messages to accumulate faster than they can be processed.

**Sources:** [README.md:8](), [tqdm_multiprocess/std.py:68-71]()

---

## Queue Flooding Detection and Impact

### Flood Detection Mechanism

The main process event loop implements flood detection by counting messages processed per polling cycle:

```mermaid
flowchart LR
    subgraph PollingCycle["Single Event Loop Iteration"]
        direction TB
        StartPoll["Start Queue Poll"]
        GetMsg["get_nowait() loop"]
        IncrCount["Increment count"]
        CheckThreshold{"count > 1000?"}
        LogWarning["logger.info('queue flood')"]
        ProcessMsg["Process message<br/>(update tqdm instance)"]
        EndPoll["Continue to next queue"]
    end
    
    StartPoll --> GetMsg
    GetMsg --> IncrCount
    IncrCount --> ProcessMsg
    ProcessMsg --> CheckThreshold
    CheckThreshold -->|Yes| LogWarning
    CheckThreshold -->|No| GetMsg
    LogWarning --> GetMsg
    GetMsg -.->|EmptyQueue exception| EndPoll
```

**Sources:** [tqdm_multiprocess/std.py:99-117](), [tqdm_multiprocess/std.py:120-131]()

### Implementation Details

The flood detection logic appears in two locations:

**Worker Tqdm Queue** ([tqdm_multiprocess/std.py:99-117]()):
```python
count = 0
while True:
    tqdm_id, tqdm_message = self.tqdm_queue.get_nowait()
    # ... process message ...
    count += 1
    if count > 1000:
        logger.info("Tqdm worker queue flood.")
```

**Global Tqdm Queue** ([tqdm_multiprocess/std.py:120-131]()):
```python
count = 0                    
while True:
    tqdm_id, tqdm_message = self.global_tqdm_queue.get_nowait()
    # ... process message ...
    count += 1
    if count > 1000:
        logger.info("Tqdm global queue flood.")
```

**Sources:** [tqdm_multiprocess/std.py:114-115](), [tqdm_multiprocess/std.py:128-129]()

### Impact of Queue Flooding

When queues flood, several negative effects occur:

| Symptom | Cause | Impact | Visibility |
|---------|-------|--------|------------|
| **Progress bar lag** | Messages accumulate faster than processed | Progress bars update in delayed bursts | User-visible |
| **Memory growth** | Unprocessed messages buffer in queue | Increased memory consumption | System-level |
| **Reduced responsiveness** | Event loop spends entire iteration processing backlog | Delayed task completion detection | Functional |
| **Warning messages** | Threshold exceeded (>1000 msgs/cycle) | Log spam | User-visible |

**Sources:** [tqdm_multiprocess/std.py:114-115](), [tqdm_multiprocess/std.py:128-129]()

---

## Update Frequency Recommendations

### The Update Frequency Trade-off

There is an inherent trade-off between progress bar granularity and system performance:

```mermaid
graph LR
    subgraph HighFrequency["High Update Frequency"]
        HF1["✓ Smooth visual updates"]
        HF2["✓ Real-time progress"]
        HF3["✗ Queue flooding"]
        HF4["✗ High serialization overhead"]
        HF5["✗ Event loop saturation"]
    end
    
    subgraph LowFrequency["Low Update Frequency"]
        LF1["✗ Choppy visual updates"]
        LF2["✗ Delayed progress display"]
        LF3["✓ No queue flooding"]
        LF4["✓ Minimal overhead"]
        LF5["✓ Efficient processing"]
    end
    
    subgraph OptimalFrequency["Optimal Update Frequency"]
        OF1["✓ Acceptable visual smoothness"]
        OF2["✓ Timely progress display"]
        OF3["✓ Avoids queue flooding"]
        OF4["✓ Manageable overhead"]
        OF5["Update every 10-100ms or every N iterations"]
    end
```

**Sources:** [README.md:8]()

### Recommended Update Patterns

**Anti-Pattern: Update on Every Iteration**

From [examples/basic_example.py:55-63]():
```python
# This updates on EVERY iteration - acceptable for demonstration
# but may cause flooding in high-throughput scenarios
for j in range(iterations1):
    sleep(0.01)  # 10ms per iteration
    progress1.update()
    progress2.update()
    progress3.update()
    global_tqdm.update()  # 4 queue messages per iteration!
```

This pattern generates 4 queue messages every 10ms (400 messages/second per worker). With 4 workers, this produces **1,600 messages/second**, which can approach flooding thresholds.

**Best Practice: Batch Updates**

```python
# Recommended: Update every N iterations
batch_size = 10
for j in range(iterations1):
    sleep(0.01)
    if (j + 1) % batch_size == 0:
        progress1.update(batch_size)
        progress2.update(batch_size)
        progress3.update(batch_size)
        global_tqdm.update(batch_size)
```

This reduces message frequency to 40 messages/second per worker (160 messages/second total with 4 workers).

**Best Practice: Time-Based Updates**

```python
import time

last_update = time.time()
update_interval = 0.1  # Update every 100ms
accumulated_progress = 0

for j in range(iterations1):
    # Do work...
    accumulated_progress += 1
    
    if time.time() - last_update >= update_interval:
        progress1.update(accumulated_progress)
        accumulated_progress = 0
        last_update = time.time()
```

**Sources:** [examples/basic_example.py:55-63](), [README.md:8]()

### Update Frequency Guidelines

| Work Duration per Iteration | Recommended Update Frequency | Rationale |
|-----------------------------|------------------------------|-----------|
| < 1ms (very fast) | Every 100-1000 iterations | Avoid overwhelming queues |
| 1-10ms (fast) | Every 10-100 iterations | Balance responsiveness and overhead |
| 10-100ms (moderate) | Every 1-10 iterations | Updates naturally throttled by work |
| > 100ms (slow) | Every iteration | Overhead negligible compared to work |

**Sources:** [README.md:8]()

---

## Message Processing Overhead

### Event Loop Processing Flow

The main process event loop processes messages sequentially in this order:

```mermaid
sequenceDiagram
    participant EventLoop as "Event Loop<br/>(map method)"
    participant LQ as "logging_queue"
    participant TQ as "tqdm_queue"
    participant GQ as "global_tqdm_queue"
    participant TI as "tqdm instances"
    participant GL as "global logger"
    
    loop "While tasks incomplete"
        EventLoop->>LQ: "get_nowait()"
        LQ-->>EventLoop: "logger_record or EmptyQueue"
        EventLoop->>GL: "logger.<level>(message)"
        
        EventLoop->>TQ: "get_nowait() loop"
        loop "Until EmptyQueue"
            TQ-->>EventLoop: "(tqdm_id, message)"
            EventLoop->>TI: "method(*args, **kwargs)"
            Note over EventLoop,TI: "Flood check every 1000 msgs"
        end
        
        EventLoop->>GQ: "get_nowait() loop"
        loop "Until EmptyQueue"
            GQ-->>EventLoop: "(tqdm_id, message)"
            EventLoop->>TI: "global_tqdm.method(*args, **kwargs)"
            Note over EventLoop,TI: "Flood check every 1000 msgs"
        end
        
        EventLoop->>EventLoop: "Check task completion"
    end
```

**Sources:** [tqdm_multiprocess/std.py:90-148]()

### Performance Characteristics

**Message Processing Cost Breakdown:**

| Operation | Relative Cost | Location |
|-----------|--------------|----------|
| Pickle serialization (worker) | High | Worker process, automatic |
| Queue transmission | Medium | `queue.put()` in proxy classes |
| Pickle deserialization (main) | High | Main process, automatic |
| Method dispatch | Low | `getattr()` call in event loop |
| Actual tqdm update | Low | Native tqdm operation |

The serialization/deserialization steps dominate the overhead, especially for complex method arguments.

**Sources:** [tqdm_multiprocess/std.py:13-33](), [tqdm_multiprocess/std.py:99-111]()

### Proxy Class Message Generation

Worker processes use proxy classes that generate queue messages for every method call:

**`MultiProcessTqdm` proxy** ([tqdm_multiprocess/std.py:13-33]()):
```python
class MultiProcessTqdm(object):
    def __getattr__(self, method_name):
        def _missing(*args, **kwargs):
            message = (multiprocessing.current_process().name, method_name, args, kwargs)
            self.message_queue.put((self.tqdm_id, message))
        return _missing
```

Each method call like `progress.update(1)` or `progress.set_description("text")` generates a message containing:
- Process name (string)
- Method name (string)
- Arguments tuple (pickled)
- Keyword arguments dict (pickled)

Complex arguments increase serialization cost.

**Sources:** [tqdm_multiprocess/std.py:29-33]()

---

## Performance Best Practices

### 1. Minimize Update Frequency

**Guideline:** Update progress bars infrequently relative to the rate of work completion.

```python
# Good: Batch updates
for i in range(1000):
    do_work()
    if i % 10 == 0:
        progress.update(10)

# Bad: Update every iteration
for i in range(1000):
    do_work()
    progress.update()
```

**Sources:** [README.md:8]()

### 2. Avoid Redundant Method Calls

**Guideline:** Only call methods when state actually changes.

```python
# Good: Set description once
progress.set_description("Processing")
for i in range(1000):
    do_work()
    if i % 10 == 0:
        progress.update(10)

# Bad: Set description repeatedly with same value
for i in range(1000):
    progress.set_description("Processing")  # Generates message every iteration!
    do_work()
    progress.update()
```

**Sources:** [tqdm_multiprocess/std.py:29-33]()

### 3. Use Manual Updates Instead of Iterators

The current implementation does not support `tqdm(iterator)` pattern. Always use manual updates:

```python
# Required pattern
with tqdm_func(total=len(items)) as progress:
    for item in items:
        process(item)
        progress.update()

# NOT supported
for item in tqdm_func(items):  # Will not work correctly
    process(item)
```

**Sources:** [README.md:6]()

### 4. Monitor for Flood Warnings

Watch for flood warning messages in logs:

```
INFO:tqdm_multiprocess.std:Tqdm worker queue flood.
INFO:tqdm_multiprocess.std:Tqdm global queue flood.
```

If you see these warnings, reduce update frequency in your worker tasks.

**Sources:** [tqdm_multiprocess/std.py:115](), [tqdm_multiprocess/std.py:129]()

### 5. Balance Workers and Update Frequency

More workers means more concurrent message generation:

| Worker Count | Max Safe Update Frequency (per worker) | Total Message Rate |
|--------------|----------------------------------------|-------------------|
| 1 | 100 updates/second | 100 messages/second |
| 2 | 50 updates/second | 100 messages/second |
| 4 | 25 updates/second | 100 messages/second |
| 8 | 12 updates/second | 96 messages/second |

Target a total message rate under 100-200 messages/second to avoid flooding.

**Sources:** [README.md:8]()

### 6. Minimize Logging in Tight Loops

From [examples/basic_example.py:57]():
```python
# logger.info("inner") # Spam slows down tqdm too much
```

The example explicitly comments out logging in the innermost loop because logging generates additional queue messages.

**Guideline:** Use logging sparingly in high-frequency loops. Log at coarser granularity (outer loops) or use conditional logging:

```python
if i % 1000 == 0:
    logger.info(f"Processed {i} items")
```

**Sources:** [examples/basic_example.py:57]()

---

## Future Performance Improvements

### Lock-Free Ring Buffer Consideration

From [README.md:8]():
> "Due to the performance limits of the default Python multiprocess queue you need to update your global and worker process tqdms infrequently to avoid flooding the main process. I will attempt to implement a lock free ringbuffer at some point to see if things can be improved."

The current implementation uses `multiprocessing.Manager().Queue()`, which has lock-based synchronization overhead. A potential future enhancement would replace this with a lock-free ring buffer implementation to reduce contention and improve throughput.

**Potential Benefits:**
- Reduced latency per message
- Higher sustainable message throughput
- Less contention under concurrent access
- Better scalability with worker count

**Trade-offs:**
- Increased implementation complexity
- Platform-specific optimizations may be needed
- May require shared memory instead of socket-based IPC

**Sources:** [README.md:8]()

---

## Performance Monitoring Checklist

Use this checklist to ensure optimal performance:

- [ ] Update frequency is appropriate for work duration (see guidelines table)
- [ ] No flood warnings appear in logs
- [ ] Progress bars update smoothly without long delays
- [ ] Method calls (like `set_description`) only occur when state changes
- [ ] Using manual `update()` instead of `tqdm(iterator)` pattern
- [ ] Logging frequency is reasonable (not in tight inner loops)
- [ ] Total message rate is under 100-200 messages/second for all workers combined
- [ ] Worker count is balanced with update frequency

**Sources:** [README.md:8](), [tqdm_multiprocess/std.py:114-115](), [tqdm_multiprocess/std.py:128-129]()

---

# Page: Signal Handling and Graceful Shutdown

# Signal Handling and Graceful Shutdown

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [tqdm_multiprocess/std.py](tqdm_multiprocess/std.py)

</details>



## Purpose and Scope

This page documents how tqdm-multiprocess handles interrupt signals (specifically SIGINT/Ctrl-C) and performs graceful shutdown of the worker pool and associated resources. The signal handling mechanism prevents abrupt termination, ensures proper cleanup of progress bars and queues, and allows users to safely interrupt long-running multiprocessing operations.

For information about the event loop that coordinates message processing during normal operation, see [Event Loop and Message Processing](#5.4). For error handling within task execution, see [Error Handling and Callbacks](#6.3).

## Signal Handling Architecture

The system implements a two-tier signal handling strategy: the main process intercepts SIGINT to initiate graceful shutdown, while worker processes ignore SIGINT entirely to prevent premature termination.

### Main Process Signal Handler

The main process installs a custom SIGINT handler when `TqdmMultiProcessPool.map()` begins execution. This handler sets a global `terminate` flag rather than immediately terminating the process.

**Signal Handler Function:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `terminate` flag | [tqdm_multiprocess/std.py:48]() | Global flag indicating shutdown requested |
| `handler()` function | [tqdm_multiprocess/std.py:49-51]() | Signal handler that sets `terminate = True` |
| Signal installation | [tqdm_multiprocess/std.py:78]() | Saves previous handler and installs custom one |
| Signal restoration | [tqdm_multiprocess/std.py:194]() | Restores original SIGINT handler after completion |

```mermaid
graph TB
    subgraph MainProcess["Main Process"]
        UserCode["User Code<br/>pool.map()"]
        PrevHandler["self.previous_signal_int<br/>(Previous SIGINT Handler)"]
        NewHandler["handler()<br/>Sets terminate=True"]
        EventLoop["Event Loop<br/>while countdown > 0<br/>and not terminate"]
        RestoreHandler["Restore Handler<br/>signal.signal(SIGINT,<br/>self.previous_signal_int)"]
    end
    
    subgraph SignalSource["Operating System"]
        SIGINT["SIGINT Signal<br/>(Ctrl-C)"]
    end
    
    UserCode -->|"signal.signal(SIGINT, handler)"| NewHandler
    UserCode -->|"saves to"| PrevHandler
    SIGINT -.->|"triggers"| NewHandler
    NewHandler -->|"sets global"| TerminateFlag["terminate = True"]
    EventLoop -->|"checks each iteration"| TerminateFlag
    TerminateFlag -->|"if True, breaks loop"| ShutdownSequence["Graceful Shutdown"]
    ShutdownSequence --> RestoreHandler
    RestoreHandler -->|"signal.signal()"| PrevHandler
```

**Sources:** [tqdm_multiprocess/std.py:48-51](), [tqdm_multiprocess/std.py:78](), [tqdm_multiprocess/std.py:90](), [tqdm_multiprocess/std.py:194]()

### Worker Process Signal Handling

Worker processes are initialized with `SIG_IGN` as their SIGINT handler, meaning they completely ignore interrupt signals. This prevents workers from terminating independently when the user presses Ctrl-C, ensuring the main process maintains control over shutdown timing.

```mermaid
graph TB
    subgraph PoolCreation["Pool Creation"]
        CreatePool["multiprocessing.Pool<br/>(process_count, worker_init_function)"]
        WorkerInit["init_worker(logging_queue)"]
    end
    
    subgraph WorkerProcess["Each Worker Process"]
        SetupLogger["setup_logger_child_process<br/>(logging_queue)"]
        IgnoreSignal["signal.signal(SIGINT, SIG_IGN)"]
        TaskExecution["Task Execution<br/>task_wrapper()"]
    end
    
    subgraph SignalBehavior["Signal Behavior"]
        SIGINTWorker["SIGINT to Worker"]
        Ignored["Signal Ignored<br/>(SIG_IGN)"]
        ContinueWork["Worker Continues<br/>Current Task"]
    end
    
    CreatePool -->|"spawns with"| WorkerInit
    WorkerInit -->|"calls"| SetupLogger
    WorkerInit -->|"signal.signal()"| IgnoreSignal
    IgnoreSignal --> TaskExecution
    
    SIGINTWorker -.->|"received by"| IgnoreSignal
    IgnoreSignal --> Ignored
    Ignored --> ContinueWork
```

**Sources:** [tqdm_multiprocess/std.py:56-58](), [tqdm_multiprocess/std.py:73-74]()

### Race Condition Note

The implementation acknowledges a minor race condition in the signal handling approach. The code comment at [tqdm_multiprocess/std.py:53-55]() notes:

> "The 'correct' answer doesn't work on windows at all. Using the version with a very slight race condition. Don't ctrl-c in that miniscule time window..."

This refers to the brief period between when worker processes are spawned and when they install the `SIG_IGN` handler. This approach was chosen for Windows compatibility.

**Sources:** [tqdm_multiprocess/std.py:53-55]()

## Graceful Shutdown Process

When SIGINT is received, the system follows a multi-stage shutdown sequence to ensure all resources are properly cleaned up and all pending messages are processed.

### Shutdown Sequence

```mermaid
sequenceDiagram
    participant User
    participant Handler as handler()<br/>SIGINT Handler
    participant EventLoop as Event Loop<br/>(map method)
    participant TerminateFlag as terminate Flag
    participant Pool as mp_pool<br/>(Worker Pool)
    participant Queues as Message Queues
    participant Tqdms as tqdm Instances
    participant System as sys.exit()
    
    User->>Handler: Press Ctrl-C
    Handler->>TerminateFlag: Set terminate = True
    
    Note over EventLoop: Next loop iteration
    EventLoop->>TerminateFlag: Check "not terminate"
    TerminateFlag-->>EventLoop: terminate == True
    
    EventLoop->>EventLoop: Exit main while loop
    EventLoop->>EventLoop: Log: 'SIGINT detected'
    EventLoop->>Pool: mp_pool.close()
    
    Note over EventLoop,Queues: Drain all queues
    
    loop Drain logging_queue
        EventLoop->>Queues: logging_queue.get_nowait()
        Queues-->>EventLoop: logger_record
        EventLoop->>EventLoop: Process log message
    end
    
    loop Drain global_tqdm_queue
        EventLoop->>Queues: global_tqdm_queue.get_nowait()
        Queues-->>EventLoop: tqdm_message
        EventLoop->>EventLoop: Update global_tqdm
    end
    
    loop Drain tqdm_queue
        EventLoop->>Queues: tqdm_queue.get_nowait()
        Queues-->>EventLoop: tqdm_message
        EventLoop->>EventLoop: Create/update tqdm instances
    end
    
    EventLoop->>EventLoop: Log: 'Terminating.'
    
    loop Close all tqdm instances
        EventLoop->>Tqdms: tqdm_instance.close()
    end
    
    EventLoop->>System: sys.exit(0)
```

**Sources:** [tqdm_multiprocess/std.py:149-192]()

### Shutdown Stages

The shutdown process consists of four distinct stages:

| Stage | Code Location | Description |
|-------|---------------|-------------|
| 1. Interrupt Detection | [tqdm_multiprocess/std.py:90](), [tqdm_multiprocess/std.py:149]() | Event loop detects `terminate` flag, logs SIGINT detection |
| 2. Pool Closure | [tqdm_multiprocess/std.py:151]() | Calls `mp_pool.close()` to stop accepting new tasks |
| 3. Queue Cleanup | [tqdm_multiprocess/std.py:156-184]() | Drains all three queues (logging, global_tqdm, tqdm) |
| 4. Resource Cleanup | [tqdm_multiprocess/std.py:186-192]() | Closes all tqdm instances, calls `sys.exit(0)` |

#### Stage 1: Interrupt Detection

When the `terminate` flag becomes `True`, the main event loop condition `while countdown > 0 and not terminate` evaluates to `False`, breaking the loop at [tqdm_multiprocess/std.py:90](). The system logs an informational message.

#### Stage 2: Pool Closure

The pool is closed using `self.mp_pool.close()` at [tqdm_multiprocess/std.py:151](). This prevents the pool from accepting new tasks but does not forcefully terminate running workers. Workers already executing tasks continue to completion.

#### Stage 3: Queue Cleanup

The system drains all three message queues to process any pending messages sent by workers before shutdown:

```mermaid
graph TB
    subgraph QueueCleanup["Queue Cleanup (Lines 156-184)"]
        direction TB
        
        subgraph LoggingCleanup["Logging Queue Cleanup"]
            LogWhile["while True loop"]
            LogGet["logging_queue.get_nowait()"]
            LogProcess["Process log message<br/>getattr(logger, levelname.lower())"]
            LogCatch["Catch EmptyQueue<br/>and all Exception"]
        end
        
        subgraph GlobalTqdmCleanup["Global Tqdm Queue Cleanup"]
            GlobWhile["while True loop"]
            GlobGet["global_tqdm_queue.get_nowait()"]
            GlobProcess["Update global_tqdm<br/>getattr(global_tqdm, method_name)"]
            GlobCatch["Catch EmptyQueue"]
        end
        
        subgraph WorkerTqdmCleanup["Worker Tqdm Queue Cleanup"]
            WorkWhile["while True loop"]
            WorkGet["tqdm_queue.get_nowait()"]
            WorkProcess["Create/update tqdm instances"]
            WorkCatch["Catch EmptyQueue"]
        end
    end
    
    LogWhile --> LogGet
    LogGet --> LogProcess
    LogProcess --> LogWhile
    LogGet -.->|"if empty"| LogCatch
    
    GlobWhile --> GlobGet
    GlobGet --> GlobProcess
    GlobProcess --> GlobWhile
    GlobGet -.->|"if empty"| GlobCatch
    
    WorkWhile --> WorkGet
    WorkGet --> WorkProcess
    WorkProcess --> WorkWhile
    WorkGet -.->|"if empty"| WorkCatch
```

**Queue Draining Details:**

- **Logging Queue** [tqdm_multiprocess/std.py:156-163](): Processes all pending log records. Uses a broad exception handler to catch any garbage data from `get_nowait()`.
- **Global Tqdm Queue** [tqdm_multiprocess/std.py:165-171](): Applies all pending global progress updates.
- **Worker Tqdm Queue** [tqdm_multiprocess/std.py:173-184](): Processes all pending worker-specific tqdm messages, including creation and updates.

**Sources:** [tqdm_multiprocess/std.py:156-184]()

#### Stage 4: Resource Cleanup

After queues are drained, the system closes all tqdm progress bar instances to clean up terminal state:

```python
# Simplified from tqdm_multiprocess/std.py:186-192
if terminate:
    logger.info('Terminating.')            
    for key, process_tqdms in tqdms.items():
        for key, tqdm_instance in process_tqdms.items():
            if tqdm_instance:
                tqdm_instance.close()
    sys.exit(0)  # Will trigger __exit__
```

The nested loop iterates through all processes' tqdm dictionaries, closing each instance to restore normal terminal output. Finally, `sys.exit(0)` triggers any context manager `__exit__` handlers and terminates the program.

**Sources:** [tqdm_multiprocess/std.py:186-192]()

## Implementation Details

### The terminate Flag

The `terminate` flag is a module-level global variable declared at [tqdm_multiprocess/std.py:48](). It serves as a shared state indicator between the signal handler and the event loop.

**Characteristics:**

| Aspect | Description |
|--------|-------------|
| Scope | Module-level global in `tqdm_multiprocess.std` |
| Initial Value | `False` |
| Modified By | `handler()` function when SIGINT received |
| Checked By | Event loop condition at [tqdm_multiprocess/std.py:90]() |
| Reset | Not reset; process terminates after `terminate = True` |

This simple flag-based approach avoids complex synchronization primitives since the main process is single-threaded and the flag is only written by the signal handler and read by the event loop.

**Sources:** [tqdm_multiprocess/std.py:48-51]()

### Signal Handler Restoration

To ensure the system doesn't permanently modify the user's signal handling configuration, the original SIGINT handler is saved and restored:

```mermaid
graph LR
    Start["map() called"]
    Save["self.previous_signal_int =<br/>signal.signal(SIGINT, handler)"]
    CustomHandler["Custom handler<br/>active during execution"]
    Complete["map() completes<br/>(normal or terminate)"]
    Restore["signal.signal(SIGINT,<br/>self.previous_signal_int)"]
    End["Original handler<br/>restored"]
    
    Start --> Save
    Save --> CustomHandler
    CustomHandler --> Complete
    Complete --> Restore
    Restore --> End
```

The previous handler is saved at [tqdm_multiprocess/std.py:78]() at the beginning of the `map()` method and restored at [tqdm_multiprocess/std.py:194]() after all cleanup is complete (or if execution completes normally without interruption). This ensures that any signal handling configuration the user had before calling `map()` is preserved.

**Sources:** [tqdm_multiprocess/std.py:78](), [tqdm_multiprocess/std.py:194]()

### Exception Handling During Cleanup

The queue cleanup phase uses defensive exception handling to ensure cleanup completes even if queue operations return unexpected data:

```python
# From tqdm_multiprocess/std.py:156-163
try:
    while True:
        logger_record = self.logging_queue.get_nowait()
        getattr(logger, logger_record.levelname.lower())(logger_record.getMessage())
except (EmptyQueue, InterruptedError):
    pass
except Exception:
    pass  # Sometimes get_nowait returns garbage without erroring
```

The logging queue cleanup catches all exceptions (not just `EmptyQueue`) because, as noted in the code comment at [tqdm_multiprocess/std.py:153-155](), `get_nowait()` can sometimes return garbage data without raising an exception. The global and worker tqdm queues only catch `EmptyQueue` and `InterruptedError` since they have more predictable behavior.

**Sources:** [tqdm_multiprocess/std.py:153-163]()

## Platform Considerations

The signal handling implementation includes Windows-specific considerations. The comment at [tqdm_multiprocess/std.py:53-55]() references a StackOverflow discussion about cross-platform signal handling in multiprocessing contexts. The chosen approach (having workers ignore SIGINT while the main process handles it) was selected because the "correct" approach documented in Python's multiprocessing documentation does not work reliably on Windows.

**Sources:** [tqdm_multiprocess/std.py:53-55]()

---

# Page: Error Handling and Callbacks

# Error Handling and Callbacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/basic_example.py](examples/basic_example.py)
- [tqdm_multiprocess/std.py](tqdm_multiprocess/std.py)

</details>



## Purpose and Scope

This page documents the callback mechanism used by `TqdmMultiProcessPool.map()` to handle task completion and error conditions in worker processes. It covers the `error_callback` and `done_callback` parameters, the error detection mechanism, and best practices for implementing callback functions.

For information about graceful shutdown and signal handling, see [Signal Handling and Graceful Shutdown](#6.2). For the overall architecture of the pool, see [TqdmMultiProcessPool Class](#4.1).

---

## Callback Functions Overview

The `TqdmMultiProcessPool.map()` method accepts two callback functions that are invoked in the main process as worker tasks complete:

| Callback Parameter | Purpose | Invocation Timing |
|-------------------|---------|-------------------|
| `on_error` | Handle task failures | Called when a task returns a falsy value |
| `on_done` | Handle task completion | Called after every task completes, regardless of success |

Both callbacks are executed in the main process during the event loop, allowing safe interaction with shared state, progress bars, and logging without multiprocessing complications.

**Sources:** [tqdm_multiprocess/std.py:76](), [README.md:22]()

---

## Error Detection Mechanism

The system determines task failure by evaluating the return value's truthiness:

```mermaid
flowchart TD
    TaskComplete["async_result.ready() returns True"]
    GetResult["task_result = async_result.get()"]
    StoreResult["task_results[i] = task_result"]
    CheckTruthy{"if not task_result"}
    CallError["on_error(task_result)"]
    CallDone["on_done(task_result)"]
    
    TaskComplete --> GetResult
    GetResult --> StoreResult
    StoreResult --> CheckTruthy
    CheckTruthy -->|"Falsy (None, False, 0, [], etc.)"| CallError
    CheckTruthy -->|"Truthy"| CallDone
    CallError --> CallDone
```

The implementation [tqdm_multiprocess/std.py:143-147]() uses this logic:

```python
# Task failed, do on_error
if not task_result:
    on_error(task_result)

on_done(task_result)
```

### Important Implications

1. **Both callbacks may be invoked for the same task**: If a task returns a falsy value, `on_error` is called first, then `on_done`.
2. **Falsy return values are treated as errors**: Returning `None`, `False`, `0`, `[]`, `""`, etc. triggers the error callback.
3. **Exceptions are not automatically caught**: Uncaught exceptions in worker tasks will cause `async_result.get()` to raise, terminating the event loop.

**Sources:** [tqdm_multiprocess/std.py:134-147]()

---

## Callback Function Signatures

### Expected Signature

Both callback functions must accept a single parameter: the task's return value.

```python
def error_callback(result):
    # Handle task failure
    # result is the falsy value returned by the task
    pass

def done_callback(result):
    # Handle task completion
    # result is the value returned by the task (may be falsy or truthy)
    pass
```

### Example Implementation

From [examples/basic_example.py:48-52]():

```python
def error_callback(result):
    print("Error!")

def done_callback(result):
    print("Done. Result: ", result)
```

Used in [examples/basic_example.py:63]():

```python
results = pool.map(global_progress, initial_tasks, error_callback, done_callback)
```

**Sources:** [examples/basic_example.py:48-63]()

---

## Task Completion Flow

The following diagram shows how task results flow through the event loop and invoke callbacks:

```mermaid
sequenceDiagram
    participant EventLoop as "Event Loop<br/>(Main Process)"
    participant AsyncResult as "async_result<br/>AsyncResult Object"
    participant TaskResults as "task_results List"
    participant ErrorCB as "error_callback"
    participant DoneCB as "done_callback"
    
    EventLoop->>AsyncResult: Check async_result.ready()
    AsyncResult-->>EventLoop: True (task completed)
    
    EventLoop->>AsyncResult: async_result.get()
    AsyncResult-->>EventLoop: task_result value
    
    EventLoop->>TaskResults: Store task_results[i] = task_result
    EventLoop->>EventLoop: Set completion_status[i] = True
    EventLoop->>EventLoop: countdown -= 1
    
    EventLoop->>EventLoop: Evaluate "if not task_result"
    
    alt Task returned falsy value
        EventLoop->>ErrorCB: on_error(task_result)
        ErrorCB-->>EventLoop: Return
    end
    
    EventLoop->>DoneCB: on_done(task_result)
    DoneCB-->>EventLoop: Return
    
    EventLoop->>EventLoop: Continue to next iteration
```

**Sources:** [tqdm_multiprocess/std.py:133-147]()

---

## Exception Handling in Worker Processes

### Unhandled Exceptions

If a worker task raises an exception that is not caught within the task function, the exception propagates through `multiprocessing.Pool.apply_async()`:

1. The exception is pickled and stored in the `AsyncResult` object
2. When the main process calls `async_result.get()`, the exception is re-raised
3. This terminates the event loop in [tqdm_multiprocess/std.py:138]()

### Recommended Pattern: Return Error Indicators

To prevent event loop termination, task functions should catch exceptions and return falsy values:

```python
def robust_task(input_data, tqdm_func, global_tqdm):
    try:
        # Perform work
        result = process_data(input_data)
        return result  # Return truthy value on success
    except Exception as e:
        logger.error(f"Task failed: {e}")
        return None  # Return falsy value to trigger error_callback
```

This approach ensures:
- The error callback receives notification of failure
- The event loop continues processing remaining tasks
- Error information is logged for debugging

### Alternative Pattern: Return Error Details

For more informative error handling, return a tuple or dict:

```python
def detailed_task(input_data, tqdm_func, global_tqdm):
    try:
        result = process_data(input_data)
        return {"success": True, "data": result}
    except Exception as e:
        return {"success": False, "error": str(e)}

def error_callback(result):
    if isinstance(result, dict) and not result.get("success"):
        logger.error(f"Task failed: {result['error']}")
```

**Sources:** [tqdm_multiprocess/std.py:138](), [examples/basic_example.py:42-46]()

---

## Callback Execution Context

### Event Loop Integration

Callbacks are invoked within the main process event loop [tqdm_multiprocess/std.py:90-147]():

```mermaid
graph TB
    subgraph MainProcess["Main Process Event Loop"]
        PollQueues["Poll Queues<br/>(logging, tqdm, global_tqdm)"]
        CheckCompletion["Check Task Completion<br/>for i, async_result in enumerate(async_results)"]
        ProcessResult["Process Result<br/>task_result = async_result.get()"]
        InvokeCallbacks["Invoke Callbacks<br/>on_error(), on_done()"]
    end
    
    PollQueues --> CheckCompletion
    CheckCompletion --> ProcessResult
    ProcessResult --> InvokeCallbacks
    InvokeCallbacks --> PollQueues
    
    style InvokeCallbacks fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Thread Safety Considerations

Since callbacks execute in the main process, they can safely:
- Update shared data structures
- Write to files without locks
- Call `tqdm.write()` for output
- Modify the `global_tqdm` progress bar

They should NOT:
- Perform blocking operations (blocks the event loop)
- Make assumptions about execution order (tasks complete asynchronously)

**Sources:** [tqdm_multiprocess/std.py:90-147]()

---

## Best Practices

### 1. Keep Callbacks Lightweight

The event loop must continuously poll queues and check task completion. Heavy processing in callbacks delays queue processing and progress bar updates.

**Good:**
```python
def error_callback(result):
    logger.error(f"Task failed with result: {result}")
    error_count[0] += 1  # Quick counter update
```

**Avoid:**
```python
def error_callback(result):
    # Heavy I/O or computation blocks the event loop
    detailed_analysis = perform_expensive_analysis(result)
    write_large_report(detailed_analysis)
```

### 2. Use Callbacks for Coordination

Callbacks are ideal for aggregating statistics or coordinating between tasks:

```python
success_count = [0]
error_count = [0]

def error_callback(result):
    error_count[0] += 1

def done_callback(result):
    if result:  # Truthy = success
        success_count[0] += 1
    print(f"Progress: {success_count[0]} succeeded, {error_count[0]} failed")
```

### 3. Return Meaningful Values from Tasks

Design task return values to be informative:

```python
def example_task(item_id, tqdm_func, global_tqdm):
    try:
        result = process_item(item_id)
        return {"id": item_id, "success": True, "result": result}
    except Exception as e:
        logger.error(f"Item {item_id} failed: {e}")
        return {"id": item_id, "success": False, "error": str(e)}
```

### 4. Handle Both Success and Failure in done_callback

Since `done_callback` is always invoked, it can handle both cases:

```python
def done_callback(result):
    if isinstance(result, dict):
        if result.get("success"):
            logger.info(f"Completed item {result['id']}")
        else:
            logger.warning(f"Failed item {result['id']}: {result['error']}")
    else:
        logger.warning(f"Unexpected result format: {result}")
```

**Sources:** [examples/basic_example.py:48-63](), [README.md:22]()

---

## Limitations and Gotchas

### 1. Truthiness-Based Error Detection

The current implementation treats any falsy return value as an error:

```python
# All of these trigger error_callback:
return None
return False
return 0
return []
return ""
return {}
```

**Workaround:** Explicitly return `True` for success or use structured return values:
```python
# Option 1: Always return True on success
def task(data, tqdm_func, global_tqdm):
    process(data)
    return True  # Explicit success

# Option 2: Use structured returns
def task(data, tqdm_func, global_tqdm):
    result = process(data)
    return {"success": True, "data": result}
```

### 2. No Built-in Retry Mechanism

Failed tasks are not automatically retried. Implement retry logic in callbacks if needed:

```python
retry_queue = []

def error_callback(result):
    if isinstance(result, dict) and result.get("retryable"):
        retry_queue.append(result["task_info"])

# After initial pool.map() completes:
if retry_queue:
    retry_tasks = [(func, args) for func, args in retry_queue]
    retry_results = pool.map(global_tqdm, retry_tasks, error_callback, done_callback)
```

### 3. Callback Exceptions Terminate the Event Loop

If a callback raises an exception, it propagates out of the event loop, terminating processing. Always include error handling in callbacks:

```python
def safe_callback(result):
    try:
        # Callback logic
        process_result(result)
    except Exception as e:
        logger.error(f"Callback failed: {e}", exc_info=True)
```

### 4. No Access to Task Identity

Callbacks receive only the task result, not information about which task completed. Include identifying information in return values if needed:

```python
def task(task_id, data, tqdm_func, global_tqdm):
    result = process(data)
    return {"task_id": task_id, "result": result}

def done_callback(result):
    logger.info(f"Task {result['task_id']} completed")
```

**Sources:** [tqdm_multiprocess/std.py:143-147]()

---

## Summary Table

| Aspect | Detail |
|--------|--------|
| **Callback Parameters** | `on_error(result)`, `on_done(result)` |
| **Invocation Location** | Main process event loop |
| **Error Detection** | Truthiness check: `if not task_result` |
| **Execution Order** | For failed tasks: `on_error` then `on_done` |
| **Exception Handling** | Callbacks should catch exceptions; worker exceptions terminate event loop |
| **Thread Safety** | Safe to modify main process state |
| **Performance** | Keep lightweight to avoid blocking event loop |

**Sources:** [tqdm_multiprocess/std.py:76-147](), [README.md:22](), [examples/basic_example.py:48-63]()

---

# Page: Nested Progress Bars

# Nested Progress Bars

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/basic_example.py](examples/basic_example.py)

</details>



## Purpose and Scope

This document explains how to create and manage nested progress bars within worker processes using tqdm-multiprocess. Nested progress bars allow you to track progress at multiple hierarchical levels simultaneously, such as tracking an outer loop, a middle loop, and an inner loop all at once.

For information about basic progress bar usage, see [Progress Bar Management](#3.3). For performance optimization when using multiple progress bars, see [Performance Considerations](#6.1).

**Sources:** [README.md:1-99](), [examples/basic_example.py:1-69]()

## Overview

Nested progress bars in tqdm-multiprocess work by creating multiple `tqdm` instances at different scope levels within a worker process. Each progress bar tracks a specific level of iteration depth, and all progress bars are displayed simultaneously in the main process without visual corruption.

### Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Scope-based** | Each progress bar is created using a `with` statement at its corresponding loop level |
| **Independent instances** | Each nested progress bar is a separate `MultiProcessTqdm` proxy instance |
| **Synchronized updates** | All progress bars (nested and global) can be updated independently |
| **Clean display** | The main process event loop ensures all progress bars render without corruption |

**Sources:** [examples/basic_example.py:14-38]()

## Creating Nested Progress Bars

Nested progress bars are created by using multiple `with tqdm_func(...)` statements at different nesting levels. Each worker process receives the `tqdm_func` parameter, which is used to instantiate all worker-specific progress bars.

### Basic Pattern

```
with tqdm_func(total=outer_total, dynamic_ncols=True) as progress_outer:
    for i in range(outer_iterations):
        with tqdm_func(total=middle_total, dynamic_ncols=True) as progress_middle:
            for j in range(middle_iterations):
                with tqdm_func(total=inner_total, dynamic_ncols=True) as progress_inner:
                    for k in range(inner_iterations):
                        # Work happens here
                        progress_inner.update()
                        progress_middle.update()
                        progress_outer.update()
```

Each `with` statement creates a new `MultiProcessTqdm` proxy instance that sends messages to the main process via the tqdm queue.

**Sources:** [examples/basic_example.py:17-35]()

### Nesting Depth Structure

The following diagram illustrates how nested progress bars map to code structure and proxy instances:

```mermaid
graph TB
    subgraph WorkerProcess["Worker Process"]
        TaskFunc["example_multiprocessing_function<br/>(receives tqdm_func)"]
        
        subgraph OuterScope["Outer Scope"]
            OuterWith["with tqdm_func(total=1000) as progress3"]
            OuterLoop["for i in range(iterations3)"]
            OuterProxy["MultiProcessTqdm proxy<br/>progress3"]
        end
        
        subgraph MiddleScope["Middle Scope (nested)"]
            MiddleWith["with tqdm_func(total=500) as progress2"]
            MiddleLoop["for j in range(iterations2)"]
            MiddleProxy["MultiProcessTqdm proxy<br/>progress2"]
        end
        
        subgraph InnerScope["Inner Scope (nested)"]
            InnerWith["with tqdm_func(total=100) as progress1"]
            InnerLoop["for k in range(iterations1)"]
            InnerProxy["MultiProcessTqdm proxy<br/>progress1"]
            Work["sleep(0.01)<br/>actual work"]
        end
    end
    
    subgraph TqdmQueue["tqdm_queue"]
        Msg1["progress3 messages"]
        Msg2["progress2 messages"]
        Msg3["progress1 messages"]
    end
    
    subgraph MainProcess["Main Process"]
        EventLoop["Event Loop"]
        ActualTqdm1["Actual tqdm instance<br/>for progress3"]
        ActualTqdm2["Actual tqdm instance<br/>for progress2"]
        ActualTqdm3["Actual tqdm instance<br/>for progress1"]
        Console["Console Display<br/>(all 3 bars visible)"]
    end
    
    TaskFunc --> OuterWith
    OuterWith --> OuterLoop
    OuterLoop --> OuterProxy
    OuterLoop --> MiddleWith
    
    MiddleWith --> MiddleLoop
    MiddleLoop --> MiddleProxy
    MiddleLoop --> InnerWith
    
    InnerWith --> InnerLoop
    InnerLoop --> InnerProxy
    InnerLoop --> Work
    
    OuterProxy -.->|"set_description()<br/>update()"| Msg1
    MiddleProxy -.->|"set_description()<br/>update()"| Msg2
    InnerProxy -.->|"set_description()<br/>update()"| Msg3
    
    EventLoop -->|"polls"| TqdmQueue
    EventLoop -->|"updates"| ActualTqdm1
    EventLoop -->|"updates"| ActualTqdm2
    EventLoop -->|"updates"| ActualTqdm3
    
    ActualTqdm1 --> Console
    ActualTqdm2 --> Console
    ActualTqdm3 --> Console
```

**Sources:** [examples/basic_example.py:14-38](), [README.md:18-20]()

## Update Patterns

When using nested progress bars, each progress bar can be updated independently based on the iteration pattern of its corresponding loop.

### Update Strategy

The example in [examples/basic_example.py:27-35]() demonstrates a cascading update pattern where the innermost loop updates all progress bars:

| Progress Bar | Update Frequency | Reason |
|-------------|------------------|--------|
| `progress1` (inner) | Every iteration of innermost loop | Tracks individual work items |
| `progress2` (middle) | Every iteration of innermost loop | Each inner iteration contributes to middle total |
| `progress3` (outer) | Every iteration of innermost loop | Each inner iteration contributes to outer total |
| `global_tqdm` | Every iteration of innermost loop | Each work item contributes to global task count |

### Calculation of Total Values

The example demonstrates proper total calculation for nested loops:

```
# From examples/basic_example.py:11-16
iterations1 = 100
iterations2 = 5
iterations3 = 2

# Outer progress bar total
total_iterations = iterations1 * iterations2 * iterations3  # = 1000

# Middle progress bar total
total_iterations = iterations1 * iterations2  # = 500

# Inner progress bar total
total = iterations1  # = 100
```

Each nested level multiplies the iteration counts of all contained loops.

**Sources:** [examples/basic_example.py:11-35]()

### Message Flow Diagram

```mermaid
sequenceDiagram
    participant InnerLoop as "Inner Loop<br/>(iterations1=100)"
    participant Progress1 as "progress1<br/>(MultiProcessTqdm)"
    participant Progress2 as "progress2<br/>(MultiProcessTqdm)"
    participant Progress3 as "progress3<br/>(MultiProcessTqdm)"
    participant GlobalTqdm as "global_tqdm<br/>(GlobalMultiProcessTqdm)"
    participant TqdmQueue as "tqdm_queue"
    participant GlobalQueue as "global_tqdm_queue"
    participant EventLoop as "Event Loop<br/>(Main Process)"
    
    loop Every inner iteration
        InnerLoop->>Progress1: "progress1.set_description('inner')"
        Progress1->>TqdmQueue: "{'method': 'set_description', 'args': ['inner']}"
        
        InnerLoop->>Progress1: "progress1.update()"
        Progress1->>TqdmQueue: "{'method': 'update', 'args': []}"
        
        InnerLoop->>Progress2: "progress2.update()"
        Progress2->>TqdmQueue: "{'method': 'update', 'args': []}"
        
        InnerLoop->>Progress3: "progress3.update()"
        Progress3->>TqdmQueue: "{'method': 'update', 'args': []}"
        
        InnerLoop->>GlobalTqdm: "global_tqdm.update()"
        GlobalTqdm->>GlobalQueue: "{'method': 'update', 'args': []}"
        
        EventLoop->>TqdmQueue: "Poll for messages"
        EventLoop->>GlobalQueue: "Poll for messages"
        Note over EventLoop: "Updates all actual tqdm instances<br/>in main process"
    end
```

**Sources:** [examples/basic_example.py:30-35]()

## Setting Descriptions

Each nested progress bar can have its own description to clarify what level of work it represents:

```
progress3.set_description("outer")   # Outermost loop context
progress2.set_description("middle")  # Middle loop context
progress1.set_description("inner")   # Innermost loop context
```

These descriptions appear alongside each progress bar in the console display, making it easy to distinguish between different nesting levels.

**Sources:** [examples/basic_example.py:18-30]()

## Best Practices

### 1. Use Context Managers

Always use `with` statements to ensure progress bars are properly cleaned up:

```
with tqdm_func(total=total, dynamic_ncols=True) as progress:
    # Use progress here
    # Automatically closed when exiting the with block
```

**Sources:** [examples/basic_example.py:17-27]()

### 2. Set Appropriate Totals

Calculate totals correctly based on the nested loop structure. For nested loops, the total should reflect how many times the progress bar will be updated:

| Loop Level | Total Calculation |
|-----------|-------------------|
| Single loop | `total = iterations` |
| Nested 2 levels | `total = outer_iterations * inner_iterations` |
| Nested 3 levels | `total = outer * middle * inner` |

**Sources:** [examples/basic_example.py:16-21]()

### 3. Use `dynamic_ncols=True`

Include `dynamic_ncols=True` to ensure progress bars adapt to terminal width changes:

```
with tqdm_func(total=total, dynamic_ncols=True) as progress:
```

This is particularly important when multiple progress bars are displayed simultaneously.

**Sources:** [examples/basic_example.py:17]()

### 4. Limit Nesting Depth

While theoretically unlimited, practical nesting depth should be limited to 3-4 levels to maintain readable console output. The example demonstrates 3 levels of nesting plus a global progress bar.

**Sources:** [examples/basic_example.py:17-27]()

## Performance Considerations

### Update Frequency Impact

Each progress bar update sends a message through the queue system. With nested progress bars, multiple updates occur per iteration:

```
# From examples/basic_example.py:32-35
progress1.update()    # Message 1
progress2.update()    # Message 2
progress3.update()    # Message 3
global_tqdm.update()  # Message 4
```

This means 4 messages are sent per innermost iteration. With `iterations1 = 100`, `iterations2 = 5`, `iterations3 = 2`, and `task_count = 10`, this results in:

```
Total messages = 100 * 5 * 2 * 10 * 4 = 40,000 messages
```

### Mitigation Strategies

| Strategy | Implementation | Trade-off |
|----------|----------------|-----------|
| **Conditional updates** | Update only every N iterations | Less frequent visual updates |
| **Update less frequently** | Use modulo operator: `if i % 10 == 0: progress.update(10)` | Batch updates reduce message count |
| **Minimize nesting** | Flatten loop structure where possible | May not match natural algorithm structure |
| **Increase sleep time** | If using `sleep()` for simulation, increase duration | Slower total execution |

The example includes a comment noting that logging in the innermost loop causes performance degradation:

```
# logger.info("inner") # Spam slows down tqdm too much
```

**Sources:** [examples/basic_example.py:29](), [README.md:8]()

## Complete Example Analysis

The following table breaks down the nested progress bar example from [examples/basic_example.py:14-38]():

| Element | Purpose | Code Reference |
|---------|---------|----------------|
| `some_other_function(tqdm_func, global_tqdm)` | Worker function that creates nested progress bars | [examples/basic_example.py:14]() |
| `iterations1 = 100` | Innermost loop count | [examples/basic_example.py:11]() |
| `iterations2 = 5` | Middle loop count | [examples/basic_example.py:12]() |
| `iterations3 = 2` | Outer loop count | [examples/basic_example.py:13]() |
| `progress3` (outer) | Tracks total work: 1000 iterations | [examples/basic_example.py:17-18]() |
| `progress2` (middle) | Tracks middle work: 500 iterations per outer iteration | [examples/basic_example.py:22-23]() |
| `progress1` (inner) | Tracks inner work: 100 iterations per middle iteration | [examples/basic_example.py:27-28]() |
| Cascading updates | All four progress bars updated in innermost loop | [examples/basic_example.py:32-35]() |
| `sleep(0.01)` | Simulates actual work | [examples/basic_example.py:31]() |
| Logging statements | Log at outer and middle levels (not inner, for performance) | [examples/basic_example.py:20-25]() |

### Execution Flow

```mermaid
flowchart TD
    Start["some_other_function called<br/>with tqdm_func, global_tqdm"]
    
    CreateOuter["Create progress3<br/>total=1000<br/>desc='outer'"]
    
    OuterLoop{"i < iterations3<br/>(2 iterations)"}
    LogOuter["logger.info('outer')"]
    
    CreateMiddle["Create progress2<br/>total=500<br/>desc='middle'"]
    
    MiddleLoop{"j < iterations2<br/>(5 iterations)"}
    LogMiddle["logger.info('middle')"]
    
    CreateInner["Create progress1<br/>total=100<br/>desc='inner'"]
    
    InnerLoop{"k < iterations1<br/>(100 iterations)"}
    
    Work["progress1.set_description('inner')<br/>sleep(0.01)"]
    
    UpdateAll["progress1.update()<br/>progress2.update()<br/>progress3.update()<br/>global_tqdm.update()"]
    
    InnerClose["Close progress1"]
    MiddleClose["Close progress2"]
    OuterClose["Close progress3"]
    
    LogWarnings["logger.warning()<br/>logger.error()"]
    
    End["Return from function"]
    
    Start --> CreateOuter
    CreateOuter --> OuterLoop
    OuterLoop -->|"Yes"| LogOuter
    LogOuter --> CreateMiddle
    CreateMiddle --> MiddleLoop
    MiddleLoop -->|"Yes"| LogMiddle
    LogMiddle --> CreateInner
    CreateInner --> InnerLoop
    InnerLoop -->|"Yes"| Work
    Work --> UpdateAll
    UpdateAll --> InnerLoop
    InnerLoop -->|"No"| InnerClose
    InnerClose --> MiddleLoop
    MiddleLoop -->|"No"| MiddleClose
    MiddleClose --> OuterLoop
    OuterLoop -->|"No"| OuterClose
    OuterClose --> LogWarnings
    LogWarnings --> End
```

**Sources:** [examples/basic_example.py:14-38]()

## Iterator Pattern Limitation

As noted in [README.md:6](), tqdm-multiprocess currently does not support the iterator pattern:

```
# NOT SUPPORTED in tqdm-multiprocess:
for item in tqdm_func(iterable):
    # process item
```

Instead, you must use manual initialization and updates:

```
# CORRECT pattern:
with tqdm_func(total=len(iterable), dynamic_ncols=True) as progress:
    for item in iterable:
        # process item
        progress.update()
```

This limitation applies to all progress bars, including nested ones.

**Sources:** [README.md:6](), [examples/basic_example.py:26-27]()

## Integration with Global Progress Bar

Nested progress bars work seamlessly with the global progress bar. The global progress bar tracks aggregate work across all workers and all nesting levels:

```
# Main process creates global progress bar
total_iterations = iterations1 * iterations2 * iterations3 * task_count
with tqdm.tqdm(total=total_iterations, dynamic_ncols=True) as global_progress:
    global_progress.set_description("global")
    results = pool.map(global_progress, initial_tasks, error_callback, done_callback)
```

Each worker's innermost loop updates the global progress bar alongside its nested local progress bars.

**Sources:** [examples/basic_example.py:60-63](), [examples/basic_example.py:35]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/basic_example.py](examples/basic_example.py)

</details>



This document provides an overview of the runnable examples included with tqdm-multiprocess, demonstrating practical usage patterns for multiprocess progress tracking and logging. The examples show how to combine `TqdmMultiProcessPool`, worker task functions, nested progress bars, and logging integration in real-world scenarios.

For detailed API documentation of the classes and methods used in these examples, see [API Reference](#4). For conceptual explanations of the underlying architecture, see [Architecture](#5).

**Sources**: README.md, examples/basic_example.py

## Overview

The tqdm-multiprocess package includes practical examples that demonstrate the core functionality of the library. These examples are complete, runnable Python scripts that can be executed directly or adapted for your own use cases.

### Available Examples

| Example File | Location | Primary Concepts Demonstrated |
|-------------|----------|-------------------------------|
| Basic Multiprocessing | [examples/basic_example.py]() | Worker pool creation, nested progress bars, logging integration, callbacks |

The basic example serves as the canonical reference implementation, showing all major features of the library in a single cohesive script. A detailed walkthrough of this example is provided in [Basic Multiprocessing Example](#7.1).

**Sources**: examples/basic_example.py, README.md:26-98

## Code Structure Map

The following diagram maps the logical components of the example code to their actual implementation in the codebase:

```mermaid
graph TB
    subgraph ExampleFile["examples/basic_example.py"]
        MainEntry["if __name__ == '__main__'<br/>[examples/basic_example.py:66-69]()"]
        LogSetup["setup_logger_tqdm(logfile_path)<br/>[examples/basic_example.py:68]()"]
        ExampleFunc["example()<br/>[examples/basic_example.py:54-64]()"]
        
        subgraph PoolSetup["Pool Creation & Execution"]
            PoolCreate["TqdmMultiProcessPool(process_count)<br/>[examples/basic_example.py:56]()"]
            TaskList["initial_tasks list comprehension<br/>[examples/basic_example.py:59]()"]
            GlobalTqdm["tqdm.tqdm(total, dynamic_ncols)<br/>[examples/basic_example.py:61]()"]
            MapCall["pool.map(global_progress, tasks, callbacks)<br/>[examples/basic_example.py:63]()"]
        end
        
        subgraph WorkerFunctions["Worker Task Functions"]
            MainWorker["example_multiprocessing_function<br/>[examples/basic_example.py:42-46]()"]
            NestedWorker["some_other_function<br/>[examples/basic_example.py:14-38]()"]
            
            subgraph ProgressBars["Nested Progress Bars"]
                OuterBar["progress3 = tqdm_func(total)<br/>[examples/basic_example.py:17]()"]
                MiddleBar["progress2 = tqdm_func(total)<br/>[examples/basic_example.py:22]()"]
                InnerBar["progress1 = tqdm_func(total)<br/>[examples/basic_example.py:27]()"]
            end
            
            subgraph LogCalls["Logging Calls"]
                LogDebug["logger.debug()<br/>[examples/basic_example.py:43]()"]
                LogInfo["logger.info()<br/>[examples/basic_example.py:20,23,44]()"]
                LogWarn["logger.warning()<br/>[examples/basic_example.py:37]()"]
                LogError["logger.error()<br/>[examples/basic_example.py:38]()"]
            end
        end
        
        subgraph Callbacks["Callback Functions"]
            ErrorCB["error_callback(result)<br/>[examples/basic_example.py:48-49]()"]
            DoneCB["done_callback(result)<br/>[examples/basic_example.py:51-52]()"]
        end
    end
    
    subgraph ImportedComponents["tqdm_multiprocess Package"]
        TqdmPoolClass["TqdmMultiProcessPool<br/>[tqdm_multiprocess/std.py]()"]
        SetupLogger["setup_logger_tqdm<br/>[tqdm_multiprocess/logger.py]()"]
    end
    
    MainEntry -->|"calls"| LogSetup
    MainEntry -->|"calls"| ExampleFunc
    
    LogSetup -->|"uses"| SetupLogger
    
    ExampleFunc -->|"creates"| PoolCreate
    ExampleFunc -->|"builds"| TaskList
    ExampleFunc -->|"creates"| GlobalTqdm
    ExampleFunc -->|"calls"| MapCall
    
    PoolCreate -->|"instantiates"| TqdmPoolClass
    
    TaskList -->|"contains tuples of"| MainWorker
    MainWorker -->|"calls"| NestedWorker
    
    MapCall -->|"receives"| ErrorCB
    MapCall -->|"receives"| DoneCB
    
    NestedWorker -->|"creates"| OuterBar
    NestedWorker -->|"creates"| MiddleBar
    NestedWorker -->|"creates"| InnerBar
    
    NestedWorker -->|"emits"| LogInfo
    NestedWorker -->|"emits"| LogWarn
    NestedWorker -->|"emits"| LogError
    MainWorker -->|"emits"| LogDebug
    MainWorker -->|"emits"| LogInfo
```

**Sources**: examples/basic_example.py

## Example Execution Flow

The following sequence diagram shows the runtime execution flow of the basic example, mapping each step to specific code locations:

```mermaid
sequenceDiagram
    participant Main as "Main Thread<br/>[basic_example.py:66-69]()"
    participant Example as "example()<br/>[basic_example.py:54-64]()"
    participant Pool as "TqdmMultiProcessPool<br/>[std.py]()"
    participant Worker as "Worker Process<br/>[basic_example.py:42-46]()"
    participant Nested as "some_other_function<br/>[basic_example.py:14-38]()"
    participant Logger as "Logger<br/>[logger.py]()"
    
    Main->>Logger: "setup_logger_tqdm(logfile_path)"
    Note over Logger: "Configure root logger<br/>with tqdm-safe handlers"
    
    Main->>Example: "example()"
    
    Example->>Pool: "TqdmMultiProcessPool(4)"
    Note over Pool: "Create 4 worker processes<br/>Initialize queues"
    
    Example->>Example: "Build initial_tasks list<br/>10 tasks with different inputs"
    
    Example->>Example: "tqdm.tqdm(total=10000)"
    Note over Example: "Create global progress bar"
    
    Example->>Pool: "pool.map(global_progress, tasks,<br/>error_callback, done_callback)"
    
    loop "For each task in initial_tasks"
        Pool->>Worker: "async_apply(task_wrapper, ...)"
        
        Worker->>Worker: "logger.debug('Debug test message')"
        Worker->>Worker: "logger.info('Info test message')"
        
        Worker->>Nested: "some_other_function(tqdm_func, global_tqdm)"
        
        Nested->>Nested: "progress3 = tqdm_func(total=1000)"
        Note over Nested: "Outer progress bar"
        
        loop "iterations3 = 2"
            Nested->>Nested: "logger.info('outer')"
            Nested->>Nested: "progress2 = tqdm_func(total=500)"
            Note over Nested: "Middle progress bar"
            
            loop "iterations2 = 5"
                Nested->>Nested: "logger.info('middle')"
                Nested->>Nested: "progress1 = tqdm_func(total=100)"
                Note over Nested: "Inner progress bar"
                
                loop "iterations1 = 100"
                    Nested->>Nested: "sleep(0.01)"
                    Nested->>Nested: "progress1.update()<br/>progress2.update()<br/>progress3.update()<br/>global_tqdm.update()"
                    Note over Nested: "All updates sent to queues"
                end
            end
        end
        
        Nested->>Nested: "logger.warning('Warning test')"
        Nested->>Nested: "logger.error('Error test')"
        
        Worker->>Pool: "return True"
        
        Pool->>Example: "done_callback(True)"
    end
    
    Pool->>Example: "return [True, True, ..., True]"
    Example->>Main: "print(results)"
```

**Sources**: examples/basic_example.py

## Key Patterns Demonstrated

The examples demonstrate the following essential patterns for using tqdm-multiprocess:

### Worker Function Signature

Worker functions must accept `tqdm_func` and `global_tqdm` as their final two parameters:

| Parameter | Type | Purpose | Example Usage |
|-----------|------|---------|---------------|
| `tqdm_func` | callable | Factory for creating worker-specific progress bars | `progress = tqdm_func(total=100)` |
| `global_tqdm` | proxy | Reference to shared global progress bar | `global_tqdm.update()` |
| User parameters | any | Task-specific input data | `some_input` in [examples/basic_example.py:42]() |

**Example signature**: [examples/basic_example.py:42]() defines `example_multiprocessing_function(some_input, tqdm_func, global_tqdm)`.

**Sources**: examples/basic_example.py:42, examples/basic_example.py:14

### Nested Progress Bar Creation

Progress bars are created using the injected `tqdm_func` parameter, which ensures proper queue-based communication:

```mermaid
graph LR
    Worker["Worker Process"]
    TqdmFunc["tqdm_func parameter"]
    Progress1["progress1 = tqdm_func(total=100)"]
    Progress2["progress2 = tqdm_func(total=500)"]
    Progress3["progress3 = tqdm_func(total=1000)"]
    Queue["tqdm_queue"]
    MainProcess["Main Process Display"]
    
    Worker -->|"receives"| TqdmFunc
    TqdmFunc -->|"creates"| Progress1
    TqdmFunc -->|"creates"| Progress2
    TqdmFunc -->|"creates"| Progress3
    
    Progress1 -.->|"update() messages"| Queue
    Progress2 -.->|"update() messages"| Queue
    Progress3 -.->|"update() messages"| Queue
    
    Queue -.->|"polled by event loop"| MainProcess
```

**Implementation**: [examples/basic_example.py:17](), [examples/basic_example.py:22](), [examples/basic_example.py:27]()

**Sources**: examples/basic_example.py:14-38

### Task List Construction

Tasks are specified as tuples of `(function, args_tuple)`:

| Component | Example Value | Code Location |
|-----------|---------------|---------------|
| Task function | `example_multiprocessing_function` | [examples/basic_example.py:59]() |
| Arguments tuple | `(i,)` where `i` is task index | [examples/basic_example.py:59]() |
| Task list | List comprehension creating 10 tasks | [examples/basic_example.py:59]() |

The `tqdm_func` and `global_tqdm` parameters are automatically injected by `task_wrapper` and should not be included in the arguments tuple.

**Sources**: examples/basic_example.py:59

### Logging Configuration

The example demonstrates proper logging setup using `setup_logger_tqdm`:

1. **Initialization**: [examples/basic_example.py:68]() calls `setup_logger_tqdm(logfile_path)` before creating the pool
2. **Logger acquisition**: [examples/basic_example.py:7]() obtains module-level logger with `logging.getLogger(__name__)`
3. **Worker usage**: [examples/basic_example.py:43-44,37-38]() shows logging at various levels (debug, info, warning, error)

All log messages from worker processes are automatically redirected to the main process and written using `tqdm.write()` to prevent progress bar corruption.

**Sources**: examples/basic_example.py:6-7,43-44,68

### Callback Functions

The example defines two callback functions for task completion handling:

| Callback | Parameter | Trigger Condition | Example Location |
|----------|-----------|-------------------|------------------|
| `done_callback` | `result` | Task returns truthy value | [examples/basic_example.py:51-52]() |
| `error_callback` | `result` | Task returns falsy value | [examples/basic_example.py:48-49]() |

Both callbacks are passed to `pool.map()` at [examples/basic_example.py:63]().

**Sources**: examples/basic_example.py:48-52,63

## Running the Examples

To execute the basic example:

1. Ensure tqdm-multiprocess is installed
2. Navigate to the examples directory
3. Run: `python basic_example.py`

The example will:
- Create a log file named `tqdm_multiprocessing_example.log` in the current directory
- Display multiple nested progress bars for each of 10 tasks across 4 worker processes
- Show a global progress bar tracking aggregate progress
- Print "Done. Result: True" messages as tasks complete
- Print the final results list: `[True, True, True, True, True, True, True, True, True, True]`

**Sources**: examples/basic_example.py:66-69

---

# Page: Basic Multiprocessing Example

# Basic Multiprocessing Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/basic_example.py](examples/basic_example.py)

</details>



## Purpose and Scope

This page provides a detailed walkthrough of [examples/basic_example.py:1-69](), the comprehensive example demonstrating all major features of `tqdm-multiprocess`. The example shows how to use `TqdmMultiProcessPool` with nested progress bars, logging integration, and callback functions.

For a simpler introduction to using `tqdm-multiprocess`, see [Quick Start Example](#2.2). For detailed API documentation, see [TqdmMultiProcessPool Class](#4.1) and [Logging Functions](#4.2). For conceptual background on how task functions must be structured, see [Worker Task Functions](#3.2).

**Sources**: examples/basic_example.py, README.md:26-98

---

## Example Overview

The basic example demonstrates:
- Creating a `TqdmMultiProcessPool` with 4 worker processes
- Executing 10 tasks across the worker pool
- Three levels of nested progress bars per worker
- A single global progress bar tracking aggregate progress
- Logging messages from worker processes to the main process
- Error and done callback functions
- Returning results from completed tasks

The example simulates computational work using nested loops with `sleep()` calls, creating multiple progress bars at different nesting levels while logging at various severity levels.

**Sources**: examples/basic_example.py:54-69

---

## Code Structure

### Imports and Logger Setup

```python
from time import sleep
import multiprocessing
import tqdm

import logging
from tqdm_multiprocess.logger import setup_logger_tqdm
logger = logging.getLogger(__name__)

from tqdm_multiprocess import TqdmMultiProcessPool
```

The example imports standard library modules (`time`, `multiprocessing`, `logging`), the `tqdm` library for the global progress bar, and two components from `tqdm-multiprocess`:
- `setup_logger_tqdm`: Configures logging to use `tqdm.write()` for console output
- `TqdmMultiProcessPool`: The main pool class for multiprocess execution with progress bars

The `logger` object is retrieved using `logging.getLogger(__name__)` following standard Python logging practices.

**Sources**: examples/basic_example.py:1-9

---

### Constants and Helper Function

```python
iterations1 = 100
iterations2 = 5
iterations3 = 2
```

These module-level constants define the iteration counts for three nested loops, resulting in 100 × 5 × 2 = 1,000 total iterations per task.

The `some_other_function()` [examples/basic_example.py:14-38]() demonstrates nested progress bar usage:

| Progress Bar | Description | Total | Updated By |
|--------------|-------------|-------|------------|
| `progress3` | Outermost | 1,000 | Outer loop (2 iterations) |
| `progress2` | Middle | 500 | Middle loop (5 iterations) |
| `progress1` | Innermost | 100 | Inner loop (100 iterations) |

Each iteration of the innermost loop updates all three nested progress bars plus the global progress bar. The function also demonstrates logging at different levels (`logger.info()`, `logger.warning()`, `logger.error()`).

**Sources**: examples/basic_example.py:11-38

---

### Task Function Signature

```python
def example_multiprocessing_function(some_input, tqdm_func, global_tqdm):
```

The task function [examples/basic_example.py:42-46]() demonstrates the required signature for worker functions:
1. **User parameters** (`some_input`): Task-specific arguments
2. **`tqdm_func`**: Proxy function for creating worker-specific progress bars
3. **`global_tqdm`**: Proxy object for updating the global progress bar

This function serves as the entry point for each worker task, logging a message and delegating to `some_other_function()`. It returns `True` to indicate successful completion.

**Sources**: examples/basic_example.py:42-46, README.md:20-21

---

### Callback Functions

```python
def error_callback(result):
    print("Error!")

def done_callback(result):
    print("Done. Result: ", result)
```

The example defines two callback functions [examples/basic_example.py:48-52]():
- `error_callback`: Invoked when a task returns a falsy value (task failure)
- `done_callback`: Invoked when a task successfully completes

These callbacks execute in the main process, allowing centralized error handling and result processing.

**Sources**: examples/basic_example.py:48-52, README.md:22

---

### Main Execution Function

The `example()` function [examples/basic_example.py:54-64]() orchestrates the multiprocess execution:

```mermaid
flowchart TB
    Start[["example() function starts"]]
    CreatePool["Create TqdmMultiProcessPool(4)"]
    BuildTasks["Build task list:<br/>10 × (function, args) tuples"]
    CreateGlobal["Create global tqdm<br/>total = 10,000"]
    CallMap["pool.map(global_progress,<br/>initial_tasks,<br/>error_callback,<br/>done_callback)"]
    PrintResults["Print results list"]
    End[["Function ends"]]
    
    Start --> CreatePool
    CreatePool --> BuildTasks
    BuildTasks --> CreateGlobal
    CreateGlobal --> CallMap
    CallMap --> PrintResults
    PrintResults --> End
```

**Key Steps**:

1. **Pool Creation** [examples/basic_example.py:55-56](): Creates a pool with 4 worker processes
2. **Task List Construction** [examples/basic_example.py:58-59](): Builds a list of 10 tuples, each containing `(example_multiprocessing_function, (i,))` where `i` ranges from 0-9
3. **Global Progress Bar** [examples/basic_example.py:60-62](): Creates a `tqdm.tqdm` instance with total = 10,000 (10 tasks × 1,000 iterations each)
4. **Map Invocation** [examples/basic_example.py:63](): Calls `pool.map()` passing the global progress bar, task list, and callbacks
5. **Result Display** [examples/basic_example.py:64](): Prints the returned list of results

**Sources**: examples/basic_example.py:54-64

---

### Entry Point

```python
if __name__ == '__main__':
    logfile_path = "tqdm_multiprocessing_example.log"
    setup_logger_tqdm(logfile_path)
    example()
```

The entry point [examples/basic_example.py:66-69]():
1. Defines the log file path as `"tqdm_multiprocessing_example.log"`
2. Calls `setup_logger_tqdm()` to configure logging with `tqdm.write()` for console output and file logging
3. Executes the `example()` function

This setup ensures logging is configured before any multiprocessing begins, which is critical for proper log redirection.

**Sources**: examples/basic_example.py:66-69, README.md:96-97

---

## Execution Flow

The following diagram shows the complete execution flow from program start to completion:

```mermaid
sequenceDiagram
    participant Main as Main Process
    participant Pool as TqdmMultiProcessPool
    participant W1 as Worker 1
    participant W2 as Worker 2
    participant W3 as Worker 3
    participant W4 as Worker 4
    participant Queues as Queue System
    participant Display as Console Display
    
    Main->>Main: setup_logger_tqdm("tqdm_multiprocessing_example.log")
    Main->>Pool: TqdmMultiProcessPool(4)
    Pool->>W1: Spawn worker process
    Pool->>W2: Spawn worker process
    Pool->>W3: Spawn worker process
    Pool->>W4: Spawn worker process
    
    Main->>Main: Build 10 task tuples
    Main->>Main: Create global tqdm (total=10000)
    Main->>Pool: pool.map(global_progress, tasks, error_cb, done_cb)
    
    activate Pool
    Note over Pool: Start event loop
    
    Pool->>W1: async_apply(task_wrapper, (func, (0,)))
    Pool->>W2: async_apply(task_wrapper, (func, (1,)))
    Pool->>W3: async_apply(task_wrapper, (func, (2,)))
    Pool->>W4: async_apply(task_wrapper, (func, (3,)))
    
    activate W1
    W1->>W1: Create tqdm_func proxy
    W1->>W1: example_multiprocessing_function(0, tqdm_func, global_tqdm)
    W1->>W1: logger.debug(...), logger.info(...)
    W1->>Queues: Send log records
    W1->>W1: some_other_function(tqdm_func, global_tqdm)
    
    loop 2 outer iterations
        W1->>Queues: Send "outer" log message
        W1->>W1: Create progress3 (total=1000)
        
        loop 5 middle iterations
            W1->>Queues: Send "middle" log message
            W1->>W1: Create progress2 (total=500)
            
            loop 100 inner iterations
                W1->>W1: Create progress1 (total=100)
                W1->>W1: sleep(0.01)
                W1->>Queues: progress1.update()
                W1->>Queues: progress2.update()
                W1->>Queues: progress3.update()
                W1->>Queues: global_tqdm.update()
            end
        end
    end
    
    W1->>Queues: Send warning log
    W1->>Queues: Send error log
    W1->>W1: Return True
    deactivate W1
    
    Note over W2,W4: Similar execution in parallel
    
    loop Event loop polling
        Pool->>Queues: Poll tqdm_queue
        Pool->>Queues: Poll global_tqdm_queue
        Pool->>Queues: Poll logging_queue
        Queues-->>Pool: Messages
        Pool->>Display: Update worker progress bars
        Pool->>Display: Update global progress bar
        Pool->>Display: Write log messages
    end
    
    W1-->>Pool: Task result (True)
    Pool->>Main: done_callback(True)
    Main->>Display: print("Done. Result: True")
    
    Note over W2,W4: Workers complete, callbacks invoked
    
    deactivate Pool
    
    Pool-->>Main: Return [True, True, ..., True]
    Main->>Display: print([True, True, ..., True])
```

**Sources**: examples/basic_example.py:1-69, README.md:18-24

---

## Key Concepts Demonstrated

### 1. Progress Bar Proxy Usage

The example shows proper usage of the `tqdm_func` parameter:

```python
with tqdm_func(total=total_iterations, dynamic_ncols=True) as progress3:
    progress3.set_description("outer")
    # ... work ...
    progress3.update()
```

The `tqdm_func` is used exactly like `tqdm.tqdm()`, but creates a proxy that sends updates to the main process via queues. The context manager pattern (`with` statement) ensures proper cleanup.

**Sources**: examples/basic_example.py:17-18, examples/basic_example.py:45-46

---

### 2. Nested Progress Bars

The example creates three levels of nested progress bars [examples/basic_example.py:17-35]():

```mermaid
graph TB
    Task["Task: example_multiprocessing_function"]
    Outer["progress3: 'outer'<br/>total=1000, 2 iterations"]
    Middle["progress2: 'middle'<br/>total=500, 5 iterations each"]
    Inner["progress1: 'inner'<br/>total=100, 100 iterations each"]
    
    Task --> Outer
    Outer --> Middle
    Middle --> Inner
    
    Inner -.->|"update()"| Inner
    Inner -.->|"update()"| Middle
    Inner -.->|"update()"| Outer
    Inner -.->|"update()"| Global["global_tqdm<br/>total=10000"]
```

Each innermost iteration updates all four progress bars, creating synchronized visual feedback across all nesting levels.

**Sources**: examples/basic_example.py:17-35, examples/basic_example.py:60-64

---

### 3. Multi-Level Logging

The example demonstrates logging at different severity levels:

| Log Level | Line | Message Pattern | Console Output |
|-----------|------|-----------------|----------------|
| DEBUG | 43 | "Debug test message..." | No (below INFO) |
| INFO | 44, 48, 53 | "Info test message..." | Yes |
| WARNING | 37 | "Warning test message..." | Yes |
| ERROR | 38 | "Error test message..." | Yes |

All log messages from worker processes are queued and output via `tqdm.write()` in the main process, preventing corruption of progress bar displays.

**Sources**: examples/basic_example.py:29-30, examples/basic_example.py:37-38, examples/basic_example.py:43-44

---

### 4. Task List Structure

The task list construction pattern [examples/basic_example.py:58-59]():

```python
initial_tasks = [(example_multiprocessing_function, (i,)) for i in range(task_count)]
```

Each element is a tuple containing:
1. **Function reference**: The callable to execute (`example_multiprocessing_function`)
2. **Arguments tuple**: The positional arguments for that specific task (`(i,)`)

The `TqdmMultiProcessPool.map()` method automatically appends `tqdm_func` and `global_tqdm` to the arguments tuple when invoking tasks.

**Sources**: examples/basic_example.py:58-59, README.md:20-22

---

### 5. Callback Execution Model

| Condition | Callback | Trigger | Execution Context |
|-----------|----------|---------|-------------------|
| Task returns falsy value | `error_callback` | `if not task_result` | Main process |
| Task returns truthy value | `done_callback` | Successful completion | Main process |

Both callbacks receive the task's return value as their argument and execute synchronously in the main process during the event loop.

**Sources**: examples/basic_example.py:48-52, README.md:22

---

## Running the Example

### Execution Command

```bash
python examples/basic_example.py
```

### Expected Output Structure

1. **Console Display**: 
   - Global progress bar labeled "global" (total: 10,000)
   - Four worker progress bars cycling through "outer", "middle", "inner" descriptions
   - Log messages interspersed using `tqdm.write()`
   - "Done. Result: True" printed 10 times (once per task)
   - Final results list: `[True, True, True, True, True, True, True, True, True, True]`

2. **Log File** (`tqdm_multiprocessing_example.log`):
   - Timestamped log records from all workers
   - INFO, WARNING, and ERROR level messages
   - Process identification in each message

### Performance Characteristics

- **Total iterations**: 10,000 (10 tasks × 1,000 iterations each)
- **Sleep time per iteration**: 0.01 seconds
- **Theoretical minimum runtime**: ~100 seconds sequential, ~25 seconds with 4 workers
- **Actual runtime**: Slightly longer due to queue overhead and synchronization

**Sources**: examples/basic_example.py:11-13, examples/basic_example.py:58-64, README.md:8

---

## Code-to-Concept Mapping

The following table maps code entities in the example to their conceptual roles:

| Code Entity | File Location | Conceptual Role |
|-------------|---------------|-----------------|
| `TqdmMultiProcessPool` | examples/basic_example.py:56 | Pool manager, process spawner, event loop orchestrator |
| `setup_logger_tqdm()` | examples/basic_example.py:68 | Logging configuration for tqdm integration |
| `tqdm_func` parameter | examples/basic_example.py:42 | Worker-side proxy factory for progress bars |
| `global_tqdm` parameter | examples/basic_example.py:42 | Aggregate progress proxy object |
| `example_multiprocessing_function` | examples/basic_example.py:42-46 | Task entry point (worker function) |
| `some_other_function` | examples/basic_example.py:14-38 | Demonstrates nested progress patterns |
| `initial_tasks` list | examples/basic_example.py:59 | Task queue: list of (function, args) tuples |
| `error_callback` | examples/basic_example.py:48-49 | Failure handler (main process) |
| `done_callback` | examples/basic_example.py:51-52 | Success handler (main process) |
| `pool.map()` | examples/basic_example.py:63 | Execution orchestrator, blocks until completion |

**Sources**: examples/basic_example.py:1-69

---

# Page: Package Development

# Package Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [package.bat](package.bat)
- [requirements-dev.txt](requirements-dev.txt)
- [setup.py](setup.py)

</details>



This section documents the package development infrastructure for tqdm-multiprocess, including the build system, distribution workflow, and configuration files used to package and publish the library to PyPI. It is intended for contributors and maintainers who need to understand how the package is structured, built, and distributed.

For information about the runtime package structure and module organization, see [Package Structure](#8.1). For details on dependencies required by the package at runtime and during development, see [Dependencies](#8.2). For step-by-step instructions on building and publishing the package, see [Building and Distribution](#8.3).

---

## Package Metadata and Configuration

The tqdm-multiprocess package is defined using Python's `setuptools` library. The package metadata, dependencies, and build configuration are specified in [setup.py:1-47]().

### Package Identification

The package is identified by the following core metadata:

| Metadata Field | Value | Line Reference |
|---------------|-------|----------------|
| Package Name | `tqdm-multiprocess` | [setup.py:27]() |
| Current Version | `0.0.11` | [setup.py:28]() |
| Author | `researcher2` | [setup.py:29]() |
| Repository URL | `https://github.com/EleutherAI/tqdm-multiprocess` | [setup.py:34]() |
| Python Version | `>=3.6` | [setup.py:41]() |
| License | MIT License | [setup.py:37]() |

### Package Description

The package description is sourced from two locations:
- **Short description**: Defined inline at [setup.py:31]() as `"Easy multiprocessing with tqdm and logging redirected to main process."`
- **Long description**: Read from `README.md` at [setup.py:7-8]() and configured as Markdown content type at [setup.py:33]()

**Sources:** [setup.py:1-47]()

---

## Build System Architecture

The build system consists of several interconnected files that work together to package, build, and distribute the library.

```mermaid
graph TB
    subgraph "Source Files"
        README["README.md<br/>(Long Description)"]
        ReqDev["requirements-dev.txt<br/>(Dev Dependencies)"]
        PackageCode["tqdm_multiprocess/*.py<br/>(Package Modules)"]
        ExampleFiles["examples/*.py<br/>(Example Scripts)"]
    end
    
    subgraph "Build Configuration"
        Setup["setup.py<br/>(Package Definition)"]
        GitIgnore[".gitignore<br/>(VCS Exclusions)"]
    end
    
    subgraph "Build Process"
        SetupTools["setuptools.setup()"]
        SDist["Source Distribution<br/>(sdist)"]
        BDist["Binary Wheel<br/>(bdist_wheel)"]
    end
    
    subgraph "Build Automation"
        PackageBat["package.bat<br/>(Build Script)"]
        Twine["twine upload<br/>(PyPI Publisher)"]
    end
    
    subgraph "Build Artifacts"
        DistDir["dist/<br/>(Distribution Files)"]
        BuildDir["build/<br/>(Build Cache)"]
        EggInfo["*.egg-info/<br/>(Package Metadata)"]
    end
    
    subgraph "Distribution Target"
        PyPI["PyPI Repository"]
    end
    
    README -->|read by| Setup
    ReqDev -->|parsed by| Setup
    PackageCode -->|included via packages| Setup
    ExampleFiles -->|included via package_data| Setup
    
    Setup -->|invokes| SetupTools
    SetupTools -->|generates| SDist
    SetupTools -->|generates| BDist
    
    SDist -->|written to| DistDir
    BDist -->|written to| DistDir
    SetupTools -->|creates| BuildDir
    SetupTools -->|creates| EggInfo
    
    PackageBat -->|executes| Setup
    PackageBat -->|cleans| DistDir
    PackageBat -->|uploads via| Twine
    
    Twine -->|reads from| DistDir
    Twine -->|publishes to| PyPI
    
    GitIgnore -->|excludes| BuildDir
    GitIgnore -->|excludes| DistDir
    GitIgnore -->|excludes| EggInfo
```

**Diagram: Build System Component Relationships**

This diagram shows how source files, build configuration, and build tools interact to produce distribution artifacts. The `setup.py` file serves as the central configuration point, reading metadata from `README.md` and dependency specifications from `requirements-dev.txt`. The `package.bat` script automates the entire build and upload process.

**Sources:** [setup.py:1-47](), [package.bat:1-3](), [requirements-dev.txt:1](), [.gitignore:1-10]()

---

## Package Definition

The `setup.py` file uses the `setuptools.setup()` function to define the package. Key configuration aspects include:

### Runtime Dependencies

Runtime dependencies are specified at [setup.py:24]():

```python
install_requires = ["tqdm", "colorama"]
```

These dependencies are installed automatically when users install tqdm-multiprocess via pip.

### Development Dependencies

Development dependencies are loaded from `requirements-dev.txt` at [setup.py:12-15]():

```python
extras_require = {}
requirements_dev = os.path.join(src_dir, 'requirements-dev.txt')
with io_open(requirements_dev, mode='r') as fd:
    extras_require['dev'] = [i.strip().split('#', 1)[0].strip()
                             for i in fd.read().strip().split('\n')]
```

Currently, the only development dependency is `twine` ([requirements-dev.txt:1]()), which is used for uploading the package to PyPI.

### Package Discovery

The package modules are specified at [setup.py:44]():

```python
packages=['tqdm_multiprocess'] + ['tqdm.' + i for i in setuptools.find_packages('tqdm')]
```

This configuration includes the `tqdm_multiprocess` package and any sub-packages found in the `tqdm` directory (though none currently exist).

### Package Data

Additional files included in the distribution are specified at [setup.py:45]():

```python
package_data={'tqdm_multiprocess': ['LICENCE', 'examples/*.py','requirements-dev.txt']}
```

This includes the license file, example scripts, and the development requirements file.

**Sources:** [setup.py:12-15](), [setup.py:24](), [setup.py:44-45](), [requirements-dev.txt:1]()

---

## Build and Distribution Workflow

The build and distribution process is automated by the `package.bat` script, which performs three sequential operations:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant PackageBat as package.bat
    participant Setup as setup.py
    participant SetupTools as setuptools
    participant DistDir as dist/ directory
    participant Twine as twine
    participant PyPI as PyPI Repository
    
    Dev->>PackageBat: Execute package.bat
    
    PackageBat->>DistDir: del dist\* /Q<br/>(Clean old builds)
    DistDir-->>PackageBat: Directory cleared
    
    PackageBat->>Setup: python setup.py sdist bdist_wheel
    Setup->>SetupTools: setuptools.setup(...)
    
    SetupTools->>SetupTools: Read README.md
    SetupTools->>SetupTools: Parse requirements-dev.txt
    SetupTools->>SetupTools: Find package modules
    
    SetupTools->>DistDir: Generate .tar.gz (source dist)
    SetupTools->>DistDir: Generate .whl (binary wheel)
    SetupTools-->>PackageBat: Build complete
    
    PackageBat->>Twine: python -m twine upload --repository pypi dist/*
    Twine->>DistDir: Read distribution files
    Twine->>PyPI: Upload .tar.gz and .whl
    PyPI-->>Twine: Upload successful
    Twine-->>PackageBat: Publication complete
    PackageBat-->>Dev: Package published
```

**Diagram: Package Build and Publication Sequence**

### Step 1: Clean Previous Builds

[package.bat:1]() removes all files from the `dist/` directory:

```bat
del dist\* /Q
```

This ensures that old distribution files don't accidentally get uploaded.

### Step 2: Build Source and Binary Distributions

[package.bat:2]() invokes `setup.py` to create both source and binary distributions:

```bat
python setup.py sdist bdist_wheel
```

This creates:
- **Source distribution** (`.tar.gz`): Contains raw source code
- **Binary wheel** (`.whl`): Pre-built distribution for faster installation

### Step 3: Upload to PyPI

[package.bat:3]() uses `twine` to upload the distributions to the Python Package Index:

```bat
python -m twine upload --repository pypi dist/*
```

The `twine` tool handles authentication and secure upload to PyPI. Authentication credentials are typically stored in a `.pypirc` file (which is excluded from version control via [.gitignore:9]()).

**Sources:** [package.bat:1-3](), [setup.py:1-47]()

---

## Version Control Configuration

The `.gitignore` file excludes build artifacts and temporary files from version control:

| Pattern | Purpose | Line Reference |
|---------|---------|----------------|
| `*.log` | Log files from test runs | [.gitignore:1]() |
| `.vs*` | Visual Studio configuration files | [.gitignore:2]() |
| `*.pyproj` | Python project files | [.gitignore:3]() |
| `*.sln` | Solution files | [.gitignore:4]() |
| `__pycache__*` | Python bytecode cache | [.gitignore:5]() |
| `*.egg-info*` | Package metadata cache | [.gitignore:6]() |
| `build*` | Build directory | [.gitignore:7]() |
| `dist*` | Distribution directory | [.gitignore:8]() |
| `.pypirc` | PyPI credentials | [.gitignore:9]() |

These exclusions ensure that only source code and documentation are tracked in version control, while build artifacts and credentials remain local.

**Sources:** [.gitignore:1-10]()

---

## Package Classifiers

The package includes PyPI classifiers at [setup.py:35-39]() that help users discover it:

```python
classifiers=[
    "Programming Language :: Python :: 3",
    "License :: OSI Approved :: MIT License",
    "Operating System :: OS Independent",
]
```

These classifiers indicate:
- **Python 3 compatibility**: The package is designed for Python 3.x
- **MIT License**: Open source under the permissive MIT license
- **OS Independence**: Works on any operating system that supports Python

**Sources:** [setup.py:35-39]()

---

## Build File Relationships

The following diagram maps the physical files in the repository to their roles in the build process:

```mermaid
graph LR
    subgraph "Repository Root"
        setup_py["setup.py"]
        package_bat["package.bat"]
        readme["README.md"]
        req_dev["requirements-dev.txt"]
        gitignore[".gitignore"]
    end
    
    subgraph "Roles"
        PackageDef["Package Definition<br/>(setuptools configuration)"]
        BuildScript["Build Automation<br/>(distribution workflow)"]
        Description["Long Description<br/>(PyPI page content)"]
        DevDeps["Development Dependencies<br/>(extras_require dev)"]
        VCSConfig["VCS Configuration<br/>(excluded patterns)"]
    end
    
    setup_py -->|"implements"| PackageDef
    package_bat -->|"implements"| BuildScript
    readme -->|"provides"| Description
    req_dev -->|"defines"| DevDeps
    gitignore -->|"implements"| VCSConfig
    
    PackageDef -->|"reads"| Description
    PackageDef -->|"reads"| DevDeps
    BuildScript -->|"executes"| PackageDef
```

**Diagram: Build File Role Mapping**

This diagram shows how each file in the repository serves a specific role in the package development workflow. The `setup.py` file is the central configuration point that reads from `README.md` and `requirements-dev.txt`, while `package.bat` orchestrates the entire build and publication process.

**Sources:** [setup.py:1-47](), [package.bat:1-3](), [README.md](), [requirements-dev.txt:1](), [.gitignore:1-10]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/__init__.py](examples/__init__.py)
- [setup.py](setup.py)
- [tqdm_multiprocess/__init__.py](tqdm_multiprocess/__init__.py)

</details>



## Purpose and Scope

This document describes the organization of the `tqdm-multiprocess` package, including its directory structure, module layout, public API surface, and build configuration. This information is primarily intended for contributors who need to understand how the package is organized and how its components fit together.

For information about the runtime architecture and how components interact during execution, see [System Architecture Overview](#5.1). For build and distribution processes, see [Building and Distribution](#8.3).

**Sources:** setup.py, tqdm_multiprocess/__init__.py

---

## Directory Structure

The package follows a standard Python package layout with clear separation between core implementation, examples, and build configuration.

### File System Layout

```mermaid
graph TB
    Root["tqdm-multiprocess/ (repository root)"]
    
    Root --> Package["tqdm_multiprocess/ (main package)"]
    Root --> Examples["examples/ (usage examples)"]
    Root --> Setup["setup.py"]
    Root --> README["README.md"]
    Root --> LICENSE["LICENSE"]
    Root --> ReqDev["requirements-dev.txt"]
    Root --> PackageBat["package.bat"]
    Root --> GitIgnore[".gitignore"]
    
    Package --> Init["__init__.py (public API exports)"]
    Package --> Std["std.py (core implementation)"]
    Package --> Logger["logger.py (logging utilities)"]
    
    Examples --> ExInit["__init__.py (package marker)"]
    Examples --> BasicEx["basic_example.py (usage demo)"]
    
    style Package fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Examples fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Setup fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Sources:** setup.py:44-46

---

## Package Modules

The `tqdm_multiprocess` package consists of three Python modules that implement the core functionality.

### Module Responsibilities

| Module | File Path | Primary Responsibility | Key Exports |
|--------|-----------|------------------------|-------------|
| **Public API** | `tqdm_multiprocess/__init__.py` | Exports user-facing classes | `TqdmMultiProcessPool` |
| **Core Implementation** | `tqdm_multiprocess/std.py` | Multiprocessing pool and proxy classes | `TqdmMultiProcessPool`, `MultiProcessTqdm`, `GlobalMultiProcessTqdm`, `task_wrapper` |
| **Logging Utilities** | `tqdm_multiprocess/logger.py` | Tqdm-compatible logging infrastructure | `setup_logger_tqdm`, `ChildProcessHandler`, `ColoredFormatter` |

**Sources:** tqdm_multiprocess/__init__.py:1, setup.py:44

### Module Import Graph

```mermaid
graph LR
    User["User Code"]
    
    Init["tqdm_multiprocess/__init__.py"]
    Std["tqdm_multiprocess/std.py"]
    Logger["tqdm_multiprocess/logger.py"]
    
    ExtTqdm["tqdm (external)"]
    ExtColorama["colorama (external)"]
    ExtMP["multiprocessing (stdlib)"]
    ExtLogging["logging (stdlib)"]
    
    User -->|"from tqdm_multiprocess import TqdmMultiProcessPool"| Init
    Init -->|"from .std import TqdmMultiProcessPool"| Std
    
    Std -->|"import tqdm"| ExtTqdm
    Std -->|"import multiprocessing"| ExtMP
    Std -->|"from .logger import setup_logger_tqdm"| Logger
    
    Logger -->|"import tqdm"| ExtTqdm
    Logger -->|"import colorama"| ExtColorama
    Logger -->|"import logging"| ExtLogging
    
    style Init fill:#f9f9f9,stroke:#333,stroke-width:3px
    style Std fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Logger fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** tqdm_multiprocess/__init__.py:1, setup.py:24

---

## Public API Surface

The package exports a minimal, focused public API through its top-level `__init__.py` module.

### API Export Mechanism

The [tqdm_multiprocess/__init__.py:1]() file contains a single import statement:

```python
from .std import TqdmMultiProcessPool
```

This makes `TqdmMultiProcessPool` directly accessible to users via:

```python
from tqdm_multiprocess import TqdmMultiProcessPool
```

### Complete Public API

While only `TqdmMultiProcessPool` is explicitly exported in `__init__.py`, users can also access other components from their respective modules:

| Component | Import Path | Module | Purpose |
|-----------|-------------|--------|---------|
| `TqdmMultiProcessPool` | `tqdm_multiprocess` | std.py | Main pool class for multiprocessing with tqdm |
| `setup_logger_tqdm` | `tqdm_multiprocess.logger` | logger.py | Configure logging compatible with tqdm |
| `MultiProcessTqdm` | `tqdm_multiprocess.std` | std.py | Proxy class for worker-specific progress bars |
| `GlobalMultiProcessTqdm` | `tqdm_multiprocess.std` | std.py | Proxy class for global progress bar |
| `task_wrapper` | `tqdm_multiprocess.std` | std.py | Internal wrapper function for tasks |

**Sources:** tqdm_multiprocess/__init__.py:1

---

## Build Configuration

The package build is defined in `setup.py` using setuptools.

### Package Metadata

```mermaid
graph TB
    Setup["setuptools.setup()"]
    
    Setup --> Name["name = 'tqdm-multiprocess'"]
    Setup --> Version["version = '0.0.11'"]
    Setup --> Author["author = 'researcher2'"]
    Setup --> Email["author_email = '2researcher2@gmail.com'"]
    Setup --> Desc["description = 'Easy multiprocessing...'"]
    Setup --> LongDesc["long_description (from README.md)"]
    Setup --> URL["url = 'https://github.com/EleutherAI/tqdm-multiprocess'"]
    
    Setup --> Classifiers["classifiers[]"]
    Classifiers --> C1["'Programming Language :: Python :: 3'"]
    Classifiers --> C2["'License :: OSI Approved :: MIT License'"]
    Classifiers --> C3["'Operating System :: OS Independent'"]
    
    Setup --> PythonReq["python_requires = '>=3.6'"]
    Setup --> InstallReq["install_requires[]"]
    Setup --> ExtrasReq["extras_require{}"]
    Setup --> Packages["packages[]"]
    Setup --> PackageData["package_data{}"]
    
    InstallReq --> Tqdm["'tqdm'"]
    InstallReq --> Colorama["'colorama'"]
    
    ExtrasReq --> Dev["'dev': [...] (from requirements-dev.txt)"]
    
    Packages --> MainPkg["'tqdm_multiprocess'"]
    
    PackageData --> PkgDataFiles["'tqdm_multiprocess': ['LICENCE', 'examples/*.py', 'requirements-dev.txt']"]
    
    style Setup fill:#f9f9f9,stroke:#333,stroke-width:3px
    style InstallReq fill:#e8e8e8,stroke:#333,stroke-width:2px
    style Packages fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Sources:** setup.py:26-46

### Dependencies

The package declares two types of dependencies:

**Runtime Dependencies** ([setup.py:24]()):
- `tqdm` - Required for progress bar functionality
- `colorama` - Required for colored console output in logging

**Development Dependencies** ([setup.py:12-15]()):
Loaded from `requirements-dev.txt` and made available via `pip install tqdm-multiprocess[dev]`. These typically include tools like `twine` for package uploading.

**Sources:** setup.py:12-15, setup.py:24

### Package Discovery

The [setup.py:44]() line defines which Python packages are included in the distribution:

```python
packages=['tqdm_multiprocess'] + ['tqdm.' + i for i in setuptools.find_packages('tqdm')]
```

This includes:
- The `tqdm_multiprocess` package itself
- Any sub-packages found under a `tqdm/` directory (though none currently exist in the repository)

**Sources:** setup.py:44

---

## Package Data

The package includes additional non-Python files that are bundled with the distribution.

### Included Files

The [setup.py:45]() line specifies package data using glob patterns:

```python
package_data={'tqdm_multiprocess': ['LICENCE', 'examples/*.py','requirements-dev.txt']}
```

This ensures the following files are included when the package is installed:

| File/Pattern | Purpose |
|--------------|---------|
| `LICENCE` | License text (MIT License) |
| `examples/*.py` | All Python example files from the examples directory |
| `requirements-dev.txt` | Development dependency specifications |

### Long Description

The package's PyPI page description is generated from [README.md](setup.py:7-8) at build time, ensuring the PyPI documentation stays synchronized with the repository documentation.

**Sources:** setup.py:7-8, setup.py:45

---

## Examples Directory

The `examples/` directory contains demonstration code showing how to use the package.

### Structure

```mermaid
graph LR
    ExamplesDir["examples/"]
    ExamplesDir --> InitFile["__init__.py (empty package marker)"]
    ExamplesDir --> BasicExample["basic_example.py (demonstration code)"]
    
    style ExamplesDir fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The [examples/__init__.py:1]() file is empty but necessary to mark `examples` as a Python package. This allows the example files to be included in the package data via the `examples/*.py` glob pattern.

**Sources:** examples/__init__.py:1, setup.py:45

---

## Python Version Requirements

The package requires Python 3.6 or higher, as specified in [setup.py:41]():

```python
python_requires='>=3.6'
```

This minimum version is required for:
- Type hinting syntax (optional but used in development)
- Modern multiprocessing features
- f-string formatting
- Standard library improvements in logging and queue modules

**Sources:** setup.py:41

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements-dev.txt](requirements-dev.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a complete reference for all dependencies required by the tqdm-multiprocess package, including both runtime and development dependencies. It details the purpose of each dependency, version requirements, and where they are declared and used within the codebase. For information about the overall package structure, see [Package Structure](#8.1). For details on building and distributing the package, see [Building and Distribution](#8.3).

## Dependency Overview

The tqdm-multiprocess package has a minimal dependency footprint to ensure easy installation and broad compatibility. Dependencies are categorized into two groups:

| Category | Dependencies | Declaration Location |
|----------|-------------|---------------------|
| Runtime (Required) | `tqdm`, `colorama` | [setup.py:24]() |
| Development (Optional) | `twine` | [requirements-dev.txt:1]() |
| Python Version | `>=3.6` | [setup.py:41]() |
| Standard Library | `multiprocessing`, `logging`, `functools`, `os`, `sys` | Implicit |

### Dependency Declaration Architecture

```mermaid
graph TB
    subgraph "Package Definition"
        Setup["setup.py"]
        ReqDev["requirements-dev.txt"]
    end
    
    subgraph "Runtime Dependencies"
        Tqdm["tqdm<br/>Progress bar library"]
        Colorama["colorama<br/>Cross-platform color support"]
    end
    
    subgraph "Development Dependencies"
        Twine["twine<br/>PyPI upload tool"]
    end
    
    subgraph "Dependency Arrays"
        InstallReq["install_requires list"]
        ExtrasReq["extras_require dict"]
    end
    
    subgraph "Used By Modules"
        StdModule["tqdm_multiprocess/std.py"]
        LoggerModule["tqdm_multiprocess/logger.py"]
    end
    
    Setup -->|"defines line 24"| InstallReq
    Setup -->|"reads line 12-15"| ReqDev
    ReqDev -->|"parsed into"| ExtrasReq
    
    InstallReq -->|"contains"| Tqdm
    InstallReq -->|"contains"| Colorama
    ExtrasReq -->|"dev key contains"| Twine
    
    Tqdm -->|"imported by"| StdModule
    Tqdm -->|"imported by"| LoggerModule
    Colorama -->|"imported by"| LoggerModule
    
    Setup -->|"install_requires arg line 43"| InstallReq
    Setup -->|"extras_require arg line 42"| ExtrasReq
```

**Sources:** [setup.py:1-46](), [requirements-dev.txt:1]()

## Runtime Dependencies

### tqdm

**Purpose:** Provides the core progress bar functionality that tqdm-multiprocess extends to work across multiple processes.

**Version Requirement:** No specific version constraint specified; latest available version is installed.

**Import Locations:**
- [tqdm_multiprocess/std.py]() - Imported at module level for `MultiProcessTqdm` and `GlobalMultiProcessTqdm` proxy classes
- [tqdm_multiprocess/logger.py]() - Imported at module level for `TqdmMultiProcessHandler` formatting

**Usage:**
- The `tqdm.tqdm` class is used directly in the main process to create actual progress bar instances
- The `tqdm.write()` function is used by the logging system to output log messages without corrupting progress bars
- Worker processes receive proxy objects that serialize `tqdm` method calls into queue messages

**Declaration:** [setup.py:24]()

```python
install_requires = ["tqdm", "colorama"]
```

### colorama

**Purpose:** Provides cross-platform ANSI color code support for terminal output, particularly for Windows systems where ANSI codes are not natively supported.

**Version Requirement:** No specific version constraint specified; latest available version is installed.

**Import Location:**
- [tqdm_multiprocess/logger.py]() - Used by the `TqdmMultiProcessHandler` class

**Usage:**
- Initializes terminal color support via `colorama.init()` to enable colored logging output on all platforms
- Ensures that ANSI color escape sequences in log format strings render correctly on Windows
- The `TqdmMultiProcessHandler` class relies on colorama for formatting colored log records

**Declaration:** [setup.py:24]()

### Module-to-Dependency Mapping

```mermaid
graph LR
    subgraph "Core Modules"
        Std["tqdm_multiprocess/std.py"]
        Logger["tqdm_multiprocess/logger.py"]
        Init["tqdm_multiprocess/__init__.py"]
    end
    
    subgraph "Runtime Dependencies"
        TqdmDep["tqdm"]
        ColoramaDep["colorama"]
    end
    
    subgraph "Standard Library"
        MP["multiprocessing"]
        Log["logging"]
        Functools["functools"]
    end
    
    Std -->|"imports"| TqdmDep
    Std -->|"imports"| MP
    Std -->|"imports"| Functools
    
    Logger -->|"imports"| TqdmDep
    Logger -->|"imports"| ColoramaDep
    Logger -->|"imports"| Log
    
    Init -->|"imports from"| Std
    Init -->|"imports from"| Logger
```

**Sources:** [setup.py:24](), [tqdm_multiprocess/std.py](), [tqdm_multiprocess/logger.py]()

## Development Dependencies

### twine

**Purpose:** Used for uploading the built package distribution to the Python Package Index (PyPI).

**Version Requirement:** No specific version constraint specified; latest available version is installed.

**Installation:** Development dependencies are installed using the `dev` extras group:

```bash
pip install tqdm-multiprocess[dev]
```

**Usage:**
- The `twine upload` command is invoked by [package.bat]() to publish package distributions to PyPI
- Required only for package maintainers performing releases; not needed for regular users or contributors

**Declaration:** [requirements-dev.txt:1]()

**Related Build Process:** See [Building and Distribution](#8.3) for details on how `twine` is used in the release workflow.

**Sources:** [requirements-dev.txt:1](), [setup.py:12-15]()

## Python Version Requirements

**Minimum Version:** Python 3.6 or higher

**Declaration:** [setup.py:41]()

```python
python_requires='>=3.6'
```

**Rationale:**
- Python 3.6 introduced stable `multiprocessing` improvements
- Type hints and f-strings used in the codebase require Python 3.6+
- The `multiprocessing.Manager()` queue functionality used for IPC is stable in Python 3.6+

**Sources:** [setup.py:41]()

## Standard Library Dependencies

The following Python standard library modules are used but do not require explicit installation:

| Module | Purpose | Primary Usage Location |
|--------|---------|----------------------|
| `multiprocessing` | Process pool management, Manager queues, IPC | [tqdm_multiprocess/std.py]() |
| `logging` | Logging infrastructure and handlers | [tqdm_multiprocess/logger.py]() |
| `functools` | `partial` function for creating proxy callable | [tqdm_multiprocess/std.py]() |
| `os` | File path operations, process management | [setup.py](), [tqdm_multiprocess/logger.py]() |
| `sys` | System-specific parameters and functions | [tqdm_multiprocess/std.py]() |

### Standard Library Usage Map

```mermaid
graph TB
    subgraph "tqdm_multiprocess/std.py"
        Pool["TqdmMultiProcessPool class"]
        TaskWrapper["task_wrapper function"]
        GetMultiTqdm["get_multi_tqdm function"]
    end
    
    subgraph "tqdm_multiprocess/logger.py"
        SetupLogger["setup_logger_tqdm function"]
        Handler["TqdmMultiProcessHandler class"]
        Formatter["TqdmMultiProcessFormatter class"]
    end
    
    subgraph "Standard Library Modules"
        MP["multiprocessing"]
        MPPool["multiprocessing.Pool"]
        MPManager["multiprocessing.Manager"]
        MPQueue["multiprocessing.Queue"]
        
        Logging["logging"]
        LogHandler["logging.Handler"]
        LogFormatter["logging.Formatter"]
        
        Functools["functools"]
        FuncPartial["functools.partial"]
    end
    
    Pool -->|"creates"| MPPool
    Pool -->|"creates"| MPManager
    Pool -->|"uses"| MPQueue
    
    TaskWrapper -->|"uses"| FuncPartial
    GetMultiTqdm -->|"uses"| FuncPartial
    
    Handler -->|"extends"| LogHandler
    Formatter -->|"extends"| LogFormatter
    SetupLogger -->|"configures"| Logging
```

**Sources:** [tqdm_multiprocess/std.py](), [tqdm_multiprocess/logger.py](), [setup.py]()

## Dependency Installation Flow

```mermaid
flowchart TD
    User["User/Developer"]
    
    subgraph "Installation Methods"
        PipInstall["pip install tqdm-multiprocess"]
        PipDev["pip install tqdm-multiprocess[dev]"]
        SetupDevelop["pip install -e ."]
    end
    
    subgraph "setup.py Processing"
        ReadSetup["Read setup.py"]
        ParseInstall["Parse install_requires"]
        ParseExtras["Parse extras_require"]
        ReadReqDev["Read requirements-dev.txt"]
    end
    
    subgraph "Dependency Resolution"
        InstallTqdm["Install tqdm"]
        InstallColorama["Install colorama"]
        InstallTwine["Install twine (dev only)"]
    end
    
    subgraph "Installed Package"
        TqdmMP["tqdm-multiprocess package"]
        AllDeps["All dependencies available"]
    end
    
    User -->|"pip install"| PipInstall
    User -->|"pip install with dev"| PipDev
    User -->|"editable install"| SetupDevelop
    
    PipInstall --> ReadSetup
    PipDev --> ReadSetup
    SetupDevelop --> ReadSetup
    
    ReadSetup --> ParseInstall
    ReadSetup --> ParseExtras
    ParseExtras --> ReadReqDev
    
    ParseInstall --> InstallTqdm
    ParseInstall --> InstallColorama
    
    PipDev --> InstallTwine
    
    InstallTqdm --> AllDeps
    InstallColorama --> AllDeps
    InstallTwine -.->|"optional"| AllDeps
    
    AllDeps --> TqdmMP
```

**Sources:** [setup.py:1-46](), [requirements-dev.txt:1]()

## Dependency Version Strategy

The tqdm-multiprocess package follows a **minimal constraint** dependency strategy:

**No Version Pinning:**
- Neither `tqdm` nor `colorama` have version constraints in [setup.py:24]()
- This allows users to install the latest versions and benefit from upstream improvements
- Reduces dependency conflicts in environments with multiple packages

**Compatibility Assumptions:**
- The package uses only stable, long-standing APIs from `tqdm` and `colorama`
- No breaking changes are expected from these dependencies
- The `tqdm` API used (class instantiation, `update()`, `write()`) has been stable for years

**Testing Implications:**
- Package maintainers should test against multiple versions of dependencies
- Breaking changes in upstream packages may require version constraints to be added

**Sources:** [setup.py:24]()

## Development Dependency Usage

The `extras_require` mechanism allows optional installation of development tools:

### extras_require Structure

```mermaid
graph TB
    subgraph "setup.py Configuration"
        ExtrasDict["extras_require = {}"]
        DevKey["'dev' key"]
    end
    
    subgraph "requirements-dev.txt"
        TwineLine["twine"]
    end
    
    subgraph "Installation"
        RegularInstall["pip install tqdm-multiprocess"]
        DevInstall["pip install tqdm-multiprocess[dev]"]
    end
    
    subgraph "Installed Components"
        CorePackage["Core package + tqdm + colorama"]
        DevTools["Core + deps + twine"]
    end
    
    TwineLine -->|"read by setup.py line 12-15"| DevKey
    DevKey -->|"stored in"| ExtrasDict
    
    RegularInstall --> CorePackage
    DevInstall --> DevTools
    
    ExtrasDict -.->|"used by"| DevInstall
```

**Sources:** [setup.py:11-15](), [setup.py:42](), [requirements-dev.txt:1]()

### Reading requirements-dev.txt

The [setup.py:12-15]() code parses `requirements-dev.txt` at build time:

```python
requirements_dev = os.path.join(src_dir, 'requirements-dev.txt')
with io_open(requirements_dev, mode='r') as fd:
    extras_require['dev'] = [i.strip().split('#', 1)[0].strip()
                             for i in fd.read().strip().split('\n')]
```

**Parsing Logic:**
1. Each line in `requirements-dev.txt` is split on newlines
2. Comments (text after `#`) are removed
3. Whitespace is stripped from each line
4. The resulting list is stored under the `'dev'` key

**Sources:** [setup.py:12-15]()

## Dependency Declaration Summary

| Dependency | Type | Declaration | Line | Version Constraint | Purpose |
|------------|------|-------------|------|-------------------|---------|
| `tqdm` | Runtime | `install_requires` | [setup.py:24]() | None | Progress bar rendering |
| `colorama` | Runtime | `install_requires` | [setup.py:24]() | None | Cross-platform color support |
| `twine` | Development | `extras_require['dev']` | [requirements-dev.txt:1]() | None | PyPI package upload |
| Python | Runtime | `python_requires` | [setup.py:41]() | `>=3.6` | Interpreter version |

**Sources:** [setup.py:24](), [setup.py:41-43](), [requirements-dev.txt:1]()

---

# Page: Building and Distribution

# Building and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.bat](package.bat)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document explains how to build and distribute the `tqdm-multiprocess` package to PyPI. It covers the package configuration in `setup.py`, the build automation script `package.bat`, the build process, and publishing workflow. For information about the package's internal structure and module organization, see [Package Structure](#8.1). For details on runtime and development dependencies, see [Dependencies](#8.2).

---

## Package Configuration

The package configuration is defined in `setup.py`, which uses setuptools to specify metadata, dependencies, and packaging rules.

### Configuration Overview

```mermaid
graph TB
    subgraph Inputs["Configuration Inputs"]
        ReadmeMd["README.md"]
        ReqDev["requirements-dev.txt"]
        SourceCode["tqdm_multiprocess/<br/>source modules"]
        LicenseFile["LICENSE"]
        ExampleFiles["examples/*.py"]
    end
    
    subgraph SetupPy["setup.py Configuration"]
        Metadata["Package Metadata<br/>name, version, author,<br/>description, url"]
        Classifiers["PyPI Classifiers<br/>Programming Language,<br/>License, OS"]
        PythonReq["python_requires<br/>>= 3.6"]
        InstallReq["install_requires<br/>['tqdm', 'colorama']"]
        ExtrasReq["extras_require<br/>['dev']"]
        Packages["packages parameter<br/>['tqdm_multiprocess']"]
        PackageData["package_data<br/>LICENSE, examples, req-dev"]
    end
    
    subgraph BuildSystem["Build System"]
        Setuptools["setuptools.setup()"]
    end
    
    ReadmeMd -->|"read for<br/>long_description"| Metadata
    ReqDev -->|"parsed for<br/>dev dependencies"| ExtrasReq
    
    Metadata --> Setuptools
    Classifiers --> Setuptools
    PythonReq --> Setuptools
    InstallReq --> Setuptools
    ExtrasReq --> Setuptools
    Packages --> Setuptools
    PackageData --> Setuptools
    
    Setuptools -->|"generates"| BuildArtifacts["Build Artifacts<br/>dist/*.tar.gz<br/>dist/*.whl"]
```

**Sources**: [setup.py:1-46]()

### Metadata Configuration

The package metadata is configured in [setup.py:26-39](). The key metadata fields are:

| Field | Value | Description |
|-------|-------|-------------|
| `name` | `"tqdm-multiprocess"` | Package name as it appears on PyPI |
| `version` | `"0.0.11"` | Current package version |
| `author` | `"researcher2"` | Package author |
| `author_email` | `"2researcher2@gmail.com"` | Contact email |
| `description` | Short description string | One-line package summary |
| `long_description` | Content from README.md | Full package documentation |
| `long_description_content_type` | `"text/markdown"` | Format of long description |
| `url` | Repository URL | GitHub project location |

The long description is read from `README.md` at [setup.py:7-8](), ensuring that the PyPI package page displays the full project documentation.

**Sources**: [setup.py:7-8](), [setup.py:26-34]()

### Dependency Specification

The package defines two types of dependencies:

#### Runtime Dependencies

Runtime dependencies are specified in the `install_requires` parameter at [setup.py:24]():

```python
install_requires = ["tqdm", "colorama"]
```

These packages are automatically installed when a user installs `tqdm-multiprocess` via pip.

#### Development Dependencies

Development dependencies are loaded from `requirements-dev.txt` at [setup.py:12-15]():

```python
requirements_dev = os.path.join(src_dir, 'requirements-dev.txt')
with io_open(requirements_dev, mode='r') as fd:
    extras_require['dev'] = [i.strip().split('#', 1)[0].strip()
                             for i in fd.read().strip().split('\n')]
```

The parsing logic strips comments (text after `#`) and whitespace from each line. Users can install development dependencies using:

```bash
pip install tqdm-multiprocess[dev]
```

**Sources**: [setup.py:12-15](), [setup.py:24](), [setup.py:42]()

### Package Inclusion Rules

The `packages` parameter at [setup.py:44]() specifies which Python packages to include:

```python
packages=['tqdm_multiprocess'] + ['tqdm.' + i for i in setuptools.find_packages('tqdm')]
```

This includes the main `tqdm_multiprocess` package. The second part (`['tqdm.' + ...]`) appears to be legacy code for a previous structure and does not match the current repository layout.

The `package_data` parameter at [setup.py:45]() specifies additional files to include in the package:

```python
package_data={'tqdm_multiprocess': ['LICENCE', 'examples/*.py','requirements-dev.txt']}
```

This includes:
- `LICENCE` file (note the spelling variant)
- All Python files in the `examples/` directory
- The `requirements-dev.txt` file

**Sources**: [setup.py:44-45]()

### Python Version Requirement

The package requires Python 3.6 or higher, as specified at [setup.py:41]():

```python
python_requires='>=3.6'
```

**Sources**: [setup.py:41]()

---

## Build Automation

The `package.bat` script automates the build and distribution process for Windows systems.

### Automation Workflow

```mermaid
flowchart TD
    Start["Run package.bat"]
    
    CleanDist["Delete dist/*<br/>(del dist\* /Q)"]
    
    BuildCmd["python setup.py<br/>sdist bdist_wheel"]
    
    subgraph BuildProcess["Build Process"]
        CreateSdist["Create source<br/>distribution (.tar.gz)"]
        CreateWheel["Create wheel<br/>distribution (.whl)"]
    end
    
    UploadCmd["python -m twine upload<br/>--repository pypi dist/*"]
    
    subgraph UploadProcess["Upload Process"]
        Authenticate["Authenticate<br/>with PyPI"]
        Upload["Upload all files<br/>in dist/"]
    end
    
    Complete["Package published<br/>to PyPI"]
    
    Start --> CleanDist
    CleanDist --> BuildCmd
    BuildCmd --> CreateSdist
    BuildCmd --> CreateWheel
    CreateSdist --> UploadCmd
    CreateWheel --> UploadCmd
    UploadCmd --> Authenticate
    Authenticate --> Upload
    Upload --> Complete
```

**Sources**: [package.bat:1-3]()

### Build Script Steps

The script executes three sequential commands:

1. **Clean Distribution Directory** ([package.bat:1]()):
   ```bat
   del dist\* /Q
   ```
   Deletes all files in the `dist/` directory without confirmation (`/Q` flag), ensuring a clean build.

2. **Build Distributions** ([package.bat:2]()):
   ```bat
   python setup.py sdist bdist_wheel
   ```
   - `sdist`: Creates a source distribution (`.tar.gz` file)
   - `bdist_wheel`: Creates a wheel distribution (`.whl` file)

3. **Upload to PyPI** ([package.bat:3]()):
   ```bat
   python -m twine upload --repository pypi dist/*
   ```
   - Uses `twine` to upload all files in `dist/` to PyPI
   - `--repository pypi` explicitly specifies the PyPI repository

**Sources**: [package.bat:1-3]()

---

## Building the Package

### Manual Build Process

To build the package manually without the automation script:

```bash
# Clean previous builds
rm -rf dist/ build/ *.egg-info

# Build source and wheel distributions
python setup.py sdist bdist_wheel
```

The `sdist` command creates a source distribution by:
1. Reading configuration from `setup.py`
2. Including all Python modules specified in the `packages` parameter
3. Including additional files specified in `package_data`
4. Creating a `.tar.gz` archive in the `dist/` directory

The `bdist_wheel` command creates a wheel distribution by:
1. Building the package as with `sdist`
2. Creating a binary wheel format (`.whl` file)
3. Including platform and Python version tags

**Sources**: [setup.py:26-46](), [package.bat:2]()

### Build Artifacts

After running the build commands, the `dist/` directory contains:

```mermaid
graph TB
    DistDir["dist/"]
    
    Sdist["tqdm-multiprocess-0.0.11.tar.gz<br/>(source distribution)"]
    Wheel["tqdm_multiprocess-0.0.11-py3-none-any.whl<br/>(wheel distribution)"]
    
    subgraph SdistContents["Source Distribution Contents"]
        SdistPkg["tqdm_multiprocess/ module"]
        SdistSetup["setup.py"]
        SdistReadme["README.md"]
        SdistLicense["LICENSE"]
        SdistExamples["examples/*.py"]
        SdistReqDev["requirements-dev.txt"]
        SdistMetadata["PKG-INFO metadata"]
    end
    
    subgraph WheelContents["Wheel Distribution Contents"]
        WheelPkg["tqdm_multiprocess/ module"]
        WheelMetadata["METADATA file"]
        WheelRecord["RECORD file"]
        WheelWheel["WHEEL file"]
        WheelData["package data files"]
    end
    
    DistDir --> Sdist
    DistDir --> Wheel
    
    Sdist -.->|"contains"| SdistPkg
    Sdist -.->|"contains"| SdistSetup
    Sdist -.->|"contains"| SdistReadme
    Sdist -.->|"contains"| SdistLicense
    Sdist -.->|"contains"| SdistExamples
    Sdist -.->|"contains"| SdistReqDev
    Sdist -.->|"contains"| SdistMetadata
    
    Wheel -.->|"contains"| WheelPkg
    Wheel -.->|"contains"| WheelMetadata
    Wheel -.->|"contains"| WheelRecord
    Wheel -.->|"contains"| WheelWheel
    Wheel -.->|"contains"| WheelData
```

**Sources**: [setup.py:26-46](), [package.bat:1-2]()

The version number in the filenames (e.g., `0.0.11`) comes from [setup.py:28](). The wheel filename format follows the pattern:
- `{distribution}-{version}-{python}-{abi}-{platform}.whl`
- `py3-none-any` indicates compatibility with Python 3.x on any platform

---

## Publishing to PyPI

### Upload Process

The package is published to PyPI using the `twine` utility, which is specified in `requirements-dev.txt` (see [Dependencies](#8.2) for details).

The upload command at [package.bat:3]() is:

```bat
python -m twine upload --repository pypi dist/*
```

This command:
1. Authenticates with PyPI using credentials (from `.pypirc` or environment variables)
2. Validates the package metadata
3. Uploads all files in the `dist/` directory
4. Publishes the package at `https://pypi.org/project/tqdm-multiprocess/`

**Sources**: [package.bat:3]()

### Upload Requirements

To successfully upload to PyPI, you need:

| Requirement | Description |
|-------------|-------------|
| PyPI Account | A registered account on pypi.org |
| Package Credentials | API token or username/password stored in `~/.pypirc` |
| Twine Package | Install via `pip install twine` or `pip install tqdm-multiprocess[dev]` |
| Unique Version | The version number in `setup.py` must be unique (not previously published) |
| Valid Metadata | All metadata fields in `setup.py` must be properly formatted |

**Sources**: [package.bat:3](), [setup.py:12-15]()

### Version Management

The package version is hardcoded at [setup.py:28]():

```python
version="0.0.11",
```

To publish a new version:
1. Update the version string in `setup.py`
2. Ensure the new version follows semantic versioning (MAJOR.MINOR.PATCH)
3. Run the build and upload process
4. Tag the Git commit with the version number

The commented-out code at [setup.py:17-22]() shows a previous approach to reading version from a `_version.py` file, but this is not currently used.

**Sources**: [setup.py:17-22](), [setup.py:28]()

---

## Build Directory Structure

The build process creates several directories and files:

```mermaid
graph TB
    Root["Project Root"]
    
    Dist["dist/<br/>(build artifacts)"]
    Build["build/<br/>(intermediate files)"]
    EggInfo["tqdm_multiprocess.egg-info/<br/>(package metadata)"]
    
    DistTarGz["*.tar.gz<br/>(source dist)"]
    DistWhl["*.whl<br/>(wheel dist)"]
    
    BuildLib["lib/<br/>(copied modules)"]
    BuildBdist["bdist.xxx/<br/>(temp wheel files)"]
    
    EggPkgInfo["PKG-INFO"]
    EggSources["SOURCES.txt"]
    EggDeps["dependency_links.txt"]
    EggTopLevel["top_level.txt"]
    EggRequires["requires.txt"]
    
    Root --> Dist
    Root --> Build
    Root --> EggInfo
    
    Dist --> DistTarGz
    Dist --> DistWhl
    
    Build --> BuildLib
    Build --> BuildBdist
    
    EggInfo --> EggPkgInfo
    EggInfo --> EggSources
    EggInfo --> EggDeps
    EggInfo --> EggTopLevel
    EggInfo --> EggRequires
```

**Sources**: [package.bat:1-2](), [setup.py:26-46]()

### Directory Descriptions

| Directory | Purpose | Cleaning |
|-----------|---------|----------|
| `dist/` | Contains final distribution artifacts ready for upload | Cleaned by [package.bat:1]() |
| `build/` | Contains intermediate build files and copied modules | Should be cleaned manually between builds |
| `*.egg-info/` | Contains package metadata generated by setuptools | Should be cleaned manually between builds |

The `package.bat` script only cleans the `dist/` directory before building. For a completely clean build, you should also remove `build/` and `*.egg-info/` directories.

**Sources**: [package.bat:1]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [requirements-dev.txt](requirements-dev.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document guides contributors through setting up a local development environment for tqdm-multiprocess. It covers Python environment configuration, dependency installation, and verification steps required to begin development work.

For information about the package structure and module organization, see [Package Structure](#8.1). For details on building and publishing the package, see [Building and Distribution](#8.3).

**Sources:** [setup.py:1-46](), [requirements-dev.txt:1]()

---

## Prerequisites

The following tools must be installed before setting up the development environment:

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| Python | 3.6 | Runtime interpreter |
| pip | Latest | Package installation |
| git | Any | Source control |
| Virtual environment tool | Any | Isolated Python environment (venv, virtualenv, or conda) |

The Python version requirement is enforced in [setup.py:41]() via the `python_requires='>=3.6'` parameter.

**Sources:** [setup.py:41]()

---

## Environment Setup Workflow

### Setup Process Overview

```mermaid
flowchart TB
    Start["Start: Developer Machine"]
    
    Clone["git clone repository<br/>https://github.com/EleutherAI/tqdm-multiprocess"]
    NavDir["cd tqdm-multiprocess"]
    
    CreateVenv["python -m venv venv<br/>OR<br/>virtualenv venv<br/>OR<br/>conda create -n tqdm-mp python=3.6"]
    
    ActivateVenv["Activate virtual environment<br/>source venv/bin/activate (Unix)<br/>venv\\Scripts\\activate (Windows)"]
    
    InstallRuntime["pip install -r requirements.txt<br/>Installs: tqdm, colorama"]
    
    InstallDev["pip install -e .[dev]<br/>Installs dev dependencies from requirements-dev.txt"]
    
    VerifyImport["python -c 'import tqdm_multiprocess'"]
    
    RunExample["python examples/basic_example.py"]
    
    Ready["Development Environment Ready"]
    
    Start --> Clone
    Clone --> NavDir
    NavDir --> CreateVenv
    CreateVenv --> ActivateVenv
    ActivateVenv --> InstallRuntime
    InstallRuntime --> InstallDev
    InstallDev --> VerifyImport
    VerifyImport --> RunExample
    RunExample --> Ready
```

**Sources:** [setup.py:1-46](), [requirements-dev.txt:1]()

---

## Step-by-Step Setup Instructions

### 1. Clone Repository

```bash
git clone https://github.com/EleutherAI/tqdm-multiprocess.git
cd tqdm-multiprocess
```

The repository URL is defined in [setup.py:34]().

**Sources:** [setup.py:34]()

### 2. Create Virtual Environment

Choose one of the following methods:

**Using venv (Python 3.6+):**
```bash
python -m venv venv
```

**Using virtualenv:**
```bash
virtualenv venv
```

**Using conda:**
```bash
conda create -n tqdm-mp python=3.6
```

**Sources:** [setup.py:41]()

### 3. Activate Virtual Environment

**Unix/Linux/macOS:**
```bash
source venv/bin/activate
```

**Windows:**
```cmd
venv\Scripts\activate
```

**Conda:**
```bash
conda activate tqdm-mp
```

### 4. Install Runtime Dependencies

Install the core runtime dependencies defined in [setup.py:24]():

```bash
pip install tqdm colorama
```

Alternatively, if a `requirements.txt` file exists in the repository root:

```bash
pip install -r requirements.txt
```

The runtime dependencies are:
- `tqdm`: Progress bar library
- `colorama`: Cross-platform colored terminal text

**Sources:** [setup.py:24]()

### 5. Install Development Dependencies

Install the package in editable mode with development dependencies:

```bash
pip install -e .[dev]
```

This command performs two actions:

1. **Installs the package in editable mode** (`-e` flag): Changes to source files are immediately reflected without reinstallation
2. **Installs development dependencies**: Reads from [requirements-dev.txt:1]() via [setup.py:12-15]()

The development dependencies installation process is illustrated below:

```mermaid
flowchart LR
    PipInstall["pip install -e .[dev]"]
    
    SetupPy["setup.py"]
    
    ReadExtras["extras_require['dev']<br/>Line 11-15"]
    
    RequirementsDev["requirements-dev.txt<br/>Line 1: twine"]
    
    InstallTwine["pip install twine"]
    
    InstallPackage["Install tqdm_multiprocess<br/>in editable mode"]
    
    PipInstall --> SetupPy
    SetupPy --> ReadExtras
    ReadExtras --> RequirementsDev
    RequirementsDev --> InstallTwine
    SetupPy --> InstallPackage
```

**Sources:** [setup.py:11-15](), [requirements-dev.txt:1]()

### Development Dependencies Details

| Package | Purpose | Defined In |
|---------|---------|------------|
| `twine` | Upload built packages to PyPI | [requirements-dev.txt:1]() |

The development dependencies are read by [setup.py:12-15]():
- Opens `requirements-dev.txt`
- Strips comments (text after `#`)
- Strips whitespace
- Stores in `extras_require['dev']` dictionary

**Sources:** [setup.py:12-15](), [requirements-dev.txt:1]()

---

## Verification Steps

### Import Verification

Verify the package is correctly installed:

```bash
python -c "import tqdm_multiprocess; print(tqdm_multiprocess.__file__)"
```

Expected output should show the path to the installed package in your virtual environment.

### Run Example Script

Execute the basic example to verify full functionality:

```bash
python examples/basic_example.py
```

This should display:
- Multiple worker-specific progress bars
- One global progress bar
- Colored log messages with timestamps
- No console corruption or overlapping output

If the example runs successfully, the development environment is properly configured.

**Sources:** [setup.py:45]() (package_data includes examples)

---

## Development Environment Configuration

### Package Installation Modes

The package can be installed in two modes:

| Mode | Command | Use Case | Sources Updated |
|------|---------|----------|-----------------|
| Editable | `pip install -e .` | Active development | Yes (immediate) |
| Standard | `pip install .` | Testing installation | No (requires reinstall) |

Editable mode is recommended for development as it creates symlinks to the source directory, allowing code changes to take effect immediately without reinstallation.

**Sources:** [setup.py:26-46]()

### Package Data Inclusion

The package includes additional files beyond Python source code, defined in [setup.py:45]():

```python
package_data={'tqdm_multiprocess': ['LICENCE', 'examples/*.py','requirements-dev.txt']}
```

These files are included when building distributions but are also available in the development environment.

**Sources:** [setup.py:45]()

### IDE Configuration Considerations

The [.gitignore:1-10]() file excludes common development artifacts:

| Pattern | Excluded Items | Purpose |
|---------|----------------|---------|
| `*.log` | Log files | Runtime logs from examples |
| `.vs*` | Visual Studio files | IDE-specific settings |
| `*.pyproj`, `*.sln` | Visual Studio project files | IDE project metadata |
| `__pycache__*` | Python bytecode cache | Compiled Python files |
| `*.egg-info*` | Package metadata | setuptools build artifacts |
| `build*`, `dist*` | Build artifacts | Distribution packages |
| `.pypirc` | PyPI credentials | Publishing authentication |

Configure your IDE to respect these patterns to avoid committing unwanted files.

**Sources:** [.gitignore:1-10]()

---

## Development Workflow Integration

### Module Resolution

The package structure defined in [setup.py:44]() determines which modules are installed:

```python
packages=['tqdm_multiprocess'] + ['tqdm.' + i for i in setuptools.find_packages('tqdm')]
```

This installs:
- The main `tqdm_multiprocess` package
- Any sub-packages found under the `tqdm` directory

In editable mode, Python resolves imports directly from the source directory, making all changes immediately available.

**Sources:** [setup.py:44]()

### Testing Changes

After making code changes in editable mode:

1. **No reinstallation required** - Changes to `.py` files take effect immediately
2. **Restart Python interpreter** - Required to reload modified modules
3. **Re-run examples** - Verify functionality with `python examples/basic_example.py`
4. **Check imports** - Ensure no import errors with `python -c "import tqdm_multiprocess"`

**Sources:** [setup.py:45]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `ModuleNotFoundError: No module named 'tqdm_multiprocess'` | Package not installed | Run `pip install -e .` |
| `ImportError: No module named 'tqdm'` | Runtime dependencies not installed | Run `pip install tqdm colorama` |
| `ImportError: No module named 'colorama'` | Runtime dependencies not installed | Run `pip install tqdm colorama` |
| Changes not reflected | Not in editable mode | Reinstall with `pip install -e .` |
| `python_requires` error during install | Python version < 3.6 | Upgrade Python to 3.6+ |

### Dependency Version Conflicts

If package installation fails due to dependency conflicts:

1. Create a fresh virtual environment
2. Install dependencies one at a time:
   ```bash
   pip install tqdm
   pip install colorama
   pip install -e .
   ```
3. Check for conflicting packages: `pip list`

**Sources:** [setup.py:24](), [setup.py:41]()

---

## Next Steps

After completing environment setup:

- Review [Package Structure](#8.1) to understand module organization
- Examine [Dependencies](#8.2) for detailed dependency information  
- Learn [Building and Distribution](#8.3) to create and publish package releases
- Read [API Reference](#4) to understand the public interface
- Study [Architecture](#5) to understand internal implementation

**Sources:** [setup.py:1-46]()