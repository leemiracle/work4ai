<!-- source: DeepWiki mcp.deepwiki.com · repo MegEngine/MegEngine · page 3 Runtime System · fetched 2026-11-17 -->

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imperative/python/megengine/dtr/dtr.py](imperative/python/megengine/dtr/dtr.py)
- [imperative/python/megengine/utils/profiler.py](imperative/python/megengine/utils/profiler.py)
- [imperative/python/test/integration/test_dtr.py](imperative/python/test/integration/test_dtr.py)
- [imperative/python/test/integration/test_grad_detach.py](imperative/python/test/integration/test_grad_detach.py)
- [imperative/python/test/unit/core/test_interpreter.py](imperative/python/test/unit/core/test_interpreter.py)
- [imperative/src/impl/interpreter/commands.h](imperative/src/impl/interpreter/commands.h)
- [imperative/src/impl/interpreter/interpreter_impl.cpp](imperative/src/impl/interpreter/interpreter_impl.cpp)
- [imperative/src/impl/interpreter/interpreter_impl.h](imperative/src/impl/interpreter/interpreter_impl.h)
- [imperative/src/impl/interpreter/option_manager.h](imperative/src/impl/interpreter/option_manager.h)
- [imperative/src/impl/interpreter/tensor_info.h](imperative/src/impl/interpreter/tensor_info.h)
- [imperative/src/impl/profiler.cpp](imperative/src/impl/profiler.cpp)
- [imperative/src/impl/profiler/chrome_timeline.cpp](imperative/src/impl/profiler/chrome_timeline.cpp)
- [imperative/src/impl/profiler/events.h](imperative/src/impl/profiler/events.h)
- [imperative/src/impl/profiler/formats.h](imperative/src/impl/profiler/formats.h)
- [imperative/src/impl/profiler/memory_chunk.cpp](imperative/src/impl/profiler/memory_chunk.cpp)
- [imperative/src/impl/profiler/states.h](imperative/src/impl/profiler/states.h)
- [imperative/src/include/megbrain/imperative/interpreter.h](imperative/src/include/megbrain/imperative/interpreter.h)
- [imperative/src/include/megbrain/imperative/profiler.h](imperative/src/include/megbrain/imperative/profiler.h)
- [imperative/src/include/megbrain/imperative/utils/to_string.h](imperative/src/include/megbrain/imperative/utils/to_string.h)
- [src/core/impl/graph/bases.cpp](src/core/impl/graph/bases.cpp)
- [src/core/impl/graph/cg_impl.cpp](src/core/impl/graph/cg_impl.cpp)
- [src/core/impl/graph/cg_impl.h](src/core/impl/graph/cg_impl.h)
- [src/core/impl/graph/eager_eval.cpp](src/core/impl/graph/eager_eval.cpp)
- [src/core/impl/graph/grad_manager.cpp](src/core/impl/graph/grad_manager.cpp)
- [src/core/impl/graph/operator_node.cpp](src/core/impl/graph/operator_node.cpp)
- [src/core/impl/graph/seq_comp_node_opt_impl.cpp](src/core/impl/graph/seq_comp_node_opt_impl.cpp)
- [src/core/impl/graph/seq_comp_node_opt_impl.h](src/core/impl/graph/seq_comp_node_opt_impl.h)
- [src/core/impl/graph/static_infer_impl.cpp](src/core/impl/graph/static_infer_impl.cpp)
- [src/core/impl/graph/static_infer_impl.h](src/core/impl/graph/static_infer_impl.h)
- [src/core/impl/graph/symbol_var.cpp](src/core/impl/graph/symbol_var.cpp)
- [src/core/impl/graph/topo_sort.cpp](src/core/impl/graph/topo_sort.cpp)
- [src/core/impl/graph/var_node.cpp](src/core/impl/graph/var_node.cpp)
- [src/core/impl/graph/var_node_mem_mgr.cpp](src/core/impl/graph/var_node_mem_mgr.cpp)
- [src/core/impl/graph/var_node_mem_mgr.h](src/core/impl/graph/var_node_mem_mgr.h)
- [src/core/impl/graph/var_node_mem_mgr/defrag.cpp](src/core/impl/graph/var_node_mem_mgr/defrag.cpp)
- [src/core/include/megbrain/graph/cg.h](src/core/include/megbrain/graph/cg.h)
- [src/core/include/megbrain/graph/operator_node.h](src/core/include/megbrain/graph/operator_node.h)
- [src/core/include/megbrain/graph/seq_comp_node_opt.h](src/core/include/megbrain/graph/seq_comp_node_opt.h)
- [src/core/include/megbrain/graph/var_node.h](src/core/include/megbrain/graph/var_node.h)
- [src/core/include/megbrain/utils/mempool.h](src/core/include/megbrain/utils/mempool.h)
- [src/core/test/graph/misc.cpp](src/core/test/graph/misc.cpp)

</details>



This document explains the Runtime System of MegEngine, which is responsible for executing operations on tensors, managing memory, and handling asynchronous execution in both imperative and graph-based modes. The runtime system serves as the execution engine that powers computation in MegEngine.

For information about the Tensor System itself, see [Tensor System](#2.2). For details about the Computing Graph System used for static graph execution, see [Computing Graph System](#3.3).

## Architecture Overview

The MegEngine Runtime System is built around an interpreter-based execution model that supports both imperative execution (eager mode) and graph-based execution. The core components include:

```mermaid
flowchart TD
    classDef coreClass fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef compClass fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef memClass fill:#f9f9f9,stroke:#333,stroke-width:1px;

    User["User Code"]
    Interpreter["Interpreter\n(Central Execution Controller)"]:::coreClass
    Channel["Channel\n(Command Interface)"]:::coreClass
    CommandProc["Command Processor\n(Worker Thread)"]:::coreClass
    MemMgr["Memory Management\n(Allocation & DTR)"]:::memClass
    DevExec["Device Execution\n(CPU/GPU)"]:::compClass
    Profiler["Profiler\n(Performance Monitoring)"]:::coreClass

    User --> Channel
    Channel --> Interpreter
    Interpreter --> CommandProc
    CommandProc --> MemMgr
    CommandProc --> DevExec
    Interpreter <-.-> Profiler
    
    subgraph "Runtime System"
        Interpreter
        Channel
        CommandProc
        MemMgr
        DevExec
        Profiler
    end
```

Sources:
- [imperative/src/include/megbrain/imperative/interpreter.h:1-85](imperative/src/include/megbrain/imperative/interpreter.h:1-85)
- [imperative/src/impl/interpreter/interpreter_impl.h:1-318](imperative/src/impl/interpreter/interpreter_impl.h:1-318)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:1-1044](imperative/src/impl/interpreter/interpreter_impl.cpp:1-1044)

## Interpreter and Channel System

The core of MegEngine's runtime system is the `Interpreter` and its `Channel` interface. The Interpreter manages execution of operations, while Channels provide a communication mechanism between user code and the execution engine.

### Interpreter and Channel Interface

The Interpreter provides an interface for creating execution channels:

```mermaid
classDiagram
    class Interpreter {
        +create_channel(): Channel*
        +inst(): Interpreter&
    }
    
    class Channel {
        +put(HostTensorND, bool): Handle
        +put(DeviceTensorND, HostTensorND): Handle
        +del(Handle): void
        +drop(Handle): void
        +apply_op(OpDef, Handles): SmallVector~Handle~
        +get_value(Handle): HostTensorND
        +get_shape(Handle): TensorShape
        +get_dtype(Handle): DType
        +get_device(Handle): CompNode
        +get_dev_tensor(Handle): DeviceTensorND
        +sync(): void
        +close(): void
        +set_option(string, size_t): void
    }
    
    Interpreter --> Channel : creates
```

Sources:
- [imperative/src/include/megbrain/imperative/interpreter.h:24-83](imperative/src/include/megbrain/imperative/interpreter.h:24-83)
- [imperative/src/impl/interpreter/interpreter_impl.h:36-317](imperative/src/impl/interpreter/interpreter_impl.h:36-317)

### Command Execution Model

The Channel operates using a command-based execution model. Operations are wrapped as commands and pushed to a command queue for execution by a worker thread:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Channel as "ChannelImpl"
    participant Queue as "WorkQueue"
    participant Worker as "Worker Thread"
    participant Memory as "Memory Manager"
    participant Device as "Device Execution"
    
    User->>Channel: apply_op(OpDef, inputs)
    Channel->>Channel: create ApplyOp command
    Channel->>Queue: add_task(Command)
    Queue-->>Worker: notify
    Worker->>Worker: process_one_task(Command)
    Worker->>Memory: allocate tensor memory
    Worker->>Device: execute operation
    Worker->>Memory: update tensor info
    Worker-->>Channel: finish processing
    Channel-->>User: return output handles
```

Sources:
- [imperative/src/impl/interpreter/commands.h:1-206](imperative/src/impl/interpreter/commands.h:1-206)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:430-485](imperative/src/impl/interpreter/interpreter_impl.cpp:430-485)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:794-934](imperative/src/impl/interpreter/interpreter_impl.cpp:794-934)

## Execution Flow

The execution flow in MegEngine's runtime system follows a specific path from the user's operation request to device execution and result retrieval.

### Operation Execution Process

When an operation is requested through the `apply_op` method, it goes through several stages of processing:

```mermaid
flowchart TD
    Start["User calls apply_op"] --> Lock["Acquire mutex lock"]
    Lock --> ValidateInputs["Validate input handles"]
    ValidateInputs --> CollectInputs["Collect input tensors and descriptors"]
    CollectInputs --> InferOutputs["Infer output tensor shapes"]
    InferOutputs --> CreateOutputs["Create output tensors"]
    CreateOutputs --> DispatchMode["Choose dispatch mode\n(DEFAULT_CPU or KERNEL)"]
    
    DispatchMode -->|DEFAULT_CPU| HostExec["Execute on CPU with host data"]
    DispatchMode -->|KERNEL| KernelExec["Execute on device with kernel"]
    
    HostExec --> ReturnResult["Return output handles"]
    KernelExec --> ReturnResult
    
    ReturnResult --> SyncCheck["Check if sync needed\n(based on async_level)"]
    SyncCheck -->|async_level=0| SyncAndCheck["Sync and check for errors"]
    SyncCheck -->|async_level>0| EndAsync["Return immediately"]
    
    SyncAndCheck --> End["End"]
    EndAsync --> End
```

Sources:
- [imperative/src/impl/interpreter/interpreter_impl.cpp:430-485](imperative/src/impl/interpreter/interpreter_impl.cpp:430-485)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:352-428](imperative/src/impl/interpreter/interpreter_impl.cpp:352-428)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:256-351](imperative/src/impl/interpreter/interpreter_impl.cpp:256-351)

### Tensor Lifecycle Management

Each tensor in the runtime system is represented by a `TensorInfo` object that tracks its state and properties:

```mermaid
stateDiagram-v2
    [*] --> Allocated: Channel::put()
    Allocated --> Produced: Compute completed
    Produced --> Dropped: Channel::drop()
    Dropped --> Produced: Regenerated
    Produced --> [*]: Channel::del()
    Dropped --> [*]: Channel::del()
```

Sources:
- [imperative/src/impl/interpreter/tensor_info.h:1-238](imperative/src/impl/interpreter/tensor_info.h:1-238)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:137-206](imperative/src/impl/interpreter/interpreter_impl.cpp:137-206)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:627-769](imperative/src/impl/interpreter/interpreter_impl.cpp:627-769)

## Asynchronous Execution Levels

MegEngine's Runtime System supports different levels of asynchronous execution, controlled by the `async_level` option. This determines how errors are propagated and when operations are synchronized.

| Async Level | Error Handling | Synchronization | Use Case |
|-------------|----------------|-----------------|----------|
| 0 | Both device and user errors are synchronous | Synchronizes after each operation | Debugging and step-by-step execution |
| 1 | User errors are synchronous, device errors are asynchronous | Synchronizes for shape inference errors | Balance between responsiveness and user error detection |
| 2 | Both device and user errors are asynchronous | No synchronization until explicitly requested | Maximum performance for production |

Sources:
- [imperative/src/impl/interpreter/option_manager.h:14-71](imperative/src/impl/interpreter/option_manager.h:14-71)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:164-177](imperative/src/impl/interpreter/interpreter_impl.cpp:164-177)
- [imperative/python/test/unit/core/test_interpreter.py:13-41](imperative/python/test/unit/core/test_interpreter.py:13-41)

## Memory Management and DTR

One of the key features of MegEngine's Runtime System is its sophisticated memory management, including the Dynamic Tensor Release (DTR) system that helps optimize memory usage during execution.

### Memory Allocation Strategies

The runtime system uses different memory allocation strategies depending on the context:

```mermaid
flowchart TD
    TensorCreation["Tensor Creation"] --> CheckFlags["Check tensor flags"]
    CheckFlags -->|RT_FORCE_DYNAMIC_MEM_ALLOC| DynamicAlloc["Dynamic Memory Allocation"]
    CheckFlags -->|NO_SYS_STATIC_MEM_ALLOC| DynamicAlloc
    CheckFlags -->|Default| StaticAlloc["Static Memory Allocation"]
    
    DynamicAlloc --> AllocCheck["Check if allocation succeeds"]
    StaticAlloc --> AllocCheck
    
    AllocCheck -->|Success| Return["Return allocated tensor"]
    AllocCheck -->|Failure with enable_var_mem_defragment| Defragment["Perform memory defragmentation"]
    Defragment --> RetryAlloc["Retry allocation"]
    
    RetryAlloc -->|Success| Return
    RetryAlloc -->|Failure| ThrowError["Throw MemAllocError"]
```

Sources:
- [src/core/impl/graph/var_node_mem_mgr.cpp:1-620](src/core/impl/graph/var_node_mem_mgr.cpp:1-620)
- [src/core/impl/graph/var_node_mem_mgr.h:1-100](src/core/impl/graph/var_node_mem_mgr.h:1-100)

### Dynamic Tensor Release (DTR)

The DTR system optimizes memory usage by automatically releasing tensor memory that is not currently needed and regenerating it when required:

```mermaid
flowchart TD
    Start["Execute operation"] --> MemCheck["Check memory usage"]
    MemCheck -->|Below threshold| Continue["Continue execution"]
    MemCheck -->|Above threshold| FindCandidate["Find best eviction candidate"]
    
    FindCandidate --> EvalTensors["Evaluate tensors based on:\n- Size\n- Recomputation cost\n- Time since last use"]
    EvalTensors --> EvictTensor["Evict tensor by dropping"]
    EvictTensor --> UpdateDSU["Update disjoint-set union tracking"]
    
    UpdateDSU --> ReCheck["Re-check memory usage"]
    ReCheck -->|Still above threshold| FindCandidate
    ReCheck -->|Below threshold| Continue
    
    Continue --> TensorUse["Need to use a tensor"]
    TensorUse --> CheckEvicted["Check if tensor was evicted"]
    CheckEvicted -->|Not evicted| UseDirectly["Use tensor directly"]
    CheckEvicted -->|Evicted| Regenerate["Regenerate tensor by\nre-executing producer op"]
    
    Regenerate --> UseDirectly
```

Sources:
- [imperative/src/impl/interpreter/interpreter_impl.h:197-310](imperative/src/impl/interpreter/interpreter_impl.h:197-310)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:622-685](imperative/src/impl/interpreter/interpreter_impl.cpp:622-685)
- [imperative/src/impl/interpreter/interpreter_impl.cpp:772-810](imperative/src/impl/interpreter/interpreter_impl.cpp:772-810)
- [imperative/python/test/integration/test_dtr.py:93-166](imperative/python/test/integration/test_dtr.py:93-166)

## Profiling and Performance Monitoring

The Runtime System includes a comprehensive profiling subsystem that allows developers to analyze execution performance, memory usage, and operation flow.

### Profiler Architecture

The profiler system records events throughout the execution process and can generate various visualizations of the collected data:

```mermaid
flowchart TD
    API["Python API\nProfiler class"] --> StartProfile["start_profile()"]
    API --> StopProfile["stop_profile()"]
    
    StartProfile --> RecordEvents["Record profile events"]
    RecordEvents --> OpDispatch["Operation dispatch"]
    RecordEvents --> KernelLaunch["Kernel launch"]
    RecordEvents --> TensorCreate["Tensor creation"]
    RecordEvents --> TensorRelease["Tensor release"]
    
    StopProfile --> CollectData["Collect profile data"]
    CollectData --> ChromeTimeline["Chrome Timeline format"]
    CollectData --> MemoryFlow["Memory flow visualization"]
    
    ChromeTimeline --> FileOutput["Write to file"]
    MemoryFlow --> FileOutput
```

Sources:
- [imperative/src/include/megbrain/imperative/profiler.h:1-219](imperative/src/include/megbrain/imperative/profiler.h:1-219)
- [imperative/src/impl/profiler.cpp:1-87](imperative/src/impl/profiler.cpp:1-87)
- [imperative/src/impl/profiler/chrome_timeline.cpp:1-400](imperative/src/impl/profiler/chrome_timeline.cpp:1-400)
- [imperative/python/megengine/utils/profiler.py:1-100](imperative/python/megengine/utils/profiler.py:1-100)

### Event System

The profiler tracks various events during execution to provide a comprehensive view of the runtime system's behavior:

| Event Type | Description | Information Captured |
|------------|-------------|----------------------|
| OpDispatch | Operation dispatch to execution engine | Operation name, parameters, inputs, outputs |
| OpExecute | Actual execution of an operation | Execution time, device |
| KernelLaunch | Launch of device kernel | Device, kernel parameters |
| TensorProduce | Tensor creation | Size, shape, data type, device |
| TensorRelease | Tensor memory release | Tensor ID, lifetime |
| TensorGetProp | Property access for tensor | Property type (shape, dtype, etc.) |
| ScopeEvent | Execution scope tracking | Scope name, nesting level |

Sources:
- [imperative/src/impl/profiler/events.h:1-350](imperative/src/impl/profiler/events.h:1-350)
- [imperative/src/impl/profiler/states.h:1-100](imperative/src/impl/profiler/states.h:1-100)

## Integration with Computing Graph

While this document focuses on the Runtime System, it's important to understand how it integrates with the Computing Graph system for static graph execution.

### Bridging Imperative and Graph Execution

MegEngine supports both imperative execution (via the Interpreter) and graph-based execution (via ComputingGraph):

```mermaid
flowchart LR
    User["User Code"] --> ImperativeMode["Imperative Mode\n(Interpreter)"]
    User --> GraphMode["Graph Mode\n(ComputingGraph)"]
    
    ImperativeMode --> InterpreterChannel["Interpreter Channel"]
    InterpreterChannel --> CommandExecution["Command Execution"]
    
    GraphMode --> CompileGraph["Compile Graph"]
    CompileGraph --> AsyncExecutable["AsyncExecutable"]
    AsyncExecutable --> GraphExecution["Graph Execution"]
    
    CommandExecution --> DeviceExecution["Device Execution\n(CPU/GPU/etc.)"]
    GraphExecution --> DeviceExecution
    
    subgraph "Runtime System"
        InterpreterChannel
        CommandExecution
        CompileGraph
        AsyncExecutable
        GraphExecution
        DeviceExecution
    end
```

Sources:
- [src/core/include/megbrain/graph/cg.h:166-664](src/core/include/megbrain/graph/cg.h:166-664)
- [src/core/impl/graph/cg_impl.cpp:1-200](src/core/impl/graph/cg_impl.cpp:1-200)

### Computing Graph and AsyncExecutable

The ComputingGraph system compiles a graph of operations into an AsyncExecutable that can be executed by the runtime system:

1. Graph Construction: Users build a graph by adding operators and tensors
2. Compilation: The graph is compiled into an executable form
3. Execution: The AsyncExecutable runs the compiled graph
4. Memory Management: The same memory management strategies (including DTR) can be applied to graph execution

The AsyncExecutable interfaces with the same underlying execution and memory management systems as the imperative mode, providing a unified runtime environment.

Sources:
- [src/core/include/megbrain/graph/cg.h:166-230](src/core/include/megbrain/graph/cg.h:166-230)
- [src/core/impl/graph/cg_impl.cpp:430-708](src/core/impl/graph/cg_impl.cpp:430-708)

---

