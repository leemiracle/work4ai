<!-- source: DeepWiki mcp.deepwiki.com · repo Orchestra-Research/AI-Research-SKILLs · extra page Distributed Training · fetched 2026-11-19 -->

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [03-fine-tuning/unsloth/SKILL.md](03-fine-tuning/unsloth/SKILL.md)
- [05-data-processing/nemo-curator/SKILL.md](05-data-processing/nemo-curator/SKILL.md)
- [05-data-processing/ray-data/SKILL.md](05-data-processing/ray-data/SKILL.md)
- [06-post-training/grpo-rl-training/SKILL.md](06-post-training/grpo-rl-training/SKILL.md)
- [06-post-training/trl-fine-tuning/references/dpo-variants.md](06-post-training/trl-fine-tuning/references/dpo-variants.md)
- [06-post-training/trl-fine-tuning/references/online-rl.md](06-post-training/trl-fine-tuning/references/online-rl.md)
- [06-post-training/trl-fine-tuning/references/reward-modeling.md](06-post-training/trl-fine-tuning/references/reward-modeling.md)
- [06-post-training/trl-fine-tuning/references/sft-training.md](06-post-training/trl-fine-tuning/references/sft-training.md)
- [08-distributed-training/accelerate/references/custom-plugins.md](08-distributed-training/accelerate/references/custom-plugins.md)
- [08-distributed-training/accelerate/references/megatron-integration.md](08-distributed-training/accelerate/references/megatron-integration.md)
- [08-distributed-training/accelerate/references/performance.md](08-distributed-training/accelerate/references/performance.md)
- [08-distributed-training/deepspeed/SKILL.md](08-distributed-training/deepspeed/SKILL.md)
- [08-distributed-training/megatron-core/SKILL.md](08-distributed-training/megatron-core/SKILL.md)
- [08-distributed-training/megatron-core/references/benchmarks.md](08-distributed-training/megatron-core/references/benchmarks.md)
- [08-distributed-training/megatron-core/references/parallelism-guide.md](08-distributed-training/megatron-core/references/parallelism-guide.md)
- [08-distributed-training/megatron-core/references/production-examples.md](08-distributed-training/megatron-core/references/production-examples.md)
- [08-distributed-training/megatron-core/references/training-recipes.md](08-distributed-training/megatron-core/references/training-recipes.md)
- [08-distributed-training/pytorch-fsdp2/SKILL.md](08-distributed-training/pytorch-fsdp2/SKILL.md)
- [08-distributed-training/pytorch-fsdp2/references/pytorch_dcp_async_recipe.md](08-distributed-training/pytorch-fsdp2/references/pytorch_dcp_async_recipe.md)
- [08-distributed-training/pytorch-fsdp2/references/pytorch_dcp_overview.md](08-distributed-training/pytorch-fsdp2/references/pytorch_dcp_overview.md)
- [08-distributed-training/pytorch-fsdp2/references/pytorch_dcp_recipe.md](08-distributed-training/pytorch-fsdp2/references/pytorch_dcp_recipe.md)
- [08-distributed-training/pytorch-fsdp2/references/pytorch_ddp_notes.md](08-distributed-training/pytorch-fsdp2/references/pytorch_ddp_notes.md)
- [08-distributed-training/pytorch-fsdp2/references/pytorch_device_mesh_tutorial.md](08-distributed-training/pytorch-fsdp2/references/pytorch_device_mesh_tutorial.md)
- [08-distributed-training/pytorch-fsdp2/references/pytorch_examples_fsdp2.md](08-distributed-training/pytorch-fsdp2/references/pytorch_examples_fsdp2.md)
- [08-distributed-training/pytorch-lightning/SKILL.md](08-distributed-training/pytorch-lightning/SKILL.md)
- [08-distributed-training/ray-train/SKILL.md](08-distributed-training/ray-train/SKILL.md)

</details>



This page covers the **distributed training skills** in the AI Research Skills library, focusing on frameworks that enable training large models across multiple GPUs and nodes. These skills provide expert guidance on DeepSpeed ZeRO, PyTorch FSDP2, Megatron-Core, Ray Train, Lightning, and Accelerate for scaling training workloads from single GPU to thousand-GPU clusters.

**Scope**: This page describes the available distributed training skills, their use cases, and trade-offs. For specific implementation details, see the individual skill files. For post-training with distributed RL (GRPO), see [Post-Training and Alignment](#5.3.1). For data processing across distributed workers, see [Data Processing and Curation](#5.3.7).

---

## Overview: Four Distributed Training Approaches

The repository provides skills for four major distributed training frameworks, each optimized for different scenarios:

| Framework | Primary Use Case | Key Advantage | Skill Location |
|-----------|------------------|---------------|----------------|
| **DeepSpeed** | Maximum performance, ZeRO optimization | Best throughput for large-scale training | [08-distributed-training/deepspeed/]() |
| **PyTorch FSDP2** | DTensor-based sharding, PyTorch-native | Cleaner state dicts, composable with TP | [08-distributed-training/pytorch-fsdp2/]() |
| **Megatron-Core** | Extreme scale LLM training (NVIDIA) | 47% MFU on H100, 3D parallelism | [08-distributed-training/megatron-core/]() |
| **Ray Train** | Multi-node orchestration, hyperparameter tuning | Easiest multi-node setup, fault tolerance | [08-distributed-training/ray-train/]() |
| **PyTorch Lightning** | High-level PyTorch abstraction | Minimal boilerplate, automatic distributed | [08-distributed-training/pytorch-lightning/]() |
| **Accelerate** | Simple single-node multi-GPU | Minimal code changes, HuggingFace integration | *(Not yet in repo)* |

Sources: [08-distributed-training/deepspeed/SKILL.md:1-9](), [08-distributed-training/pytorch-fsdp2/SKILL.md:1-9](), [08-distributed-training/megatron-core/SKILL.md:1-9](), [08-distributed-training/ray-train/SKILL.md:1-9](), [08-distributed-training/pytorch-lightning/SKILL.md:1-9]()

---

## Distributed Training Skill Architecture

The following diagram maps the distributed training skills to their core components and typical deployment patterns:

```mermaid
graph TB
    subgraph "Distributed Training Skills"
        DS["deepspeed<br/>(ZeRO-1/2/3, Pipeline)"]
        FSDP2["pytorch-fsdp2<br/>(fully_shard, DTensor)"]
        MC["megatron-core<br/>(Tensor/Pipeline/Expert Parallelism)"]
        RT["ray-train<br/>(TorchTrainer, ScalingConfig)"]
        PL["pytorch-lightning<br/>(Trainer, LightningModule)"]
    end
    
    subgraph "Core Components"
        DSZERO["DeepSpeed ZeRO<br/>ZeRO-1: optimizer state<br/>ZeRO-2: + gradients<br/>ZeRO-3: + parameters"]
        DSPP["DeepSpeed Pipeline<br/>pipeline parallelism<br/>MoE support"]
        
        FSDP2Shard["torch.distributed.fsdp.fully_shard<br/>Per-parameter DTensor sharding"]
        FSDP2DCP["torch.distributed.checkpoint<br/>DCP save/load, resharding"]
        FSDP2Mesh["torch.distributed.DeviceMesh<br/>Multi-dim parallelism"]

        MCTP["Megatron Tensor Parallelism"]
        MCPP["Megatron Pipeline Parallelism"]
        MCEP["Megatron Expert Parallelism<br/>(MoE)"]
        MCFP8["Megatron FP8 Precision<br/>(H100)"]
        
        RTScale["ray.train.ScalingConfig<br/>num_workers, use_gpu"]
        RTTune["ray.tune<br/>Hyperparameter search"]

        PLTrainer["Lightning Trainer<br/>accelerator, devices, strategy"]
        PLLModule["LightningModule<br/>training_step, configure_optimizers"]
    end
    
    subgraph "Use Cases"
        UC1["Single-node multi-GPU<br/>4-8 GPUs"]
        UC2["Multi-node training<br/>16-256 GPUs"]
        UC3["Massive scale<br/>1000+ GPUs"]
        UC4["HP tuning at scale"]
        UC5["LLM-specific<br/>extreme scale"]
        UC6["PyTorch abstraction<br/>boilerplate reduction"]
    end
    
    DS --> DSZERO
    DS --> DSPP
    FSDP2 --> FSDP2Shard
    FSDP2 --> FSDP2DCP
    FSDP2 --> FSDP2Mesh
    MC --> MCTP
    MC --> MCPP
    MC --> MCEP
    MC --> MCFP8
    RT --> RTScale
    RT --> RTTune
    PL --> PLTrainer
    PL --> PLLModule
    
    DSZERO --> UC2
    DSPP --> UC3
    FSDP2Shard --> UC1
    FSDP2Shard --> UC2
    FSDP2DCP --> UC2
    MCTP --> UC5
    MCPP --> UC5
    MCEP --> UC5
    MCFP8 --> UC5
    RTScale --> UC2
    RTTune --> UC4
    PLTrainer --> UC1
    PLTrainer --> UC2
    PLLModule --> UC6
```

**Key Integration Points**:
- `fully_shard()` wraps PyTorch modules to shard parameters as DTensors
- `ZeRO` stages progressively partition optimizer states, gradients, and parameters
- Megatron-Core provides various parallelism strategies (Tensor, Pipeline, Expert) for LLMs
- `ScalingConfig` defines worker count and resource allocation for Ray Train
- `LightningModule` abstracts the training logic, and `Trainer` handles distributed setup
- `DeviceMesh` enables HSDP (hybrid sharding) and multi-dimensional parallelism

Sources: [08-distributed-training/deepspeed/SKILL.md:1-80](), [08-distributed-training/pytorch-fsdp2/SKILL.md:11-50](), [08-distributed-training/megatron-core/SKILL.md:1-10](), [08-distributed-training/ray-train/SKILL.md:11-73](), [08-distributed-training/pytorch-lightning/SKILL.md:11-67]()

---

## Decision Tree: Choosing the Right Framework

```mermaid
graph TD
    Start["Need distributed training?"]
    Start --> Q1{"Multi-node<br/>(>8 GPUs)?"}
    
    Q1 -->|No| Q2{"Need max<br/>performance?"}
    Q1 -->|Yes| Q3{"Need fault<br/>tolerance or HP tuning?"}
    
    Q2 -->|Yes| UseDS["Use DeepSpeed<br/>ZeRO-2 or ZeRO-3"]
    Q2 -->|No| Q2b{"Want PyTorch<br/>abstraction?"}

    Q2b -->|Yes| UsePL["Use PyTorch Lightning"]
    Q2b -->|No| UseFSDP2["Use FSDP2<br/>fully_shard"]
    
    Q3 -->|Yes| Q4{"Need HP<br/>tuning?"}
    Q3 -->|No| Q5{"Training LLMs<br/>at extreme scale?"}
    
    Q4 -->|Yes| UseRayTune["Use Ray Train<br/>+ Ray Tune"]
    Q4 -->|No| UseRayBasic["Use Ray Train<br/>TorchTrainer"]
    
    Q5 -->|Yes| UseMegatron["Use Megatron-Core<br/>(3D parallelism, FP8)"]
    Q5 -->|No| Q6{"Want PyTorch<br/>native?"}
    
    Q6 -->|Yes| UseFSDP2Multi["Use FSDP2<br/>multi-node"]
    Q6 -->|No| UseDSMulti["Use DeepSpeed<br/>ZeRO-3 + Pipeline"]
    
    UseDS --> Impl1["08-distributed-training/deepspeed"]
    UseFSDP2 --> Impl2["08-distributed-training/pytorch-fsdp2"]
    UseMegatron --> Impl3["08-distributed-training/megatron-core"]
    UseRayTune --> Impl4["08-distributed-training/ray-train"]
    UseRayBasic --> Impl4
    UseFSDP2Multi --> Impl2
    UseDSMulti --> Impl1
    UsePL --> Impl5["08-distributed-training/pytorch-lightning"]
```

**Decision Criteria**:
- **Single-node (<= 8 GPUs)**: FSDP2 for simplicity, DeepSpeed for performance, PyTorch Lightning for abstraction.
- **Multi-node (16-256 GPUs)**: Ray Train for orchestration, FSDP2 for PyTorch-native, DeepSpeed for max throughput.
- **Massive scale (1000+ GPUs, LLMs)**: Megatron-Core for NVIDIA-optimized 3D parallelism and FP8. DeepSpeed ZeRO-3 + pipeline parallelism is also an option.
- **Hyperparameter tuning**: Ray Train + Ray Tune integration.

Sources: [08-distributed-training/ray-train/SKILL.md:289-311](), [08-distributed-training/pytorch-fsdp2/SKILL.md:19-35](), [08-distributed-training/deepspeed/SKILL.md:1-80](), [08-distributed-training/megatron-core/SKILL.md:1-15](), [08-distributed-training/pytorch-lightning/SKILL.md:245-247]()

---

## Skill 1: DeepSpeed (`deepspeed`)

**Location**: [08-distributed-training/deepspeed/SKILL.md]()

### Core Features

DeepSpeed provides ZeRO (Zero Redundancy Optimizer) memory optimization and pipeline parallelism for training models at scale.

**ZeRO Stages**:

| Stage | What's Partitioned | Memory Savings | Use When |
|-------|-------------------|----------------|----------|
| ZeRO-1 | Optimizer states | 4× | Baseline for multi-GPU |
| ZeRO-2 | Optimizer + gradients | 8× | Standard distributed training |
| ZeRO-3 | Optimizer + gradients + parameters | 64× | Models > 13B parameters |

**Key APIs**:
- `deepspeed.initialize()`: Initialize DeepSpeed engine
- ZeRO configuration via JSON config file
- Pipeline parallelism via `PipelineModule`
- Mixed precision training with FP16/BF16/FP8

**Example Configuration Snippet**:
```json
{
  "zero_optimization": {
    "stage": 3,
    "offload_optimizer": {"device": "cpu"},
    "overlap_comm": true
  },
  "fp16": {"enabled": true}
}
```

**Advanced Features**:
- 1-bit Adam: 26× communication reduction ([08-distributed-training/deepspeed/SKILL.md:34-51]())
- MoE (Mixture of Experts) support with PR-MoE
- DeepNVMe for NVMe offloading ([08-distributed-training/deepspeed/SKILL.md:28-32]())

Sources: [08-distributed-training/deepspeed/SKILL.md:1-80]()

---

## Skill 2: PyTorch FSDP2 (`pytorch-fsdp2`)

**Location**: [08-distributed-training/pytorch-fsdp2/SKILL.md]()

### Core Concepts

FSDP2 is PyTorch's native sharding approach using DTensor (Distributed Tensor) with per-parameter sharding semantics.

**Key Differences from FSDP1**:
- **API**: `torch.distributed.fsdp.fully_shard()` instead of wrapper class
- **State dicts**: DTensor-based, cleaner sharded checkpoints
- **Composability**: Works with Tensor Parallel via `DeviceMesh`
- **Bottom-up application**: Shard submodules first, then root

**Critical Usage Pattern**:
```python
# 1. Initialize distributed
dist.init_process_group(backend="nccl")
torch.cuda.set_device(int(os.environ["LOCAL_RANK"]))

# 2. Build model on meta (optional for large models)
with torch.device("meta"):
    model = MyTransformer()

# 3. Apply fully_shard bottom-up
for block in model.transformer_blocks:
    fully_shard(block, mesh=mesh)
fully_shard(model, mesh=mesh)

# 4. Create optimizer AFTER sharding
optimizer = torch.optim.Adam(model.parameters())
```

**DeviceMesh Integration**:
- 1D mesh: Standard data parallelism ([08-distributed-training/pytorch-fsdp2/references/pytorch_device_mesh_tutorial.md:10-21]())
- 2D mesh: HSDP (hybrid sharding + replication)
- Multi-dimensional: Compose with Tensor Parallel

**Checkpointing with DCP**:

FSDP2 uses Distributed Checkpoint (DCP) for parallel save/load with resharding support:

- `torch.distributed.checkpoint.save()`: Multi-rank parallel save
- `torch.distributed.checkpoint.load()`: Load with different topology
- Produces multiple files (≥1 per rank)
- Supports load-time resharding ([08-distributed-training/pytorch-fsdp2/references/pytorch_dcp_overview.md:7-11]())

**Async Checkpointing**:
- `torch.distributed.checkpoint.async_save()` moves I/O off critical path
- Extra CPU memory overhead for async buffers ([08-distributed-training/pytorch-fsdp2/references/pytorch_dcp_async_recipe.md:8-9]())

Sources: [08-distributed-training/pytorch-fsdp2/SKILL.md:11-231](), [08-distributed-training/pytorch-fsdp2/references/pytorch_fully_shard_api.md](), [08-distributed-training/pytorch-fsdp2/references/pytorch_dcp_overview.md:1-18]()

---

## Skill 3: Megatron-Core (`training-llms-megatron`)

**Location**: [08-distributed-training/megatron-core/SKILL.md]()

### Core Features

Megatron-Core is NVIDIA's framework for training extremely large language models, optimized for maximum GPU efficiency (up to 47% MFU on H100). It focuses on various parallelism strategies.

**Parallelism Strategies**:

| Strategy | Description | Use Case |
|---|---|---|
| **Tensor Parallelism (TP)** | Shards individual layers (e.g., attention, FFN) across GPUs. | Reduces memory for large layers. |
| **Pipeline Parallelism (PP)** | Shards model layers across GPUs, creating a pipeline. | Reduces memory for deep models. |
| **Expert Parallelism (EP)** | Distributes different experts of an MoE model across GPUs. | Essential for MoE models like Mixtral. |
| **Data Parallelism (DP)** | Replicates model, shards data. | Standard scaling. |
| **Context Parallelism (CP)** | Shards long input sequences across GPUs. | For very long context windows (>8K tokens). |

**Example LLaMA 70B Configuration**:
```bash
GPUS_PER_NODE=8
NNODES=8  # 64 GPUs total
TP=4      # Tensor parallel
PP=4      # Pipeline parallel
CP=1      # Context parallel

torchrun \
  --nproc_per_node=$GPUS_PER_NODE \
  --nnodes=$NNODES \
  pretrain_gpt.py \
  --tensor-model-parallel-size $TP \
  --pipeline-model-parallel-size $PP \
  --context-parallel-size $CP \
  --sequence-parallel \
  --num-layers 80 \
  --hidden-size 8192 \
  --bf16 \
  --use-mcore-models \
  --transformer-impl transformer_engine \
  # ... other args
```
Sources: [08-distributed-training/megatron-core/SKILL.md:66-111]()

**FP8 Precision**:
- Achieves 1.5-2x speedup on H100 GPUs compared to BF16.
- Enabled with `--fp8-hybrid` flag.
- Transformer Engine handles FP8 automatically.
Sources: [08-distributed-training/megatron-core/SKILL.md:213-220]()

**MoE Training**:
- Configured with `--expert-model-parallel-size`, `--num-experts`, `--moe-router-topk`.
- Expert parallelism significantly reduces memory per GPU for MoE models.
Sources: [08-distributed-training/megatron-core/SKILL.md:146-181]()

Sources: [08-distributed-training/megatron-core/SKILL.md:1-250]()

---

## Skill 4: Ray Train (`ray-train`)

**Location**: [08-distributed-training/ray-train/SKILL.md]()

### Core Features

Ray Train provides distributed training orchestration with built-in fault tolerance and hyperparameter tuning integration.

**Key Components**:

```mermaid
graph LR
    subgraph "Ray Train API"
        TT["TorchTrainer"]
        SC["ScalingConfig"]
        TF["train_func()"]
    end
    
    subgraph "Training Loop"
        TF --> PrepModel["train.torch.prepare_model()"]
        TF --> PrepData["train.torch.prepare_data_loader()"]
        TF --> Report["train.report()"]
    end
    
    subgraph "Scaling Configuration"
        SC --> NumWorkers["num_workers: int"]
        SC --> UseGPU["use_gpu: bool"]
        SC --> Resources["resources_per_worker"]
    end
    
    TT --> SC
    TT --> TF
    
    PrepModel --> DistModel["Distributed model<br/>auto device placement"]
    PrepData --> DistDL["Distributed DataLoader"]
    Report --> Metrics["Metric aggregation"]
```

**Minimal Example**:
```python
from ray.train.torch import TorchTrainer
from ray.train import ScalingConfig

def train_func(config):
    model = MyModel()
    model = train.torch.prepare_model(model)  # Auto-distributed
    optimizer = torch.optim.Adam(model.parameters())
    
    for epoch in range(10):
        loss = train_epoch(model, optimizer)
        train.report({"loss": loss})

trainer = TorchTrainer(
    train_func,
    scaling_config=ScalingConfig(
        num_workers=8,
        use_gpu=True
    )
)
result = trainer.fit()
```
Sources: [08-distributed-training/ray-train/SKILL.md:25-61]()

**Ray Tune Integration**:

Ray Train seamlessly integrates with Ray Tune for distributed hyperparameter search:

```python
from ray import tune
from ray.tune.schedulers import ASHAScheduler

param_space = {
    "lr": tune.loguniform(1e-5, 1e-2),
    "batch_size": tune.choice([16, 32, 64])
}

tuner = tune.Tuner(
    TorchTrainer(train_func, scaling_config=...),
    param_space=param_space,
    tune_config=tune.TuneConfig(
        num_samples=20,
        scheduler=ASHAScheduler(metric="loss", mode="min")
    )
)
results = tuner.fit()
```
Sources: [08-distributed-training/ray-train/SKILL.md:185-205]()

**Multi-Node Setup**:
```bash
# Head node
ray start --head --port=6379

# Worker nodes  
ray start --address=<head-ip>:6379
```
Sources: [08-distributed-training/ray-train/SKILL.md:282-286]()

Sources: [08-distributed-training/ray-train/SKILL.md:11-405]()

---

## Skill 5: PyTorch Lightning (`pytorch-lightning`)

**Location**: [08-distributed-training/pytorch-lightning/SKILL.md]()

### Core Features

PyTorch Lightning provides a high-level abstraction over PyTorch, reducing boilerplate and automating best practices, including distributed training.

**Key Components**:

```mermaid
graph LR
    subgraph "PyTorch Lightning"
        LM["LightningModule<br/>(MyModel, training_step, configure_optimizers)"]
        Trainer["Trainer<br/>(max_epochs, accelerator, devices, strategy)"]
        DataLoader["DataLoader"]
    end

    LM --> Trainer
    DataLoader --> Trainer

    subgraph "Trainer Responsibilities"
        TR1["GPU/TPU/CPU switching"]
        TR2["Distributed training (DDP, FSDP, DeepSpeed)"]
        TR3["Mixed precision (FP16, BF16)"]
        TR4["Gradient accumulation"]
        TR5["Checkpointing"]
        TR6["Logging (TensorBoard)"]
        TR7["Progress bars"]
    end

    Trainer --> TR1
    Trainer --> TR2
    Trainer --> TR3
    Trainer --> TR4
    Trainer --> TR5
    Trainer --> TR6
    Trainer --> TR7
```

**Minimal Example**:
```python
import lightning as L
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset

class LitModel(L.LightningModule):
    def __init__(self, hidden_size=128):
        super().__init__()
        self.model = nn.Sequential(
            nn.Linear(28 * 28, hidden_size),
            nn.ReLU(),
            nn.Linear(hidden_size, 10)
        )

    def training_step(self, batch, batch_idx):
        x, y = batch
        y_hat = self.model(x)
        loss = nn.functional.cross_entropy(y_hat, y)
        self.log('train_loss', loss)
        return loss

    def configure_optimizers(self):
        return torch.optim.Adam(self.parameters(), lr=1e-3)

# Create data and dataloader
train_loader = DataLoader(train_dataset, batch_size=32)

# Train with Trainer
trainer = L.Trainer(max_epochs=10, accelerator='gpu', devices=2)
model = LitModel()
trainer.fit(model, train_loader)
```
Sources: [08-distributed-training/pytorch-lightning/SKILL.md:25-57]()

**Distributed Training (DDP, FSDP, DeepSpeed)**:
Lightning automates distributed training with minimal code changes. The `Trainer` handles the setup.
```python
trainer = L.Trainer(
    accelerator='gpu',
    devices=8,
    strategy='ddp'  # Or 'fsdp', 'deepspeed'
)
trainer.fit(model, train_loader)
```
Sources: [08-distributed-training/pytorch-lightning/SKILL.md:159-166]()

**Callbacks**:
Lightning provides a rich callback system for monitoring, checkpointing, and early stopping.
```python
from lightning.pytorch.callbacks import ModelCheckpoint, EarlyStopping

checkpoint = ModelCheckpoint(monitor='val_loss', mode='min', save_top_k=3)
early_stop = EarlyStopping(monitor='val_loss', patience=5, mode='min')

trainer = L.Trainer(
    max_epochs=100,
    callbacks=[checkpoint, early_stop]
)
```
Sources: [08-distributed-training/pytorch-lightning/SKILL.md:183-205]()

Sources: [08-distributed-training/pytorch-lightning/SKILL.md:1-247]()

---

## FSDP2 Configuration Details

The FSDP2 skill requires careful configuration of several components. The following diagram shows the configuration flow:

```mermaid
graph TD
    Init["init_process_group<br/>backend='nccl'"]
    Device["torch.cuda.set_device<br/>LOCAL_RANK"]
    Mesh["DeviceMesh<br/>mesh dimension"]
    
    Init --> Device
    Device --> Mesh
    
    Mesh --> ModelInit["Model initialization"]
    
    ModelInit --> MetaChoice{"Use meta<br/>device?"}
    MetaChoice -->|Yes| MetaBuild["with torch.device('meta'):<br/>model = MyModel()"]
    MetaChoice -->|No| DirectBuild["model = MyModel().cuda()"]
    
    MetaBuild --> Shard["Apply fully_shard<br/>bottom-up"]
    DirectBuild --> Shard
    
    Shard --> SubModShard["for block in model.blocks:<br/>fully_shard(block, mesh=mesh)"]
    SubModShard --> RootShard["fully_shard(model, mesh=mesh)"]
    
    RootShard --> MetaMaterialize{"Was meta<br/>used?"}
    MetaMaterialize -->|Yes| ToEmpty["model.to_empty(device='cuda')<br/>model.reset_parameters()"]
    MetaMaterialize -->|No| OptimCreate
    
    ToEmpty --> OptimCreate["optimizer = Adam(model.parameters())"]
    
    OptimCreate --> Training["Training loop"]
    
    Shard --> Config["Configuration options"]
    Config --> MP["MixedPrecisionPolicy<br/>param_dtype, reduce_dtype"]
    Config --> Offload["CPUOffloadPolicy<br/>optional"]
    Config --> Reshard["reshard_after_forward<br/>True/False/int"]
```

**Configuration Classes**:

| Component | Purpose | Key Parameters |
|-----------|---------|----------------|
| `DeviceMesh` | Topology definition | `mesh_dim_names`, rank grouping |
| `MixedPrecisionPolicy` | Mixed precision config | `param_dtype`, `reduce_dtype`, `output_dtype` |
| `CPUOffloadPolicy` | CPU offload settings | Offload params/gradients to CPU |
| `reshard_after_forward` | Memory vs perf trade-off | `True`/`False`/`int` (mesh reduction) |

**Bottom-Up Sharding Contract**:

FSDP2 requires bottom-up application ([08-distributed-training/pytorch-fsdp2/SKILL.md:83-92]()):
1. Shard inner modules first (e.g., TransformerBlock instances)
2. Then shard the root module
3. **Never** only shard the root without inner modules

This ordering ensures:
- Better overlap of communication and computation
- Lower peak memory usage
- Proper parameter grouping for collectives

Sources: [08-distributed-training/pytorch-fsdp2/SKILL.md:61-120](), [08-distributed-training/pytorch-fsdp2/references/pytorch_fully_shard_api.md](), [08-distributed-training/pytorch-fsdp2/references/pytorch_device_mesh_tutorial.md:1-21]()

---

## Checkpointing Comparison

Different frameworks use different checkpointing strategies:

```mermaid
graph TB
    subgraph "DeepSpeed Checkpointing"
        DSConfig["deepspeed.json<br/>checkpoint section"]
        DSSave["engine.save_checkpoint()"]
        DSLoad["engine.load_checkpoint()"]
        
        DSConfig --> DSSave
        DSSave --> DSFiles["checkpoint/mp_rank_XX"]
        DSFiles --> DSLoad
    end
    
    subgraph "FSDP2 Checkpointing"
        FSDP2DCP["torch.distributed.checkpoint"]
        FSDP2Save["dcp.save(state_dict, path)"]
        FSDP2Load["dcp.load(state_dict, path)"]
        FSDP2Async["dcp.async_save()<br/>optional"]
        
        FSDP2DCP --> FSDP2Save
        FSDP2DCP --> FSDP2Async
        FSDP2Save --> FSDP2Files["checkpoint/__X_Y.distcp"]
        FSDP2Async --> FSDP2Files
        FSDP2Files --> FSDP2Load
        
        FSDP2Resharding["Resharding support<br/>load with different topology"]
        FSDP2Load --> FSDP2Resharding
    end

    subgraph "Megatron-Core Checkpointing"
        MCSave["save_checkpoint()"]
        MCLoad["load_checkpoint()"]
        
        MCSave --> MCFiles["global_stepXXX/"]
        MCFiles --> MCLoad
    end
    
    subgraph "Ray Train Checkpointing"
        RTCheckpoint["train.Checkpoint"]
        RTSave["train.report(checkpoint=cp)"]
        RTLoad["train.get_checkpoint()"]
        
        RTCheckpoint --> RTSave
        RTSave --> RTFiles["checkpoint_XXXXXX/"]
        RTFiles --> RTLoad
        
        RTResume["Auto-resume on failure"]
        RTLoad --> RTResume
    end

    subgraph "PyTorch Lightning Checkpointing"
        PLMC["ModelCheckpoint Callback"]
        PLSave["trainer.save_checkpoint()"]
        PLLoad["trainer.test(ckpt_path)"]
        
        PLMC --> PLSave
        PLSave --> PLFiles["model-{epoch}-{val_loss}.ckpt"]
        PLFiles --> PLLoad
    end
```

**Key Differences**:

| Framework | File Structure | Resharding | Async Save | Fault Tolerance |
|-----------|---------------|------------|------------|-----------------|
| DeepSpeed | Per-rank directories | Manual | No | Manual |
| FSDP2 DCP | Multiple distcp files | Native | Yes | Manual |
| Megatron-Core | Global step directories | Manual | No | Manual |
| Ray Train | Single checkpoint dir | Via DCP | No | Automatic |
| PyTorch Lightning | Single .ckpt file | No | No | Automatic (via Trainer) |

**DCP Caveats**:
- No backward compatibility guarantees across PyTorch versions ([08-distributed-training/pytorch-fsdp2/references/pytorch_dcp_overview.md:14-15]())
- Produces multiple files (≥1 per rank) ([08-distributed-training/pytorch-fsdp2/references/pytorch_dcp_overview.md:11]())
- Operates "in place" (model allocates storage first) ([08-distributed-training/pytorch-fsdp2/references/pytorch_dcp_overview.md:12]())

Sources: [08-distributed-training/pytorch-fsdp2/references/pytorch_dcp_overview.md:1-18](), [08-distributed-training/pytorch-fsdp2/references/pytorch_dcp_recipe.md:1-17](), [08-distributed-training/ray-train/SKILL.md:209-256](), [08-distributed-training/pytorch-lightning/SKILL.md:183-191]()

---

## Integration with Other Skills

Distributed training skills integrate with several other categories:

```mermaid
graph LR
    subgraph "Data Processing"
        RayData["ray-data<br/>05-data-processing"]
        NeMoCurator["nemo-curator<br/>05-data-processing"]
    end
    
    subgraph "Distributed Training"
        DeepSpeed["deepspeed<br/>08-distributed-training"]
        FSDP2["pytorch-fsdp2<br/>08-distributed-training"]
        Megatron["megatron-core<br/>08-distributed-training"]
        RayTrain["ray-train<br/>08-distributed-training"]
        Lightning["pytorch-lightning<br/>08-distributed-training"]
    end
    
    subgraph "Fine-Tuning"
        Unsloth["unsloth<br/>03-fine-tuning<br/>2-5x faster"]
    end
    
    subgraph "Post-Training"
        GRPO["grpo-rl-training<br/>06-post-training"]
    end
    
    subgraph "Inference"
        vLLM["vllm<br/>10-inference-serving"]
    end
    
    RayData -->|"feed data"| RayTrain
    NeMoCurator -->|"curated data"| DeepSpeed
    NeMoCurator -->|"curated data"| FSDP2
    NeMoCurator -->|"curated data"| Megatron
    
    RayTrain -->|"orchestrate"| DeepSpeed
    RayTrain -->|"orchestrate"| FSDP2
    RayTrain -->|"orchestrate"| Megatron
    RayTrain -->|"orchestrate"| Lightning
    
    Unsloth -->|"accelerate"| FSDP2
    Unsloth -->|"accelerate"| GRPO
    Unsloth -->|"accelerate"| Lightning
    
    DeepSpeed -->|"train model"| vLLM
    FSDP2 -->|"train model"| vLLM
    Megatron -->|"train model"| vLLM
    RayTrain -->|"train model"| vLLM
    Lightning -->|"train model"| vLLM
    
    GRPO -->|"uses"| RayTrain
    Lightning -->|"uses"| DeepSpeed
    Lightning -->|"uses"| FSDP2
```

**Common Patterns**:

1.  **Data → Training**: 
    -   Use [05-data-processing/ray-data/]() to load/preprocess data
    -   Feed into Ray Train via `datasets` parameter ([05-data-processing/ray-data/SKILL.md:59-85]())
    -   Example: [05-data-processing/ray-data/SKILL.md:63-84]()
    -   [05-data-processing/nemo-curator/]() can be used for GPU-accelerated data curation for LLMs before distributed training.

2.  **Training → Post-Training**:
    -   Use FSDP2/DeepSpeed/Megatron for SFT (supervised fine-tuning)
    -   Then apply GRPO for RL alignment ([06-post-training/grpo-rl-training/SKILL.md:1-572]())
    -   GRPO supports distributed training via Ray Train integration

3.  **Training → Inference**:
    -   Save checkpoints from distributed training
    -   Load into vLLM for serving
    -   Example: DeepSpeed → vLLM pipeline for production

4.  **Acceleration with Unsloth**:
    -   Unsloth provides 2-5× training speedup ([03-fine-tuning/unsloth/SKILL.md:3-4]())
    -   Works with FSDP2, PyTorch Lightning, and standard PyTorch training loops
    -   Example GRPO + Unsloth: [06-post-training/grpo-rl-training/SKILL.md:319-338]()

Sources: [05-data-processing/ray-data/SKILL.md:59-85](), [08-distributed-training/ray-train/SKILL.md:63-84](), [06-post-training/grpo-rl-training/SKILL.md:267-309](), [03-fine-tuning/unsloth/SKILL.md:1-80](), [05-data-processing/nemo-curator/SKILL.md:1-252]()

---

## Performance Characteristics

**Single-Node Multi-GPU (8× A100)**:

| Framework | Throughput | Memory Efficiency | Setup Complexity |
|-----------|-----------|-------------------|------------------|
| DeepSpeed ZeRO-2 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| FSDP2 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐ |
| PyTorch Lightning | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ |
| Ray Train | ⭐⭐⭐ | ⭐⭐⭐ | ⭐ |

**Multi-Node (64+ GPUs)**:

| Framework | Throughput | Fault Tolerance | Orchestration |
|-----------|-----------|-----------------|---------------|
| Megatron-Core | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐ |
| DeepSpeed ZeRO-3 | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ |
| FSDP2 | ⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐ |
| PyTorch Lightning | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| Ray Train | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

**Benchmark Examples**:

From Ray Data documentation ([05-data-processing/ray-data/SKILL.md:294-305]()):
- **Scaling (100GB data)**:
  - 1 node (16 cores): 30 minutes
  - 4 nodes (64 cores): 8 minutes
  - 16 nodes (256 cores): 2 minutes

From DeepSpeed documentation ([08-distributed-training/deepspeed/SKILL.md:34-51]()):
- **BERT-large training**:
  - 1024 V100 GPUs: 44 minutes to parity
  - 256 V100 GPUs: 2.4 hours to parity

From Megatron-Core documentation ([08-distributed-training/megatron-core/SKILL.md:125-131]()):
- **LLaMA 70B on 64 GPUs**: MFU > 40%
- **FP8 precision on H100**: 1.5-2x speedup vs BF16

Sources: [08-distributed-training/deepspeed/SKILL.md:1-80](), [08-distributed-training/pytorch-fsdp2/SKILL.md:1-231](), [08-distributed-training/megatron-core/SKILL.md:1-250](), [08-distributed-training/ray-train/SKILL.md:1-406](), [08-distributed-training/pytorch-lightning/SKILL.md:1-247](), [05-data-processing/ray-data/SKILL.md:294-305]()

---

## Workflow Checklists

### Workflow: Add FSDP2 to Existing Training Script

- [ ] Launch with `torchrun --nproc_per_node <gpus>` ([08-distributed-training/pytorch-fsdp2/SKILL.md:160]())
- [ ] Initialize: `dist.init_process_group(backend="nccl")` ([08-distributed-training/pytorch-fsdp2/SKILL.md:63]())
- [ ] Set device: `torch.cuda.set_device(int(os.environ["LOCAL_RANK"]))` ([08-distributed-training/pytorch-fsdp2/SKILL.md:64]())
- [ ] Create `DeviceMesh` if using multi-dimensional parallelism ([08-distributed-training/pytorch-fsdp2/SKILL.md:65]())
- [ ] Build model (optionally on `meta` device) ([08-distributed-training/pytorch-fsdp2/SKILL.md:72-77]())
- [ ] Apply `fully_shard()` bottom-up: submodules first, then root ([08-distributed-training/pytorch-fsdp2/SKILL.md:86-91]())
- [ ] Create optimizer **after** sharding ([08-distributed-training/pytorch-fsdp2/SKILL.md:124]())
- [ ] Use `model(inputs)` (not `model.forward()`) so hooks run ([08-distributed-training/pytorch-fsdp2/SKILL.md:163]())
- [ ] Add DCP checkpointing via `torch.distributed.checkpoint` ([08-distributed-training/pytorch-fsdp2/SKILL.md:165]())

Sources: [08-distributed-training/pytorch-fsdp2/SKILL.md:157-175]()

### Workflow: Set Up Ray Train Multi-Node

- [ ] Start Ray head node: `ray start --head --port=6379` ([08-distributed-training/ray-train/SKILL.md:282]())
- [ ] Start worker nodes: `ray start --address=<head-ip>:6379` ([08-distributed-training/ray-train/SKILL.md:286]())
- [ ] Connect script to cluster: `ray.init(address="auto")` ([08-distributed-training/ray-train/SKILL.md:264]())
- [ ] Define `train_func(config)` with training loop ([08-distributed-training/ray-train/SKILL.md:32-50]())
- [ ] Use `train.torch.prepare_model()` and `train.torch.prepare_data_loader()` ([08-distributed-training/ray-train/SKILL.md:98-99]())
- [ ] Create `TorchTrainer` with `ScalingConfig` ([08-distributed-training/ray-train/SKILL.md:53-59]())
- [ ] Set `num_workers` to total GPU count across all nodes ([08-distributed-training/ray-train/SKILL.md:267]())
- [ ] Use `placement_strategy="SPREAD"` to distribute across nodes ([08-distributed-training/ray-train/SKILL.md:273]())
- [ ] Add checkpointing via `train.report(checkpoint=...)` ([08-distributed-training/ray-train/SKILL.md:211-247]())

Sources: [08-distributed-training/ray-train/SKILL.md:259-287]()

### Workflow: Configure DeepSpeed ZeRO-3

- [ ] Create `ds_config.json` with ZeRO stage 3 settings
- [ ] Set `"stage": 3` in `zero_optimization` block
- [ ] Enable `"overlap_comm": true` for communication overlap
- [ ] Configure `offload_optimizer` and `offload_param` for CPU offload
- [ ] Initialize: `model, optimizer = deepspeed.initialize(...)` with config
- [ ] Replace `loss.backward()` with `model.backward(loss)`
- [ ] Replace `optimizer.step()` with `model.step()`
- [ ] Use `model.save_checkpoint()` and `model.load_checkpoint()`

Sources: [08-distributed-training/deepspeed/SKILL.md:1-80]()

### Workflow: Train LLM with Megatron-Core

- [ ] Choose parallelism configuration (TP, PP, EP, CP) based on model size and GPU count ([08-distributed-training/megatron-core/SKILL.md:49-59]())
- [ ] Configure training hyperparameters in a shell script ([08-distributed-training/megatron-core/SKILL.md:61-111]())
- [ ] Launch with `torchrun` specifying `--nproc_per_node` and `--nnodes` ([08-distributed-training/megatron-core/SKILL.md:84-86]())
- [ ] Set parallelism flags: `--tensor-model-parallel-size`, `--pipeline-model-parallel-size`, `--expert-model-parallel-size`, `--context-parallel-size` ([08-distributed-training/megatron-core/SKILL.md:88-91]())
- [ ] Enable optimizations: `--use-mcore-models`, `--transformer-impl transformer_engine`, `--sequence-parallel` ([08-distributed-training/megatron-core/SKILL.md:208-211]())
- [ ] Use `--fp8-hybrid` for FP8 precision on H100s ([08-distributed-training/megatron-core/SKILL.md:216]())
- [ ] Monitor MFU, throughput, and memory usage ([08-distributed-training/megatron-core/SKILL.md:125-131]())

Sources: [08-distributed-training/megatron-core/SKILL.md:36-250]()

### Workflow: Use PyTorch Lightning for Distributed Training

- [ ] Define `LightningModule` with `training_step`, `validation_step`, `configure_optimizers` ([08-distributed-training/pytorch-lightning/SKILL.md:31-48]())
- [ ] Create `Trainer` instance ([08-distributed-training/pytorch-lightning/SKILL.md:54]())
- [ ] Set `accelerator='gpu'` and `devices` (e.g., `8` for 8 GPUs) ([08-distributed-training/pytorch-lightning/SKILL.md:161-162]())
- [ ] Choose `strategy` (e.g., `'ddp'`, `'fsdp'`, `'deepspeed'`) ([08-distributed-training/pytorch-lightning/SKILL.md:163]())
- [ ] Call `trainer.fit(model, train_loader, val_loader)` ([08-distributed-training/pytorch-lightning/SKILL.md:57]())
- [ ] Add `ModelCheckpoint` and `EarlyStopping` callbacks for robust training ([08-distributed-training/pytorch-lightning/SKILL.md:183-205]())

Sources: [08-distributed-training/pytorch-lightning/SKILL.md:25-208]()

---

## Common Issues and Solutions

| Issue | Symptom | Solution | Relevant Skill |
|-------|---------|----------|----------------|
| Forward hooks not running | FSDP2 errors | Use `model(inputs)`, not `model.forward(inputs)` | FSDP2 ([08-distributed-training/pytorch-fsdp2/SKILL.md:197]()) |
| Optimizer sees non-DTensor params | Incorrect gradients | Create optimizer **after** `fully_shard()` calls | FSDP2 ([08-distributed-training/pytorch-fsdp2/SKILL.md:196]()) |
| OOM on multi-GPU | CUDA OOM error | Reduce `num_generations` or enable gradient checkpointing | Ray Train, GRPO ([06-post-training/grpo-rl-training/SKILL.md:380]()) |
| Ray cluster not connecting | Nodes not visible | Check `ray status` and firewall rules | Ray Train ([08-distributed-training/ray-train/SKILL.md:315-334]()) |
| Slow training throughput | < 1 it/s | Enable `use_vllm=True`, reduce sequence length | GRPO ([06-post-training/grpo-rl-training/SKILL.md:250]()) |
| Memory spikes after forward | Periodic OOM | Set `reshard_after_forward=True` for more modules | FSDP2 ([08-distributed-training/pytorch-fsdp2/SKILL.md:198]()) |
| Low MFU on H100 | Suboptimal GPU utilization | Enable FP8, tune micro-batch size, optimize parallelism | Megatron-Core ([08-distributed-training/megatron-core/SKILL.md:193-247]()) |
| Boilerplate code | Repetitive training loop setup | Use PyTorch Lightning `Trainer` and `LightningModule` | PyTorch Lightning ([08-distributed-training/pytorch-lightning/SKILL.md:70-104]()) |

Sources: [08-distributed-training/pytorch-fsdp2/SKILL.md:193-200](), [08-distributed-training/ray-train/SKILL.md:313-374](), [06-post-training/grpo-rl-training/SKILL.md:375-382](), [08-distributed-training/megatron-core/SKILL.md:193-247](), [08-distributed-training/pytorch-lightning/SKILL.md:70-104]()

---

## References

**Skill Files**:
- [08-distributed-training/deepspeed/SKILL.md]() - DeepSpeed ZeRO and pipeline parallelism
- [08-distributed-training/pytorch-fsdp2/SKILL.md]() - PyTorch FSDP2 with DTensor sharding
- [08-distributed-training/megatron-core/SKILL.md]() - Megatron-Core for extreme-scale LLM training
- [08-distributed-training/ray-train/SKILL.md]() - Ray Train orchestration and fault tolerance
- [08-distributed-training/pytorch-lightning/SKILL.md]() - PyTorch Lightning high-level framework

**FSDP2 Reference Documentation**:
- [08-distributed-training/pytorch-fsdp2/references/pytorch_fully_shard_api.md]() - `fully_shard()` API contract
- [08-distributed-training/pytorch-fsdp2/references/pytorch_device_mesh_tutorial.md]() - DeviceMesh setup
- [08-distributed-training/pytorch-fsdp2/references/pytorch_dcp_overview.md]() - Distributed Checkpoint overview
- [08-distributed-training/pytorch-fsdp2/references/pytorch_dcp_recipe.md]() - DCP usage patterns
- [08-distributed-training/pytorch-fsdp2/references/pytorch_dcp_async_recipe.md]() - Async checkpointing
- [08-distributed-training/pytorch-fsdp2/references/pytorch_examples_fsdp2.md]() - Official examples

**Megatron-Core Reference Documentation**:
- [08-distributed-training/megatron-core/references/parallelism-guide.md]() - Detailed guide on parallelism strategies
- [08-distributed-training/megatron-core/references/training-recipes.md]() - Common training recipes
- [08-distributed-training/megatron-core/references/benchmarks.md]() - Performance benchmarks
- [08-distributed-training/megatron-core/references/production-examples.md]() - Production deployment examples

**Related Skills**:
- [03-fine-tuning/unsloth/SKILL.md]() - 2-5× faster training acceleration
- [05-data-processing/ray-data/SKILL.md]() - Distributed data loading
- [05-data-processing/nemo-curator/SKILL.md]() - GPU-accelerated data curation for LLMs
- [06-post-training/grpo-rl-training/SKILL.md]() - RL fine-tuning with distributed training

---

