<!-- source: DeepWiki mcp.deepwiki.com · repo MegEngine/MegEngine · page 6 Distributed Training · fetched 2026-11-17 -->

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dnn/src/atlas/param_pack/opr_impl.h](dnn/src/atlas/param_pack/opr_impl.h)
- [dnn/test/atlas/param_pack.cpp](dnn/test/atlas/param_pack.cpp)
- [imperative/python/megengine/autodiff/grad_manager.py](imperative/python/megengine/autodiff/grad_manager.py)
- [imperative/python/megengine/core/autodiff/grad.py](imperative/python/megengine/core/autodiff/grad.py)
- [imperative/python/megengine/distributed/__init__.py](imperative/python/megengine/distributed/__init__.py)
- [imperative/python/megengine/distributed/functional.py](imperative/python/megengine/distributed/functional.py)
- [imperative/python/megengine/distributed/group.py](imperative/python/megengine/distributed/group.py)
- [imperative/python/megengine/distributed/helper.py](imperative/python/megengine/distributed/helper.py)
- [imperative/python/megengine/distributed/launcher.py](imperative/python/megengine/distributed/launcher.py)
- [imperative/python/megengine/distributed/server.py](imperative/python/megengine/distributed/server.py)
- [imperative/python/megengine/jit/partial_tracing.py](imperative/python/megengine/jit/partial_tracing.py)
- [imperative/python/megengine/utils/future.py](imperative/python/megengine/utils/future.py)
- [imperative/python/src/grad.cpp](imperative/python/src/grad.cpp)
- [imperative/python/src/grad.h](imperative/python/src/grad.h)
- [imperative/python/src/grad_override.cpp](imperative/python/src/grad_override.cpp)
- [imperative/python/test/integration/test_param_pack.py](imperative/python/test/integration/test_param_pack.py)
- [imperative/python/test/integration/test_xla_dist_training.py](imperative/python/test/integration/test_xla_dist_training.py)
- [imperative/python/test/unit/core/test_autodiff.py](imperative/python/test/unit/core/test_autodiff.py)
- [imperative/python/test/unit/distributed/test_distributed.py](imperative/python/test/unit/distributed/test_distributed.py)
- [imperative/python/test/unit/functional/test_functional_distributed.py](imperative/python/test/unit/functional/test_functional_distributed.py)
- [imperative/python/test/unit/module/test_batchnorm.py](imperative/python/test/unit/module/test_batchnorm.py)
- [imperative/python/test/unit/xla/test_xla_training.py](imperative/python/test/unit/xla/test_xla_training.py)
- [imperative/src/impl/transformations/scalar.cpp](imperative/src/impl/transformations/scalar.cpp)
- [imperative/src/include/megbrain/imperative/transformations/scalar.h](imperative/src/include/megbrain/imperative/transformations/scalar.h)
- [src/opr-mm/impl/megray_helper.cpp](src/opr-mm/impl/megray_helper.cpp)

</details>



This document provides technical details about MegEngine's distributed training implementation, which allows users to train models across multiple devices and multiple machines. The distributed training system handles inter-process communication, gradient synchronization, and model parameter distribution for data-parallel training.

For cross-device computation without training (inference-only), see [Device Abstraction](#4).

## Architecture Overview

MegEngine's distributed training system comprises several key components:

1. **Process Group Management**: Coordinates processes across devices/machines
2. **Collective Communication**: Provides primitives for cross-device data exchange
3. **Gradient Management**: Synchronizes gradients across devices during backpropagation
4. **Launcher**: Simplifies the creation and management of distributed processes

```mermaid
graph TB
    UserCode["User Training Code"] --> DistributedAPI["Distributed API"]
    DistributedAPI --> ProcessGroup["Process Group Management"]
    DistributedAPI --> GradientManagement["Gradient Management"]
    DistributedAPI --> CollectiveComm["Collective Communication"]
    
    ProcessGroup --> ServerClient["Server-Client Architecture"]
    GradientManagement --> AllReduceCallback["AllReduceCallback"]
    
    AllReduceCallback --> ParamPack["Parameter Packing"]
    
    CollectiveComm --> AllReduceOps["all_reduce_* operations"]
    CollectiveComm --> BcastOps["broadcast/gather operations"]
    CollectiveComm --> RemoteComm["remote_send/recv operations"]
```

Sources: 
- [imperative/python/megengine/distributed/__init__.py]()
- [imperative/python/megengine/distributed/helper.py]()
- [imperative/python/megengine/distributed/functional.py]()

## Process Group and Initialization

### Group Concept

At the core of MegEngine's distributed system is the `Group` concept, which represents a collection of processes that participate in collective operations. Each process in a group is identified by a rank.

```mermaid
classDiagram
    class Group {
        +proc_ranks: List[int]
        +size: int
        +rank: int
        +key: string
        +comp_node: string
        +is_single_machine: bool
        +reset(proc_ranks)
        +check(proc_ranks)
    }
    
    class WORLD {
        <<constant>>
    }
    
    WORLD --|> Group
```

The most important group is the `WORLD` group, which represents all available processes.

Sources:
- [imperative/python/megengine/distributed/group.py:30-94]()

### Process Initialization

Before using distributed functionality, the process group must be initialized:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Init as init_process_group()
    participant Client as Client
    participant Server as Server
    
    User->>Init: init_process_group(master_ip, port, world_size, rank, device, backend)
    Init->>Client: Create client to master
    Client->>Server: Connect to master server
    Init->>Init: Setup WORLD group
    Init->>Init: Set default device
    Init->>Init: Initialize backend communication
```

The initialization requires:
- `master_ip`: IP address of the master node
- `port`: Server port for communication
- `world_size`: Total number of processes
- `rank`: Current process rank
- `device`: GPU device ID for this process
- `backend`: Communication backend ("nccl", "rccl", etc.)

Sources:
- [imperative/python/megengine/distributed/group.py:101-170]()
- [imperative/python/megengine/distributed/server.py:14-47]()

## Communication Primitives

MegEngine provides several collective communication operations essential for distributed training:

| Operation | Description | Main Use in Training |
|-----------|-------------|----------------------|
| `all_reduce_sum` | Sums tensors across processes, result to all | Gradient synchronization |
| `broadcast` | Sends a tensor from root to all processes | Model broadcasting |
| `all_gather` | Gathers tensors from all processes to all | Parameter collection |
| `reduce_scatter_sum` | Reduces and scatters tensor chunks | Optimized gradient distribution |
| `reduce_sum` | Reduces tensors to root process only | Single-node aggregation |
| `remote_send`/`remote_recv` | Point-to-point communication | Custom communication patterns |

Each operation is implemented using the `CollectiveComm` operator with different modes.

```mermaid
graph TB
    subgraph "Tensor Communication Flow"
        Input1["Process 0\nInput Tensor"] 
        Input2["Process 1\nInput Tensor"]
        
        Input1 -->|"all_reduce_sum()"| Sum["Sum Operation"]
        Input2 -->|"all_reduce_sum()"| Sum
        
        Sum --> Result1["Process 0\nReduced Tensor"]
        Sum --> Result2["Process 1\nReduced Tensor"]
        
        Input1 -->|"broadcast()"| Bcast["Broadcast Operation"]
        Input2 -.->|"not used"| Bcast
        
        Bcast --> BResult1["Process 0\nBroadcast Result"]
        Bcast --> BResult2["Process 1\nBroadcast Result"]
    end
```

Sources:
- [imperative/python/megengine/distributed/functional.py:141-518]()
- [src/opr-mm/impl/megray_helper.cpp:8-59]()

## Gradient Management

For effective distributed training, gradients need to be synchronized across all processes. MegEngine provides the `AllreduceCallback` mechanism to handle this.

```mermaid
sequenceDiagram
    participant Model as Neural Network
    participant GradMgr as GradManager
    participant ARCB as AllreduceCallback
    participant Comm as Collective Communication
    
    Note over Model,Comm: Training Initialization
    Model->>GradMgr: attach(model.parameters())
    GradMgr->>ARCB: make_allreduce_cb("mean")
    Model->>GradMgr: attach(model.parameters(), callbacks=[ARCB])
    
    Note over Model,Comm: Forward & Backward Pass
    Model->>GradMgr: backward(loss)
    GradMgr->>ARCB: __call__(param, grad)
    ARCB->>ARCB: Collect gradients
    
    Note over ARCB: Tensor Fusion Logic
    ARCB->>ARCB: Group by dtype
    ARCB->>ARCB: Check if size > threshold
    
    ARCB->>Comm: pack_allreduce_split()
    Comm->>Comm: all_reduce_sum()
    Comm-->>ARCB: synchronized gradients
    
    alt reduce_method == "mean"
        ARCB->>ARCB: grad /= group.size
    end
    
    ARCB-->>Model: Update parameter.grad
```

The `AllreduceCallback` is registered with the `GradManager` during training setup and is called during the backward pass to handle gradient synchronization.

Sources:
- [imperative/python/megengine/distributed/helper.py:208-301]()
- [imperative/python/megengine/autodiff/grad_manager.py:16-397]()

### Tensor Fusion Optimization

A key optimization in MegEngine's distributed training is tensor fusion, where gradients of the same data type are packed together before communication to reduce overhead.

```mermaid
graph TB
    GradCollection["Collect gradients"] --> GroupByType["Group by dtype"]
    GroupByType --> CheckSize["Check size > threshold"]
    
    CheckSize -->|Yes| Pack["Parameter packing"]
    CheckSize -->|No| AddMore["Add more gradients"]
    AddMore --> CheckSize
    
    Pack --> AllReduce["All-reduce packed tensor"]
    AllReduce --> Split["Split result back"]
    Split --> UpdateGrads["Update original gradients"]
```

The process:
1. Gradients are collected by data type
2. When accumulated size exceeds threshold, they're packed together
3. A single all-reduce operation is performed on the packed tensor
4. The result is split back to update the original gradients

This significantly reduces communication overhead, especially for models with many small parameters.

Sources:
- [imperative/python/megengine/distributed/helper.py:127-139]()
- [imperative/python/megengine/distributed/helper.py:40-95]()
- [imperative/python/test/integration/test_param_pack.py:16-63]()

## Distributed Launcher

MegEngine provides a `launcher` decorator to simplify distributed job setup:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Launcher as dist.launcher
    participant P0 as Process 0 (Master)
    participant P1 as Process 1
    participant Server as Distributed Server
    
    User->>Launcher: @dist.launcher(n_gpus=N)
    Launcher->>P0: Create process for rank 0
    Launcher->>P1: Create process for rank 1
    
    P0->>Server: Create server
    P0->>P0: init_process_group(rank=0)
    P1->>P1: init_process_group(rank=1)
    P1->>Server: Connect to server
    
    P0->>P0: Execute user function
    P1->>P1: Execute user function
    
    P0-->>Launcher: Return result
    P1-->>Launcher: Return result
    Launcher-->>User: Return results list
```

The launcher:
1. Creates N processes (one per GPU)
2. Sets up a server on the master process (rank 0)
3. Initializes each process with the appropriate rank
4. Runs the user's function on each process
5. Collects and returns results from all processes

Sources:
- [imperative/python/megengine/distributed/launcher.py:20-178]()

## Example Usage

Here's a typical pattern for using distributed training in MegEngine:

```python
import megengine.distributed as dist
from megengine.autodiff import GradManager

@dist.launcher(n_gpus=8)
def train():
    # Initialize model
    model = MyModel()
    
    # Broadcast model parameters to ensure consistency
    dist.bcast_list_(model.parameters())
    
    # Set up optimizer
    optimizer = SGD(model.parameters(), lr=0.01)
    
    # Create grad manager with allreduce callback
    gm = GradManager()
    gm.attach(
        model.parameters(),
        callbacks=[dist.make_allreduce_cb("mean")]
    )
    
    # Training loop
    for epoch in range(epochs):
        for batch in dataloader:
            data, target = batch
            with gm:
                logits = model(data)
                loss = F.loss.cross_entropy(logits, target)
                gm.backward(loss)
            optimizer.step()
            optimizer.clear_grad()
```

### Synchronous Batch Normalization

For consistent learning across devices, MegEngine provides `SyncBatchNorm`, which synchronizes batch statistics across processes:

```mermaid
graph TB
    BN["BatchNorm (per device)"] -->|"Local statistics"| SBN["SyncBatchNorm"]
    SBN -->|"all_reduce_sum()"| GlobalStats["Global statistics"]
    GlobalStats --> NormalizedOutput["Normalized output (consistent)"]
```

Sources:
- [imperative/python/test/unit/module/test_batchnorm.py:22-76]()

## Performance Considerations

1. **Parameter Packing Threshold**: Control the `_param_pack_thd` value in `AllreduceCallback` based on your network characteristics:
   ```python
   allreduce_cb = dist.make_allreduce_cb("mean")
   allreduce_cb._param_pack_thd = 1024 * 1024  # 1MB threshold
   ```

2. **Reduction Method**: Choose between "sum" and "mean" based on your needs:
   - "mean": Numerically stable but may affect learning rate scaling
   - "sum": Preserves gradient magnitude but requires learning rate scaling

3. **Backend Selection**: Performance varies across hardware:
   - NVIDIA GPUs: Use "nccl" backend
   - AMD GPUs: Use "rccl" backend

4. **Group Barrier**: Use `group_barrier()` to synchronize processes when needed:
   ```python
   # Ensure all processes complete a critical operation
   dist.group_barrier()
   ```

Sources:
- [imperative/python/megengine/distributed/helper.py:234-236]()
- [imperative/python/test/integration/test_param_pack.py:31-35]()
- [imperative/python/megengine/distributed/group.py:245-251]()

---

