<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/tqdm-multiprocess · page 2 Getting Started · fetched 2026-11-18 -->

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

