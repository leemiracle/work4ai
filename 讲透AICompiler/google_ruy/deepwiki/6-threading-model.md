<!-- source: DeepWiki mcp.deepwiki.com · repo google/ruy · page 6 Threading Model · fetched 2026-11-17 -->

# Threading Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ruy/blocking_counter.cc](ruy/blocking_counter.cc)
- [ruy/blocking_counter.h](ruy/blocking_counter.h)
- [ruy/context.cc](ruy/context.cc)
- [ruy/context.h](ruy/context.h)
- [ruy/context_test.cc](ruy/context_test.cc)
- [ruy/ctx.cc](ruy/ctx.cc)
- [ruy/ctx.h](ruy/ctx.h)
- [ruy/ctx_impl.h](ruy/ctx_impl.h)
- [ruy/ctx_test.cc](ruy/ctx_test.cc)
- [ruy/denormal.cc](ruy/denormal.cc)
- [ruy/denormal.h](ruy/denormal.h)
- [ruy/pmu.cc](ruy/pmu.cc)
- [ruy/pmu.h](ruy/pmu.h)
- [ruy/strategy_controls.h](ruy/strategy_controls.h)
- [ruy/thread_pool.cc](ruy/thread_pool.cc)
- [ruy/thread_pool.h](ruy/thread_pool.h)
- [ruy/time.h](ruy/time.h)
- [ruy/wait.cc](ruy/wait.cc)
- [ruy/wait.h](ruy/wait.h)

</details>



Ruy implements a multi-threading model designed specifically for the constraints of mobile platforms, where hardware concurrency is often heterogeneous (e.g., ARM big.LITTLE). Parallelization is strictly opt-in and centers around a lightweight `ThreadPool` that executes a 1:1 mapping of tasks to threads.

The threading architecture is managed through the `ruy::Context`, which holds the `ThreadPool` and manages thread-specific resources like allocators and tuning resolvers [ruy/ctx_impl.h:39-46]().

### Threading System Overview

The following diagram illustrates the relationship between the high-level `ruy::Context` and the internal threading entities.

**Threading Entity Mapping**
```mermaid
graph TD
    subgraph "Public API"
        Context["ruy::Context"]
    end

    subgraph "Internal State (CtxImpl)"
        ThreadPool["ruy::ThreadPool"]
        Strategy["NumThreadsStrategy"]
        Resources["vector<ThreadSpecificResource>"]
    end

    subgraph "Worker Layer"
        Thread["ruy::Thread"]
        Task["ruy::Task"]
        Counter["ruy::BlockingCounter"]
    end

    Context -->|pimpl| ThreadPool
    Context -->|config| Strategy
    ThreadPool -->|manages| Thread
    ThreadPool -->|synchronizes| Counter
    Thread -->|executes| Task
    Resources -->|per-thread| Thread
```
Sources: [ruy/context.h:38-112](), [ruy/ctx_impl.h:57-82](), [ruy/thread_pool.h:55-123]()

---

## ThreadPool & BlockingCounter
The `ruy::ThreadPool` is a low-level synchronization wrapper that manages a set of persistent worker threads [ruy/thread_pool.h:55-60]().

*   **1:1 Execution**: When `ThreadPool::Execute` is called, it distributes exactly $N$ tasks to $N$ threads (including the main thread) [ruy/thread_pool.h:61-71]().
*   **BlockingCounter**: This primitive is used to synchronize the main thread with workers. The main thread decrements the counter after its own task and then waits for it to reach zero [ruy/thread_pool.cc:84-85]().
*   **Wait Strategy**: Ruy employs a hybrid spin-wait strategy. Worker threads will spin-wait for a configurable duration (defaulting to 2ms) before falling back to a passive wait via condition variables to save power [ruy/thread_pool.h:108-122]().

For details on thread lifecycle and synchronization tuning, see **[ThreadPool & BlockingCounter](#6.1)**.

Sources: [ruy/thread_pool.h:75-87](), [ruy/thread_pool.cc:129-138](), [ruy/thread_pool.cc:191-220]()

---

## Multi-Threaded TrMul Execution
While the `ThreadPool` is 1:1, ruy's matrix multiplication (`TrMul`) uses a higher-level task decomposition.

*   **TrMulTask**: This `Task` subclass uses a work-stealing-like loop. Multiple threads concurrently increment atomic counters to claim blocks of the matrix to process [ruy/thread_pool.h:48-54]().
*   **Cooperative Packing**: Threads coordinate to pack the LHS and RHS matrices. Ruy uses a `PackingStatus` state machine to ensure each block is packed exactly once, potentially by a thread that did not eventually compute the kernel for that block [ruy/ctx_impl.h:39-43]().
*   **NumThreadsStrategy**: Ruy does not auto-detect CPU cores. Instead, it relies on `max_num_threads` (defaulting to 1) and a strategy heuristic to decide how many threads to actually spawn for a given problem size [ruy/context.h:68-73]().
*   **Denormal Handling**: Worker threads automatically suppress denormal floating-point values during execution to maintain performance [ruy/thread_pool.cc:145-146]().

**TrMul Work Distribution**
```mermaid
sequenceDiagram
    participant M as Main Thread
    participant W as Worker Thread
    participant BC as BlockingCounter

    M->>BC: Reset(num_threads)
    M->>W: StartWork(TrMulTask)
    Note over M,W: Both threads call TrMulTask::Run()
    M->>M: Work-stealing Loop (Atomic)
    W->>W: Work-stealing Loop (Atomic)
    W->>BC: DecrementCount()
    M->>BC: Wait()
    Note over M: Execution Finished
```
Sources: [ruy/thread_pool.cc:69-85](), [ruy/denormal.cc:115-121](), [ruy/ctx.cc:60-65]()

For details on the work-stealing loop and thread heuristics, see **[Multi-Threaded TrMul Execution](#6.2)**.

---

## Context Management
The threading state is encapsulated in `ruy::Context` (and its internal implementation `ruy::CtxImpl`).

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Thread Count** | `set_max_num_threads` | Sets the upper bound for parallelization [ruy/context.h:72-73](). |
| **Strategy** | `NumThreadsStrategy` | Controls the heuristic for thread selection [ruy/context.h:76-77](). |
| **Resources** | `ThreadSpecificResource` | Holds per-thread `Allocator` and `TuningResolver` [ruy/ctx_impl.h:39-46](). |
| **Spinning** | `set_spin_milliseconds` | Tunes how long threads stay active before sleeping [ruy/thread_pool.h:80-82](). |

Sources: [ruy/ctx.cc:43-48](), [ruy/ctx.h:78-83](), [ruy/context.h:54-61]()

---

