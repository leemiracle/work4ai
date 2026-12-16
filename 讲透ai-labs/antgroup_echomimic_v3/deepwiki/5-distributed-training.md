<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic_v3 · page 5 Distributed Training · fetched 2026-11-19 -->

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dist/__init__.py](src/dist/__init__.py)
- [src/dist/fsdp.py](src/dist/fsdp.py)
- [src/dist/wan_xfuser.py](src/dist/wan_xfuser.py)

</details>



This document covers the distributed training capabilities of EchoMimicV3, including multi-GPU setup, model sharding strategies, and sequence parallelism optimizations for efficient training and inference on large-scale hardware. The system supports both FSDP (Fully Sharded Data Parallel) for model parameter distribution and advanced sequence parallelism techniques through xFuser/pai_fuser integration.

For information about inference optimization techniques like TeaCache, see [Optimization Techniques](#5.2). For general multi-GPU setup instructions, see [Multi-GPU Setup](#5.1).

## Distributed Training Architecture

EchoMimicV3 implements a multi-layered distributed training system that combines model parallelism and data parallelism strategies to handle the 1.3B parameter model efficiently across multiple GPUs.

### Distributed Training Stack

```mermaid
graph TB
    subgraph "Application Layer"
        WAN["WanTransformer3D"]
        VAE["AutoencoderKLWan"]
        PIPELINE["WanFunInpaintAudioPipeline"]
    end
    
    subgraph "Distributed Framework Layer"
        FSDP_MODULE["shard_model()"]
        XFUSER_MODULE["xFuserLongContextAttention"]
        PARALLEL_VAE["parallel_magvit_vae"]
    end
    
    subgraph "Parallelism Strategies"
        FSDP_SHARD["FSDP Model Sharding"]
        SEQ_PAR["Sequence Parallelism"]
        RING_PAR["Ring Parallelism"]
        ULYSSES_PAR["Ulysses Parallelism"]
    end
    
    subgraph "Infrastructure Layer"
        PAI_FUSER["pai_fuser"]
        XFUSER["xfuser"]
        TORCH_DIST["torch.distributed"]
        NCCL["NCCL Backend"]
    end
    
    WAN --> FSDP_MODULE
    VAE --> PARALLEL_VAE
    PIPELINE --> XFUSER_MODULE
    
    FSDP_MODULE --> FSDP_SHARD
    XFUSER_MODULE --> SEQ_PAR
    XFUSER_MODULE --> RING_PAR
    XFUSER_MODULE --> ULYSSES_PAR
    
    FSDP_SHARD --> TORCH_DIST
    SEQ_PAR --> PAI_FUSER
    SEQ_PAR --> XFUSER
    RING_PAR --> PAI_FUSER
    ULYSSES_PAR --> PAI_FUSER
    
    TORCH_DIST --> NCCL
    PAI_FUSER --> NCCL
    XFUSER --> NCCL
```

Sources: [src/dist/__init__.py:1-63](), [src/dist/fsdp.py:1-42](), [src/dist/wan_xfuser.py:1-105]()

## FSDP Model Sharding

The system uses PyTorch's Fully Sharded Data Parallel (FSDP) to distribute model parameters across multiple GPUs, reducing memory requirements per device while maintaining training efficiency.

### FSDP Configuration

```mermaid
graph LR
    subgraph "Model Sharding Process"
        MODEL["Original Model"]
        WRAP_POLICY["lambda_auto_wrap_policy"]
        MIXED_PRECISION["MixedPrecision Config"]
        SHARDED_MODEL["FSDP Wrapped Model"]
    end
    
    subgraph "Sharding Strategy"
        FULL_SHARD["FULL_SHARD"]
        SHARD_GRAD_OP["SHARD_GRAD_OP"]
        NO_SHARD["NO_SHARD"]
    end
    
    subgraph "Precision Settings"
        PARAM_DTYPE["param_dtype: bfloat16"]
        REDUCE_DTYPE["reduce_dtype: float32"]
        BUFFER_DTYPE["buffer_dtype: float32"]
    end
    
    MODEL --> WRAP_POLICY
    WRAP_POLICY --> MIXED_PRECISION
    MIXED_PRECISION --> SHARDED_MODEL
    
    FULL_SHARD --> SHARDED_MODEL
    
    PARAM_DTYPE --> MIXED_PRECISION
    REDUCE_DTYPE --> MIXED_PRECISION
    BUFFER_DTYPE --> MIXED_PRECISION
```

The `shard_model` function in [src/dist/fsdp.py:12-34]() configures FSDP with the following key parameters:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `param_dtype` | `torch.bfloat16` | Model parameter precision |
| `reduce_dtype` | `torch.float32` | Gradient reduction precision |
| `buffer_dtype` | `torch.float32` | Buffer precision |
| `sharding_strategy` | `FULL_SHARD` | How parameters are distributed |
| `auto_wrap_policy` | `lambda_auto_wrap_policy` | Which modules to wrap |

The auto-wrap policy specifically targets `model.blocks` for wrapping, ensuring that transformer blocks are individually sharded across devices.

Sources: [src/dist/fsdp.py:12-34]()

## Sequence Parallelism Integration

EchoMimicV3 integrates with xFuser and pai_fuser libraries to enable advanced sequence parallelism for handling long video sequences that exceed single GPU memory capacity.

### xFuser Integration Architecture

```mermaid
graph TB
    subgraph "Sequence Parallelism Setup"
        INIT_DIST["init_distributed_environment()"]
        INIT_MODEL_PAR["initialize_model_parallel()"]
        SET_DEVICES["set_multi_gpus_devices()"]
    end
    
    subgraph "Parallelism Degrees"
        RING_DEGREE["ring_degree"]
        ULYSSES_DEGREE["ulysses_degree"]
        SEQ_PAR_DEGREE["sequence_parallel_degree"]
    end
    
    subgraph "Distributed Groups"
        SP_GROUP["get_sp_group()"]
        WORLD_GROUP["get_world_group()"]
        SP_RANK["get_sequence_parallel_rank()"]
        SP_WORLD_SIZE["get_sequence_parallel_world_size()"]
    end
    
    subgraph "Long Context Attention"
        LONG_CTX_ATTN["xFuserLongContextAttention"]
        ROPE_APPLY["rope_apply()"]
        USP_ATTN["usp_attn_forward()"]
    end
    
    SET_DEVICES --> INIT_DIST
    INIT_DIST --> INIT_MODEL_PAR
    
    RING_DEGREE --> INIT_MODEL_PAR
    ULYSSES_DEGREE --> INIT_MODEL_PAR
    SEQ_PAR_DEGREE --> INIT_MODEL_PAR
    
    INIT_MODEL_PAR --> SP_GROUP
    INIT_MODEL_PAR --> WORLD_GROUP
    
    SP_GROUP --> LONG_CTX_ATTN
    SP_RANK --> ROPE_APPLY
    SP_WORLD_SIZE --> ROPE_APPLY
    
    ROPE_APPLY --> USP_ATTN
    LONG_CTX_ATTN --> USP_ATTN
```

The system supports two main parallelism strategies:

1. **Ring Parallelism**: Distributes sequence chunks across GPUs in a ring topology
2. **Ulysses Parallelism**: Splits attention heads across multiple GPUs

Sources: [src/dist/__init__.py:43-62](), [src/dist/wan_xfuser.py:62-105]()

## Multi-GPU Device Configuration

The `set_multi_gpus_devices` function handles the initialization of distributed training environments with specific parallelism degrees.

### Device Setup Process

```mermaid
flowchart TD
    START["set_multi_gpus_devices(ulysses_degree, ring_degree)"]
    
    CHECK_PARALLEL{"ulysses_degree > 1 OR ring_degree > 1?"}
    
    CHECK_XFUSER{"get_sp_group is None?"}
    RAISE_ERROR["Raise RuntimeError: xfuser not installed"]
    
    INIT_PROCESS_GROUP["dist.init_process_group('nccl')"]
    VALIDATE_WORLD_SIZE["Validate: world_size == ring_degree * ulysses_degree"]
    
    INIT_DISTRIBUTED["init_distributed_environment(rank, world_size)"]
    INIT_MODEL_PARALLEL["initialize_model_parallel(...)"]
    
    SET_CUDA_DEVICE["device = torch.device(f'cuda:{local_rank}')"]
    SET_DEFAULT_DEVICE["device = 'cuda'"]
    
    RETURN_DEVICE["return device"]
    
    START --> CHECK_PARALLEL
    CHECK_PARALLEL -->|Yes| CHECK_XFUSER
    CHECK_PARALLEL -->|No| SET_DEFAULT_DEVICE
    
    CHECK_XFUSER -->|Yes| RAISE_ERROR
    CHECK_XFUSER -->|No| INIT_PROCESS_GROUP
    
    INIT_PROCESS_GROUP --> VALIDATE_WORLD_SIZE
    VALIDATE_WORLD_SIZE --> INIT_DISTRIBUTED
    INIT_DISTRIBUTED --> INIT_MODEL_PARALLEL
    INIT_MODEL_PARALLEL --> SET_CUDA_DEVICE
    
    SET_CUDA_DEVICE --> RETURN_DEVICE
    SET_DEFAULT_DEVICE --> RETURN_DEVICE
```

The function performs the following validation:
- Ensures `world_size == ring_degree * ulysses_degree`
- Verifies xFuser is installed when parallelism is enabled
- Sets up NCCL backend for GPU communication

Sources: [src/dist/__init__.py:43-62]()

## RoPE (Rotary Position Embedding) in Distributed Context

The system implements custom RoPE application optimized for sequence parallelism, handling position embeddings across distributed sequence chunks.

### Distributed RoPE Implementation

The `rope_apply` function in [src/dist/wan_xfuser.py:22-60]() implements RoPE with sequence parallelism awareness:

```mermaid
graph LR
    subgraph "Input Processing"
        INPUT_X["x: [B, L, N, C]"]
        GRID_SIZES["grid_sizes: [B, 3]"]
        FREQS["freqs: [M, C//2]"]
    end
    
    subgraph "Sequence Parallelism"
        SP_SIZE["get_sequence_parallel_world_size()"]
        SP_RANK["get_sequence_parallel_rank()"]
        PAD_FREQS["pad_freqs(freqs, s * sp_size)"]
    end
    
    subgraph "RoPE Application"
        SPLIT_FREQS["freqs.split([...], dim=1)"]
        VIEW_COMPLEX["torch.view_as_complex(x_i)"]
        APPLY_ROPE["x_i * freqs_i_rank"]
        VIEW_REAL["torch.view_as_real(...)"]
    end
    
    INPUT_X --> VIEW_COMPLEX
    GRID_SIZES --> SPLIT_FREQS
    FREQS --> PAD_FREQS
    
    SP_SIZE --> PAD_FREQS
    SP_RANK --> APPLY_ROPE
    PAD_FREQS --> APPLY_ROPE
    
    SPLIT_FREQS --> APPLY_ROPE
    VIEW_COMPLEX --> APPLY_ROPE
    APPLY_ROPE --> VIEW_REAL
```

Key features of the distributed RoPE implementation:
- Pads frequency tensors to accommodate sequence parallelism
- Calculates rank-specific frequency slices for each GPU
- Maintains position embedding consistency across distributed sequences

Sources: [src/dist/wan_xfuser.py:22-60]()

## Memory Management and Cleanup

The FSDP implementation includes memory management utilities for efficient cleanup of distributed models.

### Model Memory Cleanup

The `free_model` function in [src/dist/fsdp.py:36-42]() performs comprehensive cleanup:

1. **FSDP Handle Cleanup**: Frees storage for FSDP flat parameters
2. **Model Deletion**: Removes model references
3. **Garbage Collection**: Triggers Python garbage collection
4. **CUDA Cache Clear**: Empties CUDA memory cache

```python
# Example cleanup process
for m in model.modules():
    if isinstance(m, FSDP):
        _free_storage(m._handle.flat_param.data)
del model
gc.collect()
torch.cuda.empty_cache()
```

Sources: [src/dist/fsdp.py:36-42]()

## Fallback Mechanisms

The distributed training system includes robust fallback mechanisms when xFuser dependencies are unavailable:

### Library Import Fallback

```mermaid
graph TD
    TRY_PAI_FUSER["try: import pai_fuser"]
    TRY_XFUSER["except: try import xfuser"]
    SET_NONE["except: set functions to None"]
    
    PARALLEL_MAGVIT_TRY["try: from pai_fuser.core import parallel_magvit_vae"]
    PARALLEL_MAGVIT_FALLBACK["except: define dummy decorator"]
    
    TRY_PAI_FUSER --> TRY_XFUSER
    TRY_XFUSER --> SET_NONE
    
    TRY_PAI_FUSER --> PARALLEL_MAGVIT_TRY
    PARALLEL_MAGVIT_TRY --> PARALLEL_MAGVIT_FALLBACK
```

When xFuser libraries are unavailable, the system gracefully degrades:
- Sets distributed functions to `None`
- Provides dummy implementations for decorators
- Allows single-GPU operation without distributed features

Sources: [src/dist/__init__.py:6-41]()

---

