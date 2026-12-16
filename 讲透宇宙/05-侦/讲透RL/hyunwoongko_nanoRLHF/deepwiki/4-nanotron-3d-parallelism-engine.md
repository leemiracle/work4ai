<!-- source: DeepWiki mcp.deepwiki.com · repo hyunwoongko/nanoRLHF · page 4 nanotron: 3D Parallelism Engine · fetched 2026-12-07 -->

# nanotron: 3D Parallelism Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/one_step.png](assets/one_step.png)
- [examples/nanotron.py](examples/nanotron.py)
- [nanorlhf/nanosets/io/json_io.py](nanorlhf/nanosets/io/json_io.py)
- [nanorlhf/nanosets/utils.py](nanorlhf/nanosets/utils.py)
- [nanorlhf/nanotron/utils/checkpoint.py](nanorlhf/nanotron/utils/checkpoint.py)
- [nanorlhf/nanotron/utils/huggingface.py](nanorlhf/nanotron/utils/huggingface.py)
- [tests/nanotron/train.py](tests/nanotron/train.py)

</details>



## Purpose and Scope

The `nanotron` module provides a 3D parallelism implementation for distributed model training across multiple GPUs. It implements three orthogonal parallelism strategies—Tensor Parallelism (TP), Pipeline Parallelism (PP), and Data Parallelism (DP)—that can be composed together to scale large language models across GPU clusters. The module includes support for ZeRO optimizer stages and comprehensive checkpoint management for parallelized models.

This page covers the parallelism wrappers and their usage. For information about training workflows that use nanotron, see [nanoverl: RLHF Training Framework](#7). For distributed execution infrastructure, see [nanoray: Distributed Computing Runtime](#3).

**Sources:** [README.md:56-62](), [examples/nanotron.py:1-231]()

---

## Why 3D Parallelism?

Large language models often exceed the memory capacity of a single GPU. The three parallelism dimensions address different bottlenecks:

| Parallelism Type | What It Splits | When to Use |
|------------------|----------------|-------------|
| **Tensor Parallel (TP)** | Individual layers across GPUs | Model layer too large for single GPU memory |
| **Pipeline Parallel (PP)** | Model stages (layer groups) across GPUs | Model depth exceeds single GPU memory |
| **Data Parallel (DP)** | Training batch across GPUs | Want faster training via data parallelism |

These strategies compose multiplicatively: a configuration with `TP=2, PP=2, DP=2` requires `2×2×2 = 8` GPUs total.

**Sources:** [README.md:14-17](), [examples/nanotron.py:164-168]()

---

## Model Parallel Unit (MPU)

The `MPU` class manages process groups for distributed training. It creates separate communication groups for each parallelism dimension and coordinates their interaction.

```mermaid
graph TB
    subgraph "MPU Initialization"
        FromTorch["MPU.from_torch()"]
        FromTorch --> CreateGroups["Create Process Groups"]
        CreateGroups --> TensorGroup["TENSOR group"]
        CreateGroups --> PipelineGroup["PIPELINE group"]
        CreateGroups --> DataGroup["DATA group"]
    end
    
    subgraph "Process Group Operations"
        TensorGroup --> GetGroup["mpu.get_group(ParallelMode.TENSOR)"]
        PipelineGroup --> GetGroup
        DataGroup --> GetGroup
        
        TensorGroup --> GetRank["mpu.get_local_rank(mode)"]
        TensorGroup --> GetWorld["mpu.get_world_size(mode)"]
    end
    
    subgraph "8 GPU Example: TP=2, PP=2, DP=2"
        GPU0["GPU 0<br/>TP0,PP0,DP0"]
        GPU1["GPU 1<br/>TP1,PP0,DP0"]
        GPU2["GPU 2<br/>TP0,PP1,DP0"]
        GPU3["GPU 3<br/>TP1,PP1,DP0"]
        GPU4["GPU 4<br/>TP0,PP0,DP1"]
        GPU5["GPU 5<br/>TP1,PP0,DP1"]
        GPU6["GPU 6<br/>TP0,PP1,DP1"]
        GPU7["GPU 7<br/>TP1,PP1,DP1"]
        
        GPU0 -.->|"TENSOR group"| GPU1
        GPU2 -.->|"TENSOR group"| GPU3
        GPU4 -.->|"TENSOR group"| GPU5
        GPU6 -.->|"TENSOR group"| GPU7
        
        GPU0 -.->|"PIPELINE group"| GPU2
        GPU1 -.->|"PIPELINE group"| GPU3
        GPU4 -.->|"PIPELINE group"| GPU6
        GPU5 -.->|"PIPELINE group"| GPU7
        
        GPU0 -.->|"DATA group"| GPU4
        GPU1 -.->|"DATA group"| GPU5
        GPU2 -.->|"DATA group"| GPU6
        GPU3 -.->|"DATA group"| GPU7
    end
```

### Initialization

The `MPU.from_torch()` static method creates an MPU instance from PyTorch distributed initialization:

```python
mpu = MPU.from_torch(
    data_parallel_size=2,
    pipeline_parallel_size=2,
    tensor_parallel_size=2,
    seed=42,
)
```

The method verifies that the product of the three sizes equals the world size from `torch.distributed`, then creates non-overlapping process groups for each parallelism mode.

**Sources:** [examples/nanotron.py:176-181](), [tests/nanotron/train.py:227-232]()

---

## Tensor Parallelism Wrapper

The `TensorParallel` wrapper splits individual model layers across multiple GPUs. This is typically used for large attention and feed-forward layers that don't fit in a single GPU's memory.

```mermaid
graph LR
    subgraph "Single Layer - No TP"
        Input1["input<br/>[B,S,H]"]
        Linear1["Linear<br/>[H,4H]"]
        Output1["output<br/>[B,S,4H]"]
        
        Input1 --> Linear1
        Linear1 --> Output1
    end
    
    subgraph "Single Layer - TP=2"
        Input2["input<br/>[B,S,H]"]
        
        subgraph GPU0_TP
            Linear2A["Linear<br/>[H,2H]<br/>GPU0"]
        end
        
        subgraph GPU1_TP
            Linear2B["Linear<br/>[H,2H]<br/>GPU1"]
        end
        
        AllGather["All-Gather<br/>NCCL"]
        Output2["output<br/>[B,S,4H]"]
        
        Input2 --> Linear2A
        Input2 --> Linear2B
        Linear2A --> AllGather
        Linear2B --> AllGather
        AllGather --> Output2
    end
```

### Usage

Wrap a model with `TensorParallel` after loading from Hugging Face:

```python
from nanorlhf.nanotron import TensorParallel

model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3-0.6B-base")
model = TensorParallel(model, mpu=mpu)
```

The wrapper intercepts forward passes and coordinates tensor-parallel operations using NCCL communication across the `TENSOR` process group.

**Sources:** [examples/nanotron.py:216](), [examples/nanotron.py:24]()

---

## Pipeline Parallelism Wrapper

The `PipelineParallel` wrapper splits a model into stages (groups of consecutive layers) distributed across GPUs. It uses micro-batching to overlap computation and communication.

```mermaid
graph TB
    subgraph "Pipeline Stages"
        Stage0["Stage 0<br/>Layers 0-11<br/>GPU 0,1 (TP=2)"]
        Stage1["Stage 1<br/>Layers 12-23<br/>GPU 2,3 (TP=2)"]
        
        Stage0 --> Stage1
    end
    
    subgraph "Micro-batch Schedule (PP=2, micro_batch_size=2)"
        M0_S0["Micro 0 → Stage 0"]
        M0_S1["Micro 0 → Stage 1"]
        M1_S0["Micro 1 → Stage 0"]
        M1_S1["Micro 1 → Stage 1"]
        M2_S0["Micro 2 → Stage 0"]
        M2_S1["Micro 2 → Stage 1"]
        
        M0_S0 --> M0_S1
        M0_S0 --> M1_S0
        M1_S0 --> M1_S1
        M1_S0 --> M2_S0
        M2_S0 --> M2_S1
    end
```

### Micro-batching

When `micro_batch_size` is specified, the forward pass returns an iterator over micro-batch outputs:

```python
model = PipelineParallel(model, mpu=mpu, micro_batch_size=2)
model.parallelize()

# Training loop with pipeline parallelism
if mpu.get_world_size(ParallelMode.PIPELINE) > 1:
    micro_losses = []
    for out in model(**batch):  # Iterator over micro-batches
        micro_loss = out.loss
        micro_loss.backward()
        micro_losses.append(micro_loss.detach())
    loss = torch.stack(micro_losses).mean()
else:
    out = model(**batch)
    loss = out.loss
    loss.backward()
```

The wrapper automatically splits the input batch into micro-batches and schedules their execution across pipeline stages to maximize GPU utilization.

**Sources:** [examples/nanotron.py:217](), [examples/nanotron.py:75-86](), [tests/nanotron/train.py:131-142]()

---

## Data Parallelism and ZeRO

The `DataParallel` wrapper replicates the model across multiple GPUs and synchronizes gradients. It supports three ZeRO optimizer stages for memory efficiency.

```mermaid
graph TB
    subgraph "ZeRO Stages"
        Stage0["ZeRO-0<br/>Standard DDP<br/>• Full model on each GPU<br/>• Gradient all-reduce"]
        Stage1["ZeRO-1<br/>Optimizer State Sharding<br/>• Shard optimizer states<br/>• Reduce-scatter gradients"]
        Stage2["ZeRO-2<br/>+ Gradient Sharding<br/>• Shard gradients<br/>• Reduce-scatter in backward"]
        Stage3["ZeRO-3<br/>+ Parameter Sharding<br/>• Shard parameters<br/>• All-gather in forward<br/>• Reduce-scatter in backward"]
    end
    
    subgraph "Memory vs Communication Trade-off"
        Stage0 --> HighMem["Highest Memory"]
        Stage3 --> LowMem["Lowest Memory"]
        
        Stage0 --> LowComm["Lowest Communication"]
        Stage3 --> HighComm["Highest Communication"]
    end
```

### ZeRO Configuration

| Stage | What's Sharded | Memory Savings | Communication Overhead |
|-------|----------------|----------------|------------------------|
| **0** | Nothing | 1x (baseline) | Minimal (gradient all-reduce) |
| **1** | Optimizer states | ~4x | Low (reduce-scatter gradients) |
| **2** | Optimizer + gradients | ~8x | Medium (reduce-scatter per layer) |
| **3** | Optimizer + gradients + parameters | ~N_dp x | High (all-gather + reduce-scatter) |

### Usage

Wrap the model with `DataParallel` and pass the optimizer:

```python
from nanorlhf.nanotron import DataParallel

model, optimizer = DataParallel(
    model,
    mpu=mpu,
    optimizer=optimizer,
    zero_stage=1,  # 0, 1, 2, or 3
)
```

The wrapper modifies the optimizer to implement ZeRO semantics and injects hooks for gradient synchronization.

**Sources:** [examples/nanotron.py:218](), [examples/nanotron.py:168](), [tests/nanotron/train.py:252]()

---

## Composing 3D Parallelism

The three wrappers must be applied in a specific order: **Tensor → Pipeline → Data**.

```mermaid
graph LR
    Base["Base Model<br/>from_pretrained()"]
    
    TP["TensorParallel<br/>wrapper"]
    PP["PipelineParallel<br/>wrapper"]
    DP["DataParallel<br/>wrapper"]
    
    Parallelize["model.parallelize()"]
    Ready["Ready for Training"]
    
    Base --> TP
    TP --> PP
    PP --> DP
    DP --> Parallelize
    Parallelize --> Ready
```

### Complete Wrapping Example

```python
# 1. Load base model
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3-0.6B-base")
optimizer = AdamW(model.parameters(), lr=5e-5)

# 2. Apply wrappers in order
model = TensorParallel(model, mpu=mpu)
model = PipelineParallel(model, mpu=mpu, micro_batch_size=2)
model, optimizer = DataParallel(model, mpu=mpu, optimizer=optimizer, zero_stage=1)

# 3. Activate parallelization
model.parallelize()

# Now the model is ready for distributed training
```

The `parallelize()` call activates all the wrappers and sets up the necessary communication patterns. The wrappers store their metadata in `model.__nanotron_wrappers__` for checkpoint management.

**Sources:** [examples/nanotron.py:216-219](), [tests/nanotron/train.py:250-253]()

---

## Checkpoint Management

The nanotron checkpoint system supports both **sharded** (distributed) and **merged** (single-file) formats.

```mermaid
graph TB
    subgraph "Saving Checkpoints"
        Model["Parallelized Model<br/>TP=2, PP=2, DP=2"]
        
        SaveSharded["save_parallelized()<br/>merge_checkpoints=False"]
        SaveMerged["save_parallelized()<br/>merge_checkpoints=True"]
        
        Model --> SaveSharded
        Model --> SaveMerged
        
        SaveSharded --> Shard0["pytorch_model_tp0_pp0.bin<br/>GPU 0"]
        SaveSharded --> Shard1["pytorch_model_tp1_pp0.bin<br/>GPU 1"]
        SaveSharded --> Shard2["pytorch_model_tp0_pp1.bin<br/>GPU 2"]
        SaveSharded --> Shard3["pytorch_model_tp1_pp1.bin<br/>GPU 3"]
        
        SaveMerged --> Merged["pytorch_model.bin<br/>Single file"]
    end
    
    subgraph "Loading Checkpoints"
        LoadSharded["from_parallelized()<br/>from sharded dir"]
        LoadMerged["from_parallelized()<br/>from merged dir"]
        
        Shard0 --> LoadSharded
        Shard1 --> LoadSharded
        Shard2 --> LoadSharded
        Shard3 --> LoadSharded
        
        Merged --> LoadMerged
        
        LoadSharded --> Restored["Restored Model"]
        LoadMerged --> Restored
    end
```

### Saving Sharded Checkpoints

Sharded checkpoints save each GPU's parameters separately for fast distributed saving:

```python
# Save parallelized checkpoint (one file per TP×PP rank)
model.save_parallelized(
    "./checkpoints/step_1000",
    merge_checkpoints=False
)
```

This creates files like:
- `pytorch_model_tp0_pp0.bin`
- `pytorch_model_tp1_pp0.bin`
- `pytorch_model_tp0_pp1.bin`
- `pytorch_model_tp1_pp1.bin`

**Sources:** [examples/nanotron.py:101-108](), [nanorlhf/nanotron/utils/checkpoint.py:154-218]()

### Saving Merged Checkpoints

Merged checkpoints gather all parameters to a single file for easier deployment:

```python
# Save merged checkpoint (single file)
model.save_parallelized(
    "./checkpoints/merged",
    merge_checkpoints=True
)
```

This creates a single `pytorch_model.bin` file that can be loaded with standard Hugging Face `from_pretrained()`.

The merge operation internally:
1. Creates a temporary non-parallelized model
2. Re-wraps it with the same parallelism configuration
3. Calls `parallelize()` then `deparallelize()`
4. Saves the resulting merged state dict

**Sources:** [examples/nanotron.py:121-123](), [nanorlhf/nanotron/utils/checkpoint.py:61-152]()

### Loading Checkpoints

The `from_parallelized()` method loads checkpoints back into a parallelized model:

```python
# Load from sharded checkpoint
model.from_parallelized("./checkpoints/step_1000")

# Or load from merged checkpoint
model.from_parallelized("./checkpoints/merged")
```

The method automatically detects the checkpoint format based on available files:
- If `pytorch_model_tp{tp_rank}_pp{pp_rank}.bin` exists → load sharded
- If `pytorch_model.bin` exists → load merged

**Sources:** [examples/nanotron.py:117](), [nanorlhf/nanotron/utils/checkpoint.py:294-348]()

---

## ZeRO-3 Special Handling

ZeRO-3 requires special checkpoint handling because parameters are sharded across the data-parallel group.

### ZeRO-3 Flat Parameter

When `zero_stage=3`, the `DataParallel` wrapper creates a `flat_param` tensor containing all model parameters:

```python
# The reducer object stores the flat parameter
reducer = model.__nanotron_zero_reducer__
flat_param = reducer.flat_param  # All parameters concatenated
```

### Saving ZeRO-3 Checkpoints

ZeRO-3 checkpoints save each data-parallel rank's parameter shard:

```python
# ZeRO-3 saves one file per DP rank
# ./checkpoints/step_1000/pytorch_model_zero3_dp0.bin
# ./checkpoints/step_1000/pytorch_model_zero3_dp1.bin
```

Each file contains only the `flat_param` tensor for that rank.

### Loading ZeRO-3 Checkpoints

The `load_zero3_flat_param()` function restores the flat parameter:

```python
def load_zero3_flat_param(model, state_dict):
    reducer = model.__nanotron_zero_reducer__
    flat_param = reducer.flat_param
    loaded_flat = state_dict["flat_param"].to(
        device=flat_param.device,
        dtype=flat_param.dtype,
    )
    flat_param.data.copy_(loaded_flat)
```

**Sources:** [nanorlhf/nanotron/utils/checkpoint.py:28-58](), [nanorlhf/nanotron/utils/checkpoint.py:199-206](), [nanorlhf/nanotron/utils/checkpoint.py:326-346]()

---

## Hugging Face Model Integration

The nanotron module integrates with Hugging Face models through helper utilities.

### Causal LM Detection

The `is_causal_lm()` function identifies causal language models by their class name:

```python
def is_causal_lm(model):
    class_name = model.__class__.__qualname__
    return class_name.endswith("CausalLM") or class_name.endswith("LMHeadModel")
```

This determines whether to use causal language modeling loss computation with label shifting.

### Loss Computation

The `post_process_hf_model()` function handles loss computation for different model types:

- **Causal LM**: Shifts labels by one position and computes cross-entropy
- **Sequence Classification**: Pools logits at last non-padding token
- **Token Classification**: Per-token cross-entropy
- **Question Answering**: Separate start/end logits

For tensor-parallel models, it uses `maybe_vocab_parallel_cross_entropy()` to handle vocabulary sharding.

### Gradient Checkpointing

The `run_layer()` function supports gradient checkpointing for memory-efficient training:

```python
def run_layer(layer, inputs, input_param_name, gradient_checkpointing_enable):
    hidden_states = inputs[input_param_name]
    if gradient_checkpointing_enable:
        def fn(hs, **kwargs):
            return layer(**{input_param_name: hs, **kwargs})
        kwargs = {k: v for k, v in inputs.items() if k != input_param_name}
        output = checkpoint(fn, hidden_states, **kwargs, use_reentrant=False)
    else:
        output = layer(**inputs)
    return output
```

**Sources:** [nanorlhf/nanotron/utils/huggingface.py:24-35](), [nanorlhf/nanotron/utils/huggingface.py:95-147](), [nanorlhf/nanotron/utils/huggingface.py:38-69]()

---

## Training Example Workflow

Here's a complete training workflow using all three parallelism modes:

```mermaid
sequenceDiagram
    participant Init as "Initialization"
    participant MPU as "MPU.from_torch()"
    participant Model as "Model + Optimizer"
    participant Wrap as "Apply Wrappers"
    participant Train as "Training Loop"
    participant Save as "Checkpoint Save"
    
    Init->>MPU: Create process groups<br/>TP=2, PP=2, DP=2
    MPU-->>Init: mpu instance
    
    Init->>Model: Load base model<br/>AutoModelForCausalLM
    Init->>Model: Create optimizer<br/>AdamW(lr=5e-5)
    
    Model->>Wrap: TensorParallel(model, mpu)
    Wrap->>Wrap: PipelineParallel(model, mpu, micro_batch_size=2)
    Wrap->>Wrap: DataParallel(model, mpu, optimizer, zero_stage=1)
    Wrap->>Wrap: model.parallelize()
    Wrap-->>Train: Ready for training
    
    loop Each Training Step
        Train->>Train: Load batch
        Train->>Train: Forward (iterate micro-batches if PP>1)
        Train->>Train: Backward (gradient sync via DP)
        Train->>Train: optimizer.step()
    end
    
    Train->>Save: model.save_parallelized(dir, merge=False)
    Save-->>Save: Save sharded checkpoints
```

### Key Points

1. **Initialization Order**: Create MPU → Load model → Apply wrappers → Call `parallelize()`
2. **Forward Pass**: If `PP>1`, iterate over micro-batch outputs
3. **Loss Aggregation**: Average losses across data-parallel ranks
4. **Checkpointing**: Save sharded for efficiency, merge for deployment

**Sources:** [examples/nanotron.py:176-223](), [examples/nanotron.py:58-108]()

---

