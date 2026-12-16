<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/tqdm-multiprocess · page 4 API Reference · fetched 2026-11-18 -->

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

