# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.rst](README.rst)
- [docs/gpus.rst](docs/gpus.rst)
- [docs/index.rst](docs/index.rst)
- [docs/install.rst](docs/install.rst)
- [docs/summary.rst](docs/summary.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [horovod/__init__.py](horovod/__init__.py)

</details>



Horovod is a distributed deep learning training framework that enables efficient multi-GPU and multi-node training across TensorFlow, Keras, PyTorch, and Apache MXNet. This page provides a high-level overview of Horovod's purpose, architecture, and capabilities. For detailed information about specific components, refer to other pages in this wiki.

## Purpose and Motivation

The primary motivation behind Horovod is to make it easy to scale deep learning training from a single GPU to multiple GPUs across nodes, with minimal code changes. Specifically, Horovod addresses two key challenges:

1. **Simplicity of implementation**: Horovod requires minimal code modifications to enable distributed training
2. **Performance at scale**: Horovod achieves high performance through optimized collective operations

Originally developed at Uber, Horovod is now hosted by the LF AI & Data Foundation (version 0.28.1 as of this writing), and has become a popular solution for distributed deep learning.

Sources: [README.rst:61-74](https://github.com/horovod/horovod/blob/master/README.rst)

## System Architecture

Horovod's architecture consists of several key components that work together to enable distributed training:

```mermaid
graph TD
    subgraph "Horovod Core"
        HVDCore["Horovod Core Operations"]
        CollectiveOps["Collective Communication\nallreduce/allgather/broadcast/alltoall/reducescatter"]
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

Sources: [docs/install.rst:28-46](https://github.com/horovod/horovod/blob/master/docs/install.rst), [docs/summary.rst:161-170](https://github.com/horovod/horovod/blob/master/docs/summary.rst)

## Distributed Training Workflow

Horovod follows a straightforward workflow for distributed training:

```mermaid
sequenceDiagram
    participant User as "User"
    participant HVDRun as "horovodrun"
    participant Workers as "Worker Processes"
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

To implement Horovod in your training code, you need to:

1. Initialize Horovod with `hvd.init()`
2. Pin each GPU to a single process (typically using `hvd.local_rank()`)
3. Scale the learning rate by the number of workers (`hvd.size()`)
4. Wrap the optimizer in `hvd.DistributedOptimizer`
5. Broadcast initial variable states from rank 0 to all processes
6. Save checkpoints only on worker 0 to prevent corruption

Sources: [README.rst:183-276](https://github.com/horovod/horovod/blob/master/README.rst)

## Core Capabilities

### Framework Support

Horovod supports multiple deep learning frameworks:

| Framework | Description |
|-----------|-------------|
| TensorFlow | Supports both TensorFlow 1.x and 2.x |
| PyTorch | Supports PyTorch 1.2+ |
| MXNet | Supports MXNet 1.4.1+ |
| Keras | Works with TensorFlow's Keras implementation |

Sources: [docs/summary.rst:164-170](https://github.com/horovod/horovod/blob/master/docs/summary.rst), [CHANGELOG.md:510-512](https://github.com/horovod/horovod/blob/master/CHANGELOG.md)

### Communication Backends

Horovod supports multiple communication backends:

| Backend | Best Used For |
|---------|---------------|
| NCCL | GPU operations (optimal for NVIDIA GPUs) |
| MPI | CPU operations and environments without NCCL |
| Gloo | Environments without MPI, elastic training |
| oneCCL | Intel CPU optimized operations |

Sources: [docs/install.rst:115-199](https://github.com/horovod/horovod/blob/master/docs/install.rst), [docs/gpus.rst:8-13](https://github.com/horovod/horovod/blob/master/docs/gpus.rst)

### Collective Operations

Horovod implements the following collective operations:

| Operation | Purpose |
|-----------|---------|
| allreduce | Average gradients across workers |
| allgather | Collect values from all workers |
| broadcast | Send values from one worker to all others |
| alltoall | Exchange different data among all workers |
| reducescatter | Combines reduce and scatter operations |

Sources: [CHANGELOG.md:149-150](https://github.com/horovod/horovod/blob/master/CHANGELOG.md), [CHANGELOG.md:484-485](https://github.com/horovod/horovod/blob/master/CHANGELOG.md)

### Performance Optimizations

Horovod includes several optimizations for performance:

1. **Tensor Fusion**: Batches small tensor operations to reduce overhead
2. **NCCL Integration**: Leverages NVIDIA's optimized communication library
3. **Automated Performance Tuning**: Automates optimization parameter selection
4. **Timeline Profiling**: Allows performance analysis and visualization

Sources: [README.rst:367-383](https://github.com/horovod/horovod/blob/master/README.rst), [README.rst:386-392](https://github.com/horovod/horovod/blob/master/README.rst)

### Advanced Features

Horovod provides several advanced features for specialized use cases:

1. **Process Sets**: Run collective operations on subsets of processes
2. **Elastic Training**: Support for auto-scaling and fault tolerance
3. **Spark Integration**: Distributed training on Spark clusters
4. **Ray Integration**: Distributed training on Ray clusters

Sources: [README.rst:395-401](https://github.com/horovod/horovod/blob/master/README.rst), [CHANGELOG.md:482-483](https://github.com/horovod/horovod/blob/master/CHANGELOG.md), [CHANGELOG.md:496-497](https://github.com/horovod/horovod/blob/master/CHANGELOG.md)

## Deployment Options

Horovod can be run in various environments:

1. Multi-GPU on a single machine using `horovodrun`
2. Multi-node clusters using `horovodrun` or MPI
3. Cloud environments (Azure, AWS, GCP)
4. Container orchestration with Docker and Kubernetes
5. Spark clusters with Horovod's Spark estimator
6. Ray clusters with Horovod's Ray executor
7. HPC clusters with LSF

Sources: [README.rst:284-309](https://github.com/horovod/horovod/blob/master/README.rst)

## Getting Started

To install Horovod with GPU support:

```bash
HOROVOD_GPU_OPERATIONS=NCCL pip install horovod
```

For CPU-only:

```bash
pip install horovod
```

For framework-specific guidance, see the [TensorFlow Integration](#2.2), [PyTorch Integration](#2.2), [MXNet Integration](#2.2), or [Keras Integration](#2.2) pages.

Sources: [docs/install.rst:126-146](https://github.com/horovod/horovod/blob/master/docs/install.rst), [README.rst:116-141](https://github.com/horovod/horovod/blob/master/README.rst)

---

# Page: Architecture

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

# Page: Core Operations Layer

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [horovod/common/common.h](horovod/common/common.h)
- [horovod/common/operations.cc](horovod/common/operations.cc)
- [horovod/common/operations.h](horovod/common/operations.h)
- [horovod/common/ops/gpu_operations.cc](horovod/common/ops/gpu_operations.cc)
- [horovod/common/ops/gpu_operations.h](horovod/common/ops/gpu_operations.h)
- [horovod/common/ops/mpi_gpu_operations.cc](horovod/common/ops/mpi_gpu_operations.cc)
- [horovod/common/ops/mpi_gpu_operations.h](horovod/common/ops/mpi_gpu_operations.h)
- [horovod/common/ops/nccl_operations.cc](horovod/common/ops/nccl_operations.cc)
- [horovod/common/ops/nccl_operations.h](horovod/common/ops/nccl_operations.h)
- [horovod/tensorflow/mpi_ops.cc](horovod/tensorflow/mpi_ops.cc)
- [horovod/torch/mpi_ops_v2.cc](horovod/torch/mpi_ops_v2.cc)
- [test/parallel/test_torch.py](test/parallel/test_torch.py)

</details>



This document details the essential core components of Horovod, focusing on the fundamental building blocks that enable distributed deep learning training. We'll cover the internal architecture, operations, controllers, and key mechanisms that power Horovod's functionality. For information about framework-specific integrations, see [Framework Integration](#2.2).

## System Architecture Overview

The core components of Horovod implement a distributed training system with a layered architecture, centered around collective communication operations.

```mermaid
graph TD
    subgraph "Core System Components"
        Operations["Operations Layer<br>(allreduce/allgather/broadcast/etc)"]
        TensorQueue["Tensor Queue"]
        FusionBuffer["Tensor Fusion Buffer"]
        Timeline["Timeline"]
        ProcessSets["Process Sets"]
        Controllers["Controllers (MPI/Gloo)"]
        Backends["Communication Backends<br>(MPI/NCCL/Gloo/CCL)"]
        BGThread["Background Thread Loop"]
        
        BGThread --> Controllers
        BGThread --> Backends
        BGThread --> Timeline
        
        Controllers --> TensorQueue
        Operations --> FusionBuffer
        Operations --> Controllers
        Operations --> Backends
        Controllers --> ProcessSets
        TensorQueue --> Operations
    end
```

Sources: [horovod/common/operations.cc:82-108](), [horovod/common/operations.cc:386-407]()

The architecture follows a layered approach where user code interacts with Horovod through high-level framework-specific APIs (TensorFlow, PyTorch, MXNet). These APIs use the core operations implemented in C++, which in turn leverage various communication backends to perform distributed training.

## Collective Communication Operations

Horovod implements several collective communication operations that are fundamental to distributed training:

```mermaid
graph LR
    subgraph "Collective Operations"
        AllReduce["AllReduce<br>Combines tensors across workers"]
        AllGather["AllGather<br>Collects tensors from all workers"]
        Broadcast["Broadcast<br>Shares tensor from root to all workers"]
        AllToAll["AllToAll<br>Exchanges tensors between workers"]
        ReduceScatter["ReduceScatter<br>Reduces and scatters results"]
        JoinOp["Join<br>Coordinates worker completion"]
        BarrierOp["Barrier<br>Synchronizes workers"]
    end
    
    API["User API"] --> AllReduce & AllGather & Broadcast & AllToAll & ReduceScatter & JoinOp & BarrierOp
    
    AllReduce & AllGather & Broadcast & AllToAll & ReduceScatter --> Backends["Communication Backends"]
    JoinOp & BarrierOp --> Backends
```

Sources: [horovod/common/operations.h:185-265](), [horovod/common/common.h:80-114]()

### AllReduce

AllReduce combines tensors from all workers by summing (or using another reduction operation) and distributes the result back to all workers. This is primarily used for gradient aggregation during training.

```
Worker 1 Tensor: [1, 2]    Worker 2 Tensor: [3, 4]    Worker 3 Tensor: [5, 6]
                 ↓                       ↓                       ↓
                 ↓           AllReduce              ↓                       ↓
                 ↓                       ↓                       ↓
Worker 1 Result: [9, 12]   Worker 2 Result: [9, 12]   Worker 3 Result: [9, 12]
```

### AllGather

AllGather collects tensors from all workers and concatenates them along the first dimension, distributing the result to all workers. This is useful when different workers have different parts of the data.

### Broadcast

Broadcast takes a tensor from a specified root rank and sends it to all other processes. This is typically used to ensure consistent initialization of model parameters.

### AllToAll

AllToAll exchanges different portions of the tensor between workers, allowing for more complex communication patterns.

### ReduceScatter

ReduceScatter performs a reduction and then scatters the results among all workers.

### Join and Barrier

Join and Barrier operations are used for synchronization between workers. The Join operation allows workers to indicate completion, while Barrier ensures all workers reach a specific point before proceeding.

Sources: [horovod/common/operations.cc:257-268]()

## Tensor Fusion

Tensor Fusion is a key optimization in Horovod that batches multiple small tensor operations together to improve communication efficiency.

```mermaid
graph TD
    subgraph "Tensor Fusion Mechanism"
        Tensors["Multiple Small Tensors"]
        FusionBuffer["Fusion Buffer"]
        FusedOperation["Fused Communication Operation"]
        Results["Results Extracted from Buffer"]
        
        Tensors -->|"MEMCPY_IN_FUSION_BUFFER"| FusionBuffer
        FusionBuffer --> FusedOperation
        FusedOperation -->|"MEMCPY_OUT_FUSION_BUFFER"| Results
    end
```

When multiple tensors need to be communicated, Horovod can combine them into a single larger message:

1. Small tensors are copied into a fusion buffer
2. A single communication operation is performed on the fusion buffer
3. Results are extracted back to individual tensors

This reduces communication overhead, especially with many small tensors. Fusion is controlled by:
- Fusion threshold (size limit, default 128MB)
- Cycle time (how frequently to process tensor queue, default 1ms)

Sources: [horovod/common/operations.cc:298-314](), [horovod/common/operations.cc:519-524](), [horovod/common/operations.cc:527-540]()

## Controllers

Horovod uses controllers to coordinate work between processes, determining which tensors to process and when.

```mermaid
graph TD
    subgraph "Controllers"
        MPIController["MPIController"]
        GlooController["GlooController"]
        
        MPIController --> ResponseCache["Response Cache"]
        MPIController --> TensorQueue["Tensor Queue"]
        MPIController --> GroupTable["Group Table"]
        
        GlooController --> ResponseCache
        GlooController --> TensorQueue
        GlooController --> GroupTable
    end
    
    ResponseCache -->|"Cache tensor responses"| TensorQueue
    GroupTable -->|"Track tensor groups"| TensorQueue
```

Controllers have several responsibilities:
- Coordinating tensor operations across processes
- Handling tensor message passing
- Managing the tensor queue and response cache
- Executing tensor fusion logic

The operation coordinator is implemented as a background thread that runs continuously, processing tensor operations in a loop.

Sources: [horovod/common/operations.cc:337-345](), [horovod/common/operations.cc:347-354](), [horovod/common/operations.cc:409-749]()

## Background Thread Loop

The background thread loop is central to Horovod's operation, coordinating all processes and handling tensor operations.

```mermaid
flowchart TD
    Start["Start Background Thread"]
    Init["Initialize Contexts<br>(MPI, Gloo, etc.)"]
    Loop["Run Loop Once"]
    PerformOp["Perform Tensor Operation"]
    Shutdown["Shutdown"]
    
    Start --> Init
    Init --> Loop
    Loop -->|"Process tensor operations"| PerformOp
    PerformOp --> Loop
    Loop -->|"shutdown requested"| Shutdown
```

Key functions of the background thread:
1. Initializes communication contexts (MPI, Gloo, NCCL, etc.)
2. Processes tensor operations from the queue
3. Executes fusion logic and performs communication operations
4. Manages process sets
5. Handles shutdown procedures

Sources: [horovod/common/operations.cc:409-749](), [horovod/common/operations.cc:751-766]()

## Process Sets

Process Sets are groups of Horovod processes that can run collective operations independently. This allows for more flexible distributed training configurations such as model parallelism.

```mermaid
graph TD
    subgraph "Process Sets"
        PS1["Process Set 0<br>Global Set"]
        PS2["Process Set 1<br>Custom Group"]
        PS3["Process Set 2<br>Custom Group"]
        
        PS1 -->|"Contains all processes"| AllProcesses
        PS2 -->|"Contains subset"| Subset1["Subset of Processes"]
        PS3 -->|"Contains subset"| Subset2["Different Subset"]
    end
    
    AllProcesses --> CO1["Collective Operations"]
    Subset1 --> CO2["Separate Collective Operations"]
    Subset2 --> CO3["Separate Collective Operations"]
```

Process Sets enable:
- Running different collective operations on different subsets of processes
- Supporting model parallelism alongside data parallelism
- Flexible distributed training architectures

Each Process Set has its own:
- Controller for coordination
- Tensor queue for operations
- Response cache for optimization

Sources: [horovod/common/operations.cc:359-385](), [horovod/common/operations.cc:647-685]()

## Communication Backends

Horovod supports multiple communication backends to perform the actual data transfer between processes:

```mermaid
graph TD
    subgraph "Communication Backends"
        NCCL["NCCL<br>GPU Communication"]
        MPI["MPI<br>CPU & GPU Communication"]
        Gloo["Gloo<br>CPU & GPU Communication"]
        CCL["oneCCL<br>Intel CPU Communication"]
    end
    
    NCCL -->|"Optimized for"| GPU["GPU Operations"]
    MPI -->|"Supports"| CPU["CPU Operations"]
    MPI -->|"Can support"| GPU
    Gloo -->|"Supports"| CPU
    Gloo -->|"Supports"| GPU
    CCL -->|"Optimized for"| IntelCPU["Intel CPU Operations"]
    
    GPU --> Ops["Collective Operations"]
    CPU --> Ops
    IntelCPU --> Ops
```

Each backend has different characteristics:
- **NCCL**: Optimized for NVIDIA GPUs with excellent performance for GPU operations
- **MPI**: Wide compatibility, supports both CPU and GPU operations
- **Gloo**: Included with Horovod, doesn't require additional dependencies
- **oneCCL**: Intel's library optimized for CPU operations

Horovod will use the most efficient backend based on the operation and available hardware. For GPU training, NCCL is typically preferred for performance reasons.

Sources: [horovod/common/operations.cc:147-273](), [horovod/common/operations.cc:193-204](), [horovod/common/operations.cc:206-218]()

## Timeline

Horovod includes a timeline feature for performance analysis and debugging. The timeline records various events during training, including tensor operations and their duration.

```mermaid
graph LR
    subgraph "Timeline Components"
        TL["Timeline"]
        Mark["MarkStart/End"]
        Activity["ActivityStart/End"]
        Cycle["MarkCycleStart"]
    end
    
    Operations -->|"Record operation timing"| Mark
    FusionBuffer -->|"Record buffer activities"| Activity
    BGThread -->|"Mark cycle boundaries"| Cycle
    
    Mark & Activity & Cycle --> TL
    TL --> File["Timeline JSON File"]
```

Timeline events include:
- Tensor operations (allreduce, allgather, etc.)
- Memory operations (buffer allocation, copies)
- Waiting for data
- Initialization activities

The timeline can be visualized using Chrome's trace viewer, helping to identify bottlenecks and optimization opportunities.

Sources: [horovod/common/operations.cc:493-516](), [horovod/common/operations.cc:279-334]()

## Parameter Management

Horovod includes an automatic parameter tuning system that can optimize settings for tensor fusion and other operations based on performance data collected during training.

Key parameters that can be tuned:
- Tensor fusion threshold
- Cycle time
- NCCL parameters
- Hierarchical allreduce/allgather settings

The parameter manager collects metrics on operation performance and can adjust these parameters automatically to maximize throughput.

Sources: [horovod/common/operations.cc:518-644]()

## Initialization and Shutdown

The initialization process establishes the distributed environment and enables communication between processes. Shutdown gracefully terminates all operations and cleans up resources.

```mermaid
flowchart TD
    Init["hvd.init()"] --> CheckMPI["Check MPI/Gloo Availability"]
    CheckMPI --> SetupComm["Setup Communication Context"]
    SetupComm --> CreateProcessSets["Create Process Sets"]
    CreateProcessSets --> StartBGThread["Start Background Thread"]
    
    Shutdown["hvd.shutdown()"] --> StopBGThread["Stop Background Thread"]
    StopBGThread --> CleanupContexts["Cleanup Communication Contexts"]
    CleanupContexts --> FinalizeBackends["Finalize Backends"]
```

Initialization steps:
1. Set up communication contexts (MPI, Gloo)
2. Create the global process set
3. Start the background thread
4. Initialize parameter management

Shutdown steps:
1. Signal background thread to stop
2. Clean up all operations in progress
3. Finalize communication contexts
4. Release resources

Sources: [horovod/common/operations.cc:35-41](), [horovod/common/operations.cc:702-748]()

## Error Handling

Horovod implements a robust error handling system to manage failures during distributed training:

- Conversion between framework-specific and Horovod status codes
- Propagation of errors across processes
- Handling of common failures (communication errors, memory allocation, etc.)
- Graceful shutdown on critical errors

Sources: [horovod/tensorflow/mpi_ops.cc:113-151]()

---

# Page: Framework Integration

# Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [horovod/__init__.py](horovod/__init__.py)
- [horovod/_keras/__init__.py](horovod/_keras/__init__.py)
- [horovod/common/basics.py](horovod/common/basics.py)
- [horovod/common/util.py](horovod/common/util.py)
- [horovod/keras/__init__.py](horovod/keras/__init__.py)
- [horovod/tensorflow/__init__.py](horovod/tensorflow/__init__.py)
- [horovod/tensorflow/gradient_aggregation.py](horovod/tensorflow/gradient_aggregation.py)
- [horovod/tensorflow/gradient_aggregation_eager.py](horovod/tensorflow/gradient_aggregation_eager.py)
- [horovod/tensorflow/keras/__init__.py](horovod/tensorflow/keras/__init__.py)
- [horovod/tensorflow/mpi_ops.py](horovod/tensorflow/mpi_ops.py)
- [horovod/torch/__init__.py](horovod/torch/__init__.py)
- [horovod/torch/mpi_ops.py](horovod/torch/mpi_ops.py)
- [test/parallel/test_tensorflow.py](test/parallel/test_tensorflow.py)
- [test/parallel/test_tensorflow2_keras.py](test/parallel/test_tensorflow2_keras.py)
- [test/parallel/test_tensorflow_keras.py](test/parallel/test_tensorflow_keras.py)

</details>



This document describes how Horovod integrates with different deep learning frameworks to enable distributed training. Horovod provides seamless integration with multiple frameworks including TensorFlow, PyTorch, MXNet, and Keras, allowing users to scale their training across multiple GPUs and nodes with minimal code changes.

## Architecture Overview

Horovod's framework integration is built on a layered architecture that separates the framework-specific code from the core distributed training functionality. This design allows Horovod to support multiple deep learning frameworks while maintaining a consistent API and behavior across them.

```mermaid
graph TD
    subgraph "Horovod Core"
        HVDCore["Horovod Core Operations"]
        CollectiveOps["Collective Communication\nallreduce/allgather/broadcast"]
        ProcessSets["Process Sets Management"]
    end
    
    subgraph "Framework Adapters"
        TF["TensorFlow Adapter"]
        PT["PyTorch Adapter"]
        MX["MXNet Adapter"]
        KE["Keras Adapter"]
    end
    
    subgraph "Framework Integration"
        TFDO["TensorFlow DistributedOptimizer"]
        PTDO["PyTorch DistributedOptimizer"]
        MXDO["MXNet DistributedOptimizer"]
        KEDO["Keras DistributedOptimizer"]
    end
    
    HVDCore --> CollectiveOps
    HVDCore --> ProcessSets
    
    CollectiveOps --> TF
    CollectiveOps --> PT
    CollectiveOps --> MX
    CollectiveOps --> KE
    
    TF --> TFDO
    PT --> PTDO
    MX --> MXDO
    KE --> KEDO
```

Sources: 
- [horovod/tensorflow/__init__.py:1-176](horovod/tensorflow/__init__.py:1-176)
- [horovod/torch/__init__.py:1-57](horovod/torch/__init__.py:1-57)
- [horovod/mxnet/mpi_ops.py:1-140](horovod/mxnet/mpi_ops.py:1-140)
- [horovod/keras/__init__.py:1-50](horovod/keras/__init__.py:1-50)

## Common Integration Pattern

Across all supported frameworks, Horovod follows a consistent integration pattern:

1. **Framework-specific Operators**: Each framework has implementations of collective operations (allreduce, allgather, broadcast, etc.)
2. **DistributedOptimizer**: Wraps the framework's native optimizer to perform distributed gradient updates
3. **Utility Functions**: For broadcasting model parameters, callbacks for training, etc.

```mermaid
graph LR
    subgraph "User Model & Training Loop"
        Model["User Model"]
        Optimizer["Framework Optimizer"]
        TrainingLoop["Training Loop"]
    end
    
    subgraph "Horovod Integration"
        HVDInit["hvd.init()"]
        DistOptimizer["DistributedOptimizer(optimizer)"]
        BroadcastVariables["Broadcast Variables"]
        CollectiveOperations["Collective Operations"]
    end
    
    Model --> HVDInit
    Optimizer --> DistOptimizer
    HVDInit --> BroadcastVariables
    DistOptimizer --> CollectiveOperations
    BroadcastVariables --> TrainingLoop
```

Sources:
- [horovod/tensorflow/__init__.py:58-175](horovod/tensorflow/__init__.py:58-175)
- [horovod/torch/__init__.py:31-57](horovod/torch/__init__.py:31-57)
- [horovod/mxnet/mpi_ops.py:85-145](horovod/mxnet/mpi_ops.py:85-145)
- [horovod/keras/__init__.py:40-64](horovod/keras/__init__.py:40-64)

## Framework-Specific Integration

### TensorFlow Integration

The TensorFlow integration in Horovod uses TensorFlow's op extensions to implement distributed operations. The main components are:

1. **Core Operations**: `allreduce`, `allgather`, `broadcast`, etc. that work with TensorFlow tensors
2. **DistributedOptimizer**: Wraps a TensorFlow optimizer to use allreduce for gradient updates
3. **BroadcastGlobalVariablesHook**: For synchronizing model parameters across workers

```mermaid
graph TD
    subgraph "TensorFlow Integration"
        TFInit["hvd.init()"]
        TFAllreduce["hvd.allreduce(tensor)"]
        TFAllgather["hvd.allgather(tensor)"]
        TFBroadcast["hvd.broadcast(tensor, root_rank)"]
        TFDO["DistributedOptimizer(optimizer)"]
        TFBroadcastHook["BroadcastGlobalVariablesHook"]
    end
    
    subgraph "TensorFlow Components"
        TFOp["tf.Operation"]
        TFGrad["tf.GradientTape"]
        TFOptimizer["tf.Optimizer"]
        TFHook["tf.train.SessionRunHook"]
    end
    
    TFAllreduce --> TFOp
    TFAllgather --> TFOp
    TFBroadcast --> TFOp
    
    TFDO --> TFOptimizer
    TFDO --> TFAllreduce
    
    TFBroadcastHook --> TFHook
    TFGrad --> TFDO
```

Sources:
- [horovod/tensorflow/__init__.py:58-175](horovod/tensorflow/__init__.py:58-175)
- [horovod/tensorflow/__init__.py:551-628](horovod/tensorflow/__init__.py:551-628)
- [horovod/tensorflow/mpi_ops.py:114-157](horovod/tensorflow/mpi_ops.py:114-157)

### PyTorch Integration

PyTorch integration leverages PyTorch's C++ extensions and autograd system:

1. **Core Operations**: PyTorch versions of `allreduce`, `allgather`, `broadcast`, etc.
2. **DistributedOptimizer**: Wraps PyTorch optimizer to perform allreduce on gradients
3. **Autograd Integration**: Uses PyTorch's autograd to backpropagate through Horovod operations

```mermaid
graph TD
    subgraph "PyTorch Integration"
        PTInit["hvd.init()"]
        PTAllreduce["hvd.allreduce(tensor)"]
        PTAllgather["hvd.allgather(tensor)"]
        PTBroadcast["hvd.broadcast(tensor, root_rank)"]
        PTDO["DistributedOptimizer(optimizer)"]
        PTBroadcastParams["broadcast_parameters(model)"]
    end
    
    subgraph "PyTorch Components"
        PTTensor["torch.Tensor"]
        PTAutograd["torch.autograd.Function"]
        PTOptimizer["torch.optim.Optimizer"]
    end
    
    PTAllreduce --> PTAutograd
    PTAllreduce --> PTTensor
    PTAllgather --> PTTensor
    PTBroadcast --> PTTensor
    
    PTDO --> PTOptimizer
    PTDO --> PTAllreduce
    
    PTBroadcastParams --> PTBroadcast
```

Sources:
- [horovod/torch/__init__.py:31-57](horovod/torch/__init__.py:31-57)
- [horovod/torch/mpi_ops.py:107-257](horovod/torch/mpi_ops.py:107-257)
- [horovod/torch/adapter_v2.h:17-82](horovod/torch/adapter_v2.h:17-82)
- [horovod/torch/adapter_v2.cc:16-189](horovod/torch/adapter_v2.cc:16-189)

### MXNet Integration

MXNet integration provides:

1. **Core Operations**: MXNet versions of `allreduce`, `allgather`, `broadcast`, etc.
2. **Compatibility with MXNet's NDArray**: Operations work directly with MXNet's NDArray
3. **Efficient GPU Communication**: Integration with MXNet's engine for GPU operations

```mermaid
graph TD
    subgraph "MXNet Integration"
        MXInit["hvd.init()"]
        MXAllreduce["hvd.allreduce(tensor)"]
        MXAllgather["hvd.allgather(tensor)"]
        MXBroadcast["hvd.broadcast(tensor, root_rank)"]
    end
    
    subgraph "MXNet Components"
        MXNDArray["mx.nd.NDArray"]
        MXEngine["mx.Engine"]
        MXOptimizer["mx.Optimizer"]
    end
    
    MXAllreduce --> MXNDArray
    MXAllgather --> MXNDArray
    MXBroadcast --> MXNDArray
    
    MXAllreduce --> MXEngine
    MXAllgather --> MXEngine
    MXBroadcast --> MXEngine
```

Sources:
- [horovod/mxnet/mpi_ops.py:85-193](horovod/mxnet/mpi_ops.py:85-193)
- [horovod/mxnet/mpi_ops.cc:16-111](horovod/mxnet/mpi_ops.cc:16-111)
- [horovod/mxnet/adapter.h:17-80](horovod/mxnet/adapter.h:17-80)
- [horovod/mxnet/adapter.cc:16-147](horovod/mxnet/adapter.cc:16-147)

### Keras Integration

Keras integration builds on top of TensorFlow integration but provides additional Keras-specific features:

1. **DistributedOptimizer**: Wraps Keras optimizers for distributed training
2. **Callbacks**: Keras callbacks for broadcasting variables, learning rate scheduling, etc.
3. **Model Loading**: Utilities to load models with Horovod-wrapped optimizers

```mermaid
graph TD
    subgraph "Keras Integration"
        KEInit["hvd.init()"]
        KEDO["DistributedOptimizer(optimizer)"]
        KECallbacks["hvd.callbacks.*"]
        KELoadModel["hvd.load_model()"]
    end
    
    subgraph "Keras Components"
        KEOptimizer["keras.optimizers.Optimizer"]
        KECallback["keras.callbacks.Callback"]
        KEModel["keras.models.Model"]
    end
    
    KEDO --> KEOptimizer
    KECallbacks --> KECallback
    KELoadModel --> KEModel
    
    subgraph "TensorFlow Integration"
        TFOperations["TensorFlow Operations"]
    end
    
    KEDO --> TFOperations
    KECallbacks --> TFOperations
```

Sources:
- [horovod/keras/__init__.py:40-114](horovod/keras/__init__.py:40-114)
- [horovod/tensorflow/keras/__init__.py:49-142](horovod/tensorflow/keras/__init__.py:49-142)
- [horovod/_keras/__init__.py:30-146](horovod/_keras/__init__.py:30-146)

## The DistributedOptimizer

At the core of Horovod's framework integration is the `DistributedOptimizer`, which enables distributed gradient updates. For each framework, Horovod provides a specific implementation:

```mermaid
graph TD
    subgraph "Framework Native Optimizers"
        TFOpt["TensorFlow Optimizer"]
        PTOpt["PyTorch Optimizer"]
        MXOpt["MXNet Optimizer"]
        KEOpt["Keras Optimizer"]
    end
    
    subgraph "Horovod DistributedOptimizers"
        TFDO["TensorFlow DistributedOptimizer"]
        PTDO["PyTorch DistributedOptimizer"]
        MXDO["MXNet DistributedOptimizer"]
        KEDO["Keras DistributedOptimizer"]
    end
    
    subgraph "Horovod Operations"
        Allreduce["allreduce(gradients)"]
        GradAgg["Gradient Aggregation"]
    end
    
    TFOpt --> TFDO
    PTOpt --> PTDO
    MXOpt --> MXDO
    KEOpt --> KEDO
    
    TFDO --> Allreduce
    PTDO --> Allreduce
    MXDO --> Allreduce
    KEDO --> Allreduce
    
    Allreduce --> GradAgg
```

The common pattern for all DistributedOptimizers is:

1. Wrap the framework's native optimizer
2. Override the gradient computation method to compute gradients locally
3. Apply allreduce to average gradients across all workers
4. Apply the averaged gradients using the original optimizer

Sources:
- [horovod/tensorflow/__init__.py:652-705](horovod/tensorflow/__init__.py:652-705)
- [horovod/torch/mpi_ops.py:194-213](horovod/torch/mpi_ops.py:194-213)
- [horovod/keras/__init__.py:40-114](horovod/keras/__init__.py:40-114)
- [horovod/_keras/__init__.py:36-185](horovod/_keras/__init__.py:36-185)

## Gradient Aggregation

Horovod provides gradient aggregation mechanisms to optimize communication performance by accumulating gradients over multiple backward passes before performing allreduce:

```mermaid
graph TD
    subgraph "Gradient Accumulation"
        ComputeGrads["Compute Gradients"]
        AggregateLocal["Aggregate Locally"]
        Counter["Counter++"]
        CheckCounter["Counter == backward_passes_per_step?"]
        AllreduceGrads["Allreduce Gradients"]
        ApplyGrads["Apply Gradients"]
        ResetCounter["Reset Counter"]
    end
    
    ComputeGrads --> AggregateLocal
    AggregateLocal --> Counter
    Counter --> CheckCounter
    
    CheckCounter -->|"Yes"| AllreduceGrads
    CheckCounter -->|"No"| ComputeGrads
    
    AllreduceGrads --> ApplyGrads
    ApplyGrads --> ResetCounter
    ResetCounter --> ComputeGrads
```

Gradient aggregation is implemented for each framework with these components:

1. **LocalGradientAggregationHelper**: Manages gradient accumulation for TensorFlow
2. **LocalGradientAggregationHelperEager**: Similar, but for TensorFlow's eager execution mode
3. Framework-specific implementations for PyTorch, MXNet, and Keras

Sources:
- [horovod/tensorflow/gradient_aggregation.py:23-344](horovod/tensorflow/gradient_aggregation.py:23-344)
- [horovod/tensorflow/gradient_aggregation_eager.py:12-218](horovod/tensorflow/gradient_aggregation_eager.py:12-218)

## Tensor Adaptation

Each framework has a different tensor representation. Horovod provides adapters to convert between framework-specific tensors and Horovod's internal tensor representation:

```mermaid
graph LR
    subgraph "Framework Tensors"
        TFTensor["tf.Tensor"]
        PTTensor["torch.Tensor"]
        MXTensor["mx.nd.NDArray"]
    end
    
    subgraph "Horovod Adapters"
        TFAdapter["TensorFlow Adapter"]
        PTAdapter["PyTorch Adapter"]
        MXAdapter["MXNet Adapter"]
    end
    
    subgraph "Horovod Core"
        HVDTensor["Horovod Tensor"]
        HVDOps["Horovod Operations"]
    end
    
    TFTensor <--> TFAdapter
    PTTensor <--> PTAdapter
    MXTensor <--> MXAdapter
    
    TFAdapter <--> HVDTensor
    PTAdapter <--> HVDTensor
    MXAdapter <--> HVDTensor
    
    HVDTensor --> HVDOps
```

Each adapter implementation is responsible for:

1. Converting from framework tensors to Horovod tensors
2. Handling framework-specific device contexts (CPU/GPU)
3. Managing memory allocation and data access

Sources:
- [horovod/torch/adapter_v2.h:17-82](horovod/torch/adapter_v2.h:17-82)
- [horovod/torch/adapter_v2.cc:16-189](horovod/torch/adapter_v2.cc:16-189)
- [horovod/mxnet/adapter.h:17-80](horovod/mxnet/adapter.h:17-80)
- [horovod/mxnet/adapter.cc:16-147](horovod/mxnet/adapter.cc:16-147)

## Framework-specific Operations

Horovod implements several key collective operations for each framework. The common operations are:

| Operation | Purpose | TensorFlow | PyTorch | MXNet | Keras |
|-----------|---------|------------|---------|-------|-------|
| allreduce | Average or sum tensors across workers | ✓ | ✓ | ✓ | ✓ |
| allgather | Concatenate tensors from all workers | ✓ | ✓ | ✓ | ✓ |
| broadcast | Send tensor from root rank to all workers | ✓ | ✓ | ✓ | ✓ |
| reducescatter | Reduce and scatter tensors across workers | ✓ | ✓ | ✓ | ✓ |
| alltoall | Send different slices to different workers | ✓ | ✓ | ✓ | ✓ |

Each operation is implemented with framework-specific adaptations to handle tensor types, device placement, and integration with framework's execution model.

Sources:
- [horovod/tensorflow/__init__.py:58-468](horovod/tensorflow/__init__.py:58-468)
- [horovod/torch/mpi_ops.py:107-329](horovod/torch/mpi_ops.py:107-329)
- [horovod/mxnet/mpi_ops.py:85-193](horovod/mxnet/mpi_ops.py:85-193)
- [horovod/keras/__init__.py:195-265](horovod/keras/__init__.py:195-265)

## Usage Example Flow

The typical usage flow for Horovod with any framework follows this pattern:

```mermaid
sequenceDiagram
    participant User as User Code
    participant HVD as Horovod
    participant Framework as DL Framework
    
    User->>HVD: hvd.init()
    User->>Framework: Create model
    User->>Framework: Create optimizer
    User->>HVD: Wrap with DistributedOptimizer
    User->>HVD: Broadcast variables from rank 0
    
    loop Training Loop
        User->>Framework: Forward pass
        Framework->>Framework: Compute loss
        Framework->>Framework: Backward pass (compute gradients)
        Framework->>HVD: DistributedOptimizer allreduces gradients
        HVD->>HVD: Average gradients across workers
        HVD->>Framework: Return averaged gradients
        Framework->>Framework: Apply gradients to model
    end
```

Sources:
- [test/parallel/test_tensorflow2_keras.py:65-138](test/parallel/test_tensorflow2_keras.py:65-138)
- [test/parallel/test_tensorflow_keras.py:63-121](test/parallel/test_tensorflow_keras.py:63-121)

## Summary

Horovod's framework integration provides a consistent interface across TensorFlow, PyTorch, MXNet, and Keras, enabling distributed training with minimal code changes. The key components of this integration are:

1. Framework-specific adapters that bridge between Horovod's core operations and each framework's tensor types and execution model
2. DistributedOptimizer implementations that wrap framework optimizers to perform distributed gradient updates
3. Collective operations (allreduce, allgather, broadcast, etc.) implemented for each framework
4. Gradient aggregation mechanisms to optimize communication performance
5. Utilities for model synchronization and loading

This design allows users to scale their deep learning models to multiple GPUs and nodes while maintaining the familiar programming model of their preferred framework.

---

# Page: Communication Backends

# Communication Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/Utilities.cmake](cmake/Utilities.cmake)
- [horovod/common/common.h](horovod/common/common.h)
- [horovod/common/operations.cc](horovod/common/operations.cc)
- [horovod/common/operations.h](horovod/common/operations.h)
- [horovod/common/ops/gpu_operations.cc](horovod/common/ops/gpu_operations.cc)
- [horovod/common/ops/gpu_operations.h](horovod/common/ops/gpu_operations.h)
- [horovod/common/ops/mpi_gpu_operations.cc](horovod/common/ops/mpi_gpu_operations.cc)
- [horovod/common/ops/mpi_gpu_operations.h](horovod/common/ops/mpi_gpu_operations.h)
- [horovod/common/ops/nccl_operations.cc](horovod/common/ops/nccl_operations.cc)
- [horovod/common/ops/nccl_operations.h](horovod/common/ops/nccl_operations.h)
- [horovod/mxnet/CMakeLists.txt](horovod/mxnet/CMakeLists.txt)
- [horovod/spark/keras/tensorflow.py](horovod/spark/keras/tensorflow.py)
- [horovod/tensorflow/CMakeLists.txt](horovod/tensorflow/CMakeLists.txt)
- [horovod/tensorflow/mpi_ops.cc](horovod/tensorflow/mpi_ops.cc)
- [horovod/tensorflow/xla_mpi_ops.cc](horovod/tensorflow/xla_mpi_ops.cc)
- [horovod/torch/CMakeLists.txt](horovod/torch/CMakeLists.txt)
- [horovod/torch/mpi_ops_v2.cc](horovod/torch/mpi_ops_v2.cc)
- [test/parallel/test_torch.py](test/parallel/test_torch.py)

</details>



Horovod enables distributed deep learning by leveraging various communication backends to efficiently exchange data between processes. This page documents the different communication backends supported by Horovod, how they interact with the system, and how to configure them for optimal performance.

For information about collective operations that use these backends, see [Communication Operations](#5.1).

## Overview

Horovod's architecture separates communication responsibilities into two main categories:
1. **Controllers**: Responsible for coordinating work between Horovod processes
2. **Tensor Operations**: Perform the actual data exchange (allreduce, allgather, broadcast, etc.)

Both categories can use different backend libraries, and their selection impacts performance significantly depending on your hardware and network configuration.

```mermaid
flowchart TD
    subgraph "Horovod Architecture"
        Application["Deep Learning Application"]
        Framework["Framework Integration (TensorFlow/PyTorch/MXNet)"]
        HorovodOps["Horovod Operations (allreduce/allgather/etc)"]
        
        subgraph "Communication Backends"
            Controllers["Controllers (MPI/Gloo)"]
            TensorOps["Tensor Operations (NCCL/MPI/Gloo/oneCCL)"]
        end
        
        Hardware["Hardware (CPU/GPU/Network)"]
        
        Application --> Framework
        Framework --> HorovodOps
        HorovodOps --> Controllers
        HorovodOps --> TensorOps
        Controllers --> Hardware
        TensorOps --> Hardware
    end
```

Sources: 
- [horovod/common/operations.cc:113-145](horovod/common/operations.cc:113-145)
- [README.rst:165-168](README.rst:165-168)

## Communication Controllers

Controllers coordinate the distributed execution by managing operations like initialization, synchronization, and process set management. Horovod requires at least one controller to be enabled.

### MPI Controller

MPI (Message Passing Interface) is the original controller for Horovod. It's a standardized communication protocol designed for high-performance computing.

**Key Features:**
- Mature ecosystem with broad hardware support
- Optimized for HPC environments
- Supports various network interfaces (InfiniBand, RoCE, TCP)

### Gloo Controller

Gloo is a more recent controller developed by Facebook that doesn't require additional dependencies besides CMake.

**Key Features:**
- Easier to install (no external MPI dependency)
- Required for elastic/fault-tolerant training
- Nearly identical performance to MPI when used with NCCL

```mermaid
flowchart LR
    subgraph "Controller Selection"
        Init["horovod.init()"]
        HorovodRun["horovodrun command"]
        
        subgraph "Controllers"
            MPI["MPI Controller"]
            Gloo["Gloo Controller"]
        end
        
        Init --> MPI
        Init --> Gloo
        HorovodRun --> MPI
        HorovodRun --> Gloo
        
        MPI --> MPIComm["MPI Communicator"]
        Gloo --> GlooContext["Gloo Context"]
    end
```

Sources:
- [horovod/common/operations.cc:355-379](horovod/common/operations.cc:355-379)
- [horovod/common/operations.cc:417-448](horovod/common/operations.cc:417-448)
- [docs/install.rst:113-149](docs/install.rst:113-149)

## Tensor Operation Backends

Tensor operation backends handle the actual data movement for operations like allreduce, allgather, and broadcast. The optimal backend depends on your hardware and operation types.

### NCCL

NCCL (NVIDIA Collective Communications Library) is highly optimized for NVIDIA GPUs and recommended for GPU operations.

**Key Features:**
- Best performance for GPU-to-GPU communication
- Optimized for NVIDIA GPUs (with ROCm support for AMD GPUs)
- Supports various operations: Allreduce, Allgather, Broadcast, Alltoall
- Direct GPU-to-GPU transfers (GPUDirect RDMA) when available

**Implementation Details:**
- Provides specialized kernels for collective operations directly on GPU memory
- Can be combined with hierarchical approaches for multi-node scaling
- Requires NCCL 2.7.0+ for the Alltoall operation

```mermaid
flowchart TD
    subgraph "NCCL Operations"
        AllreduceOp["NCCLAllreduce"]
        AllgatherOp["NCCLAllgather"]
        BroadcastOp["NCCLBroadcast"]
        AlltoallOp["NCCLAlltoall"]
        ReducescatterOp["NCCLReducescatter"]
        
        GPUContext["GPUContext"]
        NCCLContext["NCCLContext"]
        
        AllreduceOp --> NCCLContext
        AllgatherOp --> NCCLContext
        BroadcastOp --> NCCLContext
        AlltoallOp --> NCCLContext
        ReducescatterOp --> NCCLContext
        
        NCCLContext --> NCCLComm["ncclComm_t"]
        AllreduceOp --> GPUContext
        AllgatherOp --> GPUContext
        BroadcastOp --> GPUContext
        AlltoallOp --> GPUContext
        ReducescatterOp --> GPUContext
    end
```

Sources:
- [horovod/common/ops/nccl_operations.h:84-330](horovod/common/ops/nccl_operations.h:84-330)
- [horovod/common/ops/nccl_operations.cc:34-169](horovod/common/ops/nccl_operations.cc:34-169)
- [docs/gpus.rst:11-20](docs/gpus.rst:11-20)

### MPI

MPI can be used for both CPU and GPU operations, though it's generally outperformed by NCCL for GPU operations.

**Key Features:**
- Works on both CPU and GPU
- Broader hardware support than NCCL
- Typically better than Gloo for CPU operations

**Implementation Details:**
- Uses MPI's built-in collective operations
- GPU operations require memory copying between host and device
- Performance varies based on the specific MPI implementation used

```mermaid
flowchart TD
    subgraph "MPI Operations"
        MPIAllreduce["MPI_Allreduce()"]
        MPIAllgather["MPI_Allgather()"]
        MPIBroadcast["MPI_Bcast()"]
        MPIAlltoall["MPI_Alltoall()"]
        
        MPIGPUOps["MPI_GPU Operations Classes"]
        
        MPIGPUOps --> MPIAllreduce
        MPIGPUOps --> MPIAllgather
        MPIGPUOps --> MPIBroadcast
        MPIGPUOps --> MPIAlltoall
        
        MPIGPUOps --> GPUContext
    end
```

Sources:
- [horovod/common/ops/mpi_gpu_operations.h:26-64](horovod/common/ops/mpi_gpu_operations.h:26-64)
- [horovod/common/ops/mpi_gpu_operations.cc:31-122](horovod/common/ops/mpi_gpu_operations.cc:31-122)
- [docs/gpus.rst:72-91](docs/gpus.rst:72-91)

### Gloo

Gloo provides CPU operation capabilities and comes included with Horovod.

**Key Features:**
- No external dependencies
- Works on systems without MPI
- Used as fallback for CPU operations when controller is Gloo

**Implementation Details:**
- Provides implementations for all collective operations
- Generally slower than MPI for CPU operations
- Simpler installation requirements

### oneCCL

oneCCL (oneAPI Collective Communications Library) is Intel's library for accelerated collective operations on CPU.

**Key Features:**
- Optimized for Intel CPUs
- Provides accelerated collective operations
- Can outperform MPI and Gloo on Intel hardware

## Backend Selection and Configuration

Horovod provides environment variables to control which backends are used:

| Environment Variable | Description |
|----------------------|-------------|
| `HOROVOD_GPU_OPERATIONS` | Framework for GPU tensor operations (NCCL, MPI) |
| `HOROVOD_GPU_ALLREDUCE` | Framework for GPU tensor allreduce (NCCL, MPI) |
| `HOROVOD_GPU_ALLGATHER` | Framework for GPU tensor allgather (NCCL, MPI) |
| `HOROVOD_GPU_BROADCAST` | Framework for GPU tensor broadcast (NCCL, MPI) |
| `HOROVOD_GPU_ALLTOALL` | Framework for GPU tensor alltoall (NCCL, MPI) |
| `HOROVOD_CPU_OPERATIONS` | Framework for CPU tensor operations (MPI, GLOO, CCL) |
| `HOROVOD_WITH_MPI` | Require that Horovod is built with MPI support |
| `HOROVOD_WITHOUT_MPI` | Skip building with MPI support |
| `HOROVOD_WITH_GLOO` | Require that Horovod is built with Gloo support |
| `HOROVOD_WITHOUT_GLOO` | Skip building with Gloo support |

Sources:
- [horovod/common/common.h:136-150](horovod/common/common.h:136-150)
- [docs/install.rst:157-171](docs/install.rst:157-171)
- [docs/install.rst:232-253](docs/install.rst:232-253)

## Backend Selection Logic

Horovod uses a priority-based system to determine which backend to use for operations. The selection logic is implemented in the `CreateOperationManager` function:

```mermaid
flowchart TD
    Start["Start Operation"]
    CheckEnv["Check Environment Variables"]
    
    subgraph "GPU Operations"
        IsGPU{"Is GPU Operation?"}
        HasNCCL{"Is NCCL Available?"}
        GPUWithNCCL["Use NCCL"]
        GPUWithMPI["Use MPI"]
        GPUWithGloo["Use Gloo"]
    end
    
    subgraph "CPU Operations"
        IsCPU{"Is CPU Operation?"}
        CPUBackend{"Which CPU Backend?"}
        CPUWithMPI["Use MPI"]
        CPUWithGloo["Use Gloo"]
        CPUWithCCL["Use oneCCL"]
    end
    
    Start --> CheckEnv
    CheckEnv --> IsGPU
    
    IsGPU -->|Yes| HasNCCL
    HasNCCL -->|Yes| GPUWithNCCL
    HasNCCL -->|No| GPUWithMPI
    
    IsGPU -->|No| IsCPU
    IsCPU -->|Yes| CPUBackend
    CPUBackend -->|MPI| CPUWithMPI
    CPUBackend -->|Gloo| CPUWithGloo
    CPUBackend -->|CCL| CPUWithCCL
```

The operation manager creates a list of operations for each type (allreduce, allgather, etc.) and checks them in sequence during execution. The first enabled operation for a given type will be used.

Sources:
- [horovod/common/operations.cc:146-273](horovod/common/operations.cc:146-273)

## Performance Considerations

Choosing the right communication backend significantly impacts performance:

### GPU Training
- **NCCL** is strongly recommended for GPU operations on NVIDIA hardware
- Use **GPUDirect RDMA** when available for best performance
- For multi-node scaling, **hierarchical allreduce** can improve performance

### CPU Training
- **MPI** typically provides the best performance for CPU operations
- **oneCCL** can be faster on Intel hardware
- **Gloo** is a viable alternative when MPI is not available

### Mixed CPU/GPU Training
- NCCL for GPU operations with MPI or Gloo for CPU operations is recommended
- Some models with high computation-to-communication ratio may benefit from doing allreduce on CPU

```mermaid
flowchart LR
    subgraph "Backend Selection Guide"
        Start["Start"]
        
        GPUorCPU{"Using GPUs?"}
        
        subgraph "GPU Path"
            NVIDIAorAMD{"NVIDIA or AMD?"}
            NVIDIABackend["Use NCCL"]
            AMDBackend["Use ROCm+NCCL"]
        end
        
        subgraph "CPU Path"
            IntelCPU{"Intel CPU?"}
            IntelBackend["Consider oneCCL"]
            MPIAvailable{"MPI Available?"}
            UseMPI["Use MPI"]
            UseGloo["Use Gloo"]
        end
        
        Start --> GPUorCPU
        
        GPUorCPU -->|GPU| NVIDIAorAMD
        NVIDIAorAMD -->|NVIDIA| NVIDIABackend
        NVIDIAorAMD -->|AMD| AMDBackend
        
        GPUorCPU -->|CPU| IntelCPU
        IntelCPU -->|Yes| IntelBackend
        IntelCPU -->|No| MPIAvailable
        MPIAvailable -->|Yes| UseMPI
        MPIAvailable -->|No| UseGloo
    end
```

Sources:
- [docs/gpus.rst:11-69](docs/gpus.rst:11-69)
- [docs/install.rst:157-196](docs/install.rst:157-196)

## Troubleshooting Communication Backends

Common issues with communication backends:

1. **NCCL issues:**
   - Missing CUDA libraries during installation
   - Use CUDA stub drivers for containerized environments without GPUs

2. **MPI issues:**
   - MPI not found in PATH during installation
   - MPI libraries not in LD_LIBRARY_PATH
   - Outdated MPI version (recommended: Open MPI >=4.0.0)

3. **Backend conflicts:**
   - Mixing NCCL allreduce with MPI GPU allgather can cause deadlocks
   - Use `HOROVOD_ALLOW_MIXED_GPU_IMPL=1` if needed, but be cautious

Sources:
- [docs/troubleshooting.rst:23-68](docs/troubleshooting.rst:23-68)
- [docs/troubleshooting.rst:65-136](docs/troubleshooting.rst:65-136)
- [docs/install.rst:252](docs/install.rst:252)

## Checking Backend Availability

To check which backends are available in your Horovod installation:

```bash
horovodrun --check-build
```

This will show all enabled features, including available communication backends.

Sources:
- [docs/install.rst:201-217](docs/install.rst:201-217)

---

# Page: Setup and Installation

# Setup and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/gen-pipeline.sh](.buildkite/gen-pipeline.sh)
- [Dockerfile.test.cpu](Dockerfile.test.cpu)
- [Dockerfile.test.gpu](Dockerfile.test.gpu)
- [README.rst](README.rst)
- [docker-compose.test.yml](docker-compose.test.yml)
- [docs/gpus.rst](docs/gpus.rst)
- [docs/index.rst](docs/index.rst)
- [docs/install.rst](docs/install.rst)
- [docs/summary.rst](docs/summary.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [setup.py](setup.py)

</details>



This document provides a comprehensive guide to setting up and installing Horovod in various environments. It covers prerequisite requirements, installation methods, configuration options for different frameworks, and troubleshooting common issues. For build system details and CMake configuration options, see [Build Process](#3.1).

## Overview

Horovod is a distributed deep learning training framework that supports TensorFlow, Keras, PyTorch, and Apache MXNet. The installation process involves choosing the appropriate frameworks and communication backends based on your requirements.

```mermaid
flowchart TD
    subgraph "Installation Flow"
        start["Choose Installation Environment"]
        reqs["Install Prerequisites"]
        frameworks["Select Frameworks"]
        backends["Choose Communication Backends"]
        install["Install Horovod"]
        verify["Verify Installation"]
        
        start --> reqs
        reqs --> frameworks
        frameworks --> backends
        backends --> install
        install --> verify
    end
    
    subgraph "Supported Frameworks"
        tf["TensorFlow (≥1.15.0)"]
        keras["Keras (≥2.0.8)"]
        pytorch["PyTorch (≥1.5.0)"]
        mxnet["MXNet (≥1.4.1)"]
    end
    
    subgraph "Communication Backends"
        mpi["MPI"]
        gloo["Gloo"]
        oneccl["oneCCL"]
    end
    
    subgraph "Tensor Operations"
        cpu["CPU Operations"]
        gpu["GPU Operations (NCCL)"]
    end
    
    frameworks --> tf & keras & pytorch & mxnet
    backends --> mpi & gloo & oneccl
    install --> cpu & gpu
```

Sources: [README.rst:116-153](). [docs/install.rst:1-61]().

## System Requirements

Horovod requires the following components to be installed on your system:

| Requirement | Description | Minimum Version |
|-------------|-------------|----------------|
| Operating System | GNU Linux or macOS | - |
| Python | Python interpreter | 3.6+ |
| C++ Compiler | Support for C++14 (C++17 for TF 2.10+) | g++-5+ or equivalent |
| CMake | Build system | 3.13+ |
| Framework | At least one of: TensorFlow, PyTorch, MXNet | TF (≥1.15.0), PyTorch (≥1.5.0), MXNet (≥1.4.1) |
| Communication | MPI (optional) or Gloo (included) | - |
| GPU Support (optional) | NCCL for GPU operations | NCCL 2+ |

Horovod does not support Windows.

Sources: [docs/install.rst:6-26]().

## Basic Installation

### CPU-only Installation

For basic CPU-only installation, use pip:

```bash
pip install horovod
```

You can also specify which framework support you need:

```bash
pip install horovod[tensorflow,keras,pytorch,mxnet]
```

Or install with all frameworks:

```bash
pip install horovod[all-frameworks]
```

Sources: [README.rst:116-143](), [docs/install.rst:36-49]().

### GPU Installation

For GPU support, you need to specify the GPU operations during installation:

```bash
HOROVOD_GPU_OPERATIONS=NCCL pip install horovod
```

If you installed NCCL in a custom location:

```bash
HOROVOD_NCCL_HOME=/path/to/nccl HOROVOD_GPU_OPERATIONS=NCCL pip install horovod
```

Sources: [README.rst:145-151](), [docs/gpus.rst:41-55]().

## Installation Configuration Options

### Environment Variables

Horovod's build process can be customized using environment variables:

| Variable | Purpose | Example Value |
|----------|---------|--------------|
| HOROVOD_WITH_TENSORFLOW | Enable TensorFlow support | 1 |
| HOROVOD_WITH_PYTORCH | Enable PyTorch support | 1 |
| HOROVOD_WITH_MXNET | Enable MXNet support | 1 |
| HOROVOD_WITHOUT_TENSORFLOW | Disable TensorFlow support | 1 |
| HOROVOD_WITHOUT_PYTORCH | Disable PyTorch support | 1 |
| HOROVOD_WITHOUT_MXNET | Disable MXNet support | 1 |
| HOROVOD_WITH_MPI | Force build with MPI support | 1 |
| HOROVOD_WITHOUT_MPI | Disable MPI support | 1 |
| HOROVOD_WITH_GLOO | Force build with Gloo support | 1 |
| HOROVOD_WITHOUT_GLOO | Disable Gloo support | 1 |
| HOROVOD_GPU_OPERATIONS | Set default GPU operations | NCCL |
| HOROVOD_CPU_OPERATIONS | Set default CPU operations | MPI, GLOO, CCL |
| HOROVOD_GPU | Specify GPU type | CUDA, ROCM |
| HOROVOD_CMAKE | Custom CMake executable path | /path/to/cmake |
| HOROVOD_BUILD_ARCH_FLAGS | Custom architecture flags | -mavx2 -mfma |

Sources: [CMakeLists.txt:104-120](), [docs/install.rst:52-65](), [setup.py:214-252]().

### Framework-specific Installation

#### TensorFlow

To install Horovod with TensorFlow support:

```bash
HOROVOD_WITH_TENSORFLOW=1 pip install horovod[tensorflow]
```

#### PyTorch

To install Horovod with PyTorch support:

```bash
HOROVOD_WITH_PYTORCH=1 pip install horovod[pytorch]
```

#### MXNet

To install Horovod with MXNet support:

```bash
HOROVOD_WITH_MXNET=1 pip install horovod[mxnet]
```

Sources: [docs/install.rst:50-87]().

## Installation Architecture

The following diagram illustrates the components and dependencies involved in the Horovod installation:

```mermaid
graph TD
    subgraph "Horovod Installation Components"
        HVD["Horovod Core"]
        CMake["CMake Build System"]
        Cxx["C++ Compiler (g++5+)"]
        Py["Python 3.6+"]
        
        subgraph "Communication Controllers"
            MPI["MPI Controller"]
            Gloo["Gloo Controller"]
        end
        
        subgraph "Framework Support"
            TF["TensorFlow Support"]
            PT["PyTorch Support"]
            MX["MXNet Support"]
            KE["Keras Support"]
        end
        
        subgraph "Tensor Operations"
            CPU_OPS["CPU Operations"]
            GPU_OPS["GPU Operations"]
        end
        
        subgraph "GPU Support"
            NCCL["NCCL"]
            CUDA["CUDA Libraries"]
            ROCm["ROCm Libraries"]
        end
    end
    
    HVD --> CMake
    HVD --> Cxx
    HVD --> Py
    
    HVD --> MPI
    HVD --> Gloo
    
    HVD --> TF
    HVD --> PT
    HVD --> MX
    HVD --> KE
    
    HVD --> CPU_OPS
    HVD --> GPU_OPS
    
    GPU_OPS --> NCCL
    NCCL --> CUDA
    NCCL -.-> ROCm
```

Sources: [setup.py:157-188](), [CMakeLists.txt:152-244]().

## Communication Backends

### MPI

MPI is the original controller for Horovod. To use it, you need to install an MPI implementation such as Open MPI:

```bash
# Install Open MPI
# Example for Ubuntu
sudo apt-get install openmpi-bin libopenmpi-dev

# Then install Horovod with MPI support
HOROVOD_WITH_MPI=1 pip install horovod
```

Sources: [docs/install.rst:120-136]().

### Gloo

Gloo is a more recent controller that doesn't require additional dependencies besides CMake. It's included with Horovod and provides similar performance to MPI when used with NCCL:

```bash
# Install Horovod with Gloo support
HOROVOD_WITH_GLOO=1 pip install horovod
```

Gloo is required for using Horovod's elastic/fault-tolerant features.

Sources: [docs/install.rst:137-156]().

### oneCCL

Intel's oneCCL is an option for accelerated collective operations on CPU:

```bash
# Set oneCCL as the CPU operation backend
HOROVOD_CPU_OPERATIONS=CCL pip install horovod
```

Sources: [docs/install.rst:192-199](), [CMakeLists.txt:257-266]().

## GPU Support Configuration

Horovod supports GPU operations through NCCL for both CUDA (NVIDIA) and ROCm (AMD) GPUs:

```mermaid
flowchart LR
    subgraph "GPU Support Configuration"
        direction TB
        subgraph "GPU Types"
            CUDA["NVIDIA CUDA"]
            ROCm["AMD ROCm"]
        end
        
        subgraph "Operations"
            Allreduce["allreduce"]
            Allgather["allgather"]
            Broadcast["broadcast"] 
            Alltoall["alltoall"]
            ReduceScatter["reducescatter"]
        end
        
        subgraph "Backends"
            NCCL["NCCL Backend"]
            MPI_GPU["MPI GPU Backend"]
        end
    end
    
    CUDA --> NCCL
    ROCm --> NCCL
    
    NCCL --> Allreduce & Allgather & Broadcast & Alltoall & ReduceScatter
    MPI_GPU -.-> Allreduce & Allgather & Broadcast & Alltoall & ReduceScatter
    
    HOROVOD_GPU["HOROVOD_GPU=CUDA/ROCM"] --> CUDA
    HOROVOD_GPU --> ROCm
    
    HOROVOD_GPU_OPERATIONS["HOROVOD_GPU_OPERATIONS=NCCL/MPI"] --> NCCL
    HOROVOD_GPU_OPERATIONS --> MPI_GPU
```

To configure specific GPU operations, you can use these environment variables:

| Variable | Purpose | Options |
|----------|---------|---------|
| HOROVOD_GPU | GPU type | CUDA (default), ROCM |
| HOROVOD_GPU_ALLREDUCE | Algorithm for allreduce | NCCL, MPI, DDL |
| HOROVOD_GPU_ALLGATHER | Algorithm for allgather | NCCL, MPI |
| HOROVOD_GPU_BROADCAST | Algorithm for broadcast | NCCL, MPI |
| HOROVOD_GPU_ALLTOALL | Algorithm for alltoall | NCCL, MPI |
| HOROVOD_GPU_REDUCESCATTER | Algorithm for reducescatter | NCCL, MPI |

Or set all operations at once:

```bash
HOROVOD_GPU_OPERATIONS=NCCL pip install horovod
```

For NVIDIA GPUs, make sure NCCL is installed:

```bash
# Install NCCL (if using package manager)
sudo apt install libnccl2 libnccl-dev
```

Sources: [docs/gpus.rst:1-62](), [CMakeLists.txt:109-121](), [CMakeLists.txt:196-214]().

## Docker Installation

Horovod provides Dockerfiles for testing different configurations:

```bash
# Pull a pre-built image (example)
docker pull horovod/horovod:latest

# Or build your own using the provided Dockerfiles
docker build -t horovod:custom -f Dockerfile.cpu .
```

The Docker containers include all dependencies and frameworks required for Horovod. The test Dockerfiles (`Dockerfile.test.cpu` and `Dockerfile.test.gpu`) provide examples of comprehensive setups.

```mermaid
graph TD
    subgraph "Docker Installation Options"
        CPU["Dockerfile.test.cpu<br>CPU-only container"]
        GPU["Dockerfile.test.gpu<br>GPU-enabled container"]
        
        subgraph "Components Installed"
            PY["Python"]
            MPI["Open MPI/MPICH/oneCCL"]
            Frameworks["TensorFlow/PyTorch/MXNet"]
            NCCL["NCCL (GPU only)"]
            Gloo["Gloo"]
        end
        
        subgraph "Configuration Options"
            Versions["Framework Versions"]
            GPUOps["GPU Operations"]
            MPIKind["MPI Kind"]
        end
    end
    
    CPU --> PY & MPI & Frameworks & Gloo
    GPU --> PY & MPI & Frameworks & NCCL & Gloo
    
    CPU -.-> Versions & MPIKind
    GPU -.-> Versions & GPUOps & MPIKind
```

Sources: [Dockerfile.test.cpu:1-313](), [Dockerfile.test.gpu:1-287](), [docker-compose.test.yml:1-284]().

## Installation Verification

After installation, you can verify that Horovod was installed correctly:

```bash
# Check Horovod installation
pip list | grep horovod

# Run a simple test (if MPI is installed)
horovodrun --check-build
```

If you want to see which frameworks and communication backends are supported in your installation:

```python
import horovod.tensorflow as hvd
hvd.init()
print("Horovod Rank:", hvd.rank())
print("Horovod Size:", hvd.size())
print("Horovod Local Rank:", hvd.local_rank())
```

Sources: [README.rst:280-295]().

## Troubleshooting Common Installation Issues

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Missing frameworks | Ensure required frameworks are installed before installing Horovod |
| CMake errors | Install CMake 3.13+ or set HOROVOD_CMAKE to a valid executable |
| MPI errors | Install an MPI implementation or set HOROVOD_WITHOUT_MPI=1 |
| NCCL errors | Ensure NCCL is installed or set path with HOROVOD_NCCL_HOME |
| Compiler errors | Install g++-5+ or set the correct compiler for C++14/C++17 support |
| GPU library errors | Check that the appropriate CUDA/ROCm libraries are installed |
| Import errors | Ensure all prerequisites and dependencies are properly installed |

For TensorFlow import errors during installation, check:
1. Is TensorFlow installed?
2. Are CUDA libraries available (for GPU installations)?

For CUDA stub drivers in containers:

```bash
# Temporary add stub drivers to ld.so.cache
ldconfig /usr/local/cuda/lib64/stubs
```

Sources: [docs/troubleshooting.rst:1-52]().

## Installation for Specific Environments

### Spark Integration

To install Horovod with Spark integration:

```bash
pip install horovod[spark]
```

This will install additional dependencies required for using Horovod with Apache Spark.

Sources: [docs/install.rst:102-112](), [setup.py:246-250]().

### Ray Integration

For Ray support:

```bash
pip install horovod[ray]
```

Sources: [setup.py:250]().

### Cloud and Kubernetes

For running in cloud environments or on Kubernetes, refer to the Horovod documentation for specific platforms. Horovod supports various deployment options including:

- Kubernetes with Helm Chart
- Kubeflow MPI Operator
- IBM FfDL
- Polyaxon

Sources: [README.rst:295-305]().

---

# Page: Build Process

# Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/gen-pipeline.sh](.buildkite/gen-pipeline.sh)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile.test.cpu](Dockerfile.test.cpu)
- [Dockerfile.test.gpu](Dockerfile.test.gpu)
- [cmake/Utilities.cmake](cmake/Utilities.cmake)
- [docker-compose.test.yml](docker-compose.test.yml)
- [horovod/mxnet/CMakeLists.txt](horovod/mxnet/CMakeLists.txt)
- [horovod/spark/keras/tensorflow.py](horovod/spark/keras/tensorflow.py)
- [horovod/tensorflow/CMakeLists.txt](horovod/tensorflow/CMakeLists.txt)
- [horovod/tensorflow/xla_mpi_ops.cc](horovod/tensorflow/xla_mpi_ops.cc)
- [horovod/torch/CMakeLists.txt](horovod/torch/CMakeLists.txt)
- [setup.py](setup.py)

</details>



This page provides a detailed overview of Horovod's build process, including build dependencies, configuration options, and compilation workflow. It explains how Horovod builds its C++ components and integrates with various deep learning frameworks and communication backends.

For information about Docker container usage, see [Docker Containers](#3.2).

## Build System Architecture

Horovod uses a hybrid build system that combines Python's setuptools with CMake to build and install the project. The build process coordinates the detection and integration of various deep learning frameworks and communication backends.

```mermaid
graph TD
    subgraph "Entry Point"
        setuppy["setup.py\nPython setuptools"]
    end
    
    subgraph "Build System"
        cmake["CMakeLists.txt\nMain configuration"]
        custom_build["custom_build_ext\nInvokes CMake"]
        framework_cmake["Framework-specific\nCMakeLists.txt files"]
    end
    
    subgraph "Framework Libraries"
        tf_lib["tensorflow_mpi_lib\n(horovod.tensorflow.mpi_lib)"]
        torch_lib["torch_mpi_lib_v2\n(horovod.torch.mpi_lib_v2)"]
        mxnet_lib["mxnet_mpi_lib\n(horovod.mxnet.mpi_lib)"]
    end
    
    setuppy --> custom_build
    custom_build --> cmake
    cmake --> framework_cmake
    framework_cmake --> tf_lib
    framework_cmake --> torch_lib
    framework_cmake --> mxnet_lib
```

Sources: [setup.py:43-48](), [setup.py:99-146](), [CMakeLists.txt:1-142]()

## Build Process Flow

The following diagram shows the main steps in the Horovod build process:

```mermaid
sequenceDiagram
    participant User
    participant Setup as setup.py
    participant CMake
    participant Compiler
    
    User->>Setup: pip install horovod
    Setup->>Setup: Parse environment variables
    Setup->>CMake: Configure build
    
    CMake->>CMake: Detect frameworks (TF, PyTorch, MXNet)
    CMake->>CMake: Detect communication backends (MPI, NCCL, Gloo)
    CMake->>CMake: Configure GPU support (CUDA/ROCm)
    
    CMake->>Compiler: Generate build files
    Compiler->>Compiler: Compile C++ code
    Compiler->>Setup: Return compiled extensions
    
    Setup->>User: Install Python package with extensions
```

Sources: [setup.py:99-146](), [CMakeLists.txt:17-38]()

## Build Configuration Options

Horovod's build process can be extensively customized through environment variables. These variables control which frameworks and communication backends are included in the build.

### Core Build Options

| Environment Variable | Description | Default |
|----------------------|-------------|---------|
| `HOROVOD_WITH_TENSORFLOW` | Build with TensorFlow support | Auto-detected |
| `HOROVOD_WITHOUT_TENSORFLOW` | Build without TensorFlow support | `0` |
| `HOROVOD_WITH_PYTORCH` | Build with PyTorch support | Auto-detected |
| `HOROVOD_WITHOUT_PYTORCH` | Build without PyTorch support | `0` |
| `HOROVOD_WITH_MXNET` | Build with MXNet support | Auto-detected |
| `HOROVOD_WITHOUT_MXNET` | Build without MXNet support | `0` |
| `HOROVOD_DEBUG` | Build in debug mode | `0` |
| `HOROVOD_SKIP_COMPILE` | Skip compilation of C++ components | `0` |

Sources: [setup.py:98-102](), [setup.py:157-207](), [CMakeLists.txt:108-109]()

### Communication Backend Options

| Environment Variable | Description | Default |
|----------------------|-------------|---------|
| `HOROVOD_WITH_MPI` | Require MPI to be available | `0` |
| `HOROVOD_WITHOUT_MPI` | Build without MPI support | `0` |
| `HOROVOD_WITH_GLOO` | Build with Gloo support | `1` |
| `HOROVOD_WITHOUT_GLOO` | Build without Gloo support | `0` |
| `HOROVOD_CPU_OPERATIONS` | Set default CPU operation | Auto-detected (MPI > Gloo) |
| `HOROVOD_GPU_OPERATIONS` | Set default GPU operation | Auto-detected (NCCL > MPI) |

Sources: [CMakeLists.txt:132-150](), [CMakeLists.txt:293-341]()

### GPU Support Options

| Environment Variable | Description | Default |
|----------------------|-------------|---------|
| `HOROVOD_GPU` | Set GPU toolkit (`CUDA` or `ROCM`) | Auto-detected |
| `HOROVOD_CUDA_HOME` | Path to CUDA installation | Auto-detected |
| `HOROVOD_NCCL_HOME` | Path to NCCL installation | Auto-detected |
| `HOROVOD_GPU_ALLREDUCE` | GPU allreduce algorithm (`NCCL`, `MPI`) | `NCCL` (if available) |
| `HOROVOD_GPU_ALLGATHER` | GPU allgather algorithm (`NCCL`, `MPI`) | `NCCL` (if available) |
| `HOROVOD_GPU_BROADCAST` | GPU broadcast algorithm (`NCCL`, `MPI`) | `NCCL` (if available) |

Sources: [CMakeLists.txt:104-121](), [CMakeLists.txt:152-214]()

## Framework Detection and Integration

During the build process, Horovod detects which deep learning frameworks are installed and builds the corresponding extensions.

```mermaid
graph TD
    subgraph "Framework Detection"
        setupPy["setup.py"]
        cmake["CMakeLists.txt"]
        
        setupPy --> tfCheck["Check for TensorFlow"]
        setupPy --> ptCheck["Check for PyTorch"]
        setupPy --> mxCheck["Check for MXNet"]
        
        cmake --> tfCmake["horovod/tensorflow/CMakeLists.txt"]
        cmake --> ptCmake["horovod/torch/CMakeLists.txt"]
        cmake --> mxCmake["horovod/mxnet/CMakeLists.txt"]
    end
    
    subgraph "Framework Requirements"
        tfCheck --> tfReq["TensorFlow >= 1.15.0"]
        ptCheck --> ptReq["PyTorch >= 1.5.0"]
        mxCheck --> mxReq["MXNet >= 1.4.1"]
    end
    
    subgraph "Extension Creation"
        tfCmake --> tfExt["tensorflow_mpi_lib"]
        ptCmake --> ptExt["torch_mpi_lib_v2"]
        mxCmake --> mxExt["mxnet_mpi_lib"]
    end
```

Sources: [horovod/tensorflow/CMakeLists.txt:8-14](), [horovod/torch/CMakeLists.txt:8-15](), [horovod/mxnet/CMakeLists.txt:8-14]()

## Build Process Internals

### CMake Extension System

Horovod uses a custom `CMakeExtension` class to build C++ extensions for Python:

```python
class CMakeExtension(Extension):
    def __init__(self, name, cmake_lists_dir='.', sources=None, **kwa):
        if sources is None:
            sources = []
        Extension.__init__(self, name, sources=sources, **kwa)
        self.cmake_lists_dir = os.path.abspath(cmake_lists_dir)
```

The `custom_build_ext` class overrides the standard `build_ext` to use CMake for building these extensions:

```python
class custom_build_ext(build_ext):
    def build_extensions(self):
        # Skip compilation if requested
        if os.getenv('HOROVOD_SKIP_COMPILE') == '1':
            return
            
        # Find CMake executable
        cmake_bin = get_cmake_bin()
        
        # Configure build type (Debug/Release)
        config = 'Debug' if self.debug or os.environ.get('HOROVOD_DEBUG') == "1" else 'RelWithDebInfo'
        
        # Set up build directory and CMake arguments
        # ...
        
        # Run CMake configuration and build commands
        config_and_build_commands = [
            [cmake_bin, self.extensions[0].cmake_lists_dir] + cmake_args,
            [cmake_bin, '--build', '.'] + cmake_build_args
        ]
        
        # Execute the commands
        for command in config_and_build_commands:
            subprocess.check_call(command, cwd=cmake_build_dir)
```

Sources: [setup.py:35-41](), [setup.py:99-146]() 

### Framework-Specific CMake Files

Each framework has its own CMake configuration file that:
1. Checks if the framework should be included in the build
2. Detects the installed version of the framework
3. Configures framework-specific build options
4. Creates the framework-specific library

For example, the PyTorch configuration:

```cmake
if("$ENV{HOROVOD_WITHOUT_PYTORCH}" STREQUAL "1")
    return()
endif()

set(PYTORCH_TARGET_LIB "pytorch")

# Find PyTorch
set(PYTORCH_REQUIRED "")
if ("$ENV{HOROVOD_WITH_PYTORCH}" STREQUAL "1")
    set(PYTORCH_REQUIRED "REQUIRED")
endif ()
find_package(Pytorch "1.5.0" ${PYTORCH_REQUIRED})
if(NOT PYTORCH_FOUND)
    return()
endif()

# Configure C++ standard based on PyTorch version
if(Pytorch_VERSION VERSION_GREATER_EQUAL "2.1")
    set(CMAKE_CXX_STANDARD 17)
    set(Pytorch_CXX17 TRUE)
elseif(Pytorch_VERSION VERSION_GREATER_EQUAL "1.5")
    set(CMAKE_CXX_STANDARD 14)
    set(Pytorch_CXX17 FALSE)
else()
    set(Pytorch_CXX17 FALSE)
endif()

# ... more configuration ...

# Create library
add_library(${PYTORCH_TARGET_LIB} SHARED ${SOURCES} ${PYTORCH_SOURCES})
# ... link libraries, set properties ...
```

Sources: [horovod/torch/CMakeLists.txt:1-104]()

### Communication Backend Detection

Horovod detects and configures various communication backends:

1. **MPI**: Required for basic operation
2. **NCCL**: Used for GPU operations (if CUDA/ROCm is available)
3. **Gloo**: Alternative backend for CPU and GPU operations
4. **oneCCL**: Intel's Collective Communications Library

```mermaid
graph TD
    cmake["CMakeLists.txt"] --> mpiCheck["Check for MPI"]
    cmake --> gpuCheck["Check for GPU support"]
    
    gpuCheck --> cudaCheck["CUDA available?"]
    gpuCheck --> rocmCheck["ROCm available?"]
    
    cudaCheck --> |Yes| ncclCheck["Check for NCCL"]
    rocmCheck --> |Yes| rcclCheck["Check for RCCL"]
    
    cmake --> glooCheck["Check for Gloo"]
    cmake --> cclCheck["Check for oneCCL"]
    
    subgraph "Backends Available"
        mpiBack["MPI Backend"]
        ncclBack["NCCL Backend"]
        glooBack["Gloo Backend"]
        cclBack["oneCCL Backend"]
    end
    
    mpiCheck --> |Available| mpiBack
    ncclCheck --> |Available| ncclBack
    rcclCheck --> |Available| ncclBack
    glooCheck --> |Available| glooBack
    cclCheck --> |Available| cclBack
```

Sources: [CMakeLists.txt:132-150](), [CMakeLists.txt:152-214](), [CMakeLists.txt:217-244](), [CMakeLists.txt:293-313]()

## Building with GPU Support

Horovod can be built with CUDA or ROCm support for GPU operations.

### CUDA Support

To build with CUDA support:

1. CUDA toolkit must be installed
2. Set `HOROVOD_GPU=CUDA` (usually auto-detected)
3. Optionally set `HOROVOD_CUDA_HOME` to specify CUDA installation location
4. Optionally set `HOROVOD_GPU_OPERATIONS=NCCL` to use NCCL for GPU operations

The build process will:
1. Detect CUDA compiler (`nvcc`)
2. Find CUDA libraries and headers
3. Enable CUDA language support in CMake
4. Add CUDA-specific sources and include directories

Sources: [CMakeLists.txt:152-178](), [CMakeLists.txt:217-244]()

### ROCm Support

To build with ROCm support:

1. ROCm toolkit must be installed
2. Set `HOROVOD_GPU=ROCM`
3. Optionally set `HOROVOD_GPU_OPERATIONS=NCCL` to use RCCL for GPU operations

Sources: [CMakeLists.txt:197-214]()

## Building from Source

To build and install Horovod from source:

1. Clone the repository:
   ```bash
   git clone --recursive https://github.com/horovod/horovod.git
   cd horovod
   ```

2. Set environment variables to configure the build:
   ```bash
   # Example: Build with only PyTorch support and Gloo backend
   export HOROVOD_WITH_PYTORCH=1
   export HOROVOD_WITHOUT_TENSORFLOW=1
   export HOROVOD_WITHOUT_MXNET=1
   export HOROVOD_WITH_GLOO=1
   export HOROVOD_WITHOUT_MPI=1
   ```

3. Install with pip:
   ```bash
   pip install -v .
   ```

For a full installation with all frameworks:

```bash
pip install -v .[all-frameworks]
```

Sources: [setup.py:214-260]()

## Containerized Builds

Horovod provides Docker configurations for building and testing in containerized environments. These configurations are defined in `Dockerfile.test.cpu` and `Dockerfile.test.gpu` for CPU and GPU builds respectively.

The Docker configurations:
1. Install required system dependencies
2. Install Python and communication backends
3. Install deep learning frameworks with specific versions
4. Build and install Horovod with specific configurations

The `docker-compose.test.yml` file defines various test configurations with different combinations of:
- Python versions
- Framework versions 
- Communication backends
- CPU/GPU support

Sources: [docker-compose.test.yml:1-284](), [Dockerfile.test.cpu:1-313](), [Dockerfile.test.gpu:1-287]()

## Building for CI/CD

Horovod uses Buildkite for continuous integration. The CI pipeline is generated by `.buildkite/gen-pipeline.sh` script, which creates different test configurations based on:
- Python versions
- Framework versions
- Communication backends
- CPU/GPU support

The script generates a YAML pipeline that builds and tests Horovod in different configurations.

Sources: [.buildkite/gen-pipeline.sh:1-571]()

## Common Build Issues and Solutions

| Issue | Possible Solution |
|-------|------------------|
| CMake not found | Install CMake 3.13+ or set `HOROVOD_CMAKE` to point to your CMake executable |
| Framework not detected | Ensure the framework is installed and visible to Python |
| CUDA not detected | Set `HOROVOD_CUDA_HOME` to point to your CUDA installation |
| Build fails with framework version error | Check minimum required versions for each framework |
| MPI not found | Install MPI or set `HOROVOD_WITHOUT_MPI=1` to build without MPI |

Sources: [setup.py:66-96](), [CMakeLists.txt:132-150]()

---

# Page: Docker Containers

# Docker Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/gen-pipeline.sh](.buildkite/gen-pipeline.sh)
- [Dockerfile.test.cpu](Dockerfile.test.cpu)
- [Dockerfile.test.gpu](Dockerfile.test.gpu)
- [docker-compose.test.yml](docker-compose.test.yml)
- [docker/horovod-cpu/Dockerfile](docker/horovod-cpu/Dockerfile)
- [docker/horovod-nvtabular/Dockerfile](docker/horovod-nvtabular/Dockerfile)
- [docker/horovod-ray/Dockerfile](docker/horovod-ray/Dockerfile)
- [docker/horovod/Dockerfile](docker/horovod/Dockerfile)
- [setup.py](setup.py)

</details>



This page describes the Docker container ecosystem provided by Horovod for distributed deep learning training across different frameworks. Docker containers make it easy to set up a consistent environment for Horovod with all dependencies pre-installed, whether you're developing locally or deploying to production. For information about installing Horovod directly on your system without Docker, see [Setup and Installation](#3).

## Overview of Horovod Docker Containers

Horovod provides several Docker images for different use cases:

1. **Official images** - Ready-to-use images for production and development
2. **Test images** - Images used for CI/CD and testing of various framework combinations
3. **Base images** - Images that can be extended for custom Horovod deployments

The containers come in CPU-only and GPU-enabled variants to accommodate different hardware setups.

```mermaid
flowchart TD
    subgraph "Horovod Docker Images"
        OfficialImages["Official Images"]
        TestImages["Test Images"]
    end
    
    subgraph "Official Images"
        HorovodGPU["horovod:latest\n(GPU Enabled)"]
        HorovodCPU["horovod-cpu:latest\n(CPU Only)"]
        HorovodRay["horovod-ray:latest\n(Ray Integration)"]
        HorovodNVTab["horovod-nvtabular:latest\n(NVTabular Integration)"]
    end
    
    subgraph "Test Images"
        TestCPU["test-cpu-*\n(Various Framework Combinations)"]
        TestGPU["test-gpu-*\n(Various Framework Combinations)"]
        TestMixed["test-mixed-*\n(Mixed CPU/GPU Setup)"]
    end
    
    OfficialImages --> HorovodGPU
    OfficialImages --> HorovodCPU
    OfficialImages --> HorovodRay
    OfficialImages --> HorovodNVTab
    
    TestImages --> TestCPU
    TestImages --> TestGPU
    TestImages --> TestMixed
```

Sources: [docker/horovod/Dockerfile](), [docker/horovod-cpu/Dockerfile](), [docker/horovod-ray/Dockerfile](), [docker/horovod-nvtabular/Dockerfile](), [Dockerfile.test.cpu](), [Dockerfile.test.gpu](), [docker-compose.test.yml]()

## Official Docker Images

Horovod provides the following official Docker images:

### GPU-Enabled Image (horovod:latest)

The primary Horovod image with CUDA support includes:
- TensorFlow, PyTorch, and MXNet with GPU support
- NCCL for optimized GPU operations
- Open MPI for distributed training
- PySpark and Spark standalone cluster
- Pre-configured environment for distributed deep learning

This image is suitable for most production and development use cases requiring GPU acceleration.

### CPU-Only Image (horovod-cpu:latest)

A CPU-only variant that includes:
- TensorFlow, PyTorch, and MXNet (CPU versions)
- Open MPI for distributed training  
- PySpark and Spark standalone cluster
- No CUDA dependencies

This image is ideal for development, testing, or deployment to CPU-only environments.

### Ray Integration Image (horovod-ray:latest)

Combines Horovod with the Ray distributed computing framework:
- Built on top of the Ray GPU image
- Includes TensorFlow, PyTorch, and MXNet
- GPU acceleration support via NCCL
- Configured for Ray-based distributed training

### NVTabular Integration Image (horovod-nvtabular:latest)

Specialized image for data processing and training with tabular data:
- Includes NVIDIA's RAPIDS ecosystem components
- Pre-configured with CUDA and cuDF
- Supports TensorFlow, PyTorch, and MXNet
- Optimized for ETL and model training on tabular data

Sources: [docker/horovod/Dockerfile](), [docker/horovod-cpu/Dockerfile](), [docker/horovod-ray/Dockerfile](), [docker/horovod-nvtabular/Dockerfile]()

## Docker Image Architecture

The Horovod Docker images follow a layered architecture that matches the framework integration design of Horovod itself:

```mermaid
flowchart TD
    subgraph "Docker Image Layers"
        BaseOS["Base OS Layer\n(Ubuntu)"]
        BuildTools["Build Tools\n(CMake, gcc/g++, etc.)"]
        MPI["MPI Implementation\n(OpenMPI/MPICH/ONECCL)"]
        CUDA["CUDA + NCCL\n(GPU Images Only)"]
        Frameworks["Deep Learning Frameworks\n(TensorFlow, PyTorch, MXNet)"]
        HorovodLayer["Horovod Library\n(Built with specific flags)"]
        Extras["Additional Components\n(Spark, Ray, NVTabular)"]
    end
    
    BaseOS --> BuildTools
    BuildTools --> MPI
    MPI --> CUDA
    CUDA --> Frameworks
    Frameworks --> HorovodLayer
    HorovodLayer --> Extras
```

Sources: [docker/horovod/Dockerfile](), [docker/horovod-cpu/Dockerfile](), [Dockerfile.test.gpu]()

### Key Components

Each Docker image contains the following key components:

1. **Base OS**: Ubuntu (various versions depending on the image)
2. **Build Tools**: CMake, gcc/g++, Python development tools
3. **Communication Backends**:
   - MPI (Open MPI, MPICH, or ONECCL depending on the image)
   - Gloo (included in all images)
4. **GPU Support** (for GPU images):
   - CUDA libraries and development tools
   - NCCL for optimized collective operations
   - cuDNN for deep learning acceleration
5. **Deep Learning Frameworks**:
   - TensorFlow
   - PyTorch
   - MXNet
   - Keras
6. **Horovod Library**: Built with specific flags to enable required features
7. **Additional Components**:
   - Spark (standalone cluster)
   - SSH server for MPI communication
   - Ray (in horovod-ray image)
   - NVTabular (in horovod-nvtabular image)

Sources: [docker/horovod/Dockerfile:33-48](), [Dockerfile.test.gpu:44-66](), [docker/horovod-cpu/Dockerfile:21-41]()

## Testing Docker Images

Horovod maintains a comprehensive set of testing Docker images used in the CI/CD pipeline. These images test various combinations of:

- Python versions
- Deep learning framework versions
- MPI implementations
- CPU, GPU, and mixed environments

The test images follow a naming convention:

```
test-<hardware>-<mpi_kind>-py<python_version>-tf<tensorflow_version>-keras<keras_version>-torch<pytorch_version>-mxnet<mxnet_version>-pyspark<pyspark_version>
```

For example:
- `test-cpu-gloo-py3_8-tf2_12_0-keras2_12_0-torch2_0_0-mxnet1_9_1-pyspark3_4_0`
- `test-gpu-openmpi-gloo-py3_8-tf2_12_0-keras2_12_0-torch2_0_0-mxnet1_9_1-pyspark3_4_0`

### Test Matrix

The following table shows some of the key combinations tested in the CI/CD pipeline:

| Hardware | MPI Kind | Python | TensorFlow | PyTorch | MXNet | PySpark |
|----------|----------|--------|------------|---------|-------|---------|
| CPU | Gloo | 3.8 | 2.12.0 | 2.0.0 | 1.9.1 | 3.4.0 |
| CPU | MPICH | 3.8 | 2.12.0 | 2.0.0 | 1.9.1 | 3.4.0 |
| CPU | ONECCL | 3.8 | 2.12.0 | 2.0.0 | 1.9.1 | 3.4.0 |
| CPU | OpenMPI | 3.8 | 2.12.0 | 2.0.0 | 1.9.1 | 3.4.0 |
| GPU | Gloo | 3.8 | 2.12.0 | 2.0.0 | 1.9.1 | 3.4.0 |
| GPU | OpenMPI+Gloo | 3.8 | 2.12.0 | 2.0.0 | 1.9.1 | 3.4.0 |
| Mixed | OpenMPI+Gloo | 3.8 | 2.12.0 | 2.0.0 | 1.9.1 | 3.4.0 |

Sources: [docker-compose.test.yml:1-147](), [.buildkite/gen-pipeline.sh:22-71]()

## Using Horovod Docker Images

### Pulling Official Images

You can pull the official Horovod Docker images from Docker Hub:

```bash
# GPU image
docker pull horovod/horovod:latest

# CPU-only image
docker pull horovod/horovod-cpu:latest

# Ray integration
docker pull horovod/horovod-ray:latest

# NVTabular integration
docker pull horovod/horovod-nvtabular:latest
```

### Running Containers

#### Basic Usage

To run a basic Horovod container:

```bash
docker run -it horovod/horovod:latest
```

#### GPU Support

To run with GPU support, use NVIDIA Container Runtime:

```bash
docker run --gpus all -it horovod/horovod:latest
```

#### Running a Distributed Training Job

To run a distributed training example with 4 workers:

```bash
docker run --gpus all -it horovod/horovod:latest \
    horovodrun -np 4 -H localhost:4 python /horovod/examples/tensorflow2/tensorflow2_mnist.py
```

### Docker Compose for Multi-Node Setup

For multi-node setups, you can use Docker Compose. Here's a simplified example:

```yaml
version: '2.3'
services:
  worker1:
    image: horovod/horovod:latest
    runtime: nvidia
    environment:
      - NVIDIA_VISIBLE_DEVICES=0
    hostname: worker1
    
  worker2:
    image: horovod/horovod:latest
    runtime: nvidia
    environment:
      - NVIDIA_VISIBLE_DEVICES=1
    hostname: worker2
```

Sources: [docker-compose.test.yml]()

## Building Custom Docker Images

### Extending Official Images

You can create custom Docker images by extending the official Horovod images:

```dockerfile
FROM horovod/horovod:latest

# Install additional packages
RUN pip install your-additional-package

# Copy your code
COPY ./your_training_script.py /app/

WORKDIR /app
CMD ["python", "your_training_script.py"]
```

### Building from Scratch

To build a custom Horovod image from scratch with specific framework versions:

```dockerfile
FROM nvidia/cuda:11.6.2-devel-ubuntu20.04

# Install dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    cmake \
    git \
    curl \
    python3 \
    python3-dev \
    python3-pip \
    && rm -rf /var/lib/apt/lists/*

# Install MPI
RUN wget -O /tmp/openmpi.tar.gz https://download.open-mpi.org/release/open-mpi/v4.1/openmpi-4.1.4.tar.gz && \
    cd /tmp && tar -xf /tmp/openmpi.tar.gz && \
    cd /tmp/openmpi-4.1.4 && \
    ./configure --prefix=/usr/local && \
    make -j all && \
    make install && \
    ldconfig

# Install frameworks with specific versions
RUN pip install tensorflow==2.12.0 torch==2.0.0 torchvision==0.15.1 mxnet==1.9.1

# Install Horovod
RUN HOROVOD_GPU_OPERATIONS=NCCL pip install horovod[tensorflow,pytorch,mxnet]
```

Sources: [docker/horovod/Dockerfile](), [docker/horovod-cpu/Dockerfile](), [Dockerfile.test.gpu]()

## Environment Variables for Horovod Docker Images

Several important environment variables can be set when building or running Horovod Docker containers:

| Variable | Description | Example |
|----------|-------------|---------|
| `HOROVOD_GPU_OPERATIONS` | GPU operation implementation to use | `NCCL` |
| `HOROVOD_NCCL_HOME` | Path to NCCL installation | `/usr/local/nccl-2.11.4` |
| `HOROVOD_WITH_TENSORFLOW` | Enable TensorFlow support | `1` |
| `HOROVOD_WITH_PYTORCH` | Enable PyTorch support | `1` |
| `HOROVOD_WITH_MXNET` | Enable MXNet support | `1` |
| `HOROVOD_WITH_GLOO` | Enable Gloo support | `1` |
| `HOROVOD_WITHOUT_MPI` | Disable MPI support | `1` |
| `CUDA_VISIBLE_DEVICES` | GPUs visible to the container | `0,1` |

Sources: [Dockerfile.test.gpu:158-159](), [setup.py:71-116](), [docker-compose.test.yml:164]()

## Docker in Horovod CI/CD Pipeline

Horovod uses Docker extensively in its CI/CD pipeline managed by Buildkite. The pipeline builds and tests various combinations of frameworks, Python versions, and MPI implementations.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        BuildImages["Build Test Images"]
        RunTests["Run Tests"]
        DeployImages["Deploy Official Images"]
    end
    
    subgraph "Test Process"
        UnitTests["Run Unit Tests"]
        IntegrationTests["Run Integration Tests\n(Framework-specific)"]
        SparkTests["Run Spark Tests"]
        ElasticTests["Run Elastic Tests"]
    end
    
    BuildImages --> RunTests
    RunTests --> DeployImages
    
    RunTests --> UnitTests
    RunTests --> IntegrationTests
    RunTests --> SparkTests
    RunTests --> ElasticTests
```

### Test Containers in CI/CD

The CI/CD pipeline uses Docker Compose to define and run test containers with various configurations. Each test container is built with specific versions of frameworks and dependencies, and then runs a suite of tests to ensure Horovod works correctly in that environment.

Key aspects of the test containers:

1. **Framework Variations**: Tests combinations of TensorFlow, PyTorch, and MXNet versions
2. **Python Versions**: Tests with different Python versions (3.7, 3.8)
3. **MPI Implementations**: Tests with different MPI kinds (OpenMPI, MPICH, ONECCL, Gloo)
4. **Hardware Types**: Tests on CPU, GPU, and mixed environments

Sources: [.buildkite/gen-pipeline.sh:76-570](), [docker-compose.test.yml](), [test/single/data/expected_buildkite_gpu_non_heads_pipeline.yaml](), [test/single/data/expected_buildkite_gpu_heads_pipeline.yaml]()

## Troubleshooting Docker Containers

### Common Issues

1. **CUDA library issues**: If you encounter CUDA library errors, ensure your container has access to the GPU and the NVIDIA Container Runtime is properly installed.

   ```bash
   # Check NVIDIA Docker installation
   docker run --rm --gpus all nvidia/cuda:11.6.2-base-ubuntu20.04 nvidia-smi
   ```

2. **MPI connection issues**: If MPI cannot establish connections between containers, check that SSH is properly configured:

   ```bash
   # Inside the container
   /etc/init.d/ssh start
   ssh-keygen -f ~/.ssh/id_rsa -N ''
   cp ~/.ssh/id_rsa.pub ~/.ssh/authorized_keys
   ```

3. **Framework version conflicts**: If you encounter framework compatibility issues, check the tested framework combinations in the docker-compose.test.yml file.

Sources: [Dockerfile.test.gpu:67-71](), [docs/troubleshooting.rst](), [docs/gpus.rst]()

## Conclusion

Docker containers provide a powerful and flexible way to use Horovod for distributed deep learning across various frameworks. They encapsulate all the necessary dependencies and configurations, making it easier to deploy consistent environments across development and production systems.

For advanced usage and customization, refer to the [Horovod Installation Guide](#3.1) which provides more details on build options and configuration flags that can be used when building custom Docker images.

---

# Page: Training with Horovod

# Training with Horovod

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

</details>



This page provides an overview of training with Horovod for distributed deep learning. Horovod supports TensorFlow, Keras, PyTorch, and MXNet with a consistent API pattern across frameworks. Framework-specific details are covered in dedicated child pages:
- Basic usage patterns: [Basic Usage](#4.1)
- TensorFlow and Keras: [TensorFlow and Keras Integration](#4.2)
- PyTorch: [PyTorch Integration](#4.3)
- MXNet: [MXNet Integration](#4.4)
- Elastic training: [Elastic Training](#4.5)

For distributed training concepts and collective operations, see [Distributed Training Concepts](#5).

## Training Workflow

Horovod training follows a consistent pattern across all supported frameworks. The basic workflow consists of initialization, GPU assignment, optimizer wrapping, initial state synchronization, and the training loop with automatic gradient synchronization.

### Training Sequence Diagram

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant Init as "hvd.init()"
    participant Rank as "hvd.rank()<br/>hvd.local_rank()"
    participant DistOpt as "hvd.DistributedOptimizer"
    participant Broadcast as "hvd.broadcast_*"
    participant Allreduce as "hvd.allreduce"
    participant Backend as "MPI/NCCL/Gloo"
    
    User->>Init: Initialize Horovod
    Init->>Backend: Establish communication
    User->>Rank: Query rank/local_rank
    User->>User: Assign GPU based on local_rank
    User->>DistOpt: Wrap optimizer
    User->>Broadcast: Broadcast initial model state
    Broadcast->>Backend: Synchronize weights
    
    loop Training Loop
        User->>User: Forward pass
        User->>User: Compute loss
        User->>User: Backward pass (compute gradients)
        User->>DistOpt: optimizer.step()
        DistOpt->>Allreduce: Average gradients
        Allreduce->>Backend: Execute collective operation
        Backend->>Allreduce: Return averaged gradients
        Allreduce->>DistOpt: Apply to model
    end
```

Sources: [horovod/common/common.h:70-120](), [horovod/tensorflow/__init__.py:57-99](), [horovod/torch/optimizer.py:1-200]()

## Framework API Structure

Horovod provides a consistent API structure across all supported frameworks. Each framework module (`horovod.tensorflow`, `horovod.torch`, `horovod.keras`, `horovod.mxnet`) exposes the same core functions with framework-specific implementations.

### Horovod API Layers

```mermaid
graph TB
    subgraph "Framework-Specific APIs"
        TF["horovod.tensorflow<br/>DistributedOptimizer<br/>DistributedGradientTape"]
        Torch["horovod.torch<br/>DistributedOptimizer<br/>broadcast_parameters"]
        Keras["horovod.keras<br/>DistributedOptimizer<br/>callbacks"]
        MXNet["horovod.mxnet<br/>DistributedTrainer<br/>broadcast_parameters"]
    end
    
    subgraph "Common Python API"
        Init["hvd.init()"]
        Size["hvd.size()<br/>hvd.rank()<br/>hvd.local_rank()"]
        Ops["hvd.allreduce()<br/>hvd.broadcast()<br/>hvd.allgather()"]
    end
    
    subgraph "Python Bindings"
        TFBind["horovod/tensorflow/mpi_ops.py"]
        TorchBind["horovod/torch/mpi_ops.py"]
        MXBind["horovod/mxnet/mpi_ops.py"]
    end
    
    subgraph "C++ Extensions"
        TFLib["mpi_lib.so (TF)"]
        TorchLib["mpi_lib_v2.so (Torch)"]
        MXLib["mpi_lib.so (MXNet)"]
    end
    
    subgraph "Core Operations"
        OpMgr["OperationManager<br/>operations.cc"]
        Controller["Controller<br/>MPI/Gloo"]
    end
    
    TF --> Init
    TF --> Size
    TF --> Ops
    Torch --> Init
    Torch --> Size
    Torch --> Ops
    Keras --> TF
    MXNet --> Init
    MXNet --> Size
    MXNet --> Ops
    
    Init --> TFBind
    Init --> TorchBind
    Init --> MXBind
    Ops --> TFBind
    Ops --> TorchBind
    Ops --> MXBind
    
    TFBind --> TFLib
    TorchBind --> TorchLib
    MXBind --> MXLib
    
    TFLib --> OpMgr
    TorchLib --> OpMgr
    MXLib --> OpMgr
    
    OpMgr --> Controller
```

Sources: [horovod/tensorflow/__init__.py:1-60](), [horovod/torch/__init__.py:1-80](), [horovod/common/operations.h:1-50](), [horovod/common/operations.cc:1-100]()

## Core API Components

All Horovod framework integrations share a common set of API functions and classes. Understanding these core components is essential for using Horovod effectively.

### Common Functions

| Function | Purpose | Returns |
|----------|---------|---------|
| `hvd.init()` | Initialize Horovod runtime | None |
| `hvd.size()` | Total number of processes | int |
| `hvd.rank()` | Global rank of current process | int |
| `hvd.local_rank()` | Rank within the node | int |
| `hvd.is_initialized()` | Check if Horovod is initialized | bool |
| `hvd.shutdown()` | Shutdown Horovod runtime | None |

Sources: [horovod/common/common.h:70-120](), [horovod/tensorflow/mpi_ops.py:89-150]()

### Framework-Specific Classes

Each framework provides its own `DistributedOptimizer` class that wraps the framework's native optimizer:

| Framework | Class | Location |
|-----------|-------|----------|
| TensorFlow | `hvd.DistributedOptimizer` | [horovod/tensorflow/__init__.py:630-695]() |
| TensorFlow (Eager) | `hvd.DistributedGradientTape` | [horovod/tensorflow/__init__.py:1100-1300]() |
| Keras | `hvd.DistributedOptimizer` | [horovod/keras/__init__.py:40-187]() |
| PyTorch | `hvd.DistributedOptimizer` | [horovod/torch/optimizer.py:1-200]() |
| MXNet | `hvd.DistributedTrainer` | [horovod/mxnet/__init__.py:1-100]() |

### Collective Operations

Horovod exposes collective communication operations that can be called directly from user code:

| Operation | Description | Supported Frameworks |
|-----------|-------------|---------------------|
| `hvd.allreduce()` | Reduce tensors across all processes | TF, PyTorch, MXNet |
| `hvd.allgather()` | Gather tensors from all processes | TF, PyTorch, MXNet |
| `hvd.broadcast()` | Copy tensor from root to all processes | TF, PyTorch, MXNet |
| `hvd.alltoall()` | Exchange tensor data between all processes | TF, PyTorch, MXNet |
| `hvd.reducescatter()` | Reduce and scatter tensor portions | TF, PyTorch, MXNet |
| `hvd.grouped_allreduce()` | Batch multiple allreduce operations | TF, PyTorch |
| `hvd.grouped_allgather()` | Batch multiple allgather operations | TF, PyTorch |

Sources: [horovod/tensorflow/__init__.py:176-350](), [horovod/torch/mpi_ops.py:150-600]()

## Standard Training Pattern

Regardless of the framework, training with Horovod follows these standard steps:

### Six-Step Training Setup

1. **Import Horovod**: Import the framework-specific module
2. **Initialize**: Call `hvd.init()` to establish communication
3. **Pin Device**: Assign GPU based on `hvd.local_rank()`
4. **Scale Learning Rate**: Multiply by `hvd.size()` for effective batch size
5. **Wrap Optimizer**: Use `hvd.DistributedOptimizer`
6. **Broadcast State**: Synchronize initial model/optimizer state from rank 0

```mermaid
flowchart LR
    Import["1. Import<br/>horovod.framework"] --> Init["2. hvd.init()"]
    Init --> Pin["3. Pin Device<br/>gpu:local_rank"]
    Pin --> Scale["4. Scale LR<br/>lr * hvd.size()"]
    Scale --> Wrap["5. Wrap Optimizer<br/>DistributedOptimizer"]
    Wrap --> Broadcast["6. Broadcast State<br/>from rank 0"]
    Broadcast --> Train["Training Loop"]
```

### Checkpoint Saving

Only rank 0 should save checkpoints to prevent file corruption from concurrent writes:

```python
# Save checkpoints only on rank 0
if hvd.rank() == 0:
    model.save('checkpoint.h5')
```

Sources: [README.rst:180-235](), [docs/summary.rst:172-225]()

### Training Loop Adjustments

When using data-parallel training, each worker processes a subset of the data. Adjust the number of steps per epoch:

```python
# Divide steps by the number of workers
steps_per_epoch = total_steps // hvd.size()
```

Sources: [horovod/spark/keras/estimator.py:200-300]()

## Execution Methods

Horovod training can be launched using several different execution methods, depending on your infrastructure and requirements.

### Execution Platform Comparison

```mermaid
graph TB
    subgraph "Bare Metal / HPC"
        HRun["horovodrun CLI<br/>Simple multi-node launcher"]
        MPI["mpirun / mpiexec<br/>Direct MPI launch"]
    end
    
    subgraph "Big Data Platforms"
        Spark["Spark Integration<br/>horovod.spark<br/>Estimator API"]
        Ray["Ray Integration<br/>horovod.ray<br/>RayExecutor"]
    end
    
    subgraph "Container Orchestration"
        K8s["Kubernetes<br/>MPI Operator<br/>Helm Charts"]
        Docker["Docker Compose<br/>Multi-container setup"]
    end
    
    subgraph "Common Core"
        HVD["hvd.init()<br/>Horovod Runtime"]
    end
    
    HRun --> HVD
    MPI --> HVD
    Spark --> HVD
    Ray --> HVD
    K8s --> HVD
    Docker --> HVD
```

### Command-Line Execution

The `horovodrun` command provides a simple interface for launching training jobs:

```bash
# Single machine with 4 GPUs
horovodrun -np 4 python train.py

# Multiple machines
horovodrun -np 16 -H server1:4,server2:4,server3:4,server4:4 python train.py

# With Gloo controller
horovodrun --gloo -np 8 python train.py
```

Sources: [horovod/runner/launch.py:1-500](), [README.rst:280-296]()

### Platform-Specific Execution

For platform-specific execution details, see:
- **Spark**: [Spark Integration](#6) - Run on Apache Spark clusters with DataFrame integration
- **Ray**: [Ray Integration](#7) - Run on Ray clusters with elastic scaling
- **Kubernetes**: Use MPI Operator or Helm Charts for containerized deployments

Sources: [horovod/spark/common/backend.py:1-200](), [horovod/ray/runner.py:1-300]()

## Summary

Training with Horovod involves these key steps:

1. Initialize Horovod with `hvd.init()`
2. Assign GPUs based on local rank
3. Build your model using the framework's standard API
4. Wrap your optimizer with `hvd.DistributedOptimizer`
5. Broadcast initial variables from the root rank 
6. Scale the learning rate by the number of workers (recommended)
7. Add Horovod callbacks or hooks
8. Scale steps per epoch by the number of workers
9. Run training using the framework's standard training API

Following these steps enables efficient distributed training across multiple GPUs and nodes, with minimal code changes to your existing training script.

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.rst](README.rst)
- [docs/gpus.rst](docs/gpus.rst)
- [docs/index.rst](docs/index.rst)
- [docs/install.rst](docs/install.rst)
- [docs/summary.rst](docs/summary.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [horovod/common/basics.py](horovod/common/basics.py)
- [horovod/tensorflow/mpi_ops.py](horovod/tensorflow/mpi_ops.py)
- [horovod/torch/__init__.py](horovod/torch/__init__.py)
- [horovod/torch/mpi_ops.py](horovod/torch/mpi_ops.py)

</details>



This document covers the fundamental usage patterns of Horovod for distributed deep learning. It explains the core concepts, basic API, and common workflow patterns for getting started with Horovod. For framework-specific details, see the TensorFlow Integration ([4.2](#4.2)), PyTorch Integration ([4.3](#4.3)), and MXNet Integration ([4.4](#4.4)) pages.

## Core Concepts

Horovod's programming model is based on several key concepts derived from MPI (Message Passing Interface):

- **Rank**: Unique identifier for each process in the distributed training job
- **Size**: Total number of processes
- **Local Rank**: Unique identifier for each process on a single machine

```mermaid
graph TD
    subgraph "Distributed Training Job"
        subgraph "Node 0"
            P0["Process 0<br/>global_rank=0<br/>local_rank=0"]
            P1["Process 1<br/>global_rank=1<br/>local_rank=1"]
        end
        subgraph "Node 1"
            P2["Process 2<br/>global_rank=2<br/>local_rank=0"]
            P3["Process 3<br/>global_rank=3<br/>local_rank=1"]
        end
    end
```

Horovod provides collective operations that enable efficient communication between processes:

| Operation | Purpose | Description |
|-----------|---------|-------------|
| `allreduce` | Gradient averaging | Reduces tensors from all processes and distributes result back to all processes |
| `allgather` | Model state collection | Gathers tensors from all processes and makes them available on all processes |
| `broadcast` | Model synchronization | Broadcasts a tensor from root process to all other processes |
| `reducescatter` | Gradient partitioning | Reduces tensors and scatters the results among processes |
| `alltoall` | Data shuffling | Exchanges tensors between all processes |

Sources: [README.rst:167-168](https://github.com/horovod/horovod/blob/master/README.rst)

## Basic Workflow

### 1. Initialize Horovod

The first step is to initialize Horovod by calling `hvd.init()`. This sets up the communication environment and assigns ranks to each process.

```python
import horovod.tensorflow as hvd  # Or import horovod.torch, horovod.mxnet
hvd.init()
```

Sources: [README.rst:185](https://github.com/horovod/horovod/blob/master/README.rst)

### 2. Pin GPU to Process

To avoid resource contention, each process should be assigned to a specific GPU based on the local rank:

```python
# TensorFlow 1.x example
import tensorflow as tf
config = tf.ConfigProto()
config.gpu_options.visible_device_list = str(hvd.local_rank())

# TensorFlow 2.x example
gpus = tf.config.experimental.list_physical_devices('GPU')
tf.config.experimental.set_visible_devices(gpus[hvd.local_rank()], 'GPU')

# PyTorch example
import torch
torch.cuda.set_device(hvd.local_rank())
```

Sources: [README.rst:191-194](https://github.com/horovod/horovod/blob/master/README.rst)

### 3. Scale Learning Rate

Since the effective batch size in distributed training is multiplied by the number of workers, the learning rate typically needs to be scaled proportionally:

```python
# Scale learning rate by the number of workers
optimizer = tf.keras.optimizers.SGD(0.001 * hvd.size())
```

Sources: [README.rst:202-204](https://github.com/horovod/horovod/blob/master/README.rst)

### 4. Wrap the Optimizer

The `DistributedOptimizer` wrapper handles gradient averaging across all processes through an allreduce operation:

```mermaid
graph LR
    subgraph "Process 0"
        Model0["Model"]
        Grads0["Gradients"]
    end
    subgraph "Process 1"
        Model1["Model"]
        Grads1["Gradients"]
    end
    subgraph "Process 2"
        Model2["Model"]
        Grads2["Gradients"]
    end
    
    Grads0 --> Allreduce["hvd.allreduce()"]
    Grads1 --> Allreduce
    Grads2 --> Allreduce
    
    Allreduce --> AvgGrads0["Averaged Gradients"]
    Allreduce --> AvgGrads1["Averaged Gradients"]
    Allreduce --> AvgGrads2["Averaged Gradients"]
    
    AvgGrads0 --> Model0
    AvgGrads1 --> Model1
    AvgGrads2 --> Model2
```

Framework-specific examples:

```python
# TensorFlow
opt = tf.train.AdamOptimizer(0.001 * hvd.size())
opt = hvd.DistributedOptimizer(opt)

# PyTorch
optimizer = torch.optim.SGD(model.parameters(), lr=0.001 * hvd.size())
optimizer = hvd.DistributedOptimizer(optimizer)

# MXNet
optimizer = mx.optimizer.create('sgd', learning_rate=0.001 * hvd.size())
optimizer = hvd.DistributedOptimizer(optimizer)
```

Sources: [README.rst:211-214](https://github.com/horovod/horovod/blob/master/README.rst)

### 5. Broadcast Initial Variables

To ensure consistent initialization across all workers, broadcast the model parameters from rank 0:

```python
# TensorFlow 1.x
hooks = [hvd.BroadcastGlobalVariablesHook(0)]

# TensorFlow 2.x
hvd.broadcast_variables(model.variables, root_rank=0)
hvd.broadcast_variables(opt.variables(), root_rank=0)

# PyTorch
hvd.broadcast_parameters(model.state_dict(), root_rank=0)
hvd.broadcast_optimizer_state(optimizer, root_rank=0)

# MXNet
hvd.broadcast_parameters(model.collect_params(), root_rank=0)
```

Sources: [README.rst:220-223](https://github.com/horovod/horovod/blob/master/README.rst)

### 6. Save Checkpoints on Worker 0

To prevent race conditions, only the root process (rank 0) should save model checkpoints:

```python
if hvd.rank() == 0:
    # Save checkpoint
    model.save('checkpoint.h5')  # For Keras
    # or
    torch.save(model.state_dict(), 'checkpoint.pt')  # For PyTorch
```

Sources: [README.rst:229-230](https://github.com/horovod/horovod/blob/master/README.rst)

## Complete Example

Here's a complete example using TensorFlow 2.x:

```python
import tensorflow as tf
import horovod.tensorflow as hvd

# Initialize Horovod
hvd.init()

# Pin GPU to be used to process local rank
gpus = tf.config.experimental.list_physical_devices('GPU')
if gpus:
    tf.config.experimental.set_visible_devices(gpus[hvd.local_rank()], 'GPU')

# Build model
model = tf.keras.Sequential([
    tf.keras.layers.Dense(10, activation='relu', input_shape=(10,)),
    tf.keras.layers.Dense(1)
])

# Scale learning rate by number of workers
opt = tf.keras.optimizers.SGD(0.001 * hvd.size())

# Wrap the optimizer with Horovod's distributed optimizer
opt = hvd.DistributedOptimizer(opt)

# Compile the model
model.compile(loss='mse', optimizer=opt)

# Broadcast initial variable states from rank 0 to all other processes
callbacks = [
    hvd.callbacks.BroadcastGlobalVariablesCallback(0),
    hvd.callbacks.MetricAverageCallback()
]

# Save checkpoints only on worker 0 to prevent conflicts
if hvd.rank() == 0:
    callbacks.append(tf.keras.callbacks.ModelCheckpoint('./checkpoint.h5'))

# Generate some sample data
import numpy as np
data = np.random.random((1000, 10))
labels = np.random.random((1000, 1))

# Train the model
model.fit(data, labels, epochs=5, batch_size=32, callbacks=callbacks,
          verbose=1 if hvd.rank() == 0 else 0)
```

## Running Distributed Training

### Using horovodrun

Horovod includes a launcher called `horovodrun` that simplifies starting distributed training jobs:

```bash
# Run on a machine with 4 GPUs
$ horovodrun -np 4 -H localhost:4 python train.py

# Run on 4 machines with 4 GPUs each
$ horovodrun -np 16 -H server1:4,server2:4,server3:4,server4:4 python train.py
```

The `-np` flag specifies the total number of processes, and the `-H` flag specifies the hosts and number of processes per host.

You can also use Gloo as the controller instead of MPI:

```bash
$ horovodrun --gloo -np 4 -H localhost:4 python train.py
```

Sources: [README.rst:288-294](https://github.com/horovod/horovod/blob/master/README.rst)

### Horovod Execution Architecture

```mermaid
graph TD
    subgraph "User Code"
        UC["Python Script"]
    end
    
    subgraph "Horovod Runtime"
        HR["horovodrun"]
        HR -->|"Launch Workers"| W1["Worker Process 1"]
        HR -->|"Launch Workers"| W2["Worker Process 2"]
        HR -->|"Launch Workers"| W3["Worker Process 3"]
    end
    
    subgraph "Communication Layer"
        CL["Controller (MPI/Gloo)"]
        CO["Tensor Operations<br/>(NCCL/MPI/Gloo/CCL)"]
    end
    
    W1 --> CL
    W2 --> CL
    W3 --> CL
    
    CL --> CO
    
    UC -->|"Run on Each Worker"| W1
    UC -->|"Run on Each Worker"| W2
    UC -->|"Run on Each Worker"| W3
```

Sources: [README.rst:279-283](https://github.com/horovod/horovod/blob/master/README.rst)

## Best Practices

### Learning Rate Scaling

The most common approach is to scale the learning rate linearly with the number of workers:

```python
# Scale learning rate by number of workers
lr = base_lr * hvd.size()
```

For very large clusters (32+ GPUs), you might need to use a more gradual scaling approach, such as the square root scaling:

```python
# Square root scaling for large clusters
lr = base_lr * math.sqrt(hvd.size())
```

### Gradient Averaging

Horovod uses `allreduce` to average gradients across all workers. By default, the operation happens after each backward pass. For better performance, you can accumulate gradients over multiple batches before averaging:

```python
# TensorFlow 2.x example
for step in range(steps_per_epoch):
    with tf.GradientTape() as tape:
        outputs = model(inputs, training=True)
        loss = loss_function(labels, outputs)
    
    # Accumulate gradients over multiple batches
    gradients = tape.gradient(loss, model.trainable_variables)
    if step % batches_per_allreduce == 0:
        # Perform allreduce and apply gradients
        hvd.allreduce_grads(gradients, compression=hvd.Compression.fp16)
        optimizer.apply_gradients(zip(gradients, model.trainable_variables))
    else:
        # Just accumulate gradients locally
        optimizer.apply_gradients(zip(gradients, model.trainable_variables))
```

### Resource Allocation

- Assign one process per GPU
- Make sure processes on the same machine have different local ranks
- Use NCCL for GPU communication when possible
- For larger clusters, consider using Horovod's tensor fusion to batch small allreduce operations

## Troubleshooting

If you encounter issues when using Horovod, refer to the [Troubleshooting](#5) page. Common issues include:

- MPI installation problems
- NCCL configuration issues
- GPU memory allocation errors
- Network connectivity problems

You can verify your Horovod installation with:

```bash
$ horovodrun --check-build
```

Sources: [docs/install.rst:202-218](https://github.com/horovod/horovod/blob/master/docs/install.rst)

---

# Page: TensorFlow and Keras Integration

# TensorFlow and Keras Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/gpus.rst](docs/gpus.rst)
- [docs/index.rst](docs/index.rst)
- [docs/install.rst](docs/install.rst)
- [docs/summary.rst](docs/summary.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [horovod/_keras/__init__.py](horovod/_keras/__init__.py)
- [horovod/common/util.py](horovod/common/util.py)
- [horovod/keras/__init__.py](horovod/keras/__init__.py)
- [horovod/tensorflow/__init__.py](horovod/tensorflow/__init__.py)
- [horovod/tensorflow/gradient_aggregation.py](horovod/tensorflow/gradient_aggregation.py)
- [horovod/tensorflow/gradient_aggregation_eager.py](horovod/tensorflow/gradient_aggregation_eager.py)
- [horovod/tensorflow/keras/__init__.py](horovod/tensorflow/keras/__init__.py)
- [test/parallel/test_tensorflow.py](test/parallel/test_tensorflow.py)
- [test/parallel/test_tensorflow2_keras.py](test/parallel/test_tensorflow2_keras.py)
- [test/parallel/test_tensorflow_keras.py](test/parallel/test_tensorflow_keras.py)

</details>



## Purpose and Scope

This document provides a detailed guide to using Horovod with TensorFlow and Keras for distributed deep learning. It covers the `DistributedOptimizer`, Keras callbacks, collective operations, and training workflows for both TensorFlow 1.x and 2.x (including eager execution).

## Overview

Horovod provides two integration points for TensorFlow-based training:

1. **`horovod.tensorflow`** - Direct TensorFlow integration for graph mode (TF 1.x) and eager mode (TF 2.x)
2. **`horovod.tensorflow.keras`** - Integration with `tf.keras` API
3. **`horovod.keras`** - Integration with standalone Keras (deprecated, use `tf.keras` instead)

All integrations wrap TensorFlow optimizers to coordinate gradient updates across workers using collective communication operations.

**TensorFlow and Keras Integration Architecture**
```mermaid
graph TB
    subgraph "User Code"
        UserScript["Training Script"]
    end
    
    subgraph "Horovod APIs"
        TFModule["horovod.tensorflow<br/>hvd.init()<br/>hvd.DistributedOptimizer<br/>hvd.allreduce()"]
        KerasModule["horovod.tensorflow.keras<br/>hvd.DistributedOptimizer<br/>hvd.callbacks.*"]
    end
    
    subgraph "Framework Bindings"
        TFBindings["horovod/tensorflow/mpi_ops.py"]
        KerasImpl["horovod/_keras/__init__.py<br/>create_distributed_optimizer()"]
    end
    
    subgraph "C++ Extensions"
        TFLib["mpi_lib.so<br/>TensorFlow extension"]
    end
    
    subgraph "Core Operations"
        OpsManager["operations.cc<br/>OperationManager"]
    end
    
    subgraph "Communication Backends"
        NCCL["NCCL"]
        MPI["MPI"]
        Gloo["Gloo"]
    end
    
    UserScript --> TFModule
    UserScript --> KerasModule
    TFModule --> TFBindings
    KerasModule --> KerasImpl
    KerasImpl --> TFBindings
    TFBindings --> TFLib
    TFLib --> OpsManager
    OpsManager --> NCCL
    OpsManager --> MPI
    OpsManager --> Gloo
```

Sources: [horovod/tensorflow/__init__.py:1-50](), [horovod/tensorflow/keras/__init__.py:1-50](), [horovod/_keras/__init__.py:1-40]()

## TensorFlow Integration

### Initialization

Before using any Horovod operations, initialize with `hvd.init()`:

```python
import horovod.tensorflow as hvd
hvd.init()
```

After initialization, query the distributed environment:
- `hvd.size()` - Total number of processes
- `hvd.rank()` - Current process rank (0 to size-1)
- `hvd.local_rank()` - Local process rank on this machine
- `hvd.local_size()` - Number of processes on this machine
- `hvd.cross_rank()` - Rank among processes with same local_rank across machines
- `hvd.cross_size()` - Number of machines

Sources: [horovod/tensorflow/__init__.py:32-35]()

### TensorFlow DistributedOptimizer

The `DistributedOptimizer` wraps a TensorFlow optimizer to synchronize gradients across workers using allreduce.

**DistributedOptimizer Workflow**
```mermaid
graph LR
    subgraph "_DistributedOptimizer"
        ComputeGrads["compute_gradients()"]
        AllreduceGrads["_allreduce_grads()"]
        ApplyGrads["apply_gradients()"]
    end
    
    OrigOpt["Wrapped Optimizer<br/>(e.g. Adam, SGD)"] --> ComputeGrads
    ComputeGrads --> AllreduceGrads
    AllreduceGrads --> CollectiveOps["hvd.allreduce()/<br/>hvd.grouped_allreduce()"]
    CollectiveOps --> AllreduceGrads
    AllreduceGrads --> ApplyGrads
    ApplyGrads --> OrigOpt
```

**Key Parameters:**
- `device_dense` - Device for dense tensor operations (default: GPU if available)
- `device_sparse` - Device for sparse tensor operations (default: GPU if available)
- `compression` - Compression algorithm for gradients (default: none)
- `sparse_as_dense` - Convert sparse gradients to dense (default: False)
- `op` - Reduction operation: `Average`, `Sum`, `Adasum` (default: Average)
- `gradient_predivide_factor` - Pre-scale factor for gradients before allreduce
- `backward_passes_per_step` - Number of backward passes before allreduce (for gradient aggregation)
- `groups` - Grouping for explicit tensor fusion

**Example:**
```python
opt = tf.train.AdamOptimizer(0.001 * hvd.size())
opt = hvd.DistributedOptimizer(
    opt,
    compression=hvd.Compression.fp16,  # Optional compression
    op=hvd.Average
)
train_op = opt.minimize(loss)
```

Sources: [horovod/tensorflow/__init__.py:654-705](), [horovod/tensorflow/__init__.py:551-640]()

### Broadcasting Variables

Initial model weights must be consistent across all workers. Use `hvd.broadcast_variables()` or `BroadcastGlobalVariablesHook`:

**TensorFlow 1.x (Graph Mode):**
```python
# Using hook (recommended)
hooks = [hvd.BroadcastGlobalVariablesHook(0)]
with tf.train.MonitoredTrainingSession(hooks=hooks) as sess:
    sess.run(train_op)

# Or manually broadcast
bcast_op = hvd.broadcast_variables(tf.global_variables(), root_rank=0)
sess.run(bcast_op)
```

**TensorFlow 2.x (Eager Mode):**
```python
# Broadcast after model creation
hvd.broadcast_variables(model.variables, root_rank=0)
hvd.broadcast_variables(optimizer.variables(), root_rank=0)
```

Sources: [horovod/tensorflow/__init__.py:481-496](), [horovod/tensorflow/__init__.py:515-548]()

### Collective Operations

Horovod provides collective operations that work with `tf.Tensor` and `tf.IndexedSlices`:

| Operation | Function | Description |
|-----------|----------|-------------|
| **allreduce** | `hvd.allreduce(tensor, op=hvd.Average)` | Reduce tensor across all workers and return result to all |
| **allgather** | `hvd.allgather(tensor)` | Gather tensors from all workers and concatenate along first dimension |
| **broadcast** | `hvd.broadcast(tensor, root_rank=0)` | Broadcast tensor from root rank to all workers |
| **reducescatter** | `hvd.reducescatter(tensor, op=hvd.Average)` | Reduce and scatter result across workers |
| **alltoall** | `hvd.alltoall(tensor)` | All-to-all scatter/gather operation |
| **grouped_allreduce** | `hvd.grouped_allreduce(tensors, op=hvd.Average)` | Batched allreduce for multiple tensors |

**Reduction Operations:**
- `hvd.Average` - Average values across workers (default)
- `hvd.Sum` - Sum values across workers
- `hvd.Min` - Minimum value across workers
- `hvd.Max` - Maximum value across workers
- `hvd.Product` - Product of values across workers
- `hvd.Adasum` - Adaptive summation for second-order optimization

**Example:**
```python
# Allreduce with average (default)
averaged = hvd.allreduce(tensor, op=hvd.Average)

# Allreduce with sum
summed = hvd.allreduce(tensor, op=hvd.Sum)

# Pre/post scaling for numerical stability
scaled = hvd.allreduce(
    tensor,
    prescale_factor=0.5,   # Scale before allreduce
    postscale_factor=2.0   # Scale after allreduce
)

# IndexedSlices support (for sparse gradients)
sparse_gradient = tf.IndexedSlices(values, indices, dense_shape)
averaged_sparse = hvd.allreduce(sparse_gradient, op=hvd.Average)
```

Sources: [horovod/tensorflow/__init__.py:58-175](), [horovod/tensorflow/__init__.py:232-379](), [horovod/tensorflow/__init__.py:40-41]()

## Keras Integration

Horovod provides two Keras integration packages:

1. **`horovod.tensorflow.keras`** - For `tf.keras` (TensorFlow 2.x, recommended)
2. **`horovod.keras`** - For standalone Keras (deprecated)

### Keras DistributedOptimizer

The Keras `DistributedOptimizer` wraps Keras optimizers and implements the same gradient synchronization as the TensorFlow version.

**Implementation Details:**
```mermaid
graph TD
    subgraph "create_distributed_optimizer()"
        CreateClass["Create _DistributedOptimizer class"]
        WrapBase["Inherit from optimizer.__class__"]
        OverrideGradients["Override get_gradients()/_compute_gradients()"]
        OverrideApply["Override apply_gradients()"]
        OverrideAggregate["Override _aggregate_gradients()"]
    end
    
    UserOpt["User's Keras Optimizer"] --> CreateClass
    CreateClass --> WrapBase
    WrapBase --> OverrideGradients
    OverrideGradients --> OverrideApply
    OverrideApply --> OverrideAggregate
    OverrideAggregate --> AllreduceFunc["_allreduce_grads()"]
    AllreduceFunc --> HvdAllreduce["hvd.allreduce()"]
```

**Example:**
```python
import tensorflow as tf
from tensorflow import keras
import horovod.tensorflow.keras as hvd

hvd.init()

# Pin GPU
gpus = tf.config.experimental.list_physical_devices('GPU')
for gpu in gpus:
    tf.config.experimental.set_memory_growth(gpu, True)
if gpus:
    tf.config.experimental.set_visible_devices(gpus[hvd.local_rank()], 'GPU')

# Build model
model = keras.Sequential([...])

# Wrap optimizer
opt = keras.optimizers.Adam(0.001 * hvd.size())
opt = hvd.DistributedOptimizer(opt)

model.compile(optimizer=opt, loss='categorical_crossentropy')

# Add callbacks for initialization and metric averaging
callbacks = [
    hvd.callbacks.BroadcastGlobalVariablesCallback(0),
    hvd.callbacks.MetricAverageCallback()
]

# Train
model.fit(dataset, epochs=10, callbacks=callbacks)
```

Sources: [horovod/_keras/__init__.py:30-256](), [horovod/tensorflow/keras/__init__.py:49-142]()

### Keras Callbacks

Horovod provides specialized callbacks for Keras training:

#### BroadcastGlobalVariablesCallback

Broadcasts model variables from rank 0 to all workers at the beginning of training.

```python
hvd.callbacks.BroadcastGlobalVariablesCallback(root_rank=0)
```

This callback should be the first callback in the list to ensure variables are synchronized before any other callbacks execute.

#### MetricAverageCallback

Averages metrics across all workers at the end of each epoch. Without this callback, each worker reports its local metrics.

```python
hvd.callbacks.MetricAverageCallback()
```

#### LearningRateWarmupCallback

Gradually increases the learning rate from 0 to the target value during the initial epochs. This is useful when scaling the learning rate by `hvd.size()`.

```python
hvd.callbacks.LearningRateWarmupCallback(
    initial_lr=0.001 * hvd.size(),  # Target learning rate
    warmup_epochs=5                  # Number of warmup epochs
)
```

#### LearningRateScheduleCallback

Adjusts the learning rate according to a schedule during training.

```python
# Constant multiplier schedule
hvd.callbacks.LearningRateScheduleCallback(
    initial_lr=0.001 * hvd.size(),
    multiplier=0.1,       # Multiply LR by this factor
    start_epoch=10,       # Start at epoch 10
    end_epoch=20          # End at epoch 20
)

# Custom multiplier function
def schedule_fn(epoch):
    return epoch * 0.1

hvd.callbacks.LearningRateScheduleCallback(
    initial_lr=0.001 * hvd.size(),
    multiplier=schedule_fn,  # Function: epoch -> multiplier
    start_epoch=5,
    end_epoch=15
)
```

**Complete Training Example:**
```python
import tensorflow as tf
from tensorflow import keras
import horovod.tensorflow.keras as hvd

hvd.init()

# Configure GPUs
gpus = tf.config.experimental.list_physical_devices('GPU')
for gpu in gpus:
    tf.config.experimental.set_memory_growth(gpu, True)
if gpus:
    tf.config.experimental.set_visible_devices(gpus[hvd.local_rank()], 'GPU')

# Model and optimizer
model = keras.models.Sequential([...])
initial_lr = 0.001 * hvd.size()
opt = keras.optimizers.Adam(initial_lr)
opt = hvd.DistributedOptimizer(opt)

model.compile(
    optimizer=opt,
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# Callbacks
callbacks = [
    hvd.callbacks.BroadcastGlobalVariablesCallback(0),
    hvd.callbacks.MetricAverageCallback(),
    hvd.callbacks.LearningRateWarmupCallback(initial_lr=initial_lr, warmup_epochs=5),
    hvd.callbacks.LearningRateScheduleCallback(initial_lr=initial_lr, multiplier=0.1, start_epoch=30)
]

# Only save checkpoints on worker 0
if hvd.rank() == 0:
    callbacks.append(keras.callbacks.ModelCheckpoint('./checkpoint-{epoch}.h5'))

# Train
model.fit(
    train_dataset,
    epochs=40,
    callbacks=callbacks,
    verbose=1 if hvd.rank() == 0 else 0  # Only print on worker 0
)
```

Sources: [horovod/tensorflow/keras/callbacks.py:1-300](), [test/parallel/test_tensorflow2_keras.py:65-138]()

### Loading Keras Models

Horovod provides `hvd.load_model()` to load models saved with Horovod optimizers.

```python
# Save model on rank 0
if hvd.rank() == 0:
    model.save('my_model.h5')

# Load on all ranks
model = hvd.load_model('my_model.h5')
```

The function automatically wraps the loaded optimizer with `DistributedOptimizer`.

**Loading with Custom Optimizers:**
```python
class CustomOptimizer(keras.optimizers.Adam):
    pass

model = hvd.load_model(
    'my_model.h5',
    custom_optimizers=[CustomOptimizer]
)
```

Sources: [horovod/tensorflow/keras/__init__.py:234-268](), [horovod/_keras/__init__.py:296-317]()

## Training Workflows

### TensorFlow 1.x Graph Mode

```python
import tensorflow as tf
import horovod.tensorflow as hvd

hvd.init()

# Pin GPU
config = tf.ConfigProto()
config.gpu_options.visible_device_list = str(hvd.local_rank())

# Build model
model = ...
loss = ...

# Scale learning rate
opt = tf.train.AdamOptimizer(0.001 * hvd.size())
opt = hvd.DistributedOptimizer(opt)

train_op = opt.minimize(loss)

# Broadcast variables
hooks = [hvd.BroadcastGlobalVariablesHook(0)]

# Save only on rank 0
checkpoint_dir = '/tmp/ckpt' if hvd.rank() == 0 else None

with tf.train.MonitoredTrainingSession(
    checkpoint_dir=checkpoint_dir,
    config=config,
    hooks=hooks
) as sess:
    while not sess.should_stop():
        sess.run(train_op)
```

### TensorFlow 2.x Eager Mode

```python
import tensorflow as tf
import horovod.tensorflow as hvd

hvd.init()

# Pin GPU
gpus = tf.config.experimental.list_physical_devices('GPU')
for gpu in gpus:
    tf.config.experimental.set_memory_growth(gpu, True)
if gpus:
    tf.config.experimental.set_visible_devices(gpus[hvd.local_rank()], 'GPU')

# Build model and optimizer
model = tf.keras.Sequential([...])
optimizer = tf.optimizers.Adam(0.001 * hvd.size())

# Broadcast initial variables
hvd.broadcast_variables(model.variables, root_rank=0)
hvd.broadcast_variables(optimizer.variables(), root_rank=0)

@tf.function
def training_step(images, labels):
    with tf.GradientTape() as tape:
        probs = model(images, training=True)
        loss = tf.losses.categorical_crossentropy(labels, probs)
    
    # Horovod: wrap tape to aggregate gradients
    tape = hvd.DistributedGradientTape(tape)
    gradients = tape.gradient(loss, model.trainable_variables)
    optimizer.apply_gradients(zip(gradients, model.trainable_variables))
    
    return loss

# Training loop
for epoch in range(epochs):
    for batch, (images, labels) in enumerate(dataset):
        loss = training_step(images, labels)
        
        if batch % 10 == 0 and hvd.rank() == 0:
            print(f'Epoch {epoch}, Batch {batch}, Loss: {loss}')
```

### TensorFlow 2.x with Keras

```python
import tensorflow as tf
from tensorflow import keras
import horovod.tensorflow.keras as hvd

hvd.init()

# Pin GPU
gpus = tf.config.experimental.list_physical_devices('GPU')
for gpu in gpus:
    tf.config.experimental.set_memory_growth(gpu, True)
if gpus:
    tf.config.experimental.set_visible_devices(gpus[hvd.local_rank()], 'GPU')

# Model
model = keras.Sequential([...])

# Optimizer
opt = keras.optimizers.Adam(0.001 * hvd.size())
opt = hvd.DistributedOptimizer(opt)

model.compile(
    optimizer=opt,
    loss='sparse_categorical_crossentropy',
    metrics=['accuracy']
)

# Callbacks
callbacks = [
    hvd.callbacks.BroadcastGlobalVariablesCallback(0),
    hvd.callbacks.MetricAverageCallback(),
    hvd.callbacks.LearningRateWarmupCallback(
        initial_lr=0.001 * hvd.size(),
        warmup_epochs=5
    )
]

# Only save on rank 0
if hvd.rank() == 0:
    callbacks.append(keras.callbacks.ModelCheckpoint('./model.h5'))

# Train
model.fit(
    train_dataset,
    epochs=24,
    callbacks=callbacks,
    verbose=1 if hvd.rank() == 0 else 0
)
```

Sources: [README.rst:236-276](), [test/parallel/test_tensorflow2_keras.py:65-175](), [examples/tensorflow2_keras_mnist.py]()

## Advanced Features

### Gradient Aggregation

Local gradient aggregation reduces communication frequency by accumulating gradients over multiple backward passes before performing allreduce.

**Implementation Classes:**
- `LocalGradientAggregationHelper` - For graph mode (TensorFlow 1.x)
- `LocalGradientAggregationHelperEager` - For eager mode (TensorFlow 2.x)

**Example:**
```python
# TensorFlow optimizer
opt = tf.train.AdamOptimizer(0.001 * hvd.size())
opt = hvd.DistributedOptimizer(
    opt,
    backward_passes_per_step=4,          # Accumulate 4 batches
    average_aggregated_gradients=True    # Average accumulated gradients
)

# Keras optimizer
opt = keras.optimizers.Adam(0.001 * hvd.size())
opt = hvd.DistributedOptimizer(
    opt,
    backward_passes_per_step=4,
    average_aggregated_gradients=True
)
```

**How It Works:**
```mermaid
graph TD
    Batch1["Batch 1"] --> Accum["Accumulate Gradients"]
    Batch2["Batch 2"] --> Accum
    Batch3["Batch 3"] --> Accum
    Batch4["Batch 4"] --> Accum
    Accum --> Allreduce["Allreduce Accumulated Gradients"]
    Allreduce --> Scale["Scale by backward_passes_per_step<br/>(if average_aggregated_gradients=True)"]
    Scale --> Apply["Apply Gradients"]
```

When `backward_passes_per_step > 1`:
1. Gradients from each backward pass are accumulated locally
2. After N backward passes, accumulated gradients are allreduced
3. If `average_aggregated_gradients=True`, gradients are divided by N
4. Gradients are applied to model variables

Sources: [horovod/tensorflow/gradient_aggregation.py:23-296](), [horovod/tensorflow/gradient_aggregation_eager.py:12-219](), [horovod/_keras/__init__.py:59-80]()

### Sparse Tensor Handling

Horovod supports `tf.IndexedSlices` (sparse gradients) in two modes:

**1. Native Sparse (default):**
```python
# IndexedSlices undergo allgather on values and indices
opt = hvd.DistributedOptimizer(opt, sparse_as_dense=False)
```

**2. Sparse-as-Dense:**
```python
# Convert IndexedSlices to dense tensors before allreduce
opt = hvd.DistributedOptimizer(opt, sparse_as_dense=True)
```

For embeddings and sparse models, `sparse_as_dense=True` is often required:
```python
model = keras.Sequential([
    keras.layers.Embedding(vocab_size, embedding_dim),
    ...
])

opt = hvd.DistributedOptimizer(
    keras.optimizers.Adam(0.001),
    sparse_as_dense=True  # Required for Embedding layers
)
```

Sources: [horovod/tensorflow/__init__.py:102-125](), [test/parallel/test_tensorflow2_keras.py:140-154]()

### Process Sets

Process sets enable collective operations on subsets of workers for hierarchical or model-parallel training.

```python
# Create process set with specific ranks
even_ranks = [i for i in range(hvd.size()) if i % 2 == 0]
even_set = hvd.add_process_set(even_ranks)

# Operations on the process set
if hvd.rank() in even_ranks:
    # Only even-ranked workers participate
    reduced = hvd.allreduce(tensor, process_set=even_set)
    
# Use in optimizer
opt = hvd.DistributedOptimizer(opt, process_set=even_set)

# Remove when done
hvd.remove_process_set(even_set)
```

Sources: [horovod/tensorflow/__init__.py:39](), [horovod/tensorflow/mpi_ops.py]()

### Elastic Training with Keras

Elastic training allows workers to join/leave without stopping training. The `KerasState` class manages state synchronization.

```python
import horovod.tensorflow.keras as hvd

hvd.init()

model = keras.Sequential([...])
optimizer = keras.optimizers.Adam(0.001 * hvd.size())

# Create elastic state
state = hvd.elastic.KerasState(
    model=model,
    optimizer=optimizer,
    batch=0,
    epoch=0
)

# Synchronize state at initialization
state.sync()

# Training loop
for epoch in range(state.epoch, num_epochs):
    for batch in range(state.batch, num_batches):
        # Train step
        ...
        
        # Update state
        state.batch = batch + 1
        
        # Commit periodically
        if batch % 100 == 0:
            state.commit()
    
    state.epoch = epoch + 1
    state.batch = 0
    state.commit()
```

Sources: [horovod/tensorflow/keras/elastic.py](), [test/parallel/test_tensorflow2_keras.py:239-300]()

### Communication Backend Selection

Query available backends:
```python
hvd.nccl_built()  # NCCL for GPU
hvd.mpi_built()   # MPI
hvd.gloo_built()  # Gloo
hvd.ccl_built()   # Intel oneCCL
```

Force specific device for operations:
```python
# Force CPU allreduce (useful for some model architectures)
opt = hvd.DistributedOptimizer(opt, device_dense='/cpu:0')

# Force CPU allgather for sparse operations
opt = hvd.DistributedOptimizer(opt, device_sparse='/cpu:0')
```

Sources: [horovod/tensorflow/__init__.py:36-38](), [docs/gpus.rst:64-99]()

## Best Practices

1. **Scale Learning Rate**: When using data-parallel training, scale the learning rate by the number of workers to account for the effective increase in batch size.

2. **Device Placement**: Always explicitly set GPU device placement based on `hvd.local_rank()` to avoid resource contention.

3. **Broadcast at Start**: Always broadcast variables from rank 0 to all other workers at the beginning of training to ensure consistent initialization.

4. **Checkpoint Management**: Only save checkpoints from rank 0 to avoid corruptions from concurrent writes.

5. **Gradient Aggregation**: For very large models or small batch sizes, use gradient aggregation to reduce communication overhead.

6. **Performance Tuning**:
   - Use NCCL for GPU training
   - For CPU-bound operations, consider using `device_dense='/cpu:0'` in the DistributedOptimizer
   - For GPU memory constraints, consider using `device_sparse='/cpu:0'` for sparse operations

Sources: [README.rst:193-226](README.rst:193-226), [docs/gpus.rst:64-99](docs/gpus.rst:64-99)

## Compatibility Notes

- TensorFlow 1.x and 2.x are both supported, with slightly different APIs in some cases
- For TensorFlow 2.x with eager execution, use the eager-compatible version of gradient aggregation
- When using TensorFlow 2.x, make sure to use the appropriate Keras integration

Sources: [horovod/tensorflow/__init__.py:47-48](horovod/tensorflow/__init__.py:47-48), [test/parallel/test_tensorflow2_keras.py:1-50](test/parallel/test_tensorflow2_keras.py:1-50)

---

# Page: PyTorch Integration

# PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/gpus.rst](docs/gpus.rst)
- [docs/index.rst](docs/index.rst)
- [docs/install.rst](docs/install.rst)
- [docs/summary.rst](docs/summary.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [horovod/common/basics.py](horovod/common/basics.py)
- [horovod/tensorflow/mpi_ops.py](horovod/tensorflow/mpi_ops.py)
- [horovod/torch/__init__.py](horovod/torch/__init__.py)
- [horovod/torch/mpi_ops.py](horovod/torch/mpi_ops.py)

</details>



This page provides a comprehensive documentation of Horovod's PyTorch integration, covering the core functionality, APIs, and best practices for distributed training with PyTorch. For information about TensorFlow integration, see [TensorFlow Integration](#4.2). For MXNet integration, see [MXNet Integration](#4.4).

## Overview

Horovod's PyTorch integration enables efficient distributed deep learning with PyTorch across multiple GPUs and nodes. It provides a simple API that requires minimal code changes to convert a single-GPU PyTorch program into a distributed multi-GPU implementation.

```mermaid
graph TD
    subgraph "Horovod Core"
        Core["Common Horovod Core"]
        Ops["Collective Operations"]
        ProcessSets["Process Sets Management"]
    end
    
    subgraph "PyTorch Integration"
        Init["hvd.init()"]
        CollectiveOps["Collective Operations<br>(allreduce, allgather, broadcast, etc)"]
        DistOpt["DistributedOptimizer"]
        SyncBN["SyncBatchNorm"]
    end
    
    subgraph "PyTorch Application"
        Model["PyTorch Model"]
        Optimizer["PyTorch Optimizer"]
        TrainingLoop["Training Loop"]
    end
    
    Core --> Init
    Ops --> CollectiveOps
    ProcessSets --> Init
    
    Model --> TrainingLoop
    Optimizer --> DistOpt
    
    Init --> TrainingLoop
    CollectiveOps --> TrainingLoop
    DistOpt --> TrainingLoop
    SyncBN --> TrainingLoop
```
Sources: [horovod/torch/__init__.py:1-62](). [horovod/torch/mpi_ops.py:1-382]().

## Core Components

Horovod's PyTorch integration consists of several key components that work together to enable distributed training:

### Initialization and Setup

To use Horovod with PyTorch, you first need to initialize Horovod using `hvd.init()`. This establishes the communication framework and determines the rank and size of the current process in the distributed environment.

```python
import torch
import horovod.torch as hvd

# Initialize Horovod
hvd.init()

# Get rank and size
rank = hvd.rank()
size = hvd.size()
local_rank = hvd.local_rank()

# Pin GPU to local rank
torch.cuda.set_device(hvd.local_rank())
```

Sources: [horovod/torch/__init__.py:32-61](), [horovod/torch/mpi_ops.py:65-74]().

### Reduction Operations

Horovod supports several reduction operations for collective communication:

| Operation | Description |
|-----------|-------------|
| `hvd.Average` | Average values across processes |
| `hvd.Sum` | Sum values across processes |
| `hvd.Adasum` | Adaptive summation algorithm for improved scaling |
| `hvd.Min` | Minimum value across processes |
| `hvd.Max` | Maximum value across processes |
| `hvd.Product` | Product of values across processes |

Sources: [horovod/torch/mpi_ops.py:77-82](), [horovod/common/basics.py:36-41]().

### Collective Communication Operations

Horovod provides various collective communication operations for PyTorch tensors:

```mermaid
flowchart LR
    subgraph "Horovod Collective Operations"
        allreduce["allreduce<br>Averaging or summing tensors"]
        allgather["allgather<br>Concatenating tensors"]
        broadcast["broadcast<br>Sharing a tensor from root rank"]
        alltoall["alltoall<br>Scattering and gathering tensors"]
        reducescatter["reducescatter<br>Reducing and scattering tensors"]
    end
    
    subgraph "Implementation"
        AsyncOps["Asynchronous Operations"]
        SyncOps["Synchronous Operations"]
        InPlaceOps["In-place Operations"]
    end
    
    allreduce --> AsyncOps
    allreduce --> SyncOps
    allreduce --> InPlaceOps
    
    allgather --> AsyncOps
    allgather --> SyncOps
    
    broadcast --> AsyncOps
    broadcast --> SyncOps
    broadcast --> InPlaceOps
    
    alltoall --> AsyncOps
    alltoall --> SyncOps
    
    reducescatter --> AsyncOps
    reducescatter --> SyncOps
```

Sources: [horovod/torch/mpi_ops.py:157-1329]().

#### allreduce

Averages or sums a tensor across all processes. This is the core operation for distributed optimization.

```python
# Synchronous allreduce
result = hvd.allreduce(tensor, name='avg_tensor', op=hvd.Average)

# Asynchronous allreduce
handle = hvd.allreduce_async(tensor, name='async_avg_tensor', op=hvd.Sum)
result = hvd.synchronize(handle)

# In-place allreduce
hvd.allreduce_(tensor, name='inplace_avg_tensor')
```

Sources: [horovod/torch/mpi_ops.py:215-257](), [horovod/torch/mpi_ops.py:157-191](), [horovod/torch/mpi_ops.py:296-329]().

#### allgather

Concatenates a tensor across all processes.

```python
# Synchronous allgather
result = hvd.allgather(tensor, name='gather_tensor')

# Asynchronous allgather
handle = hvd.allgather_async(tensor, name='async_gather_tensor')
result = hvd.synchronize(handle)
```

Sources: [horovod/torch/mpi_ops.py:853-895](), [horovod/torch/mpi_ops.py:823-851]().

#### broadcast

Broadcasts a tensor from the root rank to all other processes.

```python
# Synchronous broadcast
result = hvd.broadcast(tensor, root_rank=0, name='broadcast_tensor')

# Asynchronous broadcast
handle = hvd.broadcast_async(tensor, root_rank=0, name='async_broadcast_tensor')
result = hvd.synchronize(handle)

# In-place broadcast
hvd.broadcast_(tensor, root_rank=0, name='inplace_broadcast_tensor')
```

Sources: [horovod/torch/mpi_ops.py:981-1010](), [horovod/torch/mpi_ops.py:953-979](), [horovod/torch/mpi_ops.py:1044-1064]().

### Distributed Optimizer

The `DistributedOptimizer` is a key component that wraps PyTorch optimizers to perform gradient averaging across all workers during backpropagation. It intercepts the gradients, performs allreduce operations, and then continues with the original optimizer's update.

```python
# Create a PyTorch optimizer
optimizer = torch.optim.SGD(model.parameters(), lr=0.01 * hvd.size())

# Wrap it with Horovod's DistributedOptimizer
optimizer = hvd.DistributedOptimizer(
    optimizer, 
    named_parameters=model.named_parameters(),
    compression=hvd.Compression.fp16  # Optional compression
)
```

```mermaid
sequenceDiagram
    participant App as PyTorch Application
    participant DistOpt as DistributedOptimizer
    participant Horovod as Horovod Core

    App->>DistOpt: optimizer.zero_grad()
    App->>App: Forward pass
    App->>App: Compute loss
    App->>App: loss.backward()
    App->>DistOpt: optimizer.step()
    DistOpt->>Horovod: Allreduce(gradients)
    Horovod-->>DistOpt: Averaged gradients
    DistOpt->>App: Apply gradients
```

Sources: [horovod/torch/__init__.py:55]().

### Parameter Broadcasting

To ensure consistent initialization across all workers, Horovod provides broadcast functions for model parameters. 

```python
# Broadcast parameters from rank 0 to all other processes
hvd.broadcast_parameters(model.state_dict(), root_rank=0)

# Broadcast optimizer state from rank 0 to all other processes
hvd.broadcast_optimizer_state(optimizer, root_rank=0)
```

Sources: [horovod/torch/__init__.py:33]().

## Advanced Features

### Compression

Horovod supports gradient compression to reduce communication bandwidth:

```python
# Use FP16 compression for gradients
optimizer = hvd.DistributedOptimizer(
    optimizer,
    named_parameters=model.named_parameters(),
    compression=hvd.Compression.fp16
)
```

Sources: [horovod/torch/__init__.py:32]().

### Process Sets

Process sets allow you to run collective operations on subsets of processes:

```python
# Create a process set with even ranks
even_ranks = [i for i in range(hvd.size()) if i % 2 == 0]
even_set = hvd.add_process_set(even_ranks)

# Perform allreduce only among processes in even_set
if hvd.rank() in even_ranks:
    result = hvd.allreduce(tensor, process_set=even_set)

# Remove process set when no longer needed
hvd.remove_process_set(even_set)
```

Sources: [horovod/torch/__init__.py:52](), [horovod/torch/mpi_ops.py:157-191]().

### Synchronous Batch Normalization

Horovod provides a SyncBatchNorm layer that synchronizes batch normalization statistics across all processes:

```python
# Replace batch norm layers with synchronized versions
model = hvd.SyncBatchNorm.convert_sync_batchnorm(model)
```

Sources: [horovod/torch/__init__.py:56]().

## Complete Example

Here's a complete example of Horovod with PyTorch:

```python
import torch
import horovod.torch as hvd
from torch.utils.data.distributed import DistributedSampler

# Initialize Horovod
hvd.init()

# Pin GPU to local rank
torch.cuda.set_device(hvd.local_rank())

# Build model
model = Net()
model.cuda()

# Scale learning rate by the number of workers
optimizer = torch.optim.SGD(model.parameters(), lr=0.01 * hvd.size())

# Wrap optimizer with DistributedOptimizer
optimizer = hvd.DistributedOptimizer(
    optimizer,
    named_parameters=model.named_parameters()
)

# Broadcast parameters from rank 0 to all other processes
hvd.broadcast_parameters(model.state_dict(), root_rank=0)
hvd.broadcast_optimizer_state(optimizer, root_rank=0)

# Set up DistributedSampler to partition the dataset
train_dataset = datasets.MNIST('data-%d' % hvd.rank(), train=True, download=True,
                              transform=transforms.ToTensor())
train_sampler = DistributedSampler(train_dataset, num_replicas=hvd.size(), rank=hvd.rank())
train_loader = torch.utils.data.DataLoader(train_dataset, batch_size=32, sampler=train_sampler)

# Training loop
for epoch in range(100):
    train_sampler.set_epoch(epoch)
    for batch_idx, (data, target) in enumerate(train_loader):
        data, target = data.cuda(), target.cuda()
        optimizer.zero_grad()
        output = model(data)
        loss = F.nll_loss(output, target)
        loss.backward()
        optimizer.step()
        
        # Save checkpoints only on worker 0
        if batch_idx % 100 == 0 and hvd.rank() == 0:
            save_checkpoint(model)
```

## Performance Considerations

### Tensor Fusion

Horovod's tensor fusion feature batches small allreduce operations to improve performance. You can control this with:

```python
# Set the tensor fusion threshold (in MB)
os.environ['HOROVOD_FUSION_THRESHOLD'] = '64'
```

### GPU Operations

Horovod uses NCCL for GPU operations when available. Make sure to install Horovod with NCCL support:

```bash
HOROVOD_GPU_OPERATIONS=NCCL pip install horovod
```

Sources: [docs/gpus.rst:11-62]().

### Troubleshooting

If you encounter issues with PyTorch integration, check:

1. **CUDA Compatibility**: Ensure PyTorch and Horovod are built with the same CUDA version.
2. **GPU Visibility**: Make sure each process can only see its assigned GPU.
3. **Memory Issues**: If running out of memory, consider using the CPU for some operations.

```python
# Use CPU for sparse operations (useful for embedding layers)
optimizer = hvd.DistributedOptimizer(
    optimizer,
    named_parameters=model.named_parameters(),
    device_dense='/gpu:0',
    device_sparse='/cpu:0'
)
```

Sources: [docs/troubleshooting.rst:278-314]().

## Integration with Other Horovod Features

Horovod's PyTorch integration works with other Horovod features:

- **Timeline**: Record the timeline of Horovod operations for performance analysis.
- **Autotuning**: Automatically tune Horovod parameters for optimal performance.
- **Elastic Training**: Dynamically add or remove workers during training (requires Gloo).

For more information about these features, refer to their respective documentation sections.

---

# Page: MXNet Integration

# MXNet Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [horovod/__init__.py](horovod/__init__.py)
- [horovod/common/basics.py](horovod/common/basics.py)
- [horovod/tensorflow/mpi_ops.py](horovod/tensorflow/mpi_ops.py)
- [horovod/torch/__init__.py](horovod/torch/__init__.py)
- [horovod/torch/mpi_ops.py](horovod/torch/mpi_ops.py)

</details>



This page describes Horovod's integration with Apache MXNet, which enables distributed deep learning training with MXNet models. For information about using other frameworks with Horovod, see [TensorFlow Integration](4.2) and [PyTorch Integration](4.3).

## Introduction

Horovod's MXNet integration provides a distributed training framework for MXNet, allowing you to scale your MXNet training jobs from a single GPU to multiple GPUs across multiple nodes. The integration seamlessly handles communication between different processes, synchronizing gradients and model parameters during distributed training.

## Architecture

Horovod's MXNet integration consists of several key components:

1. **MXNet-specific tensor adapters** - Convert between MXNet's NDArray format and Horovod's internal representation
2. **Collective operations** - Implementation of distributed operations like allreduce, allgather, broadcast, etc.
3. **Python API** - User-facing functions for easy integration into MXNet training scripts

### MXNet Integration Architecture Diagram

```mermaid
graph TD
    subgraph "MXNet Application"
        MXNetModel["MXNet Model"]
        MXNetOptimizer["MXNet Optimizer"]
    end

    subgraph "Horovod MXNet API Layer"
        HVDInit["hvd.init()"]
        HVDAllreduce["hvd.allreduce()"]
        HVDAllgather["hvd.allgather()"]
        HVDBroadcast["hvd.broadcast()"]
        HVDAlltoall["hvd.alltoall()"]
        HVDReduceScatter["hvd.reducescatter()"]
        HVDDistributedOptimizer["hvd.DistributedOptimizer"]
    end

    subgraph "Horovod C++ Bridge"
        MXAdapter["MXTensor & MXOpContext"]
        MXOps["MXNet MPI Operations"]
    end

    subgraph "Horovod Core"
        HVDCore["Horovod Core Operations"]
        CollectiveOps["Collective Communication Layer"]
    end

    subgraph "Communication Backends"
        MPI["MPI"]
        NCCL["NCCL"]
        Gloo["Gloo"]
        OneCCL["oneCCL"]
    end

    MXNetModel --> MXNetOptimizer
    MXNetOptimizer --> HVDDistributedOptimizer
    
    HVDInit --> MXOps
    HVDAllreduce --> MXOps
    HVDAllgather --> MXOps
    HVDBroadcast --> MXOps
    HVDAlltoall --> MXOps
    HVDReduceScatter --> MXOps
    HVDDistributedOptimizer --> HVDAllreduce
    
    MXOps --> MXAdapter
    MXAdapter --> HVDCore
    HVDCore --> CollectiveOps
    
    CollectiveOps --> MPI
    CollectiveOps --> NCCL
    CollectiveOps --> Gloo
    CollectiveOps --> OneCCL
```

Sources: [horovod/mxnet/mpi_ops.py](), [horovod/mxnet/mpi_ops.cc](), [horovod/mxnet/adapter.h](), [horovod/mxnet/adapter.cc]()

## Setup and Requirements

To use Horovod with MXNet, you need to install both MXNet and Horovod with MXNet support:

1. Install MXNet: `pip install mxnet` (or `mxnet-cu102` for CUDA 10.2 support, etc.)
2. Install Horovod with MXNet support: `HOROVOD_WITH_MXNET=1 pip install horovod[mxnet]`

### MXNet Version Compatibility

Horovod is compatible with MXNet 1.4.1 or later. Some specific MXNet versions have compatibility issues:

- MXNet 1.4.0 and earlier have GCC incompatibility issues
- MXNet 1.5.1, 1.6.0, 1.7.0, and 1.7.0.post1 lack MKLDNN headers and don't work with Horovod
- MXNet 1.5.1.post0, 1.6.0.post0, and 1.7.0.post0 are recommended instead

Sources: [docs/install.rst:81-86]()

## Core Components

### MXNet Tensor Adapter

Horovod provides adapter classes that bridge MXNet NDArrays with Horovod's tensor operations:

1. **MXTensor**: Wraps MXNet's NDArray to implement Horovod's Tensor interface
2. **MXOpContext**: Provides context for operations, managing output allocation
3. **MXPersistentBuffer**: Manages persistent memory buffers for Horovod operations

```mermaid
classDiagram
    class Tensor {
        <<interface>>
        +dtype() DataType
        +shape() TensorShape
        +data() void*
        +size() int64_t
    }
    
    class MXTensor {
        -NDArray* tensor_
        +MXTensor(NDArray* tensor)
        +dtype() DataType
        +shape() TensorShape
        +data() void*
        +size() int64_t
    }
    
    class OpContext {
        <<interface>>
        +AllocatePersistent(size, tensor) Status
        +AllocateOutput(shape, tensor, event) Status
        +AllocateZeros(num_elements, dtype, tensor) Status
        +framework() Framework
    }
    
    class MXOpContext {
        -int device_
        -vector<NDArray*> outputs_
        +MXOpContext(device, principal_output)
        +MXOpContext(device, outputs)
        +AddOutput(output) void
        +AllocatePersistent(size, tensor) Status
        +AllocateOutput(shape, tensor, event) Status
        +AllocateZeros(num_elements, dtype, tensor) Status
        +framework() Framework
    }
    
    Tensor <|-- MXTensor
    OpContext <|-- MXOpContext
```

Sources: [horovod/mxnet/adapter.h:29-73](), [horovod/mxnet/adapter.cc:36-128]()

### Operation Types

Horovod for MXNet supports several collective operations:

1. **allreduce**: Averages gradients across all workers
2. **allgather**: Gathers tensor values from all processes
3. **broadcast**: Broadcasts tensor values from root rank to all processes
4. **alltoall**: Exchanges different data between processes
5. **reducescatter**: Combines values and scatters results across processes

### Operation Flow

```mermaid
sequenceDiagram
    participant App as MXNet Application
    participant HVD as Horovod MXNet API
    participant Adapter as MXTensor Adapter
    participant Core as Horovod Core
    participant Backend as Communication Backend
    
    App->>HVD: Call operation (e.g., hvd.allreduce(tensor))
    HVD->>HVD: Create MpiOpsParam
    HVD->>Adapter: PushHorovodOperation
    Adapter->>Adapter: Register operation with MXNet Engine
    Adapter->>Core: DoHorovodOperation
    Core->>Core: Create ready events list
    Core->>Core: Create callbacks
    Core->>Backend: Enqueue operation
    Backend->>Backend: Perform communication
    Backend->>Core: Execute callbacks
    Core->>Adapter: Update tensor and sync
    Adapter->>HVD: Return result
    HVD->>App: Return processed tensor
```

Sources: [horovod/mxnet/mpi_ops.cc:164-347](), [horovod/mxnet/mpi_ops.cc:349-452]()

## API Reference

### Initialization

Initialize Horovod and get information about the training environment:

```python
import horovod.mxnet as hvd

# Initialize Horovod
hvd.init()

# Get rank and size
rank = hvd.rank()
size = hvd.size()
local_rank = hvd.local_rank()
```

### Tensor Operations

#### Allreduce

Averages tensors across all processes:

```python
# Basic allreduce
output = hvd.allreduce(tensor, name='avg_tensor')

# In-place allreduce
hvd.allreduce_(tensor, name='avg_tensor_inplace')

# With different reduction operations
output = hvd.allreduce(tensor, op=hvd.Sum)
output = hvd.allreduce(tensor, op=hvd.Average)  # Default
output = hvd.allreduce(tensor, op=hvd.Min)
output = hvd.allreduce(tensor, op=hvd.Max)
output = hvd.allreduce(tensor, op=hvd.Product)

# With prescaling and postscaling
output = hvd.allreduce(tensor, prescale_factor=0.5, postscale_factor=2.0)

# Grouped allreduce
outputs = hvd.grouped_allreduce([tensor1, tensor2, tensor3])
```

Sources: [horovod/mxnet/mpi_ops.py:86-252](), [horovod/mxnet/mpi_ops.py:254-307]()

#### Allgather

Concatenates tensors from all processes:

```python
# Basic allgather
output = hvd.allgather(tensor, name='gathered_tensor')

# Grouped allgather
outputs = hvd.grouped_allgather([tensor1, tensor2])
```

Sources: [horovod/mxnet/mpi_ops.py:310-349](), [horovod/mxnet/mpi_ops.py:352-394]()

#### Broadcast

Broadcasts a tensor from root rank to all processes:

```python
# Broadcast tensor from rank 0
output = hvd.broadcast(tensor, root_rank=0, name='broadcast_tensor')

# Broadcast tensor from arbitrary rank
output = hvd.broadcast(tensor, root_rank=5, name='broadcast_tensor')

# Broadcast multiple tensors from root rank
outputs = hvd.broadcast_([tensor1, tensor2], root_rank=0)
```

Sources: [horovod/mxnet/mpi_ops.py:397-435](), [horovod/mxnet/mpi_ops.py:438-471]()

#### Alltoall

Exchanges tensors between all processes:

```python
# Basic alltoall with automatic splitting
output = hvd.alltoall(tensor, name='alltoall_tensor')

# Alltoall with explicit splits
output, received_splits = hvd.alltoall(
    tensor, 
    splits=mx.nd.array([2, 3, 0, 1]),
    name='alltoall_tensor_splits'
)
```

Sources: [horovod/mxnet/mpi_ops.py:474-529]()

#### Reducescatter

Reduces and scatters tensor across all processes:

```python
# Basic reducescatter with default averaging
output = hvd.reducescatter(tensor, name='rs_tensor')

# Reducescatter with sum operation
output = hvd.reducescatter(tensor, op=hvd.Sum, name='rs_tensor_sum')

# Grouped reducescatter
outputs = hvd.grouped_reducescatter([tensor1, tensor2])
```

Sources: [horovod/mxnet/mpi_ops.py:532-590](), [horovod/mxnet/mpi_ops.py:593-649]()

### Distributed Optimizer

Wrap an MXNet optimizer to perform gradient synchronization across workers:

```python
# Create regular MXNet optimizer
optimizer = mx.optimizer.SGD(learning_rate=0.01 * hvd.size())

# Wrap optimizer with Horovod's DistributedOptimizer
optimizer = hvd.DistributedOptimizer(optimizer)
```

Sources: [horovod/mxnet/mpi_ops.py:652-740]()

### Process Sets

Horovod supports creating process sets to perform collective operations on subsets of processes:

```python
# Create a process set with ranks 0, 1, 2
process_set = hvd.add_process_set([0, 1, 2])

# Perform allreduce on just this process set
if hvd.rank() in [0, 1, 2]:
    output = hvd.allreduce(tensor, process_set=process_set)

# Remove process set when done
hvd.remove_process_set(process_set)
```

Sources: [horovod/mxnet/mpi_ops.py:27-30]()

## Usage Example

Here's a complete example of training a model with Horovod and MXNet:

```python
import mxnet as mx
import horovod.mxnet as hvd
from mxnet import autograd, gluon

# Initialize Horovod
hvd.init()

# Pin GPU to local rank
context = mx.gpu(hvd.local_rank())

# Build model
model = gluon.nn.Sequential()
model.add(gluon.nn.Dense(300, activation='relu'))
model.add(gluon.nn.Dense(10))
model.initialize(ctx=context)

# Define loss and optimizer
loss_fn = gluon.loss.SoftmaxCrossEntropyLoss()
optimizer = mx.optimizer.SGD(learning_rate=0.01 * hvd.size())

# Wrap optimizer with Horovod DistributedOptimizer
optimizer = hvd.DistributedOptimizer(optimizer)
trainer = gluon.Trainer(model.collect_params(), optimizer)

# Broadcast parameters from rank 0 to all other processes
hvd.broadcast_parameters(model.collect_params(), root_rank=0)

# Load data
train_data = mx.gluon.data.DataLoader(...)

# Training loop
for epoch in range(num_epochs):
    for batch, (data, label) in enumerate(train_data):
        data = data.as_in_context(context)
        label = label.as_in_context(context)
        
        with autograd.record():
            output = model(data)
            loss = loss_fn(output, label)
        
        loss.backward()
        
        # Synchronize gradients
        trainer.step(batch_size)
        
        if hvd.rank() == 0 and batch % 100 == 0:
            print('Epoch %d, Batch %d, Loss %f' % (epoch, batch, loss.mean().asnumpy()[0]))
```

## Performance Considerations

### Async Operations

Starting with Horovod 0.24.0, MXNet integration supports asynchronous dependency handling on GPU, which can lead to improved performance. This feature is enabled automatically when using MXNet's AsyncGPUEngine.

```python
# Enable MXNet's AsyncGPUEngine (must be set before any MXNet operations)
import os
os.environ['MXNET_ASYNC_GPU_ENGINE'] = '1'
```

Sources: [CHANGELOG.md:217-242]()

### FP16 Compression

Horovod supports FP16 compression for MXNet, which can reduce communication overhead:

```python
# Enable FP16 compression
compression = hvd.Compression.fp16

# Use compression with allreduce
output = hvd.allreduce(tensor, compression=compression)
```

Sources: [CHANGELOG.md:268]()

### Tensor Fusion

Tensor fusion batches small operations together to improve communication efficiency:

```python
# Set Horovod tensor fusion threshold (in bytes)
os.environ['HOROVOD_FUSION_THRESHOLD'] = '134217728'  # 128 MB

# Set cycle time for tensor fusion
os.environ['HOROVOD_CYCLE_TIME'] = '1.0'  # 1 ms
```

## Troubleshooting

### Common Issues

1. **Memory errors**: If you're running out of GPU memory, consider using CPU operations:
   ```python
   hvd.allreduce(tensor, device='/cpu:0')
   ```

2. **MXNet version incompatibility**: Ensure you're using a compatible MXNet version (1.4.1 or later, avoiding known problematic versions).

3. **NCCL errors**: If using NCCL for GPU operations, ensure you have compatible CUDA and NCCL versions.
   ```python
   # Check if NCCL is built
   print(hvd.nccl_built())
   ```

4. **Synchronization issues**: When using asynchronous engine, make sure tensors are properly synchronized:
   ```python
   # Force synchronization if needed
   output.wait_to_read()
   ```

## Additional Features

### Broadcasting Objects

Horovod supports broadcasting arbitrary Python objects:

```python
# Broadcast configuration dictionary from rank 0
config = {'batch_size': 32, 'lr': 0.001}
config = hvd.broadcast_object(config, root_rank=0)
```

Sources: [horovod/mxnet/mpi_ops.py:837-864]()

### Barrier Operation

Synchronize all processes with a barrier operation:

```python
# Wait for all processes to reach this point
hvd.barrier()
```

This is useful for ensuring all processes have completed a task before proceeding.

Sources: [horovod/mxnet/mpi_ops.py:867-880]()

## Recent Updates

Horovod's MXNet integration has seen several improvements in recent versions:

- **v0.24.0**: Added support for MXNet async dependency engine
- **v0.23.0**: Added FP16 compression for MXNet
- **v0.22.0**: Fixed handling of IndexedSlices in certain operations

For the complete history of changes, refer to the Horovod changelog.

Sources: [CHANGELOG.md:217-242](), [CHANGELOG.md:268]()

---

# Page: Elastic Training

# Elastic Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/mocks.py](docs/mocks.py)
- [docs/ray.rst](docs/ray.rst)
- [horovod/__init__.py](horovod/__init__.py)
- [horovod/ray/__init__.py](horovod/ray/__init__.py)
- [horovod/ray/adapter.py](horovod/ray/adapter.py)
- [horovod/ray/elastic.py](horovod/ray/elastic.py)
- [horovod/ray/runner.py](horovod/ray/runner.py)
- [horovod/ray/strategy.py](horovod/ray/strategy.py)
- [horovod/ray/utils.py](horovod/ray/utils.py)
- [horovod/ray/worker.py](horovod/ray/worker.py)
- [test/single/test_ray.py](test/single/test_ray.py)
- [test/single/test_ray_elastic.py](test/single/test_ray_elastic.py)

</details>



This document describes Horovod's elastic training capabilities, which enable distributed training jobs to automatically scale up or down in response to changes in available computing resources. Elastic training provides fault tolerance and allows training to continue even when workers are added or removed during execution.

For information about basic distributed training concepts, see [Distributed Training Concepts](#5). For non-elastic training with Ray, see [RayExecutor](#7.1).

## Overview

Elastic training in Horovod allows training jobs to dynamically adjust the number of workers during execution. This enables:

- **Auto-scaling**: Automatically use more workers when resources become available
- **Fault tolerance**: Continue training when workers fail or are preempted
- **Resource optimization**: Scale down when resources are needed elsewhere
- **Cost efficiency**: Use spot instances or preemptible VMs without job interruption

The key difference from static training is that the number of workers is not fixed at job start. Instead, training continues as long as a minimum number of workers remains available, and can scale up to a maximum limit when resources permit.

**Sources**: [CHANGELOG.md:482](), [horovod/ray/elastic.py:150-186]()

## Key Concepts

### Worker Boundaries

Elastic training operates within defined boundaries:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `min_workers` | Minimum number of workers required to continue training | Required |
| `max_workers` | Maximum number of workers that will be used | Unbounded |
| `reset_limit` | Maximum number of scale up/down events before job terminates | Unbounded |
| `elastic_timeout` | Timeout for elastic initialization after scaling | 600 seconds |

When the number of available workers drops below `min_workers`, training pauses and waits for more workers to become available. When workers are added or removed, Horovod performs a rendezvous to reconfigure the worker mesh.

**Sources**: [horovod/ray/runner.py:191-207](), [horovod/ray/elastic.py:188-253]()

### Host Discovery

Elastic training requires a discovery mechanism to detect available hosts and slots:

```mermaid
graph TB
    Discovery["HostDiscovery<br/>(Abstract)"]
    RayDiscovery["RayHostDiscovery"]
    TestDiscovery["TestDiscovery"]
    SparkDiscovery["Spark Discovery"]
    
    Discovery --> RayDiscovery
    Discovery --> TestDiscovery
    Discovery --> SparkDiscovery
    
    RayDiscovery --> RayState["ray.nodes()"]
    RayDiscovery --> Slots["Calculate slots<br/>from CPU/GPU"]
    
    SparkDiscovery --> SparkExecutors["Spark Executors"]
    
    TestDiscovery --> Schedule["Predefined<br/>Schedule"]
```

**Sources**: [horovod/ray/elastic.py:39-71](), [test/single/test_ray_elastic.py:143-210]()

### State Management

Elastic training requires explicit state management to handle scaling events:

- **State Objects**: Framework-specific state objects (`TorchState`, `KerasState`) that wrap model, optimizer, and custom state
- **Commit/Restore**: Workers periodically commit state; on scaling events, state is restored to all workers
- **Callbacks**: User-defined callbacks execute when state is reset after scaling

```mermaid
graph LR
    Training["Training Loop"] --> Commit["state.commit()"]
    Commit --> StateStore["State Storage"]
    
    ScaleEvent["Scale Event"] --> Reset["State Reset"]
    Reset --> Restore["Restore from StateStore"]
    Restore --> Callback["Reset Callbacks"]
    Callback --> Continue["Continue Training"]
```

**Sources**: [test/single/test_ray_elastic.py:224-249](), [docs/ray.rst:134-149]()

## Architecture

### Elastic vs Static Execution

The `RayExecutor` class supports both static and elastic modes through a unified interface:

```mermaid
graph TB
    RayExecutor["RayExecutor.__init__"]
    
    RayExecutor --> CheckParams{"min_workers<br/>provided?"}
    
    CheckParams -->|Yes| ElasticParams["ElasticParams"]
    CheckParams -->|No| StaticParams["StaticParams"]
    
    ElasticParams --> ElasticAdapter["ElasticAdapter"]
    StaticParams --> StaticAdapter["StaticAdapter"]
    
    ElasticAdapter --> ElasticDriver["ElasticDriver"]
    ElasticAdapter --> Discovery["Host Discovery"]
    
    StaticAdapter --> Coordinator["Coordinator"]
    StaticAdapter --> Workers["Fixed Worker Set"]
```

**Sources**: [horovod/ray/runner.py:242-289](), [horovod/ray/adapter.py:22-127]()

### Elastic Ray Executor Components

The elastic Ray implementation consists of several key components:

```mermaid
graph TB
    subgraph "User API"
        Exec["RayExecutor<br/>(min_workers=1, max_workers=10)"]
    end
    
    subgraph "Discovery Layer"
        Discovery["RayHostDiscovery"]
        Nodes["ray.nodes()"]
        Discovery --> Nodes
    end
    
    subgraph "Driver Layer"
        Driver["ElasticDriver"]
        Rendezvous["RendezvousServer"]
        Handler["Rendezvous Handler"]
        
        Driver --> Rendezvous
        Rendezvous --> Handler
    end
    
    subgraph "Worker Management"
        Spawn["spawn_worker_fn"]
        Workers["BaseHorovodWorker<br/>Ray Actors"]
        Queue["ray.util.Queue"]
        
        Spawn --> Workers
        Workers --> Queue
    end
    
    Exec --> Discovery
    Exec --> Driver
    Driver --> Spawn
```

This diagram shows the components involved in elastic training:

- **RayExecutor**: Entry point configured with elastic parameters
- **RayHostDiscovery**: Monitors Ray cluster state to detect available hosts
- **ElasticDriver**: Coordinates worker lifecycle and scaling events
- **RendezvousServer**: Manages worker registration and mesh formation
- **Worker Management**: Spawns and monitors workers as Ray actors

**Sources**: [horovod/ray/elastic.py:150-296](), [horovod/ray/runner.py:168-422]()

### Worker Lifecycle in Elastic Mode

```mermaid
sequenceDiagram
    participant Driver as ElasticDriver
    participant Discovery as RayHostDiscovery
    participant Rendezvous as RendezvousServer
    participant Worker as BaseHorovodWorker
    
    Driver->>Discovery: find_available_hosts_and_slots()
    Discovery-->>Driver: host_mapping
    
    Driver->>Driver: wait_for_available_slots(min_workers)
    
    Driver->>Rendezvous: start(handler)
    Rendezvous-->>Driver: rendezvous_port
    
    Driver->>Worker: spawn workers (remote actors)
    Worker->>Rendezvous: register
    
    Worker->>Worker: hvd.init()
    Worker->>Worker: training_fn()
    
    Discovery->>Driver: host change detected
    Driver->>Worker: signal to pause
    Worker->>Worker: state.commit()
    
    Driver->>Rendezvous: update worker mesh
    Driver->>Worker: spawn new workers
    Worker->>Worker: state.restore()
    Worker->>Worker: continue training
```

**Sources**: [horovod/ray/elastic.py:285-393](), [test/single/test_ray_elastic.py:263-316]()

### ElasticDriver Integration

The `ElasticDriver` is the core component managing elastic execution:

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `ElasticDriver` | `horovod.runner.elastic.driver` | Worker lifecycle, scaling coordination |
| `RendezvousServer` | `horovod.runner.http.http_server` | Worker registration endpoint |
| `create_rendezvous_handler` | `horovod.runner.elastic.rendezvous` | Handler factory for rendezvous |
| `HostDiscovery` | `horovod.runner.elastic.discovery` | Abstract discovery interface |

**Sources**: [horovod/ray/elastic.py:288-296]()

## Using Elastic Training

### Ray Elastic Execution

The `RayExecutor` provides elastic training on Ray clusters:

```python
# Example elastic training function
def training_fn():
    import horovod.torch as hvd
    hvd.init()
    
    model = create_model()
    optimizer = create_optimizer(model)
    
    @hvd.elastic.run
    def train(state):
        for state.epoch in range(state.epoch, num_epochs):
            train_epoch(model, optimizer)
            state.commit()  # Checkpoint state for fault tolerance
    
    state = hvd.elastic.TorchState(model, optimizer, epoch=0)
    train(state)

# Create elastic executor
executor = RayExecutor(
    settings,
    min_workers=2,      # Minimum workers required
    max_workers=10,     # Maximum workers to use
    reset_limit=None,   # No limit on scaling events
    cpus_per_worker=4,
    use_gpu=True
)

executor.start()
results = executor.run(training_fn)
executor.shutdown()
```

Key differences from static execution:
- Must specify `min_workers` instead of `num_workers`
- Training function must use `@hvd.elastic.run` decorator
- Must use state objects (`TorchState`, `KerasState`) for checkpointing
- Must call `state.commit()` periodically to save state

**Sources**: [docs/ray.rst:110-166](), [test/single/test_ray_elastic.py:223-249]()

### RayExecutor Parameters for Elastic Mode

```mermaid
graph TB
    Init["RayExecutor.__init__"]
    
    Init --> MinWorkers{"min_workers<br/>specified?"}
    MinWorkers -->|Yes| ElasticMode["Elastic Mode"]
    MinWorkers -->|No| StaticMode["Static Mode"]
    
    ElasticMode --> ElasticParams["ElasticParams<br/>- min_workers<br/>- max_workers<br/>- reset_limit<br/>- cooldown_range<br/>- elastic_timeout<br/>- override_discovery"]
    
    StaticMode --> StaticParams["StaticParams<br/>- num_workers<br/>- num_hosts<br/>- num_workers_per_host"]
    
    ElasticParams --> Validate1{"max_workers without<br/>min_workers?"}
    Validate1 -->|Yes| Error1["ValueError"]
    Validate1 -->|No| Validate2{"Both min_workers<br/>and num_workers?"}
    
    Validate2 -->|Yes| Error2["ValueError"]
    Validate2 -->|No| CreateParams["Create Params Object"]
```

**Sources**: [horovod/ray/runner.py:253-289]()

### Host Discovery Mechanisms

#### RayHostDiscovery

The `RayHostDiscovery` class monitors Ray cluster state:

```python
class RayHostDiscovery:
    def find_available_hosts_and_slots(self) -> Dict[str, int]:
        alive_nodes = [k for k in ray.nodes() if k["alive"]]
        host_mapping = {}
        for node in alive_nodes:
            hostname = node["NodeManagerAddress"]
            resources = node["Resources"]
            slots = resources.get("CPU", 0) // self.cpus_per_slot
            if self.use_gpu:
                gpu_slots = resources.get("GPU", 0) // self.gpus_per_slot
                slots = min(slots, gpu_slots)
            if slots:
                host_mapping[hostname] = slots
        return host_mapping
```

This discovery mechanism:
- Queries `ray.nodes()` for cluster state
- Calculates available slots based on CPU/GPU resources
- Respects `cpus_per_slot` and `gpus_per_slot` configuration
- Returns mapping of hostname to number of available slots

**Sources**: [horovod/ray/elastic.py:39-71](), [test/single/test_ray_elastic.py:48-141]()

### Fault Tolerance and Recovery

Elastic training provides fault tolerance through state management:

```mermaid
graph TB
    Normal["Normal Training"] --> Failure{"Worker Failure<br/>or Removal"}
    
    Failure --> BelowMin{"Workers <<br/>min_workers?"}
    
    BelowMin -->|Yes| Wait["Wait for Resources"]
    BelowMin -->|No| Pause["Pause Training"]
    
    Wait --> CheckResources{"Resources<br/>Available?"}
    CheckResources -->|No| Wait
    CheckResources -->|Yes| Rendezvous
    
    Pause --> Rendezvous["Perform Rendezvous"]
    Rendezvous --> Restore["Restore State"]
    Restore --> Callbacks["Execute Reset Callbacks"]
    Callbacks --> Resume["Resume Training"]
    
    Resume --> Normal
```

Key recovery mechanisms:

1. **State Commit**: Workers periodically call `state.commit()` to checkpoint
2. **Automatic Pause**: Training pauses when workers are removed
3. **Rendezvous**: Workers rejoin the mesh after scaling events
4. **State Restore**: All workers receive the latest committed state
5. **Reset Callbacks**: User callbacks execute to reinitialize ephemeral state

**Sources**: [test/single/test_ray_elastic.py:252-316](), [horovod/ray/elastic.py:352-393]()

### Scaling Events and Reset Limit

The `reset_limit` parameter controls how many scaling events are allowed:

```python
settings = RayExecutor.create_settings(...)
executor = RayExecutor(
    settings,
    min_workers=2,
    max_workers=10,
    reset_limit=5  # Allow 5 scale up/down events
)
```

When the reset limit is reached, the job terminates. This prevents infinite retry loops in unstable environments. Setting `reset_limit=None` allows unlimited scaling events.

**Sources**: [horovod/ray/elastic.py:188-253](), [horovod/ray/runner.py:191-207]()

## Bare Metal Elastic Training

Elastic training is also supported on bare metal (non-Ray) environments through the `horovod.runner.elastic` module:

```python
from horovod.runner.elastic.settings import ElasticSettings
from horovod.runner.elastic.driver import ElasticDriver

settings = ElasticSettings(
    discovery=custom_discovery,
    min_num_proc=2,
    max_num_proc=10
)

# Training script must use @hvd.elastic.run
```

The bare metal implementation requires:
- Custom host discovery implementation
- Gloo controller for communication
- SSH access between hosts (configurable)

**Sources**: [CHANGELOG.md:482-484]()

## Spark Elastic Training

Elastic training is supported with Spark executors. When Spark scales executors up or down, Horovod training automatically adjusts:

```python
from horovod.spark.common.backend import SparkBackend

# Spark backend handles elastic scaling
backend = SparkBackend(...)
backend.run(training_fn, ...)
```

Spark elastic training:
- Monitors Spark executor lifecycle
- Automatically adapts to executor additions/removals
- Integrates with Spark's resource management

**Sources**: [CHANGELOG.md:155](), [CHANGELOG.md:483]()

## Implementation Details

### ElasticRayExecutor (Deprecated)

The `ElasticRayExecutor` class was the original elastic API for Ray. It has been deprecated in favor of the unified `RayExecutor` interface:

```python
# Deprecated approach
executor = ElasticRayExecutor(
    settings, 
    use_gpu=True,
    cpus_per_slot=2
)

# Current approach
executor = RayExecutor(
    settings,
    min_workers=1,  # Enables elastic mode
    cpus_per_worker=2,
    use_gpu=True
)
```

The deprecated `ElasticRayExecutor` still exists for backward compatibility but new code should use `RayExecutor` with `min_workers`.

**Sources**: [horovod/ray/elastic.py:150-186](), [CHANGELOG.md:232](), [horovod/ray/__init__.py:1-6]()

### Worker Spawn Function

The elastic executor creates a spawn function that manages worker lifecycle:

```python
def _create_spawn_worker_fn(self, return_results, worker_fn, queue):
    def worker_loop(slot_info, events):
        worker = self._create_remote_worker(slot_info, worker_env_vars)
        
        # Ping worker to ensure it's alive
        if not ping_worker(worker):
            return 1, time.time()
        
        # Execute training function
        future = worker.execute.remote(lambda _: worker_fn())
        
        # Monitor for completion or failure
        while result is None:
            try:
                retval = ray.get(future, timeout=0.1)
                return_results.append((slot_info.rank, retval))
                result = 0, time.time()
            except GetTimeoutError:
                if any(e.is_set() for e in events):
                    ray.kill(worker)
                    result = 1, time.time()
            except Exception as e:
                ray.kill(worker)
                result = 1, time.time()
        return result
    
    return worker_loop
```

This spawn function:
- Creates Ray actors as workers
- Validates worker health before use
- Monitors execution and handles failures
- Returns exit codes and timestamps for the driver

**Sources**: [horovod/ray/elastic.py:342-393]()

### Environment Variables for Elastic Mode

The elastic Ray executor sets environment variables for workers:

```python
self.run_env_vars = create_run_env_vars(
    server_ip, nics, global_rendezv_port, elastic=True
)
```

Key environment variables include:
- `HOROVOD_GLOO_RENDEZVOUS_ADDR`: Rendezvous server address
- `HOROVOD_GLOO_RENDEZVOUS_PORT`: Rendezvous server port
- `HOROVOD_CONTROLLER`: Set to "gloo"
- `HOROVOD_CPU_OPERATIONS`: Set to "gloo"
- `CUDA_VISIBLE_DEVICES`: GPU assignments (if using GPUs)

**Sources**: [horovod/ray/elastic.py:313-317](), [horovod/ray/runner.py:549-558]()

### Callback Processing

Elastic training supports callbacks for logging and monitoring:

```python
def _process_calls(queue, callbacks, event):
    if not callbacks:
        return
    while queue.actor:
        if not queue.empty():
            result = queue.get_nowait()
            for c in callbacks:
                c(result)
        elif event.is_set():
            break
        time.sleep(0.1)

# Usage
trace = StatusCallback()
results = executor.run(training_fn, callbacks=[trace])
events = trace.fetch()
```

Callbacks receive logged values from rank 0 workers, enabling real-time monitoring of training progress during elastic scaling events.

**Sources**: [horovod/ray/elastic.py:427-450](), [test/single/test_ray_elastic.py:212-221]()

---

# Page: Distributed Training Concepts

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

# Page: Collective Operations

# Collective Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [horovod/common/basics.py](horovod/common/basics.py)
- [horovod/common/common.h](horovod/common/common.h)
- [horovod/common/operations.cc](horovod/common/operations.cc)
- [horovod/common/operations.h](horovod/common/operations.h)
- [horovod/common/ops/gpu_operations.cc](horovod/common/ops/gpu_operations.cc)
- [horovod/common/ops/gpu_operations.h](horovod/common/ops/gpu_operations.h)
- [horovod/common/ops/mpi_gpu_operations.cc](horovod/common/ops/mpi_gpu_operations.cc)
- [horovod/common/ops/mpi_gpu_operations.h](horovod/common/ops/mpi_gpu_operations.h)
- [horovod/common/ops/nccl_operations.cc](horovod/common/ops/nccl_operations.cc)
- [horovod/common/ops/nccl_operations.h](horovod/common/ops/nccl_operations.h)
- [horovod/tensorflow/mpi_ops.cc](horovod/tensorflow/mpi_ops.cc)
- [horovod/tensorflow/mpi_ops.py](horovod/tensorflow/mpi_ops.py)
- [horovod/torch/__init__.py](horovod/torch/__init__.py)
- [horovod/torch/mpi_ops.py](horovod/torch/mpi_ops.py)
- [horovod/torch/mpi_ops_v2.cc](horovod/torch/mpi_ops_v2.cc)
- [test/parallel/test_torch.py](test/parallel/test_torch.py)

</details>



## Purpose and Scope

This page describes Horovod's collective communication operations, which are the fundamental primitives for distributed training. Collective operations enable multiple processes to exchange data efficiently across a cluster. This includes:

- **Allreduce**: Combine tensors from all processes using a reduction operation
- **Allgather**: Concatenate tensors from all processes
- **Broadcast**: Distribute a tensor from one process to all others
- **Reducescatter**: Reduce tensors and distribute partitions to processes
- **Alltoall**: Exchange partitioned data between all processes

For information about using these operations with process sets (subsets of processes), see [Process Sets](#5.2). For gradient aggregation strategies that build on these operations, see [Gradient Aggregation](#5.3).

---

## Collective Operations Overview

Collective operations are implemented across all supported ML frameworks (TensorFlow, PyTorch, MXNet) and can execute on multiple backends (MPI, NCCL, Gloo, CCL). The operations are asynchronous and automatically enqueued by the framework-specific API.

### Operation Categories

| Operation | Description | Output Shape | Primary Use Case |
|-----------|-------------|--------------|------------------|
| **Allreduce** | Reduce across all processes | Same as input | Gradient averaging |
| **Allgather** | Concatenate along first dimension | `[N*input.shape[0], ...]` | Gathering metrics |
| **Broadcast** | Copy from root to all | Same as input | Parameter initialization |
| **Reducescatter** | Reduce then scatter partitions | `[input.shape[0]/N, ...]` | Optimizer state sharding |
| **Alltoall** | Personalized all-to-all exchange | Varies by splits | Model parallelism |

Where `N` is the number of processes.

**Sources:** [horovod/common/operations.h:185-238](), [horovod/torch/mpi_ops.py:157-296](), [horovod/tensorflow/mpi_ops.py:115-480]()

---

## Allreduce Operation

Allreduce is the most commonly used collective operation in distributed training. It combines tensors from all processes using a reduction operation (sum, average, min, max, product, or Adasum) and distributes the result back to all processes.

### Visual Representation

```mermaid
graph TB
    subgraph "Process 0"
        T0["Tensor: [1,2,3]"]
    end
    subgraph "Process 1"
        T1["Tensor: [4,5,6]"]
    end
    subgraph "Process 2"
        T2["Tensor: [7,8,9]"]
    end
    
    subgraph "Allreduce Sum"
        AR["Sum operation<br/>across all processes"]
    end
    
    subgraph "Result on All Processes"
        R0["Result: [12,15,18]"]
        R1["Result: [12,15,18]"]
        R2["Result: [12,15,18]"]
    end
    
    T0 --> AR
    T1 --> AR
    T2 --> AR
    
    AR --> R0
    AR --> R1
    AR --> R2
```

### API Usage Examples

**PyTorch:**
```python
import horovod.torch as hvd

# Sum across all processes
summed = hvd.allreduce(tensor, op=hvd.Sum)

# Average across all processes (typical for gradients)
averaged = hvd.allreduce(tensor, op=hvd.Average)

# In-place version
hvd.allreduce_(tensor, op=hvd.Sum)

# With prescaling and postscaling
scaled = hvd.allreduce(tensor, op=hvd.Sum, 
                       prescale_factor=0.5, 
                       postscale_factor=2.0)
```

**TensorFlow:**
```python
import horovod.tensorflow as hvd

# Average across all processes
averaged = hvd.allreduce(tensor, op=hvd.Average)

# Sum with custom name
summed = hvd.allreduce(tensor, name='my_allreduce', op=hvd.Sum)
```

### Enqueue and Execution Flow

```mermaid
graph TB
    USER["User calls<br/>hvd.allreduce()"]
    
    subgraph "Python API Layer"
        PY_API["allreduce()<br/>horovod/torch/mpi_ops.py"]
        PY_ASYNC["allreduce_async()<br/>Returns handle"]
    end
    
    subgraph "C++ Extension"
        CPP_ENQUEUE["DoAllreduce()<br/>horovod/torch/mpi_ops_v2.cc:76"]
        CPP_FUNC["EnqueueTensorAllreduce()<br/>horovod/common/ops/collective_operations.cc"]
    end
    
    subgraph "Operation Queue"
        TENSOR_QUEUE["TensorQueue<br/>Buffers requests"]
        TENSOR_ENTRY["TensorTableEntry<br/>name, tensor, callback"]
    end
    
    subgraph "Background Thread"
        BG_LOOP["RunLoopOnce()<br/>horovod/common/operations.cc:751"]
        OP_MANAGER["OperationManager::ExecuteOperation()<br/>horovod/common/ops/operation_manager.cc"]
    end
    
    subgraph "Backend Selection"
        NCCL["NCCLAllreduce<br/>GPU operations"]
        MPI["MPIAllreduce<br/>CPU operations"]
        GLOO["GlooAllreduce<br/>CPU/GPU fallback"]
    end
    
    USER --> PY_API
    PY_API --> PY_ASYNC
    PY_ASYNC --> CPP_ENQUEUE
    CPP_ENQUEUE --> CPP_FUNC
    CPP_FUNC --> TENSOR_QUEUE
    TENSOR_QUEUE --> TENSOR_ENTRY
    
    TENSOR_ENTRY --> BG_LOOP
    BG_LOOP --> OP_MANAGER
    
    OP_MANAGER --> NCCL
    OP_MANAGER --> MPI
    OP_MANAGER --> GLOO
```

### Implementation Details

The allreduce implementation varies by backend:

**NCCL (GPU):**
- Uses `ncclAllReduce()` for efficient GPU-to-GPU communication
- Supports hierarchical allreduce for multi-node clusters
- Automatically selects between ring allreduce and tree allreduce

**MPI (CPU/GPU):**
- Uses `MPI_Allreduce()` for standard reductions
- Supports Adasum algorithm for adaptive summation
- Can perform GPU operations via MPI with CUDA-aware MPI

**Gloo (CPU/GPU):**
- Pure C++ implementation without MPI dependency
- Supports ring-based allreduce algorithm
- Works across heterogeneous environments

**Sources:** [horovod/torch/mpi_ops.py:157-258](), [horovod/torch/mpi_ops_v2.cc:76-114](), [horovod/common/ops/nccl_operations.cc:185-287]()

---

## Reduction Operations

Allreduce supports multiple reduction operations for different use cases:

### Supported Operations

| Operation | C++ Enum | Description | Use Case |
|-----------|----------|-------------|----------|
| **Sum** | `ReduceOp::SUM` | Element-wise sum | Gradient accumulation |
| **Average** | `ReduceOp::AVERAGE` | Mean across processes | Gradient averaging |
| **Min** | `ReduceOp::MIN` | Element-wise minimum | Metric tracking |
| **Max** | `ReduceOp::MAX` | Element-wise maximum | Metric tracking |
| **Product** | `ReduceOp::PRODUCT` | Element-wise product | Specialized algorithms |
| **Adasum** | `ReduceOp::ADASUM` | Adaptive summation | Improved convergence |

### Adasum Operation

Adasum is a specialized reduction algorithm that preserves gradient direction better than simple averaging, particularly useful for large batch training:

```python
# Adasum for better convergence with large batches
output = hvd.allreduce(gradients, op=hvd.Adasum)
```

**Requirements for Adasum:**
- Number of processes must be a power of 2
- NCCL backend required for GPU tensors
- Not compatible with process sets (only global communicator)

**Sources:** [horovod/torch/mpi_ops.py:110-154](), [horovod/common/basics.py:36-41](), [test/parallel/test_torch.py:232-311]()

---

## Allgather Operation

Allgather concatenates tensors from all processes along the first dimension. Each process contributes a tensor, and all processes receive the concatenated result.

### Visual Representation

```mermaid
graph TB
    subgraph "Process 0"
        T0["Tensor<br/>shape: [2,3]<br/>data: [[1,2,3]<br/>[4,5,6]]"]
    end
    subgraph "Process 1"
        T1["Tensor<br/>shape: [3,3]<br/>data: [[7,8,9]<br/>[10,11,12]<br/>[13,14,15]]"]
    end
    subgraph "Process 2"
        T2["Tensor<br/>shape: [1,3]<br/>data: [[16,17,18]]"]
    end
    
    subgraph "Allgather Operation"
        AG["Concatenate along<br/>dimension 0"]
    end
    
    subgraph "Result on All Processes"
        R["Output<br/>shape: [6,3]<br/>data: [[1,2,3],[4,5,6],<br/>[7,8,9],[10,11,12],<br/>[13,14,15],[16,17,18]]"]
    end
    
    T0 --> AG
    T1 --> AG
    T2 --> AG
    AG --> R
```

### API Usage Examples

**PyTorch:**
```python
import horovod.torch as hvd

# Basic allgather
gathered = hvd.allgather(tensor)

# Asynchronous version
handle = hvd.allgather_async(tensor)
result = hvd.synchronize(handle)
```

**TensorFlow:**
```python
import horovod.tensorflow as hvd

# Allgather operation
gathered = hvd.allgather(tensor)
```

### Implementation Flow

The allgather operation requires coordination to determine output sizes:

1. **Size Exchange**: Each process communicates its first dimension size
2. **Output Allocation**: Processes allocate output buffer based on total size
3. **Data Gathering**: Backend performs the actual gather operation
4. **Result Distribution**: All processes receive the complete concatenated tensor

**Key Characteristics:**
- Input tensors can have different sizes in the first dimension
- All other dimensions must match across processes
- Output shape is `[sum of all first dimensions, remaining dimensions]`
- Useful for gathering metrics, labels, or predictions from all workers

**Sources:** [horovod/torch/mpi_ops.py:368-432](), [horovod/tensorflow/mpi_ops.py:206-256](), [horovod/common/ops/gpu_operations.cc:281-396]()

---

## Broadcast Operation

Broadcast distributes a tensor from a root process to all other processes. The tensor value from the root rank is copied to all other ranks.

### Visual Representation

```mermaid
graph TB
    subgraph "Root Process rank=0"
        ROOT["Tensor: [1,2,3,4,5]"]
    end
    
    subgraph "Process 1 - before"
        T1_BEFORE["Tensor: [0,0,0,0,0]"]
    end
    
    subgraph "Process 2 - before"
        T2_BEFORE["Tensor: [0,0,0,0,0]"]
    end
    
    subgraph "Broadcast from root=0"
        BC["Broadcast operation"]
    end
    
    subgraph "Process 1 - after"
        T1_AFTER["Tensor: [1,2,3,4,5]"]
    end
    
    subgraph "Process 2 - after"
        T2_AFTER["Tensor: [1,2,3,4,5]"]
    end
    
    ROOT --> BC
    T1_BEFORE --> BC
    T2_BEFORE --> BC
    
    BC --> T1_AFTER
    BC --> T2_AFTER
```

### API Usage Examples

**PyTorch:**
```python
import horovod.torch as hvd

# Broadcast from rank 0
tensor = hvd.broadcast(tensor, root_rank=0)

# Broadcast from rank 2
tensor = hvd.broadcast(tensor, root_rank=2)

# In-place broadcast
hvd.broadcast_(tensor, root_rank=0)
```

**TensorFlow:**
```python
import horovod.tensorflow as hvd

# Broadcast from root
tensor = hvd.broadcast(tensor, root_rank=0)
```

### Use Cases

**Model Parameter Initialization:**
```python
# Ensure all workers start with same parameters
for param in model.parameters():
    hvd.broadcast_(param.data, root_rank=0)
```

**Random Seed Synchronization:**
```python
# Broadcast random seed from rank 0
import torch
if hvd.rank() == 0:
    seed = torch.tensor([random.randint(0, 2**31-1)])
else:
    seed = torch.tensor([0])
seed = hvd.broadcast(seed, root_rank=0)
torch.manual_seed(seed.item())
```

**Sources:** [horovod/torch/mpi_ops.py:434-499](), [horovod/tensorflow/mpi_ops.py:318-357](), [test/parallel/test_torch.py:1162-1224]()

---

## Reducescatter Operation

Reducescatter performs a reduction across all processes and then scatters the result, with each process receiving a different partition. This is essentially an allreduce followed by a scatter.

### Visual Representation

```mermaid
graph TB
    subgraph "Process 0"
        T0["Input: [a0,a1,a2,a3]"]
    end
    subgraph "Process 1"
        T1["Input: [b0,b1,b2,b3]"]
    end
    subgraph "Process 2"
        T2["Input: [c0,c1,c2,c3]"]
    end
    subgraph "Process 3"
        T3["Input: [d0,d1,d2,d3]"]
    end
    
    subgraph "Reducescatter"
        RS["1. Reduce: [a0+b0+c0+d0,<br/>a1+b1+c1+d1,<br/>a2+b2+c2+d2,<br/>a3+b3+c3+d3]<br/>2. Scatter partitions"]
    end
    
    subgraph "Process 0 Output"
        R0["[a0+b0+c0+d0]"]
    end
    subgraph "Process 1 Output"
        R1["[a1+b1+c1+d1]"]
    end
    subgraph "Process 2 Output"
        R2["[a2+b2+c2+d2]"]
    end
    subgraph "Process 3 Output"
        R3["[a3+b3+c3+d3]"]
    end
    
    T0 --> RS
    T1 --> RS
    T2 --> RS
    T3 --> RS
    
    RS --> R0
    RS --> R1
    RS --> R2
    RS --> R3
```

### API Usage Examples

**PyTorch:**
```python
import horovod.torch as hvd

# Reducescatter with sum
output = hvd.reducescatter(tensor, op=hvd.Sum)

# Async version
handle = hvd.reducescatter_async(tensor, op=hvd.Average)
result = hvd.synchronize(handle)
```

**TensorFlow:**
```python
import horovod.tensorflow as hvd

# Reducescatter operation
output = hvd.reducescatter(tensor, op=hvd.Sum)
```

### Key Characteristics

- **Input shape**: Must be divisible by number of processes in first dimension
- **Output shape**: `[input.shape[0] / N, ...]` where N is number of processes
- **Efficiency**: More efficient than allreduce + scatter for large tensors
- **Use case**: Optimizer state sharding, where each process needs only part of the reduced result

**Sources:** [horovod/torch/mpi_ops.py:708-792](), [horovod/tensorflow/mpi_ops.py:457-510](), [horovod/common/ops/nccl_operations.cc:628-737]()

---

## Alltoall Operation

Alltoall enables personalized all-to-all communication where each process sends different data to each other process. The input tensor is partitioned and distributed according to specified splits.

### Visual Representation

```mermaid
graph TB
    subgraph "Process 0 Input"
        T0["Tensor partitions:<br/>[P0→P0, P0→P1, P0→P2]"]
    end
    subgraph "Process 1 Input"
        T1["Tensor partitions:<br/>[P1→P0, P1→P1, P1→P2]"]
    end
    subgraph "Process 2 Input"
        T2["Tensor partitions:<br/>[P2→P0, P2→P1, P2→P2]"]
    end
    
    subgraph "Alltoall Exchange"
        A2A["All-to-all<br/>personalized exchange"]
    end
    
    subgraph "Process 0 Output"
        R0["Received:<br/>[P0→P0, P1→P0, P2→P0]"]
    end
    subgraph "Process 1 Output"
        R1["Received:<br/>[P0→P1, P1→P1, P2→P1]"]
    end
    subgraph "Process 2 Output"
        R2["Received:<br/>[P0→P2, P1→P2, P2→P2]"]
    end
    
    T0 --> A2A
    T1 --> A2A
    T2 --> A2A
    
    A2A --> R0
    A2A --> R1
    A2A --> R2
```

### API Usage Examples

**PyTorch:**
```python
import horovod.torch as hvd

# Specify how to split the tensor for each destination
splits = torch.tensor([3, 4, 5])  # Send 3 elements to rank 0, 4 to rank 1, 5 to rank 2

# Perform alltoall
output, received_splits = hvd.alltoall(tensor, splits=splits)

# Equal split (no splits argument)
output = hvd.alltoall(tensor)
```

**TensorFlow:**
```python
import horovod.tensorflow as hvd

# With splits
output, received_splits = hvd.alltoall(tensor, splits=splits)

# Equal split
output = hvd.alltoall(tensor)
```

### Use Cases

**Tensor Parallelism:**
```python
# Redistribute tensor partitions for different parallelization strategy
# Each GPU has different part of the model
splits = calculate_splits_for_next_layer(tensor.shape, hvd.size())
tensor = hvd.alltoall(tensor, splits=splits)
```

**Data Rebalancing:**
```python
# Redistribute data samples across workers
# Useful when load is imbalanced
output, recv_splits = hvd.alltoall(data_batch, splits=send_counts)
```

**Sources:** [horovod/torch/mpi_ops.py:501-574](), [horovod/tensorflow/mpi_ops.py:396-455](), [horovod/common/ops/nccl_operations.cc:454-626]()

---

## Prescaling and Postscaling

Horovod supports multiplicative scaling factors applied before and after collective operations. This is particularly useful for numerical stability and gradient scaling.

### Scaling Flow

```mermaid
graph LR
    INPUT["Input Tensor"]
    PRE["Prescale:<br/>tensor * prescale_factor"]
    COLLECTIVE["Collective Operation<br/>allreduce/reducescatter"]
    POST["Postscale:<br/>result * postscale_factor"]
    OUTPUT["Output Tensor"]
    
    INPUT --> PRE
    PRE --> COLLECTIVE
    COLLECTIVE --> POST
    POST --> OUTPUT
```

### Mathematical Formula

For allreduce with N processes:

**Without scaling:** `output = sum(tensor_i) for i in [0, N)`

**With scaling:** `output = postscale_factor * sum(prescale_factor * tensor_i) for i in [0, N)`

### Usage Examples

**Prescaling before reduction:**
```python
# Scale down before communication to prevent overflow
result = hvd.allreduce(tensor, op=hvd.Sum, 
                       prescale_factor=0.5)
```

**Postscaling after reduction:**
```python
# Scale up after communication
result = hvd.allreduce(tensor, op=hvd.Sum,
                       postscale_factor=2.0)
```

**Combined scaling:**
```python
# Custom averaging with scaling
result = hvd.allreduce(tensor, op=hvd.Sum,
                       prescale_factor=0.1,
                       postscale_factor=0.1)
```

### Implementation Details

**NCCL Backend:**
- Scaling performed on GPU using custom CUDA kernels
- `ScaleBuffer()` function applies scaling in-place or out-of-place
- Supports FP16, FP32, FP64, and integer types

**MPI Backend:**
- Scaling performed on CPU or GPU depending on tensor location
- For integer types, scaling uses FP64 precision to maintain accuracy
- For FP16 on CPU, converts to FP32 for scaling operations

**Sources:** [horovod/common/ops/nccl_operations.cc:195-251](), [horovod/torch/mpi_ops.py:157-191](), [test/parallel/test_torch.py:434-540]()

---

## Grouped Operations

Horovod supports grouped collective operations where multiple tensors are processed together. This reduces coordination overhead and improves efficiency.

### Grouped Allreduce

```python
# PyTorch: Multiple tensors in one operation
tensors = [tensor1, tensor2, tensor3]
outputs = hvd.grouped_allreduce(tensors, op=hvd.Average)
```

### Grouped Allgather

```python
# PyTorch: Gather multiple tensors at once
tensors = [tensor1, tensor2, tensor3]
gathered = hvd.grouped_allgather(tensors)
```

### Benefits

| Benefit | Description |
|---------|-------------|
| **Reduced Latency** | Single coordination round for multiple tensors |
| **Better Throughput** | Backend can optimize communication pattern |
| **Simplified Code** | Process related tensors together |

### Implementation Notes

- All tensors in a group must be on the same device
- Tensors can have different shapes and data types
- Each tensor gets a unique name with suffix `_Nof{total}`
- Callbacks fire only after all tensors in group complete

**Sources:** [horovod/torch/mpi_ops.py:298-366](), [horovod/tensorflow/mpi_ops.py:159-204](), [horovod/torch/mpi_ops_v2.cc:156-232]()

---

## Asynchronous Execution

All collective operations in Horovod are asynchronous by default. Operations return immediately with a handle that can be polled or synchronized.

### Execution Model

```mermaid
graph TB
    subgraph "User Thread"
        CALL["Call hvd.allreduce_async()"]
        HANDLE["Receive operation handle"]
        CONTINUE["Continue computation"]
        SYNC["Call hvd.synchronize(handle)"]
        RESULT["Use result"]
    end
    
    subgraph "Background Thread"
        ENQUEUE["Enqueue in TensorQueue"]
        NEGOTIATE["Coordinate with other ranks"]
        EXECUTE["Execute collective operation"]
        CALLBACK["Invoke completion callback"]
    end
    
    CALL --> HANDLE
    HANDLE --> ENQUEUE
    HANDLE --> CONTINUE
    ENQUEUE --> NEGOTIATE
    NEGOTIATE --> EXECUTE
    EXECUTE --> CALLBACK
    CONTINUE --> SYNC
    CALLBACK --> SYNC
    SYNC --> RESULT
```

### API Functions

**Async with explicit synchronization:**
```python
# PyTorch
handle = hvd.allreduce_async(tensor, op=hvd.Sum)
# ... do other work ...
result = hvd.synchronize(handle)
```

**Polling for completion:**
```python
# PyTorch
handle = hvd.allreduce_async(tensor)
while not hvd.poll(handle):
    # Do other work while waiting
    pass
result = hvd.synchronize(handle)
```

**Synchronous wrapper (auto-handles):**
```python
# PyTorch - internally calls async + synchronize
result = hvd.allreduce(tensor, op=hvd.Sum)
```

### Handle Management

The C++ implementation tracks handles in `HandleManager`:

- Each operation gets a unique integer handle
- Handles map to futures/promises for result delivery
- `poll(handle)` checks if operation completed
- `synchronize(handle)` blocks until completion and returns result

**Sources:** [horovod/torch/mpi_ops.py:157-296](), [horovod/torch/mpi_ops_v2.cc:41](), [test/parallel/test_torch.py:346-390]()

---

## Backend Implementation Architecture

Horovod operations are dispatched to different backends based on hardware and configuration.

### Backend Selection Flow

```mermaid
graph TB
    ENQUEUE["EnqueueTensorAllreduce()<br/>horovod/common/ops/collective_operations.cc"]
    
    QUEUE["TensorQueue<br/>Buffer operation"]
    
    BG["Background Thread<br/>RunLoopOnce()<br/>operations.cc:751"]
    
    OP_MGR["OperationManager<br/>ExecuteOperation()<br/>operation_manager.cc"]
    
    subgraph "Backend Dispatch"
        CHECK_NCCL["GPU tensor?<br/>NCCL enabled?"]
        CHECK_CCL["CPU tensor?<br/>CCL configured?"]
        CHECK_GLOO["Gloo enabled?"]
        CHECK_MPI["MPI enabled?"]
    end
    
    subgraph "Backend Operations"
        NCCL["NCCLAllreduce<br/>nccl_operations.cc:185"]
        CCL["CCLAllreduce<br/>ccl_operations.cc"]
        GLOO["GlooAllreduce<br/>gloo_operations.cc"]
        MPI["MPIAllreduce<br/>mpi_operations.cc"]
    end
    
    ENQUEUE --> QUEUE
    QUEUE --> BG
    BG --> OP_MGR
    OP_MGR --> CHECK_NCCL
    
    CHECK_NCCL -->|Yes| NCCL
    CHECK_NCCL -->|No| CHECK_CCL
    CHECK_CCL -->|Yes| CCL
    CHECK_CCL -->|No| CHECK_GLOO
    CHECK_GLOO -->|Yes| GLOO
    CHECK_GLOO -->|No| CHECK_MPI
    CHECK_MPI -->|Yes| MPI
```

### Backend Characteristics

| Backend | Hardware | Protocol | Advantages |
|---------|----------|----------|------------|
| **NCCL** | NVIDIA GPUs | NCCL 2.x | Optimal GPU performance, multi-GPU/multi-node |
| **MPI** | CPU/GPU | MPI standard | Universal support, mature implementations |
| **Gloo** | CPU/GPU | Custom | No MPI dependency, pure C++ |
| **CCL** | Intel CPUs | OneCCL | Optimized for Intel hardware |

### Creating the OperationManager

The `CreateOperationManager()` function in [horovod/common/operations.cc:146-273]() builds a list of operation implementations in priority order:

1. **GPU operations** (if available):
   - NCCL operations for NVIDIA GPUs
   - MPI-GPU operations for CUDA-aware MPI
   - DDL operations for IBM systems

2. **CPU operations**:
   - CCL operations for Intel CPUs
   - Gloo operations as fallback
   - MPI operations as standard

3. **Specialty operations**:
   - Adasum operations (GPU and CPU variants)
   - Hierarchical allreduce for multi-node clusters

The `OperationManager` tries each implementation in order until finding one where `Enabled()` returns true for the current operation.

**Sources:** [horovod/common/operations.cc:146-273](), [horovod/common/ops/operation_manager.cc](), [horovod/common/ops/nccl_operations.cc:185-287]()

---

## Tensor Fusion

To reduce communication overhead, Horovod can fuse multiple small tensors into a single large buffer before performing collective operations.

### Fusion Process

```mermaid
graph TB
    subgraph "Multiple Tensors"
        T1["Tensor 1<br/>small"]
        T2["Tensor 2<br/>small"]
        T3["Tensor 3<br/>small"]
        T4["Tensor 4<br/>small"]
    end
    
    subgraph "Fusion Buffer"
        FB["FusionBuffer<br/>Contiguous memory"]
        COPY_IN["Copy tensors in<br/>MEMCPY_IN_FUSION_BUFFER"]
    end
    
    subgraph "Collective Operation"
        COLLECTIVE["Single allreduce<br/>on fused buffer"]
    end
    
    subgraph "Output"
        COPY_OUT["Copy tensors out<br/>MEMCPY_OUT_FUSION_BUFFER"]
        O1["Output 1"]
        O2["Output 2"]
        O3["Output 3"]
        O4["Output 4"]
    end
    
    T1 --> COPY_IN
    T2 --> COPY_IN
    T3 --> COPY_IN
    T4 --> COPY_IN
    
    COPY_IN --> FB
    FB --> COLLECTIVE
    COLLECTIVE --> COPY_OUT
    
    COPY_OUT --> O1
    COPY_OUT --> O2
    COPY_OUT --> O3
    COPY_OUT --> O4
```

### Fusion Configuration

**Environment Variables:**
```bash
# Set fusion threshold (bytes)
export HOROVOD_FUSION_THRESHOLD=67108864  # 64MB

# Disable fusion completely
export HOROVOD_FUSION_THRESHOLD=0
```

**Benefits:**
- Reduces number of collective operations
- Amortizes latency cost across multiple tensors
- Better bandwidth utilization

**Trade-offs:**
- Additional memory copies
- Increased memory usage for fusion buffer
- May delay small tensor operations

**Sources:** [horovod/common/operations.cc:288-314](), [horovod/common/fusion_buffer_manager.h]()

---

## Error Handling

Collective operations can fail for various reasons. Horovod provides mechanisms to detect and handle errors.

### Status Codes

| Status Type | Description |
|-------------|-------------|
| `OK` | Operation completed successfully |
| `UNKNOWN_ERROR` | Unexpected error occurred |
| `PRECONDITION_ERROR` | Invalid precondition (e.g., not initialized) |
| `ABORTED` | Operation was aborted |
| `INVALID_ARGUMENT` | Invalid operation parameters |
| `IN_PROGRESS` | Operation is still executing (async) |

### Common Errors

**Not Initialized:**
```python
# ERROR: Must call hvd.init() first
result = hvd.allreduce(tensor)  # Raises PRECONDITION_ERROR
```

**Shape Mismatch:**
```python
# ERROR: All processes must have same tensor shape
# Process 0: tensor.shape = [10, 20]
# Process 1: tensor.shape = [10, 30]  # Wrong!
result = hvd.allreduce(tensor)
```

**Type Mismatch:**
```python
# ERROR: All processes must have same data type
# Process 0: tensor.dtype = torch.float32
# Process 1: tensor.dtype = torch.float64  # Wrong!
result = hvd.allreduce(tensor)
```

### Error Checking

```python
# Check initialization
if not hvd.is_initialized():
    hvd.init()

# Handle errors in callbacks
def callback(status):
    if not status.ok():
        print(f"Operation failed: {status.reason()}")
```

**Sources:** [horovod/common/common.h:207-237](), [horovod/common/operations.cc:925-930]()

---

## Summary

Collective operations are the foundation of distributed training in Horovod:

- **Allreduce** combines gradients across all workers for synchronized training
- **Allgather** collects data from all processes for metrics and monitoring
- **Broadcast** distributes parameters and configuration
- **Reducescatter** enables efficient distributed optimizer state
- **Alltoall** supports advanced model and tensor parallelism

All operations support:
- Multiple reduction types (sum, average, min, max, product, Adasum)
- Prescaling and postscaling for numerical stability
- Asynchronous execution for computation overlap
- Multiple backends (NCCL, MPI, Gloo, CCL) selected automatically
- Tensor fusion for improved efficiency
- Process sets for subset communication (see [Process Sets](#5.2))

**Sources:** [horovod/common/operations.cc:84-108](), [horovod/common/operations.h:185-238]()

---

# Page: Process Sets

# Process Sets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [horovod/common/basics.py](horovod/common/basics.py)
- [horovod/common/common.h](horovod/common/common.h)
- [horovod/common/operations.cc](horovod/common/operations.cc)
- [horovod/common/operations.h](horovod/common/operations.h)
- [horovod/tensorflow/mpi_ops.cc](horovod/tensorflow/mpi_ops.cc)
- [horovod/tensorflow/mpi_ops.py](horovod/tensorflow/mpi_ops.py)
- [horovod/torch/__init__.py](horovod/torch/__init__.py)
- [horovod/torch/mpi_ops.py](horovod/torch/mpi_ops.py)
- [horovod/torch/mpi_ops_v2.cc](horovod/torch/mpi_ops_v2.cc)
- [test/parallel/test_torch.py](test/parallel/test_torch.py)

</details>



Process Sets in Horovod enable running collective communication operations (such as allreduce, allgather, broadcast) on subsets of processes rather than always involving all processes. This feature allows for more flexible distributed training scenarios, including model parallelism, concurrent execution of different collective operations on separate process groups, and multi-tenant training.

## Overview

By default, Horovod initializes with a single global process set that includes all processes. With the Process Sets feature, users can create additional process sets containing subsets of ranks and run collective operations specifically on those subsets. This enables more complex communication patterns and can improve efficiency by enabling operations to run concurrently on different groups of processes.

Process Sets provide several benefits:

- **Concurrent operations**: Different process sets can perform collective operations simultaneously
- **Model parallelism support**: Different parts of a model can be trained on different subsets of processes
- **Flexible communication patterns**: Enables customized grouping of processes for different synchronization needs
- **Multi-tenant scenarios**: Allows different training jobs to use separate process groups

```mermaid
graph TD
    subgraph "Horovod Process Environment"
        A["Process 0"] 
        B["Process 1"]
        C["Process 2"]
        D["Process 3"]
        E["Process 4"]
        F["Process 5"]
        
        subgraph "Process Set 0 (Global)"
            A --> B --> C --> D --> E --> F
        end
        
        subgraph "Process Set 1"
            A -.-> B -.-> C
        end
        
        subgraph "Process Set 2"
            D -.-> E -.-> F
        end
    end
```

Sources: [horovod/common/operations.cc:359-385](), [horovod/common/operations.h:127-143]()

## Process Sets Architecture

Process Sets are implemented as a core component of Horovod's distributed architecture. Each process set is managed by the ProcessSetTable which keeps track of all available process sets.

```mermaid
classDiagram
    class ProcessSetTable {
        -std::unordered_map~int, ProcessSet~ process_sets
        +Get(id)
        +RegisterProcessSet(ranks)
        +Initialize()
        +FindId(ranks)
        +Ids()
    }
    
    class ProcessSet {
        -std::vector~int~ ranks
        -TensorQueue tensor_queue
        -ResponseCache response_cache
        -std::shared_ptr~Controller~ controller
        -bool initialization_done
        -bool joined
        +IsCurrentProcessIncluded()
    }
    
    class Controller {
        +ComputeResponseList()
        +GetStallInspector()
        +GetRank()
        +GetSize()
    }
    
    ProcessSetTable "1" --* "many" ProcessSet
    ProcessSet "1" --* "1" Controller
```

Sources: [horovod/common/operations.cc:359-385](), [horovod/common/operations.cc:336-344](), [horovod/common/operations.cc:346-354]()

When a collective operation is requested for a specific process set:

1. Horovod checks if the current process is included in the specified process set
2. If included, the process participates in the operation; otherwise, it skips the operation
3. Ranks within each process set are remapped to start from 0
4. The process set's controller handles the communication for that operation

A key aspect of the architecture is that each process set has its own:
- Controller for handling communication
- Tensor queue for operation scheduling
- Response cache for optimization

## Creating and Managing Process Sets

Process Sets can be created and managed through Horovod's C interface and its corresponding Python bindings.

### C Interface for Process Sets

```mermaid
graph LR
    subgraph "C Interface Functions"
        A["horovod_add_process_set"]
        B["horovod_remove_process_set"]
        C["horovod_process_set_rank"]
        D["horovod_process_set_size"]
        E["horovod_process_set_included"]
        F["horovod_number_of_process_sets"]
        G["horovod_process_set_ids"]
        H["horovod_process_set_ranks"]
    end
    
    A --> I["ProcessSetTable"]
    B --> I
    C --> I
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
```

Sources: [horovod/common/operations.h:127-172]()

### Python Interface for Process Sets

In Python, process sets are managed through framework-specific functions:

```python
# Creating a process set
process_set_id = hvd.add_process_set([0, 1, 2])  # Create a process set with ranks 0, 1, and 2

# Getting information about a process set
rank_in_set = hvd.process_set_rank(process_set_id)
size_of_set = hvd.process_set_size(process_set_id)
is_included = hvd.process_set_included(process_set_id)

# Removing a process set
hvd.remove_process_set(process_set_id)
```

## Using Process Sets with Collective Operations

All Horovod collective operations support an optional `process_set_id` parameter, which allows the operation to be performed only on the processes that are part of that set.

### Basic Example

```python
import horovod.tensorflow as hvd
hvd.init()

# Create a process set with the first half of the processes
half_size = hvd.size() // 2
first_half_ranks = list(range(half_size))
ps_id = hvd.add_process_set(first_half_ranks)

# Only the processes in the set will participate in this allreduce
if hvd.process_set_included(ps_id):
    tensor = tf.ones([10])
    # Perform allreduce only among the first half of processes
    averaged = hvd.allreduce(tensor, average=True, process_set_id=ps_id)
```

### Framework Support

Process Sets are supported in all Horovod frameworks (TensorFlow, PyTorch, and MXNet) and can be used with all collective operations:

```mermaid
graph TD
    subgraph "Collective Operations"
        A["AllReduce"]
        B["AllGather"]
        C["Broadcast"]
        D["AllToAll"]
        E["ReduceScatter"]
    end
    
    subgraph "Frameworks"
        TF["TensorFlow"]
        PT["PyTorch"]
        MX["MXNet"]
    end
    
    PS["Process Sets"] --> A
    PS --> B
    PS --> C
    PS --> D
    PS --> E
    
    PS --> TF
    PS --> PT
    PS --> MX
```

Sources: [horovod/tensorflow/mpi_ops.cc:469-469](), [horovod/tensorflow/mpi_ops.cc:569-569](), [horovod/torch/mpi_ops_v2.cc:194-194](), [horovod/torch/mpi_ops_v2.cc:228-228]()

## Implementation Details

### Process Set Table

The Process Set Table is the central registry that manages all process sets in Horovod. It is stored as part of the HorovodGlobalState and provides methods to register, initialize, and remove process sets.

Key functions in the Process Set Table:

- `RegisterProcessSet`: Adds a new process set with given ranks
- `Get`: Retrieves a process set by ID
- `FindId`: Finds the ID of a process set containing specific ranks
- `Ids`: Returns all process set IDs
- `Initialize`: Initializes process sets with the appropriate controller

Sources: [horovod/common/operations.cc:359-385]()

### Process Set Operations

When a collective operation is called with a process set ID:

1. The operation is enqueued only if the current process is part of the specified process set
2. The tensor entry is marked with the process set ID
3. The operation is performed using the controller associated with that process set
4. Only processes in the set participate in the operation

```mermaid
sequenceDiagram
    participant App as Application
    participant Horovod as Horovod Framework
    participant PSTable as ProcessSetTable
    participant PS as ProcessSet
    participant Controller
    
    App->>Horovod: allreduce(tensor, process_set_id=1)
    Horovod->>PSTable: Get(process_set_id)
    PSTable->>Horovod: ProcessSet
    Horovod->>PS: IsCurrentProcessIncluded()
    
    alt Process is included
        PS->>Horovod: true
        Horovod->>PS: EnqueueTensorAllreduce()
        PS->>Controller: ComputeResponseList()
        Controller->>PS: Execute Operation
        PS->>Horovod: Result
        Horovod->>App: Return result
    else Process is not included
        PS->>Horovod: false
        Horovod->>App: Skip operation
    end
```

Sources: [horovod/tensorflow/mpi_ops.cc:462-525](), [horovod/torch/mpi_ops_v2.cc:79-114](), [horovod/common/operations.cc:277-334]()

### Dynamic Process Sets

Dynamic Process Sets allow adding and removing process sets at runtime, which is enabled by setting the `HOROVOD_DYNAMIC_PROCESS_SETS` environment variable.

The background thread loop in Horovod checks for newly registered or marked-for-removal process sets in each cycle when dynamic process sets are enabled:

```mermaid
graph TD
    A["BackgroundThreadLoop"] --> B["RunLoopOnce"]
    B --> C{dynamic_process_sets?}
    C -->|Yes| D["InitializeRegisteredAndRemoveMarkedIfReady"]
    C -->|No| E["Continue with operations"]
    D --> E
```

Sources: [horovod/common/operations.cc:649-673](), [horovod/common/operations.cc:770-785]()

## Advanced Usage

### Concurrent Operations

One of the main benefits of Process Sets is the ability to run different collective operations concurrently on different groups of processes:

```python
import horovod.tensorflow as hvd
hvd.init()

# Create two process sets
first_half = list(range(hvd.size() // 2))
second_half = list(range(hvd.size() // 2, hvd.size()))
ps_id1 = hvd.add_process_set(first_half)
ps_id2 = hvd.add_process_set(second_half)

# Processes in first half do one allreduce
if hvd.process_set_included(ps_id1):
    tensor1 = tf.ones([10]) * hvd.rank()
    result1 = hvd.allreduce(tensor1, process_set_id=ps_id1)
    
# Processes in second half do another allreduce
if hvd.process_set_included(ps_id2):
    tensor2 = tf.ones([10]) * hvd.rank()
    result2 = hvd.allreduce(tensor2, process_set_id=ps_id2)
```

### Model Parallelism

Process Sets enable more efficient model parallel training by allowing different parts of a model to be trained on different subsets of processes:

```mermaid
graph TD
    subgraph "Model Parallel Training with Process Sets"
        subgraph "Process Set 1"
            A["Rank 0"] --> |"Feature Extractor"|B["Rank 1"]
            B --> |"Feature Extractor"|C["Rank 2"]
        end
        
        subgraph "Process Set 2"
            D["Rank 3"] --> |"Classifier"|E["Rank 4"]
            E --> |"Classifier"|F["Rank 5"]
        end
        
        C -.-> |"Intermediate Results"| D
    end
```

Sources: [horovod/common/operations.cc:263-265]()

## Compatibility and Requirements

To use dynamic Process Sets (adding/removing sets at runtime), you need to set the environment variable:

```
export HOROVOD_DYNAMIC_PROCESS_SETS=1
```

Process Sets were introduced in Horovod v0.23.0 and are supported in all frameworks: TensorFlow, PyTorch, and MXNet.

Sources: [CHANGELOG.md:264-264](), [test/parallel/test_torch.py:57-57]()

## Best Practices

1. **Default Process Set**: Use the default process set (ID 0) for operations that need to involve all processes.

2. **Process Set Size**: Create process sets with sufficient processes for your operation to avoid performance bottlenecks.

3. **Process Set Lifecycle**: If using dynamic process sets, remember to remove process sets when they're no longer needed to free up resources.

4. **Process Inclusion Check**: Always check if the current process is included in a process set before performing operations on it:

   ```python
   if hvd.process_set_included(ps_id):
       # Perform operation on this process set
   ```

5. **Rank Remapping**: Be aware that ranks within a process set are remapped to start from 0, so `hvd.rank()` and `hvd.process_set_rank(ps_id)` may return different values.

Sources: [horovod/common/operations.cc:762-785](), [horovod/common/operations.h:127-160]()

---

# Page: Gradient Aggregation

# Gradient Aggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [horovod/_keras/__init__.py](horovod/_keras/__init__.py)
- [horovod/common/basics.py](horovod/common/basics.py)
- [horovod/common/util.py](horovod/common/util.py)
- [horovod/keras/__init__.py](horovod/keras/__init__.py)
- [horovod/tensorflow/__init__.py](horovod/tensorflow/__init__.py)
- [horovod/tensorflow/gradient_aggregation.py](horovod/tensorflow/gradient_aggregation.py)
- [horovod/tensorflow/gradient_aggregation_eager.py](horovod/tensorflow/gradient_aggregation_eager.py)
- [horovod/tensorflow/keras/__init__.py](horovod/tensorflow/keras/__init__.py)
- [horovod/tensorflow/mpi_ops.py](horovod/tensorflow/mpi_ops.py)
- [horovod/torch/__init__.py](horovod/torch/__init__.py)
- [horovod/torch/mpi_ops.py](horovod/torch/mpi_ops.py)
- [test/parallel/test_tensorflow.py](test/parallel/test_tensorflow.py)
- [test/parallel/test_tensorflow2_keras.py](test/parallel/test_tensorflow2_keras.py)
- [test/parallel/test_tensorflow_keras.py](test/parallel/test_tensorflow_keras.py)

</details>



Gradient aggregation is a technique in Horovod that optimizes distributed training performance by reducing communication overhead. This feature allows gradients to be accumulated locally over multiple mini-batches before performing the allreduce operation across workers, thereby reducing the frequency of cross-node communication. For information about the underlying communication operations, see [Communication Operations](#5.1). For information about process sets that can be used with gradient aggregation, see [Process Sets](#5.2).

## Overview

In distributed deep learning training with data parallelism, workers compute gradients on their local data batch and then need to synchronize these gradients with other workers, typically using an allreduce operation. This communication can become a bottleneck, especially with a large number of workers or slow network connections.

Gradient aggregation addresses this bottleneck by:

1. Accumulating gradients locally across multiple backward passes
2. Performing communication (allreduce) only after a specified number of backward passes
3. Applying the accumulated gradients to update model parameters

```mermaid
flowchart TD
    subgraph "Standard Distributed Training"
        A["Forward Pass"] --> B["Backward Pass"] 
        B --> C["AllReduce Gradients"]
        C --> D["Apply Gradients"]
        D --> A
    end
    
    subgraph "With Gradient Aggregation"
        E["Forward Pass"] --> F["Backward Pass"]
        F --> G["Local Gradient Accumulation"]
        G --> H{{"Counter == \nbackward_passes_per_step?"}}
        H -->|"No"| E
        H -->|"Yes"| I["AllReduce Accumulated Gradients"]
        I --> J["Apply Gradients"]
        J --> K["Reset Counter & Accumulator"]
        K --> E
    end
```

Sources: 
- [horovod/tensorflow/gradient_aggregation.py:156-170](horovod/tensorflow/gradient_aggregation.py)
- [horovod/tensorflow/gradient_aggregation_eager.py:63-96](horovod/tensorflow/gradient_aggregation_eager.py)

## Key Parameters

Gradient aggregation in Horovod is controlled by several parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `backward_passes_per_step` | Number of backward passes to perform before allreduce | 1 (disabled) |
| `average_aggregated_gradients` | Whether to average the aggregated gradients (divide by `backward_passes_per_step`) | False |
| `sparse_as_dense` | Treat sparse gradients as dense (needed for certain operations) | False |
| `scale_local_gradients` | Whether to scale local gradients that aren't synchronized | True |

When `backward_passes_per_step` is set to 1 (default), gradient aggregation is effectively disabled, and behavior is equivalent to standard distributed training with synchronization after every batch.

Sources:
- [horovod/tensorflow/keras/__init__.py:49-106](horovod/tensorflow/keras/__init__.py) 
- [horovod/_keras/__init__.py:30-59](horovod/_keras/__init__.py)

## Implementation Architecture

Horovod implements gradient aggregation through helper classes that integrate with framework-specific distributed optimizers:

```mermaid
classDiagram
    class DistributedOptimizer {
        +_agg_helper
        +compute_gradients()
        +apply_gradients()
        +_allreduce()
        +register_local_var()
    }
    
    class LocalGradientAggregationHelper {
        +backward_passes_per_step
        +average_aggregated_gradients
        +counter
        +locally_aggregated_grads
        +_local_vars
        +compute_gradients()
        +apply_gradients()
        +register_local_var()
    }
    
    class LocalGradientAggregationHelperEager {
        +backward_passes_per_step
        +average_aggregated_gradients
        +counter
        +locally_aggregated_grads
        +_local_vars
        +compute_gradients()
        +apply_gradients()
        +register_local_var()
    }
    
    DistributedOptimizer --> LocalGradientAggregationHelper : uses (graph mode)
    DistributedOptimizer --> LocalGradientAggregationHelperEager : uses (eager mode)
```

Sources:
- [horovod/tensorflow/gradient_aggregation.py:23-244](horovod/tensorflow/gradient_aggregation.py)
- [horovod/tensorflow/gradient_aggregation_eager.py:12-219](horovod/tensorflow/gradient_aggregation_eager.py)
- [horovod/_keras/__init__.py:59-81](horovod/_keras/__init__.py)

### Graph Mode vs Eager Mode

Horovod provides two distinct implementations of gradient aggregation:

1. **Graph Mode (TensorFlow 1.x style)**: Uses `LocalGradientAggregationHelper` with TensorFlow variables and operations in a static computation graph.

2. **Eager Mode (TensorFlow 2.x style)**: Uses `LocalGradientAggregationHelperEager` with dynamic computation and imperative execution.

The core logic is similar in both implementations, but the handling of variables and operations differs to accommodate the execution model.

Sources:
- [horovod/tensorflow/gradient_aggregation.py:23-24](horovod/tensorflow/gradient_aggregation.py)
- [horovod/tensorflow/gradient_aggregation_eager.py:12-13](horovod/tensorflow/gradient_aggregation_eager.py)

## Gradient Aggregation Workflow

The following diagram illustrates the workflow of gradient aggregation:

```mermaid
sequenceDiagram
    participant Model
    participant Optimizer as DistributedOptimizer
    participant Helper as GradientAggregationHelper
    participant AllReduce
    
    Model->>Optimizer: Compute gradients
    Optimizer->>Helper: compute_gradients(grads)
    
    alt First iteration
        Helper->>Helper: Initialize aggregation variables
        Helper->>Helper: Clear gradient accumulators
    end
    
    Helper->>Helper: Add gradients to accumulators
    Helper->>Helper: Increment counter
    
    alt counter == backward_passes_per_step
        Helper->>AllReduce: Allreduce accumulated gradients
        AllReduce->>Helper: Return reduced gradients
        
        alt average_aggregated_gradients
            Helper->>Helper: Divide gradients by backward_passes_per_step
        end
        
        Helper->>Helper: Reset counter
        Helper->>Optimizer: Return reduced gradients
        Optimizer->>Model: Apply gradients
    else counter < backward_passes_per_step
        Helper->>Optimizer: Return accumulated gradients
        Optimizer->>Optimizer: Skip applying gradients
    end
```

Sources:
- [horovod/tensorflow/gradient_aggregation.py:244-296](horovod/tensorflow/gradient_aggregation.py)
- [horovod/tensorflow/gradient_aggregation_eager.py:185-219](horovod/tensorflow/gradient_aggregation_eager.py)

## Local Variables Support

Horovod gradient aggregation provides support for local variables in model-parallel scenarios. Local variables are those that only need to be updated locally and don't require synchronization across workers.

Users can register local variables using the `register_local_var` method:

```python
optimizer = hvd.DistributedOptimizer(keras.optimizers.Adam())
optimizer.register_local_var(my_local_variable)
```

When local variables are registered, Horovod will:
1. Skip the allreduce operation for these variables
2. Scale the local gradients by dividing by the number of workers (when `scale_local_gradients=True`)

This is particularly useful in model-parallel training scenarios where certain parts of the model exist only on specific workers.

Sources:
- [horovod/tensorflow/gradient_aggregation.py:80-87](horovod/tensorflow/gradient_aggregation.py)
- [horovod/tensorflow/gradient_aggregation.py:121-213](horovod/tensorflow/gradient_aggregation.py)
- [horovod/tensorflow/gradient_aggregation_eager.py:54-61](horovod/tensorflow/gradient_aggregation_eager.py)
- [horovod/tensorflow/gradient_aggregation_eager.py:121-162](horovod/tensorflow/gradient_aggregation_eager.py)

### Handling of Local Variables

The implementation distinguishes between global variables that need synchronization and local variables that don't:

```mermaid
flowchart TD
    A["Gradients"] --> B{"Is variable local?"}
    B -->|"Yes"| C["Skip allreduce"]
    C --> D["Scale by 1/size"]
    D --> F["Return local gradient"]
    B -->|"No"| G["Perform allreduce"]
    G --> H["Return global gradient"]
    H --> I["Apply to model"]
    F --> I
```

Sources:
- [horovod/_keras/__init__.py:164-217](horovod/_keras/__init__.py)
- [horovod/tensorflow/gradient_aggregation.py:173-213](horovod/tensorflow/gradient_aggregation.py)
- [horovod/tensorflow/gradient_aggregation_eager.py:122-162](horovod/tensorflow/gradient_aggregation_eager.py)

## Usage Examples

### TensorFlow/Keras

```python
import tensorflow as tf
import horovod.tensorflow.keras as hvd

# Initialize Horovod
hvd.init()

# Create your model
model = tf.keras.Sequential([...])

# Create optimizer with gradient aggregation
optimizer = tf.keras.optimizers.Adam(lr=0.001 * hvd.size())
optimizer = hvd.DistributedOptimizer(
    optimizer,
    backward_passes_per_step=4,  # Aggregate over 4 batches
    average_aggregated_gradients=True  # Average the aggregated gradients
)

# Compile the model
model.compile(optimizer=optimizer, loss='mse')

# Train the model
model.fit(...)
```

Sources:
- [test/parallel/test_tensorflow2_keras.py:176-196](test/parallel/test_tensorflow2_keras.py)
- [test/parallel/test_tensorflow_keras.py:63-103](test/parallel/test_tensorflow_keras.py)

### PyTorch

```python
import torch
import horovod.torch as hvd

# Initialize Horovod
hvd.init()

# Create your model
model = torch.nn.Sequential(...)

# Create optimizer with gradient aggregation
optimizer = torch.optim.SGD(
    model.parameters(),
    lr=0.001 * hvd.size()
)
optimizer = hvd.DistributedOptimizer(
    optimizer,
    backward_passes_per_step=4,
    average_aggregated_gradients=True
)

# Training loop
for data, target in train_loader:
    optimizer.zero_grad()
    output = model(data)
    loss = loss_function(output, target)
    loss.backward()
    optimizer.step()
```

Sources:
- [horovod/torch/__init__.py:54-56](horovod/torch/__init__.py)

## Performance Considerations

Gradient aggregation offers several performance benefits:

1. **Reduced Communication Frequency**: By accumulating gradients locally and communicating less frequently, network overhead is reduced.

2. **Improved GPU Utilization**: With fewer synchronization points, GPUs can spend more time on computation rather than waiting for communication.

3. **Bandwidth Efficiency**: Larger, less frequent transfers can make better use of available network bandwidth compared to many small transfers.

However, there are trade-offs to consider:

1. **Memory Usage**: Accumulating gradients requires additional memory to store the accumulated values.

2. **Convergence Behavior**: Less frequent synchronization may affect convergence properties, similar to using a larger effective batch size.

3. **Staleness**: Updates are applied less frequently, which can lead to workers training on slightly stale parameters.

## Related Features

Gradient aggregation works in conjunction with other Horovod features:

1. **Allreduce Operations**: The core communication primitive used for gradient synchronization. See [Communication Operations](#5.1).

2. **Process Sets**: Gradient aggregation can be applied to specific process subgroups. See [Process Sets](#5.2).

3. **Partial Distributed Optimizer**: For model-parallel scenarios where some parameters are only present on specific workers.

Sources:
- [horovod/keras/__init__.py:116-192](horovod/keras/__init__.py)
- [horovod/tensorflow/__init__.py:551-596](horovod/tensorflow/__init__.py)

## Implementation Details

### Optimizer Iteration Tracking

Gradient aggregation correctly handles optimizer iteration tracking, ensuring that optimizer-specific operations (like learning rate scheduling) work properly:

```mermaid
flowchart TD
    A["optimizer.step() called"] --> B{"Is aggregation step?"}
    B -->|"Yes"| C["Apply gradients"]
    B -->|"No"| D["Increment optimizer iterations"]
    C --> E["Increment optimizer iterations"]
```

When not applying gradients (counter < backward_passes_per_step), the optimizer's iteration counter is still incremented to ensure proper behavior of learning rate schedules and other iteration-dependent features.

Sources:
- [horovod/tensorflow/gradient_aggregation_eager.py:185-219](horovod/tensorflow/gradient_aggregation_eager.py)
- [test/parallel/test_tensorflow2_keras.py:397-411](test/parallel/test_tensorflow2_keras.py)

---

# Page: Spark Integration

# Spark Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/gpus.rst](docs/gpus.rst)
- [docs/index.rst](docs/index.rst)
- [docs/install.rst](docs/install.rst)
- [docs/spark.rst](docs/spark.rst)
- [docs/summary.rst](docs/summary.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [horovod/spark/common/params.py](horovod/spark/common/params.py)
- [horovod/spark/common/store.py](horovod/spark/common/store.py)
- [horovod/spark/common/util.py](horovod/spark/common/util.py)
- [horovod/spark/keras/datamodule.py](horovod/spark/keras/datamodule.py)
- [horovod/spark/keras/estimator.py](horovod/spark/keras/estimator.py)
- [horovod/spark/keras/remote.py](horovod/spark/keras/remote.py)
- [horovod/spark/keras/util.py](horovod/spark/keras/util.py)
- [horovod/spark/torch/datamodule.py](horovod/spark/torch/datamodule.py)
- [horovod/spark/torch/estimator.py](horovod/spark/torch/estimator.py)
- [horovod/spark/torch/remote.py](horovod/spark/torch/remote.py)
- [test/integration/test_spark.py](test/integration/test_spark.py)
- [test/integration/test_spark_keras.py](test/integration/test_spark_keras.py)
- [test/integration/test_spark_torch.py](test/integration/test_spark_torch.py)
- [test/parallel/test_keras.py](test/parallel/test_keras.py)
- [test/parallel/test_timeline.py](test/parallel/test_timeline.py)
- [test/utils/spark_common.py](test/utils/spark_common.py)

</details>



This page documents Horovod's integration with Apache Spark, which enables distributed deep learning training across a Spark cluster. Horovod's Spark integration allows you to leverage Spark's data processing capabilities alongside Horovod's efficient distributed training, making it easier to scale training to large datasets across multiple nodes.

## Overview

Horovod's Spark integration provides a high-level API for training deep learning models with PyTorch, Keras (TensorFlow), and PyTorch Lightning. The integration handles data preparation, distributed training coordination, and model synchronization.

The key components of the Spark integration include:

1. **Estimators**: High-level APIs for model training (TorchEstimator, KerasEstimator)
2. **Model wrappers**: Trained models that can be used for inference (TorchModel, KerasModel)
3. **Remote trainers**: Functions that execute on Spark workers to perform distributed training
4. **Storage systems**: Abstractions for storing intermediate data, checkpoints, and logs
5. **Data modules**: Components for loading and preprocessing data during training

## Architecture

The following diagram illustrates the high-level architecture of Horovod's Spark integration:

```mermaid
graph TD
    subgraph "Client"
        SparkDF["Spark DataFrame"]
        Estimator["Estimator\n(TorchEstimator/KerasEstimator)"]
        ModelWrapper["Model Wrapper\n(TorchModel/KerasModel)"]
    end
    
    subgraph "Spark Cluster"
        SparkBackend["Spark Backend"]
        
        subgraph "Worker 1 (Rank 0)"
            RT1["RemoteTrainer"]
            HVD1["Horovod (hvd.init)"]
            DL1["Deep Learning Framework\n(PyTorch/Keras/Lightning)"]
            DM1["DataModule"]
        end
        
        subgraph "Worker 2 (Rank 1)"
            RT2["RemoteTrainer"]
            HVD2["Horovod (hvd.init)"]
            DL2["Deep Learning Framework\n(PyTorch/Keras/Lightning)"]
            DM2["DataModule"]
        end
        
        Store["Store\n(LocalStore/HDFSStore)"]
    end
    
    SparkDF --> Estimator
    Estimator --> SparkBackend
    SparkBackend --> RT1
    SparkBackend --> RT2
    RT1 --> HVD1
    RT2 --> HVD2
    RT1 --> DL1
    RT2 --> DL2
    HVD1 <--> HVD2
    Store --> DM1
    Store --> DM2
    RT1 --> Store
    RT1 --> ModelWrapper
```

Sources: [horovod/spark/torch/estimator.py](horovod/spark/torch/estimator.py), [horovod/spark/keras/estimator.py](horovod/spark/keras/estimator.py), [horovod/spark/common/store.py](horovod/spark/common/store.py)

## Training Workflow

When using Horovod's Spark integration, the training workflow follows these steps:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Estimator as Estimator
    participant Store as Store System
    participant Backend as Spark Backend
    participant Worker1 as Worker 1 (Rank 0)
    participant Worker2 as Worker 2 (Rank 1)
    
    User->>Estimator: Create estimator(model, optimizer, loss)
    User->>Estimator: fit(dataframe)
    activate Estimator
    
    Estimator->>Store: Prepare and store training data
    Estimator->>Backend: Start distributed training
    Backend->>Worker1: Run RemoteTrainer
    Backend->>Worker2: Run RemoteTrainer
    
    activate Worker1
    activate Worker2
    
    Worker1->>Worker1: Initialize Horovod (hvd.init)
    Worker2->>Worker2: Initialize Horovod (hvd.init)
    
    Worker1->>Worker1: Setup model for distributed training
    Worker2->>Worker2: Setup model for distributed training
    
    Worker1->>Worker2: Broadcast initial model parameters
    
    loop For each epoch
        Worker1->>Store: Load training data batch
        Worker2->>Store: Load training data batch
        
        Worker1->>Worker1: Forward pass & calculate loss
        Worker2->>Worker2: Forward pass & calculate loss
        
        Worker1->>Worker1: Backward pass (compute gradients)
        Worker2->>Worker2: Backward pass (compute gradients)
        
        Worker1->>Worker2: AllReduce gradients
        Worker1->>Worker1: Update model parameters
        Worker2->>Worker2: Update model parameters
        
        Worker1->>Store: Save checkpoint
    end
    
    Worker1->>Backend: Return trained model
    deactivate Worker1
    deactivate Worker2
    
    Backend->>Estimator: Return results
    Estimator->>User: Return model wrapper
    deactivate Estimator
```

Sources: [horovod/spark/torch/remote.py:38-418](horovod/spark/torch/remote.py:38-418), [horovod/spark/keras/remote.py:35-290](horovod/spark/keras/remote.py:35-290), [horovod/spark/lightning/remote.py:40-322](horovod/spark/lightning/remote.py:40-322)

## Estimators

The core components of Horovod's Spark integration are Estimators, which manage the training process. Estimators take a model, optimizer, loss function, and other training parameters, and handle distributing the training across a Spark cluster.

### TorchEstimator

The `TorchEstimator` is used for training PyTorch models:

```python
import torch.nn as nn
import torch.optim as optim
import horovod.spark.torch as hvd

# Define a model
model = nn.Sequential(
    nn.Linear(2, 8),
    nn.ReLU(),
    nn.Linear(8, 1),
    nn.Sigmoid()
)

# Create optimizer and loss function
optimizer = optim.SGD(model.parameters(), lr=0.1)
loss = nn.BCELoss()

# Create a store for intermediate data
store = hvd.store.LocalStore("/tmp/horovod_store")

# Create the estimator
estimator = hvd.TorchEstimator(
    model=model,
    optimizer=optimizer,
    loss=loss,
    feature_cols=['features'],  # Column names in the DataFrame
    label_cols=['label'],
    batch_size=32,
    epochs=10,
    num_proc=4,  # Number of Horovod processes (Spark tasks)
    store=store
)

# Train the model on a Spark DataFrame
trained_model = estimator.fit(df)

# Use the trained model for predictions
predictions = trained_model.transform(df)
```

Sources: [horovod/spark/torch/estimator.py:94-378](horovod/spark/torch/estimator.py:94-378)

### KerasEstimator

The `KerasEstimator` is used for training Keras (TensorFlow) models:

```python
import tensorflow as tf
import horovod.spark.keras as hvd

# Define a model
model = tf.keras.Sequential([
    tf.keras.layers.Dense(8, activation='relu', input_shape=(2,)),
    tf.keras.layers.Dense(1, activation='sigmoid')
])

# Create optimizer and loss function
optimizer = tf.keras.optimizers.SGD(lr=0.1)
loss = tf.keras.losses.BinaryCrossentropy()

# Create a store for intermediate data
store = hvd.store.LocalStore("/tmp/horovod_store")

# Create the estimator
estimator = hvd.KerasEstimator(
    model=model,
    optimizer=optimizer,
    loss=loss,
    feature_cols=['features'],
    label_cols=['label'],
    batch_size=32,
    epochs=10,
    num_proc=4,
    store=store
)

# Train the model on a Spark DataFrame
trained_model = estimator.fit(df)

# Use the trained model for predictions
predictions = trained_model.transform(df)
```

Sources: [horovod/spark/keras/estimator.py:98-386](horovod/spark/keras/estimator.py:98-386)

### PyTorch Lightning Integration

Horovod also supports training PyTorch Lightning models:

```python
import pytorch_lightning as pl
import torch.nn as nn
import torch.nn.functional as F
import horovod.spark.lightning as hvd

# Define a LightningModule
class LitModel(pl.LightningModule):
    def __init__(self):
        super().__init__()
        self.layer1 = nn.Linear(2, 8)
        self.layer2 = nn.Linear(8, 1)
        
    def forward(self, x):
        x = F.relu(self.layer1(x))
        return torch.sigmoid(self.layer2(x))
    
    def training_step(self, batch, batch_idx):
        x, y = batch['features'], batch['label']
        y_hat = self(x)
        loss = F.binary_cross_entropy(y_hat, y)
        self.log('train_loss', loss)
        return loss
    
    def configure_optimizers(self):
        return torch.optim.SGD(self.parameters(), lr=0.1)

# Create a LightningModule
model = LitModel()

# Create a store for intermediate data
store = hvd.store.LocalStore("/tmp/horovod_store")

# Create the estimator
estimator = hvd.TorchEstimator(
    model=model,
    feature_cols=['features'],
    label_cols=['label'],
    batch_size=32,
    epochs=10,
    num_proc=4,
    store=store
)

# Train the model on a Spark DataFrame
trained_model = estimator.fit(df)
```

Sources: [horovod/spark/lightning/estimator.py:100-399](horovod/spark/lightning/estimator.py:100-399), [horovod/spark/lightning/remote.py:40-322](horovod/spark/lightning/remote.py:40-322)

## Remote Trainers

The RemoteTrainer functions execute on Spark workers to perform the actual distributed training. Each framework (PyTorch, Keras, PyTorch Lightning) has its own RemoteTrainer implementation, but they all follow a similar pattern:

1. Initialize Horovod with `hvd.init()`
2. Set up the model for distributed training
3. Broadcast initial model parameters from rank 0 to all workers
4. Wrap the optimizer with Horovod's DistributedOptimizer
5. Train the model for the specified number of epochs, performing allreduce operations to synchronize gradients
6. Save checkpoints and return the trained model

The communication between workers happens through Horovod's collective operations, primarily `allreduce` for gradient synchronization.

Sources: [horovod/spark/torch/remote.py:38-418](horovod/spark/torch/remote.py:38-418), [horovod/spark/keras/remote.py:35-290](horovod/spark/keras/remote.py:35-290), [horovod/spark/lightning/remote.py:40-322](horovod/spark/lightning/remote.py:40-322)

## Storage System

Horovod's Spark integration uses a Store abstraction to handle data storage. The Store is responsible for:

1. Storing training data from Spark DataFrames in a format that can be read by deep learning frameworks
2. Saving model checkpoints during training
3. Storing training logs and metrics

```mermaid
classDiagram
    class Store {
        +get_train_data_path()
        +get_val_data_path()
        +get_checkpoint_path()
        +get_logs_path()
        +to_remote()
    }
    
    class AbstractFilesystemStore {
        +prefix_path
        +_train_path
        +_val_path
        +_runs_path
    }
    
    class FilesystemStore {
        +storage_options
        +get_localized_path()
        +get_full_path()
    }
    
    class LocalStore {
    }
    
    class HDFSStore {
        +_url_prefix
        +_hdfs_kwargs
        +parse_url()
    }
    
    class DBFSLocalStore {
        +_dbfs_prefix
    }
    
    Store <|-- AbstractFilesystemStore
    AbstractFilesystemStore <|-- FilesystemStore
    FilesystemStore <|-- LocalStore
    AbstractFilesystemStore <|-- HDFSStore
    AbstractFilesystemStore <|-- DBFSLocalStore
```

Several store implementations are available:

- **LocalStore**: Stores data on the local filesystem
- **HDFSStore**: Stores data on HDFS
- **DBFSLocalStore**: Stores data on the Databricks File System

Sources: [horovod/spark/common/store.py:38-590](horovod/spark/common/store.py:38-590)

## Data Modules

Data modules handle loading and preprocessing data during training. The default implementation uses Petastorm to read data from Parquet files, but custom data modules can be implemented.

For PyTorch and PyTorch Lightning, Horovod provides a `PetastormDataModule` that reads data from Parquet files and converts it to PyTorch tensors. For Keras, a similar mechanism is used but with TensorFlow's data loading utilities.

Sources: [horovod/spark/torch/estimator.py:215-216](horovod/spark/torch/estimator.py:215-216), [horovod/spark/lightning/estimator.py:217-218](horovod/spark/lightning/estimator.py:217-218)

## Complete Example

Here's a complete example of using Horovod's Spark integration to train a PyTorch model:

```python
import torch
import torch.nn as nn
import torch.optim as optim
import pyspark.sql.functions as F
from pyspark.ml.feature import VectorAssembler
from pyspark.sql import SparkSession
import horovod.spark.torch as hvd

# Create a Spark session
spark = SparkSession.builder.appName("HorovodSparkExample").getOrCreate()

# Create some dummy data
data = [(1.0, 2.0, 0.0), (2.0, 3.0, 0.0), (3.0, 4.0, 1.0), (4.0, 5.0, 1.0)]
df = spark.createDataFrame(data, ["x1", "x2", "y"])

# Create a feature vector column
assembler = VectorAssembler(inputCols=["x1", "x2"], outputCol="features")
df = assembler.transform(df)

# Define a simple model
class SimpleModel(nn.Module):
    def __init__(self):
        super(SimpleModel, self).__init__()
        self.linear = nn.Linear(2, 1)
        self.sigmoid = nn.Sigmoid()
        
    def forward(self, x):
        return self.sigmoid(self.linear(x))

# Create the model
model = SimpleModel()
optimizer = optim.SGD(model.parameters(), lr=0.1)
loss = nn.BCELoss()

# Create a store
store = hvd.store.LocalStore("/tmp/horovod_store")

# Create the estimator
estimator = hvd.TorchEstimator(
    model=model,
    optimizer=optimizer,
    loss=loss,
    feature_cols=["features"],
    label_cols=["y"],
    batch_size=2,
    epochs=5,
    num_proc=2,
    verbose=1,
    store=store
)

# Train the model
trained_model = estimator.fit(df)

# Make predictions
predictions = trained_model.transform(df)
predictions.show()
```

Sources: [horovod/spark/torch/estimator.py:94-378](horovod/spark/torch/estimator.py:94-378), [test/integration/test_spark_torch.py:78-109](test/integration/test_spark_torch.py:78-109)

## Advanced Features

### Checkpointing and Resuming Training

Horovod's Spark integration supports checkpointing and resuming training. By specifying a `run_id`, you can resume training from the last checkpoint:

```python
# Initial training
estimator = hvd.TorchEstimator(
    model=model,
    optimizer=optimizer,
    loss=loss,
    feature_cols=["features"],
    label_cols=["y"],
    batch_size=32,
    epochs=5,
    num_proc=4,
    store=store,
    run_id="my_training_run"  # Specify a run ID
)
model1 = estimator.fit(df)

# Resume training for more epochs
estimator = hvd.TorchEstimator(
    model=model,  # Same model architecture
    optimizer=optimizer,
    loss=loss,
    feature_cols=["features"],
    label_cols=["y"],
    batch_size=32,
    epochs=10,  # Train for more epochs
    num_proc=4,
    store=store,
    run_id="my_training_run"  # Same run ID to resume
)
model2 = estimator.fit(df)  # Will resume from the last checkpoint
```

Sources: [horovod/spark/torch/estimator.py:311-322](horovod/spark/torch/estimator.py:311-322), [test/integration/test_spark_torch.py:270-312](test/integration/test_spark_torch.py:270-312)

### Custom Callbacks

For PyTorch Lightning, you can provide custom callbacks to monitor and control the training process:

```python
from pytorch_lightning.callbacks import ModelCheckpoint, EarlyStopping

# Create callbacks
checkpoint_callback = ModelCheckpoint(monitor='val_loss')
early_stopping = EarlyStopping(monitor='val_loss', patience=3)

# Create the estimator with callbacks
estimator = hvd.TorchEstimator(
    model=model,
    feature_cols=["features"],
    label_cols=["y"],
    batch_size=32,
    epochs=10,
    num_proc=4,
    store=store,
    callbacks=[checkpoint_callback, early_stopping]
)
```

Sources: [horovod/spark/lightning/remote.py:126-190](horovod/spark/lightning/remote.py:126-190), [test/integration/test_spark_lightning.py:644-668](test/integration/test_spark_lightning.py:644-668)

### Custom Data Transformations

You can provide a transformation function to preprocess data before training:

```python
def transform_fn(data):
    # Normalize features
    data['features'] = data['features'] / 255.0
    return data

# Create the estimator with a transformation function
estimator = hvd.TorchEstimator(
    model=model,
    optimizer=optimizer,
    loss=loss,
    feature_cols=["features"],
    label_cols=["y"],
    batch_size=32,
    epochs=10,
    num_proc=4,
    store=store,
    transformation_fn=transform_fn
)
```

Sources: [horovod/spark/torch/estimator.py:204-205](horovod/spark/torch/estimator.py:204-205), [horovod/spark/keras/estimator.py:141-148](horovod/spark/keras/estimator.py:141-148)

## Conclusion

Horovod's Spark integration provides a powerful way to train deep learning models at scale, leveraging the distributed computing capabilities of Apache Spark. The integration supports PyTorch, Keras (TensorFlow), and PyTorch Lightning, making it accessible to users of different deep learning frameworks.

By handling data preparation, distributed training coordination, and model synchronization, Horovod's Spark integration simplifies the process of scaling deep learning training to large datasets and multiple nodes.

Sources: [horovod/spark/torch/estimator.py](horovod/spark/torch/estimator.py), [horovod/spark/keras/estimator.py](horovod/spark/keras/estimator.py), [horovod/spark/lightning/estimator.py](horovod/spark/lightning/estimator.py), [horovod/spark/common/store.py](horovod/spark/common/store.py)

---

# Page: Spark Architecture and Storage

# Spark Architecture and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/spark.rst](docs/spark.rst)
- [horovod/spark/common/params.py](horovod/spark/common/params.py)
- [horovod/spark/common/store.py](horovod/spark/common/store.py)
- [horovod/spark/common/util.py](horovod/spark/common/util.py)
- [horovod/spark/keras/datamodule.py](horovod/spark/keras/datamodule.py)
- [horovod/spark/keras/estimator.py](horovod/spark/keras/estimator.py)
- [horovod/spark/keras/remote.py](horovod/spark/keras/remote.py)
- [horovod/spark/keras/util.py](horovod/spark/keras/util.py)
- [horovod/spark/torch/datamodule.py](horovod/spark/torch/datamodule.py)
- [horovod/spark/torch/estimator.py](horovod/spark/torch/estimator.py)
- [horovod/spark/torch/remote.py](horovod/spark/torch/remote.py)
- [test/integration/test_spark.py](test/integration/test_spark.py)
- [test/integration/test_spark_keras.py](test/integration/test_spark_keras.py)
- [test/integration/test_spark_torch.py](test/integration/test_spark_torch.py)
- [test/parallel/test_keras.py](test/parallel/test_keras.py)
- [test/parallel/test_timeline.py](test/parallel/test_timeline.py)
- [test/utils/spark_common.py](test/utils/spark_common.py)

</details>



## Purpose and Scope

This page documents the storage layer and data flow architecture for Horovod's Spark integration. It covers:
- The `Store` abstraction for managing intermediate data and training artifacts
- Data preparation from Spark DataFrames to Parquet format
- The `RemoteTrainer` execution model on Spark executors
- Storage path organization and synchronization

For high-level usage of Estimators, see [Keras Estimator](#6.2) and [PyTorch Estimator](#6.3). For the lower-level Run API, see [Spark Run API](#6.5). For data loading implementations, see the DataModule classes covered in those sections.

---

## Store Abstraction

The `Store` class provides a unified interface for reading and writing intermediate data (materialized DataFrames) and training artifacts (checkpoints, logs) across different storage backends. This abstraction enables Horovod to work seamlessly with local filesystems, HDFS, cloud storage, and Databricks DBFS.

### Store Class Hierarchy

```mermaid
classDiagram
    class Store {
        <<abstract>>
        +is_parquet_dataset(path) bool
        +get_parquet_dataset(path) ParquetDataset
        +get_train_data_path(idx) str
        +get_val_data_path(idx) str
        +get_run_path(run_id) str
        +get_checkpoint_path(run_id) str
        +get_logs_path(run_id) str
        +exists(path) bool
        +read(path) bytes
        +to_remote(run_id, dataset_idx) RemoteStore
        +sync_fn(run_id) callable
    }
    
    class AbstractFilesystemStore {
        <<abstract>>
        +prefix_path str
        +storage_options dict
        +checkpoint_filename str
        +get_localized_path(path) str
        +get_full_path(path) str
        #fs FileSystem
    }
    
    class FilesystemStore {
        +_fs FileSystem
        +protocol str
        +copy(lpath, rpath, recursive)
        +_get_fs_and_protocol()
    }
    
    class HDFSStore {
        +_url_prefix str
        +_hdfs_kwargs dict
        +_hdfs HadoopFileSystem
        +parse_url(url)
    }
    
    class DBFSLocalStore {
        +normalize_path(path) str
        +matches_dbfs(path) bool
        +get_checkpoint_filename() str
    }
    
    Store <|-- AbstractFilesystemStore
    AbstractFilesystemStore <|-- FilesystemStore
    AbstractFilesystemStore <|-- HDFSStore
    FilesystemStore <|-- DBFSLocalStore
```

**Sources:** [horovod/spark/common/store.py:38-165](), [horovod/spark/common/store.py:167-299](), [horovod/spark/common/store.py:301-384](), [horovod/spark/common/store.py:386-533](), [horovod/spark/common/store.py:540-618]()

### Store Implementations

| Store Type | Use Case | Path Format | Key Features |
|------------|----------|-------------|--------------|
| `FilesystemStore` | Local, S3, GCS, Azure | Uses fsspec protocols | Default, supports any fsspec backend |
| `HDFSStore` | Hadoop HDFS | `hdfs://namenode:port/path` | PyArrow HDFS integration |
| `DBFSLocalStore` | Databricks DBFS | `/dbfs/...` or `dbfs:/...` | Local file API optimization |
| `LocalStore` | Local filesystem | File paths | Deprecated, uses FilesystemStore |

**Sources:** [horovod/spark/common/store.py:301-384](), [horovod/spark/common/store.py:396-533](), [horovod/spark/common/store.py:540-618](), [horovod/spark/common/store.py:386-394]()

### Storage Options and Configuration

The `storage_options` parameter allows passing backend-specific configuration to the underlying filesystem (e.g., AWS credentials for S3, Azure connection strings). The Store is created using the factory method `Store.create()` which automatically selects the appropriate implementation based on the path prefix.

```python
# Example: S3 store with credentials
store = Store.create(
    's3://bucket/path',
    storage_options={
        'key': 'ACCESS_KEY',
        'secret': 'SECRET_KEY'
    }
)
```

**Sources:** [horovod/spark/common/store.py:158-164](), [horovod/spark/common/store.py:304-310](), [horovod/spark/common/store.py:372-379]()

---

## Storage Path Organization

The Store organizes files into a deterministic directory structure for data caching, checkpoints, and logs.

### Directory Structure Diagram

```mermaid
graph TD
    PREFIX["prefix_path<br/>(Store root)"]
    
    PREFIX --> TRAIN["intermediate_train_data<br/>(or custom train_path)"]
    PREFIX --> VAL["intermediate_val_data<br/>(or custom val_path)"]
    PREFIX --> TEST["intermediate_test_data<br/>(or custom test_path)"]
    PREFIX --> RUNS["runs/<br/>(or custom runs_path)"]
    
    TRAIN --> TRAIN_IDX["intermediate_train_data.{idx}<br/>(indexed datasets)"]
    VAL --> VAL_IDX["intermediate_val_data.{idx}<br/>(indexed datasets)"]
    
    RUNS --> RUN_ID["runs/{run_id}/<br/>(per-run directory)"]
    
    RUN_ID --> CKPT["checkpoint<br/>(or checkpoint.tf for DBFS)"]
    RUN_ID --> LOGS["logs/<br/>(TensorBoard logs)"]
```

**Sources:** [horovod/spark/common/store.py:170-181](), [horovod/spark/common/store.py:227-234](), [horovod/spark/common/store.py:244-270]()

### Path Methods

The Store provides getter methods for accessing different path types:

- **Data paths**: `get_train_data_path(idx)`, `get_val_data_path(idx)`, `get_test_data_path(idx)`
  - The `idx` parameter allows multiple datasets to coexist without overwriting
  - Example: `intermediate_train_data.0`, `intermediate_train_data.1`

- **Run paths**: `get_run_path(run_id)`, `get_checkpoint_path(run_id)`, `get_logs_path(run_id)`
  - All artifacts for a training run are stored under `runs/{run_id}/`
  - Enables checkpoint resumption and experiment tracking

**Sources:** [horovod/spark/common/store.py:227-234](), [horovod/spark/common/store.py:250-270]()

---

## Data Preparation Flow

Before training, Spark DataFrames must be converted to Parquet format and prepared for distributed reading. This process handles data validation, format conversion, and metadata extraction.

### Data Preparation Pipeline

```mermaid
graph LR
    DF["Spark DataFrame<br/>(Raw data)"]
    META["_get_metadata()<br/>Extract shapes,<br/>types, sparsity"]
    CONV["to_petastorm()<br/>Convert vectors<br/>to arrays"]
    PARQUET["Parquet Files<br/>(Partitioned)"]
    STORE["Store<br/>(train_data_path)"]
    META_FILE["Metadata Cache<br/>(.pkl file)"]
    
    DF --> META
    META --> CONV
    CONV --> PARQUET
    PARQUET --> STORE
    META --> META_FILE
    META_FILE --> STORE
```

**Sources:** [horovod/spark/common/util.py:281-357](), [horovod/spark/common/util.py:360-392](), [horovod/spark/common/util.py:444-496]()

### Metadata Extraction

The `_get_metadata()` function analyzes the DataFrame to determine:

| Metadata Field | Purpose | Example |
|----------------|---------|---------|
| `spark_data_type` | Original Spark type | `DenseVector`, `FloatType` |
| `is_sparse_vector_only` | All rows are `SparseVector` | `True`/`False` |
| `shape` | Dimensionality | `56` for a 56-dim vector |
| `intermediate_format` | Conversion target | `ARRAY`, `CUSTOM_SPARSE`, `NOCHANGE` |
| `max_size` | Max non-zero elements | `37` for sparse data |

This metadata drives data transformation decisions:
- **DenseVector** → converted to `ARRAY` format (list of floats) for Petastorm compatibility
- **SparseVector-only columns** → converted to `CUSTOM_SPARSE` format (custom encoding: `[size, indices..., values..., padding]`)
- **Scalar types** → kept as-is (`NOCHANGE`)

**Sources:** [horovod/spark/common/util.py:281-357](), [horovod/spark/common/util.py:210-278]()

### Vector Conversion

```mermaid
graph TD
    VEC["Spark ML Vectors<br/>(DenseVector/SparseVector)"]
    
    VEC --> DENSE_CHECK{"DenseVector<br/>present?"}
    VEC --> SPARSE_CHECK{"Only<br/>SparseVector?"}
    
    DENSE_CHECK -->|Yes| ARRAY["ARRAY format<br/>[val1, val2, ...]"]
    SPARSE_CHECK -->|Yes| CUSTOM["CUSTOM_SPARSE format<br/>[size, idx1, idx2, ..., val1, val2, ..., padding]"]
    
    ARRAY --> PETASTORM["Petastorm-compatible<br/>Parquet"]
    CUSTOM --> PETASTORM
```

**Sources:** [horovod/spark/common/util.py:360-392](), [horovod/spark/common/constants.py]() (constants definitions)

### Data Preparation Example

```python
from horovod.spark.common import util

# Prepare data with validation split
with util.prepare_data(
    num_processes=4,
    store=store,
    df=training_df,
    feature_columns=['features'],
    label_columns=['label'],
    validation=0.2  # 20% validation split
):
    # Data is now in Parquet format at:
    # store.get_train_data_path()
    # store.get_val_data_path()
    
    # Train using the prepared data
    keras_model = keras_estimator.fit_on_parquet()
```

**Sources:** [horovod/spark/common/util.py:498-650]()

---

## RemoteTrainer Execution Model

The `RemoteTrainer` function executes on Spark executors to perform distributed training. It encapsulates all training logic and accesses data through a `RemoteStore` view that works without Horovod dependencies.

### RemoteTrainer Architecture

```mermaid
graph TB
    DRIVER["Spark Driver<br/>(KerasEstimator/TorchEstimator)"]
    
    DRIVER --> COMPILE["_compile_model()<br/>or serialize model"]
    COMPILE --> TRAINER["remote.RemoteTrainer()<br/>Create training function"]
    
    TRAINER --> BACKEND["backend.run()<br/>Execute on executors"]
    
    BACKEND --> EXEC1["Executor 1<br/>(Rank 0)"]
    BACKEND --> EXEC2["Executor 2<br/>(Rank 1)"]
    BACKEND --> EXEC3["Executor N<br/>(Rank N-1)"]
    
    EXEC1 --> REMOTE1["RemoteStore"]
    EXEC2 --> REMOTE2["RemoteStore"]
    EXEC3 --> REMOTE3["RemoteStore"]
    
    REMOTE1 --> DATA1["DataModule<br/>Petastorm/NVTabular"]
    REMOTE2 --> DATA2["DataModule<br/>Petastorm/NVTabular"]
    REMOTE3 --> DATA3["DataModule<br/>Petastorm/NVTabular"]
    
    DATA1 --> TRAIN1["train()<br/>Horovod training loop"]
    DATA2 --> TRAIN2["train()<br/>Horovod training loop"]
    DATA3 --> TRAIN3["train()<br/>Horovod training loop"]
```

**Sources:** [horovod/spark/keras/estimator.py:279-296](), [horovod/spark/torch/estimator.py:278-309](), [horovod/spark/keras/remote.py:35-292](), [horovod/spark/torch/remote.py:38-418]()

### RemoteStore Creation

The `Store.to_remote()` method creates a lightweight view of the Store that can be serialized and used on workers without Horovod dependencies. It pre-computes all necessary paths and functions.

```python
# In Estimator (driver)
store = FilesystemStore('/path/to/store')
remote_store = store.to_remote(run_id='run_001', dataset_idx=0)

# remote_store is a simple object with attributes:
# - train_data_path
# - val_data_path
# - checkpoint_path
# - logs_path
# - get_local_output_dir (function)
# - sync (function)
```

**Sources:** [horovod/spark/common/store.py:130-155](), [horovod/spark/keras/remote.py:93-103](), [horovod/spark/torch/remote.py:101-105]()

### Training Loop in RemoteTrainer

The `train()` function inside `RemoteTrainer` follows this sequence:

```mermaid
sequenceDiagram
    participant E as Executor
    participant H as hvd.init()
    participant D as DataModule
    participant M as Model
    participant O as Optimizer
    participant S as RemoteStore
    
    E->>H: Initialize Horovod
    H->>E: rank, size, local_rank
    
    E->>M: Deserialize model
    E->>M: Move to GPU (if available)
    
    E->>O: Create optimizer
    E->>H: Broadcast parameters
    E->>H: Wrap with DistributedOptimizer
    
    E->>S: get_local_output_dir()
    S->>E: Local temp directory
    
    E->>D: Create DataModule
    D->>D: Open Petastorm reader
    
    loop For each epoch
        E->>D: train_data()
        D->>E: Batches
        
        loop For each batch
            E->>M: Forward pass
            E->>O: Backward pass
            E->>H: allreduce gradients
        end
        
        alt if rank == 0
            E->>S: save_checkpoint()
            E->>S: sync(local_dir)
        end
    end
    
    E->>E: Return history + checkpoint
```

**Sources:** [horovod/spark/keras/remote.py:106-292](), [horovod/spark/torch/remote.py:107-418]()

### Checkpoint Synchronization

During training, checkpoints are saved to a local temporary directory on rank 0, then synchronized to the permanent Store location:

```python
# Inside RemoteTrainer.train()
with remote_store.get_local_output_dir() as run_output_dir:
    # run_output_dir is a local temp directory
    ckpt_file = os.path.join(run_output_dir, remote_store.checkpoint_filename)
    logs_dir = os.path.join(run_output_dir, remote_store.logs_subdir)
    
    # Training loop...
    
    if hvd.rank() == 0:
        save_checkpoint()  # Save to local temp
        if remote_store.saving_runs:
            remote_store.sync(run_output_dir)  # Sync to Store
```

The `sync()` function handles copying files from the local directory to the Store, supporting various backends (local, HDFS, S3, etc.).

**Sources:** [horovod/spark/keras/remote.py:152-204](), [horovod/spark/torch/remote.py:207-223](), [horovod/spark/common/store.py:280-285](), [horovod/spark/common/store.py:312-319](), [horovod/spark/common/store.py:467-507]()

---

## Data Loading in Workers

Each worker uses a `DataModule` to load data from Parquet files stored by the Store. The DataModule abstracts the data loading mechanism, supporting both Petastorm and NVTabular implementations.

### DataModule Execution Flow

```mermaid
graph TB
    REMOTE["RemoteStore"]
    
    REMOTE --> PATHS["train_data_path<br/>val_data_path<br/>schema_fields<br/>storage_options"]
    
    PATHS --> DM_INIT["DataModule.__init__()<br/>(PetastormDataModule<br/>or NVTabularDataModule)"]
    
    DM_INIT --> DM_ENTER["__enter__()<br/>Create readers"]
    
    DM_ENTER --> PETASTORM["Petastorm:<br/>make_reader() or<br/>make_batch_reader()"]
    DM_ENTER --> NVTAB["NVTabular:<br/>torch.DataLoader() with<br/>nvt.Dataset()"]
    
    PETASTORM --> SHARD["Sharded by hvd.rank()<br/>and hvd.size()"]
    NVTAB --> SHARD
    
    SHARD --> TRAIN_DATA["train_data()<br/>Returns iterator"]
    SHARD --> VAL_DATA["val_data()<br/>Returns iterator"]
    
    TRAIN_DATA --> LOOP["Training loop<br/>consumes batches"]
    VAL_DATA --> LOOP
```

**Sources:** [horovod/spark/keras/datamodule.py:22-104](), [horovod/spark/torch/datamodule.py:24-136](), [horovod/spark/keras/remote.py:230-263](), [horovod/spark/torch/remote.py:235-261]()

### Petastorm Reader Configuration

The default `PetastormDataModule` configures readers with sharding parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `cur_shard` | `hvd.rank()` | Current worker's shard index |
| `shard_count` | `hvd.size()` | Total number of shards |
| `num_epochs` | 1 (Keras) or None (PyTorch) | Epochs to iterate |
| `shuffle_rows` | User-specified | Row-level shuffling |
| `shuffle_row_groups` | User-specified | Parquet row group shuffling |
| `reader_pool_type` | `'thread'` (default) | Worker pool type |

**Sources:** [horovod/spark/keras/datamodule.py:55-84](), [horovod/spark/torch/datamodule.py:53-92]()

### NVTabular GPU-Accelerated Loading

The `NVTabularDataModule` provides GPU-accelerated data loading for tabular datasets:

```python
# NVTabular workflow
dataset = nvt.Dataset(
    paths=[glob.glob(f'{train_dir}/part*')],
    engine='parquet'
)
train_loader = torch.utils.data.DataLoader(
    dataset,
    batch_size=batch_size,
    num_workers=0,  # GPU-based, no workers needed
    pin_memory=False,
    collate_fn=collate_fn
)
```

The key difference is that NVTabular loads data directly to GPU memory, avoiding CPU-to-GPU transfers during training.

**Sources:** [horovod/spark/keras/datamodule.py:106-163](), [horovod/spark/torch/datamodule.py:157-227]()

---

## Storage Backend Comparison

### FilesystemStore (Default)

The `FilesystemStore` uses `fsspec` to support multiple storage backends transparently:

```python
# Local filesystem
store = FilesystemStore('/tmp/horovod')

# S3
store = FilesystemStore('s3://bucket/path', storage_options={
    'key': 'ACCESS_KEY',
    'secret': 'SECRET_KEY'
})

# Azure Blob Storage
store = FilesystemStore('az://container/path', storage_options={
    'account_name': 'myaccount',
    'account_key': 'mykey'
})
```

The `fsspec` protocol is automatically detected from the path prefix.

**Sources:** [horovod/spark/common/store.py:301-384](), [horovod/spark/common/store.py:372-379]()

### HDFSStore

For Hadoop clusters, `HDFSStore` uses PyArrow's HDFS client:

```python
# HDFS with explicit host/port
store = HDFSStore(
    'hdfs://namenode:8020/user/myuser/horovod',
    host='namenode',
    port=8020,
    user='myuser'
)

# HDFS with URL-embedded configuration
store = HDFSStore('hdfs://namenode:8020/user/myuser/horovod')
```

The sync function for HDFS uploads files incrementally based on modification time to avoid redundant transfers.

**Sources:** [horovod/spark/common/store.py:396-533](), [horovod/spark/common/store.py:467-507]()

### DBFSLocalStore

For Databricks environments, `DBFSLocalStore` optimizes access to DBFS:

```python
# All these paths are equivalent
store = DBFSLocalStore('/dbfs/path')
store = DBFSLocalStore('dbfs:/path')
store = DBFSLocalStore('file:///dbfs/path')
store = DBFSLocalStore('file:/dbfs/path')
```

The key optimization is using local file APIs (`/dbfs/...`) instead of DBFS APIs, and using the TensorFlow SavedModel format for checkpoints to avoid random write issues with h5 format.

**Sources:** [horovod/spark/common/store.py:540-618](), [horovod/spark/common/store.py:597-600]()

---

## Complete Data Flow Example

The following diagram shows the complete end-to-end flow from DataFrame to trained model:

```mermaid
graph TB
    subgraph "Spark Driver"
        DF["DataFrame"]
        EST["KerasEstimator<br/>or TorchEstimator"]
        PREP["prepare_data()"]
        STORE["Store"]
    end
    
    subgraph "Intermediate Storage"
        PARQ["Parquet Files<br/>(partitioned)"]
        META["metadata.pkl"]
    end
    
    subgraph "Spark Executor 1"
        RT1["RemoteTrainer.train()"]
        RS1["RemoteStore"]
        DM1["DataModule"]
        HVD1["hvd.init()<br/>rank=0"]
        MODEL1["Model"]
        CKPT1["Checkpoint"]
    end
    
    subgraph "Spark Executor 2"
        RT2["RemoteTrainer.train()"]
        RS2["RemoteStore"]
        DM2["DataModule"]
        HVD2["hvd.init()<br/>rank=1"]
        MODEL2["Model"]
    end
    
    subgraph "Final Storage"
        CKPT_STORE["Store<br/>checkpoint"]
        LOGS_STORE["Store<br/>logs"]
    end
    
    DF --> PREP
    PREP --> PARQ
    PREP --> META
    PARQ --> STORE
    META --> STORE
    
    EST --> STORE
    STORE --> RT1
    STORE --> RT2
    
    RT1 --> RS1
    RT2 --> RS2
    
    RS1 --> DM1
    RS2 --> DM2
    
    DM1 --> PARQ
    DM2 --> PARQ
    
    DM1 --> HVD1
    DM2 --> HVD2
    
    HVD1 --> MODEL1
    HVD2 --> MODEL2
    
    MODEL1 -.allreduce.-> MODEL2
    
    MODEL1 --> CKPT1
    CKPT1 --> CKPT_STORE
    MODEL1 --> LOGS_STORE
    
    CKPT_STORE --> EST
```

**Sources:** [horovod/spark/keras/estimator.py:279-296](), [horovod/spark/torch/estimator.py:278-309](), [horovod/spark/common/util.py:498-650]()

---

## Key Implementation Details

### Dataset Indexing

The Store supports multiple datasets through the `dataset_idx` parameter:

```python
# Dataset 0
train_path_0 = store.get_train_data_path(idx=0)
# Returns: 'intermediate_train_data.0'

# Dataset 1
train_path_1 = store.get_train_data_path(idx=1)
# Returns: 'intermediate_train_data.1'
```

This enables parallel training processes or iterative training on different DataFrame variations without overwriting data.

**Sources:** [horovod/spark/common/store.py:227-234]()

### Metadata Caching

To avoid recomputing metadata on every run, the Store caches metadata files using a host-specific hash:

```python
metadata_cache = localized_path + "_" + host_hash() + "_cached_metadata.pkl"
```

This cache is used when training directly on existing Parquet files.

**Sources:** [horovod/spark/common/store.py:236-242](), [horovod/spark/common/util.py:444-496]()

### Checkpoint Resumption

The Estimator automatically detects and resumes from the last checkpoint if a `run_id` matches an existing checkpoint:

```python
# In driver
if self._has_checkpoint(run_id):
    last_checkpoint_state = self._load_checkpoint(run_id)
else:
    last_checkpoint_state = None

# In RemoteTrainer
if last_checkpoint_state is not None:
    model.load_state_dict(last_checkpoint_state['model'])
    optimizer.load_state_dict(last_checkpoint_state['optimizer'])
```

**Sources:** [horovod/spark/keras/estimator.py:287-309](), [horovod/spark/torch/estimator.py:285-322](), [horovod/spark/torch/remote.py:168-177]()

---

# Page: Keras Estimator

# Keras Estimator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [horovod/_keras/__init__.py](horovod/_keras/__init__.py)
- [horovod/common/util.py](horovod/common/util.py)
- [horovod/keras/__init__.py](horovod/keras/__init__.py)
- [horovod/spark/common/params.py](horovod/spark/common/params.py)
- [horovod/spark/keras/estimator.py](horovod/spark/keras/estimator.py)
- [horovod/spark/keras/remote.py](horovod/spark/keras/remote.py)
- [horovod/spark/keras/util.py](horovod/spark/keras/util.py)
- [horovod/spark/torch/estimator.py](horovod/spark/torch/estimator.py)
- [horovod/spark/torch/remote.py](horovod/spark/torch/remote.py)
- [horovod/tensorflow/__init__.py](horovod/tensorflow/__init__.py)
- [horovod/tensorflow/gradient_aggregation.py](horovod/tensorflow/gradient_aggregation.py)
- [horovod/tensorflow/gradient_aggregation_eager.py](horovod/tensorflow/gradient_aggregation_eager.py)
- [horovod/tensorflow/keras/__init__.py](horovod/tensorflow/keras/__init__.py)
- [test/integration/test_spark_keras.py](test/integration/test_spark_keras.py)
- [test/integration/test_spark_torch.py](test/integration/test_spark_torch.py)
- [test/parallel/test_tensorflow.py](test/parallel/test_tensorflow.py)
- [test/parallel/test_tensorflow2_keras.py](test/parallel/test_tensorflow2_keras.py)
- [test/parallel/test_tensorflow_keras.py](test/parallel/test_tensorflow_keras.py)

</details>



## Purpose and Scope

The **Keras Estimator** provides a high-level API for distributed training of TensorFlow/Keras models on Apache Spark DataFrames using Horovod. This page documents the `KerasEstimator` class, its architecture, workflow, and integration with the Spark and Horovod ecosystems.

For information about the overall Spark integration architecture and storage abstractions, see [Spark Architecture and Storage](#6.1). For PyTorch-based training on Spark, see [PyTorch Estimator](#6.3). For lower-level custom training functions, see [Spark Run API](#6.5).

---

## Overview

`KerasEstimator` is a Spark ML `Estimator` that trains Keras models in a distributed fashion across Spark executors. It handles:
- Data preparation and caching from Spark DataFrames to Parquet
- Distribution of training across multiple workers via Horovod
- Model parameter synchronization using collective operations
- Checkpointing and metrics logging
- Integration with both `tensorflow.keras` and standalone `keras`

The estimator supports TensorFlow 1.X and 2.X, GPU/CPU training, and various data loading strategies including Petastorm and NVTabular.

**Sources:** [horovod/spark/keras/estimator.py:98-165]()

---

## Class Architecture

```mermaid
graph TB
    subgraph "User API Layer"
        KerasEstimator["KerasEstimator<br/>(Main Entry Point)"]
    end
    
    subgraph "Base Classes"
        HorovodEstimator["HorovodEstimator<br/>(Common Base)"]
        MLWritable["MLWritable<br/>(PySpark)"]
        MLReadable["MLReadable<br/>(PySpark)"]
        EstimatorParams["EstimatorParams<br/>(Parameter Definitions)"]
    end
    
    subgraph "Serialization"
        ParamsWriter["KerasEstimatorParamsWriter"]
        ParamsReader["KerasEstimatorParamsReader"]
    end
    
    subgraph "Training Components"
        RemoteTrainer["RemoteTrainer()<br/>(Training Function)"]
        TFKerasUtil["TFKerasUtil<br/>(Keras Utilities)"]
        DataModule["DataModule<br/>(Petastorm/NVTabular)"]
    end
    
    subgraph "Model Output"
        KerasModel["KerasModel<br/>(Trained Model)"]
    end
    
    KerasEstimator -->|"inherits"| HorovodEstimator
    KerasEstimator -->|"inherits"| MLWritable
    KerasEstimator -->|"inherits"| MLReadable
    KerasEstimator -->|"uses"| EstimatorParams
    
    KerasEstimator -->|"serializes with"| ParamsWriter
    KerasEstimator -->|"deserializes with"| ParamsReader
    
    KerasEstimator -->|"creates"| RemoteTrainer
    KerasEstimator -->|"uses"| TFKerasUtil
    KerasEstimator -->|"configures"| DataModule
    
    KerasEstimator -->|"fit() returns"| KerasModel
    
    RemoteTrainer -->|"uses"| TFKerasUtil
    RemoteTrainer -->|"loads data via"| DataModule
```

**Diagram: KerasEstimator Class Structure**

The `KerasEstimator` class integrates multiple components:
- **Base classes**: Inherits from `HorovodEstimator` for common distributed training logic and Spark ML interfaces for persistence
- **Parameter management**: Uses `EstimatorParams` to define configurable parameters
- **Training execution**: Creates `RemoteTrainer` functions that run on Spark executors
- **Utilities**: Leverages `TFKerasUtil` for Keras-specific operations like model serialization and data preparation

**Sources:** [horovod/spark/keras/estimator.py:98-227](), [horovod/spark/common/estimator.py:1-50](), [horovod/spark/common/params.py:25-160]()

---

## Key Parameters

The `KerasEstimator` constructor accepts numerous parameters organized by category:

| Parameter Category | Key Parameters | Description |
|-------------------|----------------|-------------|
| **Model Configuration** | `model`, `optimizer`, `loss`, `loss_weights` | Keras model architecture and training objectives |
| **Data Specification** | `feature_cols`, `label_cols`, `continuous_cols`, `categorical_cols` | DataFrame column mappings |
| **Training Setup** | `epochs`, `batch_size`, `val_batch_size`, `validation` | Training and validation configuration |
| **Data Loading** | `data_module`, `train_reader_num_workers`, `reader_pool_type` | Data loading strategy and parallelism |
| **Distributed Config** | `num_proc`, `backend`, `store` | Horovod worker count, execution backend, and storage |
| **Callbacks & Logging** | `callbacks`, `checkpoint_callback`, `verbose` | Training callbacks and output verbosity |
| **Advanced Options** | `custom_objects`, `random_seed`, `shuffle`, `transformation_fn` | Custom serialization, reproducibility, data augmentation |
| **Performance** | `gradient_compression`, `partitions_per_process`, `inmemory_cache_all` | Optimization settings |

**Sources:** [horovod/spark/keras/estimator.py:174-226](), [horovod/spark/common/params.py:25-150]()

---

## Training Workflow

```mermaid
graph TB
    subgraph "Driver Process"
        UserCode["User Code<br/>estimator.fit(df)"]
        PrepData["prepare_data()<br/>Convert & Cache to Parquet"]
        CreateTrainer["Create RemoteTrainer<br/>Serialize Model/Optimizer"]
        LaunchBackend["backend.run()<br/>Launch Workers"]
    end
    
    subgraph "Storage Layer"
        Store["Store (HDFS/S3/Local)<br/>train_data_path<br/>val_data_path<br/>checkpoint_path"]
    end
    
    subgraph "Spark Executors (Multiple Workers)"
        Worker1["Worker Process"]
        HvdInit["hvd.init()<br/>Initialize Horovod"]
        LoadData["DataModule<br/>Load Parquet → Batches"]
        DistOptimizer["hvd.DistributedOptimizer<br/>Wrap Optimizer"]
        TrainLoop["Training Loop<br/>model.fit()"]
        Checkpoint["Save Checkpoint<br/>(Rank 0 only)"]
    end
    
    subgraph "Horovod Communication"
        Broadcast["hvd.broadcast_parameters()<br/>Sync Initial Weights"]
        AllReduce["Gradient Allreduce<br/>(Every Step)"]
    end
    
    subgraph "Output"
        SerializedModel["Serialized Model<br/>+ Training History"]
        KerasModelObj["KerasModel Object"]
    end
    
    UserCode --> PrepData
    PrepData --> Store
    PrepData --> CreateTrainer
    CreateTrainer --> LaunchBackend
    
    LaunchBackend --> Worker1
    Worker1 --> HvdInit
    HvdInit --> LoadData
    LoadData --> Store
    HvdInit --> DistOptimizer
    DistOptimizer --> Broadcast
    Broadcast --> TrainLoop
    
    TrainLoop --> AllReduce
    AllReduce --> TrainLoop
    TrainLoop --> Checkpoint
    Checkpoint --> Store
    
    Worker1 --> SerializedModel
    SerializedModel --> KerasModelObj
```

**Diagram: End-to-End Training Workflow**

### Workflow Steps:

1. **Data Preparation** [horovod/spark/common/estimator.py:150-180]()
   - DataFrame is converted to Parquet format with feature/label columns
   - Data is cached to the `Store` (filesystem, HDFS, S3, or DBFS)
   - Metadata about column shapes and types is collected

2. **Model Compilation** [horovod/spark/keras/estimator.py:323-344]()
   - Keras model is compiled with optimizer and loss
   - Model and optimizer are serialized using `TFKerasUtil.serialize_model()`
   - Serialized bytes are encoded in base64 for transmission

3. **RemoteTrainer Creation** [horovod/spark/keras/remote.py:35-106]()
   - `RemoteTrainer()` function wraps training logic
   - Captures estimator parameters and configurations
   - Returns a closure that will execute on Spark executors

4. **Backend Execution** [horovod/spark/keras/estimator.py:292-307]()
   - `backend.run(trainer, args=(...))` launches distributed workers
   - SparkBackend allocates workers on Spark executors
   - Each worker receives the training function and arguments

5. **Horovod Initialization** [horovod/spark/keras/remote.py:115-116]()
   - Each worker calls `hvd.init()` to join the Horovod collective
   - Workers determine their rank and communicate via MPI/NCCL/Gloo

6. **Model Setup** [horovod/spark/keras/remote.py:136-163]()
   - Model is deserialized from bytes
   - Learning rate is scaled by `hvd.size()` (number of workers)
   - Optimizer is wrapped with `hvd.DistributedOptimizer`
   - Initial model parameters are broadcast from rank 0

7. **Training Loop** [horovod/spark/keras/remote.py:265-266]()
   - DataModule provides batched data from Parquet files
   - `model.fit()` trains for specified epochs
   - Gradients are automatically allreduced after each backward pass
   - Callbacks execute (checkpointing, TensorBoard, metric averaging)

8. **Checkpointing** [horovod/spark/keras/remote.py:212-223]()
   - Rank 0 periodically saves model checkpoints
   - Checkpoints include model weights and optimizer state
   - Saved to Store for fault tolerance

9. **Result Collection** [horovod/spark/keras/remote.py:273-291]()
   - Rank 0 loads the best checkpoint and serializes final model
   - Returns training history and serialized model bytes
   - Driver process creates `KerasModel` wrapper

**Sources:** [horovod/spark/keras/estimator.py:279-307](), [horovod/spark/keras/remote.py:106-292]()

---

## RemoteTrainer Function

The `RemoteTrainer()` function is the core training logic that executes on each Spark executor:

```mermaid
graph TB
    subgraph "RemoteTrainer Closure"
        Deserialize["Deserialize Model<br/>deserialize_keras_model()"]
        InitHvd["hvd.init()<br/>Join Horovod Collective"]
        PinGPU["Pin GPU<br/>_pin_gpu_fn()"]
        ScaleLR["Scale Learning Rate<br/>lr *= hvd.size()"]
        BroadcastVars["hvd.callbacks.BroadcastGlobalVariablesCallback"]
    end
    
    subgraph "Data Loading"
        CreateDM["Create DataModule<br/>(Petastorm/NVTabular)"]
        TrainDS["train_data()<br/>TensorFlow Dataset"]
        ValDS["val_data()<br/>TensorFlow Dataset"]
    end
    
    subgraph "Training"
        FitModel["model.fit()<br/>+ Callbacks"]
        MetricAvg["hvd.callbacks.MetricAverageCallback<br/>Average Metrics Across Workers"]
        SaveCkpt["Save Checkpoint<br/>(Rank 0 Only)"]
        SyncStore["remote_store.sync()<br/>Upload to Store"]
    end
    
    subgraph "Return"
        LoadBest["Load Best Checkpoint"]
        SerializeOut["Serialize Model<br/>Return History"]
    end
    
    Deserialize --> InitHvd
    InitHvd --> PinGPU
    PinGPU --> ScaleLR
    ScaleLR --> BroadcastVars
    
    BroadcastVars --> CreateDM
    CreateDM --> TrainDS
    CreateDM --> ValDS
    
    TrainDS --> FitModel
    ValDS --> FitModel
    FitModel --> MetricAvg
    MetricAvg --> SaveCkpt
    SaveCkpt --> SyncStore
    
    SyncStore --> FitModel
    FitModel --> LoadBest
    LoadBest --> SerializeOut
```

**Diagram: RemoteTrainer Execution Flow**

### Key Operations:

**Model Deserialization** [horovod/spark/keras/remote.py:136-138]()
- Model bytes are decoded from base64
- Loaded using `hvd.load_model()` with custom objects support
- Enables model to be reconstructed on worker processes

**GPU Pinning** [horovod/spark/keras/remote.py:122-127]()
- If `use_gpu=True`, pins process to assigned GPU
- Uses `_get_assigned_gpu_or_local_rank()` to determine GPU ID
- Configures TensorFlow memory growth to avoid OOM

**Learning Rate Scaling** [horovod/spark/keras/remote.py:141-142]()
- Base learning rate is multiplied by `hvd.size()`
- Compensates for larger effective batch size across workers
- Critical for maintaining convergence properties

**Horovod Callbacks** [horovod/spark/keras/remote.py:153-163]()
- `BroadcastGlobalVariablesCallback`: Synchronizes initial weights from rank 0
- `MetricAverageCallback`: Averages metrics (loss, accuracy) across all workers
- User-provided callbacks are included in the callback list

**Data Module Integration** [horovod/spark/keras/remote.py:230-263]()
- DataModule created with training configuration
- Provides `train_data()` and `val_data()` as TensorFlow Datasets
- Handles sharding across workers (each sees `1/hvd.size()` of data)

**Checkpointing Strategy** [horovod/spark/keras/remote.py:170-203]()
- Only rank 0 saves checkpoints to avoid race conditions
- Checkpoint file saved to local output directory
- If `remote_store.saving_runs` is True, syncs to remote store after each epoch
- TensorBoard logs also saved and synced

**Sources:** [horovod/spark/keras/remote.py:35-292](), [horovod/spark/keras/remote.py:295-330]()

---

## Data Loading with DataModule

```mermaid
graph LR
    subgraph "DataModule Interface"
        Init["__init__()<br/>Configuration"]
        TrainData["train_data()<br/>Returns TF Dataset"]
        ValData["val_data()<br/>Returns TF Dataset"]
        Context["__enter__/__exit__<br/>Context Manager"]
    end
    
    subgraph "Petastorm Implementation"
        MakeReader["make_reader()<br/>Petastorm Reader"]
        MakeDataset["make_petastorm_dataset()<br/>TF Dataset"]
        Transform["map(prep_data_fn)<br/>Feature Preparation"]
    end
    
    subgraph "NVTabular Implementation"
        NVTLoader["IterDataLoader<br/>NVTabular Loader"]
        DLCollar["DLDataLoader<br/>TF Compatible"]
        NVTTransform["Batch Transform"]
    end
    
    subgraph "Dataset Operations"
        Unbatch["unbatch()"]
        Repeat["repeat(1000000000)<br/>Infinite Iterator"]
        Batch["batch(batch_size)"]
        Prefetch["prefetch(buffer_size)"]
    end
    
    Init --> TrainData
    Init --> ValData
    
    TrainData --> MakeReader
    TrainData --> NVTLoader
    
    MakeReader --> MakeDataset
    MakeDataset --> Unbatch
    
    Unbatch --> Repeat
    Repeat --> Batch
    Batch --> Transform
    Transform --> Prefetch
    
    NVTLoader --> DLCollar
    DLCollar --> NVTTransform
    NVTTransform --> Prefetch
```

**Diagram: DataModule Architecture**

The `data_module` parameter allows pluggable data loading strategies:

### PetastormDataModule (Default)
[horovod/spark/keras/datamodule.py:1-100]()

- Reads Parquet files using Petastorm
- Provides parallel data loading with configurable worker processes
- Supports custom transformation functions
- Features:
  - `reader_pool_type`: 'thread', 'process', or 'dummy'
  - `train_reader_num_workers`: Number of parallel readers
  - `shuffle`: Controls data shuffling
  - `inmemory_cache_all`: Caches data in memory

### NVTabularDataModule
[horovod/spark/keras/datamodule.py:100-200]()

- Optimized for NVIDIA GPUs with NVTabular library
- Efficient loading of tabular data with categorical/continuous features
- Leverages GPU memory for faster data preprocessing
- Requires `categorical_cols` and `continuous_cols` to be specified

### Data Preparation Pipeline
[horovod/spark/keras/util.py:51-97]()

The `TFKerasUtil.make_dataset_fn()` creates a dataset preparation function:

1. **Petastorm Reader**: Creates reader for Parquet files
2. **Unbatch**: Converts Petastorm batches to individual samples
3. **Cache**: Optionally caches data in memory
4. **Repeat**: Creates infinite iterator for unequal sample counts across workers
5. **Reshape**: Handles sparse vector decompression if needed
6. **Batch**: Re-batches to desired batch size
7. **Transform**: Applies `prep_data_fn` to prepare inputs/labels
8. **Prefetch**: Prefetches batches for performance

**Sources:** [horovod/spark/keras/util.py:38-97](), [horovod/spark/keras/remote.py:230-263]()

---

## Model and Optimizer Management

### Model Serialization

```mermaid
graph LR
    subgraph "Serialization (Driver)"
        KerasModel["tf.keras.Model"]
        SaveModel["keras.models.save_model()<br/>to BytesIO"]
        H5Format["HDF5 Format<br/>(in memory)"]
        Base64["codec.dumps_base64()<br/>Encode"]
    end
    
    subgraph "Transmission"
        SerializedBytes["Base64 String"]
    end
    
    subgraph "Deserialization (Worker)"
        Decode["codec.loads_base64()<br/>Decode"]
        H5Load["h5py.File(BytesIO)"]
        LoadModel["hvd.load_model()<br/>with custom_objects"]
        RestoredModel["Restored Model"]
    end
    
    KerasModel --> SaveModel
    SaveModel --> H5Format
    H5Format --> Base64
    Base64 --> SerializedBytes
    
    SerializedBytes --> Decode
    Decode --> H5Load
    H5Load --> LoadModel
    LoadModel --> RestoredModel
```

**Diagram: Model Serialization Flow**

**Serialization** [horovod/spark/keras/util.py:131-139]()
- Model saved to in-memory HDF5 format using `h5py`
- Binary data encoded in base64 for safe transmission
- Custom objects dictionary is serialized separately

**Deserialization** [horovod/spark/keras/remote.py:295-302]()
- Base64 string decoded to bytes
- Loaded from HDF5 format with `hvd.load_model()`
- Custom objects scope applied for proper reconstruction

### Optimizer Handling

The optimizer requires special handling due to internal state:

**On Driver** [horovod/spark/keras/estimator.py:323-344]()
1. Optimizer instantiated with model parameters
2. Model compiled with optimizer and loss
3. Both model and optimizer state serialized together

**On Worker** [horovod/spark/keras/remote.py:165-177]()
1. Optimizer re-instantiated (cannot be directly serialized)
2. Learning rate scaled: `lr *= hvd.size()`
3. State loaded from checkpoint if resuming training
4. Wrapped with `hvd.DistributedOptimizer`

**Checkpoint Save** [horovod/spark/keras/remote.py:212-222]()
- Before saving, optimizer learning rate is scaled back down
- Ensures checkpoint is independent of worker count
- Allows resuming with different number of workers

**Sources:** [horovod/spark/keras/util.py:122-139](), [horovod/spark/keras/remote.py:295-302](), [horovod/spark/keras/estimator.py:323-344]()

---

## Integration with Horovod

### DistributedOptimizer Wrapping

The optimizer is wrapped to enable gradient synchronization:

```python
# Simplified from remote.py:141-163
k.backend.set_value(model.optimizer.lr, scaled_lr)

# Horovod callbacks for synchronization
callbacks = [
    hvd.callbacks.BroadcastGlobalVariablesCallback(root_rank=0),
    hvd.callbacks.MetricAverageCallback(),
]
```

**BroadcastGlobalVariablesCallback** [horovod/_keras/__init__.py:36-46]()
- Ensures all workers start with identical model weights
- Broadcasts variables from rank 0 after model construction
- Critical for consistent initialization

**MetricAverageCallback** [horovod/_keras/callbacks.py:1-50]()
- Averages loss and metrics across all workers at epoch end
- Provides accurate global metrics for logging
- Uses Horovod allreduce operations

### Gradient Synchronization

Horovod automatically synchronizes gradients during backpropagation:

1. Each worker computes gradients on its local batch
2. Gradients are allreduced across all workers (average or sum)
3. Optimizer applies the averaged gradients to model parameters
4. All workers maintain identical model weights

This process is transparent to the user - the `DistributedOptimizer` handles all communication.

**Sources:** [horovod/spark/keras/remote.py:141-163](), [horovod/tensorflow/keras/__init__.py:49-142]()

---

## Checkpointing and Fault Tolerance

### Checkpoint Management

```mermaid
graph TB
    subgraph "Checkpoint Save (Rank 0)"
        EpochEnd["on_epoch_end()"]
        MoveCPU["model.cpu()"]
        UnscaleLR["Unscale Learning Rate<br/>lr /= hvd.size()"]
        SaveState["torch.save() or<br/>model.save()"]
        MoveGPU["model.cuda()"]
    end
    
    subgraph "Store Sync"
        LocalDir["Local Output Dir<br/>checkpoint_filename"]
        RemoteSync["remote_store.sync()<br/>Upload to HDFS/S3"]
    end
    
    subgraph "Resume Training"
        CheckExists["store.exists(checkpoint_path)"]
        LoadCkpt["Load Checkpoint<br/>model.load_weights()"]
        RestoreState["Restore Optimizer State"]
        ContinueTrain["Continue Training"]
    end
    
    EpochEnd --> MoveCPU
    MoveCPU --> UnscaleLR
    UnscaleLR --> SaveState
    SaveState --> MoveGPU
    
    SaveState --> LocalDir
    LocalDir --> RemoteSync
    
    CheckExists -->|"exists"| LoadCkpt
    CheckExists -->|"not exists"| ContinueTrain
    LoadCkpt --> RestoreState
    RestoreState --> ContinueTrain
```

**Diagram: Checkpointing Flow**

### Checkpoint Format

Checkpoints include:
- Model architecture and weights
- Optimizer state (learning rates, momentum, etc.)
- Training epoch number
- Optional custom state

**Checkpoint Location** [horovod/spark/keras/estimator.py:287-291]()
- Stored in `run_output_dir/checkpoint_filename`
- Default filename: `checkpoint.h5` or `checkpoint/` (TF 2.0 SavedModel)
- Local directory synced to remote Store periodically

### Resume Training

**Checkpoint Detection** [horovod/spark/keras/estimator.py:287-290]()
```python
if self._has_checkpoint(run_id):
    serialized_model = self._load_model_from_checkpoint(run_id)
else:
    serialized_model = self._compile_model(keras_utils)
```

If a checkpoint exists for the given `run_id`, training resumes from that checkpoint. Otherwise, training starts from scratch with random initialization.

**Learning Rate Adjustment**
When resuming, the learning rate must be re-scaled for the current number of workers, enabling elasticity (training with different worker counts).

**Sources:** [horovod/spark/keras/estimator.py:287-291](), [horovod/spark/keras/remote.py:212-223](), [horovod/spark/keras/remote.py:168-177]()

---

## KerasModel Output

The `KerasModel` class wraps the trained model for inference:

```mermaid
graph LR
    subgraph "KerasModel Class"
        Model["Trained Keras Model"]
        Transform["transform(df)<br/>Batch Prediction"]
        GetModel["getModel()<br/>Returns Keras Model"]
        SetOutput["setOutputCols()<br/>Configure Output"]
    end
    
    subgraph "Inference Pipeline"
        InputDF["Input DataFrame"]
        Predict["model.predict()<br/>UDF"]
        OutputDF["DataFrame with Predictions"]
    end
    
    Model --> GetModel
    Model --> Transform
    
    Transform --> InputDF
    InputDF --> Predict
    Predict --> OutputDF
    
    SetOutput --> Transform
```

**Diagram: KerasModel Inference**

### Key Methods

**`transform(dataframe)`** [horovod/spark/keras/estimator.py:360-420]()
- Applies trained model to DataFrame for batch inference
- Uses Spark UDFs to distribute prediction across executors
- Supports multi-output models

**`getModel()`** [horovod/spark/keras/estimator.py:350-355]()
- Returns the underlying `tf.keras.Model` object
- Allows direct use of Keras API for predictions or further training

**`setOutputCols(cols)`** [horovod/spark/keras/estimator.py:348-349]()
- Configures output column names in transformed DataFrame
- Useful for multi-output models

**Sources:** [horovod/spark/keras/estimator.py:330-420]()

---

## Usage Example

```python
# Create Keras model
model = tf.keras.Sequential([
    tf.keras.layers.Dense(64, activation='relu', input_shape=(10,)),
    tf.keras.layers.Dense(32, activation='relu'),
    tf.keras.layers.Dense(1, activation='sigmoid')
])

# Configure optimizer and loss
optimizer = tf.keras.optimizers.Adam(lr=0.001)
loss = 'binary_crossentropy'

# Create KerasEstimator
from horovod.spark.keras import KerasEstimator

estimator = KerasEstimator(
    num_proc=4,                          # 4 Horovod workers
    model=model,
    optimizer=optimizer,
    loss=loss,
    metrics=['accuracy'],
    feature_cols=['features'],           # Feature column name
    label_cols=['label'],                # Label column name
    batch_size=32,
    epochs=10,
    verbose=1,
    store=store,                         # Store for checkpoints
    validation=0.2                       # 20% validation split
)

# Train on Spark DataFrame
keras_model = estimator.fit(train_df)

# Use for inference
predictions_df = keras_model.transform(test_df)

# Access underlying Keras model
trained_model = keras_model.getModel()
```

**Key Configuration Points:**
1. **`num_proc`**: Number of workers for distributed training
2. **`feature_cols`/`label_cols`**: Column name mappings
3. **`store`**: Storage backend for checkpoints and intermediate data
4. **`validation`**: Float for split ratio or string for validation column name
5. **`batch_size`**: Per-worker batch size (effective batch = batch_size * num_proc)

**Sources:** [test/integration/test_spark_keras.py:93-128]()

---

## Advanced Features

### Custom Callbacks

Users can provide custom Keras callbacks:

```python
callbacks = [
    tf.keras.callbacks.EarlyStopping(patience=3),
    tf.keras.callbacks.ReduceLROnPlateau(factor=0.5)
]

estimator = KerasEstimator(
    ...,
    callbacks=callbacks
)
```

Callbacks are executed on all workers. Some callbacks (like ModelCheckpoint) should only execute on rank 0 to avoid race conditions.

**Sources:** [horovod/spark/keras/remote.py:148-203]()

### Custom Objects

For models with custom layers or loss functions:

```python
custom_objects = {
    'CustomLayer': CustomLayer,
    'custom_loss': custom_loss_function
}

estimator = KerasEstimator(
    ...,
    custom_objects=custom_objects
)
```

Custom objects are serialized and deserialized with the model.

**Sources:** [horovod/spark/keras/estimator.py:238-242](), [horovod/spark/keras/estimator.py:52-88]()

### Transformation Functions

Apply custom transformations to batches during training:

```python
def transform_fn(batch):
    # Custom data augmentation
    batch['features'] = augment(batch['features'])
    return batch

estimator = KerasEstimator(
    ...,
    transformation_fn=transform_fn
)
```

Transformations are applied after batching in the data pipeline.

**Sources:** [horovod/spark/keras/remote.py:87-88](), [horovod/spark/keras/util.py:64-96]()

### NVTabular Data Loading

For GPU-accelerated tabular data:

```python
from horovod.spark.keras.datamodule import NVTabularDataModule

estimator = KerasEstimator(
    data_module=NVTabularDataModule,
    continuous_cols=['feature1', 'feature2'],
    categorical_cols=['category1'],
    ...,
    use_gpu=True
)
```

NVTabular provides optimized GPU-based data loading for large-scale tabular datasets.

**Sources:** [test/integration/test_spark_keras.py:130-166](), [horovod/spark/keras/datamodule.py]()

---

## Comparison with TorchEstimator

| Feature | KerasEstimator | TorchEstimator |
|---------|---------------|----------------|
| Framework | TensorFlow/Keras | PyTorch |
| Model Format | HDF5 or SavedModel | PyTorch state dict |
| Optimizer Handling | Compiled with model | Separate optimizer class |
| Data API | `tf.data.Dataset` | `torch.utils.data.DataLoader` |
| Callbacks | Keras callbacks | Custom callback hooks |
| Custom Training Loop | Limited (via callbacks) | Full control via `train_minibatch_fn` |
| GPU Memory | TF memory growth config | Direct CUDA control |

Both estimators share the same underlying Spark and Horovod infrastructure but differ in framework-specific implementations.

For PyTorch-based training, see [PyTorch Estimator](#6.3).

**Sources:** [horovod/spark/keras/estimator.py:98-165](), [horovod/spark/torch/estimator.py:94-162]()

---

## Performance Considerations

### Batch Size Tuning

The effective batch size is `batch_size * num_proc`:
- Larger effective batch sizes can improve throughput
- May require learning rate scaling: `lr *= num_proc`
- Too large can hurt convergence

### Data Loading Optimization

**Petastorm Configuration:**
- `train_reader_num_workers`: More workers = faster loading (more memory)
- `reader_pool_type`: 'thread' (default) vs 'process' (better for CPU-heavy transforms)
- `inmemory_cache_all`: Cache entire dataset in memory if it fits

**Prefetching:**
- `tensorflow_dataset_prefetch_buffer_size`: Controls TF dataset prefetch buffer
- Default uses TF's AUTOTUNE for automatic optimization

### Partitioning Strategy

**`partitions_per_process`** controls Parquet partitioning:
- More partitions = better parallelism during data prep
- Default: 10 partitions per worker
- Adjust based on dataset size and worker count

### Gradient Compression

```python
estimator = KerasEstimator(
    ...,
    gradient_compression=Compression.fp16  # FP16 compression
)
```

Reduces communication overhead at the cost of some accuracy.

**Sources:** [horovod/spark/common/params.py:40-46](), [horovod/spark/keras/remote.py:64-67]()

---

## Serialization and Persistence

### Saving Estimator

```python
# Save estimator configuration
estimator.write().overwrite().save('/path/to/estimator')

# Load estimator
loaded_estimator = KerasEstimator.read().load('/path/to/estimator')
```

**Serialization Process** [horovod/spark/keras/estimator.py:39-88]()
1. Parameters extracted using PySpark ML Params API
2. Model and optimizer serialized separately
3. Metadata saved as JSON with base64-encoded values
4. Custom serializer (`_serialize_param_value`) handles Keras-specific types

### Saving Model

```python
# Save trained model
keras_model.write().overwrite().save('/path/to/model')

# Load model
loaded_model = KerasModel.read().load('/path/to/model')
```

The underlying Keras model is saved in native format (HDF5 or SavedModel).

**Sources:** [horovod/spark/keras/estimator.py:39-96](), [horovod/spark/common/serialization.py:1-100]()

---

## Error Handling and Debugging

### Common Issues

**Import Errors:**
- Ensure TensorFlow is installed with correct version
- Check `HOROVOD_WITH_TENSORFLOW` was set during build

**GPU Errors:**
- Set `use_gpu=False` for CPU-only training
- Verify GPU availability on Spark executors
- Check CUDA/cuDNN versions match TensorFlow requirements

**Data Shape Mismatches:**
- Verify `input_shapes` parameter matches model inputs
- Check feature column data types in DataFrame
- Use `label_shapes` for multi-dimensional labels

**Memory Issues:**
- Reduce `batch_size` or `train_reader_num_workers`
- Disable `inmemory_cache_all`
- Lower `partitions_per_process`

### Verbose Logging

```python
estimator = KerasEstimator(
    ...,
    verbose=2  # 0=silent, 1=progress bar, 2=one line per epoch
)
```

Set `verbose=2` for detailed per-epoch logging on rank 0.

### Debugging Mode

For debugging serialization or worker issues:
```python
import os
os.environ['HOROVOD_LOG_LEVEL'] = 'debug'
```

This enables detailed Horovod communication logs.

**Sources:** [horovod/spark/keras/estimator.py:98-165](), [horovod/spark/keras/remote.py:118-146]()

---

## Summary

The `KerasEstimator` provides a high-level, Spark-native API for distributed Keras training:

- **Seamless Integration**: Works with Spark DataFrames and ML Pipelines
- **Distributed Training**: Leverages Horovod for efficient gradient synchronization
- **Flexible Data Loading**: Supports Petastorm and NVTabular with various configurations
- **Fault Tolerance**: Checkpoint-based recovery for long-running training jobs
- **GPU Support**: Automatic GPU allocation and memory management
- **Production-Ready**: Model persistence and inference via Spark transformations

For lower-level control or custom training loops, see [Spark Run API](#6.5). For PyTorch models, see [PyTorch Estimator](#6.3).

**Sources:** [horovod/spark/keras/estimator.py:1-420](), [horovod/spark/keras/remote.py:1-352]()

---

# Page: PyTorch Estimator

# PyTorch Estimator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [horovod/spark/common/params.py](horovod/spark/common/params.py)
- [horovod/spark/keras/estimator.py](horovod/spark/keras/estimator.py)
- [horovod/spark/keras/remote.py](horovod/spark/keras/remote.py)
- [horovod/spark/keras/util.py](horovod/spark/keras/util.py)
- [horovod/spark/torch/estimator.py](horovod/spark/torch/estimator.py)
- [horovod/spark/torch/remote.py](horovod/spark/torch/remote.py)
- [test/integration/test_spark_keras.py](test/integration/test_spark_keras.py)
- [test/integration/test_spark_torch.py](test/integration/test_spark_torch.py)

</details>



The **PyTorch Estimator** provides a high-level API for distributed PyTorch model training on Apache Spark DataFrames using Horovod. It enables data scientists to train PyTorch models at scale without writing distributed training boilerplate code.

For Keras/TensorFlow model training on Spark, see [Keras Estimator](#6.2). For PyTorch Lightning integration, see [PyTorch Lightning Estimator](#6.4). For lower-level control over training execution, see [Spark Run API](#6.5).

---

## Overview

The PyTorch Estimator implements Spark's `Estimator` pattern, providing `fit()` and `transform()` methods for training and inference. It coordinates distributed training across Spark executors using Horovod's data-parallel training approach.

### Component Architecture

```mermaid
graph TB
    subgraph "Driver Node"
        USER["User Code"]
        ESTIMATOR["TorchEstimator"]
        BACKEND["SparkBackend"]
        STORE["Store<br/>(Local/HDFS/S3)"]
    end
    
    subgraph "Spark Executors"
        EXEC1["Executor 1"]
        EXEC2["Executor 2"]
        EXEC3["Executor N"]
        
        subgraph "Executor 1 Process"
            RT1["RemoteTrainer"]
            HVD1["hvd.init()"]
            MODEL1["PyTorch Model"]
            DATA1["DataModule"]
        end
    end
    
    subgraph "Storage"
        PARQUET["Parquet Files<br/>train_data_path<br/>val_data_path"]
        CKPT["Checkpoints<br/>checkpoint_filename"]
    end
    
    USER --> ESTIMATOR
    ESTIMATOR --> BACKEND
    ESTIMATOR --> STORE
    BACKEND --> EXEC1
    BACKEND --> EXEC2
    BACKEND --> EXEC3
    EXEC1 --> RT1
    RT1 --> HVD1
    RT1 --> MODEL1
    RT1 --> DATA1
    DATA1 --> PARQUET
    RT1 --> CKPT
    STORE --> PARQUET
    STORE --> CKPT
```

**Sources:** [horovod/spark/torch/estimator.py:94-353](), [horovod/spark/torch/remote.py:38-418]()

---

## TorchEstimator Class

The `TorchEstimator` class is defined in [horovod/spark/torch/estimator.py:94-353]() and extends `HorovodEstimator`.

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `torch.nn.Module` | Required | PyTorch model to train |
| `optimizer` | `torch.optim.Optimizer` | Required | PyTorch optimizer instance |
| `loss` | Callable or List | Required | Loss function(s) for training |
| `loss_constructors` | List[Callable] | `None` | Functions that construct loss(es) with access to local variables |
| `input_shapes` | List[List[int]] | Required | Shape of each input tensor (e.g., `[[2]]` for 2D input) |
| `feature_cols` | List[str] | Required | DataFrame column names for features |
| `label_cols` | List[str] | Required | DataFrame column names for labels |
| `batch_size` | int | 32 | Training batch size per worker |
| `epochs` | int | 1 | Number of training epochs |
| `num_proc` | int | `None` | Number of Horovod processes (defaults to `spark.default.parallelism`) |
| `store` | `Store` | Required | Storage abstraction for data and checkpoints |
| `backward_passes_per_step` | int | 1 | Gradient accumulation steps before `hvd.allreduce` |
| `validation` | str or float | `None` | Validation column name or split ratio |
| `random_seed` | int | `None` | Random seed for reproducibility |
| `use_gpu` | bool | `True` | Whether to use GPU if available |

**Sources:** [horovod/spark/torch/estimator.py:94-229](), [horovod/spark/common/params.py:25-191]()

### Parameter Relationships

```mermaid
graph LR
    LOSS["loss parameter"]
    LOSS_CONST["loss_constructors parameter"]
    BOTH["Cannot specify both"]
    
    LOSS -.-> BOTH
    LOSS_CONST -.-> BOTH
    
    INPUT["input_shapes"]
    FEAT["feature_cols"]
    MUST_MATCH["Must have matching lengths"]
    
    INPUT -.-> MUST_MATCH
    FEAT -.-> MUST_MATCH
    
    LABEL["label_cols"]
    OUTPUT["Model outputs"]
    MATCH2["Must match in count"]
    
    LABEL -.-> MATCH2
    OUTPUT -.-> MATCH2
```

**Sources:** [horovod/spark/torch/estimator.py:223-228](), [horovod/spark/torch/estimator.py:271-276]()

### Basic Usage Example

```python
from horovod.spark.torch import TorchEstimator
import torch
import torch.nn as nn

# Define model
model = nn.Sequential(
    nn.Linear(2, 8),
    nn.Tanh(),
    nn.Linear(8, 1),
    nn.Sigmoid()
)

# Define optimizer
optimizer = torch.optim.SGD(model.parameters(), lr=0.1)

# Create estimator
estimator = TorchEstimator(
    model=model,
    optimizer=optimizer,
    loss=nn.BCELoss(),
    input_shapes=[[2]],
    feature_cols=['features'],
    label_cols=['y'],
    batch_size=32,
    epochs=10,
    num_proc=4,
    store=store
)

# Train on DataFrame
torch_model = estimator.fit(df)
```

**Sources:** [test/integration/test_spark_torch.py:78-108]()

---

## Training Workflow

The training workflow involves multiple stages from DataFrame to trained model.

### High-Level Training Flow

```mermaid
sequenceDiagram
    participant User
    participant TorchEstimator
    participant SparkBackend
    participant Store
    participant RemoteTrainer
    participant HorovodWorker
    
    User->>TorchEstimator: fit(dataframe)
    TorchEstimator->>TorchEstimator: _check_params(metadata)
    TorchEstimator->>TorchEstimator: serialize model & optimizer
    TorchEstimator->>Store: check for checkpoint
    alt Checkpoint exists
        Store-->>TorchEstimator: last_checkpoint_state
    end
    TorchEstimator->>RemoteTrainer: create trainer function
    TorchEstimator->>SparkBackend: run(trainer, args)
    SparkBackend->>RemoteTrainer: execute on executors
    RemoteTrainer->>HorovodWorker: hvd.init()
    RemoteTrainer->>HorovodWorker: broadcast parameters
    RemoteTrainer->>HorovodWorker: training loop
    loop Each Epoch
        HorovodWorker->>HorovodWorker: train batches
        HorovodWorker->>Store: save checkpoint
    end
    RemoteTrainer-->>SparkBackend: history + checkpoint
    SparkBackend-->>TorchEstimator: run_results
    TorchEstimator->>TorchEstimator: _create_model()
    TorchEstimator-->>User: TorchModel
```

**Sources:** [horovod/spark/torch/estimator.py:278-309](), [horovod/spark/torch/remote.py:107-418]()

### Key Training Steps

1. **Parameter Validation**: `_check_params()` validates metadata compatibility at [horovod/spark/torch/estimator.py:271-276]()

2. **Model Serialization**: The model is serialized using `serialize_fn()` at [horovod/spark/torch/estimator.py:292]()

3. **Optimizer State Preparation**: Optimizer state is combined with model state at [horovod/spark/torch/estimator.py:299-302]()

4. **Checkpoint Loading**: If resuming, checkpoint is loaded via `_load_checkpoint()` at [horovod/spark/torch/estimator.py:311-322]()

5. **Remote Execution**: `RemoteTrainer` function is created and executed via backend at [horovod/spark/torch/estimator.py:304-308]()

**Sources:** [horovod/spark/torch/estimator.py:278-309]()

---

## RemoteTrainer Execution

The `RemoteTrainer` function (defined at [horovod/spark/torch/remote.py:38-418]()) executes on each Spark executor and orchestrates the distributed training process.

### RemoteTrainer Architecture

```mermaid
graph TB
    subgraph "RemoteTrainer Function Scope"
        PARAMS["Extract Estimator Parameters<br/>data_module, gradient_compression<br/>input_shapes, label_shapes, etc."]
        TRAIN_FN["train() Inner Function"]
    end
    
    subgraph "train() Function Execution"
        INIT["Horovod Initialization<br/>hvd.init()"]
        DESER["Deserialize Model & Optimizer"]
        GPU_SETUP["GPU Setup<br/>torch.cuda.set_device()"]
        BROADCAST["Broadcast Parameters<br/>hvd.broadcast_parameters()<br/>hvd.broadcast_optimizer_state()"]
        DIST_OPT["Wrap with DistributedOptimizer"]
        DATA_LOAD["Initialize DataModule<br/>train_data(), val_data()"]
        TRAIN_LOOP["Training Loop<br/>_train(), _validate()"]
        CHECKPOINT["Save Checkpoint<br/>save_checkpoint()"]
    end
    
    PARAMS --> TRAIN_FN
    TRAIN_FN --> INIT
    INIT --> DESER
    DESER --> GPU_SETUP
    GPU_SETUP --> BROADCAST
    BROADCAST --> DIST_OPT
    DIST_OPT --> DATA_LOAD
    DATA_LOAD --> TRAIN_LOOP
    TRAIN_LOOP --> CHECKPOINT
```

**Sources:** [horovod/spark/torch/remote.py:38-418]()

### Key Remote Training Components

#### 1. Horovod Initialization

```python
# Occurs at line 130 in remote.py
hvd.init()

# Check device consistency across ranks (lines 148-150)
cuda_avail_list = hvd.allgather_object(cuda_available, name='device type')
if cuda_avail_list.count(cuda_available) != hvd.size():
    raise RuntimeError("All ranks don't have same device type!")
```

**Sources:** [horovod/spark/torch/remote.py:129-150]()

#### 2. Learning Rate Scaling

The optimizer learning rate is scaled by `hvd.size()` at initialization (lines 173-175) and unscaled when saving checkpoints using `get_optimizer_with_unscaled_lr()` at [horovod/spark/torch/remote.py:437-448]().

**Sources:** [horovod/spark/torch/remote.py:173-175](), [horovod/spark/torch/remote.py:214-215]()

#### 3. Distributed Optimizer Wrapping

```python
# Lines 183-190
dist_optimizer_args = dict(
    optimizer=optimizer,
    named_parameters=model.named_parameters()
)
if gradient_compression:
    dist_optimizer_args['compression'] = gradient_compression
dist_optimizer_args['backward_passes_per_step'] = backward_passes_per_step
optimizer = hvd.DistributedOptimizer(**dist_optimizer_args)
```

**Sources:** [horovod/spark/torch/remote.py:183-190]()

#### 4. Training Loop Structure

The training loop at [horovod/spark/torch/remote.py:336-354]() executes these steps per batch:

| Step | Function | Description |
|------|----------|-------------|
| Prepare Batch | `prepare_batch()` | Converts row to tensors, moves to GPU |
| Forward Pass | `train_minibatch()` | Computes outputs and loss |
| Backward Pass | `loss.backward()` | Computes gradients |
| Gradient Accumulation | Check `batch_idx % backward_passes_per_step` | Only calls `optimizer.step()` periodically |
| Update Metrics | `update_metrics()` | Tracks training metrics |
| Synchronize | `optimizer.step()` | Calls `hvd.allreduce` on gradients |

**Sources:** [horovod/spark/torch/remote.py:336-354](), [horovod/spark/torch/remote.py:421-434]()

### Gradient Accumulation

The `backward_passes_per_step` parameter enables gradient accumulation, allowing multiple mini-batch gradients to be accumulated before calling `hvd.allreduce`:

```mermaid
graph LR
    B0["Batch 0<br/>loss.backward()"]
    B1["Batch 1<br/>loss.backward()"]
    B2["Batch 2<br/>loss.backward()"]
    STEP["optimizer.step()<br/>hvd.allreduce"]
    
    B0 --> B1
    B1 --> B2
    B2 --> STEP
    
    style STEP fill:#f9f9f9
```

The implementation at [horovod/spark/torch/remote.py:422-426]() zeros gradients every `backward_passes_per_step` batches and divides loss by this factor at [horovod/spark/torch/remote.py:430-431]().

**Sources:** [horovod/spark/torch/remote.py:421-434]()

---

## Data Handling

### DataModule Integration

The estimator supports pluggable data loading through the `data_module` parameter. The default is `PetastormDataModule` (set at [horovod/spark/torch/estimator.py:215]()), but NVTabular is also supported.

```mermaid
graph TB
    ESTIMATOR["TorchEstimator<br/>data_module parameter"]
    PETASTORM["PetastormDataModule<br/>(default)"]
    NVTABULAR["NVTabularDataModule<br/>(optional)"]
    
    ESTIMATOR --> PETASTORM
    ESTIMATOR -.-> NVTABULAR
    
    subgraph "DataModule Interface"
        INIT["__init__(kwargs)"]
        TRAIN["train_data()"]
        VAL["val_data()"]
    end
    
    PETASTORM --> INIT
    NVTABULAR --> INIT
    INIT --> TRAIN
    INIT --> VAL
```

**Sources:** [horovod/spark/torch/estimator.py:215](), [horovod/spark/torch/datamodule.py:1-200]()

### Input Shape Configuration

Input shapes must be specified in the `input_shapes` parameter. Each shape corresponds to a feature column:

| Feature Column | Input Shape | Interpretation |
|----------------|-------------|----------------|
| `['features']` | `[[2]]` | 1D tensor with 2 elements |
| `['image']` | `[[3, 224, 224]]` | 3-channel 224x224 image |
| `['feat1', 'feat2']` | `[[10], [5]]` | Two inputs: 10-dim and 5-dim vectors |

The shapes are used during batch preparation at [horovod/spark/torch/remote.py:266-268]() to reshape tensors correctly.

**Sources:** [horovod/spark/torch/remote.py:266-268](), [horovod/spark/torch/estimator.py:243-247]()

### Batch Preparation Pipeline

```mermaid
graph LR
    ROW["DataFrame Row"]
    EXTRACT["Extract Columns<br/>prepare_batch()"]
    RESHAPE["Reshape by input_shapes"]
    SPARSE["Handle Sparse Data<br/>prepare_np_data()"]
    GPU["Move to GPU<br/>.cuda()"]
    MODEL["Model Forward Pass"]
    
    ROW --> EXTRACT
    EXTRACT --> RESHAPE
    RESHAPE --> SPARSE
    SPARSE --> GPU
    GPU --> MODEL
```

The `prepare_batch()` function at [horovod/spark/torch/remote.py:262-292]() handles:
- Extracting features and labels from rows
- Reshaping according to `input_shapes`
- Converting sparse vectors to dense (via `prepare_np_data()` at [horovod/spark/torch/remote.py:485-500]())
- Moving tensors to GPU if available
- Handling sample weights

**Sources:** [horovod/spark/torch/remote.py:262-292](), [horovod/spark/torch/remote.py:485-500]()

---

## TorchModel Class

After training, `TorchEstimator.fit()` returns a `TorchModel` instance (defined at [horovod/spark/torch/estimator.py:355-532]()).

### TorchModel Components

```mermaid
graph TB
    TORCH_MODEL["TorchModel"]
    
    subgraph "Stored Components"
        MODEL["PyTorch Model<br/>torch.nn.Module"]
        OPTIMIZER["Optimizer State<br/>torch.optim state_dict"]
        HISTORY["Training History<br/>List of epoch metrics"]
        METADATA["DataFrame Metadata<br/>column types & shapes"]
    end
    
    subgraph "Methods"
        GET_MODEL["getModel()"]
        GET_OPT["getOptimizer()"]
        TRANSFORM["transform(df)"]
    end
    
    TORCH_MODEL --> MODEL
    TORCH_MODEL --> OPTIMIZER
    TORCH_MODEL --> HISTORY
    TORCH_MODEL --> METADATA
    
    TORCH_MODEL --> GET_MODEL
    TORCH_MODEL --> GET_OPT
    TORCH_MODEL --> TRANSFORM
```

**Sources:** [horovod/spark/torch/estimator.py:355-532]()

### Transform for Inference

The `transform()` method at [horovod/spark/torch/estimator.py:439-532]() applies the trained model to a DataFrame for batch prediction:

```python
# Example usage
predictions_df = torch_model.transform(test_df)
```

The transformation process:
1. Serializes the model for distribution to executors
2. Uses `mapPartitions()` to apply predictions partition-wise
3. Deserializes model on each executor
4. Processes rows through the `predict()` function at [horovod/spark/torch/estimator.py:457-505]()
5. Returns DataFrame with original columns plus output columns

**Sources:** [horovod/spark/torch/estimator.py:439-532]()

### Output Schema Inference

Output columns are automatically named as `{label_col}__output`. The schema is inferred at [horovod/spark/torch/estimator.py:516-526]():
- Scalar outputs map to the label column data type
- Vector outputs (multi-class) map to `VectorUDT`

**Sources:** [horovod/spark/torch/estimator.py:516-526]()

---

## Checkpointing

Checkpointing enables fault tolerance and training resumption.

### Checkpoint Structure

```mermaid
graph TB
    CHECKPOINT["Checkpoint File<br/>checkpoint.pth"]
    
    subgraph "Checkpoint Contents"
        MODEL_STATE["'model': model.state_dict()"]
        OPT_STATE["'optimizer': optimizer.state_dict()<br/>(with unscaled learning rate)"]
    end
    
    CHECKPOINT --> MODEL_STATE
    CHECKPOINT --> OPT_STATE
    
    STORE["Store Path<br/>get_checkpoint_path(run_id)"]
    STORE --> CHECKPOINT
```

**Sources:** [horovod/spark/torch/remote.py:212-222]()

### Checkpoint Saving

Checkpoints are saved by rank 0 only at the end of each epoch:

```python
# Lines 405-409 in remote.py
if hvd.rank() == 0:
    save_checkpoint()
    if remote_store.saving_runs:
        remote_store.sync(run_output_dir)
```

The `save_checkpoint()` function (lines 212-222):
1. Moves model to CPU
2. Scales down learning rate by `hvd.size()`
3. Saves model and optimizer state to `ckpt_file`
4. Moves model back to GPU

**Sources:** [horovod/spark/torch/remote.py:212-222](), [horovod/spark/torch/remote.py:405-409]()

### Checkpoint Loading

When resuming training, checkpoints are loaded via `_load_checkpoint()` at [horovod/spark/torch/estimator.py:311-322]():

```python
if self._has_checkpoint(run_id):
    last_checkpoint_state = self._load_checkpoint(run_id)
```

The checkpoint state is passed to `RemoteTrainer` and loaded at [horovod/spark/torch/remote.py:168-170]():

```python
if last_checkpoint_state is not None:
    model.load_state_dict(last_checkpoint_state['model'])
    optimizer.load_state_dict(last_checkpoint_state['optimizer'])
```

**Sources:** [horovod/spark/torch/estimator.py:311-322](), [horovod/spark/torch/remote.py:168-170]()

---

## Advanced Features

### Loss Constructors

The `loss_constructors` parameter allows dynamic loss creation with access to local training variables:

```python
def construct_loss(**local_vars):
    # Access to model, optimizer, metadata, etc.
    model = local_vars['model']
    return torch.nn.CrossEntropyLoss(weight=compute_class_weights(model))

estimator = TorchEstimator(
    model=model,
    optimizer=optimizer,
    loss_constructors=[construct_loss],  # Instead of loss=...
    ...
)
```

Loss constructors are invoked at [horovod/spark/torch/remote.py:125-127]() with access to all local variables.

**Sources:** [horovod/spark/torch/remote.py:125-127](), [horovod/spark/torch/estimator.py:166-167]()

### Custom Training Minibatch Function

Advanced users can override the training step via `train_minibatch_fn`:

```python
def custom_train_minibatch(model, optimizer, transform_outputs, 
                           loss_fn, inputs, labels, sample_weights,
                           backward_passes_per_step, batch_idx):
    # Custom training logic
    outputs = model(*inputs)
    loss = loss_fn(outputs, labels, sample_weights)
    loss.backward()
    return outputs, loss

estimator = TorchEstimator(
    train_minibatch_fn=custom_train_minibatch,
    ...
)
```

The default implementation is at [horovod/spark/torch/remote.py:421-434]().

**Sources:** [horovod/spark/torch/remote.py:64-65](), [horovod/spark/torch/remote.py:421-434]()

### Sample Weighting

Sample weights can be specified via the `sample_weight_col` parameter. The weights are applied during loss calculation at [horovod/spark/torch/remote.py:563-589]():

```python
# When sample_weights is provided (lines 565-580)
for output, label, loss_fn, loss_weight in zip(outputs, labels, loss_fns, loss_weights):
    weight_adjusted_sample_losses = \
        loss_fn(output, label, reduction='none').flatten() * sample_weights
    output_loss = weight_adjusted_sample_losses.mean()
    losses.append(output_loss * loss_weight)
```

**Sources:** [horovod/spark/torch/remote.py:563-589]()

### Metrics Tracking

Custom metrics can be specified via the `metrics` parameter. The metrics are organized as groups in `metric_fn_groups` at [horovod/spark/torch/remote.py:56]().

Metric tracking architecture:

```mermaid
graph TB
    METRIC_FN["Metric Function<br/>fn(output, label) -> tensor"]
    METRIC_HOLDER["Metric Value Holder<br/>class with .update(), .avg"]
    HVD_ALLREDUCE["hvd.allreduce<br/>Synchronize across workers"]
    
    METRIC_FN --> METRIC_HOLDER
    METRIC_HOLDER --> HVD_ALLREDUCE
    
    subgraph "Metric Class"
        SUM["self.sum"]
        N["self.n"]
        AVG["self.avg = sum / n"]
    end
    
    METRIC_HOLDER --> SUM
    METRIC_HOLDER --> N
    SUM --> AVG
    N --> AVG
```

The `Metric` class at [horovod/spark/torch/remote.py:465-482]() uses `hvd.allreduce()` to aggregate metric values across all workers.

**Sources:** [horovod/spark/torch/remote.py:465-482](), [horovod/spark/torch/remote.py:516-544]()

### Multi-Label Training

TorchEstimator supports multi-label models with per-label losses and metrics:

```python
estimator = TorchEstimator(
    model=multi_output_model,
    loss=[nn.BCELoss(), nn.MSELoss()],  # One loss per output
    loss_weights=[0.3, 0.7],  # Weight each loss
    label_cols=['label1', 'label2'],
    ...
)
```

Loss weights are validated at [horovod/spark/torch/remote.py:75-83]() and applied during loss calculation at [horovod/spark/torch/remote.py:586]().

**Sources:** [horovod/spark/torch/remote.py:75-83](), [horovod/spark/torch/remote.py:563-589]()

---

## Serialization and Persistence

### Model Serialization

TorchEstimator and TorchModel support saving and loading via Spark ML's persistence API:

```python
# Save estimator
estimator.save('/path/to/estimator')

# Load estimator
loaded_estimator = TorchEstimator.load('/path/to/estimator')

# Save model
torch_model.save('/path/to/model')

# Load model
loaded_model = TorchModel.load('/path/to/model')
```

Serialization is handled by:
- `TorchEstimatorParamsWriter` at [horovod/spark/torch/estimator.py:61-65]()
- `TorchEstimatorParamsReader` at [horovod/spark/torch/estimator.py:73-84]()
- Custom serialization function `_torch_param_serialize()` at [horovod/spark/torch/estimator.py:46-58]()

PyTorch models are serialized using `serialize_fn()` and `deserialize_fn()` from [horovod/spark/torch/util.py]().

**Sources:** [horovod/spark/torch/estimator.py:46-91](), [horovod/spark/torch/util.py:1-50]()

---

# Page: PyTorch Lightning Estimator

# PyTorch Lightning Estimator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/spark/pytorch/pytorch_lightning_spark_mnist.py](examples/spark/pytorch/pytorch_lightning_spark_mnist.py)
- [examples/spark/pytorch/pytorch_lightning_spark_mnist_legacy.py](examples/spark/pytorch/pytorch_lightning_spark_mnist_legacy.py)
- [horovod/spark/data_loaders/pytorch_data_loaders.py](horovod/spark/data_loaders/pytorch_data_loaders.py)
- [horovod/spark/lightning/estimator.py](horovod/spark/lightning/estimator.py)
- [horovod/spark/lightning/legacy.py](horovod/spark/lightning/legacy.py)
- [horovod/spark/lightning/remote.py](horovod/spark/lightning/remote.py)
- [test/integration/test_spark_lightning.py](test/integration/test_spark_lightning.py)

</details>



## Purpose and Scope

The PyTorch Lightning Estimator provides a high-level API for distributed PyTorch training on Apache Spark DataFrames using PyTorch Lightning and Horovod. This estimator abstracts the complexity of distributed training setup, data loading, and synchronization, allowing users to train PyTorch Lightning models on large datasets stored in Spark with minimal code changes.

This page covers the `TorchEstimator` and `TorchModel` classes for PyTorch Lightning-based training. For general Spark integration architecture, see [Spark Architecture and Storage](#6.1). For the lower-level Spark Run API, see [Spark Run API](#6.5). For Keras-based training, see [Keras Estimator](#6.2).

**Sources:** [horovod/spark/lightning/estimator.py:1-100](), [horovod/spark/lightning/remote.py:1-40]()

---

## System Architecture

The PyTorch Lightning Estimator consists of three main components that work together to enable distributed training on Spark:

```mermaid
graph TB
    subgraph "Driver Process"
        USER["User Code"]
        EST["TorchEstimator"]
        STORE["Store"]
        DF["Spark DataFrame"]
    end
    
    subgraph "Data Preparation"
        PREP["prepare_data()"]
        PARQUET["Parquet Files"]
    end
    
    subgraph "Spark Executors"
        RT["RemoteTrainer"]
        HVD["hvd.init()"]
        TRAINER["pl.Trainer"]
        MODEL["LightningModule"]
        DATAMOD["PetastormDataModule"]
        LOADER["Data Loaders"]
    end
    
    subgraph "Results"
        CKPT["Checkpoints"]
        TMODEL["TorchModel"]
    end
    
    USER --> EST
    DF --> EST
    EST --> PREP
    PREP --> PARQUET
    PARQUET --> STORE
    
    EST --> RT
    RT --> HVD
    HVD --> TRAINER
    RT --> DATAMOD
    STORE --> DATAMOD
    DATAMOD --> LOADER
    LOADER --> MODEL
    TRAINER --> MODEL
    
    MODEL --> CKPT
    CKPT --> TMODEL
    EST --> TMODEL
    TMODEL --> USER
```

**TorchEstimator Architecture**

The `TorchEstimator` class ([horovod/spark/lightning/estimator.py:100-515]()) implements the Spark ML Estimator interface and orchestrates the entire training pipeline. The `RemoteTrainer` function ([horovod/spark/lightning/remote.py:40-322]()) executes on each Spark executor to perform the actual distributed training using PyTorch Lightning's `Trainer` with Horovod backend.

**Sources:** [horovod/spark/lightning/estimator.py:100-194](), [horovod/spark/lightning/remote.py:40-109]()

---

## TorchEstimator API

The `TorchEstimator` class provides a comprehensive set of parameters for configuring distributed PyTorch Lightning training:

### Core Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `LightningModule` or `nn.Module` | PyTorch Lightning model or legacy PyTorch model |
| `num_proc` | `int` | Number of Horovod processes (defaults to `spark.default.parallelism`) |
| `backend` | `Backend` | Optional backend for running distributed training |
| `store` | `Store` | Storage abstraction for intermediate data and checkpoints |
| `epochs` | `int` | Number of training epochs |
| `batch_size` | `int` | Training batch size per worker |
| `val_batch_size` | `int` | Validation batch size (defaults to `batch_size`) |

### Data Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `feature_cols` | `list[str]` | Column names used as model inputs |
| `label_cols` | `list[str]` | Column names used as labels |
| `input_shapes` | `list[list[int]]` | Shape specifications for each input tensor |
| `validation` | `float` or `str` | Validation split ratio or column name |
| `sample_weight_col` | `str` | Optional column for sample weights |

### Training Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `random_seed` | `int` | Random seed for reproducibility |
| `shuffle` | `bool` | Whether to shuffle training data (default: `True`) |
| `train_steps_per_epoch` | `int` | Limit training steps per epoch |
| `validation_steps_per_epoch` | `int` | Limit validation steps per epoch |
| `callbacks` | `list[Callback]` | PyTorch Lightning callbacks |
| `trainer_args` | `dict` | Additional arguments passed to `pl.Trainer` |

### Advanced Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `data_module` | `class` | Custom LightningDataModule class (defaults to `PetastormDataModule`) |
| `loader_num_epochs` | `int` | Number of epochs for Petastorm reader (None = infinite) |
| `inmemory_cache_all` | `bool` | Cache all data in memory |
| `reader_pool_type` | `str` | Petastorm worker pool type: `'thread'`, `'process'`, or `'dummy'` |
| `train_reader_num_workers` | `int` | Number of parallel reader processes |
| `num_gpus` | `int` | GPUs per process (defaults to 1 if CUDA available) |
| `logger` | `Logger` | PyTorch Lightning logger |
| `log_every_n_steps` | `int` | Logging frequency (default: 50) |
| `terminate_on_nan` | `bool` | Stop training on NaN loss |
| `profiler` | `str` | Lightning profiler to enable |
| `use_gpu` | `bool` | Whether to use GPU (default: `True`) |
| `mp_start_method` | `str` | Multiprocessing start method |

**Sources:** [horovod/spark/lightning/estimator.py:102-193](), [horovod/spark/lightning/estimator.py:229-279]()

---

## Model Types

The `TorchEstimator` supports two types of PyTorch models: native PyTorch Lightning models and legacy PyTorch models.

### PyTorch Lightning Models

Native `LightningModule` models are the recommended approach. The model must implement:

```python
class MyModel(pl.LightningModule):
    def __init__(self):
        super().__init__()
        # Model layers
        
    def forward(self, features):
        # Forward pass
        
    def configure_optimizers(self):
        # Return optimizer(s)
        
    def training_step(self, batch, batch_idx):
        # Training logic
        # Return loss
        
    def validation_step(self, batch, batch_idx):
        # Validation logic (optional)
```

When using a `LightningModule`, the optimizer, loss function, and training logic are defined within the model itself. The estimator will raise an error if you try to pass separate `optimizer`, `loss`, or `loss_weights` parameters ([horovod/spark/lightning/estimator.py:417-428]()).

**Sources:** [test/integration/test_spark_lightning.py:66-103](), [horovod/spark/lightning/estimator.py:417-428]()

### Legacy PyTorch Models

For backward compatibility, the estimator can wrap regular `nn.Module` models. In this case, you must provide the optimizer and loss function:

```python
model = nn.Sequential(...)
optimizer = torch.optim.SGD(model.parameters(), lr=0.01)
loss = nn.CrossEntropyLoss()

estimator = TorchEstimator(
    model=model,
    optimizer=optimizer,
    loss=loss,
    # ... other parameters
)
```

The legacy model is automatically converted to a `LightningModule` using the `to_lightning_module` function ([horovod/spark/lightning/legacy.py:23-115]()). This wrapper creates a `_EstimatorLightningModule` that implements the required Lightning interface.

**Sources:** [horovod/spark/lightning/estimator.py:442-452](), [horovod/spark/lightning/legacy.py:23-115](), [test/integration/test_spark_lightning.py:196-228]()

---

## Training Workflow

The complete training workflow follows these stages:

```mermaid
graph TB
    START["estimator.fit(df)"]
    CHECK["_check_params()"]
    PREP["_prepare_data()"]
    SERIAL["serialize model"]
    CKPT["_read_checkpoint()"]
    CREATE["RemoteTrainer()"]
    RUN["backend.run()"]
    RESULT["_create_model()"]
    END["TorchModel"]
    
    START --> CHECK
    CHECK --> PREP
    PREP --> SERIAL
    SERIAL --> CKPT
    CKPT --> CREATE
    CREATE --> RUN
    RUN --> RESULT
    RESULT --> END
    
    subgraph "On Each Executor"
        INIT["hvd.init()"]
        SETUP["Setup logger & callbacks"]
        DATAMOD["Initialize DataModule"]
        TRAIN["trainer.fit()"]
        SAVE["Save checkpoint"]
    end
    
    RUN --> INIT
    INIT --> SETUP
    SETUP --> DATAMOD
    DATAMOD --> TRAIN
    TRAIN --> SAVE
    SAVE --> RESULT
```

**Detailed Workflow Steps**

1. **Parameter Validation** ([horovod/spark/lightning/estimator.py:434-435]()): Validates model type and parameter compatibility
2. **Data Preparation** (inherited from `HorovodEstimator`): Converts DataFrame to Parquet format
3. **Model Serialization** ([horovod/spark/lightning/estimator.py:454]()): Serializes the model for distribution to executors
4. **Checkpoint Loading** ([horovod/spark/lightning/estimator.py:456-481]()): Checks for existing checkpoints to resume training
5. **RemoteTrainer Creation** ([horovod/spark/lightning/estimator.py:457-465]()): Creates the training function for executors
6. **Distributed Execution** ([horovod/spark/lightning/estimator.py:466]()): Runs the trainer on all Spark executors via the backend
7. **Model Collection** ([horovod/spark/lightning/estimator.py:483-499]()): Gathers the best checkpoint and creates `TorchModel`

**Sources:** [horovod/spark/lightning/estimator.py:434-467](), [horovod/spark/lightning/remote.py:109-322]()

---

## RemoteTrainer Execution

The `RemoteTrainer` function ([horovod/spark/lightning/remote.py:40-322]()) is the core distributed training logic that executes on each Spark executor:

```mermaid
graph TB
    RT_START["RemoteTrainer called"]
    
    subgraph "Initialization Phase"
        MP["Set mp_start_method"]
        HVD_INIT["hvd.init()"]
        SEED["Set random seed"]
        GPU["Configure GPU"]
    end
    
    subgraph "Setup Phase"
        DIR["Setup output directory"]
        LOG["Configure logger"]
        CB["Setup callbacks"]
        CKPT_CB["Add checkpoint callback"]
        SYNC_CB["Add sync callback (rank 0)"]
    end
    
    subgraph "Training Phase"
        DESER["Deserialize model"]
        CALC_STEPS["Calculate steps per epoch"]
        DATA["Create DataModule"]
        TRAINER["Create pl.Trainer"]
        FIT["trainer.fit()"]
    end
    
    subgraph "Finalization Phase"
        SYNC["Sync logs (rank 0)"]
        LOAD_BEST["Load best checkpoint"]
        SERIAL["Serialize checkpoint"]
        RETURN["Return to driver"]
    end
    
    RT_START --> MP
    MP --> HVD_INIT
    HVD_INIT --> SEED
    SEED --> GPU
    
    GPU --> DIR
    DIR --> LOG
    LOG --> CB
    CB --> CKPT_CB
    CKPT_CB --> SYNC_CB
    
    SYNC_CB --> DESER
    DESER --> CALC_STEPS
    CALC_STEPS --> DATA
    DATA --> TRAINER
    TRAINER --> FIT
    
    FIT --> SYNC
    SYNC --> LOAD_BEST
    LOAD_BEST --> SERIAL
    SERIAL --> RETURN
```

**RemoteTrainer Implementation Details**

The `train` function inside `RemoteTrainer` ([horovod/spark/lightning/remote.py:109-322]()) performs the following:

1. **Horovod Initialization** ([horovod/spark/lightning/remote.py:119-120]()): Initializes Horovod on each executor

2. **Device Configuration** ([horovod/spark/lightning/remote.py:210-227]()): 
   - Checks CUDA availability across all ranks
   - Pins GPU to local rank using `_get_assigned_gpu_or_local_rank()`
   - Moves model to GPU if available

3. **Logger Setup** ([horovod/spark/lightning/remote.py:136-165]()): 
   - Uses `TensorBoardLogger` by default
   - Handles `CometLogger` experiment key resumption
   - Configures logger save directory

4. **Callback Configuration** ([horovod/spark/lightning/remote.py:168-190]()): 
   - Adds or configures `ModelCheckpoint` callback
   - Adds `_SyncCallback` for rank 0 to sync logs after each epoch

5. **Steps Calculation** ([horovod/spark/lightning/remote.py:194-198]()): 
   - Computes `train_steps_per_epoch` and `val_steps_per_epoch` based on data size and world size

6. **Trainer Creation** ([horovod/spark/lightning/remote.py:237-255]()): 
   - Creates `pl.Trainer` with `accelerator='horovod'`
   - Applies user-provided `trainer_args` to override defaults

7. **Training Execution** ([horovod/spark/lightning/remote.py:299]()): 
   - Calls `trainer.fit(model, dataset)`

8. **Checkpoint Return** ([horovod/spark/lightning/remote.py:301-321]()): 
   - Rank 0 loads the best model checkpoint
   - Serializes model state_dict and logged metrics
   - Returns as BytesIO object

**Sources:** [horovod/spark/lightning/remote.py:40-322]()

---

## Data Loading with PetastormDataModule

The `PetastormDataModule` is the default data loading mechanism for the Lightning estimator. The `RemoteTrainer` creates the data module with configuration parameters:

```mermaid
graph LR
    subgraph "DataModule Configuration"
        PARAMS["data_module_kwargs"]
        TRAIN_DIR["train_dir: parquet path"]
        VAL_DIR["val_dir: parquet path"]
        BATCH["batch_size"]
        STEPS["steps_per_epoch"]
        SHARD["cur_shard, shard_count"]
    end
    
    subgraph "Data Loading"
        DM["PetastormDataModule"]
        TRAIN_DL["train_dataloader()"]
        VAL_DL["val_dataloader()"]
        PETASTORM["Petastorm Reader"]
        LOADER["PytorchDataLoader"]
    end
    
    PARAMS --> DM
    DM --> TRAIN_DL
    DM --> VAL_DL
    TRAIN_DL --> PETASTORM
    VAL_DL --> PETASTORM
    PETASTORM --> LOADER
```

**DataModule Parameters**

The data module is instantiated with these key parameters ([horovod/spark/lightning/remote.py:267-293]()):

- `train_dir` / `val_dir`: Paths to Parquet data from the Store
- `cur_shard` / `shard_count`: Current Horovod rank and world size for data sharding
- `train_batch_size` / `val_batch_size`: Batch sizes for training and validation
- `steps_per_epoch_train` / `steps_per_epoch_val`: Limits on steps per epoch
- `shuffle`: Whether to shuffle training data
- `num_reader_epochs`: Number of epochs for reader (None = infinite loop)
- `reader_pool_type`: Type of Petastorm worker pool
- `reader_worker_count`: Number of parallel reader workers
- `inmemory_cache_all`: Whether to cache all data in memory
- `transformation`: Optional data transformation function
- `schema_fields`: Columns to load from Parquet

**Data Loader Types**

The default data module uses Petastorm-based data loaders ([horovod/spark/data_loaders/pytorch_data_loaders.py:1-157]()):

- `PytorchDataLoader`: Standard Petastorm data loader
- `PytorchAsyncDataLoader`: Asynchronous variant with queue
- `PytorchInfiniteDataLoader`: Infinite reader mode
- `PytorchInmemDataLoader`: In-memory cached loader

The async data loader queue sizes can be configured via `train_async_data_loader_queue_size` and `val_async_data_loader_queue_size` parameters.

**Sources:** [horovod/spark/lightning/remote.py:267-297](), [horovod/spark/data_loaders/pytorch_data_loaders.py:20-157]()

---

## Checkpointing and Logging

The estimator provides comprehensive checkpointing and logging capabilities:

### Checkpoint Management

The checkpoint system handles model persistence and resumption:

1. **Automatic Checkpoint Callback** ([horovod/spark/lightning/remote.py:176-181]()): 
   - If no `ModelCheckpoint` callback is provided, a default one is created
   - Checkpoint saved to `run_output_dir` with filename from `remote_store.checkpoint_filename`

2. **User-Provided Checkpoints** ([horovod/spark/lightning/remote.py:169-175]()): 
   - User can provide `ModelCheckpoint` in the `callbacks` parameter
   - Directory and filename are automatically set to match the Store

3. **Checkpoint Resumption** ([horovod/spark/lightning/estimator.py:469-481]()): 
   - `_read_checkpoint()` checks Store for existing checkpoints with `.ckpt` suffix
   - If found, training resumes from the last checkpoint

4. **Best Model Selection** ([horovod/spark/lightning/remote.py:307-312]()): 
   - After training, rank 0 loads the best model from `_checkpoint_callback.best_model_path`
   - Model state dict and logged metrics are serialized and returned

### Logging Configuration

Multiple logging options are supported ([horovod/spark/lightning/remote.py:136-165]()):

| Logger Type | Configuration |
|-------------|---------------|
| Default | `TensorBoardLogger` created automatically if no logger provided |
| Custom | User-provided logger via `logger` parameter |
| CometLogger | Supports experiment key resumption across driver and executors |

The logger's save directory is automatically set to the Store's logs path. Profiler results are also saved to the logs directory ([horovod/spark/lightning/remote.py:257-262]()).

### Synchronization

For distributed environments with remote storage, a sync callback ensures rank 0 periodically syncs logs and checkpoints ([horovod/spark/lightning/remote.py:183-190]()):

```python
class _SyncCallback(Callback):
    def on_epoch_end(self, trainer, pl_module):
        remote_store.sync(run_output_dir)
```

**Sources:** [horovod/spark/lightning/remote.py:126-190](), [horovod/spark/lightning/remote.py:301-321](), [horovod/spark/lightning/estimator.py:469-481]()

---

## Callbacks Support

The estimator fully supports PyTorch Lightning callbacks. Callbacks are passed via the `callbacks` parameter and are executed on all workers:

### Supported Callback Types

The integration tests demonstrate several callback types ([test/integration/test_spark_lightning.py]():

1. **Custom Callbacks** ([test/integration/test_spark_lightning.py:621-644]()): 
   - User-defined callbacks implementing Lightning's `Callback` interface
   - Example: `MyDummyCallback` tracking epoch end events

2. **ModelCheckpoint** ([test/integration/test_spark_lightning.py:738-762]()): 
   - Saves best models based on monitored metrics
   - Directory and filename are overridden by the estimator

3. **EarlyStopping** ([test/integration/test_spark_lightning.py:781-809]()): 
   - Stops training when monitored metric stops improving
   - Note: May have compatibility issues with PyTorch 1.13+

4. **LearningRateMonitor** ([test/integration/test_spark_lightning.py:698-721]()): 
   - Logs learning rate changes during training

### Callback Execution

All callbacks must be serializable as they are distributed to all Spark executors. The callbacks are added to the Lightning Trainer configuration ([horovod/spark/lightning/remote.py:239]()):

```python
kwargs = {
    'callbacks': callbacks,
    # ... other trainer args
}
trainer = Trainer(**kwargs)
```

**Important Considerations:**

- The `ModelCheckpoint` callback is always added (either user-provided or default)
- All ranks must have the same callbacks to avoid hanging
- Callbacks run on all workers, but checkpoint saving is only done on rank 0

**Sources:** [horovod/spark/lightning/remote.py:169-190](), [test/integration/test_spark_lightning.py:607-809]()

---

## TorchModel Transformer

After training completes, the estimator returns a `TorchModel` transformer for inference:

```mermaid
graph LR
    subgraph "Model Creation"
        RESULTS["run_results[0]"]
        LOAD["torch.load()"]
        CKPT["checkpoint dict"]
        STATE["model.load_state_dict()"]
        TMODEL["TorchModel"]
    end
    
    subgraph "TorchModel"
        MODEL["trained model"]
        HISTORY["logged_metrics"]
        PREDICT["get_prediction_fn()"]
    end
    
    subgraph "Transform"
        DF_IN["Input DataFrame"]
        SERIAL["Serialize model"]
        MAP["df.rdd.mapPartitions()"]
        DESER["Deserialize per partition"]
        INFER["Model inference"]
        DF_OUT["Output DataFrame"]
    end
    
    RESULTS --> LOAD
    LOAD --> CKPT
    CKPT --> STATE
    STATE --> TMODEL
    
    TMODEL --> MODEL
    TMODEL --> HISTORY
    TMODEL --> PREDICT
    
    MODEL --> SERIAL
    DF_IN --> MAP
    SERIAL --> MAP
    MAP --> DESER
    DESER --> INFER
    INFER --> DF_OUT
```

**TorchModel Capabilities**

The `TorchModel` class ([horovod/spark/lightning/estimator.py:517-691]()) provides:

1. **Model Access** ([horovod/spark/lightning/estimator.py:483-491]()): 
   - Loads best checkpoint state dict
   - Sets model to evaluation mode
   - Provides `getModel()` method

2. **Inference** ([horovod/spark/lightning/estimator.py:600-615]()): 
   - `get_prediction_fn()` returns a function for row-wise prediction
   - Handles tensor reshaping based on `input_shapes`

3. **DataFrame Transformation** ([horovod/spark/lightning/estimator.py:618-691]()): 
   - `transform()` applies model to entire DataFrame
   - Uses `mapPartitions` for efficient distributed inference
   - Handles vector and scalar output types

4. **Output Columns**: 
   - Automatically creates output columns named `{label_col}__output`
   - Supports `DenseVector`, `SparseVector`, and scalar outputs

**Sources:** [horovod/spark/lightning/estimator.py:483-515](), [horovod/spark/lightning/estimator.py:517-691]()

---

## Example Usage

### Basic PyTorch Lightning Model

Here's a complete example of training a Lightning model on Spark ([examples/spark/pytorch/pytorch_lightning_spark_mnist.py:101-148]()):

```python
import pytorch_lightning as pl
from horovod.spark.lightning import TorchEstimator

# Define Lightning model
class Net(pl.LightningModule):
    def __init__(self, kernel_size):
        super().__init__()
        self.save_hyperparameters()
        self.conv1 = nn.Conv2d(1, 10, kernel_size=kernel_size)
        self.fc1 = nn.Linear(320, 50)
        self.fc2 = nn.Linear(50, 10)
        
    def forward(self, x):
        x = F.relu(self.conv1(x))
        return F.log_softmax(self.fc2(self.fc1(x)), -1)
        
    def configure_optimizers(self):
        return optim.SGD(self.parameters(), lr=0.01)
        
    def training_step(self, batch, batch_idx):
        x, y = batch['features'], batch['label']
        loss = F.nll_loss(self(x), y.long())
        self.log('train_loss', loss)
        return loss
        
    def validation_step(self, batch, batch_idx):
        x, y = batch['features'], batch['label']
        loss = F.nll_loss(self(x), y.long())
        self.log('val_loss', loss)

model = Net(kernel_size=5)

# Create estimator
backend = SparkBackend(num_proc=2)
store = Store.create('/tmp')

torch_estimator = TorchEstimator(
    backend=backend,
    store=store,
    model=model,
    input_shapes=[[-1, 1, 28, 28]],
    feature_cols=['features'],
    label_cols=['label'],
    batch_size=64,
    epochs=12,
    validation=0.1
)

# Train on DataFrame
torch_model = torch_estimator.fit(train_df)

# Make predictions
pred_df = torch_model.transform(test_df)
```

### Legacy PyTorch Model

For legacy models without Lightning ([examples/spark/pytorch/pytorch_lightning_spark_mnist_legacy.py:85-123]()):

```python
class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 10, kernel_size=5)
        # ... layers
        
    def forward(self, features):
        # ... forward pass

model = Net()
optimizer = optim.SGD(model.parameters(), lr=0.01, momentum=0.5)
loss = nn.NLLLoss()

torch_estimator = TorchEstimator(
    backend=backend,
    store=store,
    model=model,
    optimizer=optimizer,
    loss=lambda input, target: loss(input, target.long()),
    input_shapes=[[-1, 1, 28, 28]],
    feature_cols=['features'],
    label_cols=['label'],
    batch_size=64,
    epochs=12,
    validation=0.1
)
```

### Advanced Configuration with Callbacks

Using callbacks and custom configuration ([test/integration/test_spark_lightning.py:621-660]()):

```python
from pytorch_lightning.callbacks import ModelCheckpoint, EarlyStopping

callbacks = [
    ModelCheckpoint(monitor='val_loss', mode='min', save_top_k=1),
    EarlyStopping(monitor='val_loss', patience=3, mode='min')
]

torch_estimator = TorchEstimator(
    num_proc=2,
    store=store,
    model=model,
    input_shapes=[[-1, 2]],
    feature_cols=['features'],
    label_cols=['y'],
    validation=0.2,
    batch_size=4,
    epochs=10,
    callbacks=callbacks,
    profiler='simple',
    trainer_args={'num_sanity_val_steps': 0}
)
```

**Sources:** [examples/spark/pytorch/pytorch_lightning_spark_mnist.py:101-234](), [examples/spark/pytorch/pytorch_lightning_spark_mnist_legacy.py:85-123](), [test/integration/test_spark_lightning.py:136-171]()

---

## Version Requirements and Compatibility

The PyTorch Lightning Estimator requires:

- **Minimum PyTorch Lightning Version**: `1.3.8` ([horovod/spark/lightning/estimator.py:49]())
- **Version Check**: Performed during `TorchEstimator.__init__()` ([horovod/spark/lightning/estimator.py:301-302]())

**Known Compatibility Issues:**

1. **TensorFlow 2.5.x - 2.6.x Conflict** ([test/integration/test_spark_lightning.py:35-44]()): 
   - PyTorch Lightning tests may conflict with TensorFlow versions 2.5.0 to 2.7.0
   - Tests are skipped when incompatible TensorFlow versions are detected

2. **PyTorch 1.13+ with EarlyStopping** ([test/integration/test_spark_lightning.py:192-208]()): 
   - `torch.distributed.ReduceOp` compatibility issue with Lightning's EarlyStopping callback
   - ModelCheckpoint and EarlyStopping callbacks are not used in examples for PyTorch 1.13+

**Sources:** [horovod/spark/lightning/estimator.py:49](), [horovod/spark/lightning/estimator.py:301-302](), [test/integration/test_spark_lightning.py:35-44](), [test/integration/test_spark_lightning.py:192-220]()

---

## Direct Parquet Training

For improved performance, the estimator supports training directly from pre-prepared Parquet files using `fit_on_parquet()`:

```python
# Prepare data to Parquet
with util.prepare_data(backend.num_processes(),
                      store,
                      df,
                      feature_columns=['features'],
                      label_columns=['y'],
                      validation=None):
    
    # Train directly from Parquet
    torch_model = torch_estimator.fit_on_parquet()
```

This approach skips the data preparation step when the Parquet files already exist, which is useful for:
- Iterative training experiments
- Hyperparameter tuning
- Data pipeline optimization testing

The `fit_on_parquet()` method is inherited from `HorovodEstimator` and works seamlessly with the Lightning estimator.

**Sources:** [test/integration/test_spark_lightning.py:362-404](), [test/integration/test_spark_lightning.py:406-474]()

---

## Advanced Features

### Custom Data Modules

Users can provide custom `LightningDataModule` implementations via the `data_module` parameter:

```python
class CustomDataModule(pl.LightningDataModule):
    def __init__(self, train_dir, val_dir, **kwargs):
        super().__init__()
        # Custom initialization
        
    def train_dataloader(self):
        # Return custom train loader
        
    def val_dataloader(self):
        # Return custom val loader

torch_estimator = TorchEstimator(
    data_module=CustomDataModule,
    # ... other parameters
)
```

The data module class receives all the configuration parameters assembled in `data_module_kwargs` ([horovod/spark/lightning/remote.py:267-293]()).

### Transformation Functions

The estimator supports Petastorm `TransformSpec` for on-the-fly data transformations:

- `transformation_fn`: Function to transform each batch
- `transformation_edit_fields`: Schema fields to add
- `transformation_removed_fields`: Schema fields to remove

These are passed to the data module and applied during data loading.

### In-Memory Caching

For small datasets, use `inmemory_cache_all=True` to cache all data in memory ([test/integration/test_spark_lightning.py:814-844]()):

```python
torch_estimator = TorchEstimator(
    num_proc=1,  # Typically used with single worker
    inmemory_cache_all=True,
    # ... other parameters
)
```

This uses `PytorchInmemDataLoader` which loads the entire dataset into memory before training starts.

**Sources:** [test/integration/test_spark_lightning.py:849-963](), [horovod/spark/lightning/remote.py:267-293](), [test/integration/test_spark_lightning.py:814-844]()

---

# Page: Spark Run API

# Spark Run API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/spark.rst](docs/spark.rst)
- [horovod/spark/__init__.py](horovod/spark/__init__.py)
- [horovod/spark/common/store.py](horovod/spark/common/store.py)
- [horovod/spark/common/util.py](horovod/spark/common/util.py)
- [horovod/spark/keras/datamodule.py](horovod/spark/keras/datamodule.py)
- [horovod/spark/torch/datamodule.py](horovod/spark/torch/datamodule.py)
- [test/integration/test_spark.py](test/integration/test_spark.py)
- [test/parallel/test_keras.py](test/parallel/test_keras.py)
- [test/parallel/test_timeline.py](test/parallel/test_timeline.py)
- [test/utils/spark_common.py](test/utils/spark_common.py)

</details>



## Purpose and Scope

The Spark Run API provides a lower-level interface for executing custom distributed training functions on Apache Spark clusters using Horovod. Unlike the high-level Estimator APIs (see [Keras Estimator](#6.2), [PyTorch Estimator](#6.3), and [PyTorch Lightning Estimator](#6.4)), the Run API gives you direct control over your training logic while still leveraging Spark for resource management and Horovod for distributed communication.

The Run API is appropriate when you:
- Need fine-grained control over the training loop
- Want to use frameworks or patterns not supported by the Estimator API
- Have existing Horovod training code that you want to run on Spark
- Need to perform custom distributed operations beyond standard training

For high-level Spark integration architecture and data storage, see [Spark Architecture and Storage](#6.1).

**Sources:** [docs/spark.rst:214-269](), [horovod/spark/__init__.py:1-19]()

## Overview

The Run API consists of two main functions:
- `horovod.spark.run()` - Execute a training function across Spark workers with fixed resources
- `horovod.spark.run_elastic()` - Execute with elastic scaling and fault tolerance

Both functions serialize your training function using `cloudpickle` and distribute it to Spark executors, where Horovod initializes a distributed training environment. The function can capture local variables from your script or notebook, similar to Spark user-defined functions.

**Sources:** [horovod/spark/__init__.py:18](), [docs/spark.rst:220-223]()

## Basic Usage Pattern

### Simple Training Function

```mermaid
graph LR
    Driver["Driver Process<br/>(PySpark)"]
    Fn["Training Function<br/>def fn()"]
    Run["horovod.spark.run()"]
    Exec1["Executor 1<br/>hvd.rank()=0"]
    Exec2["Executor 2<br/>hvd.rank()=1"]
    ExecN["Executor N<br/>hvd.rank()=N-1"]
    Results["Collected Results<br/>[result0, result1, ...]"]
    
    Driver --> Fn
    Fn --> Run
    Run --> Exec1
    Run --> Exec2
    Run --> ExecN
    Exec1 --> Results
    Exec2 --> Results
    ExecN --> Results
    Results --> Driver
```

The basic pattern for using the Run API:

1. Define a training function that contains your Horovod training code
2. Call `horovod.spark.run()` with the function and arguments
3. Each Spark executor runs the function with Horovod initialized
4. Results are collected and returned to the driver

**Example from tests:**

[test/integration/test_spark.py:367-387]() demonstrates the pattern:
- Define `fn()` that calls `hvd.init()` and performs distributed operations
- Call `horovod.spark.run(fn, ...)` which distributes execution
- Each worker returns a result that gets collected into a list

**Sources:** [docs/spark.rst:224-258](), [test/integration/test_spark.py:366-396]()

## Training Function Requirements

### Required Horovod Initialization

Your training function must initialize Horovod before using any distributed operations:

```python
def train():
    import horovod.torch as hvd  # or horovod.tensorflow
    hvd.init()
    
    # Now you can use hvd.rank(), hvd.size(), hvd.allreduce(), etc.
    rank = hvd.rank()
    local_rank = hvd.local_rank()
    # ... training code ...
```

The function must:
- Call `hvd.init()` to initialize Horovod communication
- Import Horovod framework integration inside the function (not at module level)
- Use `hvd.rank()` and `hvd.size()` to coordinate workers
- Return a value that will be collected from all workers

**Sources:** [test/integration/test_spark.py:367-376](), [docs/spark.rst:232-236]()

### Capturing Local Variables

The training function can capture variables from the enclosing scope using closures:

[docs/spark.rst:231-236]() shows capturing `magic_number` from the outer scope:
```python
def fn(magic_number):
    import horovod.torch as hvd
    hvd.init()
    print('magic_number = %d' % magic_number)
    return hvd.rank()

horovod.spark.run(fn, args=(42,))
```

This is powered by `cloudpickle` serialization, allowing you to pass data and configuration to workers without external storage.

**Sources:** [docs/spark.rst:220-236]()

## Function Signatures and Parameters

### horovod.spark.run()

```mermaid
graph TB
    subgraph "horovod.spark.run() Parameters"
        Fn["fn<br/>(required)<br/>Training function"]
        NumProc["num_proc<br/>(optional)<br/>Number of processes<br/>Default: spark cores"]
        Args["args, kwargs<br/>(optional)<br/>Function arguments"]
        Timeout["start_timeout<br/>(optional)<br/>Startup timeout"]
        Backend["use_mpi, use_gloo<br/>(optional)<br/>Backend selection"]
        Env["env<br/>(optional)<br/>Environment variables"]
        IO["stdout, stderr<br/>(optional)<br/>Output capture"]
        Verbose["verbose<br/>(optional)<br/>Logging level"]
    end
    
    Fn -.-> Execution["Execution"]
    NumProc -.-> Execution
    Args -.-> Execution
    Timeout -.-> Execution
    Backend -.-> Execution
    Env -.-> Execution
    IO -.-> Execution
    Verbose -.-> Execution
```

**Key Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `fn` | callable | required | Training function to execute |
| `args` | tuple | `()` | Positional arguments for `fn` |
| `kwargs` | dict | `{}` | Keyword arguments for `fn` |
| `num_proc` | int | Spark cores | Number of Horovod processes |
| `start_timeout` | int | from env | Seconds to wait for all tasks to start |
| `use_mpi` | bool | auto-detect | Use MPI backend |
| `use_gloo` | bool | auto-detect | Use Gloo backend |
| `env` | dict | `None` | Environment variables to pass to workers |
| `stdout` | file-like | `None` | Redirect stdout (Gloo only) |
| `stderr` | file-like | `None` | Redirect stderr (Gloo only) |
| `verbose` | int | 1 | Verbosity level (0-2) |
| `extra_mpi_args` | str | `''` | Additional MPI arguments |

**Sources:** [test/integration/test_spark.py:366-396](), [test/integration/test_spark.py:491-533]()

### horovod.spark.run_elastic()

For elastic training with dynamic scaling and fault tolerance:

[test/integration/test_spark.py:400-430]() demonstrates `run_elastic()`:
- `num_proc` - Target number of processes
- `min_num_proc` - Minimum processes required
- `max_num_proc` - Maximum processes allowed
- Other parameters similar to `run()`

This enables training to continue when workers are added or removed dynamically.

**Sources:** [test/integration/test_spark.py:400-430](), [horovod/spark/__init__.py:18]()

## Backend Selection

### MPI vs Gloo

```mermaid
graph LR
    subgraph "Backend Selection Logic"
        Input["horovod.spark.run()"]
        
        UseMPI{"use_mpi=True?"}
        UseGloo{"use_gloo=True?"}
        AutoDetect["Auto-detect<br/>from build"]
        
        MPIBackend["MPI Backend<br/>mpirun_exec_fn"]
        GlooBackend["Gloo Backend<br/>gloo_exec_fn"]
        
        Input --> UseMPI
        UseMPI -->|Yes| MPIBackend
        UseMPI -->|No| UseGloo
        UseGloo -->|Yes| GlooBackend
        UseGloo -->|No| AutoDetect
        AutoDetect -->|MPI built| MPIBackend
        AutoDetect -->|Gloo built| GlooBackend
    end
```

The Run API supports both MPI and Gloo communication backends:

**MPI Backend:**
- Used when `use_mpi=True` or MPI is auto-detected
- Requires OpenMPI or compatible MPI installation
- Better performance for some network configurations
- Tested in [test/integration/test_spark.py:348-352]()

**Gloo Backend:**
- Used when `use_gloo=True` or Gloo is auto-detected
- Pure C++ implementation, no external dependencies
- Supports stdout/stderr capture
- Tested in [test/integration/test_spark.py:357-361]()

**Auto-detection:**
- If neither `use_mpi` nor `use_gloo` is specified, Horovod selects based on what was compiled
- Tests use `is_built()` context manager to control detection: [test/integration/test_spark.py:380-386]()

**Sources:** [test/integration/test_spark.py:348-396](), [test/integration/test_spark.py:478-487]()

## Resource Management

### Number of Processes

The `num_proc` parameter controls how many Horovod processes are launched:

**Default Behavior:**
[test/integration/test_spark.py:550-552]() shows that when `num_proc=None`, it defaults to Spark's parallelism (number of cores in the cluster).

**Explicit Setting:**
[test/integration/test_spark.py:517-519]() demonstrates that `num_proc` can be set explicitly to override Spark's default, useful when you want fewer processes than available cores.

**Spark Configuration:**
The number of available cores is configured via `spark.task.cpus` setting, as shown in [docs/spark.rst:302-309]().

### Timeout Configuration

[test/integration/test_spark.py:454-460]() demonstrates timeout behavior:
- `start_timeout` specifies seconds to wait for all tasks to start
- If tasks don't start within timeout, raises exception
- Useful when executors are scheduled on-demand and may take time to start
- Can be set globally via `HOROVOD_SPARK_START_TIMEOUT` environment variable: [docs/spark.rst:322]()

**Sources:** [test/integration/test_spark.py:454-460](), [test/integration/test_spark.py:517-552](), [docs/spark.rst:322]()

## Environment Variables

### Passing Environment to Workers

Environment variables can be passed to workers via the `env` parameter:

[test/integration/test_spark.py:492-499]() shows passing environment variables:
```python
env = {'env1': 'val1', 'env2': 'val2'}
horovod.spark.run(fn, env=env, ...)
```

**Important Notes:**
- The `env` parameter must be a dict, not `os.environ` [test/integration/test_spark.py:590]()
- Environment variables are not inherited from the driver by default [test/integration/test_spark.py:570-578]()
- `PATH` can be passed explicitly if needed [test/integration/test_spark.py:524-532]()

### Common Environment Variables

Useful environment variables to pass:
- `HOROVOD_LOG_LEVEL` - Control logging verbosity
- `PATH` - Ensure correct executable paths
- `CUDA_VISIBLE_DEVICES` - Control GPU visibility (though GPU assignment is typically handled by Spark)
- Framework-specific variables (e.g., `TF_CPP_MIN_LOG_LEVEL`)

**Sources:** [test/integration/test_spark.py:382-396](), [test/integration/test_spark.py:491-578]()

## Output Handling

### Capturing stdout and stderr

When using the Gloo backend, you can capture output from workers:

[test/integration/test_spark.py:377-395]() demonstrates output capture:
```python
stdout = io.StringIO()
stderr = io.StringIO()
horovod.spark.run(fn, use_gloo=True, stdout=stdout, stderr=stderr)
# stdout.getvalue() contains captured output
```

The captured output includes rank prefixes:
```
[0]<stdout>:running fn 2
[1]<stdout>:running fn 2
[0]<stderr>:error line
[1]<stderr>:error line
```

**Note:** Output capture is only available with Gloo backend, not MPI.

**Sources:** [test/integration/test_spark.py:377-395]()

## Return Values

### Collecting Results from Workers

```mermaid
graph TB
    subgraph "Result Collection"
        Worker0["Worker 0<br/>return value0"]
        Worker1["Worker 1<br/>return value1"]
        WorkerN["Worker N<br/>return valueN"]
        
        Collect["Result Collection"]
        
        Result["[value0, value1, ..., valueN]<br/>Returned to driver"]
        
        Worker0 --> Collect
        Worker1 --> Collect
        WorkerN --> Collect
        Collect --> Result
    end
```

Each worker's return value is collected into a list:

[test/integration/test_spark.py:375-387]() shows that:
- Each worker returns `(res, hvd.rank())`
- The driver receives `[([0, 1], 0), ([0, 1], 1)]`
- Results are ordered by rank
- Return values must be serializable

The return type depends on what your training function returns:
- Training metrics
- Model state
- Validation results
- Any pickleable Python object

**Sources:** [test/integration/test_spark.py:367-387]()

## Integration with Store and Data

### Using Store for Checkpoints and Artifacts

While the Run API doesn't require a Store, you can use it for managing training artifacts:

```mermaid
graph LR
    subgraph "Run API with Store"
        Driver["Driver"]
        Store["Store<br/>(FilesystemStore,<br/>HDFSStore,<br/>DBFSLocalStore)"]
        Workers["Workers<br/>(training function)"]
        Checkpoints["Checkpoints<br/>& Artifacts"]
        
        Driver -->|"Create Store"| Store
        Driver -->|"Pass to fn"| Workers
        Workers -->|"Save checkpoints"| Checkpoints
        Store -->|"Manage"| Checkpoints
    end
```

The Store abstraction [horovod/spark/common/store.py:38-165]() provides:
- `get_checkpoint_path()` - Directory for model checkpoints
- `get_logs_path()` - Directory for training logs
- `sync_fn()` - Function to synchronize local files to distributed storage
- Support for local filesystem, HDFS, S3, and DBFS

**Example Pattern:**
```python
from horovod.spark.common.store import Store

store = Store.create('/path/to/artifacts')

def train_with_checkpoints():
    import horovod.torch as hvd
    hvd.init()
    
    # Get checkpoint path for this run
    checkpoint_path = store.get_checkpoint_path('run_001')
    
    # Train and save checkpoints
    # ...
    
train_with_checkpoints()
```

**Sources:** [horovod/spark/common/store.py:38-165](), [horovod/spark/common/store.py:301-384]()

### Data Preparation with prepare_data

The `prepare_data()` utility [horovod/spark/common/util.py:706-739]() can be used to prepare DataFrames for training:

```python
from horovod.spark.common import util

with util.prepare_data(
    num_processes=num_procs,
    store=store,
    df=training_df,
    feature_columns=['features'],
    label_columns=['label'],
    validation=0.1
) as dataset_idx:
    # Data is now cached in Parquet format
    # Can be accessed via store.get_train_data_path(dataset_idx)
    
    def train():
        import horovod.torch as hvd
        from petastorm import make_reader
        hvd.init()
        
        train_path = store.get_train_data_path(dataset_idx)
        reader = make_reader(train_path, cur_shard=hvd.rank(), shard_count=hvd.size())
        # ... training with reader ...
    
    horovod.spark.run(train, num_proc=num_procs)
```

This approach:
- Materializes Spark DataFrames to Parquet
- Handles train/validation splitting
- Enables efficient distributed data loading with Petastorm
- Caches data for reuse across multiple runs

**Sources:** [horovod/spark/common/util.py:706-739](), [docs/spark.rst:182-212]()

## Error Handling and Debugging

### Common Issues

**Timeout Errors:**
[test/integration/test_spark.py:454-460]() shows timeout scenarios:
- Occurs when tasks don't start within `start_timeout`
- Increase timeout for on-demand executor scheduling
- Check Spark executor availability

**MPI Not Found:**
[test/integration/test_spark.py:466-473]() demonstrates MPI path errors:
- Error: "mpirun failed with exit code 127"
- Ensure MPI is installed and in PATH
- Pass PATH via `env` parameter if needed

**Incompatible Resource Requests:**
If `num_proc` exceeds available Spark cores, the job will hang or timeout.

**Sources:** [test/integration/test_spark.py:454-473]()

### Debugging with Verbose Output

The `verbose` parameter controls logging level:
- `verbose=0` - Minimal output
- `verbose=1` - Standard output (default)
- `verbose=2` - Detailed debug output

[test/integration/test_spark.py:386]() shows using `verbose=2` for debugging.

**Sources:** [test/integration/test_spark.py:366-396]()

## GPU-Aware Execution

### GPU Task Scheduling

On Databricks and Spark 3.0+, GPU-aware scheduling is available:

[docs/spark.rst:343-358]() explains GPU configuration:
- Spark assigns GPUs to tasks based on resource requests
- `get_available_devices()` returns assigned GPU indices
- Each task receives GPU assignments from Spark
- Environment variable `HOROVOD_SPARK_USE_LOCAL_RANK_GPU_INDEX` controls GPU selection

**Pattern for GPU Training:**
```python
def train_with_gpus():
    import horovod.torch as hvd
    from horovod.spark.task import get_available_devices
    import torch
    
    hvd.init()
    
    # Get GPU assigned by Spark
    devices = get_available_devices()
    if devices:
        device = torch.device(f'cuda:{devices[0]}')
    else:
        device = torch.device('cpu')
    
    # Training code using device
    # ...
```

**Sources:** [docs/spark.rst:343-358](), [test/integration/test_spark.py:76-89]()

## Complete Example

### End-to-End Training Script

```python
def complete_training_example():
    from pyspark.sql import SparkSession
    import horovod.spark
    
    # 1. Create Spark session
    spark = SparkSession.builder.appName('horovod_training').getOrCreate()
    
    # 2. Define training function
    def train(learning_rate, epochs):
        import horovod.torch as hvd
        import torch
        import torch.nn as nn
        
        # Initialize Horovod
        hvd.init()
        
        # Create model
        model = nn.Sequential(
            nn.Linear(10, 64),
            nn.ReLU(),
            nn.Linear(64, 1)
        )
        
        # Horovod: wrap optimizer
        optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate * hvd.size())
        optimizer = hvd.DistributedOptimizer(optimizer)
        
        # Horovod: broadcast initial parameters
        hvd.broadcast_parameters(model.state_dict(), root_rank=0)
        hvd.broadcast_optimizer_state(optimizer, root_rank=0)
        
        # Training loop
        for epoch in range(epochs):
            # Training code here
            loss = train_epoch(model, optimizer)
            
            if hvd.rank() == 0:
                print(f'Epoch {epoch}, Loss: {loss}')
        
        # Return final metrics
        return {'rank': hvd.rank(), 'final_loss': loss}
    
    # 3. Run distributed training
    results = horovod.spark.run(
        train,
        args=(0.001, 10),  # learning_rate, epochs
        num_proc=4,
        use_gloo=True,
        verbose=2
    )
    
    # 4. Process results
    print(f'Training completed on {len(results)} workers')
    for result in results:
        print(f"Worker {result['rank']}: loss={result['final_loss']}")
```

This example demonstrates:
- Function definition with Horovod initialization
- Passing hyperparameters as arguments
- Distributed optimizer wrapping
- Parameter broadcasting
- Result collection

**Sources:** [docs/spark.rst:224-269](), [test/integration/test_spark.py:367-387]()

## Comparison with Estimator API

```mermaid
graph TB
    subgraph "API Comparison"
        RunAPI["Run API<br/>horovod.spark.run()"]
        EstimatorAPI["Estimator API<br/>KerasEstimator<br/>TorchEstimator"]
        
        RunUse["• Custom training loops<br/>• Fine-grained control<br/>• Any framework<br/>• Direct Horovod usage"]
        
        EstUse["• Standard training<br/>• Spark DataFrames<br/>• Keras/PyTorch<br/>• Automatic data loading"]
        
        RunAPI --> RunUse
        EstimatorAPI --> EstUse
    end
```

| Feature | Run API | Estimator API |
|---------|---------|---------------|
| Control Level | Low-level, full control | High-level, automated |
| Data Input | Manual loading | Automatic from DataFrame |
| Training Loop | User-defined | Predefined (model.fit) |
| Checkpointing | Manual | Automatic |
| Metrics | Manual collection | Automatic logging |
| Use Case | Custom workflows | Standard training |
| Learning Curve | Requires Horovod knowledge | Easier to start |

Choose **Run API** when you need flexibility; choose **Estimator API** when you want convenience.

**Sources:** [docs/spark.rst:13-24](), [docs/spark.rst:48-127]()

---

# Page: Ray Integration

# Ray Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/gpus.rst](docs/gpus.rst)
- [docs/index.rst](docs/index.rst)
- [docs/install.rst](docs/install.rst)
- [docs/mocks.py](docs/mocks.py)
- [docs/ray.rst](docs/ray.rst)
- [docs/summary.rst](docs/summary.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [horovod/ray/__init__.py](horovod/ray/__init__.py)
- [horovod/ray/adapter.py](horovod/ray/adapter.py)
- [horovod/ray/elastic.py](horovod/ray/elastic.py)
- [horovod/ray/runner.py](horovod/ray/runner.py)
- [horovod/ray/strategy.py](horovod/ray/strategy.py)
- [horovod/ray/utils.py](horovod/ray/utils.py)
- [horovod/ray/worker.py](horovod/ray/worker.py)
- [test/single/test_ray.py](test/single/test_ray.py)
- [test/single/test_ray_elastic.py](test/single/test_ray_elastic.py)

</details>



This page documents the integration between Horovod and [Ray](https://ray.io/), which enables distributed training on Ray clusters. Ray is a distributed computing framework that provides an API for parallel and distributed Python. The Horovod Ray integration allows you to leverage Ray's cluster management capabilities to run Horovod training jobs across multiple nodes.

## Overview of Horovod Ray Integration

The Ray integration in Horovod provides an abstraction layer that allows users to easily execute distributed training workloads on Ray clusters. Ray handles worker placement, resource allocation, and communication between nodes, while Horovod manages the distributed training coordination.

```mermaid
graph TD
    subgraph "Ray Cluster"
        subgraph "User Interface"
            RayExecutor["RayExecutor"]
            Settings["MiniSettings"]
        end
        
        subgraph "Execution Strategies"
            ColocatedStrategy["ColocatedStrategy"]
            PGStrategy["PGStrategy"]
        end
        
        subgraph "Resource Management"
            PG["Ray Placement Group"]
            Workers["BaseHorovodWorker Actors"]
        end
        
        subgraph "Horovod Core"
            Coordinator["Coordinator"]
            Rendezvous["RendezvousServer"]
            HVD["Horovod Collective Ops"]
        end
    end
    
    RayExecutor --> Settings
    RayExecutor --> Adapter["StaticAdapter/ElasticAdapter"]
    Adapter --> ColocatedStrategy
    Adapter --> PGStrategy
    
    ColocatedStrategy --> PG
    PGStrategy --> PG
    PG --> Workers
    
    RayExecutor --> Coordinator
    Coordinator --> Rendezvous
    Workers --> HVD
    
    RayExecutor -->|"execute()/run()"| Workers
```

Sources: [horovod/ray/runner.py](horovod/ray/runner.py), [horovod/ray/strategy.py](horovod/ray/strategy.py), [horovod/ray/worker.py](horovod/ray/worker.py)

## Key Components

### RayExecutor

The central component of Ray integration is the `RayExecutor` class, which serves as the main interface for running Horovod jobs on Ray. The executor is responsible for:

1. Creating Ray workers (actors)
2. Setting up the Horovod environment
3. Executing training functions across workers
4. Managing resource allocation through Ray placement groups

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Executor as "RayExecutor"
    participant Strategy as "Strategy"
    participant Worker as "BaseHorovodWorker"
    participant HVD as "Horovod"
    
    User->>Executor: create_settings(timeout_s, ...)
    User->>Executor: RayExecutor(settings, num_workers=N, use_gpu=True)
    User->>Executor: start()
    Executor->>Strategy: create_workers()
    Strategy->>+Worker: Create Ray actors
    Executor->>+Worker: start_executable()
    Worker->>Worker: Set environment variables
    User->>Executor: run(training_function)
    Executor->>Worker: Execute function on all workers
    Worker->>HVD: hvd.init()
    Worker->>HVD: Training operations
    Worker-->>Executor: Return results
    Executor-->>User: Return combined results
    User->>Executor: shutdown()
    Executor->>Strategy: shutdown()
    Strategy->>Worker: Terminate actors
```

Sources: [horovod/ray/runner.py:168-416](horovod/ray/runner.py), [test/single/test_ray.py:168-204](test/single/test_ray.py)

### Worker Management

Horovod Ray integration uses the `BaseHorovodWorker` class as the foundation for worker processes. These workers:

1. Execute on Ray actors across the cluster
2. Set up Horovod environment variables
3. Run the provided executable code or functions
4. Handle GPU allocation and device visibility

Sources: [horovod/ray/worker.py:8-66](horovod/ray/worker.py)

## Static vs Elastic Training

Horovod with Ray supports both static and elastic training:

### Static Training

Static training uses a fixed number of workers throughout the training process. This is the simplest form of distributed training and is suitable for environments where the number of resources is stable.

```python
# Example of static training
settings = RayExecutor.create_settings(timeout_s=30)
executor = RayExecutor(
    settings, 
    num_workers=4,  # Fixed number of workers
    use_gpu=True
)
executor.start()
executor.run(training_function)
executor.shutdown()
```

Sources: [test/single/test_ray.py:145-204](test/single/test_ray.py)

### Elastic Training

Elastic training allows the number of workers to change dynamically during training. This is useful in cloud environments where resources might come and go, or in autoscaling clusters.

```python
# Example of elastic training
settings = RayExecutor.create_settings(timeout_s=30)
executor = RayExecutor(
    settings,
    min_workers=2,  # Minimum number of workers required
    max_workers=8,  # Maximum number of workers to use
    use_gpu=True
)
executor.start()
executor.run(training_function)
executor.shutdown()
```

Sources: [horovod/ray/runner.py:253-262](horovod/ray/runner.py), [horovod/ray/elastic.py:150-328](horovod/ray/elastic.py)

## Placement Strategies

Ray integration provides two strategies for placing workers on a cluster:

### ColocatedStrategy

Ensures that workers are balanced across all hosts, providing optimal performance for distributed training.

- Places a specified number of workers on each host
- Guarantees that each worker on a host uses a different GPU
- Sets up proper environment variables for GPU visibility

Sources: [horovod/ray/strategy.py:66-136](horovod/ray/strategy.py)

### PGStrategy

Uses Ray's placement groups for worker allocation, which provides more flexibility in worker placement.

- Can use an existing placement group if available
- Packs workers together but doesn't guarantee balanced hosts
- Useful in multi-tenant environments or when sharing resources with other workloads

Sources: [horovod/ray/strategy.py:139-229](horovod/ray/strategy.py)

## Resource Allocation

Ray integration handles resource allocation through Ray's placement groups, which allow for fine-grained control over how resources are allocated to workers.

```mermaid
graph TD
    subgraph "Resource Allocation"
        RayExecutor -->|"Creates"| Adapter
        Adapter -->|"Uses"| Strategy["Strategy (Colocated/PG)"]
        Strategy -->|"Creates"| PlacementGroup["Ray Placement Group"]
        PlacementGroup -->|"Allocates"| Resources["CPUs/GPUs"]
        Resources -->|"Assigned to"| Workers["BaseHorovodWorker Actors"]
        
        subgraph "GPU Management"
            Workers -->|"Get GPU IDs"| GPUID["gpu_id_futures"]
            GPUID -->|"Set"| CUDA["CUDA_VISIBLE_DEVICES"]
            CUDA -->|"Enables"| NCCL["NCCL Communication"]
        end
    end
```

Sources: [horovod/ray/strategy.py:13-31](horovod/ray/strategy.py), [horovod/ray/runner.py:423-469](horovod/ray/runner.py)

## Execution Modes

The RayExecutor provides different methods to execute code on workers:

### Function Execution

The `run` method executes a provided function on all workers:

```python
def train_fn():
    import horovod.torch as hvd
    hvd.init()
    # Training code here
    return hvd.rank()

# Execute on all workers
results = executor.run(train_fn)
```

Sources: [horovod/ray/runner.py:354-376](horovod/ray/runner.py), [test/single/test_ray.py:258-276](test/single/test_ray.py)

### Remote Function Execution

The `run_remote` method is similar to `run` but returns Ray object references instead of waiting for results:

```python
# Execute and get Ray object refs
future_results = executor.run_remote(train_fn)
# Get results when needed
results = ray.get(future_results)
```

Sources: [horovod/ray/runner.py:378-396](horovod/ray/runner.py), [test/single/test_ray.py:280-299](test/single/test_ray.py)

### Stateful Execution

The executor can also maintain state across calls by using an executable class:

```python
class Trainer:
    def __init__(self, learning_rate):
        import horovod.torch as hvd
        hvd.init()
        self.model = Model()
        self.optimizer = hvd.DistributedOptimizer(
            torch.optim.SGD(self.model.parameters(), lr=learning_rate))
        
    def train_epoch(self):
        # Training code
        return loss
        
# Start executor with executable class
executor.start(executable_cls=Trainer, executable_args=[0.01])

# Execute methods on the stateful objects
results = executor.execute(lambda w: w.train_epoch())
```

Sources: [horovod/ray/runner.py:292-322](horovod/ray/runner.py), [test/single/test_ray.py:305-327](test/single/test_ray.py)

## Network Interface Selection

Proper network interface selection is critical for distributed training performance. The Ray integration provides utilities to:

1. Detect available network interfaces on all nodes
2. Choose the optimal interface for communication
3. Set appropriate environment variables for NCCL and Gloo

Sources: [horovod/ray/utils.py:36-79](horovod/ray/utils.py), [horovod/ray/utils.py:82-87](horovod/ray/utils.py)

## Setup and Configuration

### Installation

To use Horovod with Ray, you need to install Horovod with Ray support:

```bash
pip install 'horovod[ray]'
```

### Basic Configuration

The `RayExecutor.create_settings()` method provides a way to configure the execution environment:

```python
settings = RayExecutor.create_settings(
    timeout_s=30,                    # Timeout for Gloo rendezvous
    placement_group_timeout_s=100,   # Timeout for placement group creation
    ssh_identity_file=None,          # SSH identity file for communication
    nics=None                        # Network interfaces for communication
)
```

Sources: [horovod/ray/runner.py:210-241](horovod/ray/runner.py)

## Using with Ray Client

Ray integration works seamlessly with Ray Client, which allows you to connect to a remote Ray cluster:

```python
# Connect to a remote Ray cluster
ray.init(address="ray://my-cluster-address:10001")

# Use RayExecutor as normal
executor = RayExecutor(settings, num_workers=4, use_gpu=True)
executor.start()
executor.run(train_fn)
executor.shutdown()
```

Sources: [test/single/test_ray.py:419-436](test/single/test_ray.py)

## Limitations

- The Ray integration currently only supports the Gloo backend for communication.
- Resource allocation assumes homogeneous nodes (same CPU/GPU configuration) for optimal performance.
- `ElasticRayExecutor` is deprecated as of v0.24.0 in favor of the unified `RayExecutor` API.

Sources: [docs/ray.rst:10-11](docs/ray.rst), [horovod/ray/elastic.py:184-186](horovod/ray/elastic.py)

## Examples

Here's a complete example of using RayExecutor for distributed training with PyTorch:

```python
import ray
import torch
import horovod.torch as hvd
from horovod.ray import RayExecutor

# Define the training function
def train_func():
    hvd.init()
    
    # Set up PyTorch with Horovod
    torch.cuda.set_device(hvd.local_rank())
    model = torch.nn.Sequential(torch.nn.Linear(2, 2))
    optimizer = torch.optim.SGD(model.parameters(), lr=0.01 * hvd.size())
    optimizer = hvd.DistributedOptimizer(optimizer)
    
    # Broadcast parameters from rank 0 to all other processes
    hvd.broadcast_parameters(model.state_dict(), root_rank=0)
    hvd.broadcast_optimizer_state(optimizer, root_rank=0)
    
    # Training loop
    for epoch in range(10):
        # Your training code here
        pass
        
    return hvd.rank()

# Initialize Ray
ray.init(address="auto")  # Connect to an existing Ray cluster or start a local one

# Create RayExecutor
settings = RayExecutor.create_settings(timeout_s=30)
executor = RayExecutor(
    settings,
    num_workers=4,
    use_gpu=True
)

# Start the executor
executor.start()

# Run the training function
results = executor.run(train_func)
print(f"Results from all workers: {results}")

# Shutdown the executor
executor.shutdown()
```

Sources: [test/single/test_ray.py:330-384](test/single/test_ray.py)

---

# Page: RayExecutor

# RayExecutor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mocks.py](docs/mocks.py)
- [docs/ray.rst](docs/ray.rst)
- [horovod/ray/__init__.py](horovod/ray/__init__.py)
- [horovod/ray/adapter.py](horovod/ray/adapter.py)
- [horovod/ray/elastic.py](horovod/ray/elastic.py)
- [horovod/ray/runner.py](horovod/ray/runner.py)
- [horovod/ray/strategy.py](horovod/ray/strategy.py)
- [horovod/ray/utils.py](horovod/ray/utils.py)
- [horovod/ray/worker.py](horovod/ray/worker.py)
- [test/single/test_ray.py](test/single/test_ray.py)
- [test/single/test_ray_elastic.py](test/single/test_ray_elastic.py)

</details>



## Purpose and Scope

`RayExecutor` is the primary interface for running static (non-elastic) Horovod distributed training jobs on Ray clusters. It manages the allocation of Ray actors as Horovod workers, establishes the Horovod ring communication topology, and executes training functions across all workers in a coordinated manner.

For elastic training with dynamic scaling capabilities, see [ElasticRayExecutor](#7.2). For general Ray integration concepts, see [Ray Integration](#7).

This document covers:
- Architecture and component relationships
- Worker placement strategies
- Configuration and initialization
- Execution patterns (stateless and stateful)
- Lifecycle management

**Sources:** [horovod/ray/runner.py:168-422](), [horovod/ray/__init__.py:1-6]()

## Architecture Overview

The `RayExecutor` orchestrates multiple components to create a distributed Horovod training environment on Ray:

```mermaid
graph TB
    subgraph "User Code"
        USER["User Training Script"]
    end
    
    subgraph "RayExecutor (runner.py:168-422)"
        EXECUTOR["RayExecutor<br/>Main API"]
        SETTINGS["MiniSettings<br/>(runner.py:20-43)"]
        PARAMS["StaticParams<br/>(runner.py:132-167)"]
    end
    
    subgraph "Adapter Layer (runner.py:424-662)"
        ADAPTER["StaticAdapter<br/>Execution coordinator"]
        STRATEGY["Strategy<br/>(ColocatedStrategy / PGStrategy)"]
    end
    
    subgraph "Coordination"
        COORD["Coordinator<br/>(runner.py:45-130)"]
        RENDEZ["RendezvousServer<br/>Gloo rendezvous"]
    end
    
    subgraph "Ray Workers"
        WORKER1["BaseHorovodWorker<br/>Actor 1"]
        WORKER2["BaseHorovodWorker<br/>Actor 2"]
        WORKERN["BaseHorovodWorker<br/>Actor N"]
    end
    
    USER --> EXECUTOR
    EXECUTOR --> SETTINGS
    EXECUTOR --> PARAMS
    EXECUTOR --> ADAPTER
    
    ADAPTER --> STRATEGY
    ADAPTER --> COORD
    COORD --> RENDEZ
    
    STRATEGY --> WORKER1
    STRATEGY --> WORKER2
    STRATEGY --> WORKERN
    
    COORD --> WORKER1
    COORD --> WORKER2
    COORD --> WORKERN
```

**Sources:** [horovod/ray/runner.py:1-662](), [horovod/ray/worker.py:1-66]()

## Core Components

### RayExecutor Class

The `RayExecutor` class serves as the main entry point for users. It provides a unified interface regardless of whether the user is running in Ray client mode or directly on the Ray cluster.

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__` | Initialize executor with settings and resource parameters | None |
| `create_settings` | Static method to create `MiniSettings` object | `MiniSettings` |
| `start` | Allocate workers and establish Horovod ring | None |
| `execute` | Run function with stateful executable instance | `List[Any]` |
| `run` | Run function with arbitrary args/kwargs | `List[Any]` |
| `run_remote` | Run function and return Ray ObjectRefs | `List[ObjectRef]` |
| `execute_single` | Run function on rank 0 worker only | `Any` |
| `shutdown` | Tear down workers and cleanup resources | None |

**Sources:** [horovod/ray/runner.py:168-422]()

### StaticAdapter

The `StaticAdapter` implements the actual orchestration logic for non-elastic training. It is responsible for:
- Creating and configuring Ray actors as Horovod workers
- Selecting and applying placement strategies
- Establishing the rendezvous server for Horovod coordination
- Distributing environment variables to workers
- Executing user functions across workers

**Sources:** [horovod/ray/runner.py:424-662]()

### Coordinator

The `Coordinator` manages worker registration and rendezvous setup:

```mermaid
graph LR
    subgraph "Coordinator (runner.py:45-130)"
        REG["register()<br/>Record hostname, node_id, rank"]
        FINAL["finalize_registration()<br/>Compute cross-rank/local-rank"]
        RENDEZ["establish_rendezvous()<br/>Start RendezvousServer"]
    end
    
    WORKERS["Workers"] --> REG
    REG --> FINAL
    FINAL --> ENV["Environment Variables<br/>HOROVOD_CROSS_RANK<br/>HOROVOD_LOCAL_RANK<br/>etc."]
    RENDEZ --> GLOO["Gloo Rendezvous<br/>HOROVOD_GLOO_RENDEZVOUS_ADDR<br/>HOROVOD_GLOO_RENDEZVOUS_PORT"]
```

The coordinator computes cross-rank and local-rank assignments:
- **Local Rank**: Position within a node (0, 1, 2, ... for workers on same node)
- **Cross Rank**: Position across nodes (worker's rank among same local-rank positions on different nodes)
- **Local Size**: Number of workers on the same node
- **Cross Size**: Number of nodes that have workers at this local rank

**Sources:** [horovod/ray/runner.py:45-130](), [test/single/test_ray.py:79-144]()

## Configuration

### MiniSettings

`MiniSettings` provides configuration for Ray-based Horovod execution:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `nics` | `set` | `None` | Network interfaces for communication |
| `verbose` | `int` | `1` | Verbosity level |
| `key` | `str` | auto-generated | Secret key for secure communication |
| `timeout_s` | `int` | `300` | Timeout for startup |
| `placement_group_timeout_s` | `int` | `100` | Timeout for Ray placement group creation |
| `elastic` | `bool` | `False` | Whether this is elastic mode |

**Sources:** [horovod/ray/runner.py:20-43]()

### StaticParams

`StaticParams` defines worker allocation parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_workers` | `int` | Total number of workers (mutually exclusive with `num_hosts`) |
| `num_hosts` | `int` | Number of machines for balanced distribution |
| `num_workers_per_host` | `int` | Workers per machine (used with `num_hosts`) |
| `cpus_per_worker` | `int` | CPU resources per worker |
| `use_gpu` | `bool` | Whether to allocate GPUs |
| `gpus_per_worker` | `int` | GPU resources per worker |
| `use_current_placement_group` | `bool` | Whether to inherit existing placement group |

**Sources:** [horovod/ray/runner.py:132-167]()

## Placement Strategies

`RayExecutor` supports two placement strategies for distributing workers across the Ray cluster:

```mermaid
graph TB
    subgraph "Strategy Selection (runner.py:479-504)"
        DECISION{"num_hosts specified<br/>OR<br/>existing placement group?"}
    end
    
    subgraph "PGStrategy (strategy.py:139-224)"
        PG_DESC["Placement: PACK<br/>Workers co-located<br/>No balance guarantee"]
        PG_PG["Uses/Creates<br/>Placement Group"]
        PG_WORKERS["N workers<br/>distributed by Ray"]
    end
    
    subgraph "ColocatedStrategy (strategy.py:66-137)"
        COL_DESC["Placement: STRICT_SPREAD<br/>Balanced across hosts<br/>Equal workers per host"]
        COL_PG["Creates<br/>Placement Group"]
        COL_WORKERS["num_hosts × num_workers_per_host<br/>workers"]
    end
    
    DECISION -->|"num_workers<br/>or PG exists"| PG_DESC
    DECISION -->|"num_hosts specified"| COL_DESC
    
    PG_DESC --> PG_PG --> PG_WORKERS
    COL_DESC --> COL_PG --> COL_WORKERS
```

### ColocatedStrategy

Used when `num_hosts` is specified. Ensures balanced worker distribution across machines.

**Key Characteristics:**
- Creates placement group with `STRICT_SPREAD` strategy
- Guarantees `num_workers_per_host` workers on each of `num_hosts` machines
- Each bundle in placement group corresponds to one host
- All workers on same host share `CUDA_VISIBLE_DEVICES` for IPC optimization

**Sources:** [horovod/ray/strategy.py:66-137](), [horovod/ray/runner.py:497-504]()

### PGStrategy

Used when `num_workers` is specified or when an existing placement group is detected.

**Key Characteristics:**
- Creates placement group with `PACK` strategy (or uses existing one)
- Workers may be unevenly distributed across hosts
- Better for utilizing existing Ray placement groups
- Can inherit current placement group (default behavior)

**Sources:** [horovod/ray/strategy.py:139-224](), [horovod/ray/runner.py:481-496]()

## Initialization and Startup

The startup process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant RayExecutor
    participant StaticAdapter
    participant Strategy
    participant Coordinator
    participant Workers
    
    User->>RayExecutor: __init__(settings, num_workers=4)
    User->>RayExecutor: start()
    RayExecutor->>StaticAdapter: _initialize_adapter()
    RayExecutor->>StaticAdapter: start()
    
    StaticAdapter->>Strategy: _create_strategy()
    StaticAdapter->>Coordinator: Coordinator(settings)
    StaticAdapter->>Strategy: create_workers()
    Strategy->>Workers: Create Ray actors
    
    StaticAdapter->>Workers: hostname.remote()
    StaticAdapter->>Workers: node_id.remote()
    
    loop For each worker
        StaticAdapter->>Coordinator: register(hostname, node_id, rank)
    end
    
    StaticAdapter->>Coordinator: finalize_registration()
    Coordinator->>StaticAdapter: rank_to_info dict
    
    StaticAdapter->>Workers: update_env_vars(HOROVOD_CROSS_RANK, etc.)
    
    StaticAdapter->>Coordinator: establish_rendezvous()
    Coordinator->>Coordinator: Start RendezvousServer
    Coordinator->>StaticAdapter: Rendezvous env vars
    
    StaticAdapter->>StaticAdapter: detect_nics()
    StaticAdapter->>Workers: update_env_vars(HOROVOD_GLOO_IFACE, etc.)
    
    opt If executable_cls provided
        StaticAdapter->>Workers: start_executable(executable_cls, args, kwargs)
    end
```

**Sources:** [horovod/ray/runner.py:292-322](), [horovod/ray/runner.py:506-561]()

### Environment Variables Set by Coordinator

After worker registration, each worker receives the following environment variables:

| Variable | Description | Example |
|----------|-------------|---------|
| `HOROVOD_RANK` | Global rank of worker | `0`, `1`, `2`, ... |
| `HOROVOD_SIZE` | Total number of workers | `4` |
| `HOROVOD_LOCAL_RANK` | Rank within the node | `0`, `1` |
| `HOROVOD_LOCAL_SIZE` | Workers on same node | `2` |
| `HOROVOD_CROSS_RANK` | Rank across nodes at same local position | `0`, `1` |
| `HOROVOD_CROSS_SIZE` | Number of nodes with this local rank | `2` |
| `HOROVOD_GLOO_RENDEZVOUS_ADDR` | Rendezvous server IP address | `10.0.0.1` |
| `HOROVOD_GLOO_RENDEZVOUS_PORT` | Rendezvous server port | `12345` |
| `HOROVOD_CONTROLLER` | Backend controller | `gloo` |
| `HOROVOD_CPU_OPERATIONS` | CPU operations backend | `gloo` |
| `HOROVOD_GLOO_IFACE` | Network interface | `eth0` |
| `CUDA_VISIBLE_DEVICES` | GPU device IDs (if GPU) | `0,1,2,3` |

**Sources:** [horovod/ray/runner.py:96-100](), [horovod/ray/runner.py:123-129](), [horovod/ray/runner.py:541-558]()

## Execution Modes

`RayExecutor` supports two execution patterns:

### Stateless Execution with `run()`

The `run()` method executes a function with arbitrary arguments on all workers:

```python
def training_function(num_epochs):
    import horovod.torch as hvd
    hvd.init()
    # Training logic
    return hvd.rank() * num_epochs

executor = RayExecutor(settings, num_workers=4, use_gpu=True)
executor.start()
results = executor.run(training_function, args=[10])
# results = [0, 10, 20, 30]
executor.shutdown()
```

**Key Points:**
- Function is serialized and sent to all workers
- `hvd.init()` must be called inside the function
- Returns list of results from all workers
- Function cannot maintain state between calls

**Sources:** [horovod/ray/runner.py:354-376](), [test/single/test_ray.py:258-275]()

### Stateful Execution with `execute()`

The `execute()` method works with a stateful executable class instantiated on each worker:

```python
class TrainingExecutable:
    def __init__(self, learning_rate):
        import horovod.torch as hvd
        hvd.init()
        self.model = create_model()
        self.optimizer = hvd.DistributedOptimizer(...)
        self.lr = learning_rate
    
    def train_epoch(self):
        # Training logic using self.model
        return loss

executor = RayExecutor(settings, num_workers=4, use_gpu=True)
executor.start(executable_cls=TrainingExecutable, 
               executable_args=[0.001])

# Execute multiple training steps while maintaining state
for epoch in range(10):
    losses = executor.execute(lambda worker: worker.train_epoch())

# Get final model weights
weights = executor.execute(lambda worker: worker.model.state_dict())
executor.shutdown()
```

**Key Points:**
- Executable class is instantiated once on each worker during `start()`
- State persists across multiple `execute()` calls
- `hvd.init()` should be called in executable's `__init__`
- Better for iterative training with state preservation

**Sources:** [horovod/ray/runner.py:336-352](), [horovod/ray/runner.py:563-577](), [test/single/test_ray.py:305-328]()

### Remote Execution with `run_remote()`

Returns Ray ObjectRefs for asynchronous execution:

```python
executor.start()
object_refs = executor.run_remote(training_function, args=[10])
# Do other work...
results = ray.get(object_refs)
```

**Sources:** [horovod/ray/runner.py:378-396](), [test/single/test_ray.py:281-299]()

### Single Worker Execution with `execute_single()`

Executes function only on rank 0 worker:

```python
result = executor.execute_single(lambda worker: worker.get_model_summary())
```

**Sources:** [horovod/ray/runner.py:398-409](), [horovod/ray/runner.py:643-653]()

## GPU Support

When `use_gpu=True`, the executor automatically configures GPU visibility:

```mermaid
graph TB
    subgraph "GPU Configuration Flow"
        START["use_gpu=True<br/>gpus_per_worker=1"]
        
        CREATE["Strategy creates workers<br/>with GPU resources"]
        
        COLLECT["Collect GPU IDs<br/>worker.get_gpu_ids()"]
        
        GROUP["Group workers by node<br/>node_workers dict"]
        
        AGGREGATE["Aggregate GPU IDs per node<br/>[0,1,2,3]"]
        
        SET["Set CUDA_VISIBLE_DEVICES<br/>on all workers on node"]
        
        IPC["Enables CUDA IPC<br/>for better performance"]
    end
    
    START --> CREATE --> COLLECT --> GROUP --> AGGREGATE --> SET --> IPC
```

**Rationale:** By setting `CUDA_VISIBLE_DEVICES` to include all GPUs on a node (not just the assigned GPU), CUDA can detect adjacent devices and use Inter-Process Communication (IPC) for optimized communication.

**Sources:** [horovod/ray/strategy.py:114-134](), [horovod/ray/strategy.py:193-215](), [test/single/test_ray.py:166-204]()

## Ray Client Support

`RayExecutor` transparently supports Ray Client mode for remote cluster execution:

```python
import ray
from horovod.ray import RayExecutor

# Connect to remote cluster
ray.init(address="ray://remote-cluster:10001")

# RayExecutor automatically detects client mode
executor = RayExecutor(settings, num_workers=4)
executor.start()
results = executor.run(training_function)
executor.shutdown()
```

**Implementation Details:**
- Detects Ray client mode with `ray.util.client.ray.is_connected()`
- If in client mode, creates remote adapter: `RemoteAdapter.remote()`
- All method calls are automatically wrapped with `ray.get()`
- User code remains identical for client and direct modes

**Sources:** [horovod/ray/runner.py:324-334](), [horovod/ray/runner.py:417-421](), [test/single/test_ray.py:419-436]()

## Placement Group Integration

`RayExecutor` can integrate with existing Ray placement groups:

```python
import ray
from horovod.ray import RayExecutor

# Create placement group in parent actor
pg = ray.util.placement_group([{"CPU": 1, "GPU": 1}] * 4, strategy="PACK")
ray.get(pg.ready())

@ray.remote
class TrainingActor:
    def train(self):
        # RayExecutor inherits the placement group
        executor = RayExecutor(
            settings, 
            num_workers=4, 
            use_gpu=True,
            use_current_placement_group=True  # Default
        )
        executor.start()
        results = executor.run(training_fn)
        executor.shutdown()
        return results

# Actor inherits placement group
actor = TrainingActor.options(
    placement_group=pg,
    placement_group_capture_child_tasks=True
).remote()
results = ray.get(actor.train.remote())
```

**Sources:** [horovod/ray/runner.py:481-488](), [test/single/test_ray.py:387-416]()

## Error Handling and Timeouts

The executor implements several timeout mechanisms:

| Timeout Type | Setting | Default | Purpose |
|--------------|---------|---------|---------|
| Placement Group Timeout | `placement_group_timeout_s` | 100s | Ray placement group creation |
| Start Timeout | `timeout_s` | 300s | Overall Horovod initialization |
| Rendezvous Timeout | `start_timeout` | 300s | Gloo rendezvous establishment |

**Infeasible Placement Example:**
```python
# Cluster has only 2 CPUs
executor = RayExecutor(settings, num_workers=4)
try:
    executor.start()  # Raises TimeoutError after placement_group_timeout_s
except TimeoutError:
    print("Cannot allocate 4 workers on cluster with 2 CPUs")
```

**Sources:** [horovod/ray/runner.py:32-42](), [horovod/ray/strategy.py:13-29](), [test/single/test_ray.py:151-163]()

## Lifecycle Management

### Complete Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: RayExecutor(settings, ...)
    Created --> Initialized: _initialize_adapter()
    Initialized --> Started: start(executable_cls)
    Started --> Executing: run() / execute()
    Executing --> Executing: Multiple calls
    Executing --> ShuttingDown: shutdown()
    ShuttingDown --> [*]
    
    note right of Started
        Workers created
        Rendezvous established
        Environment configured
    end note
    
    note right of Executing
        Training functions
        executed across workers
    end note
```

### Shutdown Process

```python
executor.shutdown()
```

The shutdown process:
1. Deletes all worker actors
2. Removes placement group (if created by executor)
3. Stops rendezvous server
4. Cleans up coordinator resources

**Sources:** [horovod/ray/runner.py:411-415](), [horovod/ray/runner.py:655-661](), [horovod/ray/strategy.py:58-63]()

## Usage Examples

### Basic Training Example

```python
import ray
from horovod.ray import RayExecutor

def train():
    import torch
    import horovod.torch as hvd
    
    hvd.init()
    
    # Create model and optimizer
    model = torch.nn.Linear(10, 1)
    optimizer = torch.optim.SGD(model.parameters(), lr=0.01)
    optimizer = hvd.DistributedOptimizer(optimizer)
    
    # Broadcast initial parameters
    hvd.broadcast_parameters(model.state_dict(), root_rank=0)
    
    # Training loop
    for epoch in range(10):
        # Training step
        pass
    
    return hvd.rank()

# Initialize Ray
ray.init(address="auto")

# Create settings
settings = RayExecutor.create_settings(timeout_s=30)

# Create executor
executor = RayExecutor(
    settings,
    num_workers=4,
    cpus_per_worker=2,
    use_gpu=True,
    gpus_per_worker=1
)

# Start workers
executor.start()

# Run training
results = executor.run(train)
print(f"Ranks: {results}")  # [0, 1, 2, 3]

# Cleanup
executor.shutdown()
```

**Sources:** [test/single/test_ray.py:330-384](), [docs/ray.rst:30-66]()

### Balanced Multi-Host Example

```python
# Ensure 2 workers on each of 3 hosts
executor = RayExecutor(
    settings,
    num_hosts=3,
    num_workers_per_host=2,
    use_gpu=True
)
executor.start()
results = executor.run(training_function)
executor.shutdown()
```

**Sources:** [test/single/test_ray.py:218-229]()

### Custom Network Interface

```python
settings = RayExecutor.create_settings(
    timeout_s=30,
    nics={"eth0"}  # Specify network interface
)
executor = RayExecutor(settings, num_workers=4)
```

**Sources:** [horovod/ray/runner.py:210-240]()

## Comparison: RayExecutor vs ElasticRayExecutor

| Feature | RayExecutor | ElasticRayExecutor |
|---------|-------------|-------------------|
| Worker count | Fixed at start | Dynamic scaling |
| Fault tolerance | No automatic recovery | Automatic recovery |
| Scaling | No runtime scaling | Runtime scale up/down |
| Use case | Static clusters | Autoscaling clusters |
| Complexity | Simpler | More complex |
| Min/max workers | Exact count | Range specification |
| Discovery | Not needed | Required |

For elastic training scenarios, see [ElasticRayExecutor](#7.2).

**Sources:** [horovod/ray/runner.py:168-207](), [horovod/ray/elastic.py:150-185]()

## Implementation Notes

### Remote vs Local Adapter

The executor automatically handles Ray client mode:
- **Local mode:** Adapter is created directly in current process
- **Client mode:** Adapter is created as remote Ray actor
- All method calls go through `_maybe_call_ray()` wrapper
- `_is_remote` flag tracks which mode is active

**Sources:** [horovod/ray/runner.py:324-334](), [horovod/ray/runner.py:417-421]()

### Cross-Rank Calculation

The coordinator calculates cross-rank to enable efficient cross-node communication patterns:

```python
# Example with 3 nodes, 4 workers per node
# Node A: ranks 0, 1, 2, 3
# Node B: ranks 4, 5, 6, 7
# Node C: ranks 8, 9, 10, 11

# Workers at local_rank=0: [0, 4, 8]
# - Rank 0: cross_rank=0, cross_size=3
# - Rank 4: cross_rank=1, cross_size=3
# - Rank 8: cross_rank=2, cross_size=3

# Workers at local_rank=1: [1, 5, 9]
# - Rank 1: cross_rank=0, cross_size=3
# - Rank 5: cross_rank=1, cross_size=3
# - Rank 9: cross_rank=2, cross_size=3
```

**Sources:** [horovod/ray/runner.py:82-101](), [test/single/test_ray.py:103-144]()

---

# Page: ElasticRayExecutor

# ElasticRayExecutor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mocks.py](docs/mocks.py)
- [docs/ray.rst](docs/ray.rst)
- [horovod/ray/__init__.py](horovod/ray/__init__.py)
- [horovod/ray/adapter.py](horovod/ray/adapter.py)
- [horovod/ray/elastic.py](horovod/ray/elastic.py)
- [horovod/ray/runner.py](horovod/ray/runner.py)
- [horovod/ray/strategy.py](horovod/ray/strategy.py)
- [horovod/ray/utils.py](horovod/ray/utils.py)
- [horovod/ray/worker.py](horovod/ray/worker.py)
- [test/single/test_ray.py](test/single/test_ray.py)
- [test/single/test_ray_elastic.py](test/single/test_ray_elastic.py)

</details>



## Purpose and Scope

`ElasticRayExecutor` provides elastic, fault-tolerant distributed training capabilities on Ray clusters with dynamic scaling. Unlike static training jobs where the number of workers is fixed, elastic training can adapt to changing cluster resources by adding or removing workers as nodes become available or unavailable.

**Note**: As of version 0.25.0, the standalone `ElasticRayExecutor` class is deprecated. The recommended approach is to use `RayExecutor` with elastic parameters (`min_workers`, `max_workers`). This page covers both approaches.

For static (non-elastic) Ray training, see [RayExecutor](#7.1). For general elastic training concepts, see [Elastic Training](#4.5).

Sources: [horovod/ray/elastic.py:150-186](), [horovod/ray/runner.py:260-278]()

---

## Architecture Overview

### Unified Elastic and Static Execution

The Horovod Ray integration provides a unified API through `RayExecutor` that supports both static and elastic workloads based on the parameters provided.

```mermaid
graph TB
    User["User Training Code"]
    
    RayExecutor["RayExecutor<br/>(Unified Entry Point)"]
    
    StaticParams["StaticParams<br/>num_workers set"]
    ElasticParams["ElasticParams<br/>min_workers set"]
    
    StaticAdapter["StaticAdapter<br/>(Fixed Workers)"]
    ElasticAdapter["ElasticAdapter<br/>(Dynamic Workers)"]
    
    Coordinator["Coordinator<br/>Static Rendezvous"]
    ElasticDriver["ElasticDriver<br/>Dynamic Discovery"]
    
    RayHostDiscovery["RayHostDiscovery<br/>Cluster State Monitor"]
    
    RayWorkers["Ray Actors<br/>(BaseHorovodWorker)"]
    
    User --> RayExecutor
    
    RayExecutor --> StaticParams
    RayExecutor --> ElasticParams
    
    StaticParams --> StaticAdapter
    ElasticParams --> ElasticAdapter
    
    StaticAdapter --> Coordinator
    ElasticAdapter --> ElasticDriver
    
    ElasticDriver --> RayHostDiscovery
    RayHostDiscovery --> |"Discovers Available<br/>Nodes & Slots"| ElasticDriver
    
    StaticAdapter --> RayWorkers
    ElasticAdapter --> RayWorkers
    
    style RayExecutor fill:#f9f9f9
    style ElasticDriver fill:#f9f9f9
    style RayHostDiscovery fill:#f9f9f9
```

**Parameter-Based Mode Selection**

| Parameters | Mode | Adapter Class |
|------------|------|---------------|
| `num_workers` specified | Static | `StaticAdapter` |
| `min_workers` specified | Elastic | `ElasticAdapter` |
| Both specified | Error | N/A |

Sources: [horovod/ray/runner.py:260-290](), [horovod/ray/elastic.py:150-186]()

---

## Key Components

### RayExecutor with Elastic Parameters

When `min_workers` is provided to `RayExecutor`, it creates an elastic training job using `ElasticParams`.

```python
# Creating an elastic job
executor = RayExecutor(
    settings,
    min_workers=2,      # Minimum workers required
    max_workers=8,      # Maximum workers allowed
    reset_limit=10,     # Max scale up/down events
    elastic_timeout=600 # Timeout for elastic init
)
```

**ElasticParams Dataclass** [horovod/ray/elastic_v2.py]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `min_workers` | int | Minimum number of workers to continue training |
| `max_workers` | int | Maximum number of workers (unbounded if None) |
| `reset_limit` | int | Maximum number of scaling events before termination |
| `cooldown_range` | List[int] | Time range between scaling events |
| `elastic_timeout` | int | Timeout for elastic initialization (default: 600s) |
| `override_discovery` | bool | Auto-provide discovery mechanism |

Sources: [horovod/ray/runner.py:242-290](), [horovod/ray/elastic_v2.py]()

### RayHostDiscovery

`RayHostDiscovery` implements the `HostDiscovery` interface to dynamically discover available hosts and slots in the Ray cluster.

```mermaid
graph LR
    RayHostDiscovery["RayHostDiscovery"]
    
    RayNodes["ray.nodes()"]
    Resources["Node Resources<br/>(CPU, GPU)"]
    
    HostMapping["Host Mapping<br/>{hostname: slots}"]
    
    RayHostDiscovery --> |"Query"| RayNodes
    RayNodes --> Resources
    Resources --> |"Calculate Slots"| RayHostDiscovery
    RayHostDiscovery --> HostMapping
```

**Slot Calculation Logic**

The number of slots per host is calculated based on available resources:

```
cpu_slots = available_CPUs // cpus_per_slot
gpu_slots = available_GPUs // gpus_per_slot  # if use_gpu=True
final_slots = min(cpu_slots, gpu_slots)      # if use_gpu=True
final_slots = cpu_slots                       # if use_gpu=False
```

Sources: [horovod/ray/elastic.py:39-71]()

### ElasticDriver Integration

The elastic executor integrates with Horovod's core `ElasticDriver` to manage worker lifecycle and handle scaling events.

```mermaid
graph TB
    ElasticRayExecutor["ElasticRayExecutor"]
    
    RendezvousServer["RendezvousServer<br/>Coordination Service"]
    ElasticDriver["ElasticDriver<br/>Worker Lifecycle Manager"]
    RayHostDiscovery["RayHostDiscovery<br/>Cluster Discovery"]
    
    WorkerLoop["Worker Spawn Loop"]
    RayActors["Ray Actor Workers<br/>(BaseHorovodWorker)"]
    
    Queue["Ray Queue<br/>Callback Communication"]
    
    ElasticRayExecutor --> RendezvousServer
    ElasticRayExecutor --> ElasticDriver
    ElasticRayExecutor --> RayHostDiscovery
    
    ElasticDriver --> |"Monitors"| RayHostDiscovery
    ElasticDriver --> |"Manages"| WorkerLoop
    
    WorkerLoop --> |"Creates"| RayActors
    RayActors --> |"Logs via"| Queue
    
    RendezvousServer --> |"Coordinates"| RayActors
```

Sources: [horovod/ray/elastic.py:285-318]()

---

## Execution Workflow

### Elastic Training Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant ElasticRayExecutor
    participant RendezvousServer
    participant ElasticDriver
    participant RayHostDiscovery
    participant WorkerActors
    
    User->>ElasticRayExecutor: start()
    ElasticRayExecutor->>RendezvousServer: Create rendezvous server
    ElasticRayExecutor->>ElasticDriver: Initialize driver
    ElasticRayExecutor->>RayHostDiscovery: wait_for_available_slots(num_proc)
    RayHostDiscovery-->>ElasticRayExecutor: Available hosts
    ElasticRayExecutor->>ElasticRayExecutor: Detect NICs
    ElasticRayExecutor->>ElasticRayExecutor: Create run_env_vars
    
    User->>ElasticRayExecutor: run(training_fn, callbacks)
    ElasticRayExecutor->>ElasticDriver: start(spawn_worker_fn)
    
    loop Worker Lifecycle
        ElasticDriver->>RayHostDiscovery: find_available_hosts_and_slots()
        RayHostDiscovery-->>ElasticDriver: Current cluster state
        ElasticDriver->>WorkerActors: Create/destroy workers
        WorkerActors->>WorkerActors: Execute training_fn
        WorkerActors->>RendezvousServer: Coordinate via Gloo
        WorkerActors->>ElasticRayExecutor: Log via Ray Queue
    end
    
    ElasticDriver-->>ElasticRayExecutor: Training results
    ElasticRayExecutor-->>User: Return results
```

Sources: [horovod/ray/elastic.py:285-479]()

### Worker Creation and Execution

The elastic executor creates workers dynamically using a spawn function:

```mermaid
graph TB
    SpawnFn["_create_spawn_worker_fn()"]
    
    SlotInfo["Slot Info<br/>(hostname, rank, local_rank)"]
    RemoteWorker["Ray Remote Worker<br/>BaseHorovodWorker"]
    
    EnvVars["Environment Variables<br/>(HOROVOD_*, CUDA_*)"]
    Queue["Ray Queue"]
    
    TrainingFn["User Training Function<br/>worker_fn()"]
    Results["Results List<br/>(rank, return_value)"]
    
    SpawnFn --> |"Receives"| SlotInfo
    SpawnFn --> |"Creates"| RemoteWorker
    SpawnFn --> |"Sets"| EnvVars
    RemoteWorker --> |"Receives"| Queue
    RemoteWorker --> |"Executes"| TrainingFn
    TrainingFn --> |"Appends to"| Results
    
    SpawnFn --> |"Returns worker_loop<br/>closure"| WorkerLoop["worker_loop(slot_info, events)"]
```

**Key Environment Variables Set Per Worker**

| Variable | Source | Purpose |
|----------|--------|---------|
| `HOROVOD_RANK` | Slot info | Global rank |
| `HOROVOD_SIZE` | Slot info | World size |
| `HOROVOD_LOCAL_RANK` | Slot info | Local rank on node |
| `HOROVOD_LOCAL_SIZE` | Slot info | Workers per node |
| `HOROVOD_GLOO_RENDEZVOUS_ADDR` | Run env | Rendezvous address |
| `HOROVOD_GLOO_RENDEZVOUS_PORT` | Run env | Rendezvous port |
| `CUDA_VISIBLE_DEVICES` | Worker creation | GPU device IDs |

Sources: [horovod/ray/elastic.py:342-392]()

---

## Resource Management

### GPU Resource Allocation

The elastic executor manages GPU resources by:
1. Detecting available GPUs per node via Ray's resource tracking
2. Allocating GPU slots based on `gpus_per_slot` parameter
3. Setting `CUDA_VISIBLE_DEVICES` for each worker

```mermaid
graph LR
    Node["Ray Node<br/>Resources"]
    
    Discovery["RayHostDiscovery"]
    
    Calculate["Calculate Slots<br/>gpu_slots = GPUs / gpus_per_slot"]
    
    Workers["Worker Actors"]
    
    CUDA["CUDA_VISIBLE_DEVICES<br/>Environment Variable"]
    
    Node --> |"Query Resources"| Discovery
    Discovery --> Calculate
    Calculate --> |"Allocate"| Workers
    Workers --> |"Set"| CUDA
```

**Example Resource Calculation**

```
Node has: 4 GPUs, 16 CPUs
gpus_per_slot = 2
cpus_per_slot = 4

gpu_slots = 4 / 2 = 2
cpu_slots = 16 / 4 = 4
final_slots = min(2, 4) = 2

Result: 2 workers on this node
Worker 0: CUDA_VISIBLE_DEVICES="0,1,2,3"
Worker 1: CUDA_VISIBLE_DEVICES="0,1,2,3"
```

Sources: [horovod/ray/elastic.py:318-340](), [horovod/ray/elastic.py:44-64]()

### Network Interface Detection

The elastic executor uses the same NIC detection mechanism as the static executor:

```python
nics = detect_nics(
    settings,
    all_host_names=current_hosts.host_assignment_order,
)
```

The detected NICs are converted to environment variables:
- `HOROVOD_GLOO_IFACE`: First detected interface
- `NCCL_SOCKET_IFNAME`: Comma-separated list of interfaces

Sources: [horovod/ray/elastic.py:308-316](), [horovod/ray/utils.py:36-79]()

---

## Usage Patterns

### Creating an Elastic Training Job

**Modern Approach (Recommended):**

```python
from horovod.ray import RayExecutor
import ray

ray.init(address="auto")

settings = RayExecutor.create_settings(timeout_s=30)

# Elastic parameters
executor = RayExecutor(
    settings,
    min_workers=2,           # Minimum required workers
    max_workers=8,           # Maximum allowed workers  
    reset_limit=5,           # Max scaling events
    elastic_timeout=600,     # Elastic init timeout
    cpus_per_worker=4,
    use_gpu=True,
    gpus_per_worker=1
)

executor.start()

def training_function():
    import horovod.torch as hvd
    hvd.init()
    
    @hvd.elastic.run
    def train(state):
        # Training loop with state.commit()
        for state.epoch in range(state.epoch, epochs):
            # ... training code ...
            state.commit()
    
    state = hvd.elastic.TorchState(model, optimizer, batch=0, epoch=0)
    train(state)

results = executor.run(training_function)
executor.shutdown()
```

**Legacy Approach (Deprecated):**

```python
from horovod.ray import ElasticRayExecutor

settings = ElasticRayExecutor.create_settings(
    min_num_proc=2,
    max_num_proc=8,
    elastic_timeout=600
)

executor = ElasticRayExecutor(
    settings,
    use_gpu=True,
    cpus_per_slot=4,
    gpus_per_slot=1
)

executor.start()
executor.run(training_function)
```

Sources: [horovod/ray/runner.py:242-290](), [horovod/ray/elastic.py:187-254](), [docs/ray.rst:110-164]()

### Callback Integration

Elastic training supports callbacks for monitoring training progress:

```python
class TrainingMonitor:
    def __call__(self, log_dict):
        # Called when rank 0 worker logs
        print(f"Logged: {log_dict}")

monitor = TrainingMonitor()
results = executor.run(training_function, callbacks=[monitor])
```

The callback system uses a Ray Queue for communication:

```mermaid
graph LR
    Worker0["Worker 0<br/>(Rank 0)"]
    
    RayQueue["Ray Queue<br/>Actor"]
    
    CallbackThread["Callback Thread<br/>_process_calls()"]
    
    UserCallback["User Callback<br/>Function/Class"]
    
    Worker0 --> |"ray_logger.log(dict)"| RayQueue
    RayQueue --> CallbackThread
    CallbackThread --> |"Invoke for each log"| UserCallback
```

Sources: [horovod/ray/elastic.py:394-459]()

---

## Comparison: Static vs Elastic Execution

| Feature | Static (RayExecutor) | Elastic (RayExecutor with min_workers) |
|---------|---------------------|----------------------------------------|
| **Worker Count** | Fixed at `num_workers` | Dynamic between `min_workers` and `max_workers` |
| **Parameter** | `num_workers` | `min_workers`, `max_workers` |
| **Adapter** | `StaticAdapter` | `ElasticAdapter` |
| **Coordinator** | `Coordinator` (static rendezvous) | `ElasticDriver` (dynamic discovery) |
| **Discovery** | N/A (workers predetermined) | `RayHostDiscovery` |
| **Fault Tolerance** | Job fails on worker failure | Continues if above `min_workers` |
| **Scaling** | No scaling during training | Scales up/down during training |
| **Setup Time** | Faster (fixed setup) | Slower (waits for min workers) |
| **Use Case** | Stable cluster, fixed resources | Auto-scaling cluster, spot instances |

Sources: [horovod/ray/runner.py:168-422](), [horovod/ray/runner.py:424-662]()

---

## Implementation Details

### Deprecated ElasticRayExecutor Class

The standalone `ElasticRayExecutor` class in [horovod/ray/elastic.py:150-480]() provides a complete implementation but is marked deprecated since version 0.25.0. Key characteristics:

**Constructor Parameters:**
- `settings`: `ElasticSettings` object
- `use_gpu`: Boolean for GPU allocation
- `cpus_per_slot`: CPUs per worker slot
- `gpus_per_slot`: GPUs per worker slot (optional)
- `env_vars`: Additional environment variables
- `override_discovery`: Auto-configure discovery (default: True)

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `create_settings()` | Static method to create `ElasticSettings` |
| `start()` | Initialize rendezvous server and elastic driver |
| `run(worker_fn, callbacks)` | Execute training function with callbacks |
| `_create_spawn_worker_fn()` | Generate worker spawn closure |
| `_create_remote_worker()` | Create Ray actor with resources |

Sources: [horovod/ray/elastic.py:150-480]()

### ElasticSettings Integration

The elastic executor uses Horovod's core `ElasticSettings`:

```mermaid
graph TB
    CreateSettings["ElasticRayExecutor.create_settings()"]
    
    ElasticSettings["ElasticSettings Object"]
    
    Params["Parameters<br/>• min_num_proc<br/>• max_num_proc<br/>• elastic_timeout<br/>• reset_limit"]
    
    Discovery["RayHostDiscovery<br/>(if override_discovery=True)"]
    
    ElasticDriver["ElasticDriver<br/>Uses settings"]
    
    CreateSettings --> ElasticSettings
    Params --> ElasticSettings
    Discovery --> |"Assigned to<br/>settings.discovery"| ElasticSettings
    ElasticSettings --> ElasticDriver
```

Sources: [horovod/ray/elastic.py:187-253]()

---

## Error Handling and Edge Cases

### Worker Ping Validation

Before starting training, the executor pings each worker to ensure it's responsive:

```python
def ping_worker(worker):
    try:
        ping = worker.execute.remote(lambda _: 1)
        ray.get(ping, timeout=10)
    except Exception as e:
        logger.error(f"{slot_info.hostname}: Ping failed - {e}")
        return False
    return True
```

If a worker fails the ping, it returns immediately with exit code 1, triggering the elastic driver to recreate workers.

Sources: [horovod/ray/elastic.py:353-367]()

### Timeout Handling

The worker execution loop uses timeouts to detect stalled workers:

```python
while result is None:
    try:
        retval = ray.get(future, timeout=0.1)
        return_results.append((slot_info.rank, retval))
        result = 0, time.time()
    except GetTimeoutError:
        # Check for shutdown events
        if any(e.is_set() for e in events):
            ray.kill(worker)
            result = 1, time.time()
    except Exception as e:
        logger.error(f"{slot_info.hostname}[{slot_info.rank}]:{e}")
        ray.kill(worker)
        result = 1, time.time()
```

Sources: [horovod/ray/elastic.py:373-390]()

### Queue Cleanup

The callback queue is properly cleaned up after training:

```python
if hasattr(_queue, "shutdown"):
    _queue.shutdown()
else:
    done_ref = _queue.actor.__ray_terminate__.remote()
    done, not_done = ray.wait([done_ref], timeout=5)
    if not_done:
        ray.kill(_queue.actor)
```

Sources: [horovod/ray/elastic.py:452-459]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/gen-workflow-ci.py](.github/gen-workflow-ci.py)
- [.github/workflows/ci-results.yaml](.github/workflows/ci-results.yaml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/upload-pypi.yml](.github/workflows/upload-pypi.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [test/single/data/expected_buildkite_gpu_heads_pipeline.yaml](test/single/data/expected_buildkite_gpu_heads_pipeline.yaml)
- [test/single/data/expected_buildkite_gpu_non_heads_pipeline.yaml](test/single/data/expected_buildkite_gpu_non_heads_pipeline.yaml)

</details>



This page provides an overview of the development and contribution process for Horovod. It covers the governance structure, contribution guidelines, development workflow, and an introduction to the CI/CD infrastructure. For detailed information on specific topics, see the child pages: [CI/CD Pipeline](#8.1), [Testing Infrastructure](#8.2), [Contributing Guide](#8.3), and [Build System Deep Dive](#8.4).

---

## Governance Structure

Horovod is a graduated project within the LF AI & Data Foundation. Development is governed by the Technical Steering Committee (TSC), which consists of voting members, non-voting members (maintainers), and a chairman.

```mermaid
graph TB
    subgraph "LF AI & Data Foundation"
        PROJECT[Horovod Project]
    end
    
    subgraph "Technical Steering Committee"
        CHAIR[Chairman<br/>Travis Addair]
        VOTING[Voting Members<br/>8 members]
        NONVOTING[Non-Voting Members<br/>Maintainers<br/>11 members]
        EMERITUS[Emeritus Members<br/>8 former members]
    end
    
    subgraph "Decision Making"
        RFC[RFC Process<br/>Major Technical Decisions]
        CONSENSUS[Consensus Attempt]
        VOTE[Vote Among Voting Members<br/>if needed]
    end
    
    subgraph "Communication"
        MEETINGS[Monthly TSC Meetings]
        MAILING[Mailing List<br/>horovod-tsc@lists.lfai.foundation]
    end
    
    PROJECT --> CHAIR
    CHAIR --> VOTING
    CHAIR --> NONVOTING
    
    RFC --> CONSENSUS
    CONSENSUS --> VOTE
    
    CHAIR --> MEETINGS
    MEETINGS --> MAILING
    
    style CHAIR fill:#f9f9f9
    style RFC fill:#f9f9f9
```

**Key Decision-Making Principles:**

| Decision Type | Process |
|---------------|---------|
| Technical Direction | RFC (Request for Comments) proposal, unanimous consensus preferred |
| Code Changes | PR review by maintainers, at least one maintainer approval required |
| TSC Membership | Consensus attempt, then voting member vote if needed |
| Major Features | RFC discussion at TSC meeting, consensus or vote |

Non-voting members have commit access and participate in all TSC activities. Emeritus members remain welcome to participate in meetings.

**Sources:** [GOVERNANCE.md:1-69]()

---

## Contributing Code

### Code Style Requirements

Horovod enforces specific code formatting standards:

| Language | Tool | Configuration |
|----------|------|---------------|
| Python | `autopep8` | Must be applied to all Python code |
| C++ | `clang-format` | Must be applied to all C++ code |

### Contribution Requirements

All contributions must meet these requirements:

1. **Code Formatting**: Apply `autopep8` for Python and `clang-format` for C++
2. **Unit Tests**: Add unit tests for any new functionality
3. **Test Execution**: Run tests in both CPU and GPU environments
4. **Code of Conduct**: Adhere to the Linux Foundation's Code of Conduct

**Sources:** [CONTRIBUTING.md:1-15]()

---

## Development Workflow

The following diagram illustrates the complete development workflow from initial contribution to merged code:

```mermaid
graph TB
    subgraph "Local Development"
        FORK[Fork Repository]
        CLONE[Clone Fork]
        BRANCH[Create Feature Branch]
        CODE[Write Code]
        FORMAT[Apply Code Formatting<br/>autopep8 + clang-format]
        UNITTESTS[Write Unit Tests]
        LOCALTEST[Run Local Tests]
    end
    
    subgraph "Pull Request"
        PUSH[Push to Fork]
        PR[Create Pull Request]
        CICHECK[CI Workflow Triggers]
    end
    
    subgraph "CI/CD Pipeline"
        INITWORKFLOW[init-workflow job<br/>Check if tests needed]
        BUILDTEST[build-and-test job<br/>9 CPU configurations<br/>5 GPU configurations]
        BUILDKITE[Buildkite GPU Tests<br/>Triggered separately]
        RESULTS[ci-results workflow<br/>Publish test results]
    end
    
    subgraph "Review Process"
        REVIEW[Code Review by Maintainers]
        FEEDBACK[Address Feedback]
        APPROVE[Maintainer Approval]
        MERGE[Merge to Master]
    end
    
    FORK --> CLONE
    CLONE --> BRANCH
    BRANCH --> CODE
    CODE --> FORMAT
    FORMAT --> UNITTESTS
    UNITTESTS --> LOCALTEST
    
    LOCALTEST --> PUSH
    PUSH --> PR
    PR --> CICHECK
    
    CICHECK --> INITWORKFLOW
    INITWORKFLOW --> BUILDTEST
    INITWORKFLOW --> BUILDKITE
    BUILDTEST --> RESULTS
    BUILDKITE --> RESULTS
    
    PR --> REVIEW
    REVIEW --> FEEDBACK
    FEEDBACK --> CODE
    REVIEW --> APPROVE
    APPROVE --> MERGE
    
    style INITWORKFLOW fill:#f9f9f9
    style BUILDTEST fill:#f9f9f9
    style APPROVE fill:#f9f9f9
```

### Setting Up Development Environment

To set up a local development environment:

1. **Fork and Clone**: Fork the repository and clone your fork
2. **Install Dependencies**: Install Python dependencies and build tools
3. **Build from Source**: Follow instructions in [Setup and Installation](#3)
4. **Run Tests**: Execute test suites locally before pushing

### CI Workflow Execution

The CI workflow is automatically triggered on:

| Event | Description | Test Scope |
|-------|-------------|------------|
| Pull Request | PR to master branch | Full test suite (CPU + GPU) |
| Push to Master | Direct commit to master | Full test suite |
| Push to Tag | Release tag (v*.*.*) | Full test suite |
| Schedule | Daily at 10am UTC | Full test suite on master |
| Workflow Dispatch | Manual trigger | Full test suite |

**Sources:** [.github/workflows/ci.yaml:1-42](), [.github/gen-workflow-ci.py:25-45]()

---

## CI/CD Pipeline Overview

The Horovod CI/CD pipeline is implemented using GitHub Actions for CPU tests and Buildkite for GPU tests. The workflow configuration is automatically generated from Buildkite pipeline definitions.

```mermaid
graph TB
    subgraph "Workflow Generation"
        BUILDKITE_PIPELINE[.buildkite/gen-pipeline.sh<br/>Buildkite Pipeline Definition]
        GEN_SCRIPT[.github/gen-workflow-ci.py<br/>Workflow Generator]
        CI_YAML[.github/workflows/ci.yaml<br/>Generated Workflow]
    end
    
    subgraph "GitHub Actions Jobs"
        EVENT_FILE[event_file<br/>Upload event metadata]
        SETUP_PY[setup-py<br/>Test setup.py installation]
        INIT[init-workflow<br/>Check if tests needed]
        BUILD_TEST[build-and-test<br/>Matrix: 9 CPU configs]
        MACOS[build-and-test-macos<br/>Matrix: 3 configs]
        BK_TRIGGER[build-and-test-gpu-trigger<br/>Trigger Buildkite]
    end
    
    subgraph "Buildkite Execution"
        BK_BUILD[Build GPU Images<br/>6 configurations]
        BK_TEST[Run GPU Tests<br/>Single, Parallel, Cluster]
        BK_EXAMPLES[Integration Examples<br/>MNIST, Elastic, Spark]
    end
    
    subgraph "Results Publishing"
        BK_DOWNLOAD[buildkite job<br/>Download artifacts]
        PUBLISH[publish-test-results<br/>Aggregate and publish]
    end
    
    BUILDKITE_PIPELINE --> GEN_SCRIPT
    GEN_SCRIPT --> CI_YAML
    
    CI_YAML --> EVENT_FILE
    CI_YAML --> SETUP_PY
    CI_YAML --> INIT
    INIT --> BUILD_TEST
    INIT --> MACOS
    INIT --> BK_TRIGGER
    
    BK_TRIGGER --> BK_BUILD
    BK_BUILD --> BK_TEST
    BK_TEST --> BK_EXAMPLES
    
    BK_EXAMPLES --> BK_DOWNLOAD
    BUILD_TEST --> PUBLISH
    BK_DOWNLOAD --> PUBLISH
    
    style GEN_SCRIPT fill:#f9f9f9
    style INIT fill:#f9f9f9
    style BUILD_TEST fill:#f9f9f9
```

### Test Matrix Generation

The CI workflow generation process involves several key steps:

1. **Parse Buildkite Pipeline**: [.github/gen-workflow-ci.py:30-48]() executes `.buildkite/gen-pipeline.sh` to obtain the full Buildkite pipeline
2. **Extract Test Configurations**: [.github/gen-workflow-ci.py:50-65]() parses Docker images and test commands from pipeline
3. **Create Test Identifiers**: [.github/gen-workflow-ci.py:105-111]() generates unique test IDs from test labels
4. **Build Test Matrix**: [.github/gen-workflow-ci.py:114-123]() organizes tests by Docker image
5. **Generate Workflow**: [.github/gen-workflow-ci.py:302-398]() creates the complete GitHub Actions workflow with retry logic

### Test Categories

Tests are organized into multiple categories:

| Category | Description | Execution Mode |
|----------|-------------|----------------|
| Single Tests | Standalone pytest tests | Single process |
| Parallel Tests | Multi-process tests using `horovodrun` | 2 processes |
| Cluster Tests | Multi-node simulation tests | SSH-based coordination |
| Integration Tests | End-to-end examples (MNIST, Elastic, Spark) | Full workflows |

For detailed information on the CI/CD pipeline structure, see [CI/CD Pipeline](#8.1). For testing infrastructure details, see [Testing Infrastructure](#8.2).

**Sources:** [.github/gen-workflow-ci.py:1-547](), [.github/workflows/ci.yaml:1-1000]()

---

## Test Execution with Retries

The CI workflow implements automatic retry logic to handle flaky tests:

```mermaid
graph LR
    subgraph "Test Execution Flow"
        BUILD[Build Docker Image<br/>build step]
        ATTEMPT1[Test Attempt 1<br/>continue-on-error: true]
        CHECK1{Attempt 1<br/>Success?}
        ATTEMPT2[Test Attempt 2<br/>continue-on-error: true]
        CHECK2{Attempt 2<br/>Success?}
        ATTEMPT3[Test Attempt 3<br/>continue-on-error: false]
        SUCCESS[Test Success]
        FAILURE[Test Failure]
    end
    
    BUILD --> ATTEMPT1
    ATTEMPT1 --> CHECK1
    CHECK1 -->|Yes| SUCCESS
    CHECK1 -->|No| ATTEMPT2
    ATTEMPT2 --> CHECK2
    CHECK2 -->|Yes| SUCCESS
    CHECK2 -->|No| ATTEMPT3
    ATTEMPT3 --> SUCCESS
    ATTEMPT3 --> FAILURE
    
    style BUILD fill:#f9f9f9
    style SUCCESS fill:#f9f9f9
```

Each test attempt:
- Creates a separate artifact directory: `artifacts/${{ matrix.image }}/{test_id}_run_{attempt}`
- Runs with a timeout (10-30 minutes depending on test type)
- Captures JUnit XML output for result reporting

**Sources:** [.github/gen-workflow-ci.py:382-391](), [.github/workflows/ci.yaml:452-585]()

---

## Docker Test Environments

Horovod uses Docker Compose for reproducible test environments. Test images are defined with specific framework versions:

**Image Naming Convention**: `test-{cpu|gpu|mixed}-{backend}-py{version}-tf{version}-keras{version}-torch{version}-mxnet{version}-pyspark{version}`

Example configurations:

| Image | Python | TensorFlow | Keras | PyTorch | MXNet | PySpark |
|-------|--------|------------|-------|---------|-------|---------|
| test-cpu-gloo-py3_8-tf2_12_0-keras2_12_0-torch2_0_0-mxnet1_9_1-pyspark3_4_0 | 3.8 | 2.12.0 | 2.12.0 | 2.0.0 | 1.9.1 | 3.4.0 |
| test-gpu-openmpi-gloo-py3_8-tf2_12_0-keras2_12_0-torch2_0_0-mxnet1_9_1-pyspark3_4_0 | 3.8 | 2.12.0 | 2.12.0 | 2.0.0 | 1.9.1 | 3.4.0 |
| test-cpu-mpich-py3_8-tf2_12_0-keras2_12_0-torch2_0_0-mxnet1_9_1-pyspark3_4_0 | 3.8 | 2.12.0 | 2.12.0 | 2.0.0 | 1.9.1 | 3.4.0 |

Builds are executed using Docker Compose with BuildKit:

```bash
docker compose -f docker-compose.test.yml build {image}
```

Test execution uses volume mounts for artifacts:

```bash
docker compose -f docker-compose.test.yml run \
  -e GITHUB_ACTIONS --rm \
  --volume "$(pwd)/artifacts/{image}:/artifacts" \
  {image} {test_command}
```

For more details on test environments and execution, see [Testing Infrastructure](#8.2).

**Sources:** [.github/workflows/ci.yaml:184-406](), [.github/workflows/ci.yaml:444-451]()

---

## Buildkite GPU Testing

GPU tests are executed on Buildkite infrastructure due to GitHub Actions' lack of GPU support. The workflow triggers Buildkite builds and downloads results.

### Buildkite Trigger Process

```mermaid
graph TB
    subgraph "GitHub Actions"
        CI[CI Workflow<br/>build-and-test success]
        TRIGGER[build-and-test-gpu-trigger<br/>Trigger Buildkite API]
        CONFIG[Configure Build<br/>branch, commit, mode]
    end
    
    subgraph "Buildkite"
        PIPELINE[horovod/horovod Pipeline]
        MODES[Pipeline Modes<br/>GPU NON HEADS<br/>GPU HEADS<br/>GPU MINIMAL]
        BUILD[Build GPU Images]
        TEST[Execute GPU Tests]
        ARTIFACTS[Upload Artifacts]
    end
    
    subgraph "Results Collection"
        DOWNLOAD[Download Buildkite Artifacts]
        UPLOAD[Upload to GitHub Actions]
        PUBLISH[Publish Test Results]
    end
    
    CI --> TRIGGER
    TRIGGER --> CONFIG
    CONFIG --> PIPELINE
    
    PIPELINE --> MODES
    MODES --> BUILD
    BUILD --> TEST
    TEST --> ARTIFACTS
    
    ARTIFACTS --> DOWNLOAD
    DOWNLOAD --> UPLOAD
    UPLOAD --> PUBLISH
    
    style TRIGGER fill:#f9f9f9
    style BUILD fill:#f9f9f9
```

### Pipeline Modes

Buildkite executes different test configurations based on the `PIPELINE_MODE` environment variable:

| Mode | Description | GPU Images Tested |
|------|-------------|-------------------|
| GPU NON HEADS | Stable framework versions | 6 images with released versions |
| GPU HEADS | Development framework versions | 1 image with nightly builds |
| GPU MINIMAL | Minimum supported versions | 1 image with minimum versions |

### Buildkite Configuration

For fork PRs, GPU tests are triggered from the `ci-results` workflow after CPU tests pass:

1. **Create Check Status**: [.github/workflows/ci-results.yaml:83-94]() creates a pending GitHub check
2. **Trigger Build**: [.github/workflows/ci-results.yaml:96-105]() triggers Buildkite with PR metadata
3. **Download Artifacts**: [.github/workflows/ci-results.yaml:116-125]() retrieves test results
4. **Update Status**: [.github/workflows/ci-results.yaml:143-156]() updates the GitHub check with final status

For more details on GPU testing infrastructure, see [Testing Infrastructure](#8.2) and [CI/CD Pipeline](#8.1).

**Sources:** [.github/workflows/ci.yaml:517-605](), [.github/workflows/ci-results.yaml:68-246](), [test/single/data/expected_buildkite_gpu_non_heads_pipeline.yaml:1-100]()

---

## Build System Overview

Horovod uses a CMake-based build system orchestrated through `setup.py`. The build process detects installed ML frameworks and communication backends, then compiles C++ extensions accordingly.

### Build Configuration Detection

The build system automatically detects:

| Component | Detection Method | Configuration Variable |
|-----------|------------------|------------------------|
| TensorFlow | `import tensorflow` | `HOROVOD_WITH_TENSORFLOW` |
| PyTorch | `import torch` | `HOROVOD_WITH_PYTORCH` |
| MXNet | `import mxnet` | `HOROVOD_WITH_MXNET` |
| MPI | Check for MPI installation | `HOROVOD_WITH_MPI` |
| NCCL | Check for NCCL libraries | `HOROVOD_WITH_NCCL` |
| Gloo | Default enabled | `HOROVOD_WITH_GLOO` |

Build configuration can be controlled via environment variables:

```bash
# Enable specific backends
HOROVOD_WITH_TENSORFLOW=1 HOROVOD_WITH_PYTORCH=1 pip install .

# Disable specific backends
HOROVOD_WITHOUT_TENSORFLOW=1 HOROVOD_WITHOUT_MPI=1 pip install .
```

The CI workflow tests minimal builds to ensure the build system works without all dependencies:

```bash
HOROVOD_WITHOUT_TENSORFLOW=1 \
HOROVOD_WITHOUT_PYTORCH=1 \
HOROVOD_WITHOUT_MXNET=1 \
HOROVOD_WITHOUT_GLOO=1 \
HOROVOD_WITHOUT_MPI=1 \
pip install .
```

For detailed information on the build system, CMake configuration, and cross-platform compilation, see [Build System Deep Dive](#8.4).

**Sources:** [.github/workflows/ci.yaml:53-75](), [.github/gen-workflow-ci.py:400-516]()

---

## Code Review and Merge Process

### Pull Request Checklist

Before submitting a PR, ensure:

- [ ] Code is formatted with `autopep8` (Python) and `clang-format` (C++)
- [ ] Unit tests added for new functionality
- [ ] All tests pass locally (CPU and GPU if applicable)
- [ ] PR description clearly explains the change
- [ ] Related issue is linked (if applicable)
- [ ] Documentation updated (if applicable)

### Review Process

1. **Automated Checks**: CI workflow runs automatically
   - Code formatting is validated
   - Test suite executes across all configurations
   - Build succeeds on all platforms

2. **Code Review**: At least one TSC maintainer reviews the PR
   - Non-voting members (maintainers) have commit access
   - Review focuses on code quality, design, and test coverage

3. **Approval and Merge**: After approval and passing CI
   - Maintainer merges to master
   - Changes are included in next release

### CI Workflow Validation

The CI workflow includes a self-validation step:

[.github/workflows/ci.yaml:96-104]() checks that the `ci.yaml` workflow is up-to-date with the generator script. If changes are made to `.github/gen-workflow-ci.py`, contributors must regenerate the workflow:

```bash
python .github/gen-workflow-ci.py
git add .github/workflows/ci.yaml
git commit -m "Update CI workflow"
```

**Sources:** [.github/workflows/ci.yaml:96-104](), [CONTRIBUTING.md:5-10]()

---

## Release Process

Horovod releases are published to PyPI using an automated GitHub Actions workflow.

### Release Workflow

```mermaid
graph LR
    subgraph "Trigger"
        TAG[Create GitHub Release<br/>Tag: v*.*.*]
        MANUAL[Manual Workflow Dispatch]
    end
    
    subgraph "Build Process"
        CHECKOUT[Checkout with Submodules]
        SETUP[Setup Python 3.7]
        TWINE[Install Twine + Build Tools]
    end
    
    subgraph "Publishing"
        SDIST[Build Source Distribution<br/>python setup.py sdist]
        UPLOAD[Upload to PyPI<br/>python -m twine upload]
    end
    
    TAG --> CHECKOUT
    MANUAL --> CHECKOUT
    CHECKOUT --> SETUP
    SETUP --> TWINE
    TWINE --> SDIST
    SDIST --> UPLOAD
    
    style TAG fill:#f9f9f9
    style UPLOAD fill:#f9f9f9
```

The release workflow is defined in [.github/workflows/upload-pypi.yml:1-37]() and:

1. Triggers on GitHub release creation with semantic version tags (`v*.*.*`)
2. Checks out code with recursive submodules
3. Builds source distribution using `setup.py sdist`
4. Uploads to PyPI using credentials from GitHub secrets

Binary wheels are not pre-built due to the large number of framework version combinations. Users install from source, and the build system compiles extensions for their specific environment.

**Sources:** [.github/workflows/upload-pypi.yml:1-37]()

---

## Code Quality and Security

### CodeQL Analysis

Horovod runs automated security analysis using GitHub CodeQL on two tracks:

**Python Analysis**: [.github/workflows/codeql-analysis.yml:34-57]()
- Installs Python dependencies
- Scans Python code for security vulnerabilities
- Runs on push, PR, and weekly schedule

**C++ Analysis**: [.github/workflows/codeql-analysis.yml:59-166]()
- Builds C++ code in Docker container
- Traces compilation for comprehensive analysis
- Captures code generated during build process

The C++ analysis workflow modifies the Docker test images to:
1. Install CodeQL distribution
2. Initialize CodeQL database
3. Trace CMake build process
4. Extract database for analysis

**Sources:** [.github/workflows/codeql-analysis.yml:1-167]()

---

## Summary

Contributing to Horovod involves:

1. **Understanding Governance**: TSC structure and decision-making process
2. **Following Guidelines**: Code formatting, testing, and submission requirements
3. **Development Workflow**: Fork, develop, test locally, submit PR
4. **CI/CD Pipeline**: Automated testing across multiple configurations
5. **Review Process**: Code review by maintainers, approval, and merge

For detailed information on specific aspects of the development process, refer to:
- [CI/CD Pipeline](#8.1) - Detailed CI/CD infrastructure
- [Testing Infrastructure](#8.2) - Test organization and execution
- [Contributing Guide](#8.3) - Detailed contribution guidelines
- [Build System Deep Dive](#8.4) - CMake configuration and compilation

**Sources:** [GOVERNANCE.md:1-69](), [CONTRIBUTING.md:1-15](), [.github/workflows/ci.yaml:1-1000](), [.github/gen-workflow-ci.py:1-547]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/gen-pipeline.sh](.buildkite/gen-pipeline.sh)
- [.github/gen-workflow-ci.py](.github/gen-workflow-ci.py)
- [.github/workflows/ci-results.yaml](.github/workflows/ci-results.yaml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/upload-pypi.yml](.github/workflows/upload-pypi.yml)
- [Dockerfile.test.cpu](Dockerfile.test.cpu)
- [Dockerfile.test.gpu](Dockerfile.test.gpu)
- [docker-compose.test.yml](docker-compose.test.yml)
- [setup.py](setup.py)
- [test/single/data/expected_buildkite_gpu_heads_pipeline.yaml](test/single/data/expected_buildkite_gpu_heads_pipeline.yaml)
- [test/single/data/expected_buildkite_gpu_non_heads_pipeline.yaml](test/single/data/expected_buildkite_gpu_non_heads_pipeline.yaml)

</details>



This page documents the Continuous Integration and Continuous Delivery (CI/CD) pipeline for Horovod. It describes how code changes are tested across multiple configurations and how releases are processed. For information about running tests locally during development, see [Testing Infrastructure](#8.2).

## Pipeline Overview

Horovod uses a combination of GitHub Actions and Buildkite for its CI/CD process. GitHub Actions runs CPU-based tests while Buildkite executes GPU and mixed CPU/GPU tests that require specialized hardware.

**High-Level CI/CD Flow**

```mermaid
flowchart TD
    PR["Pull Request/Push/Schedule"] --> GHAInit["init-workflow job<br/>.github/workflows/ci.yaml"]
    GHAInit --> |"get-changed-code-files.py"| CodeCheck{"Code changes?"}
    
    CodeCheck --> |"No"| Skip["Skip tests"]
    CodeCheck --> |"Yes"| GHABuild["build-and-test job<br/>docker-compose.test.yml"]
    
    GHABuild --> CPUTests["CPU Tests<br/>pytest.sh, pytest_standalone.sh"]
    GHABuild --> |"For fork repos"| TriggerBK["ci-results.yaml<br/>buildkite-trigger job"]
    
    TriggerBK --> BKPipeline["gen-pipeline.sh<br/>Buildkite Pipeline YAML"]
    BKPipeline --> GPUTests["GPU Tests<br/>queues: 2x-gpu-v6170, 4x-gpu-v6170"]
    
    CPUTests --> TestResults["Collect artifacts<br/>junit.*.xml files"]
    GPUTests --> TestResults
    
    TestResults --> GHAResults["ci-results.yaml<br/>publish-test-results job"]
    GHAResults --> PublishResults["EnricoMi/publish-unit-test-result-action"]
    
    Tag["Release Tag v*.*.*"] --> PyPIUpload["upload-pypi.yml<br/>twine upload"]
```

Sources: [.github/workflows/ci.yaml:1-18](), [.github/workflows/ci-results.yaml:1-331](), [.buildkite/gen-pipeline.sh:1-571]()

## GitHub Actions Workflows

GitHub Actions manages the overall CI/CD pipeline through several workflows.

### Main CI Workflow

The primary workflow ([.github/workflows/ci.yaml:1-406]()) is generated by [.github/gen-workflow-ci.py:1-479]() and controls the testing process through several jobs:

1. **event_file job** ([.github/workflows/ci.yaml:43-51]()): Uploads `github.event_path` as an artifact for later processing

2. **setup-py job** ([.github/workflows/ci.yaml:53-74]()): Verifies `setup.py` works correctly by building and installing Horovod with all frameworks disabled via environment variables (`HOROVOD_WITHOUT_TENSORFLOW=1`, etc.)

3. **init-workflow job** ([.github/workflows/ci.yaml:76-170]()):
   - Runs [.github/gen-workflow-ci.py:98]() to verify [.github/workflows/ci.yaml]() is up-to-date
   - Executes [.github/get-changed-code-files.py]() to determine if code changes require testing
   - Outputs `run-builds-and-tests`, `buildkite-branch-label`, and `buildkite-message` for downstream jobs

4. **build-and-test job** ([.github/workflows/ci.yaml:172-406]()): 
   - Builds Docker images using `docker compose -f docker-compose.test.yml build`
   - Runs tests inside containers with `docker compose -f docker-compose.test.yml run`
   - Executes tests up to 3 times on failure (attempts controlled by [.github/gen-workflow-ci.py:309]())
   - Saves JUnit XML results to `artifacts/$IMAGE_NAME/$TEST_NAME_run_$N/junit.*.xml`

**Workflow Triggers**

The workflow runs on ([.github/workflows/ci.yaml:5-17]()):
- `pull_request` events to master branch
- `push` events to master, hotfix-* branches, and v*.*.* tags
- `schedule` events (cron: '0 10 * * *' - daily at 10am)
- `workflow_dispatch` events (manual trigger)

Sources: [.github/workflows/ci.yaml:1-406](), [.github/gen-workflow-ci.py:1-479](), [.github/get-changed-code-files.py]()

### CI Results Workflow

The results workflow (`.github/workflows/ci-results.yaml`) runs after the main CI workflow to:

1. Collect test results from GitHub Actions and Buildkite
2. Publish test results as GitHub checks on the PR/commit

For PRs from fork repositories, it also:
1. Triggers Buildkite pipelines for GPU tests
2. Downloads results from Buildkite and publishes them

Sources: `.github/workflows/ci-results.yaml`

### PyPI Upload Workflow

When a new release tag is created, a dedicated workflow (`.github/workflows/upload-pypi.yml`) builds and publishes the package to PyPI.

Sources: `.github/workflows/upload-pypi.yml`

## Buildkite Pipeline

Buildkite handles tests requiring specialized hardware resources, particularly GPU tests. The pipeline is dynamically generated.

### Pipeline Generation

The [.buildkite/gen-pipeline.sh:1-571]() script dynamically generates Buildkite pipeline YAML. It uses several key functions to create the pipeline:

**Pipeline Generation Functions**

```mermaid
flowchart TD
    GenScript["gen-pipeline.sh"] --> |"calls"| BuildTest["build_test()<br/>lines 77-96"]
    GenScript --> |"calls"| RunTest["run_test()<br/>lines 98-123"]
    
    RunTest --> |"used by"| RunMPI["run_mpi()<br/>lines 257-264"]
    RunTest --> |"used by"| RunGloo["run_gloo()<br/>lines 402-408"]
    RunTest --> |"used by"| RunSpark["run_spark_integration()<br/>lines 410-451"]
    
    BuildTest --> |"outputs"| BuildSteps["Docker build steps<br/>lines 487-489"]
    RunMPI --> |"outputs"| MPITests["run_mpi_pytest()<br/>run_mpi_integration()"]
    RunGloo --> |"outputs"| GlooTests["run_gloo_pytest()<br/>run_gloo_integration()"]
    
    BuildSteps --> CPUQueue["agents.queue: cpu-v6170<br/>line 95"]
    MPITests --> GPU4Queue["agents.queue: 4x-gpu-v6170<br/>parallel tests"]
    MPITests --> GPU2Queue["agents.queue: 2x-gpu-v6170<br/>integration tests"]
    GlooTests --> GPU4Queue
    GlooTests --> GPU2Queue
```

**Key Pipeline Variables**

The script uses several environment variables ([.buildkite/gen-pipeline.sh:6-15]()):
- `repository`: AWS ECR repository `823773083436.dkr.ecr.us-east-1.amazonaws.com/buildkite`
- `cpu_queue`: `cpu-v6170` for CPU/build operations
- `gpux2_queue`: `2x-gpu-v6170` for 2-GPU integration tests
- `gpux4_queue`: `4x-gpu-v6170` for 4-GPU unit tests
- `baseline`: `test-cpu-gloo-py3_8-tf2_12_0-keras2_12_0-torch2_0_0-mxnet1_9_1-pyspark3_4_0`

Sources: [.buildkite/gen-pipeline.sh:1-571](), [test/single/data/expected_buildkite_gpu_non_heads_pipeline.yaml:1-100](), [test/single/data/expected_buildkite_gpu_heads_pipeline.yaml:1-100]()

### Pipeline Modes

The script determines which tests to run based on `PIPELINE_MODE` ([.buildkite/gen-pipeline.sh:71-73]()):

| Mode | Filter Logic | Tests Run |
|------|-------------|-----------|
| `FULL` | Default | All CPU and GPU tests |
| `GPU` | `sed -E "s/[^ ]*-cpu-[^ ]*//g"` | Remove all CPU tests |
| `GPU HEADS` | `grep -e "-tfhead-keras_none-torchhead-mxnethead-"` | Only nightly framework versions |
| `GPU NON HEADS` | Remove tests matching `-tfhead-` pattern | Only stable framework versions |

**Test Selection Logic**

The tests array is populated conditionally ([.buildkite/gen-pipeline.sh:22-74]()):
- If `PIPELINE_MODE` is set AND (branch is default OR code files changed), tests are added
- Code changes detected via [.buildkite/get_changed_code_files.py]()
- Filters applied via shell pipeline: `printf` → `sed` → `grep` → `paste`

Sources: [.buildkite/gen-pipeline.sh:20-74]()

## Docker-based Test Environment

Horovod uses Docker to ensure consistent test environments across configurations.

### Docker Configuration Structure

```mermaid
flowchart TD
    DockerCompose["docker-compose.test.yml"] --> |"defines"| CPUServices["CPU Test Services"]
    DockerCompose --> |"defines"| GPUServices["GPU Test Services"]
    DockerCompose --> |"defines"| MixedServices["Mixed CPU/GPU Services"]
    
    CPUServices --> |"extends"| CPUBase["test-cpu-base"]
    GPUServices --> |"extends"| GPUBase["test-gpu-base"]
    MixedServices --> |"extends"| GPUBase
    
    CPUBase --> |"builds from"| DockerfileCPU["Dockerfile.test.cpu"]
    GPUBase --> |"builds from"| DockerfileGPU["Dockerfile.test.gpu"]
    
    DockerfileCPU --> |"installs"| CPUDeps["CPU Dependencies"]
    DockerfileGPU --> |"installs"| GPUDeps["GPU Dependencies"]
    
    CPUDeps --> PyVer["Python Versions"]
    CPUDeps --> MPIKind["MPI Implementations"]
    CPUDeps --> TFVer["TensorFlow Versions"]
    CPUDeps --> PyTorchVer["PyTorch Versions"]
    CPUDeps --> MXNetVer["MXNet Versions"]
    CPUDeps --> SparkVer["PySpark Versions"]
    
    GPUDeps --> |"includes"| PyVer
    GPUDeps --> |"includes"| MPIKind
    GPUDeps --> |"includes"| TFVer
    GPUDeps --> |"includes"| PyTorchVer
    GPUDeps --> |"includes"| MXNetVer
    GPUDeps --> |"includes"| SparkVer
    GPUDeps --> CUDAVer["CUDA Versions"]
    GPUDeps --> NCCL["NCCL Versions"]
```

Sources: `docker-compose.test.yml`, `Dockerfile.test.cpu`, `Dockerfile.test.gpu`

### Test Matrix

Horovod's CI/CD tests across a comprehensive matrix of configurations:

| Component | Variants |
|-----------|----------|
| Python | 3.7, 3.8 |
| TensorFlow | 1.15.5, 2.10.1, 2.11.0/2.11.1, 2.12.0, nightly |
| PyTorch | 1.8.1, 1.12.1, 1.13.1, 2.0.0, nightly |
| MXNet | 1.5.1.post0, 1.7.0.post2, 1.8.0.post0, 1.9.1, nightly |
| PySpark | 2.4.8, 3.3.2, 3.4.0 |
| Communication Backends | Gloo, OpenMPI, MPICH, ONECCL, NCCL (GPU) |
| CUDA (GPU tests) | 11.6, 11.8 |

The baseline configuration is:
```
test-cpu-gloo-py3_8-tf2_12_0-keras2_12_0-torch2_0_0-mxnet1_9_1-pyspark3_4_0
```

Sources: `docker-compose.test.yml`, `.buildkite/gen-pipeline.sh:14-71`

## Test Execution

### Test Categories

Tests are organized into several categories with specific execution patterns:

**1. Parallel PyTests** ([.buildkite/gen-pipeline.sh:125-149]())

Located in `/horovod/test/parallel/test_*.py`, executed via:
```bash
horovodrun -np 2 -H localhost:2 --gloo /bin/bash /pytest.sh gloo
```
or for MPI:
```bash
$(cat /mpirun_command) /bin/bash /pytest.sh mpi
```

Helper script [/pytest.sh]() defined in [Dockerfile.test.cpu:83]() and [Dockerfile.test.gpu:95]()

**2. Single PyTests** ([.buildkite/gen-pipeline.sh:142-144, 279-282]())

Located in `/horovod/test/single/test_*.py`, executed standalone via:
```bash
/bin/bash /pytest_standalone.sh {gloo|mpi}
```

Helper script [/pytest_standalone.sh]() defined in [Dockerfile.test.cpu:84]() and [Dockerfile.test.gpu:96]()

**3. Cluster PyTests** ([.buildkite/gen-pipeline.sh:146-149, 284-286]())

Tests static/elastic execution in `/horovod/test/integration/test_static_run.py`:
```bash
pytest --forked -v --capture=fd --junit-xml=/artifacts/junit.{gloo|mpi}.static.xml test_static_run.py
```

**4. Framework Integration Tests** ([.buildkite/gen-pipeline.sh:151-254]())

Execute examples from `/horovod/examples/{tensorflow,pytorch,mxnet}/`, testing:
- `horovodrun` execution: [.buildkite/gen-pipeline.sh:168-177]()
- API execution with `--num-proc` and `--hosts`: [.buildkite/gen-pipeline.sh:185-189]()
- TensorFlow 2.0 examples: [.buildkite/gen-pipeline.sh:229-254]()

**5. Spark Integration Tests** ([.buildkite/gen-pipeline.sh:410-451]())

Execute Spark examples with `/spark_env.sh`:
- Keras/PyTorch Estimator tests: [.buildkite/gen-pipeline.sh:425-434, 443-449]()
- Spark PyTests in `/horovod/test/integration/test_spark*.py`: [.buildkite/gen-pipeline.sh:417-420]()

**6. Elastic Training Tests** ([.buildkite/gen-pipeline.sh:368-399]())

Test elastic execution in `/horovod/test/integration/`:
- `test_elastic_torch.py`, `test_elastic_tensorflow*.py`: [.buildkite/gen-pipeline.sh:376-379]()
- `test_elastic_spark_*.py`: [.buildkite/gen-pipeline.sh:385-398]()

Sources: [.buildkite/gen-pipeline.sh:125-451](), [Dockerfile.test.cpu:82-87](), [Dockerfile.test.gpu:94-99]()

### Test Flow Example

For each test configuration, the pipeline:

```mermaid
sequenceDiagram
    participant CI as GitHub Actions/Buildkite
    participant Docker as Docker
    participant Test as Test Container
    
    CI->>Docker: Build image with specific framework versions
    Docker->>CI: Return built image
    
    par Run test categories in parallel
        CI->>Test: Run Gloo/MPI Parallel PyTests
        CI->>Test: Run Gloo/MPI Single PyTests
        CI->>Test: Run Gloo/MPI Cluster PyTests
        CI->>Test: Run Framework Integration Tests
        CI->>Test: Run Spark Integration Tests
        CI->>Test: Run Elastic Training Tests
    end
    
    Test->>CI: Return test results
    CI->>GitHub: Publish results as checks
```

Sources: `.buildkite/gen-pipeline.sh:97-123, 402-570`

## Test Infrastructure

The CI/CD pipeline uses different compute resources for different test types:

**Buildkite Agent Queues** ([.buildkite/gen-pipeline.sh:10-12]())

```mermaid
graph LR
    BuildSteps["Build Steps<br/>build_test()"] --> CPUQueue["cpu-v6170"]
    
    ParallelTests["Parallel PyTests<br/>run_mpi_pytest()<br/>run_gloo_pytest()"] --> GPU4Queue["4x-gpu-v6170"]
    
    IntegrationTests["Integration Tests<br/>run_mpi_integration()<br/>run_gloo_integration()"] --> GPU2Queue["2x-gpu-v6170"]
    
    SparkTests["Spark Tests<br/>run_spark_integration()"] --> GPU2Queue
```

**Queue Assignments**
- `cpu-v6170`: All Docker builds ([.buildkite/gen-pipeline.sh:95]()), CPU tests
- `2x-gpu-v6170`: Integration tests requiring 2 GPUs ([.buildkite/gen-pipeline.sh:100, 122]())
- `4x-gpu-v6170`: Parallel unit tests requiring 4 GPUs ([.buildkite/gen-pipeline.sh:117]())

**GitHub Actions Runners**

CPU tests in GitHub Actions run on standard `ubuntu-latest` runners ([.github/workflows/ci.yaml:178]()):
- 10 parallel jobs maximum ([.github/workflows/ci.yaml:181]())
- Test timeout: 30-40 minutes depending on image type ([docker-compose.test.yml:205, 393]())

Sources: [.buildkite/gen-pipeline.sh:10-12, 95, 100, 117, 122](), [.github/workflows/ci.yaml:178-181](), [docker-compose.test.yml:205, 393]()

## Build Triggers

Different events trigger different CI/CD behaviors controlled by the `init-workflow` job:

**1. Pull Request Builds** ([.github/workflows/ci.yaml:14-16]())

Triggered by pull requests to master:
- Code change detection via [.github/get-changed-code-files.py]() ([.github/workflows/ci.yaml:112-127]())
- If no code changes, `run-builds-and-tests=false` is set ([.github/workflows/ci.yaml:118]())
- For fork repositories, Buildkite GPU tests triggered by [.github/workflows/ci-results.yaml:68-106]() only after CPU tests succeed

**2. Master/Hotfix/Tag Builds** ([.github/workflows/ci.yaml:9-13]())

Triggered by pushes to:
- `master` branch
- `hotfix-*` branches  
- `v*.*.*` tags

Behavior:
- Always run regardless of file changes ([.github/workflows/ci.yaml:125-127]())
- CPU tests run in GitHub Actions
- GPU tests run in Buildkite (main repo only, not on forks)

**3. Scheduled Builds** ([.github/workflows/ci.yaml:6-8]())

Daily cron job (`'0 10 * * *'`):
- Only runs in `horovod/horovod` repository ([.github/workflows/ci.yaml:80]())
- Full test suite executed
- Adds `(schedule)` label to Buildkite branch to avoid cancelling concurrent master builds ([.github/workflows/ci.yaml:139-143]())

**Concurrency Control** ([.github/workflows/ci.yaml:21-40]())

Uses `group: ci-${{ github.event_name }}-${{ github.ref }}-${{ github.head_ref || github.sha }}`:
- Allows concurrent scheduled and push builds on master
- Cancels previous builds on same PR branch
- Does not cancel concurrent builds on master vs. tag for same commit

Sources: [.github/workflows/ci.yaml:5-40, 76-170](), [.github/workflows/ci-results.yaml:68-106](), [.github/get-changed-code-files.py]()

## Release Process

When a new version is released, the [.github/workflows/upload-pypi.yml:1-37]() workflow handles PyPI publication:

**Trigger** ([.github/workflows/upload-pypi.yml:3-8]())
- `release.created` events (GitHub releases)
- Manual `workflow_dispatch` trigger

**Steps** ([.github/workflows/upload-pypi.yml:16-36]())

1. Checkout code with `submodules: 'recursive'`
2. Setup Python 3.7 via `actions/setup-python@v5`
3. Install `setuptools`, `wheel`, and `twine`
4. Build source distribution:
   ```bash
   python setup.py sdist
   ```
5. Upload to PyPI:
   ```bash
   python -m twine upload dist/*
   ```
   Using credentials from secrets:
   - `TWINE_USERNAME`
   - `TWINE_PASSWORD`

Note: The CI workflow ([.github/workflows/ci.yaml:13]()) runs tests on `v*.*.*` tags before this workflow, but PyPI upload is independent and does not wait for CI completion.

Sources: [.github/workflows/upload-pypi.yml:1-37](), [.github/workflows/ci.yaml:13]()

## Continuous Integration Results

The CI/CD system publishes comprehensive test results as GitHub checks on each PR and commit. This includes:

1. Detailed test results from all configurations
2. Separate reports for CPU and GPU tests
3. Special handling for flaky tests (tests that fail intermittently)

Sources: `.github/workflows/ci-results.yaml:248-331`

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/gen-pipeline.sh](.buildkite/gen-pipeline.sh)
- [.github/gen-workflow-ci.py](.github/gen-workflow-ci.py)
- [.github/workflows/ci-results.yaml](.github/workflows/ci-results.yaml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/upload-pypi.yml](.github/workflows/upload-pypi.yml)
- [Dockerfile.test.cpu](Dockerfile.test.cpu)
- [Dockerfile.test.gpu](Dockerfile.test.gpu)
- [docker-compose.test.yml](docker-compose.test.yml)
- [docker/horovod-cpu/Dockerfile](docker/horovod-cpu/Dockerfile)
- [docker/horovod-nvtabular/Dockerfile](docker/horovod-nvtabular/Dockerfile)
- [docker/horovod-ray/Dockerfile](docker/horovod-ray/Dockerfile)
- [docker/horovod/Dockerfile](docker/horovod/Dockerfile)
- [setup.py](setup.py)
- [test/single/data/expected_buildkite_gpu_heads_pipeline.yaml](test/single/data/expected_buildkite_gpu_heads_pipeline.yaml)
- [test/single/data/expected_buildkite_gpu_non_heads_pipeline.yaml](test/single/data/expected_buildkite_gpu_non_heads_pipeline.yaml)

</details>



This page details Horovod's testing infrastructure, explaining how tests are organized, implemented, and executed. It covers local test execution as well as the continuous integration setup. For information about the CI/CD pipeline architecture, see [CI/CD Pipeline](#8.1).

## Test Organization

Horovod's tests are organized into several directories based on their execution requirements and scope:

```mermaid
flowchart TD
    subgraph "Test Directory Structure"
        root["test/"]
        parallel["test/parallel/"]
        integration["test/integration/"]
        single["test/single/"]
        utils["test/utils/"]
        
        root --> parallel
        root --> integration
        root --> single
        root --> utils
        
        parallelTests["Framework-specific tests
        - test_torch.py
        - test_tensorflow.py
        - etc."]
        
        parallel --> parallelTests
    end
```

Sources: [test/parallel/test_torch.py:1-66](https://github.com/horovod/horovod/blob/master/test/parallel/test_torch.py), [test/parallel/test_tensorflow.py:1-20](https://github.com/horovod/horovod/blob/master/test/parallel/test_tensorflow.py), [docs/contributors.rst:64-89](https://github.com/horovod/horovod/blob/master/docs/contributors.rst)

### Test Types

1. **Parallel Tests** (`test/parallel/`): 
   - Run across multiple processes using `horovodrun` or `mpirun`
   - Framework-specific tests (`test_torch.py`, `test_tensorflow.py`, etc.)
   - Test distributed training operations and collective communication

2. **Integration Tests** (`test/integration/`):
   - Test integration with other systems like Spark
   - Run directly with pytest

3. **Single Tests** (`test/single/`):
   - Tests that run on a single process
   - Run directly with pytest

4. **Test Utilities** (`test/utils/`):
   - Common testing utilities and helper functions

Sources: [docs/contributors.rst:64-89](https://github.com/horovod/horovod/blob/master/docs/contributors.rst)

## Framework-Specific Test Classes

Each supported framework has its own test class with specialized testing methods:

```mermaid
classDiagram
    class BaseTensorFlowTests {
        +setUp()
        +tearDown()
        +filter_supported_types()
        +evaluate()
        +random_uniform()
        +...test methods()
    }
    
    class TensorFlowTests {
        +test_horovod_rank()
        +test_horovod_size()
        +test_horovod_allreduce_cpu()
        +...more test methods()
    }
    
    class TorchTests {
        +setup()
        +tearDown()
        +convert_cpu_fp16_to_fp32()
        +cast_and_place()
        +filter_supported_types()
        +test_horovod_rank()
        +test_horovod_size()
        +test_horovod_allreduce()
        +...more test methods()
    }
    
    BaseTensorFlowTests <|-- TensorFlowTests
```

Sources: [test/parallel/test_torch.py:59-596](https://github.com/horovod/horovod/blob/master/test/parallel/test_torch.py), [test/parallel/test_tensorflow.py:50-297](https://github.com/horovod/horovod/blob/master/test/parallel/test_tensorflow.py)

## Running Tests

### Prerequisites

Before running tests, ensure you have:

1. Horovod installed in development mode
2. Required framework dependencies installed
3. MPI properly configured (for parallel tests)

### Running Parallel Tests

Parallel tests must be run using `horovodrun` or `mpirun` to simulate distributed training:

```bash
cd test/parallel
horovodrun -np 2 pytest -v test_torch.py
horovodrun -np 2 pytest -v test_tensorflow.py
```

To run all framework tests:

```bash
cd test/parallel
ls -1 test_*.py | xargs -n 1 horovodrun -np 2 pytest -v
```

### Running Integration and Single Tests

Integration and single tests can be run directly with pytest:

```bash
cd test/integration
pytest -v

cd test/single
pytest -v
```

Sources: [docs/contributors.rst:64-89](https://github.com/horovod/horovod/blob/master/docs/contributors.rst)

## Test Implementation Details

### Common Test Patterns

1. **Framework initialization and teardown**:
   Every test class includes setup and teardown methods to initialize and shut down Horovod.

2. **Skip logic for GPU tests**:
   Tests use helper functions like `skip_or_fail_gpu_test` to skip or fail tests that require GPUs when they're not available.

3. **Test variants**:
   Tests typically run across multiple data types and tensor dimensions using `itertools.product`.

### Test Example: Collective Operations

Most tests follow this pattern:

1. Initialize Horovod
2. Create tensors on appropriate devices
3. Perform collective operations
4. Verify results match expected values
5. Shut down Horovod

Here's a visualization of a typical allreduce test flow:

```mermaid
sequenceDiagram
    participant Test as Test Method
    participant Horovod as Horovod Runtime
    participant Device as CPU/GPU Device
    
    Test->>Horovod: hvd.init()
    Test->>Device: Create test tensors
    Test->>Horovod: Perform operation (e.g., allreduce)
    Horovod->>Horovod: Distribute operation across processes
    Horovod->>Device: Update tensor data
    Horovod->>Test: Return result
    Test->>Test: Verify correctness
    Test->>Horovod: hvd.shutdown()
```

Sources: [test/parallel/test_torch.py:168-231](https://github.com/horovod/horovod/blob/master/test/parallel/test_torch.py), [test/parallel/test_tensorflow.py:120-185](https://github.com/horovod/horovod/blob/master/test/parallel/test_tensorflow.py)

## GPU Testing

GPU tests are crucial for verifying Horovod's performance on accelerated hardware. These tests:

1. Check for GPU availability before running
2. Test operations across multiple GPUs
3. Verify framework-specific GPU operations
4. Test CPU-GPU synchronization

```mermaid
flowchart TD
    start["Test start"] --> checkGPU{"GPUs available?"}
    checkGPU -->|"Yes"| testGPU["Run GPU tests"]
    checkGPU -->|"No"| skipGPU["Skip GPU tests"]
    
    testGPU --> testSingleGPU["Test single-GPU operations"]
    testGPU --> testMultiGPU["Test multi-GPU operations"]
    testGPU --> testCPUGPU["Test CPU-GPU interactions"]
    
    testSingleGPU --> verify["Verify results"]
    testMultiGPU --> verify
    testCPUGPU --> verify
    skipGPU --> end["Test end"]
    verify --> end
```

Sources: [test/parallel/test_torch.py:392-432](https://github.com/horovod/horovod/blob/master/test/parallel/test_torch.py), [test/parallel/test_tensorflow.py:621-659](https://github.com/horovod/horovod/blob/master/test/parallel/test_tensorflow.py)

## Continuous Integration

Horovod uses Buildkite for continuous integration testing on both CPU and GPU hardware.

### Test Configuration

Tests are defined in `docker-compose.test.yml` with Docker images built from:

1. `Dockerfile.test.cpu` for CPU tests
2. `Dockerfile.test.gpu` for GPU tests

The pipeline is generated by `.buildkite/gen-pipeline.sh`, which specifies which tests run on which configurations.

### CI Test Flow

```mermaid
flowchart TD
    commit["Code Commit"] --> githubActions["GitHub Actions"]
    githubActions --> cpuTests["Run CPU Tests"]
    githubActions --> triggerBuildkite["Trigger Buildkite"]
    
    triggerBuildkite --> buildkite["Buildkite Pipeline"]
    buildkite --> gpuTests["Run GPU Tests"]
    
    cpuTests --> dockerCPU["Docker CPU Environment"]
    gpuTests --> dockerGPU["Docker GPU Environment"]
    
    dockerCPU --> runParallelCPU["Run Parallel Tests on CPU"]
    dockerCPU --> runIntegrationCPU["Run Integration Tests on CPU"]
    dockerCPU --> runSingleCPU["Run Single Tests on CPU"]
    
    dockerGPU --> runParallelGPU["Run Parallel Tests on GPU"]
    dockerGPU --> runIntegrationGPU["Run Integration Tests on GPU"]
    
    runParallelCPU & runIntegrationCPU & runSingleCPU & runParallelGPU & runIntegrationGPU --> report["Generate Test Report"]
```

Sources: [docs/contributors.rst:95-115](https://github.com/horovod/horovod/blob/master/docs/contributors.rst)

### GPU Configuration in CI

In the AWS CI configuration:
- GPU tests run with 4 GPUs per container
- Most tests run with 2 worker processes
- Model parallelism tests require 2 GPUs per worker (4 GPUs total)

Sources: [docs/contributors.rst:113-115](https://github.com/horovod/horovod/blob/master/docs/contributors.rst)

## Writing New Tests

When writing new tests for Horovod, follow these guidelines:

1. **Place tests in the appropriate directory**:
   - Tests that need to be run across multiple processes go in `test/parallel/`
   - Integration tests go in `test/integration/`
   - Single-process tests go in `test/single/`

2. **Use the base test classes**:
   - Extend the appropriate framework-specific test class
   - Implement `setUp` and `tearDown` methods

3. **Handle resource requirements**:
   - Add skip logic for tests requiring specific resources (e.g., GPUs)
   - Support running on both CPU and GPU when applicable

4. **Test across multiple types and dimensions**:
   - Test operations with different data types, tensor shapes, and device placements
   - Cover edge cases like different ranks having different shapes

5. **Clean up after tests**:
   - Ensure Horovod is properly shut down after each test

Sources: [test/parallel/test_torch.py:59-112](https://github.com/horovod/horovod/blob/master/test/parallel/test_torch.py), [test/parallel/test_tensorflow.py:50-60](https://github.com/horovod/horovod/blob/master/test/parallel/test_tensorflow.py)

## Testing Utilities

Common utility functions are available in `test/utils` for test setup:

| Utility Function | Purpose |
|------------------|---------|
| `mpi_env_rank_and_size` | Gets the current MPI rank and size from environment variables |
| `skip_or_fail_gpu_test` | Skips or fails tests that require GPU when not available |
| `temppath` | Creates a temporary path for file-based tests |

Sources: [test/parallel/test_torch.py:43-47](https://github.com/horovod/horovod/blob/master/test/parallel/test_torch.py), [test/parallel/test_tensorflow.py:41-42](https://github.com/horovod/horovod/blob/master/test/parallel/test_tensorflow.py)

## Testing Framework Support

Horovod tests each framework-specific integration thoroughly:

| Framework | Test File | Major Features Tested |
|-----------|-----------|----------------------|
| PyTorch | `test_torch.py` | Allreduce, allgather, broadcast, process sets |
| TensorFlow | `test_tensorflow.py` | Allreduce, allgather, broadcast, gradients |
| MXNet | `test_mxnet.py` | Allreduce, allgather, broadcast |
| Keras | `test_keras.py` | DistributedOptimizer, callbacks |

Sources: [test/parallel/test_torch.py:1-67](https://github.com/horovod/horovod/blob/master/test/parallel/test_torch.py), [test/parallel/test_tensorflow.py:1-20](https://github.com/horovod/horovod/blob/master/test/parallel/test_tensorflow.py)

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)

</details>



This guide provides comprehensive instructions for contributing to the Horovod project. It covers environment setup, building and testing, adding new features, and the release process. For information about using Horovod for distributed training, see [Training with Horovod](#4), and for details about the CI/CD pipeline, see [CI/CD Pipeline](#8.1).

## Development Environment Setup

Setting up a proper development environment is essential for contributing to Horovod.

### Prerequisites

1. Clone the repository:
   ```bash
   git clone --recursive https://github.com/horovod/horovod.git
   ```

2. Create and activate a virtual environment:
   ```bash
   python3 -m venv env
   . env/bin/activate
   ```

3. Install system dependencies. These can be found in the Dockerfiles used for testing:
   - CPU dependencies: See `apt-get install` commands in [Dockerfile.test.cpu](Dockerfile.test.cpu)
   - GPU dependencies: See `apt-get install` commands in [Dockerfile.test.gpu](Dockerfile.test.gpu)

### Recommended Framework Versions

It's recommended to use the framework versions that match with those used in CI testing. 
These versions are defined in the Docker test files:

- TensorFlow, PyTorch, MXNet versions: [Dockerfile.test.cpu:11-18](Dockerfile.test.cpu:11-18)
- CUDA versions (for GPU development): [Dockerfile.test.gpu:5-9](Dockerfile.test.gpu:5-9)

Sources: [Dockerfile.test.cpu](Dockerfile.test.cpu), [Dockerfile.test.gpu](Dockerfile.test.gpu)

## Development Workflow

The following diagram illustrates the typical development workflow when contributing to Horovod:

```mermaid
graph TB
    subgraph "Setup"
        Clone["git clone --recursive horovod/horovod"] --> VEnv["Create Python Virtual Environment"]
        VEnv --> InstallDeps["Install Dependencies"]
    end

    subgraph "Development"
        InstallDeps --> EditCode["Edit Code"]
        EditCode --> BuildDev["HOROVOD_WITH_PYTORCH=1 HOROVOD_WITH_TENSORFLOW=1 pip install -v -e ."]
        BuildDev --> RunTests["Run Tests"]
        RunTests -- "Fixes needed" --> EditCode
        RunTests -- "Tests pass" --> CreatePR["Create Pull Request"]
    end

    subgraph "CI Pipeline"
        CreatePR --> CIBuild["Buildkite Pipeline Triggered"]
        CIBuild --> TestMatrix["Test Matrix"]
        TestMatrix --> CPUTests["CPU Tests"]
        TestMatrix --> GPUTests["GPU Tests"]
    end
    
    CPUTests -- "All tests pass" --> MergePR["Merge Pull Request"]
    GPUTests -- "All tests pass" --> MergePR
```

Sources: [docs/contributors.rst:10-60](docs/contributors.rst:10-60)

## Building and Installing

From within the Horovod root directory, install Horovod in development/editable mode:

```bash
HOROVOD_WITH_PYTORCH=1 HOROVOD_WITH_TENSORFLOW=1 pip install -v -e .
```

### Build Flags

- `HOROVOD_WITHOUT_[FRAMEWORK]=1`: Disable building Horovod plugins for a specific framework
- `HOROVOD_WITH_[FRAMEWORK]=1`: Error if Horovod plugin for a framework fails to build
- `HOROVOD_DEBUG=1`: Debug build with assertions and disabled optimizations

The full list of environment variables can be found in `setup.py` and the installation documentation.

### Development Mode Notes

- Python code changes take effect immediately
- C++/CUDA code changes require re-running `pip install -v -e .` for incremental build
- Optional dependencies can be installed with brackets e.g., `[test]` for test dependencies
- Use `[dev]` to install CPU versions of all supported deep learning frameworks

```mermaid
graph TD
    subgraph "Build System"
        setuppy["setup.py"] --> CustomBuildExt["custom_build_ext class"]
        CustomBuildExt --> CMakeExtension["CMakeExtension class"]
        
        setuppy -- "builds" --> TensorflowLib["tensorflow_mpi_lib"]
        setuppy -- "builds" --> TorchLib["torch_mpi_lib_v2"]
        setuppy -- "builds" --> MXNetLib["mxnet_mpi_lib"]
    end
    
    subgraph "Framework Libraries"
        TensorflowLib --> TFIntegration["Tensorflow Integration"]
        TorchLib --> PyTorchIntegration["PyTorch Integration"]
        MXNetLib --> MXNetIntegration["MXNet Integration"]
    end
    
    subgraph "Environment Variables"
        EnvVars["HOROVOD_WITH_*"] --> setuppy
        Debug["HOROVOD_DEBUG"] --> setuppy
    end
```

Sources: [setup.py:28-155](setup.py:28-155), [docs/contributors.rst:40-61](docs/contributors.rst:40-61)

## Testing

Horovod has several test suites that must be run in different ways:

### Parallel Tests

These should be invoked via `horovodrun` or `mpirun`. Each framework has its own test file:

```bash
cd test/parallel
horovodrun -np 2 pytest -v test_tensorflow.py
horovodrun -np 2 pytest -v test_torch.py
# Run all framework tests
ls -1 test_*.py | xargs -n 1 horovodrun -np 2 pytest -v
```

### Integration and Single Tests

These are run directly with `pytest`:

```bash
cd test/integration
pytest -v

cd test/single
pytest -v
```

### Testing Notes

- PySpark and Java are required for Spark tests
- Some tests have GPU-only codepaths that will be skipped without GPU support
- Tests that require 4 GPUs will be skipped if fewer are available

```mermaid
graph TB
    subgraph "Test Categories"
        ParallelTests["Parallel Tests<br>/test/parallel/*"] -- "horovodrun" --> FrameworkTests["Framework Tests"]
        FrameworkTests --> TFTest["test_tensorflow.py"]
        FrameworkTests --> TorchTest["test_torch.py"]
        FrameworkTests --> MXNetTest["test_mxnet.py"]
        
        SingleTests["Single Tests<br>/test/single/*"] -- "pytest" --> SingleFrameworkTests["Single Process Tests"]
        
        IntegrationTests["Integration Tests<br>/test/integration/*"] -- "pytest" --> IntegrationFeatures["Integration Features"]
        IntegrationFeatures --> SparkTest["test_spark*.py"]
        IntegrationFeatures --> ElasticTest["test_elastic*.py"]
    end
    
    subgraph "CI Pipeline"
        BKPipeline["Buildkite Pipeline<br>.buildkite/gen-pipeline.sh"] --> TestMatrix["Test Matrix"]
        TestMatrix --> CPUTest["CPU Tests"]
        TestMatrix --> GPUTest["GPU Tests (2x/4x)"]
        
        DockerFiles["Docker Test Files"] --> ComposeCPU["docker-compose.test.yml (CPU)"]
        DockerFiles --> ComposeGPU["docker-compose.test.yml (GPU)"]
    end
```

Sources: [docs/contributors.rst:65-93](docs/contributors.rst:65-93), [.buildkite/gen-pipeline.sh](/.buildkite/gen-pipeline.sh)

## Continuous Integration

Horovod uses Buildkite for continuous integration, running on both CPU and GPU hardware:

- Tests run nightly on the master branch
- Tests run on each commit to a remote branch
- Test configurations are defined in [docker-compose.test.yml](docker-compose.test.yml)
- Docker images are built from [Dockerfile.test.cpu](Dockerfile.test.cpu) and [Dockerfile.test.gpu](Dockerfile.test.gpu)
- Tests are defined in [.buildkite/gen-pipeline.sh](.buildkite/gen-pipeline.sh)

GPU tests run with 4 GPUs per container, with most tests using 2 worker processes. Model parallelism tests require 2 GPUs per worker.

### Test Matrix Structure

```
test-[cpu|gpu|mixed]-[mpi_kind]-py[version]-tf[version]-keras[version]-torch[version]-mxnet[version]-pyspark[version]
```

Example: `test-cpu-gloo-py3_8-tf2_12_0-keras2_12_0-torch2_0_0-mxnet1_9_1-pyspark3_4_0`

Sources: [docker-compose.test.yml](docker-compose.test.yml), [.buildkite/gen-pipeline.sh](/.buildkite/gen-pipeline.sh), [docs/contributors.rst:98-115](docs/contributors.rst:98-115)

## Documentation

The Horovod documentation is published to https://horovod.readthedocs.io/ and rendered from `.rst` files in the `docs` directory.

To set up the documentation build environment:

```bash
cd docs
pip install -r requirements.txt
make clean
```

To build and view the HTML documentation:

```bash
cd docs
make html
open _build/html/index.html
```

Sphinx can render documentation in multiple formats. Run `make` without arguments to see available formats.

Sources: [docs/contributors.rst:120-139](docs/contributors.rst:120-139), [docs/requirements.txt](docs/requirements.txt)

## Adding Custom Operations

Operations in Horovod transform Tensors across workers. Current operation types include Broadcast, Allreduce, and Allgather.

### Creating a New Operation

1. Define a class that inherits from the base operation in the appropriate file under `horovod/common/ops/`:

```cpp
class CustomAllreduce : public AllreduceOp {
public:
  CustomAllreduce(MPIContext* mpi_context, HorovodGlobalState* global_state);

  virtual ~CustomAllreduce() = default;

  Status Execute(std::vector<TensorTableEntry>& entries, const Response& response) override;

  bool Enabled(const ParameterManager& parameter_manager,
               const std::vector<TensorTableEntry>& entries,
               const Response& response) const override;
};
```

2. Implement the `Execute` method to perform the operation on tensor entries.
3. Implement the `Enabled` method to determine when the operation can be used.
4. Add your operation to the `OperationManager` in `CreateOperationManager` in `operations.cc`.

### Operation Ordering

Operations are checked in order, and the first enabled operation is performed:

1. Custom operations triggered by runtime parameters (e.g., `NCCLHierarchicalAllreduce`)
2. Accelerated operations for specialized hardware (e.g., `NCCLAllreduce`)
3. Default operations using standard CPUs and host memory (e.g., `MPIAllreduce`)

Sources: [docs/contributors.rst:144-192](docs/contributors.rst:144-192)

## Adding Compression Algorithms

Gradient compression reduces data transfer during Allreduce operations. Compression is implemented per framework in `horovod/[framework]/compression.py`.

### Implementing a New Compressor

1. Create a new class inheriting from `Compressor`:

```python
class CustomCompressor(Compressor):
    @staticmethod
    def compress(tensor):
        # compression logic
        return tensor_compressed, ctx

    @staticmethod
    def decompress(tensor, ctx):
        # decompression logic
        return tensor_decompressed
```

2. Add your compressor to the `Compression` class:

```python
class Compression(object):
    # ...
    custom = CustomCompressor
```

3. Use your compressor with the `DistributedOptimizer`:

```python
opt = hvd.DistributedOptimizer(opt, compression=hvd.Compression.custom)
```

Sources: [docs/contributors.rst:195-238](docs/contributors.rst:195-238)

## Horovod on Spark

The `horovod.spark` package enables running Horovod jobs on Spark clusters. 

### Architecture

```mermaid
sequenceDiagram
    participant Driver as "Spark Driver<br>(Horovod Job)"
    participant Executor as "Spark Executor"
    participant Task as "Spark Task<br>(horovod.spark._task_fn)"
    participant MPI as "MPI Process"
    
    Driver->>Executor: Create num_proc tasks
    Executor->>Task: Run _task_fn
    Task->>Driver: Register with IP, port, host hash
    Driver->>Task: Signal all tasks are up
    Driver->>MPI: Launch mpi_run
    MPI->>Task: Connect via mpirun_rsh
    Task->>MPI: Execute orted command
    MPI->>Task: Launch Python function
    Task->>Driver: Return results
```

Key points:
- Horovod job becomes the Spark driver
- Creates `num_proc` tasks on the Spark cluster
- Each task registers with the driver
- Driver signals all tasks when they're all running
- MPI connects to executors via `horovod.spark.driver.mpirun_rsh`
- One `orted` process runs per executor
- Python functions run inside the first task per executor

### Elastic Horovod on Spark

Elastic Horovod on Spark has specific constraints:
- Each host has at most a single slot
- Host hash includes task index
- No shared memory across tasks on the same host

### Host Hash

The host hash represents a unit of processing power with shared memory:
- Regular hosts in standard setups
- Individual executors when using YARN
- Can include task index for Elastic Horovod to simplify auto-scaling

Sources: [docs/contributors.rst:243-294](docs/contributors.rst:243-294)

## Pull Request Workflow

When contributing to Horovod, follow these steps:

1. Fork the repository on GitHub
2. Create a feature branch for your changes
3. Make your changes, following the coding standards
4. Write or update tests for your changes
5. Run tests locally to ensure they pass
6. Submit a pull request to the main repository
7. Address any review comments and update your PR as needed

## Release Process

This section applies to contributors with permissions to release new versions of Horovod.

### Version Bump

1. Make a PR that changes `__version__` in `horovod/__init__.py`
2. Get the PR reviewed and merged

### Tagging

After the version bump PR is merged:

```bash
git tag -a v0.XX.0 -m "Release description"
git push origin v0.XX.0
```

### Creating a Release

1. Go to GitHub and create a new release based on the tag
2. This triggers a workflow that uploads the Horovod source distribution to PyPI
3. Verify the release by installing the new version: `pip install --upgrade horovod`

```mermaid
graph TD
    subgraph "Release Process"
        VersionBump["Create PR for Version Bump<br>horovod/__init__.py"] --> MergePR["Merge PR"]
        MergePR --> TagRelease["Create Git Tag<br>git tag -a vX.Y.Z"]
        TagRelease --> PushTag["Push Tag<br>git push origin vX.Y.Z"]
        PushTag --> CreateRelease["Create GitHub Release"]
        CreateRelease --> WorkflowTrigger["GitHub Workflow Triggered"]
        WorkflowTrigger --> PyPIUpload["Upload to PyPI"]
        PyPIUpload --> VerifyRelease["Verify Release<br>pip install --upgrade horovod"]
    end
```

Sources: [docs/contributors.rst:297-330](docs/contributors.rst:297-330)

## Testing Infrastructure Diagram

The following diagram shows how the testing infrastructure is organized:

```mermaid
graph TD
    subgraph "Test Files"
        ParallelTests["Parallel Tests<br>/test/parallel/"]
        SingleTests["Single Tests<br>/test/single/"]
        IntegrationTests["Integration Tests<br>/test/integration/"]
    end
    
    subgraph "CI Configuration"
        Pipeline["Pipeline Generator<br>.buildkite/gen-pipeline.sh"]
        DockerCompose["Docker Compose<br>docker-compose.test.yml"]
        DockerCPU["CPU Dockerfile<br>Dockerfile.test.cpu"]
        DockerGPU["GPU Dockerfile<br>Dockerfile.test.gpu"]
    end
    
    subgraph "Test Functions"
        RunTest["run_test()"]
        RunMPI["run_mpi()"]
        RunGloo["run_gloo()"]
        RunSpark["run_spark_integration()"]
    end
    
    Pipeline --> TestMatrix["Test Matrix Generation"]
    TestMatrix --> BuildTest["build_test()"]
    BuildTest --> DockerCompose
    
    Pipeline --> RunTest
    RunTest --> RunMPI
    RunTest --> RunGloo
    RunTest --> RunSpark
    
    DockerCompose --> DockerCPU
    DockerCompose --> DockerGPU
    
    RunMPI --> ParallelTests
    RunGloo --> ParallelTests
    RunMPI --> IntegrationTests
    RunGloo --> IntegrationTests
    RunSpark --> IntegrationTests
```

Sources: [.buildkite/gen-pipeline.sh](/.buildkite/gen-pipeline.sh), [docker-compose.test.yml](docker-compose.test.yml)

---

# Page: Build System Deep Dive

# Build System Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/gen-pipeline.sh](.buildkite/gen-pipeline.sh)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile.test.cpu](Dockerfile.test.cpu)
- [Dockerfile.test.gpu](Dockerfile.test.gpu)
- [cmake/Utilities.cmake](cmake/Utilities.cmake)
- [docker-compose.test.yml](docker-compose.test.yml)
- [horovod/mxnet/CMakeLists.txt](horovod/mxnet/CMakeLists.txt)
- [horovod/spark/keras/tensorflow.py](horovod/spark/keras/tensorflow.py)
- [horovod/tensorflow/CMakeLists.txt](horovod/tensorflow/CMakeLists.txt)
- [horovod/tensorflow/xla_mpi_ops.cc](horovod/tensorflow/xla_mpi_ops.cc)
- [horovod/torch/CMakeLists.txt](horovod/torch/CMakeLists.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides detailed technical documentation of Horovod's build system, covering the CMake-based configuration, Python extension compilation, framework detection, and cross-platform considerations. This page focuses on the internal mechanics of how Horovod's C++ extensions are built and linked against various frameworks and communication backends.

For general installation instructions, see [Setup and Installation](#3). For an overview of the build process, see [Build Process](#3.1). For information about the CI/CD testing infrastructure, see [CI/CD Pipeline](#8.1).

---

## Build System Architecture

Horovod uses a two-layer build system that combines Python's setuptools with CMake for native extension compilation. The build process is initiated through `setup.py`, which invokes CMake to detect available frameworks and backends, compile C++ source files, and produce shared library extensions.

### High-Level Build Flow

```mermaid
graph TB
    USER["User runs:<br/>pip install horovod<br/>or python setup.py install"]
    SETUP["setup.py<br/>setuptools entry point"]
    BUILD_EXT["custom_build_ext<br/>CustomBuildExt class"]
    CMAKE_BIN["get_cmake_bin()<br/>Find/install CMake 3.13+"]
    CMAKE_GEN["CMake Configuration<br/>Framework detection<br/>Backend detection"]
    CMAKE_BUILD["CMake Build<br/>Compile C++ extensions"]
    
    EXTS["Extension Artifacts<br/>mpi_lib.so (TensorFlow)<br/>mpi_lib_v2.so (PyTorch)<br/>mpi_lib.so (MXNet)"]
    META["metadata.json<br/>Framework versions"]
    
    USER --> SETUP
    SETUP --> BUILD_EXT
    BUILD_EXT --> CMAKE_BIN
    CMAKE_BIN --> CMAKE_GEN
    CMAKE_GEN --> CMAKE_BUILD
    CMAKE_BUILD --> EXTS
    CMAKE_BUILD --> META
    
    style CMAKE_GEN fill:#f9f9f9
    style CMAKE_BUILD fill:#f9f9f9
```

**Overview**: The build starts when a user runs pip install or setup.py directly. The `custom_build_ext` class in setup.py ensures CMake is available, configures the build based on detected frameworks and backends, then compiles the C++ extensions into shared libraries.

Sources: [setup.py:1-261](), [CMakeLists.txt:1-394]()

---

## setup.py Build Orchestration

The `setup.py` file defines three CMake-based extensions and a custom build command that orchestrates the entire compilation process.

### Extension Definitions

```mermaid
graph LR
    SETUP["setup.py"]
    TF_EXT["CMakeExtension<br/>tensorflow.mpi_lib"]
    PT_EXT["CMakeExtension<br/>torch.mpi_lib_v2"]
    MX_EXT["CMakeExtension<br/>mxnet.mpi_lib"]
    
    SETUP --> TF_EXT
    SETUP --> PT_EXT
    SETUP --> MX_EXT
    
    TF_EXT --> TF_OUT["horovod/tensorflow/mpi_lib.so"]
    PT_EXT --> PT_OUT["horovod/torch/mpi_lib_v2.so"]
    MX_EXT --> MX_OUT["horovod/mxnet/mpi_lib.so"]
```

**Extension Registration**: Three `CMakeExtension` objects are defined for TensorFlow, PyTorch, and MXNet. Each extension points to the same root CMakeLists.txt but produces different output libraries based on CMake subdirectory configurations.

Sources: [setup.py:35-48]()

### custom_build_ext Class

The `custom_build_ext` class extends setuptools' `build_ext` command to integrate CMake into the Python build process:

| Method | Purpose |
|--------|---------|
| `build_extensions()` | Main entry point that orchestrates CMake configuration and build |
| `get_cmake_bin()` | Ensures CMake 3.13+ is available, installing temporarily if needed |
| `is_build_action()` | Determines if the current command requires compilation |

**CMake Version Management**: The build system requires CMake 3.13 or later. If not found, it temporarily installs CMake via pip to a temporary directory for the build:

Sources: [setup.py:66-96](), [setup.py:99-155]()

### Build Configuration

The `build_extensions()` method constructs CMake arguments and invokes the build:

```python
# Key configurations from setup.py
config = 'Debug' if self.debug or os.environ.get('HOROVOD_DEBUG') == "1" else 'RelWithDebInfo'
cmake_args = [
    '-DCMAKE_BUILD_TYPE=' + config,
    '-DCMAKE_LIBRARY_OUTPUT_DIRECTORY_{}={}'.format(config.upper(), build_dir),
    '-DPYTHON_EXECUTABLE:FILEPATH=' + sys.executable
]
```

The build process:
1. Determines build type (Debug or RelWithDebInfo)
2. Sets output directory for compiled extensions
3. Specifies Python executable for framework detection
4. Invokes CMake generation and build commands

Sources: [setup.py:106-148]()

---

## CMake Configuration and Detection

The root `CMakeLists.txt` orchestrates framework and backend detection, sets compiler flags, and includes framework-specific subdirectories.

### CMake Detection Flow

```mermaid
graph TB
    START["CMakeLists.txt Entry"]
    META["create_metadata()<br/>Initialize metadata.json"]
    
    SOURCES["Add Common Sources<br/>operations.cc, controller.cc, etc."]
    
    MPI_CHECK{{"Check MPI<br/>HOROVOD_WITHOUT_MPI<br/>HOROVOD_WITH_MPI"}}
    MPI_FIND["find_package(MPI)"]
    MPI_ADD["Add MPI sources<br/>mpi_context.cc<br/>mpi_operations.cc"]
    
    GPU_CHECK{{"Check GPU Ops<br/>HOROVOD_GPU_OPERATIONS<br/>HOROVOD_GPU_*"}}
    CUDA_CHECK["check_language(CUDA)<br/>find_package(CUDAToolkit)"]
    CUDA_ADD["add_cuda()<br/>Add cuda_operations.cc"]
    
    NCCL_CHECK{{"NCCL Required?"}}
    NCCL_FIND["find_package(NCCL)"]
    NCCL_ADD["Add nccl_operations.cc"]
    
    GLOO_CHECK{{"Check Gloo<br/>HOROVOD_WITHOUT_GLOO"}}
    GLOO_ADD["add_subdirectory(gloo)<br/>Add gloo_operations.cc"]
    
    CCL_CHECK{{"Check CCL<br/>CCL_ROOT env var"}}
    CCL_ADD["Add ccl_operations.cc"]
    
    FW_SUB["Add Framework Subdirs<br/>tensorflow/<br/>torch/<br/>mxnet/"]
    
    START --> META
    META --> SOURCES
    SOURCES --> MPI_CHECK
    MPI_CHECK -->|Not disabled| MPI_FIND
    MPI_FIND --> MPI_ADD
    MPI_CHECK -->|Disabled| GPU_CHECK
    MPI_ADD --> GPU_CHECK
    
    GPU_CHECK -->|Enabled| CUDA_CHECK
    CUDA_CHECK --> CUDA_ADD
    GPU_CHECK -->|Disabled| GLOO_CHECK
    CUDA_ADD --> NCCL_CHECK
    
    NCCL_CHECK -->|Yes| NCCL_FIND
    NCCL_FIND --> NCCL_ADD
    NCCL_CHECK -->|No| GLOO_CHECK
    NCCL_ADD --> GLOO_CHECK
    
    GLOO_CHECK -->|Not disabled| GLOO_ADD
    GLOO_CHECK -->|Disabled| CCL_CHECK
    GLOO_ADD --> CCL_CHECK
    
    CCL_CHECK -->|CCL_ROOT set| CCL_ADD
    CCL_CHECK -->|Not set| FW_SUB
    CCL_ADD --> FW_SUB
    
    style MPI_CHECK fill:#f0f0f0
    style GPU_CHECK fill:#f0f0f0
    style NCCL_CHECK fill:#f0f0f0
    style GLOO_CHECK fill:#f0f0f0
    style CCL_CHECK fill:#f0f0f0
```

**Detection Logic**: CMake systematically checks for available backends (MPI, NCCL, Gloo, oneCCL) and GPU support (CUDA/ROCm), adding appropriate source files and compile definitions based on what's found. The process is controlled by environment variables like `HOROVOD_WITHOUT_MPI`, `HOROVOD_GPU_OPERATIONS`, and `CCL_ROOT`.

Sources: [CMakeLists.txt:132-275](), [CMakeLists.txt:293-313]()

### Backend Detection Details

The CMake configuration uses `find_package()` calls and environment variable checks to detect available backends:

| Backend | Detection Method | Key Environment Variables | Sources Added |
|---------|-----------------|---------------------------|---------------|
| MPI | `find_package(MPI)` | `HOROVOD_WITHOUT_MPI`, `HOROVOD_WITH_MPI` | `mpi_context.cc`, `mpi_controller.cc`, `mpi_operations.cc` |
| NCCL | `find_package(NCCL)` | `HOROVOD_GPU_OPERATIONS=NCCL` | `nccl_operations.cc` |
| Gloo | `add_subdirectory(third_party/gloo)` | `HOROVOD_WITHOUT_GLOO` | `gloo_context.cc`, `gloo_operations.cc` |
| oneCCL | Check `CCL_ROOT` env var | `CCL_ROOT`, `CCL_CONFIGURATION` | `ccl_operations.cc` |
| CUDA | `check_language(CUDA)` | `HOROVOD_CUDA_HOME`, `HOROVOD_GPU_OPERATIONS` | `cuda_operations.cc`, `gpu_operations.cc` |

Sources: [CMakeLists.txt:132-150](), [CMakeLists.txt:180-214](), [CMakeLists.txt:216-244](), [CMakeLists.txt:257-266](), [CMakeLists.txt:293-313]()

### GPU Operation Configuration

GPU operations can be selectively enabled for different collective operations using environment variables:

```mermaid
graph LR
    ENV_VAR["HOROVOD_GPU_OPERATIONS<br/>or HOROVOD_GPU_ALLREDUCE<br/>HOROVOD_GPU_ALLGATHER, etc."]
    
    SET_GPU_OP["set_gpu_op() macro<br/>Convert to single char"]
    
    DEFINES["Compile Definitions<br/>HOROVOD_GPU_ALLREDUCE=M/N<br/>HOROVOD_GPU_ALLGATHER=M/N<br/>HOROVOD_GPU_BROADCAST=M/N"]
    
    OPS["Runtime Selection<br/>MPI: 'M' (77)<br/>NCCL: 'N' (78)"]
    
    ENV_VAR --> SET_GPU_OP
    SET_GPU_OP --> DEFINES
    DEFINES --> OPS
```

**GPU Operation Selection**: Each collective operation (allreduce, allgather, broadcast, alltoall, reducescatter) can use different GPU backends. The `set_gpu_op()` macro converts the backend choice to ASCII characters ('M' for MPI, 'N' for NCCL) which are passed as compile-time definitions.

Sources: [CMakeLists.txt:109-121](), [cmake/Utilities.cmake:60-74](), [cmake/Utilities.cmake:76-135]()

---

## Framework-Specific Extension Compilation

Each ML framework (TensorFlow, PyTorch, MXNet) has its own CMakeLists.txt that handles framework detection, version checking, and extension compilation.

### Framework Detection Pattern

All three frameworks follow a similar detection pattern:

```mermaid
graph TB
    CHECK_DISABLED{{"Check if disabled<br/>HOROVOD_WITHOUT_<FW>"}}
    FIND_PKG["find_package(<Framework>)"]
    VERSION_CHECK["Check min version<br/>Set C++ standard"]
    CUDA_CHECK{{"Framework has<br/>GPU support?"}}
    ADD_CUDA["Call add_cuda()<br/>if not already enabled"]
    APPEND_META["Append version to<br/>metadata.json"]
    LINK_LIBS["Determine linker libs<br/>Gloo, CUDA kernels, etc."]
    ADD_LIB["add_library() and<br/>set_target_properties()"]
    
    CHECK_DISABLED -->|Not disabled| FIND_PKG
    CHECK_DISABLED -->|Disabled| END["return()"]
    FIND_PKG -->|Found| VERSION_CHECK
    FIND_PKG -->|Not found| END
    VERSION_CHECK --> CUDA_CHECK
    CUDA_CHECK -->|Has CUDA| ADD_CUDA
    CUDA_CHECK -->|No CUDA| APPEND_META
    ADD_CUDA --> APPEND_META
    APPEND_META --> LINK_LIBS
    LINK_LIBS --> ADD_LIB
    
    style CHECK_DISABLED fill:#f0f0f0
    style CUDA_CHECK fill:#f0f0f0
```

**Framework Detection**: Each framework subdirectory checks if the framework is disabled, uses `find_package()` to locate the framework, validates the version, handles GPU support requirements, and appends version information to metadata.json.

Sources: [horovod/tensorflow/CMakeLists.txt:1-94](), [horovod/torch/CMakeLists.txt:1-105](), [horovod/mxnet/CMakeLists.txt:1-60]()

### TensorFlow Extension Build

The TensorFlow extension requires TensorFlow 1.15.0 or later and handles C++11/C++17 ABI variations:

| Configuration | Value |
|---------------|-------|
| Min Version | 1.15.0 |
| Target Library | `tensorflow` → `mpi_lib.so` |
| C++ Standard | C++17 for TF ≥ 2.10, C++14 otherwise |
| Sources | `mpi_ops.cc`, `xla_mpi_ops.cc` |
| Special Handling | Searches TF for Eigen and Flatbuffers headers |

**Eigen and Flatbuffers**: TensorFlow may include its own Eigen and Flatbuffers headers. The build system searches TensorFlow's include paths first, falling back to bundled versions if not found.

Sources: [horovod/tensorflow/CMakeLists.txt:1-94]()

### PyTorch Extension Build

The PyTorch extension requires PyTorch 1.5.0 or later and handles ROCm hipification:

| Configuration | Value |
|---------------|-------|
| Min Version | 1.5.0 |
| Target Library | `pytorch` → `mpi_lib_v2.so` |
| C++ Standard | C++17 for PyTorch ≥ 2.1, C++14 otherwise |
| Sources | `handle_manager.cc`, `ready_event.cc`, `cuda_util.cc`, `mpi_ops_v2.cc`, `adapter_v2.cc` |
| ROCm Support | Hipifies source files if ROCm detected |

**ROCm Hipification**: When PyTorch is built with ROCm support, the build system runs `hipify_python` to convert CUDA-specific code to HIP equivalents, renaming files with `_hip` suffix.

Sources: [horovod/torch/CMakeLists.txt:1-105](), [horovod/torch/CMakeLists.txt:40-44](), [horovod/torch/CMakeLists.txt:82-94]()

### MXNet Extension Build

The MXNet extension is the simplest, requiring MXNet 1.4.1 or later:

| Configuration | Value |
|---------------|-------|
| Min Version | 1.4.1 |
| Target Library | `mxnet` → `mpi_lib.so` |
| C++ Standard | C++14 |
| Sources | `mpi_ops.cc`, `tensor_util.cc`, `cuda_util.cc`, `adapter.cc` |
| Compile Flags | `-DMSHADOW_USE_MKL=0 -DMSHADOW_USE_F16C=0` |

Sources: [horovod/mxnet/CMakeLists.txt:1-60]()

---

## Build Configuration Options

The build system supports extensive configuration through environment variables that control which backends and frameworks are built.

### Environment Variable Reference

```mermaid
graph TB
    subgraph "Framework Control"
        WITHOUT_TF["HOROVOD_WITHOUT_TENSORFLOW"]
        WITHOUT_PT["HOROVOD_WITHOUT_PYTORCH"]
        WITHOUT_MX["HOROVOD_WITHOUT_MXNET"]
        WITH_TF["HOROVOD_WITH_TENSORFLOW"]
        WITH_PT["HOROVOD_WITH_PYTORCH"]
        WITH_MX["HOROVOD_WITH_MXNET"]
    end
    
    subgraph "Backend Control"
        WITHOUT_MPI["HOROVOD_WITHOUT_MPI"]
        WITHOUT_GLOO["HOROVOD_WITHOUT_GLOO"]
        WITH_MPI["HOROVOD_WITH_MPI"]
        CCL_ROOT["CCL_ROOT"]
    end
    
    subgraph "GPU Configuration"
        GPU_OPS["HOROVOD_GPU_OPERATIONS"]
        GPU_ALLREDUCE["HOROVOD_GPU_ALLREDUCE"]
        GPU_ALLGATHER["HOROVOD_GPU_ALLGATHER"]
        CUDA_HOME["HOROVOD_CUDA_HOME"]
    end
    
    subgraph "CPU Operations"
        CPU_OPS["HOROVOD_CPU_OPERATIONS"]
    end
    
    subgraph "Build Control"
        DEBUG["HOROVOD_DEBUG"]
        SKIP_COMPILE["HOROVOD_SKIP_COMPILE"]
        BUILD_ARCH["HOROVOD_BUILD_ARCH_FLAGS"]
        CMAKE["HOROVOD_CMAKE"]
    end
```

**Configuration Variables**: The build system respects numerous environment variables that control framework inclusion, backend selection, GPU operations, CPU operations, and general build settings.

### Common Build Scenarios

| Scenario | Environment Variables |
|----------|----------------------|
| GPU build with NCCL | `HOROVOD_GPU_OPERATIONS=NCCL` |
| CPU-only with Gloo | `HOROVOD_WITHOUT_MPI=1` (Gloo auto-enabled) |
| MPI + Gloo | `HOROVOD_GPU_OPERATIONS=MPI` or both enabled by default |
| oneCCL backend | `CCL_ROOT=/path/to/oneccl` |
| Skip TensorFlow | `HOROVOD_WITHOUT_TENSORFLOW=1` |
| Require PyTorch | `HOROVOD_WITH_PYTORCH=1` (makes it required) |
| Debug build | `HOROVOD_DEBUG=1` |

Sources: [CMakeLists.txt:104-121](), [CMakeLists.txt:132-150](), [CMakeLists.txt:293-313](), [CMakeLists.txt:320-341](), [setup.py:101-104](), [setup.py:108]()

### CPU Operations Default Backend

The `HOROVOD_CPU_OPERATIONS` variable sets the default backend for CPU collective operations:

```python
# Valid values: MPI, CCL, GLOO
# Translated to compile definitions:
# MPI  -> HOROVOD_CPU_OPERATIONS_DEFAULT=M (77)
# CCL  -> HOROVOD_CPU_OPERATIONS_DEFAULT=C (67)
# GLOO -> HOROVOD_CPU_OPERATIONS_DEFAULT=G (71)
```

Sources: [CMakeLists.txt:320-341]()

---

## Metadata Generation

The build system generates a `metadata.json` file that records which frameworks were detected and their versions. This metadata is used at runtime to determine available functionality.

### Metadata File Structure

```mermaid
graph LR
    CREATE["create_metadata()<br/>cmake/Utilities.cmake"]
    INIT["Initialize:<br/>metadata.json with {"]
    
    TF_APPEND["TensorFlow CMake<br/>Append: tensorflow: version"]
    PT_APPEND["PyTorch CMake<br/>Append: pytorch: version"]
    MX_APPEND["MXNet CMake<br/>Append: mxnet: version"]
    
    FINALIZE["Root CMake<br/>Finalize: dummy: none }"]
    
    OUTPUT["horovod/metadata.json"]
    
    CREATE --> INIT
    INIT --> TF_APPEND
    INIT --> PT_APPEND
    INIT --> MX_APPEND
    TF_APPEND --> FINALIZE
    PT_APPEND --> FINALIZE
    MX_APPEND --> FINALIZE
    FINALIZE --> OUTPUT
```

**Metadata Generation Flow**: The metadata file is created in the build output directory. Each framework's CMakeLists.txt appends its version. The root CMakeLists.txt finalizes the JSON with a dummy entry and closing brace.

Example metadata.json:
```json
{
"tensorflow": "2.12.0",
"pytorch": "2.0.0",
"mxnet": "1.9.1",
"dummy": "none"
}
```

Sources: [cmake/Utilities.cmake:31-39](), [horovod/tensorflow/CMakeLists.txt:25](), [horovod/torch/CMakeLists.txt:28](), [horovod/mxnet/CMakeLists.txt:19](), [CMakeLists.txt:355]()

### Metadata Usage

The metadata file is installed alongside Horovod's Python package and read at runtime:

| Variable | Location | Purpose |
|----------|----------|---------|
| `_FRAMEWORK_METADATA_FILE` | [setup.py:33]() | Path to metadata.json |
| Metadata copy | [setup.py:149-154]() | Copied during develop mode |

In develop mode, the metadata file is copied from the build directory to the source directory to ensure it's accessible.

Sources: [setup.py:33](), [setup.py:149-154]()

---

## ABI Compatibility Handling

Horovod must handle C++ ABI compatibility when different frameworks are compiled with different C++ ABI versions. The build system creates multiple versions of Gloo and CUDA kernels to match framework ABIs.

### ABI Variation Strategy

```mermaid
graph TB
    GLOO_ORIG["gloo library<br/>_GLIBCXX_USE_CXX11_ABI=1"]
    GLOO_COMPAT["compatible_gloo library<br/>_GLIBCXX_USE_CXX11_ABI=0"]
    GLOO_CXX17["compatible17_gloo library<br/>C++17, ABI varies"]
    
    CUDA_ORIG["horovod_cuda_kernels<br/>_GLIBCXX_USE_CXX11_ABI=1"]
    CUDA_COMPAT["compatible_horovod_cuda_kernels<br/>_GLIBCXX_USE_CXX11_ABI=0"]
    
    TF_CHECK{{"TensorFlow<br/>CXX11 ABI?"}}
    TF_CXX17{{"TensorFlow<br/>CXX17?"}}
    PT_CHECK{{"PyTorch<br/>CXX11 ABI?"}}
    PT_CXX17{{"PyTorch<br/>CXX17?"}}
    MX_CHECK{{"MXNet<br/>CXX11 ABI?"}}
    
    TF_CHECK -->|Yes| TF_CXX17
    TF_CHECK -->|No| GLOO_COMPAT
    TF_CXX17 -->|Yes| GLOO_CXX17
    TF_CXX17 -->|No| GLOO_ORIG
    
    PT_CHECK -->|Yes| PT_CXX17
    PT_CHECK -->|No| GLOO_COMPAT
    PT_CXX17 -->|Yes| GLOO_CXX17
    PT_CXX17 -->|No| GLOO_ORIG
    
    MX_CHECK -->|Yes| GLOO_ORIG
    MX_CHECK -->|No| GLOO_COMPAT
    
    style TF_CHECK fill:#f0f0f0
    style TF_CXX17 fill:#f0f0f0
    style PT_CHECK fill:#f0f0f0
    style PT_CXX17 fill:#f0f0f0
    style MX_CHECK fill:#f0f0f0
```

**ABI Compatibility**: When frameworks use different C++ ABIs, Horovod duplicates Gloo subdirectory and CUDA kernel libraries with different compile flags to match each framework's ABI. This allows TensorFlow, PyTorch, and MXNet extensions to coexist even with incompatible ABIs.

Sources: [CMakeLists.txt:366-393]()

### Gloo Duplication Process

The build system creates up to three versions of Gloo:

1. **gloo**: Standard build with C++11 ABI
2. **compatible_gloo**: C++11 ABI disabled (`_GLIBCXX_USE_CXX11_ABI=0`)
3. **compatible17_gloo**: C++17 standard with varying ABI

The duplication process:
1. Copy `third_party/gloo/` to new directory
2. Modify CMakeLists.txt to rename targets
3. Add subdirectory with appropriate compile definitions

Sources: [CMakeLists.txt:368-375](), [CMakeLists.txt:378-393]()

### Framework ABI Detection

Each framework's CMakeLists.txt detects and exports its ABI configuration:

| Framework | C++11 ABI Variable | C++17 Variable | Detection Method |
|-----------|-------------------|----------------|------------------|
| TensorFlow | `Tensorflow_CXX11` | `Tensorflow_CXX17` | Version check (≥2.10 → C++17) |
| PyTorch | `Pytorch_CXX11` | `Pytorch_CXX17` | Version check (≥2.1 → C++17) |
| MXNet | `Mxnet_CXX11` | N/A | Uses C++14 standard |

Sources: [horovod/tensorflow/CMakeLists.txt:17-22](), [horovod/torch/CMakeLists.txt:17-25]()

---

## Compiler Flags and Optimization

The build system sets various compiler flags for optimization, architecture-specific features, and cross-platform compatibility.

### Standard Compiler Flags

```python
# From CMakeLists.txt
CMAKE_CXX_FLAGS = "-pthread -fPIC -Wall -ftree-vectorize"
CMAKE_CXX_STANDARD = 14  # Default, overridden by frameworks
```

**Base Flags**: All extensions use threading, position-independent code, warnings, and tree vectorization. The C++ standard is set to 14 by default but overridden to 17 for newer framework versions.

Sources: [CMakeLists.txt:19-21](), [CMakeLists.txt:86]()

### Architecture-Specific Optimization

The build system detects and applies architecture-specific optimizations:

```mermaid
graph LR
    ARCH_FLAGS["-mf16c -mavx -mfma"]
    DETECT["set_build_arch_flags()<br/>Detect gcc -march=native"]
    CHECK["Check each flag<br/>against compiler output"]
    APPLY["Add to CMAKE_CXX_FLAGS"]
    
    ARCH_FLAGS --> DETECT
    DETECT --> CHECK
    CHECK --> APPLY
```

**Architecture Detection**: The `set_build_arch_flags()` macro runs gcc with `-march=native` to detect supported CPU features. It then checks which optimization flags (f16c, AVX, FMA) are supported and adds them to the build.

Sources: [CMakeLists.txt:93-95](), [cmake/Utilities.cmake:41-58]()

### Build Type Optimization Levels

| Build Type | Optimization | Debug Info | Usage |
|------------|-------------|------------|-------|
| RelWithDebInfo | `-O3` | Yes | Default production builds |
| Debug | `-O0` | Full | Debugging (HOROVOD_DEBUG=1) |
| Release | `-O3` | No | Not commonly used |

The default `RelWithDebInfo` type is changed from `-O2` to `-O3` for better performance.

Sources: [CMakeLists.txt:88-91](), [setup.py:108]()

### Linker Flags and Symbol Visibility

Platform-specific linker flags control symbol visibility and versioning:

**macOS**:
```cmake
-undefined dynamic_lookup
-Wl,-exported_symbols_list,${CMAKE_SOURCE_DIR}/horovod.exp
```

**Linux**:
```cmake
-Wl,--version-script=${CMAKE_SOURCE_DIR}/horovod.lds
-Wl,-Bsymbolic-functions
-Wl,-z,relro,-z,now
```

These flags ensure proper symbol export control and security hardening.

Sources: [CMakeLists.txt:97-102]()

---

## Cross-Platform Considerations

The build system supports Linux, macOS, Windows (limited), and multiple GPU platforms (CUDA, ROCm).

### Platform-Specific Adaptations

```mermaid
graph TB
    PLATFORM{{"Platform Detection"}}
    
    LINUX["Linux<br/>Standard MPI/NCCL/Gloo"]
    MACOS["macOS<br/>Use libuv for Gloo"]
    
    GPU{{"GPU Platform"}}
    CUDA["NVIDIA CUDA<br/>cudaMalloc, cudaStreamWaitEvent"]
    ROCM["AMD ROCm<br/>hipMalloc, hipStreamWaitEvent<br/>Hipify sources"]
    
    PLATFORM -->|Linux| LINUX
    PLATFORM -->|macOS| MACOS
    
    LINUX --> GPU
    MACOS --> GPU
    
    GPU -->|CUDA| CUDA
    GPU -->|ROCm| ROCM
    
    style PLATFORM fill:#f0f0f0
    style GPU fill:#f0f0f0
```

**Platform Support**: The build adapts to the host platform and GPU architecture, using appropriate system libraries and API calls. macOS requires libuv for Gloo's transport layer, while ROCm requires hipification of CUDA code.

### macOS Gloo Configuration

On macOS, Gloo uses libuv instead of TCP sockets:

```cmake
if(${CMAKE_SYSTEM_NAME} MATCHES "Darwin")
    set(USE_LIBUV ON CACHE BOOL "use libuv for gloo transport" FORCE)
endif()
```

Sources: [CMakeLists.txt:299-301]()

### ROCm/HIP Support

When PyTorch is built with ROCm, the build system:
1. Detects ROCm support in PyTorch
2. Runs hipify_python to convert CUDA code to HIP
3. Renames files with `_hip` suffix (e.g., `ready_event_hip.cc`)
4. Links against ROCm libraries

The hipification command:
```python
hipify_python.hipify(
    project_directory='${PROJECT_SOURCE_DIR}/horovod/torch',
    output_directory='${PROJECT_SOURCE_DIR}/horovod/torch',
    extensions=('.cc', '.h'),
    includes=('*'),
    show_detailed=True,
    is_pytorch_extension=True
)
```

Sources: [horovod/torch/CMakeLists.txt:35-44](), [horovod/torch/CMakeLists.txt:82-94]()

### Python Suffix Detection

The build system detects the correct Python extension suffix for the platform:

```cmake
execute_process(
    COMMAND ${PY_EXE} -c "import sysconfig; 
        print(next(x for x in [
            sysconfig.get_config_var('EXT_SUFFIX'), 
            sysconfig.get_config_var('SO'), 
            '.so'
        ] if x))"
    OUTPUT_VARIABLE Python_SUFFIX
)
```

This ensures extensions use the correct suffix (`.so`, `.pyd`, etc.) for the platform.

Sources: [CMakeLists.txt:344-345]()

---

## Build Output Structure

The build process produces shared libraries in a structured output directory that mirrors the Python package layout.

### Output Directory Layout

```
build/lib.<platform>/
└── horovod/
    ├── metadata.json
    ├── tensorflow/
    │   └── mpi_lib.so
    ├── torch/
    │   └── mpi_lib_v2.so
    └── mxnet/
        └── mpi_lib.so
```

**Output Structure**: The `CMAKE_LIBRARY_OUTPUT_DIRECTORY` is set to match Python's package structure. Each framework extension is placed in its corresponding subdirectory, alongside the metadata file.

### Build Artifact Details

| Artifact | Purpose | Size (approx) | Dependencies |
|----------|---------|---------------|--------------|
| `mpi_lib.so` (TF) | TensorFlow operations | 10-20 MB | TensorFlow, MPI/Gloo, NCCL (optional) |
| `mpi_lib_v2.so` (PyTorch) | PyTorch operations | 10-20 MB | PyTorch, MPI/Gloo, NCCL (optional) |
| `mpi_lib.so` (MXNet) | MXNet operations | 10-20 MB | MXNet, MPI/Gloo, NCCL (optional) |
| `metadata.json` | Framework versions | < 1 KB | None |
| `horovod_cuda_kernels.so` | CUDA kernels | 1-5 MB | CUDA Toolkit |

Sources: [setup.py:111-115](), [cmake/Utilities.cmake:22-29]()

---

## Development Mode Handling

When installing in development mode (`pip install -e .` or `python setup.py develop`), the build system must handle special cases to keep sources and build artifacts synchronized.

### Development Mode Flow

```mermaid
graph TB
    DEV_CMD{{"Command is<br/>develop?"}}
    BUILD["Normal CMake Build"]
    COPY_META["Copy metadata.json<br/>from build dir to source"]
    FILTER["Filter extensions<br/>Remove unfound frameworks"]
    INSTALL["Continue with install"]
    
    DEV_CMD -->|No| BUILD
    DEV_CMD -->|Yes| BUILD
    BUILD --> COPY_META
    COPY_META --> FILTER
    FILTER --> INSTALL
    
    style DEV_CMD fill:#f0f0f0
```

**Development Mode**: In develop mode, metadata.json is copied from the build directory to the source directory, and any extensions that weren't successfully built are removed from the extension list to prevent installation errors.

Sources: [setup.py:149-154]()

---

## Build Debugging and Troubleshooting

### Verbose Build Output

Enable verbose output to see detailed CMake and compilation commands:

```bash
VERBOSE=1 pip install --no-cache-dir horovod
```

The `custom_build_ext` class respects the verbose flag and passes `VERBOSE=1` to make:

Sources: [setup.py:119-120](), [setup.py:136-140]()

### Common Build Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| CMake not found | CMake < 3.13 | Auto-installed or set `HOROVOD_CMAKE` |
| Framework not found | Missing Python package | Install framework first |
| MPI not found | MPI not in PATH | Install MPI or set `HOROVOD_WITHOUT_MPI=1` |
| NCCL version mismatch | NCCL < 2.0 | Upgrade NCCL |
| ABI compatibility error | Mixed C++ ABIs | Build handles automatically |
| CUDA not detected | CUDA not in PATH | Set `HOROVOD_CUDA_HOME` |

### CMake Cache Issues

CMake caches detection results. To force re-detection:

```bash
rm -rf build/
pip install --no-cache-dir --force-reinstall horovod
```

### Skip Compilation

For development or testing, compilation can be skipped:

```bash
HOROVOD_SKIP_COMPILE=1 pip install horovod
```

This installs Horovod without native libraries, useful for Python-only development.

Sources: [setup.py:101-104]()

---

This document provides comprehensive technical details of Horovod's build system. For testing and CI pipeline information, see [Testing Infrastructure](#8.2) and [CI/CD Pipeline](#8.1).