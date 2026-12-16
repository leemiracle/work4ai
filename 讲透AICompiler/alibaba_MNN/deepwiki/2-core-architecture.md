<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · page 2 Core Architecture · fetched 2026-11-17 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rd_party/flatbuffers/CMakeLists.txt](3rd_party/flatbuffers/CMakeLists.txt)
- [CMakeLists.txt](CMakeLists.txt)
- [benchmark/benchmark.cpp](benchmark/benchmark.cpp)
- [include/MNN/Interpreter.hpp](include/MNN/Interpreter.hpp)
- [project/android/updateTest.sh](project/android/updateTest.sh)
- [source/backend/arm82/CMakeLists.txt](source/backend/arm82/CMakeLists.txt)
- [source/backend/cpu/arm/CMakeLists.txt](source/backend/cpu/arm/CMakeLists.txt)
- [source/backend/cpu/compute/ConvolutionFloatFactory.cpp](source/backend/cpu/compute/ConvolutionFloatFactory.cpp)
- [source/backend/cpu/compute/WinogradOptFunction.cpp](source/backend/cpu/compute/WinogradOptFunction.cpp)
- [source/backend/opencl/execution/cl/conv_2d.cl](source/backend/opencl/execution/cl/conv_2d.cl)
- [source/backend/opencl/execution/cl/depthwise_conv2d.cl](source/backend/opencl/execution/cl/depthwise_conv2d.cl)
- [source/backend/opencl/execution/cl/softmax.cl](source/backend/opencl/execution/cl/softmax.cl)
- [source/core/Backend.hpp](source/core/Backend.hpp)
- [source/core/FileLoader.cpp](source/core/FileLoader.cpp)
- [source/core/FileLoader.hpp](source/core/FileLoader.hpp)
- [source/core/Interpreter.cpp](source/core/Interpreter.cpp)
- [source/core/Pipeline.cpp](source/core/Pipeline.cpp)
- [source/core/Pipeline.hpp](source/core/Pipeline.hpp)
- [source/core/Schedule.cpp](source/core/Schedule.cpp)
- [source/core/Schedule.hpp](source/core/Schedule.hpp)
- [source/core/Session.cpp](source/core/Session.cpp)
- [source/core/Session.hpp](source/core/Session.hpp)
- [source/core/WrapExecution.hpp](source/core/WrapExecution.hpp)
- [source/math/WingoradGenerater.cpp](source/math/WingoradGenerater.cpp)
- [test/expr/MemoryIncrease.cpp](test/expr/MemoryIncrease.cpp)
- [tools/cpp/MNNV2Basic.cpp](tools/cpp/MNNV2Basic.cpp)
- [tools/cpp/timeProfile.cpp](tools/cpp/timeProfile.cpp)

</details>



This page provides a detailed examination of MNN's core architecture, focusing on the fundamental abstractions that enable cross-platform neural network inference. It covers the backend abstraction layer, memory management strategies, and the execution lifecycle that form the foundation of MNN's runtime system.

For details, see [Backend System and Runtime](#2.1), [Tensor Management and Memory Allocation](#2.2), and [Express API and Computation Graphs](#2.3).

---

## Architecture Overview

MNN's core architecture separates concerns into three primary layers: **Runtime**, **Backend**, and **Execution**. The `Interpreter` acts as the primary entry point [include/MNN/Interpreter.hpp:106-121](), managing `Session` objects [source/core/Session.cpp:157-175]() that orchestrate these layers.

MNN uses a "Frontend-Backend" separation where the frontend handles graph construction and geometry decomposition, while the backend handles hardware-specific kernel execution and memory allocation [source/core/Backend.hpp:89-111]().

### System Component Map

```mermaid
graph TB
    subgraph "Interface Layer"
        Interpreter["Interpreter<br/>createFromFile()<br/>createSession()"]
        Session["Session<br/>runSession()<br/>resizeSession()"]
    end

    subgraph "Runtime Layer"
        Runtime["Runtime (abstract)<br/>onCreate()<br/>onGetCompilerType()"]
        RuntimeHint["RuntimeHint<br/>memoryAllocatorType<br/>attentionOption"]
    end
    
    subgraph "Backend Layer"
        Backend["Backend (abstract)<br/>onAcquireBuffer()<br/>onCreate()<br/>onExecuteBegin()"]
        CPUBackend["CPUBackend<br/>(implements Backend)"]
    end
    
    subgraph "Execution Layer"
        Pipeline["Pipeline<br/>Schedule::PipelineInfo"]
        Execution["Execution (abstract)<br/>onResize()<br/>onExecute()"]
        OpResizeCache["OpResizeCache<br/>match()<br/>insert()"]
    end
    
    Interpreter --> Session
    Session --> Runtime
    Session --> Pipeline
    Pipeline --> Backend
    Pipeline --> Execution
    Runtime --> Backend
    Execution --> OpResizeCache
```

**Sources:** [source/core/Interpreter.cpp:90-141](), [source/core/Session.hpp:9-30](), [source/core/Backend.hpp:26-87](), [source/core/Schedule.hpp:30-109]()

---

## Backend System and Runtime

The `Runtime` class manages device-level resources that persist across multiple model sessions. It is responsible for creating `Backend` instances and managing global state like thread pools for CPU execution [source/core/Session.cpp:22-53]().

### Runtime Management
A `Runtime` is created via a `RuntimeFactory` and provides a `RuntimeHint` to configure hardware-specific behavior, such as:
- **Memory Allocation Type**: Defer vs Eager [source/core/Backend.hpp:30]().
- **Hardware Acceleration**: Enabling ARM SME2 or KleidiAI integration [source/core/Backend.hpp:69-75]().
- **KV Cache Limits**: Specifically for LLM inference [source/core/Backend.hpp:48-52]().

### Backend Abstraction
The `Backend` interface abstracts hardware implementation details. Each session can involve multiple backends (e.g., a GPU backend for execution and a CPU backend as a fallback) [source/core/Session.cpp:33-52]().

For details, see [Backend System and Runtime](#2.1).

**Sources:** [source/core/Backend.hpp:26-87](), [source/core/Session.cpp:22-53](), [source/core/Session.cpp:71-127]()

---

## Tensor Management and Memory Allocation

MNN uses the `Tensor` class to represent data, supported by `InsideDescribe` for internal metadata. The framework employs sophisticated memory reuse strategies to minimize the memory footprint during inference.

### Memory Storage Types
Backends manage memory based on the `StorageType` requested:
- `STATIC`: For persistent model weights [source/core/Backend.hpp:121]().
- `DYNAMIC`: Reusable memory for activation tensors [source/core/Backend.hpp:123-128]().
- `DYNAMIC_SEPERATE`: Non-reusable memory that persists until the backend is cleared [source/core/Backend.hpp:135]().

### Memory Allocation Strategies
The `Pipeline` determines the lifecycle of each tensor. Tensors are allocated using `onAcquireBuffer` and released via `onReleaseBuffer` [source/core/Backend.hpp:196-204](). MNN supports advanced features like `mmap` for low-memory weight loading [source/core/Backend.hpp:62-63]().

For details, see [Tensor Management and Memory Allocation](#2.2).

**Sources:** [source/core/Backend.hpp:114-138](), [source/core/Pipeline.cpp:65-113](), [source/core/Session.cpp:103-108]()

---

## Execution Model and Computation Graphs

The execution lifecycle in MNN follows a structured pipeline: **Schedule**, **Resize**, and **Execute**.

### Pipeline Execution Flow

```mermaid
sequenceDiagram
    participant I as Interpreter
    participant S as Session
    participant P as Pipeline
    participant B as Backend
    participant E as Execution

    I->>S: createSession(ScheduleConfig)
    S->>P: createPipeline()
    P->>B: onCreate(Op)
    B-->>E: return Execution*
    I->>S: runSession()
    S->>B: onExecuteBegin()
    S->>E: onExecute()
    S->>B: onExecuteEnd()
```

### Key Execution Components
- **Schedule**: Analyzes the model graph to determine the execution order and backend assignments [source/core/Schedule.cpp:162-187]().
- **Geometry Stage**: (Optional) Decomposes complex ops into basic primitives to simplify backend implementation [source/core/Pipeline.cpp:169-173]().
- **OpResizeCache**: Optimizes performance for dynamic shapes by caching resize results if input dimensions match previous runs [source/core/Schedule.cpp:39-78]().

### Express API
The MNN Express framework provides a higher-level C++ API for dynamic computation graphs, utilizing `VARP` (Variable Pointer) and `Module` abstractions for flexible model building and training.

For details, see [Express API and Computation Graphs](#2.3).

**Sources:** [source/core/Pipeline.cpp:129-166](), [source/core/Schedule.cpp:162-187](), [source/core/Schedule.hpp:30-109](), [include/MNN/Interpreter.hpp:23-68]()

---

## Core Components Summary

| Component | File Path | Role |
|-----------|-----------|------|
| `Interpreter` | [include/MNN/Interpreter.hpp]() | Primary API for model loading and session management. |
| `Session` | [source/core/Session.cpp]() | Orchestrates the execution of a model within a specific context. |
| `Backend` | [source/core/Backend.hpp]() | Abstract interface for hardware-specific execution and memory. |
| `Runtime` | [source/core/Backend.hpp]() | Manages shared resources and creates Backend instances. |
| `Pipeline` | [source/core/Pipeline.cpp]() | Manages the sequence of operator executions. |
| `Schedule` | [source/core/Schedule.cpp]() | Handles graph analysis and backend dispatching. |

**Sources:** [include/MNN/Interpreter.hpp:106-121](), [source/core/Session.cpp:157-175](), [source/core/Backend.hpp:89-111](), [source/core/Pipeline.cpp:168-183]()

---

