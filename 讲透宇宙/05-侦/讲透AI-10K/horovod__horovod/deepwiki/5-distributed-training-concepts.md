<!-- source: DeepWiki mcp.deepwiki.com · repo horovod/horovod · page 5 Distributed Training Concepts · fetched 2026-11-19 -->

# Distributed Training Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [horovod/__init__.py](horovod/__init__.py)
- [horovod/common/common.h](horovod/common/common.h)
- [horovod/common/operations.cc](horovod/common/operations.cc)
- [horovod/common/operations.h](horovod/common/operations.h)
- [horovod/tensorflow/mpi_ops.cc](horovod/tensorflow/mpi_ops.cc)
- [horovod/torch/mpi_ops_v2.cc](horovod/torch/mpi_ops_v2.cc)
- [test/parallel/test_torch.py](test/parallel/test_torch.py)

</details>



## Purpose and Scope

This page introduces the core distributed training concepts in Horovod, focusing on how multiple processes coordinate and communicate during training. It covers the fundamental collective operations, process organization, and synchronization mechanisms that enable efficient distributed deep learning.

For detailed information about specific collective operations (allreduce, allgather, etc.), see [Collective Operations](#5.1). For information about process sets and subset communication, see [Process Sets](#5.2). For gradient aggregation strategies, see [Gradient Aggregation](#5.3).

## Collective Operations

Horovod implements distributed training through **collective operations** - coordinated communication patterns where multiple processes exchange data. These operations are the building blocks of data-parallel training, where each process computes gradients on a different batch and then combines results.

The five core collective operations are:

| Operation | Purpose | Input/Output |
|-----------|---------|--------------|
| **Allreduce** | Combine tensors from all ranks using a reduction operation | All ranks provide input tensor → All ranks receive combined result |
| **Allgather** | Concatenate tensors from all ranks | All ranks provide input tensor → All ranks receive concatenated result |
| **Broadcast** | Send tensor from one rank to all others | Root rank provides input → All ranks receive copy |
| **Reducescatter** | Reduce then distribute chunks to different ranks | All ranks provide input → Each rank receives one chunk of reduced result |
| **Alltoall** | Exchange different data between all rank pairs | All ranks provide split input → All ranks receive combined chunks |

### Collective Operations Architecture

```mermaid
graph TB
    subgraph "Framework Layer"
        TF["TensorFlow API<br/>hvd.allreduce()"]
        PT["PyTorch API<br/>hvd.allreduce()"]
    end
    
    subgraph "Enqueue Layer"
        EnqueueAllreduce["EnqueueTensorAllreduce()<br/>operations.cc:185"]
        EnqueueAllgather["EnqueueTensorAllgather()<br/>operations.cc:208"]
        EnqueueBroadcast["EnqueueTensorBroadcast()<br/>operations.cc:223"]
        EnqueueReducescatter["EnqueueTensorReducescatter()<br/>operations.cc:239"]
        EnqueueAlltoall["EnqueueTensorAlltoall()<br/>operations.cc:231"]
    end
    
    subgraph "Tensor Queue"
        TensorTable["TensorTable<br/>std::unordered_map<br/>common.h:397"]
        TensorTableEntry["TensorTableEntry<br/>tensor_name<br/>context<br/>tensor<br/>output<br/>callback<br/>common.h:360"]
    end
    
    subgraph "Operation Manager"
        OpManager["OperationManager<br/>operations.cc:144"]
        PerformOperation["PerformOperation()<br/>operations.cc:277"]
    end
    
    subgraph "Backend Selection"
        NCCLOps["NCCLAllreduce<br/>NCCLAllgather<br/>NCCLBroadcast"]
        MPIOps["MPIAllreduce<br/>MPIAllgather<br/>MPIBroadcast"]
        GlooOps["GlooAllreduce<br/>GlooAllgather<br/>GlooBroadcast"]
    end
    
    TF --> EnqueueAllreduce
    PT --> EnqueueAllreduce
    TF --> EnqueueAllgather
    PT --> EnqueueAllgather
    
    EnqueueAllreduce --> TensorTable
    EnqueueAllgather --> TensorTable
    EnqueueBroadcast --> TensorTable
    EnqueueReducescatter --> TensorTable
    EnqueueAlltoall --> TensorTable
    
    TensorTable --> TensorTableEntry
    TensorTableEntry --> OpManager
    OpManager --> PerformOperation
    
    PerformOperation --> NCCLOps
    PerformOperation --> MPIOps
    PerformOperation --> GlooOps
```

**Sources:** [horovod/common/operations.h:185-264](), [horovod/common/operations.cc:146-273](), [horovod/common/common.h:360-397]()

## Reduction Operations

Allreduce and reducescatter operations support different **reduction operations** that determine how tensors are combined:

```mermaid
graph LR
    subgraph "ReduceOp Enum"
        AVERAGE["AVERAGE<br/>Compute mean"]
        SUM["SUM<br/>Element-wise sum"]
        ADASUM["ADASUM<br/>Adaptive summation"]
        MIN["MIN<br/>Element-wise minimum"]
        MAX["MAX<br/>Element-wise maximum"]
        PRODUCT["PRODUCT<br/>Element-wise product"]
    end
    
    subgraph "C Interface"
        horovod_reduce_op_average["horovod_reduce_op_average()"]
        horovod_reduce_op_sum["horovod_reduce_op_sum()"]
        horovod_reduce_op_adasum["horovod_reduce_op_adasum()"]
        horovod_reduce_op_min["horovod_reduce_op_min()"]
        horovod_reduce_op_max["horovod_reduce_op_max()"]
        horovod_reduce_op_product["horovod_reduce_op_product()"]
    end
    
    AVERAGE --> horovod_reduce_op_average
    SUM --> horovod_reduce_op_sum
    ADASUM --> horovod_reduce_op_adasum
    MIN --> horovod_reduce_op_min
    MAX --> horovod_reduce_op_max
    PRODUCT --> horovod_reduce_op_product
```

The most common operations for gradient aggregation are:
- **SUM**: Adds gradients from all ranks (requires manual averaging afterward)
- **AVERAGE**: Computes mean of gradients automatically
- **ADASUM**: Adaptive algorithm that preserves gradient variance

**Sources:** [horovod/common/operations.h:102-118](), [horovod/common/message.h]()

## Process Organization

Horovod organizes processes into **process sets** - groups of ranks that communicate together. The global process set (ID 0) includes all ranks, while custom process sets enable subset communication for model parallelism.

### Process Set Data Structures

```mermaid
graph TB
    subgraph "Process Set Table"
        ProcessSetTable["ProcessSetTable<br/>Manages all process sets"]
        GlobalProcessSet["ProcessSet ID=0<br/>Global (all ranks)"]
        CustomProcessSet1["ProcessSet ID=N<br/>Custom ranks subset"]
    end
    
    subgraph "ProcessSet Components"
        Ranks["std::vector&lt;int&gt; ranks<br/>Member rank IDs"]
        Controller["Controller<br/>MPIController or GlooController"]
        TensorQueue["TensorQueue<br/>Pending operations"]
        ResponseCache["ResponseCache<br/>Cached responses"]
        MpiContext["MPIContext<br/>MPI_Comm communicator"]
        GlooContext["GlooContext<br/>Gloo communicator"]
    end
    
    ProcessSetTable --> GlobalProcessSet
    ProcessSetTable --> CustomProcessSet1
    
    GlobalProcessSet --> Ranks
    GlobalProcessSet --> Controller
    GlobalProcessSet --> TensorQueue
    GlobalProcessSet --> ResponseCache
    
    Controller --> MpiContext
    Controller --> GlooContext
```

**Key functions for process sets:**
- `horovod_add_process_set()` - Register new process set with given ranks
- `horovod_remove_process_set()` - Deregister process set
- `horovod_process_set_rank()` - Get rank within process set
- `horovod_process_set_size()` - Get size of process set
- `horovod_process_set_included()` - Check if current rank is in set

**Sources:** [horovod/common/operations.h:127-182](), [horovod/common/operations.cc:359-385]()

## Operation Lifecycle

Each collective operation follows a well-defined lifecycle from enqueue to completion:

### Operation Flow Diagram

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Framework as "Framework API<br/>(TF/PyTorch)"
    participant Enqueue as "EnqueueTensor*<br/>operations.cc"
    participant Queue as "TensorQueue"
    participant BgThread as "BackgroundThreadLoop<br/>operations.cc:409"
    participant Controller as "Controller<br/>ComputeResponseList()"
    participant OpManager as "OperationManager<br/>ExecuteOperation()"
    participant Backend as "Backend<br/>(NCCL/MPI/Gloo)"
    participant Callback as "StatusCallback"
    
    User->>Framework: hvd.allreduce(tensor)
    Framework->>Enqueue: EnqueueTensorAllreduce()
    Enqueue->>Queue: Add TensorTableEntry
    Note over Queue: tensor_name<br/>tensor<br/>output<br/>callback<br/>ready_event_list
    Enqueue-->>User: Return immediately (async)
    
    loop Background Thread
        BgThread->>Controller: ComputeResponseList()
        Note over Controller: Coordinate across ranks<br/>Group operations for fusion
        Controller-->>BgThread: Response list
        BgThread->>OpManager: ExecuteOperation()
        OpManager->>Backend: Perform collective op
        Backend-->>OpManager: Status
        OpManager->>Callback: Invoke callback
        Callback-->>User: Operation complete
    end
```

**Sources:** [horovod/common/operations.cc:185-264](), [horovod/common/operations.cc:409-749](), [horovod/common/operations.cc:277-334]()

### TensorTableEntry Structure

Each enqueued operation is represented by a `TensorTableEntry`:

```mermaid
graph TB
    subgraph "TensorTableEntry"
        tensor_name["tensor_name<br/>std::string<br/>Unique identifier"]
        context["context<br/>std::shared_ptr&lt;OpContext&gt;<br/>Allocation context"]
        tensor["tensor<br/>std::shared_ptr&lt;Tensor&gt;<br/>Input tensor"]
        output["output<br/>std::shared_ptr&lt;Tensor&gt;<br/>Output tensor"]
        ready_event_list["ready_event_list<br/>ReadyEventList<br/>GPU events for synchronization"]
        device["device<br/>int<br/>GPU device ID or CPU_DEVICE_ID"]
        callback["callback<br/>StatusCallback<br/>Completion handler"]
        process_set_id["process_set_id<br/>int32_t<br/>Target process set (default 0)"]
        root_rank["root_rank<br/>int<br/>For broadcast operations"]
        splits["splits<br/>std::vector&lt;int32_t&gt;<br/>For alltoall operations"]
    end
    
    tensor_name -.-> context
    context -.-> tensor
    tensor -.-> output
    output -.-> ready_event_list
    ready_event_list -.-> device
    device -.-> callback
    callback -.-> process_set_id
    process_set_id -.-> root_rank
    root_rank -.-> splits
```

**Sources:** [horovod/common/common.h:360-396]()

## Asynchronous Operation Model

Horovod operations are **asynchronous** - they return immediately while actual communication happens in a background thread. This allows computation and communication to overlap.

### Synchronization Mechanisms

```mermaid
graph TB
    subgraph "User Thread"
        EnqueueOp["Enqueue Operation<br/>Returns handle/future"]
        ContinueCompute["Continue Computation<br/>(overlaps with communication)"]
        SyncWait["Wait for Completion<br/>hvd.synchronize(handle)"]
    end
    
    subgraph "Background Thread"
        RunLoop["RunLoopOnce()<br/>operations.cc:751"]
        ComputeResponse["ComputeResponseList()<br/>Coordinate with other ranks"]
        Execute["ExecuteOperation()<br/>Dispatch to backend"]
        InvokeCallback["Invoke StatusCallback<br/>Signal completion"]
    end
    
    subgraph "GPU Synchronization"
        ReadyEvent["ReadyEvent<br/>GPU event recording"]
        TFReadyEvent["TFReadyEvent<br/>tensorflow/mpi_ops.cc:163"]
        TorchReadyEvent["TorchReadyEvent<br/>torch/ready_event.h"]
        WaitEvent["gpuStreamWaitEvent<br/>Synchronize GPU streams"]
    end
    
    EnqueueOp --> ContinueCompute
    ContinueCompute --> SyncWait
    
    EnqueueOp -.->|adds to queue| RunLoop
    RunLoop --> ComputeResponse
    ComputeResponse --> Execute
    Execute --> InvokeCallback
    InvokeCallback -.->|signals| SyncWait
    
    EnqueueOp --> ReadyEvent
    ReadyEvent --> TFReadyEvent
    ReadyEvent --> TorchReadyEvent
    Execute --> WaitEvent
```

**Key classes:**
- `ReadyEvent`: Abstract interface for completion events
- `ReadyEventList`: Collection of events to wait for
- `StatusCallback`: Function invoked when operation completes
- `Status`: Return value indicating success/failure

**Sources:** [horovod/common/common.h:269-310](), [horovod/tensorflow/mpi_ops.cc:163-254](), [horovod/common/operations.cc:751-849]()

## Data Types and Tensor Abstraction

Horovod provides framework-agnostic tensor abstractions:

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Tensor` | Abstract tensor interface | `dtype()`, `shape()`, `data()`, `size()` |
| `TensorShape` | Shape representation | `dims()`, `dim_size()`, `num_elements()` |
| `OpContext` | Operation context for allocations | `AllocateOutput()`, `AllocatePersistent()` |
| `PersistentBuffer` | Long-lived buffer | `AccessData()` |

### Framework-Specific Implementations

```mermaid
graph TB
    subgraph "Abstract Interfaces"
        Tensor["Tensor<br/>common.h:320"]
        OpContext["OpContext<br/>common.h:329"]
        PersistentBuffer["PersistentBuffer<br/>common.h:314"]
    end
    
    subgraph "TensorFlow"
        TFTensor["TFTensor<br/>tensorflow/mpi_ops.cc:186"]
        TFOpContext["TFOpContext<br/>tensorflow/mpi_ops.cc:198"]
        TFPersistentBuffer["TFPersistentBuffer<br/>tensorflow/mpi_ops.cc:176"]
    end
    
    subgraph "PyTorch"
        TorchTensor["TorchTensor<br/>torch/adapter_v2.h"]
        TorchOpContext["TorchOpContext<br/>torch/adapter_v2.h"]
    end
    
    Tensor -.->|implements| TFTensor
    Tensor -.->|implements| TorchTensor
    OpContext -.->|implements| TFOpContext
    OpContext -.->|implements| TorchOpContext
    PersistentBuffer -.->|implements| TFPersistentBuffer
```

**Sources:** [horovod/common/common.h:314-351](), [horovod/tensorflow/mpi_ops.cc:176-441](), [horovod/torch/adapter_v2.h]()

## Tensor Fusion

Horovod automatically **fuses** small tensors into larger batches to reduce communication overhead. Operations are grouped by the background thread based on:

1. **Fusion threshold**: Maximum total size for fused batch (default 128 MB)
2. **Cycle time**: How long to wait for more operations before starting communication (default 1 ms)
3. **Compatibility**: Operations must have same device, process set, and operation type

### Fusion Buffer Management

```mermaid
graph LR
    subgraph "Multiple Small Operations"
        T1["Tensor 1<br/>small"]
        T2["Tensor 2<br/>small"]
        T3["Tensor 3<br/>small"]
    end
    
    subgraph "Fusion Buffer"
        FB["FusionBuffer<br/>Single large allocation"]
        Init["InitializeBuffer()<br/>operations.cc:298"]
    end
    
    subgraph "Collective Operation"
        SingleOp["Single Large Allreduce<br/>More efficient than 3 small ones"]
    end
    
    subgraph "Response Processing"
        R1["Response for Tensor 1"]
        R2["Response for Tensor 2"]
        R3["Response for Tensor 3"]
    end
    
    T1 -->|copy| FB
    T2 -->|copy| FB
    T3 -->|copy| FB
    FB --> Init
    Init --> SingleOp
    SingleOp -->|scatter| R1
    SingleOp -->|scatter| R2
    SingleOp -->|scatter| R3
```

**Configuration:**
- `HOROVOD_FUSION_THRESHOLD`: Set fusion buffer size in bytes
- `HOROVOD_CYCLE_TIME`: Set cycle time in milliseconds
- `HOROVOD_CACHE_CAPACITY`: Cache responses for repeated operations

**Sources:** [horovod/common/operations.cc:298-313](), [horovod/common/operations.cc:518-572]()

## Prescale and Postscale Factors

Operations support **prescale** and **postscale** factors for numerical stability and efficiency:

- **Prescale factor**: Multiply tensor before reduction
- **Postscale factor**: Multiply result after reduction

This is useful for:
1. **Gradient clipping**: Scale down large gradients before communication
2. **Mixed precision training**: Adjust gradients for FP16/BF16
3. **Custom averaging**: Implement averaging differently than default

Example from PyTorch test:
```python
# Test prescale factor
summed = hvd.allreduce(tensor, average=False, prescale_factor=factor)
# Equivalent to: (factor * tensor) reduced across all ranks
```

**Sources:** [test/parallel/test_torch.py:434-486](), [horovod/common/operations.h:191-194](), [horovod/torch/mpi_ops_v2.cc:76-114]()

## Status and Error Handling

Operations communicate results through the `Status` class:

| Status Type | Meaning |
|-------------|---------|
| `OK` | Operation completed successfully |
| `IN_PROGRESS` | Operation still executing |
| `UNKNOWN_ERROR` | Unexpected error |
| `PRECONDITION_ERROR` | Invalid state (e.g., not initialized) |
| `ABORTED` | Operation was aborted |
| `INVALID_ARGUMENT` | Invalid parameters |

Common error statuses:
- `NOT_INITIALIZED_ERROR`: Horovod not initialized (call `hvd.init()` first)
- `SHUT_DOWN_ERROR`: Horovod already shut down
- `DUPLICATE_NAME_ERROR`: Tensor with same name already being processed

**Sources:** [horovod/common/common.h:172-237]()

## Operation Examples

### Basic Allreduce
```python
import horovod.torch as hvd
hvd.init()

# Synchronous allreduce
result = hvd.allreduce(tensor, average=True)

# Asynchronous allreduce
handle = hvd.allreduce_async(tensor, average=True)
# ... do other work ...
result = hvd.synchronize(handle)
```

### Grouped Operations
```python
# Fuse multiple operations together
tensors = [tensor1, tensor2, tensor3]
handle = hvd.grouped_allreduce(tensors, average=True)
results = hvd.synchronize(handle)
```

### Process Set Operations
```python
# Create process set with specific ranks
even_ranks = [0, 2, 4, 6]
even_set = hvd.add_process_set(even_ranks)

# Allreduce only within that process set
if hvd.rank() in even_ranks:
    result = hvd.allreduce(tensor, process_set=even_set)
```

**Sources:** [test/parallel/test_torch.py:168-200](), [test/parallel/test_torch.py:542-593](), [test/parallel/test_torch.py:156-232]()

## Key Takeaways

1. **Collective operations** are the foundation of distributed training in Horovod
2. **Asynchronous execution** allows overlap of computation and communication
3. **Process sets** enable flexible communication patterns for model parallelism
4. **Tensor fusion** automatically batches small operations for efficiency
5. **Backend abstraction** supports MPI, NCCL, and Gloo transparently
6. **Ready events** and **callbacks** coordinate GPU and CPU synchronization

For more details on specific operations, see [Collective Operations](#5.1). For process set usage patterns, see [Process Sets](#5.2). For gradient aggregation techniques, see [Gradient Aggregation](#5.3).

---

