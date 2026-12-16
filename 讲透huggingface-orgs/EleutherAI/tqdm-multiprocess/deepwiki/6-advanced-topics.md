<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/tqdm-multiprocess · page 6 Advanced Topics · fetched 2026-11-18 -->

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

