<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · extra page CPU Runtime and Thread Pool · fetched 2026-11-17 -->

# CPU Runtime and Thread Pool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/backend/cpu/CPUBackend.cpp](source/backend/cpu/CPUBackend.cpp)
- [source/backend/cpu/CPUBackend.hpp](source/backend/cpu/CPUBackend.hpp)
- [source/backend/cpu/CPUBinary.cpp](source/backend/cpu/CPUBinary.cpp)
- [source/backend/cpu/CPUBinary.hpp](source/backend/cpu/CPUBinary.hpp)
- [source/backend/cpu/CPUMatMul.cpp](source/backend/cpu/CPUMatMul.cpp)
- [source/backend/cpu/CPUMatMul.hpp](source/backend/cpu/CPUMatMul.hpp)
- [source/backend/cpu/CPURaster.cpp](source/backend/cpu/CPURaster.cpp)
- [source/backend/cpu/CPURaster.hpp](source/backend/cpu/CPURaster.hpp)
- [source/backend/cpu/CPURuntime.cpp](source/backend/cpu/CPURuntime.cpp)
- [source/backend/cpu/CPURuntime.hpp](source/backend/cpu/CPURuntime.hpp)
- [source/backend/cpu/ThreadPool.cpp](source/backend/cpu/ThreadPool.cpp)
- [source/backend/cpu/ThreadPool.hpp](source/backend/cpu/ThreadPool.hpp)
- [source/backend/cpu/riscv/rvv/MNNGemmInt8AddBiasScale_16x4_Unit_RVV.cpp](source/backend/cpu/riscv/rvv/MNNGemmInt8AddBiasScale_16x4_Unit_RVV.cpp)
- [source/backend/cpu/x86_x64/avx512/FunctionSummary.hpp](source/backend/cpu/x86_x64/avx512/FunctionSummary.hpp)
- [source/core/Concurrency.h](source/core/Concurrency.h)
- [test/core/ThreadPoolTest.cpp](test/core/ThreadPoolTest.cpp)
- [test/speed/MatMulSpeed.cpp](test/speed/MatMulSpeed.cpp)

</details>



This document describes MNN's CPU runtime infrastructure and thread pool management system. It covers how MNN coordinates parallel execution across multiple CPU cores, manages thread lifecycles, binds threads to specific CPU cores, and divides computational work among worker threads.

For information about CPU-specific SIMD optimizations and instruction sets, see [ARM Optimizations and KleidiAI Integration](#3.1.2) and [x86/x64 Optimizations](#3.1.3). For operator implementations that utilize this threading infrastructure, see [Convolution and Matrix Multiplication](#3.1.4).

## System Architecture

The CPU runtime and threading system consists of three primary components: `CPURuntime` for resource management and configuration, `ThreadPool` for work-stealing parallel execution, and concurrency macros that provide unified interfaces for multi-threading.

### Code Entity Mapping

The following diagram bridges the conceptual architecture to specific classes and files within the MNN codebase.

```mermaid
graph TB
    subgraph "Core Runtime (source/backend/cpu/CPURuntime.hpp)"
        CPURuntime["CPURuntime class<br/>source/backend/cpu/CPUBackend.hpp:27-82"]
        MNNCPUInfo["MNNCPUInfo struct<br/>source/backend/cpu/CPURuntime.hpp:19-35"]
        CPUGroup["CPUGroup struct<br/>source/backend/cpu/CPURuntime.hpp:14-18"]
    end
    
    subgraph "Thread Management (source/backend/cpu/ThreadPool.hpp)"
        ThreadPool["ThreadPool class<br/>source/backend/cpu/ThreadPool.hpp:21-55"]
        TASK["TASK typedef<br/>source/backend/cpu/ThreadPool.hpp:23"]
        mWorkers["mWorkers (std::vector&lt;std::thread&gt;)<br/>source/backend/cpu/ThreadPool.hpp:45"]
    end
    
    subgraph "Backend Integration (source/backend/cpu/CPUBackend.hpp)"
        CPUBackend["CPUBackend class<br/>source/backend/cpu/CPUBackend.hpp:106-206"]
        DynamicAllocator["DynamicAllocator struct<br/>source/backend/cpu/CPUBackend.hpp:29-34"]
    end
    
    subgraph "Concurrency Primitives (source/core/Concurrency.h)"
        MNN_CONCURRENCY_BEGIN["MNN_CONCURRENCY_BEGIN macro<br/>source/core/Concurrency.h:27-32"]
        MNN_CONCURRENCY_ENQUEUE["MNN_CONCURRENCY_ENQUEUE macro<br/>source/core/Concurrency.h:37"]
    end
    
    CPUBackend --> CPURuntime
    CPURuntime --> ThreadPool
    ThreadPool --> mWorkers
    CPUBackend --> MNN_CONCURRENCY_BEGIN
    MNN_CONCURRENCY_BEGIN --> TASK
    TASK --> ThreadPool
```

Sources: [source/backend/cpu/CPUBackend.hpp:27-82](), [source/backend/cpu/CPUBackend.hpp:106-206](), [source/backend/cpu/ThreadPool.hpp:21-55](), [source/core/Concurrency.h:1-79](), [source/backend/cpu/CPURuntime.hpp:14-35]()

## CPURuntime Class

`CPURuntime` is the central resource manager for CPU execution. It manages thread pools, memory allocators, CPU affinity settings, and runtime configuration.

### Key Responsibilities

| Responsibility | Implementation | Location |
|---------------|----------------|----------|
| Thread pool initialization | `_resetThreadPool()` | [source/backend/cpu/CPUBackend.cpp:115-125]() |
| CPU core binding | `_bindCPUCore()` | [source/backend/cpu/CPUBackend.cpp:81-114]() |
| CPU ID validation | `_validateCpuIds()` | [source/backend/cpu/CPUBackend.cpp:126-205]() |
| Runtime Status Query | `onGetRuntimeStatus()` | [source/backend/cpu/CPUBackend.cpp:312-320]() |
| Memory allocation | Static and dynamic allocators | [source/backend/cpu/CPUBackend.cpp:223-243]() |

### Configuration Parameters

```mermaid
graph LR
    subgraph "CPURuntime Configuration"
        ThreadNumber["mThreadNumber<br/>Worker thread count<br/>1 to MAX_THREAD_NUMBER"]
        CpuIds["mCpuIds<br/>CPU core IDs<br/>std::vector&lt;int&gt;"]
        CpuMask["mCpuMask<br/>CPU affinity mask<br/>unsigned long"]
        
        Power["mPower<br/>BackendConfig::Power_Low/Normal/High"]
        Memory["mMemory<br/>BackendConfig::Memory_Low/Normal/High"]
        Precision["mPrecision<br/>BackendConfig::Precision_Normal/Low/Low_BF16"]
    end
    
    ThreadNumber --> Validation["Clamped: 1 to 32<br/>source/backend/cpu/CPUBackend.cpp:33"]
    CpuIds --> CpuMask
    CpuIds --> Validation2["_validateCpuIds()<br/>Ensures same CPU cluster"]
    
    Power --> CpuSelection["CPU Core Selection<br/>Low: Little cores<br/>High: Big cores"]
```

Sources: [source/backend/cpu/CPUBackend.cpp:206-220](), [source/backend/cpu/CPUBackend.cpp:222-243](), [source/backend/cpu/CPUBackend.hpp:58-75]()

## ThreadPool Implementation

`ThreadPool` provides work-stealing parallel execution with dynamic task distribution. The implementation is conditionally compiled when `MNN_USE_THREAD_POOL` is defined.

### Thread Pool Architecture

```mermaid
graph TB
    subgraph "ThreadPool State"
        Inactive["Inactive State<br/>mActiveCount = 0<br/>Workers sleeping"]
        Active["Active State<br/>mActiveCount > 0<br/>Workers polling tasks"]
        Shutdown["Shutdown State<br/>mStop = true<br/>Workers exiting"]
    end
    
    subgraph "Task Management"
        TaskSlot0["Task Slot 0<br/>mTasks[0]<br/>mTaskAvailable[0]"]
        TaskSlot1["Task Slot 1<br/>mTasks[1]<br/>mTaskAvailable[1]"]
        AtomicFlags["Atomic Flags<br/>Per-thread completion"]
    end
    
    subgraph "Worker Threads"
        MainThread["Main Thread<br/>Thread 0<br/>Executes task.first(0)"]
        Worker1["Worker Thread 1<br/>Polls atomic flags"]
        Worker2["Worker Thread 2<br/>Polls atomic flags"]
        WorkerN["Worker Thread N"]
    end
    
    Inactive -->|"active()"| Active
    Active -->|"deactive()"| Inactive
    Active -->|"mStop=true"| Shutdown
    
    Active --> TaskSlot0
    Active --> TaskSlot1
    
    TaskSlot0 --> AtomicFlags
    TaskSlot1 --> AtomicFlags
    
    AtomicFlags --> MainThread
    AtomicFlags --> Worker1
    AtomicFlags --> Worker2
    AtomicFlags --> WorkerN
```

Sources: [source/backend/cpu/ThreadPool.hpp:21-55](), [source/backend/cpu/ThreadPool.cpp:45-90]()

### Task Execution Flow

The `enqueue` and `enqueueInternal` methods handle task distribution. If the work size exceeds the thread count, tasks are distributed in a round-robin fashion using `v += mNumberThread`.

```cpp
// From source/backend/cpu/ThreadPool.cpp:141-149
if (workSize > mNumberThread) {
    tmpTask = new TASK;
    *tmpTask = std::make_pair([workSize, &task, this](int tId) {
        for (int v = tId; v < workSize; v += mNumberThread) {
            task.first(v);
        }
    }, mNumberThread);
    mTasks[index].first = tmpTask;
    workSize = mNumberThread;
}
```

Sources: [source/backend/cpu/ThreadPool.cpp:121-174]()

## CPU Affinity and Core Binding

MNN binds threads to specific CPU cores to maximize cache locality and prevent thread migration. The binding system validates CPU IDs and ensures all threads use cores from the same cluster.

### Core Binding Implementation

Binding occurs in `_bindCPUCore()` using platform-specific APIs. On Linux-based systems, this uses `syscall(__NR_sched_setaffinity, pid, sizeof(mask), &mask)`.

| Function | Purpose | Location |
|----------|---------|----------|
| `MNNGetCurrentPid()` | Gets the current thread ID (TID) via `gettid` or `syscall` | [source/backend/cpu/CPURuntime.cpp:79-94]() |
| `MNNSetSchedAffinity()` | Sets the CPU affinity mask for a specific PID | [source/backend/cpu/CPURuntime.cpp:136-160]() |
| `MNNGetCPUMask()` | Converts a list of CPU IDs into a bitmask | [source/backend/cpu/CPURuntime.cpp:162-179]() |

Sources: [source/backend/cpu/CPURuntime.cpp:79-179](), [source/backend/cpu/CPUBackend.cpp:81-114]()

## Concurrency Patterns

MNN provides unified concurrency macros that abstract different threading backends (ThreadPool, OpenMP, Grand Central Dispatch).

### Concurrency Macro Implementations

The `MNN_CONCURRENCY_BEGIN` macro allows developers to write parallel loops without worrying about the underlying backend.

```cpp
// From source/core/Concurrency.h:27-37
#define MNN_CONCURRENCY_BEGIN(__iter__, __num__)       \
    {                                                  \
        std::pair<std::function<void(int)>, int> task; \
        task.second = __num__;                         \
        task.first  = [&](int __iter__) {

#define MNN_CONCURRENCY_END()                          \
        };                                             \
        auto cpuBn = (CPUBackend*)backend();           \
        cpuBn->enqueue(task);                          \
    }
```

Sources: [source/core/Concurrency.h:14-78]()

## Work Division Strategies

`CPUBackend` implements sophisticated work division algorithms that account for heterogeneous CPU clusters (big.LITTLE architectures).

### Weighted Division Algorithm

The `computeDivideSizes` function calculates chunk boundaries for threads based on their relative compute power.

```mermaid
graph TD
    Start["computeDivideSizes(size, dst, avgDiv)"]
    
    CheckGroups{"mGroupWithComputeRate.size <= 1<br/>OR<br/>avgDiv < mComputeI?"}
    
    AvgDivide["Average Division<br/>length = UP_DIV(size, mThreadNumber)<br/>Equal chunks per thread"]
    
    WeightedDivide["Weighted Division<br/>Based on compute rates"]
    
    LoopGroups["For each CPU group:<br/>currentGroupTotal = size * group.rate<br/>length = UP_DIV(total, group.threads)"]
    
    FillArray["Fill dst[] with cumulative positions"]
    
    End["Return"]
    
    Start --> CheckGroups
    CheckGroups -->|"Yes"| AvgDivide
    CheckGroups -->|"No"| WeightedDivide
    
    AvgDivide --> FillArray
    WeightedDivide --> LoopGroups
    LoopGroups --> FillArray
    FillArray --> End
```

Sources: [source/backend/cpu/CPUBackend.cpp:54-79]()

## Integration with Operations

CPU operations utilize the thread management infrastructure through well-defined patterns. For example, `CPUBinary` and `CPUMatMul` calculate the required thread count based on output tensor size.

### Workload Threshold

Operations check workload size against a constant threshold defined in `Concurrency.h`.

```cpp
// From source/core/Concurrency.h:12
#define LAUNCH_MULTI_THREADS_WORKLOAD 1e+5  // 100,000 operations

// Usage in CPUBinary from source/backend/cpu/CPUBinary.cpp:41-47
const int threads = static_cast<CPUBackend*>(backend())->threadNumber();
if (static_cast<CPUBackend*>(backend())->getTensorSize(outputs[0], false) < LAUNCH_MULTI_THREADS_WORKLOAD) {
    mThreadNum = 1;  // Serial execution
} else {
    mThreadNum = threads;  // Parallel execution
}
```

Sources: [source/core/Concurrency.h:12](), [source/backend/cpu/CPUBinary.cpp:40-47](), [source/backend/cpu/CPUMatMul.cpp:30-60]()

## KleidiAI and SME2 Integration

Modern CPU features like ARM SME2 are integrated into the runtime and convolution factories.

| Feature | Configuration Option | Impact |
|---------|----------------------|--------|
| KleidiAI | `MNN_KLEIDIAI` | Enables optimized kernels for Int4/Int8 on ARM |
| SME2 | `MNN_SME2` | Enables ARM Scalable Matrix Extension 2 support |
| Division Ratio | `RuntimeHint::divisionRatio` | Controls workload balance between SME and NEON cores |

Sources: [source/backend/cpu/CPUBackend.cpp:206-220](), [source/backend/cpu/CPURuntime.hpp:24]()

---

