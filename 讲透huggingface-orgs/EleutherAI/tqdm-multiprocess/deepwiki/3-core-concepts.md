<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/tqdm-multiprocess · page 3 Core Concepts · fetched 2026-11-18 -->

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

