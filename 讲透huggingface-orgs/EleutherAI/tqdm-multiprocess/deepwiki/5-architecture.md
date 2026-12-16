<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/tqdm-multiprocess · page 5 Architecture · fetched 2026-11-18 -->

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

