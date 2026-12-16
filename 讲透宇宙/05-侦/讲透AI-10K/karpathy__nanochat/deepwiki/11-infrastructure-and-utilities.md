<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/nanochat · page 11 Infrastructure and Utilities · fetched 2026-11-19 -->

# Infrastructure and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/checkpoint_manager.py](nanochat/checkpoint_manager.py)
- [nanochat/common.py](nanochat/common.py)
- [scripts/infer_bench.py](scripts/infer_bench.py)

</details>



## Purpose and Scope

This document covers the core infrastructure components that support the nanochat training and inference pipelines. These utilities handle checkpoint persistence, distributed computing setup, device detection, logging, file downloads, and dependency management. They provide the foundation upon which the training and serving systems operate.

For details on how training utilizes these systems, see [Base Model Pretraining](#3). For model architecture details that are persisted via checkpoints, see [Model Architecture](#4). For deployment infrastructure that consumes checkpoints, see [Inference and Deployment](#10).

---

## Checkpoint Management System

The checkpoint management system in `nanochat/checkpoint_manager.py` provides a unified interface for saving and loading model states, optimizer states, and training metadata. It handles backward compatibility, model reconstruction, and distributed checkpoint sharding across DDP ranks.

### Architecture and File Organization

The checkpoint system uses a hierarchy starting from the base directory (defaulting to `~/.cache/nanochat`) [nanochat/common.py:71-80](). It separates base training from SFT [nanochat/checkpoint_manager.py:165-173]() and organizes by model depth (the "complexity dial") [nanochat/checkpoint_manager.py:118-135]().

**Checkpoint Directory Structure**
```mermaid
graph TB
    subgraph "Storage Hierarchy"
        BASE_DIR["get_base_dir() -> ~/.cache/nanochat/"]
        
        BASE_CKPTS["base_checkpoints/<br/>(pretraining)"]
        SFT_CKPTS["chatsft_checkpoints/<br/>(supervised fine-tuning)"]
        
        MODEL_TAG["model_tag/<br/>e.g., d12, d24, d26"]
        
        MODEL_FILE["model_XXXXXX.pt<br/>(state_dict)"]
        META_FILE["meta_XXXXXX.json<br/>(GPTConfig + meta)"]
        OPTIM_FILE["optim_XXXXXX_rankN.pt<br/>(per-rank shards)"]
    end
    
    subgraph "Code Entities"
        SAVE_FN["save_checkpoint()"]
        LOAD_FN["load_checkpoint()"]
        BUILD["build_model()"]
    end
    
    BASE_DIR --> BASE_CKPTS
    BASE_DIR --> SFT_CKPTS
    
    BASE_CKPTS --> MODEL_TAG
    SFT_CKPTS --> MODEL_TAG
    
    MODEL_TAG --> MODEL_FILE
    MODEL_TAG --> META_FILE
    MODEL_TAG --> OPTIM_FILE
    
    SAVE_FN --> MODEL_FILE
    SAVE_FN --> META_FILE
    SAVE_FN --> OPTIM_FILE
    
    MODEL_FILE --> LOAD_FN
    META_FILE --> LOAD_FN
    OPTIM_FILE --> LOAD_FN
    
    LOAD_FN --> BUILD
```

Sources: [nanochat/checkpoint_manager.py:41-180](), [nanochat/common.py:71-80]()

### Checkpoint Components

| Component | File Pattern | Saved By | Contents |
|-----------|-------------|----------|----------|
| **Model Weights** | `model_{step:06d}.pt` | Rank 0 [nanochat/checkpoint_manager.py:42-47]() | Full `state_dict()` |
| **Metadata** | `meta_{step:06d}.json` | Rank 0 [nanochat/checkpoint_manager.py:49-52]() | `GPTConfig` kwargs and training stats |
| **Optimizer State** | `optim_{step:06d}_rank{N}.pt` | All Ranks [nanochat/checkpoint_manager.py:54-58]() | Sharded states (Muon/AdamW) |

**Design Rationale:**
- **Rank-Aware Saving**: Only rank 0 saves the model and metadata to avoid redundant I/O, while every rank saves its own optimizer shard because distributed optimizers shard parameters across the world size [nanochat/checkpoint_manager.py:54-58]().
- **JSON Metadata**: Stores `model_config` to allow model reconstruction without hardcoded parameters [nanochat/checkpoint_manager.py:94-97]().

Sources: [nanochat/checkpoint_manager.py:41-73]()

### Model Building and Compatibility

The `build_model` function reconstructs a `GPT` instance from a checkpoint, applying patches for backward compatibility [nanochat/checkpoint_manager.py:76-114]().

**Model Reconstruction Flow**
```mermaid
graph TD
    START["build_model()"] --> LOAD["load_checkpoint()"]
    LOAD --> BF16_CHECK{"Device is CPU/MPS?"}
    BF16_CHECK -->|Yes| TO_FP32["Cast BF16 to FP32"]
    BF16_CHECK -->|No| STRIP_COMPILE["Strip '_orig_mod.' prefix"]
    TO_FP32 --> STRIP_COMPILE
    STRIP_COMPILE --> PATCH_CFG["_patch_missing_config_keys()"]
    PATCH_CFG --> PATCH_VAL["_patch_missing_keys()"]
    PATCH_VAL --> META_INIT["Init GPT on 'meta' device"]
    META_INIT --> LOAD_DICT["model.load_state_dict(assign=True)"]
```

**Backward Compatibility Patches:**
- **Config Patches**: Adds `window_pattern="L"` if missing from older checkpoints [nanochat/checkpoint_manager.py:22-28]().
- **Parameter Patches**: Defaults `resid_lambdas` to 1.0 and `x0_lambdas` to 0.0 if not present in the saved state [nanochat/checkpoint_manager.py:29-40]().

For more details on rank-aware saving and patching, see [Checkpoint Management](#11.1).

Sources: [nanochat/checkpoint_manager.py:22-40](), [nanochat/checkpoint_manager.py:76-114]()

---

## Common Utilities and Device Management

The `nanochat/common.py` module provides the foundational environment setup for both single-device and distributed (DDP) execution.

### Device and Precision Management

The system uses a `COMPUTE_DTYPE` system to manage numerical precision across different hardware [nanochat/common.py:13-32]().

| Feature | Logic |
|---------|-------|
| **Device Detection** | Priority: CUDA > MPS > CPU [nanochat/common.py:163-172]() |
| **Compute Dtype** | Defaults to `bfloat16` on Ampere+ (SM 80+), otherwise `float32` [nanochat/common.py:17-31]() |
| **TF32** | Enabled for CUDA matmuls in `compute_init` [nanochat/common.py:182-183]() |

### Distributed Initialization (`compute_init`)

`compute_init` handles the boilerplate for setting up `torch.distributed` and environment-wide settings [nanochat/common.py:174-191]().

**Key Utilities:**
- **`print0`**: A wrapper that only prints on rank 0 to prevent log flooding in DDP [nanochat/common.py:118-121]().
- **`get_peak_flops`**: A lookup table for various GPU architectures (H100, A100, RTX 4090, etc.) used to calculate Model FLOPs Utilization (MFU) [nanochat/common.py:204-258]().
- **`download_file_with_lock`**: Uses `FileLock` to ensure only one rank downloads a file (like the tokenizer or dataset) while others wait [nanochat/common.py:82-116]().
- **`DummyWandb`**: A null-object pattern implementation for logging when Weights & Biases is disabled [nanochat/common.py:263-271]().

For details on `COMPUTE_DTYPE` and `get_peak_flops`, see [Common Utilities and Device Management](#11.2).

Sources: [nanochat/common.py:13-32](), [nanochat/common.py:82-116](), [nanochat/common.py:118-121](), [nanochat/common.py:174-191](), [nanochat/common.py:204-258](), [nanochat/common.py:263-271]()

---

## Performance and Bandwidth Analysis

The infrastructure includes tools for analyzing model efficiency beyond training metrics. `scripts/infer_bench.py` measures the hardware-level performance of trained checkpoints.

### Inference Benchmarking

The benchmarking tool sweeps over batch sizes to trace the tradeoff between latency and throughput [scripts/infer_bench.py:9-17](). It calculates:
- **Weight Bytes**: Memory footprint of parameters [scripts/infer_bench.py:51-53]().
- **MBU (Model Bandwidth Utilization)**: Measures achieved bytes/sec relative to peak theoretical bandwidth [scripts/infer_bench.py:15-17]().
- **TTFT (Time To First Token)**: Latency for the initial prefill phase [scripts/infer_bench.py:61-69]().

**Hardware Analysis Entities**
```mermaid
graph LR
    subgraph "Hardware Metrics"
        BW["get_peak_bandwidth()"]
        FLOPS["get_peak_flops()"]
    end
    
    subgraph "Architecture Costs"
        W_BYTES["weight_bytes()"]
        KV_STORE["kv_bytes_per_token()"]
        KV_READ["kv_read_bytes()"]
    end
    
    subgraph "Efficiency Metrics"
        MBU["MBU = achieved_BW / peak_BW"]
        MFU["MFU = achieved_FLOPS / peak_FLOPS"]
    end
    
    BW --> MBU
    W_BYTES --> MBU
    KV_READ --> MBU
    
    FLOPS --> MFU
```

Sources: [scripts/infer_bench.py:42-53](), [scripts/infer_bench.py:127-139](), [nanochat/common.py:204-258]()

---

## Dependency Management with uv

Nanochat utilizes `uv` for high-performance dependency management and reproducible environments via `pyproject.toml`.

### Environment Configuration
The project defines specific dependency groups and sources to handle the complexity of PyTorch hardware variants [pyproject.toml:37-60]().

- **CPU vs GPU**: Handles standard PyTorch vs CUDA-optimized builds via environment-specific extras (`cpu` vs `gpu`) [pyproject.toml:53-60]().
- **Custom Indices**: Points to `pytorch-cpu` and `pytorch-cu128` URLs for hardware-specific wheels [pyproject.toml:43-51]().
- **Conflict Resolution**: Explicitly prevents concurrent installation of `cpu` and `gpu` extras [pyproject.toml:64-69]().

**Natural Language to Code Entity Space: uv Configuration**
```mermaid
graph LR
    subgraph "pyproject.toml"
        DEP["dependencies"] --> TORCH["torch==2.9.1"]
        SOURCES["tool.uv.sources"] --> CU128["pytorch-cu128"]
        SOURCES --> CPU["pytorch-cpu"]
        INDEX["tool.uv.index"] --> CU_URL["download.pytorch.org/whl/cu128"]
        INDEX --> CPU_URL["download.pytorch.org/whl/cpu"]
        OPT["project.optional-dependencies"] --> GPU_EXTRA["gpu"]
        OPT --> CPU_EXTRA["cpu"]
    end
```

For details on the `pyproject.toml` structure and conflict resolution, see [Dependency Management with uv](#11.3).

Sources: [pyproject.toml:7-17](), [pyproject.toml:37-69]()

---

