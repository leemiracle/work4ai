<!-- source: DeepWiki mcp.deepwiki.com · repo horovod/horovod · page 4 Training with Horovod · fetched 2026-11-19 -->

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

