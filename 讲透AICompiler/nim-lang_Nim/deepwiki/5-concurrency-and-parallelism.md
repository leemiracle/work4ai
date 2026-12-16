<!-- source: DeepWiki mcp.deepwiki.com · repo nim-lang/Nim · page 5 Concurrency and Parallelism · fetched 2026-11-17 -->

# Concurrency and Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/closureiters.nim](compiler/closureiters.nim)
- [compiler/guards.nim](compiler/guards.nim)
- [compiler/lambdalifting.nim](compiler/lambdalifting.nim)
- [compiler/lowerings.nim](compiler/lowerings.nim)
- [compiler/semparallel.nim](compiler/semparallel.nim)
- [compiler/transf.nim](compiler/transf.nim)
- [lib/impure/rdstdin.nim](lib/impure/rdstdin.nim)
- [lib/posix/posix.nim](lib/posix/posix.nim)
- [lib/pure/asyncdispatch.nim](lib/pure/asyncdispatch.nim)
- [lib/pure/asyncfile.nim](lib/pure/asyncfile.nim)
- [lib/pure/asynchttpserver.nim](lib/pure/asynchttpserver.nim)
- [lib/pure/asyncnet.nim](lib/pure/asyncnet.nim)
- [lib/pure/base64.nim](lib/pure/base64.nim)
- [lib/pure/browsers.nim](lib/pure/browsers.nim)
- [lib/pure/concurrency/threadpool.nim](lib/pure/concurrency/threadpool.nim)
- [lib/pure/dynlib.nim](lib/pure/dynlib.nim)
- [lib/pure/httpclient.nim](lib/pure/httpclient.nim)
- [lib/pure/httpcore.nim](lib/pure/httpcore.nim)
- [lib/pure/nativesockets.nim](lib/pure/nativesockets.nim)
- [lib/pure/net.nim](lib/pure/net.nim)
- [lib/pure/osproc.nim](lib/pure/osproc.nim)
- [lib/pure/terminal.nim](lib/pure/terminal.nim)
- [lib/system/embedded.nim](lib/system/embedded.nim)
- [lib/windows/winlean.nim](lib/windows/winlean.nim)
- [lib/wrappers/openssl.nim](lib/wrappers/openssl.nim)
- [tests/async/hello.txt](tests/async/hello.txt)
- [tests/async/t23602.nim](tests/async/t23602.nim)
- [tests/async/tasyncfile.nim](tests/async/tasyncfile.nim)
- [tests/destructor/tuse_ownedref_after_move.nim](tests/destructor/tuse_ownedref_after_move.nim)
- [tests/iter/titer_issues.nim](tests/iter/titer_issues.nim)
- [tests/iter/tyieldintry.nim](tests/iter/tyieldintry.nim)
- [tests/stdlib/tbase64.nim](tests/stdlib/tbase64.nim)
- [tests/stdlib/thttpclient.nim](tests/stdlib/thttpclient.nim)
- [tests/stdlib/tnetconnect.nim](tests/stdlib/tnetconnect.nim)

</details>



This document describes Nim's approaches to concurrent and parallel programming. Nim provides two main paradigms: asynchronous I/O for single-threaded, event-driven concurrency, and thread-based parallelism for true parallel execution across multiple CPU cores. The async I/O model is ideal for I/O-bound operations and network services, while thread-based parallelism is suited for CPU-bound computations. For asynchronous I/O details, see also [Asynchronous I/O](#3.3).

---

## Asynchronous I/O Architecture

Nim's async I/O system provides single-threaded, non-blocking concurrency through an event loop pattern. The system is built on multiple layers, from low-level OS primitives to high-level async/await syntax.

### Async I/O Stack

```mermaid
graph TB
    subgraph "Application Layer"
        AsyncNet["AsyncSocket<br/>lib/pure/asyncnet.nim<br/>High-level async sockets"]
        AsyncHTTP["AsyncHttpServer<br/>lib/pure/asynchttpserver.nim<br/>HTTP server"]
        AsyncFile["AsyncFile<br/>lib/pure/asyncfile.nim<br/>File operations"]
    end
    
    subgraph "Async Framework Layer"
        AsyncAwait["async/await syntax<br/>Macro transformation<br/>Converts procs to iterators"]
        Future["Future[T]<br/>lib/pure/asyncfutures.nim<br/>Promise-like container"]
    end
    
    subgraph "Event Loop Layer"
        Dispatcher["PDispatcher<br/>lib/pure/asyncdispatch.nim<br/>Event loop orchestrator"]
        Callbacks["Callbacks: Deque[proc]<br/>Pending callback queue"]
        Timers["Timers: HeapQueue<br/>Scheduled timeouts"]
    end
    
    subgraph "Platform Backends"
        Windows["Windows: IOCP<br/>IO Completion Ports<br/>CompletionData callbacks"]
        Linux["Linux: epoll<br/>via selectors module"]
        BSD["BSD/macOS: kqueue<br/>via selectors module"]
        Other["Other: select()<br/>via selectors module"]
    end
    
    subgraph "OS Primitives"
        IOCP["CreateIoCompletionPort<br/>GetQueuedCompletionStatus"]
        Epoll["epoll_create<br/>epoll_wait"]
        Kqueue["kqueue()<br/>kevent()"]
        Select["select()"]
    end
    
    AsyncNet --> AsyncAwait
    AsyncHTTP --> AsyncAwait
    AsyncFile --> AsyncAwait
    
    AsyncAwait --> Future
    Future --> Dispatcher
    
    Dispatcher --> Callbacks
    Dispatcher --> Timers
    
    Dispatcher --> Windows
    Dispatcher --> Linux
    Dispatcher --> BSD
    Dispatcher --> Other
    
    Windows --> IOCP
    Linux --> Epoll
    BSD --> Kqueue
    Other --> Select
```

**Sources:** [lib/pure/asyncdispatch.nim:10-28](), [lib/pure/asyncnet.nim:14-46](), [lib/pure/asyncdispatch.nim:244-247](), [lib/pure/asyncdispatch.nim:304-370]()

### Event Loop Operation

The async dispatcher implements a proactor pattern where operations are initiated, and futures are completed when the operation finishes. The `runOnce` function drives the event loop.

```mermaid
graph TB
    Start["runOnce(timeout)"]
    ProcessTimers["processTimers()<br/>Complete expired futures"]
    AdjustTimeout["adjustTimeout()<br/>Calculate poll timeout"]
    PollOS["Poll OS backend<br/>Windows: GetQueuedCompletionStatus<br/>Unix: epoll_wait/kevent/select"]
    HandleCompletion["Handle completed I/O<br/>Execute CompletionData.cb<br/>or update selector state"]
    ProcessCallbacks["processPendingCallbacks()<br/>Execute queued callbacks"]
    Complete["Return: bool<br/>true if work done"]
    
    Start --> ProcessTimers
    ProcessTimers --> AdjustTimeout
    AdjustTimeout --> PollOS
    PollOS --> HandleCompletion
    HandleCompletion --> ProcessTimers
    ProcessTimers --> ProcessCallbacks
    ProcessCallbacks --> Complete
```

**Sources:** [lib/pure/asyncdispatch.nim:249-264](), [lib/pure/asyncdispatch.nim:266-270](), [lib/pure/asyncdispatch.nim:395-457]()

### Future Type and Callbacks

The `Future[T]` type represents a value that will be available in the future. Futures can have callbacks attached that execute upon completion.

| Component | Type | Description | Location |
|-----------|------|-------------|----------|
| `Future[T]` | Generic type | Container for future value | `lib/pure/asyncfutures.nim` |
| `callback` | `proc()` | Executed on completion | Future field |
| `finished` | `bool` | Completion status | Future field |
| `error` | `ref Exception` | Error if failed | Future field |
| `complete()` | Proc | Mark future complete | `asyncfutures.nim` |
| `fail()` | Proc | Mark future failed | `asyncfutures.nim` |
| `addCallback()` | Proc | Attach completion handler | `asyncfutures.nim` |

**Sources:** [lib/pure/asyncdispatch.nim:21-32]()

### Windows IOCP Implementation

On Windows, the async system uses IO Completion Ports for efficient I/O multiplexing.

```mermaid
graph TB
    subgraph "Dispatcher State"
        PDispatcher["PDispatcher<br/>ioPort: Handle<br/>handles: HashSet[AsyncFD]"]
    end
    
    subgraph "I/O Operation"
        StartOp["Start async operation<br/>e.g., recv(socket, size)"]
        CreateCustom["newCustom()<br/>Allocate CustomRef<br/>GC_ref()")
        FillData["Fill CompletionData<br/>fd: AsyncFD<br/>cb: completion callback"]
        CallWinAPI["Call Windows API<br/>WSARecv/WSASend/AcceptEx<br/>Pass OVERLAPPED"]
    end
    
    subgraph "Completion"
        IOCPQueue["IOCP Queue<br/>Kernel completes I/O"]
        GetQueued["GetQueuedCompletionStatus<br/>Retrieves CustomRef"]
        ExecCallback["Execute CompletionData.cb<br/>Complete Future"]
        Dispose["Dispose environment<br/>GC_unref if needed"]
    end
    
    PDispatcher --> StartOp
    StartOp --> CreateCustom
    CreateCustom --> FillData
    FillData --> CallWinAPI
    CallWinAPI --> IOCPQueue
    IOCPQueue --> GetQueued
    GetQueued --> ExecCallback
    ExecCallback --> Dispose
```

**Sources:** [lib/pure/asyncdispatch.nim:306-353](), [lib/pure/asyncdispatch.nim:487-493](), [lib/pure/asyncdispatch.nim:494-565](), [lib/pure/asyncdispatch.nim:395-457]()

### Async Networking Example

The `AsyncSocket` type provides high-level async networking built on the dispatcher.

```mermaid
graph LR
    subgraph "Socket Creation"
        NewSocket["newAsyncSocket()<br/>Creates AsyncFD<br/>Registers with dispatcher"]
    end
    
    subgraph "Operations"
        Connect["connect(host, port)<br/>Returns Future[void]"]
        Send["send(data)<br/>Returns Future[void]"]
        Recv["recv(size)<br/>Returns Future[string]"]
        Accept["accept()<br/>Returns Future[AsyncSocket]"]
    end
    
    subgraph "Buffering"
        Buffer["Internal buffer<br/>BufferSize = 4000 bytes<br/>For efficiency"]
    end
    
    subgraph "SSL Support"
        SSL["SSL/TLS<br/>wrapSocket(ctx, socket)<br/>-d:ssl flag required"]
    end
    
    NewSocket --> Connect
    NewSocket --> Send
    NewSocket --> Recv
    NewSocket --> Accept
    
    Recv --> Buffer
    SSL -.optional.-> NewSocket
```

**Sources:** [lib/pure/asyncnet.nim:115-136](), [lib/pure/asyncnet.nim:137-178](), [lib/pure/net.nim:153-154]()

---

## Thread-Based Parallelism

Nim's thread-based parallelism uses the `threadpool` module (deprecated) and compiler support for `spawn` and `parallel` statements. This enables true parallel execution on multiple CPU cores.

### Thread Pool Architecture

```mermaid
graph TB
    subgraph "API Layer"
        Spawn["spawn expr<br/>Creates task"]
        Parallel["parallel:<br/>  for i in 0..N:<br/>    spawn task(i)<br/>Parallel loop"]
    end
    
    subgraph "Compiler Transformations"
        SemParallel["semparallel.nim<br/>Semantic analysis<br/>Data race detection"]
        LambdaLift["lambdalifting.nim<br/>Closure creation<br/>Environment capture"]
        Transform["transf.nim<br/>AST transformation"]
    end
    
    subgraph "Runtime Thread Pool"
        Pool["Thread Pool<br/>Worker threads<br/>Task queue"]
        Workers["Worker Thread Array<br/>Count = countProcessors()"]
        Queue["Task Queue<br/>Pending FlowVars"]
    end
    
    subgraph "Synchronization"
        FlowVar["FlowVar[T]<br/>Future-like result holder"]
        Barrier["Barrier<br/>Thread synchronization<br/>entered/left counters"]
        Semaphore["Semaphore<br/>Cond + Lock + counter"]
    end
    
    Spawn --> SemParallel
    Parallel --> SemParallel
    
    SemParallel --> LambdaLift
    LambdaLift --> Transform
    
    Transform --> Pool
    Pool --> Workers
    Pool --> Queue
    
    Spawn -.result.-> FlowVar
    Parallel --> Barrier
    Barrier --> Semaphore
```

**Sources:** [lib/pure/concurrency/threadpool.nim:1-26](), [lib/pure/concurrency/threadpool.nim:32-58](), [lib/pure/concurrency/threadpool.nim:62-67](), [compiler/semparallel.nim:1-9]()

### Spawn Statement Execution Flow

The `spawn` statement creates a task that executes on a worker thread.

```mermaid
graph TB
    SpawnExpr["spawn computeHeavyTask(arg)"]
    CreateTask["Create task descriptor<br/>Capture arguments<br/>Store in closure"]
    Enqueue["Enqueue to thread pool<br/>Add to task queue"]
    Schedule["Thread pool scheduler<br/>Assigns to worker"]
    Execute["Worker thread executes<br/>Calls task procedure"]
    StoreResult["Store result in FlowVar"]
    Signal["Signal completion<br/>Update FlowVar state"]
    Await["^result or sync()<br/>Blocks until complete"]
    
    SpawnExpr --> CreateTask
    CreateTask --> Enqueue
    Enqueue --> Schedule
    Schedule --> Execute
    Execute --> StoreResult
    StoreResult --> Signal
    Signal --> Await
```

**Sources:** [lib/pure/concurrency/threadpool.nim:12]()

### Parallel Statement and Barriers

The `parallel` statement executes iterations in parallel and synchronizes at the end.

```mermaid
graph TB
    ParallelBlock["parallel:<br/>  for i in 0..N:<br/>    spawn work(i)"]
    
    InitBarrier["Initialize Barrier<br/>entered = 0<br/>left = 0<br/>interest = true"]
    
    SpawnTasks["Spawn N tasks<br/>Each calls barrierEnter"]
    
    BarrierEnter["barrierEnter(barrier)<br/>Increment entered counter"]
    
    ExecuteTask["Execute task body<br/>work(i)"]
    
    BarrierLeave["barrierLeave(barrier)<br/>Decrement left counter<br/>Signal if last"]
    
    MasterWait["Master thread<br/>blockUntil(barrier.cv)<br/>Waits for all tasks"]
    
    AllDone["All tasks complete<br/>Continue execution"]
    
    ParallelBlock --> InitBarrier
    InitBarrier --> SpawnTasks
    SpawnTasks --> BarrierEnter
    BarrierEnter --> ExecuteTask
    ExecuteTask --> BarrierLeave
    BarrierLeave --> MasterWait
    MasterWait --> AllDone
```

**Sources:** [lib/pure/concurrency/threadpool.nim:62-67](), [lib/pure/concurrency/threadpool.nim:68-73]()

### Parallel Safety Analysis

The compiler performs semantic analysis to ensure thread safety in `parallel` blocks.

| Check | Purpose | Error Condition | Location |
|-------|---------|-----------------|----------|
| Disjoint access | Prevent data races | Multiple threads write same variable | `semparallel.nim` |
| No captured vars | Avoid shared state | Closure captures mutable outer var | `semparallel.nim` |
| Guard detection | Ensure proper locking | Access without guard check | `guards.nim` |
| Effect tracking | Track side effects | Non-gcsafe proc in parallel | `sempass2.nim` |
| No global mutation | Prevent races on globals | Write to global in parallel | `semparallel.nim` |

**Sources:** [compiler/semparallel.nim:1-9](), [compiler/guards.nim:1-11]()

### Closure Transformation for Spawn

When `spawn` captures variables, lambda lifting creates a closure environment.

```mermaid
graph TB
    subgraph "Original Code"
        Original["proc outer() =<br/>  var x = 5<br/>  spawn inner(x)"]
    end
    
    subgraph "Transformed Code"
        Transformed["proc outer() =<br/>  var env: ref Env<br/>  new(env)<br/>  env.x = 5<br/>  spawn innerLifted(env)"]
        EnvType["type Env = object<br/>  x: int"]
        Lifted["proc innerLifted(env: ref Env) =<br/>  use env.x"]
    end
    
    subgraph "Compiler Passes"
        Detect["Lambda lifting detection<br/>Find captured vars"]
        CreateEnv["Create environment type<br/>Add fields for each capture"]
        Transform["Transform proc<br/>Add env parameter<br/>Replace var refs"]
    end
    
    Original --> Detect
    Detect --> CreateEnv
    CreateEnv --> Transform
    Transform --> Transformed
    Transform --> EnvType
    Transform --> Lifted
```

**Sources:** [compiler/lambdalifting.nim:23-109](), [compiler/lambdalifting.nim:151-156](), [compiler/lambdalifting.nim:219-232]()

---

## Async vs Threads: Comparison

The choice between async I/O and thread-based parallelism depends on the workload characteristics.

### Decision Matrix

| Factor | Async I/O | Thread-Based |
|--------|-----------|--------------|
| **Concurrency Model** | Cooperative, event-driven | Preemptive, parallel |
| **Thread Count** | Single-threaded | Multi-threaded |
| **CPU Utilization** | Single core | Multiple cores |
| **Best For** | I/O-bound operations | CPU-bound computations |
| **Overhead** | Low (callback switching) | Higher (thread context switches) |
| **Memory** | Lighter (shared stack) | Heavier (per-thread stacks) |
| **Coordination** | Implicit (no races) | Explicit (locks, atomics) |
| **Blocking** | Non-blocking only | Can block threads |
| **Scalability** | 1000s of concurrent ops | Limited by CPU cores |
| **Debugging** | Easier (single thread) | Harder (races, deadlocks) |

**Sources:** [lib/pure/asyncdispatch.nim:1-28](), [lib/pure/concurrency/threadpool.nim:10-20]()

### Use Case Guidelines

```mermaid
graph TB
    Start["Workload Analysis"]
    
    IOBound{"I/O-bound?<br/>Network, Files, DB"}
    CPUBound{"CPU-bound?<br/>Computation, Processing"}
    
    ManyConns{"Many concurrent<br/>connections?<br/>(>100)"}
    Blocking{"Operations<br/>must block?"}
    
    UseAsync["Use Async I/O<br/>asyncdispatch<br/>asyncnet"]
    
    Cores{"Need multiple<br/>CPU cores?"}
    
    UseThreads["Use Thread Pool<br/>spawn<br/>parallel"]
    
    UseSerial["Use serial<br/>execution"]
    
    Start --> IOBound
    Start --> CPUBound
    
    IOBound -->|Yes| ManyConns
    ManyConns -->|Yes| UseAsync
    ManyConns -->|No| Blocking
    Blocking -->|Yes| UseThreads
    Blocking -->|No| UseAsync
    
    CPUBound -->|Yes| Cores
    Cores -->|Yes| UseThreads
    Cores -->|No| UseSerial
```

**Sources:** [lib/pure/asyncdispatch.nim:10-28](), [lib/pure/concurrency/threadpool.nim:12]()

### Integration Example: Hybrid Approach

Nim allows combining both paradigms: async I/O for network operations with thread pool for CPU-intensive tasks.

```mermaid
graph LR
    subgraph "Main Async Thread"
        AsyncServer["AsyncHttpServer<br/>Accept connections<br/>Handle I/O"]
        AsyncReq["Async request handler<br/>Parse request"]
    end
    
    subgraph "Worker Thread Pool"
        Spawn["spawn heavyComputation(data)"]
        Compute["CPU-intensive work<br/>Image processing<br/>Data analysis"]
        Result["FlowVar[Result]"]
    end
    
    subgraph "Response"
        AwaitResult["await toAsync(flowVar)<br/>Bridge threads to async"]
        SendResponse["Send HTTP response<br/>Async write"]
    end
    
    AsyncServer --> AsyncReq
    AsyncReq --> Spawn
    Spawn --> Compute
    Compute --> Result
    Result --> AwaitResult
    AwaitResult --> SendResponse
    SendResponse --> AsyncServer
```

**Sources:** [lib/pure/asynchttpserver.nim:17-40](), [lib/pure/concurrency/threadpool.nim:12]()

---

## Implementation Details

### Async Transformation

The `async` macro transforms procedures into closure iterators that can be suspended and resumed.

**Sources:** [lib/pure/asyncdispatch.nim:67-99](), [compiler/closureiters.nim:1-60]()

### CallSoon Mechanism

The `callSoon` procedure schedules callbacks to execute on the next event loop iteration.

**Sources:** [lib/pure/asyncdispatch.nim:286-292](), [lib/pure/asyncdispatch.nim:266-270]()

### Platform-Specific Notes

| Platform | Backend | Notes | Files |
|----------|---------|-------|-------|
| **Windows** | IOCP | Uses `GetQueuedCompletionStatus`, `CompletionData` callbacks | `asyncdispatch.nim:304-457` |
| **Linux** | epoll | Via `selectors` module, edge-triggered mode | `asyncdispatch.nim` (Unix path) |
| **BSD/macOS** | kqueue | Via `selectors` module, efficient event notification | `asyncdispatch.nim` (Unix path) |
| **Others** | select | Fallback, limited to 1024 FDs | `asyncdispatch.nim` (Unix path) |

**Sources:** [lib/pure/asyncdispatch.nim:304-370](), [lib/pure/asyncdispatch.nim:18-19]()

### Closure Iterator State Machine

Closure iterators (used by async procs) are transformed into state machines with explicit state tracking.

**Sources:** [compiler/closureiters.nim:14-37](), [compiler/lambdalifting.nim:134-156]()

### GC Safety in Parallel Code

Thread-based parallelism requires `gcsafe` procedures to prevent race conditions on GC heap.

**Sources:** [compiler/semparallel.nim:1-9](), [lib/pure/concurrency/threadpool.nim:22-23]()

---

