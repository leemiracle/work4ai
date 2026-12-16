<!-- source: DeepWiki mcp.deepwiki.com · repo WeChatCV/Wan-Alpha · page 9 Distributed Computing · fetched 2026-11-12 -->

# Distributed Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generate_dora_lightx2v.py
- wan/distributed/fsdp.py
- wan/distributed/xdit_context_parallel.py

</details>



## Purpose and Scope

This document describes the distributed computing strategies used in Wan-Alpha to enable inference with the 14B parameter Wan2.1-T2V model across multiple GPUs. The system implements three complementary parallelism approaches: Fully Sharded Data Parallel (FSDP) for model parameters, Ulysses parallelism for sequence-level distribution, and Ring Attention for memory-efficient long-context processing.

For general model architecture details, see [Model Architecture](#7). For specific memory optimization techniques beyond distributed computing, see [Memory Optimization](#9.3).

**Sources:** [generate_dora_lightx2v.py:1-398](), [wan/distributed/fsdp.py:1-44](), [wan/distributed/xdit_context_parallel.py:1-227]()

---

## Distributed Execution Overview

Wan-Alpha uses PyTorch's `torch.distributed` framework with NCCL backend for GPU communication. The system is launched via `torchrun`, which automatically configures environment variables for rank, world size, and local rank.

```mermaid
flowchart TB
    LAUNCH["torchrun Launch<br/>--nproc_per_node=8<br/>--master_port=29501"]
    ENV["Environment Variables<br/>RANK, WORLD_SIZE, LOCAL_RANK"]
    INIT_CHECK{{"world_size > 1?"}}
    INIT_DIST["dist.init_process_group()<br/>backend='nccl'<br/>[generate_dora_lightx2v.py:277-281]"]
    SETUP_PARALLEL{{"ulysses_size > 1<br/>or ring_size > 1?"}}
    XFUSER_INIT["xfuser.init_distributed_environment()<br/>xfuser.initialize_model_parallel()<br/>[generate_dora_lightx2v.py:292-303]"]
    MODEL_INIT["wan.WanT2V_dora_lightx2v()<br/>with t5_fsdp, dit_fsdp flags<br/>[generate_dora_lightx2v.py:319-332]"]
    GENERATE["wan_t2v.generate()<br/>[generate_dora_lightx2v.py:352-362]"]
    RANK_CHECK{{"rank == 0?"}}
    SAVE["Save MP4 and ZIP<br/>[generate_dora_lightx2v.py:364-388]"]
    
    LAUNCH --> ENV
    ENV --> INIT_CHECK
    INIT_CHECK -->|"Yes"| INIT_DIST
    INIT_CHECK -->|"No"| MODEL_INIT
    INIT_DIST --> SETUP_PARALLEL
    SETUP_PARALLEL -->|"Yes"| XFUSER_INIT
    SETUP_PARALLEL -->|"No"| MODEL_INIT
    XFUSER_INIT --> MODEL_INIT
    MODEL_INIT --> GENERATE
    GENERATE --> RANK_CHECK
    RANK_CHECK -->|"Yes"| SAVE
    RANK_CHECK -->|"No"| END["Exit"]
    SAVE --> END
```

**Execution Flow:**

| Step | Code Location | Description |
|------|---------------|-------------|
| Launch | `torchrun` CLI | Spawns multiple processes with distributed env vars |
| Environment Setup | [generate_dora_lightx2v.py:265-268]() | Reads `RANK`, `WORLD_SIZE`, `LOCAL_RANK` |
| Process Group Init | [generate_dora_lightx2v.py:277-281]() | Initializes NCCL backend for GPU communication |
| Context Parallel Init | [generate_dora_lightx2v.py:292-303]() | Optional xFuser setup for sequence parallelism |
| Model Creation | [generate_dora_lightx2v.py:319-332]() | Instantiates `WanT2V_dora_lightx2v` with FSDP flags |
| Generation | [generate_dora_lightx2v.py:352-362]() | All ranks participate in generation |
| Save (Rank 0 Only) | [generate_dora_lightx2v.py:364-388]() | Only rank 0 writes output files |

**Sources:** [generate_dora_lightx2v.py:264-332]()

---

## Parallelism Strategies

Wan-Alpha supports three parallelism strategies that can be combined:

| Strategy | Purpose | Flag | Default |
|----------|---------|------|---------|
| T5 FSDP | Shard T5 text encoder across GPUs | `--t5_fsdp` | `False` |
| DiT FSDP | Shard DiT model across GPUs | `--dit_fsdp` | `False` |
| Ulysses | Sequence-level parallelism | `--ulysses_size N` | `1` |
| Ring Attention | Memory-efficient long context | `--ring_size N` | `1` |

**Constraint:** `ulysses_size * ring_size` must equal `world_size` when using context parallelism [generate_dora_lightx2v.py:290-291]().

**Sources:** [generate_dora_lightx2v.py:82-105]()

---

## FSDP (Fully Sharded Data Parallel)

### Overview

FSDP shards model parameters, gradients, and optimizer states across all GPUs, enabling models that exceed single-GPU memory capacity. Wan-Alpha applies FSDP separately to the T5 encoder and DiT model.

```mermaid
graph TB
    subgraph "FSDP Wrapper Function"
        SHARD_FN["shard_model()<br/>[fsdp.py:12-34]"]
    end
    
    subgraph "Configuration"
        STRATEGY["ShardingStrategy.FULL_SHARD<br/>[fsdp.py:19]"]
        MIXED_PREC["MixedPrecision<br/>param_dtype=bf16<br/>reduce_dtype=fp32<br/>[fsdp.py:28-31]"]
        WRAP_POLICY["lambda_auto_wrap_policy<br/>wraps model.blocks<br/>[fsdp.py:26-27]"]
    end
    
    subgraph "FSDP Module"
        FSDP_CLASS["torch.distributed.fsdp.FSDP<br/>[fsdp.py:22-33]"]
    end
    
    subgraph "Model Blocks"
        BLOCK1["DiT Block 0"]
        BLOCK2["DiT Block 1"]
        BLOCKN["DiT Block N"]
    end
    
    SHARD_FN --> STRATEGY
    SHARD_FN --> MIXED_PREC
    SHARD_FN --> WRAP_POLICY
    STRATEGY --> FSDP_CLASS
    MIXED_PREC --> FSDP_CLASS
    WRAP_POLICY --> FSDP_CLASS
    
    FSDP_CLASS --> BLOCK1
    FSDP_CLASS --> BLOCK2
    FSDP_CLASS --> BLOCKN
```

### Implementation Details

The `shard_model()` function in [wan/distributed/fsdp.py:12-34]() wraps models with FSDP:

**Key Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `sharding_strategy` | `FULL_SHARD` | Complete parameter sharding across all ranks |
| `auto_wrap_policy` | `lambda m: m in model.blocks` | Each DiT/T5 block becomes a separate FSDP unit |
| `param_dtype` | `torch.bfloat16` | Forward pass precision |
| `reduce_dtype` | `torch.float32` | Gradient reduction precision |
| `buffer_dtype` | `torch.float32` | Buffer precision (LayerNorm, etc.) |
| `sync_module_states` | `True` | Ensures all ranks have consistent initial parameters |

**Auto-Wrap Policy:** The lambda function `lambda m: m in model.blocks` [fsdp.py:27]() wraps each transformer block as a separate FSDP unit. This enables fine-grained control over parameter sharding.

### Memory Cleanup

The `free_model()` function [fsdp.py:37-43]() properly deallocates FSDP-wrapped models:

```python
def free_model(model):
    for m in model.modules():
        if isinstance(m, FSDP):
            _free_storage(m._handle.flat_param.data)
    del model
    gc.collect()
    torch.cuda.empty_cache()
```

This ensures that flattened parameters are released before garbage collection.

**Sources:** [wan/distributed/fsdp.py:1-44]()

---

## Context Parallelism (Ulysses and Ring)

### Overview

Context parallelism distributes the sequence dimension across GPUs, enabling generation of longer videos than fit in a single GPU's memory. Wan-Alpha uses the xFuser library's implementation.

```mermaid
graph TB
    subgraph "Sequence Splitting"
        SEQ["Full Sequence<br/>Length S"]
        SPLIT["torch.chunk()<br/>[xdit_context_parallel.py:160-162]"]
        RANK0_SEQ["Rank 0 Chunk<br/>Length S/world_size"]
        RANK1_SEQ["Rank 1 Chunk<br/>Length S/world_size"]
        RANKN_SEQ["Rank N Chunk<br/>Length S/world_size"]
    end
    
    subgraph "Processing"
        ATTN["xFuserLongContextAttention<br/>[xdit_context_parallel.py:213-218]"]
        ROPE["rope_apply()<br/>with sequence sharding<br/>[xdit_context_parallel.py:28-65]"]
    end
    
    subgraph "Gathering"
        GATHER["get_sp_group().all_gather()<br/>[xdit_context_parallel.py:176]"]
        FULL_OUT["Full Output<br/>Length S"]
    end
    
    SEQ --> SPLIT
    SPLIT --> RANK0_SEQ
    SPLIT --> RANK1_SEQ
    SPLIT --> RANKN_SEQ
    
    RANK0_SEQ --> ROPE
    RANK1_SEQ --> ROPE
    RANKN_SEQ --> ROPE
    
    ROPE --> ATTN
    ATTN --> GATHER
    GATHER --> FULL_OUT
```

### Initialization

Context parallelism requires explicit initialization via xFuser [generate_dora_lightx2v.py:292-303]():

```python
from xfuser.core.distributed import (
    init_distributed_environment,
    initialize_model_parallel,
)
init_distributed_environment(rank=dist.get_rank(), world_size=dist.get_world_size())
initialize_model_parallel(
    sequence_parallel_degree=dist.get_world_size(),
    ring_degree=args.ring_size,
    ulysses_degree=args.ulysses_size,
)
```

**Validation:** The head count must be divisible by `ulysses_size` [generate_dora_lightx2v.py:307]():

```python
assert cfg.num_heads % args.ulysses_size == 0, f"`{cfg.num_heads=}` cannot be divided evenly by `{args.ulysses_size=}`."
```

### DiT Forward Pass with Context Parallelism

The `usp_dit_forward()` function [xdit_context_parallel.py:93-180]() implements context-parallel DiT inference:

**Sequence Chunking:**
```python
# Context Parallel
x = torch.chunk(
    x, get_sequence_parallel_world_size(),
    dim=1)[get_sequence_parallel_rank()]
```
[xdit_context_parallel.py:160-162]()

Each rank processes only its assigned chunk of the sequence.

**Processing:** Each DiT block processes its local chunk with rotary position embeddings applied per-rank [xdit_context_parallel.py:169-170]().

**Gathering:** After all blocks complete, sequences are gathered:
```python
x = get_sp_group().all_gather(x, dim=1)
```
[xdit_context_parallel.py:176]()

### RoPE with Sequence Parallelism

The `rope_apply()` function [xdit_context_parallel.py:28-65]() applies rotary position embeddings with sequence sharding:

**Frequency Padding:**
```python
freqs_i = pad_freqs(freqs_i, s * sp_size)
s_per_rank = s
freqs_i_rank = freqs_i[(sp_rank * s_per_rank):((sp_rank + 1) * s_per_rank), :, :]
```
[xdit_context_parallel.py:56-59]()

This ensures each rank gets the correct positional embeddings for its sequence chunk.

### Attention with Context Parallelism

The `usp_attn_forward()` function [xdit_context_parallel.py:183-226]() implements context-parallel attention:

```python
x = xFuserLongContextAttention()(
    None,
    query=half(q),
    key=half(k),
    value=half(v),
    window_size=self.window_size)
```
[xdit_context_parallel.py:213-218]()

The xFuser library handles communication between ranks to compute attention across the full sequence.

**Sources:** [wan/distributed/xdit_context_parallel.py:1-227](), [generate_dora_lightx2v.py:290-308]()

---

## Communication and Synchronization

### NCCL Backend

NCCL (NVIDIA Collective Communications Library) provides optimized GPU-to-GPU communication [generate_dora_lightx2v.py:277-281]():

```python
dist.init_process_group(
    backend="nccl",
    init_method="env://",
    rank=rank,
    world_size=world_size)
```

**Environment Variable Configuration:**
- `MASTER_ADDR`: Master node address (default: localhost)
- `MASTER_PORT`: Communication port (e.g., 29501)
- `RANK`: Global rank of current process
- `WORLD_SIZE`: Total number of processes
- `LOCAL_RANK`: GPU index on current node

### Seed Broadcasting

To ensure all ranks generate the same content, the seed is broadcast from rank 0 [generate_dora_lightx2v.py:312-315]():

```python
if dist.is_initialized():
    base_seed = [args.base_seed] if rank == 0 else [None]
    dist.broadcast_object_list(base_seed, src=0)
    args.base_seed = base_seed[0]
```

This prevents race conditions where different ranks might generate different random numbers.

### Rank-0 I/O Pattern

Only rank 0 performs file I/O to prevent duplicate writes and race conditions [generate_dora_lightx2v.py:364-388]():

```python
if rank == 0:
    formatted_time = datetime.now().strftime("%Y%m%d_%H%M%S")
    # ... create output files ...
    save_video(f"{args.output_dir}/{formatted_time}/checkerboard.mp4", video_checkerboard)
    # ... create ZIP archive ...
```

**Sources:** [generate_dora_lightx2v.py:265-315](), [generate_dora_lightx2v.py:364-388]()

---

## Distributed Execution Configuration

### Command-Line Arguments

The following table lists all distributed-related CLI arguments:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--ulysses_size` | `int` | `1` | Number of GPUs for Ulysses sequence parallelism |
| `--ring_size` | `int` | `1` | Number of GPUs for Ring Attention |
| `--t5_fsdp` | `flag` | `False` | Enable FSDP for T5 text encoder |
| `--dit_fsdp` | `flag` | `False` | Enable FSDP for DiT model |
| `--t5_cpu` | `flag` | `False` | Place T5 model on CPU (reduces GPU memory) |
| `--offload_model` | `bool` | Auto | Offload models to CPU between forward passes |

**Sources:** [generate_dora_lightx2v.py:82-105]()

### Example Configurations

#### Single GPU (No Distribution)
```bash
python generate_dora_lightx2v.py \
    --ckpt_dir /path/to/checkpoints \
    --prompt "..." \
    --offload_model True
```

#### 8 GPUs with T5 FSDP
```bash
torchrun --nproc_per_node=8 --master_port=29501 \
    generate_dora_lightx2v.py \
    --ckpt_dir /path/to/checkpoints \
    --t5_fsdp \
    --prompt "..."
```

#### 8 GPUs with Full Parallelism
```bash
torchrun --nproc_per_node=8 --master_port=29501 \
    generate_dora_lightx2v.py \
    --ckpt_dir /path/to/checkpoints \
    --t5_fsdp \
    --dit_fsdp \
    --ulysses_size 8 \
    --prompt "..."
```

#### Multi-Node Setup (2 nodes, 8 GPUs each)
```bash
# Node 0
torchrun --nnodes=2 --nproc_per_node=8 --node_rank=0 \
    --master_addr=<node0_ip> --master_port=29501 \
    generate_dora_lightx2v.py --t5_fsdp --dit_fsdp --ulysses_size 16 ...

# Node 1
torchrun --nnodes=2 --nproc_per_node=8 --node_rank=1 \
    --master_addr=<node0_ip> --master_port=29501 \
    generate_dora_lightx2v.py --t5_fsdp --dit_fsdp --ulysses_size 16 ...
```

**Sources:** [generate_dora_lightx2v.py:48-193]()

---

## Validation and Constraints

### Distributed Environment Validation

The code enforces several constraints on distributed configurations:

```mermaid
flowchart TD
    CHECK1{{"world_size > 1?"}}
    CHECK2{{"t5_fsdp or dit_fsdp?"}}
    CHECK3{{"ulysses_size > 1<br/>or ring_size > 1?"}}
    CHECK4{{"ulysses_size * ring_size<br/>== world_size?"}}
    CHECK5{{"num_heads %<br/>ulysses_size == 0?"}}
    
    ERROR1["AssertionError:<br/>FSDP requires distributed<br/>[generate_dora_lightx2v.py:283-285]"]
    ERROR2["AssertionError:<br/>Context parallel requires distributed<br/>[generate_dora_lightx2v.py:286-288]"]
    ERROR3["AssertionError:<br/>Product must equal world_size<br/>[generate_dora_lightx2v.py:291]"]
    ERROR4["AssertionError:<br/>num_heads not divisible by ulysses_size<br/>[generate_dora_lightx2v.py:307]"]
    
    OK["Configuration Valid"]
    
    CHECK1 -->|"No"| CHECK2
    CHECK2 -->|"Yes"| ERROR1
    CHECK2 -->|"No"| CHECK3
    CHECK3 -->|"Yes"| ERROR2
    CHECK3 -->|"No"| OK
    
    CHECK1 -->|"Yes"| CHECK4
    CHECK4 -->|"No"| ERROR3
    CHECK4 -->|"Yes"| CHECK5
    CHECK5 -->|"No"| ERROR4
    CHECK5 -->|"Yes"| OK
```

**Validation Rules:**

1. **FSDP requires distributed environment:** Cannot use `--t5_fsdp` or `--dit_fsdp` with single GPU [generate_dora_lightx2v.py:283-285]()

2. **Context parallelism requires distributed:** Cannot use `--ulysses_size > 1` or `--ring_size > 1` with single GPU [generate_dora_lightx2v.py:286-288]()

3. **Product constraint:** `ulysses_size * ring_size` must equal `world_size` [generate_dora_lightx2v.py:291]()

4. **Head divisibility:** Model's `num_heads` must be evenly divisible by `ulysses_size` [generate_dora_lightx2v.py:307]()

**Sources:** [generate_dora_lightx2v.py:275-308]()

---

## Logging and Debugging

### Rank-Specific Logging

Logging is configured differently for rank 0 vs. other ranks [generate_dora_lightx2v.py:196-205]():

```python
def _init_logging(rank):
    if rank == 0:
        logging.basicConfig(
            level=logging.INFO,
            format="[%(asctime)s] %(levelname)s: %(message)s",
            handlers=[logging.StreamHandler(stream=sys.stdout)])
    else:
        logging.basicConfig(level=logging.ERROR)
```

**Rationale:** Only rank 0 outputs INFO-level logs to prevent log spam from all ranks. Other ranks only output ERROR-level messages.

### Key Logging Points

| Location | Message | Purpose |
|----------|---------|---------|
| [generate_dora_lightx2v.py:273-274]() | `offload_model` auto-detection | Shows memory optimization strategy |
| [generate_dora_lightx2v.py:309-310]() | Args and config | Debugging configuration |
| [generate_dora_lightx2v.py:318]() | "Creating Wan-Alpha pipeline" | Model initialization start |
| [generate_dora_lightx2v.py:340-341]() | "Generating video..." | Generation start |
| [generate_dora_lightx2v.py:350]() | Input prompt | Shows actual prompt being processed |
| [generate_dora_lightx2v.py:372]() | Save path | Confirms output location |

**Sources:** [generate_dora_lightx2v.py:196-392]()

---

## Advanced Topics

### xFuser Integration

Wan-Alpha integrates with the xFuser library for context parallelism. The integration points are:

1. **Environment Initialization:** [generate_dora_lightx2v.py:292-303]()
2. **Attention Implementation:** [xdit_context_parallel.py:183-226]()
3. **Sequence Distribution:** [xdit_context_parallel.py:160-162]()
4. **Sequence Gathering:** [xdit_context_parallel.py:176]()

### Custom RoPE Implementation

The `rope_apply()` function [xdit_context_parallel.py:28-65]() implements a custom rotary position embedding that:
- Splits frequencies for 3D grid (frame, height, width)
- Pads frequencies to match distributed sequence length
- Applies per-rank slicing for sequence parallelism
- Uses complex number arithmetic for efficient rotation

### VACE Context Handling

For image-to-video (VACE) models, context parallelism is applied to vision-conditioned features [xdit_context_parallel.py:68-90]():

```python
def usp_dit_forward_vace(self, x, vace_context, seq_len, kwargs):
    c = [self.vace_patch_embedding(u.unsqueeze(0)) for u in vace_context]
    c = [u.flatten(2).transpose(1, 2) for u in c]
    # ...
    c = torch.chunk(
        c, get_sequence_parallel_world_size(),
        dim=1)[get_sequence_parallel_rank()]
```

**Sources:** [wan/distributed/xdit_context_parallel.py:1-227]()

---

## Related Pages

- For T5 and DiT model architecture details, see [Base Models](#7.1)
- For VAE memory management, see [Memory Optimization](#9.3)
- For FSDP usage in training scenarios, see [Custom LoRA Training](#11.1)
- For multi-GPU CLI usage examples, see [Distributed Execution](#4.2)

---

