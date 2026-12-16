<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Memory Management Strategies · fetched 2026-11-19 -->

# Memory Management Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This page documents memory management techniques used during training to minimize GPU VRAM usage beyond model-level optimizations. These strategies focus on runtime memory behavior: reducing optimizer state memory, trading compute for memory via checkpointing, and explicitly freeing GPU resources between training phases.

For model-level quantization strategies (INT8, INT4, FP8) using `optimum-quanto`, see [Model Quantization](#5.6.1). For pre-configured stacked optimizations targeting specific hardware, see [Low VRAM Configuration](#5.6.2).

---

## Memory Management in Training Lifecycle

The `LtxvTrainer` implements several memory management strategies throughout the training lifecycle. These strategies operate at different phases and target different memory consumers.

### Training Lifecycle Memory Flow

Title: Memory Management throughout LtxvTrainer lifecycle
```mermaid
graph TB
    subgraph "Initialization Phase"
        LoadTE["Load Text Encoder<br/>(Gemma 12B)"]
        CacheEmb["Cache Validation Embeddings<br/>_load_text_encoder_and_cache_embeddings()"]
        UnloadTE["Unload Gemma Model<br/>text_encoder.model = None"]
        LoadModels["Load Transformer + VAEs<br/>_load_models()"]
    end
    
    subgraph "Training Loop"
        TrainStep["Training Step<br/>_training_step()"]
        OptimizerStep["Optimizer Step<br/>AdamW or AdamW8bit"]
        GradAccum["Gradient Accumulation<br/>Multiple forward passes"]
        
        subgraph "Memory Optimizations"
            GradCheckpoint["Gradient Checkpointing<br/>enable_gradient_checkpointing"]
            OptimizerState["8-bit Optimizer State<br/>AdamW8bit"]
        end
    end
    
    subgraph "Validation Phase"
        ZeroGrad["Zero Gradients<br/>optimizer.zero_grad(set_to_none=True)"]
        FreeGPU["Explicit Memory Cleanup<br/>free_gpu_memory()"]
        SampleVideos["Generate Validation Videos<br/>_sample_videos()"]
        Cleanup["Cleanup Context<br/>@free_gpu_memory_context(after=True)"]
    end
    
    LoadTE --> CacheEmb
    CacheEmb --> UnloadTE
    UnloadTE --> LoadModels
    LoadModels --> TrainStep
    
    TrainStep --> GradCheckpoint
    TrainStep --> OptimizerStep
    OptimizerStep --> OptimizerState
    OptimizerStep --> GradAccum
    
    GradAccum --> ZeroGrad
    ZeroGrad --> FreeGPU
    FreeGPU --> SampleVideos
    SampleVideos --> Cleanup
    Cleanup --> TrainStep
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:95-125](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:334-381](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:724-833]()

---

## Gradient Checkpointing

Gradient checkpointing (also called activation checkpointing) trades compute time for memory by not storing intermediate activations during the forward pass. Instead, activations are recomputed on-the-fly during the backward pass when needed for gradient computation.

### Configuration

Enabled via the `optimization.enable_gradient_checkpointing` configuration parameter in `LtxTrainerConfig`.

### Implementation

The trainer enables gradient checkpointing on the transformer model in `_prepare_models_for_training()`. For PEFT-wrapped models (LoRA mode), the method accesses the base model through the `peft` wrapper.

| Configuration | Implementation Location | Code Reference |
|---------------|------------------------|----------------|
| Config parameter | `optimization.enable_gradient_checkpointing` | [packages/ltx-trainer/src/ltx_trainer/config.py:644-644]() |
| Activation | `_prepare_models_for_training()` | [packages/ltx-trainer/src/ltx_trainer/trainer.py:527-533]() |
| Target model | Base transformer (unwrapped if PEFT) | [packages/ltx-trainer/src/ltx_trainer/trainer.py:529-531]() |

The actual checkpointing implementation is in the transformer's `set_gradient_checkpointing()` method, which configures PyTorch's gradient checkpointing for transformer blocks.

### Memory vs Compute Trade-off

Title: Gradient Checkpointing Mechanism
```mermaid
graph LR
    subgraph "Without Gradient Checkpointing"
        FwdFull["Forward Pass<br/>Store all activations"]
        BwdFull["Backward Pass<br/>Use stored activations"]
        FwdFull --> BwdFull
    end
    
    subgraph "With Gradient Checkpointing"
        FwdCheck["Forward Pass<br/>Store only checkpointed layers"]
        BwdCheck["Backward Pass<br/>Recompute intermediate activations"]
        FwdCheck --> BwdCheck
    end
    
    MemFull["High Memory Usage<br/>~2x model size for activations"]
    MemCheck["Low Memory Usage<br/>~0.5x model size for activations"]
    TimeFull["Faster Training<br/>1x compute"]
    TimeCheck["Slower Training<br/>~1.3-1.5x compute"]
    
    FwdFull -.-> MemFull
    FwdFull -.-> TimeFull
    FwdCheck -.-> MemCheck
    FwdCheck -.-> TimeCheck
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:516-548]()

---

## 8-bit Optimizer and Offloading

The trainer supports memory-efficient optimizers and state management to handle large model training on consumer hardware.

### Optimizer Types

The trainer supports two optimizer types via `OptimizationConfig`:

| Optimizer | State Precision | Memory Usage | Implementation |
|-----------|----------------|--------------|----------------|
| `adamw` | FP32 | 2× parameters (momentum + variance) | PyTorch `AdamW` |
| `adamw8bit` | INT8 | ~0.5× parameters (8-bit states) | `bitsandbytes.optim.AdamW8bit` |

### Optimizer State Offloading

To further reduce VRAM, the trainer provides a mechanism to offload optimizer states to CPU memory. This is particularly useful during validation phases or when switching between different training stages.

The `_offloaded_optimizer_state` context manager is used to temporarily move optimizer states (momentum and variance buffers) to CPU:

1. **Capture**: Iterates through `optimizer.state` and moves tensors to CPU.
2. **Execution**: Runs the code block within the context (e.g., validation sampling).
3. **Restore**: Moves tensors back to the original device (GPU).

Title: Optimizer State Management
```mermaid
graph TB
    subgraph "LtxvTrainer Implementation"
        InitOpt["_init_optimizer()"]
        OffloadCtx["_offloaded_optimizer_state()"]
    end

    subgraph "Optimizer Entities"
        Adam8["bitsandbytes.optim.AdamW8bit"]
        Adam32["torch.optim.AdamW"]
        States["optimizer.state[p]"]
    end

    InitOpt --> Adam8
    InitOpt --> Adam32
    OffloadCtx -->|"Iterate & .to('cpu')"| States
    States -->|"Execution Block"| Val["Validation/Checkpointing"]
    Val -->|"Iterate & .to(device)"| States
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:608-628](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:630-651]()

---

## GPU Memory Cleanup Utilities

The trainer implements explicit GPU memory cleanup at strategic points to free unused memory and prevent fragmentation. This is handled by the `gpu_utils` module.

### Memory Cleanup Functions

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `free_gpu_memory()` | Manual cleanup call (GC + Empty Cache) | [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:15-27]() |
| `@free_gpu_memory_context()` | Decorator for automatic cleanup before/after | [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:29-64]() |
| `get_gpu_memory_gb()` | Query current GPU memory usage via nvidia-smi | [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:67-90]() |

### Key Usage Points

**1. Text Encoder Unloading**
After caching validation prompt embeddings, the heavy Gemma model is unloaded to reclaim space for the Transformer. This is achieved by setting model attributes to `None` within a cleanup context.
[packages/ltx-trainer/src/ltx_trainer/trainer.py:334-381]()

**2. Validation Sampling**
Before validation, gradients are zeroed and memory is explicitly freed to accommodate the VAE decoder and other inference-only components.
[packages/ltx-trainer/src/ltx_trainer/trainer.py:724-733]()

The `set_to_none=True` parameter in `zero_grad()` releases gradient tensors completely rather than zeroing them in-place, enabling immediate memory reclamation.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:334-381](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:724-833](), [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:15-64]()

---

## 8-bit Text Encoder Loading

The Gemma text encoder (12B parameters) can be loaded in 8-bit precision to reduce its memory footprint during the initialization phase.

### Memory Flow

Title: Text Encoder Memory Lifecycle
```mermaid
sequenceDiagram
    participant Config as "AccelerationConfig"
    participant Trainer as "LtxvTrainer"
    participant Loader as "load_text_encoder()"
    participant Gemma as "Gemma Model<br/>(12B params)"
    participant Cache as "Cached Embeddings<br/>(CPU tensor)"
    
    Config->>Trainer: load_text_encoder_in_8bit: true
    Trainer->>Loader: Load with 8-bit flag
    Loader->>Gemma: Load in INT8 precision
    Note over Gemma: ~6 GB instead of ~24 GB
    
    Gemma->>Cache: Compute validation embeddings
    Cache->>Cache: Move to CPU
    
    Trainer->>Gemma: Unload model<br/>text_encoder.model = None
    Note over Gemma: Free ~6 GB VRAM
```

### Implementation Details

The text encoder loading is handled in `_load_text_encoder_and_cache_embeddings()`:

1. **Load text encoder** with optional 8-bit quantization [packages/ltx-trainer/src/ltx_trainer/trainer.py:346-354]()
2. **Cache validation embeddings** if prompts are configured [packages/ltx-trainer/src/ltx_trainer/trainer.py:356-373]()
3. **Unload heavy components** while keeping lightweight connectors [packages/ltx-trainer/src/ltx_trainer/trainer.py:375-380]()

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:334-381]()

---

## Memory Usage Patterns

The trainer exhibits distinct memory profiles during different phases.

### Validation Phase Memory Profile

During validation, the trainer temporarily increases memory usage to load the VAE decoder and Vocoder. To accommodate this, it uses the `_offloaded_optimizer_state` context manager to move optimizer buffers to CPU.

Title: Resource Migration for Validation
```mermaid
graph LR
    subgraph "Training Memory State"
        TModel["Transformer<br/>(GPU)"]
        TOptim["Optimizer State<br/>(GPU)"]
    end
    
    subgraph "Cleanup Actions"
        ZeroGrad["Zero Gradients<br/>set_to_none=True"]
        Offload["_offloaded_optimizer_state()<br/>Move to CPU"]
        FreeCache["free_gpu_memory()<br/>Empty cache"]
    end
    
    subgraph "Validation Memory State"
        VModel["Transformer<br/>(GPU)"]
        VAEDec["VAE Decoder<br/>(GPU - temporarily)"]
        VAEEnc["VAE Encoder<br/>(GPU if needed)"]
        AudioVAE["Audio VAE<br/>(GPU if audio enabled)"]
        Vocoder["Vocoder<br/>(GPU if audio enabled)"]
    end
    
    TModel --> ZeroGrad
    TOptim --> Offload
    ZeroGrad --> FreeCache
    Offload --> FreeCache
    FreeCache --> VModel
    FreeCache --> VAEDec
    FreeCache --> VAEEnc
    FreeCache --> AudioVAE
    FreeCache --> Vocoder
```

The VAE components are kept on CPU during training and moved to GPU only during validation [packages/ltx-trainer/src/ltx_trainer/trainer.py:535-538](). After validation completes, the `@free_gpu_memory_context(after=True)` decorator automatically frees this memory.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:516-548](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:724-833](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:630-651]()

---

