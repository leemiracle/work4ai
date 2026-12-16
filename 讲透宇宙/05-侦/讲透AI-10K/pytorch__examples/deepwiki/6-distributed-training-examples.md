<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/examples · page 6 Distributed Training Examples · fetched 2026-11-19 -->

# Distributed Training Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distributed/ddp-tutorial-series/README.md](distributed/ddp-tutorial-series/README.md)
- [distributed/ddp-tutorial-series/datautils.py](distributed/ddp-tutorial-series/datautils.py)
- [distributed/ddp-tutorial-series/multigpu.py](distributed/ddp-tutorial-series/multigpu.py)
- [distributed/ddp-tutorial-series/multigpu_torchrun.py](distributed/ddp-tutorial-series/multigpu_torchrun.py)
- [distributed/ddp-tutorial-series/multinode.py](distributed/ddp-tutorial-series/multinode.py)
- [distributed/ddp-tutorial-series/requirements.txt](distributed/ddp-tutorial-series/requirements.txt)
- [distributed/ddp-tutorial-series/single_gpu.py](distributed/ddp-tutorial-series/single_gpu.py)
- [distributed/ddp/README.md](distributed/ddp/README.md)
- [distributed/ddp/example.py](distributed/ddp/example.py)
- [distributed/ddp/main.py](distributed/ddp/main.py)
- [distributed/ddp/requirements.txt](distributed/ddp/requirements.txt)
- [distributed/minGPT-ddp/mingpt/trainer.py](distributed/minGPT-ddp/mingpt/trainer.py)
- [distributed/rpc/parameter_server/README.md](distributed/rpc/parameter_server/README.md)
- [distributed/rpc/parameter_server/rpc_parameter_server.py](distributed/rpc/parameter_server/rpc_parameter_server.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of distributed training examples in the PyTorch repository. It covers different distributed training approaches implemented in the codebase, including DistributedDataParallel (DDP) and Parameter Server with Remote Procedure Call (RPC). The examples demonstrate both single-node multi-GPU and multi-node distributed training configurations using various PyTorch distributed communication primitives.

For information about applying distributed training to specific domains, see [Computer Vision Examples](#2) or [Natural Language Processing Examples](#3).

## Distributed Training Approaches in PyTorch

The repository showcases two primary distributed training paradigms:

```mermaid
graph TD
    DT["Distributed Training"] --> DP["Data Parallelism"]
    DT --> MP["Model Parallelism"]
    
    DP --> DDP["DistributedDataParallel"]
    DP --> PS["Parameter Server"]
    
    DDP --> SN["Single-Node Multi-GPU"]
    DDP --> MN["Multi-Node Training"]
    
    PS --> RPC_PS["RPC Parameter Server"]
    
    SN --> MP_Spawn["torch.multiprocessing.spawn"]
    SN --> TR_SN["torchrun (Single Node)"]
    
    MN --> TR_MN["torchrun (Multi-Node)"]
```

Sources:
- distributed/ddp/README.md
- distributed/rpc/parameter_server/README.md
- distributed/ddp-tutorial-series/README.md

## DistributedDataParallel (DDP) Framework

DistributedDataParallel is PyTorch's recommended approach for multi-GPU and multi-node training. It implements data parallelism at the module level, where each process trains with a subset of data and gradients are synchronized across processes.

### DDP Architecture

```mermaid
graph TD
    subgraph "Process 0 (Rank 0)"
        P0D["DistributedSampler"] --> P0B["Data Batch 0"]
        P0B --> P0M["Model Copy 0"]
        P0M --> P0L["Local Gradients"]
    end
    
    subgraph "Process 1 (Rank 1)"
        P1D["DistributedSampler"] --> P1B["Data Batch 1"]
        P1B --> P1M["Model Copy 1"]
        P1M --> P1L["Local Gradients"]
    end
    
    subgraph "Process 2 (Rank 2)"
        P2D["DistributedSampler"] --> P2B["Data Batch 2"]
        P2B --> P2M["Model Copy 2"]
        P2M --> P2L["Local Gradients"]
    end
    
    P0L <--> P1L
    P0L <--> P2L
    P1L <--> P2L
    
    P0L --> P0U["Update Model 0"]
    P1L --> P1U["Update Model 1"]
    P2L --> P2U["Update Model 2"]
```

Sources:
- distributed/ddp/example.py
- distributed/ddp-tutorial-series/multigpu.py

### DDP Implementation Components

DDP examples in the repository follow this general pattern:

1. **Process Group Initialization**: Establish communication between processes
2. **Data Distribution**: Partition dataset across processes using `DistributedSampler`
3. **Model Wrapping**: Wrap models with `DistributedDataParallel`
4. **Gradient Synchronization**: Automatically handled by DDP during backward pass
5. **Checkpointing**: Save and load model state for fault tolerance

The key components are implemented as follows:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Process Initialization | `init_process_group()` | Set up communication backend (NCCL, Gloo) |
| Data Partitioning | `DistributedSampler` | Partition dataset among processes |
| Model Wrapping | `DistributedDataParallel` | Distribute model and sync gradients |
| Device Assignment | `torch.cuda.set_device()` | Assign process to specific GPU |
| Checkpointing | Custom snapshot functions | Save/load training state |

Sources:
- distributed/ddp/example.py
- distributed/ddp-tutorial-series/multigpu.py
- distributed/ddp-tutorial-series/multinode.py

## DDP Training Progression Examples

The repository provides a series of examples demonstrating the progression from single-GPU to multi-node distributed training:

### Single GPU Training (Baseline)

The [single_gpu.py](distributed/ddp-tutorial-series/single_gpu.py) example establishes a baseline with a simple training loop on a single GPU:

```mermaid
graph LR
    DS["Dataset"] --> DL["DataLoader"]
    DL --> M["Model on GPU 0"]
    M --> L["Loss"]
    L --> B["Backward"]
    B --> O["Optimizer.step()"]
    O --> M
```

Key implementation in the `Trainer` class handles:
- Model placement on a single GPU
- Standard forward-backward pass
- Parameter updates
- Checkpoint saving

Sources:
- distributed/ddp-tutorial-series/single_gpu.py

### Multi-GPU Single Node Training

The [multigpu.py](distributed/ddp-tutorial-series/multigpu.py) example extends to multiple GPUs on a single node using `torch.multiprocessing.spawn`:

Key components:
- `ddp_setup()`: Initializes process group with NCCL backend
- `prepare_dataloader()`: Creates data loader with `DistributedSampler`
- `Trainer` class: Wraps model with DDP and handles device placement

```python
def main(rank: int, world_size: int, save_every: int, total_epochs: int, batch_size: int):
    ddp_setup(rank, world_size)
    dataset, model, optimizer = load_train_objs()
    train_data = prepare_dataloader(dataset, batch_size)
    trainer = Trainer(model, train_data, optimizer, rank, save_every)
    trainer.train(total_epochs)
    destroy_process_group()
```

`torch.multiprocessing.spawn` is used to launch multiple processes:

```python
world_size = torch.cuda.device_count()
mp.spawn(main, args=(world_size, args.save_every, args.total_epochs, args.batch_size), nprocs=world_size)
```

Sources:
- distributed/ddp-tutorial-series/multigpu.py

### Multi-GPU Training with Torchrun

The [multigpu_torchrun.py](distributed/ddp-tutorial-series/multigpu_torchrun.py) example uses `torchrun` (formerly `launch.py`), PyTorch's launcher utility:

With torchrun, process initialization is simplified:
```python
def ddp_setup():
    torch.cuda.set_device(int(os.environ["LOCAL_RANK"]))
    init_process_group(backend="nccl")
```

Environment variables like `LOCAL_RANK` and `RANK` are automatically set by torchrun, eliminating the need for explicit process spawning.

Sources:
- distributed/ddp-tutorial-series/multigpu_torchrun.py
- distributed/ddp/README.md

### Multi-Node Distributed Training

The [multinode.py](distributed/ddp-tutorial-series/multinode.py) example extends the torchrun approach to multiple nodes:

```mermaid
graph TD
    subgraph "Node 0"
        N0P0["Process 0 (Global Rank 0)"] --> N0GPU0["GPU 0"]
        N0P1["Process 1 (Global Rank 1)"] --> N0GPU1["GPU 1"]
    end
    
    subgraph "Node 1"
        N1P0["Process 2 (Global Rank 2)"] --> N1GPU0["GPU 0"]
        N1P1["Process 3 (Global Rank 3)"] --> N1GPU1["GPU 1"]
    end
    
    N0P0 <--> N0P1
    N0P0 <--> N1P0
    N0P0 <--> N1P1
    N0P1 <--> N1P0
    N0P1 <--> N1P1
    N1P0 <--> N1P1
```

Additional considerations in multi-node training:
- Proper snapshot management for fault tolerance
- Using both local and global rank information
- Network communication considerations

The example implements robust checkpointing:

```python
def _save_snapshot(self, epoch):
    snapshot = {
        "MODEL_STATE": self.model.module.state_dict(),
        "EPOCHS_RUN": epoch,
    }
    torch.save(snapshot, self.snapshot_path)
    print(f"Epoch {epoch} | Training snapshot saved at {self.snapshot_path}")
```

Sources:
- distributed/ddp-tutorial-series/multinode.py

## Basic DDP Example Walkthrough

The [example.py](distributed/ddp/example.py) provides a concise demonstration of DDP's core functionality:

1. **Process Group Initialization:**
```python
def spmd_main(local_world_size, local_rank):
    # Initialize process group
    dist.init_process_group(backend="nccl")
    # ...
```

2. **Device Setup and Model Creation:**
```python
def demo_basic(local_world_size, local_rank):
    # Setup devices for this process
    n = torch.cuda.device_count() // local_world_size
    device_ids = list(range(local_rank * n, (local_rank + 1) * n))
    model = ToyModel().cuda(device_ids[0])
    ddp_model = DDP(model, device_ids)
    # ...
```

3. **Training Step Execution:**
```python
    # Forward pass, loss computation, backward pass
    optimizer.zero_grad()
    outputs = ddp_model(torch.randn(20, 10))
    labels = torch.randn(20, 5).to(device_ids[0])
    loss_fn(outputs, labels).backward()
    optimizer.step()
```

Sources:
- distributed/ddp/example.py

## Parameter Server with RPC

PyTorch also supports parameter server architecture using Remote Procedure Calls (RPC) as demonstrated in [rpc_parameter_server.py](distributed/rpc/parameter_server/rpc_parameter_server.py):

```mermaid
graph TD
    PS["ParameterServer (Rank 0)"] --> M["Model Parameters"]
    
    T1["Trainer 1 (Rank 1)"] --> D1["Data Batch 1"]
    T2["Trainer 2 (Rank 2)"] --> D2["Data Batch 2"]
    
    T1 -- "RPC: forward()" --> PS
    T2 -- "RPC: forward()" --> PS
    
    PS -- "Return output" --> T1
    PS -- "Return output" --> T2
    
    T1 -- "RPC: dist_autograd" --> PS
    T2 -- "RPC: dist_autograd" --> PS
    
    T1 -- "RPC: optimizer.step()" --> PS
    T2 -- "RPC: optimizer.step()" --> PS
```

Key components:
- **ParameterServer class**: Hosts the model and handles RPC requests
- **TrainerNet class**: Client-side wrapper that communicates with server
- **DistributedOptimizer**: Optimizes parameters across RPC boundaries
- **Remote methods**: Enables method calls on remote objects

Implementation features:
- Centralized model parameters on the parameter server
- Distributed autograd for gradient computation
- Remote parameter references for optimization

Sources:
- distributed/rpc/parameter_server/rpc_parameter_server.py
- distributed/rpc/parameter_server/README.md

## Advanced Features in Distributed Training

### Checkpointing and Recovery

The examples demonstrate robust checkpoint handling:
- Only rank 0 saves checkpoints to avoid file conflicts
- State dictionaries obtained via `model.module.state_dict()` when using DDP
- Proper mapping of model weights to devices when loading

```python
# From multinode.py
def _load_snapshot(self, snapshot_path):
    loc = f"cuda:{self.local_rank}"
    snapshot = torch.load(snapshot_path, map_location=loc)
    self.model.load_state_dict(snapshot["MODEL_STATE"])
    self.epochs_run = snapshot["EPOCHS_RUN"]
```

### Mixed Precision Training

The minGPT-ddp example demonstrates integrating AMP (Automatic Mixed Precision):

```python
# From trainer.py in minGPT-ddp
with torch.set_grad_enabled(train), torch.amp.autocast(device_type="cuda", dtype=torch.float16, enabled=(self.config.use_amp)):
    _, loss = self.model(source, targets)

if self.config.use_amp: 
    self.scaler.scale(loss).backward()
    torch.nn.utils.clip_grad_norm_(self.model.parameters(), self.config.grad_norm_clip)
    self.scaler.step(self.optimizer)
    self.scaler.update()
```

Sources:
- distributed/minGPT-ddp/mingpt/trainer.py

## Running the Examples

### DDP Examples

1. Basic example with `torch.multiprocessing.spawn`:
```
python distributed/ddp-tutorial-series/multigpu.py <total_epochs> <save_every> --batch_size <batch_size>
```

2. Using torchrun for single-node:
```
torchrun --nproc_per_node=<num_gpus> distributed/ddp-tutorial-series/multigpu_torchrun.py <total_epochs> <save_every> --batch_size <batch_size>
```

3. Using torchrun for multi-node:
```
torchrun --nnodes=<num_nodes> --node_rank=<node_rank> --master_addr=<master_ip> --master_port=<port> --nproc_per_node=<gpus_per_node> distributed/ddp-tutorial-series/multinode.py <total_epochs> <save_every> --batch_size <batch_size>
```

### Parameter Server Example

```
# For parameter server (rank 0):
python distributed/rpc/parameter_server/rpc_parameter_server.py --world_size=<total_processes> --rank=0 --num_gpus=<num_gpus>

# For trainers (rank > 0):
python distributed/rpc/parameter_server/rpc_parameter_server.py --world_size=<total_processes> --rank=<rank> --num_gpus=<num_gpus>
```

Sources:
- distributed/ddp/README.md
- distributed/rpc/parameter_server/README.md
- distributed/ddp-tutorial-series/README.md

## Summary

The distributed training examples in the PyTorch repository provide comprehensive demonstrations of different approaches to scaling model training across multiple GPUs and nodes. The examples progress from single GPU training to sophisticated multi-node configurations, offering templates that can be adapted for various use cases.

Key takeaways:
- DDP is the recommended approach for data parallel training in PyTorch
- `torchrun` simplifies launching distributed training jobs
- Parameter server with RPC offers an alternative architecture for distributed training
- Proper checkpointing is essential for fault tolerance in distributed settings
- Advanced features like mixed precision can be integrated with distributed training

Sources:
- All files referenced in this document

---

