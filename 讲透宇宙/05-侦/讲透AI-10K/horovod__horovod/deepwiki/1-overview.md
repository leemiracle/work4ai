<!-- source: DeepWiki mcp.deepwiki.com · repo horovod/horovod · page 1 Overview · fetched 2026-11-19 -->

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

