<!-- source: DeepWiki mcp.deepwiki.com · repo horovod/horovod · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.rst](README.rst)
- [docs/gpus.rst](docs/gpus.rst)
- [docs/index.rst](docs/index.rst)
- [docs/install.rst](docs/install.rst)
- [docs/summary.rst](docs/summary.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [horovod/__init__.py](horovod/__init__.py)
- [horovod/common/common.h](horovod/common/common.h)
- [horovod/common/operations.cc](horovod/common/operations.cc)
- [horovod/common/operations.h](horovod/common/operations.h)
- [horovod/tensorflow/mpi_ops.cc](horovod/tensorflow/mpi_ops.cc)
- [horovod/torch/mpi_ops_v2.cc](horovod/torch/mpi_ops_v2.cc)
- [test/parallel/test_torch.py](test/parallel/test_torch.py)

</details>



This document describes the overall architecture of Horovod, a distributed deep learning training framework. It explains the core components, communication patterns, and framework integrations that enable efficient multi-GPU and multi-node training across TensorFlow, PyTorch, and MXNet. For information on specific communication operations, see [Communication Operations](#5.1), and for detailed setup instructions, see [Setup and Installation](#3).

## Core Architecture Overview

Horovod's architecture is built around efficient distributed communication operations that coordinate gradient updates across multiple devices and nodes. The system uses a layered approach, with framework-specific adapters sitting on top of a common core that interfaces with various communication backends.

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "Horovod Core"
        HVDCore["Horovod Core Operations"]
        CollectiveOps["Collective Communication\nallreduce/allgather/broadcast/etc"]
        ProcessSets["Process Sets Management"]
    end
    
    subgraph "Framework Adapters"
        TF["TensorFlow Integration"]
        PT["PyTorch Integration"]
        MX["MXNet Integration"]
        KE["Keras Integration"]
    end
    
    subgraph "Communication Backends"
        MPI["MPI"]
        NCCL["NCCL"]
        Gloo["Gloo"]
        CCL["oneCCL"]
    end
    
    subgraph "Execution Methods"
        HorovodRun["horovodrun"]
        SparkRun["Spark Integration"]
        RayRun["Ray Integration"]
    end
    
    HVDCore --> CollectiveOps
    HVDCore --> ProcessSets
    
    CollectiveOps --> TF
    CollectiveOps --> PT
    CollectiveOps --> MX
    CollectiveOps --> KE
    
    TF --> HVDTF["TensorFlow\nDistributedOptimizer"]
    PT --> HVDPT["PyTorch\nDistributedOptimizer"]
    MX --> HVDMX["MXNet\nDistributedOptimizer"]
    KE --> HVDKE["Keras\nDistributedOptimizer"]
    
    CollectiveOps --> MPI
    CollectiveOps --> NCCL
    CollectiveOps --> Gloo
    CollectiveOps --> CCL
    
    HorovodRun --> HVDCore
    SparkRun --> HVDCore
    RayRun --> HVDCore
```

Sources:
- [horovod/common/operations.cc:19-108]()
- [horovod/__init__.py]()

## Global State and Process Sets

At the core of Horovod is a global state that maintains all necessary information for distributed operations. This includes process sets, which allow running collective operations on subsets of processes.

```mermaid
graph TD
    GlobalState["HorovodGlobalState"]
    ProcessSetTable["ProcessSetTable"]
    GlobalProcessSet["ProcessSet 0: Global\n(All Ranks)"]
    CustomProcessSet["ProcessSet N: Custom\n(Subset of Ranks)"]
    
    subgraph "ProcessSet Components"
        TensorQueue["TensorQueue"]
        ResponseCache["ResponseCache"]
        Controller["Controller"]
        GroupTable["GroupTable"]
    end
    
    GlobalState --> ProcessSetTable
    ProcessSetTable --> GlobalProcessSet
    ProcessSetTable --> CustomProcessSet
    
    GlobalProcessSet --> TensorQueue
    GlobalProcessSet --> ResponseCache
    GlobalProcessSet --> Controller
    GlobalProcessSet --> GroupTable
```

Sources:
- [horovod/common/operations.cc:115-117]()
- [horovod/common/operations.cc:354-385]()
- [horovod/tensorflow/mpi_ops.cc:119-180]()

## Background Thread and Communication Loop

Horovod operates with a background thread that facilitates controller operations and coordinates tensor reductions. This design is necessary because:

1. Some MPI implementations require all MPI calls to happen from a single thread
2. It gracefully handles errors when processes disagree on operations
3. It allows reductions to happen in parallel with other operations
4. It handles cases where processes reduce tensors in different orders

The background thread continuously polls for tensor operations to process:

```mermaid
sequenceDiagram
    participant Main as "User Code Thread"
    participant Queue as "Tensor Queue"
    participant Background as "Background Thread Loop"
    participant Controller as "Controller"
    participant Backend as "Communication Backend"
    
    Main->>Queue: Enqueue tensor operation
    activate Main
    deactivate Main
    loop RunLoopOnce
        Background->>Queue: Poll for pending operations
        activate Background
        Queue-->>Background: Return tensor operation
        Background->>Controller: Coordinate with other processes
        Controller-->>Background: Response with coordinated operation
        Background->>Backend: Execute collective operation
        Backend-->>Background: Operation completed
        Background->>Main: Notify completion via callback
        deactivate Background
    end
```

Sources:
- [horovod/common/operations.cc:407-749]()
- [horovod/common/operations.cc:751-843]()

## Framework Integration

Horovod integrates with deep learning frameworks by providing specialized optimization wrappers that intercept gradient computations and perform allreduce operations before applying them.

### Distributed Optimizer Architecture

```mermaid
classDiagram
    class FrameworkOptimizer {
        +compute_gradients()
        +apply_gradients()
    }
    
    class DistributedOptimizer {
        -_name: string
        -_device_dense: string
        -_device_sparse: string
        -_compression: Compression
        -_sparse_as_dense: bool
        -_op: ReduceOp
        -_process_set: ProcessSet
        +compute_gradients()
        +apply_gradients()
        -_allreduce_grads()
    }
    
    class GradientAggregationHelper {
        -backward_passes_per_step: int
        -_local_vars: Set
        +compute_gradients()
        +apply_gradients()
        +register_local_var()
    }
    
    FrameworkOptimizer <|-- DistributedOptimizer : "Wraps"
    DistributedOptimizer --> GradientAggregationHelper : "Optional\nuses"
```

Sources:
- [horovod/_keras/__init__.py:30-247]()
- [horovod/tensorflow/__init__.py:58-175]()
- [horovod/tensorflow/gradient_aggregation.py:22-396]()
- [horovod/keras/__init__.py:40-152]()

### Framework-Specific APIs

Each framework in Horovod has its own module with a consistent API:

| Framework | Main Module | Key Components |
|-----------|-------------|----------------|
| TensorFlow | `horovod.tensorflow` | `DistributedOptimizer`, `allreduce`, `broadcast_variables` |
| Keras | `horovod.keras` | `DistributedOptimizer`, `callbacks.BroadcastGlobalVariablesCallback` |
| PyTorch | `horovod.torch` | `DistributedOptimizer`, `allreduce`, `broadcast_parameters` |
| MXNet | `horovod.mxnet` | `DistributedOptimizer`, `allreduce`, `broadcast_parameters` |

These APIs provide similar functionality across frameworks while respecting each framework's specific patterns.

Sources:
- [horovod/tensorflow/__init__.py:1-176]()
- [horovod/tensorflow/keras/__init__.py:1-266]()
- [horovod/keras/__init__.py:1-290]()

## Operation Management

Horovod implements several distributed operations across different communication backends:

### Core Operations

```mermaid
graph LR
    subgraph "Collective Operations"
        AllReduce["Allreduce\n(Average Gradients)"]
        AllGather["Allgather\n(Concatenate Tensors)"]
        Broadcast["Broadcast\n(Share from Root)"]
        ReduceScatter["Reducescatter\n(Reduce + Scatter)"]
        AllToAll["Alltoall\n(Exchange Tensors)"]
    end
    
    subgraph "Optimizations"
        TensorFusion["Tensor Fusion"]
        Compression["Compression"]
        HierarchicalAllreduce["Hierarchical Allreduce"]
        GradientAggregation["Gradient Aggregation"]
    end
    
    AllReduce --> TensorFusion
    AllReduce --> Compression
    AllReduce --> HierarchicalAllreduce
    AllReduce --> GradientAggregation
```

Sources:
- [horovod/common/operations.cc:185-282]()
- [horovod/tensorflow/__init__.py:58-175]()

### Operation Manager and Execution

Horovod uses an `OperationManager` to select and execute the appropriate implementation of each collective operation:

```mermaid
graph TD
    OperationManager["OperationManager"]
    
    subgraph "Operation Implementations"
        AllreduceOps["AllreduceOp Implementations"]
        AllgatherOps["AllgatherOp Implementations"]
        BroadcastOps["BroadcastOp Implementations"]
        AlltoallOps["AlltoallOp Implementations"]
        ReducescatterOps["ReducescatterOp Implementations"]
    end
    
    subgraph "Backend Implementations"
        NCCLOps["NCCL Operations"]
        MPIOps["MPI Operations"]
        GlooOps["Gloo Operations"]
        CCLOps["CCL Operations"]
    end
    
    OperationManager --> AllreduceOps
    OperationManager --> AllgatherOps
    OperationManager --> BroadcastOps
    OperationManager --> AlltoallOps
    OperationManager --> ReducescatterOps
    
    AllreduceOps --> NCCLOps
    AllreduceOps --> MPIOps
    AllreduceOps --> GlooOps
    AllreduceOps --> CCLOps
    
    AllgatherOps --> NCCLOps
    AllgatherOps --> MPIOps
    AllgatherOps --> GlooOps
    AllgatherOps --> CCLOps
    
    BroadcastOps --> NCCLOps
    BroadcastOps --> MPIOps
    BroadcastOps --> GlooOps
    BroadcastOps --> CCLOps
```

Sources:
- [horovod/common/operations.cc:146-273]()
- [horovod/common/operations.cc:277-334]()

## Communication Backends

Horovod supports multiple communication backends that are selected based on availability and hardware:

| Backend | Description | Best For |
|---------|-------------|----------|
| NCCL    | NVIDIA Collective Communications Library | GPU-to-GPU on NVIDIA hardware |
| MPI     | Message Passing Interface | CPU operations, heterogeneous hardware |
| Gloo    | Facebook's collective communications library | CPU operations, no MPI environment |
| oneCCL  | Intel's Collective Communications Library | Intel hardware |

The backends are initialized during Horovod startup and selected based on a priority order for each operation.

Sources:
- [horovod/common/operations.cc:148-264]()
- [horovod/common/operations.cc:415-446]()

## Tensor Fusion

Tensor Fusion is a key optimization in Horovod that combines small tensor operations to reduce communication overhead:

```mermaid
graph LR
    subgraph "Individual Operations"
        T1["Tensor 1\n(64KB)"]
        T2["Tensor 2\n(32KB)"]
        T3["Tensor 3\n(96KB)"]
        T4["Tensor 4\n(128MB)"]
    end
    
    subgraph "Fused Operations"
        FusionBuffer["Fusion Buffer\n(192KB)"]
        LargeTensor["Large Tensor\n(128MB)"]
    end
    
    T1 --> FusionBuffer
    T2 --> FusionBuffer
    T3 --> FusionBuffer
    T4 --> LargeTensor
    
    FusionBuffer --> AllReduceFused["Single Allreduce Operation"]
    LargeTensor --> AllReduceSingle["Individual Allreduce"]
```

Tensor fusion works by:
1. Collecting small tensors in a fusion buffer until a threshold size is reached
2. Performing a single collective operation on the fusion buffer
3. Unpacking the results back to individual tensors

The fusion threshold is configurable through environment variables and defaults to 128MB.

Sources:
- [horovod/common/operations.cc:298-314]()
- [horovod/common/operations.cc:519-524]()
- [horovod/common/common.h:156-157]()

## Distributed Training Workflow

The typical workflow for distributed training with Horovod follows this pattern:

```mermaid
sequenceDiagram
    participant User as "User"
    participant HVDRun as "horovodrun"
    participant Workers as "Workers"
    participant Comm as "Communication Backend"
    
    User->>HVDRun: Launch job with N processes
    HVDRun->>Workers: Start distributed workers
    Workers->>Workers: hvd.init()
    
    loop Training Loop
        Workers->>Workers: Forward pass
        Workers->>Workers: Backward pass (compute gradients)
        Workers->>Comm: hvd.allreduce(gradients)
        Comm->>Workers: Return averaged gradients
        Workers->>Workers: Apply gradients and update model
    end
```

Sources:
- [horovod/_keras/__init__.py:30-247]()
- [horovod/tensorflow/__init__.py:58-175]()

## Advanced Features

### Process Sets

Process sets allow running collective operations on subsets of Horovod processes. This is useful for model parallel training and mixed precision training where different operations may need to run on different groups of workers.

```mermaid
graph TD
    subgraph "Process Set Management"
        GlobalSet["Global Process Set\nid=0"]
        CustomSet1["Custom Process Set\nid=1"]
        CustomSet2["Custom Process Set\nid=2"]
    end
    
    subgraph "Python API"
        AddProcessSet["hvd.add_process_set()"]
        RemoveProcessSet["hvd.remove_process_set()"]
        AllreduceWithSet["hvd.allreduce(tensor, process_set=...)"]
    end
    
    AddProcessSet --> CustomSet1
    AddProcessSet --> CustomSet2
    RemoveProcessSet --> CustomSet2
    
    AllreduceWithSet --> GlobalSet
    AllreduceWithSet --> CustomSet1
```

Sources:
- [horovod/common/operations.cc:356-385]()
- [horovod/common/operations.h:120-180]()
- [horovod/tensorflow/mpi_ops.cc:119-180]()

### Gradient Aggregation

Horovod supports gradient aggregation to optimize training with large batches:

```mermaid
graph TD
    subgraph "Standard Allreduce"
        StandardBatch["Every Mini-batch"]
        StandardAllreduce["Allreduce After Each Batch"]
    end
    
    subgraph "Gradient Aggregation"
        AggrBatch1["Mini-batch 1"]
        AggrBatch2["Mini-batch 2"]
        AggrBatch3["Mini-batch 3"]
        LocalAggregation["Local Gradient Accumulation"]
        DelayedAllreduce["Allreduce Every N Batches"]
    end
    
    StandardBatch --> StandardAllreduce
    
    AggrBatch1 --> LocalAggregation
    AggrBatch2 --> LocalAggregation
    AggrBatch3 --> LocalAggregation
    LocalAggregation --> DelayedAllreduce
```

This is implemented through:
1. `LocalGradientAggregationHelper` for TensorFlow graph mode
2. `LocalGradientAggregationHelperEager` for TensorFlow eager mode
3. Configuration via `backward_passes_per_step` parameter in `DistributedOptimizer`

Sources:
- [horovod/tensorflow/gradient_aggregation.py:22-396]()
- [horovod/tensorflow/gradient_aggregation_eager.py:12-196]()
- [horovod/_keras/__init__.py:60-80]()

## Initialization and Coordination

When a Horovod job starts, a careful initialization sequence ensures all processes are properly coordinated:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Init as "hvd.init()"
    participant BackgroundLoop as "BackgroundThreadLoop"
    participant Controllers as "Controllers"
    
    App->>Init: Initialize Horovod
    Init->>BackgroundLoop: Start background thread
    BackgroundLoop->>Controllers: Initialize controller(s)
    Controllers->>Controllers: Coordinate initial state
    
    par Each Process Set
        BackgroundLoop->>BackgroundLoop: Create Process Set
        BackgroundLoop->>BackgroundLoop: Initialize Controller
        BackgroundLoop->>BackgroundLoop: Set up tensor queue
    end
    
    BackgroundLoop->>BackgroundLoop: Set initialization_done flag
    BackgroundLoop->>App: Return control to application
    
    loop Until shutdown
        BackgroundLoop->>BackgroundLoop: RunLoopOnce
    end
```

Sources:
- [horovod/common/operations.cc:407-691]()
- [horovod/common/operations.cc:751-843]()

## Conclusion

Horovod's architecture is designed for flexibility, performance, and ease of use across different deep learning frameworks. The layered design with specialized backends allows it to efficiently utilize available hardware while providing a consistent API for distributed training.

The key components work together to provide efficient distributed operations:
1. **Framework Adapters** integrate with TensorFlow, PyTorch, MXNet, and Keras
2. **Core Operations** implement allreduce, allgather, broadcast, etc.
3. **Communication Backends** utilize optimized libraries like NCCL, MPI, Gloo, and oneCCL
4. **Optimizations** like tensor fusion and gradient aggregation improve performance

This architecture has enabled Horovod to become a widely used framework for distributed deep learning training across different hardware and software environments.

---

