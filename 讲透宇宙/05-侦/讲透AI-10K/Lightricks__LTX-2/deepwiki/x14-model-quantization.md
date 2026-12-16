<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Model Quantization · fetched 2026-11-19 -->

# Model Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



## Purpose and Scope

This document details the model quantization system in the LTX-Trainer package, which reduces memory consumption during training by converting model weights from their original precision (typically `bfloat16` or `float32`) to lower-precision representations. Quantization is a critical component of the memory optimization strategy that enables training large-parameter models on GPUs with limited VRAM.

The system primarily leverages `optimum-quanto` for the transformer backbone and `bitsandbytes` for 8-bit text encoder loading. For broader memory optimization strategies including optimizer selection and gradient checkpointing, see [Memory Management Strategies](5.6.3).

## Quantization Overview

The LTX-Trainer quantization system provides specialized utilities for both the main transformer model and the text encoder. The transformer implementation is located in [packages/ltx-trainer/src/ltx_trainer/quantization.py:1-195](), while text encoder utilities are integrated into the model loading pipeline in `LtxvTrainer` [packages/ltx-trainer/src/ltx_trainer/trainer.py:111-118]().

Key features include:
- **Five quantization precision options**: INT2, INT4, INT8, FP8, and FP8uz for the transformer [packages/ltx-trainer/src/ltx_trainer/quantization.py:10-16]().
- **8-bit Text Encoder Loading**: Optional loading of the Gemma text encoder in 8-bit to save VRAM during validation and embedding caching [packages/ltx-trainer/src/ltx_trainer/trainer.py:117-118]().
- **Memory-efficient block-by-block quantization**: Processes large transformers incrementally on GPU to avoid peak VRAM spikes during the conversion process [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-151]().
- **Selective module exclusion**: Preserves full precision for critical layers like AdaLN and projections to maintain generation quality [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]().

**Sources**: [packages/ltx-trainer/src/ltx_trainer/quantization.py:1-195](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:95-120]()

## Supported Quantization Types

### Transformer Quantization Options

The system supports five quantization precisions defined as a `Literal` type in `QuantizationOptions` [packages/ltx-trainer/src/ltx_trainer/quantization.py:10-16]():

| Precision Option | `quanto` dtype | Memory Reduction | Platform Support | Typical Use Case |
|-----------------|--------------|------------------|------------------|------------------|
| `int2-quanto` | `qint2` | ~87.5% | All | Experimental, extreme memory constraints |
| `int4-quanto` | `qint4` | ~75% | All | Aggressive compression, acceptable quality loss |
| `int8-quanto` | `qint8` | ~50% | All | Standard choice, minimal quality impact |
| `fp8-quanto` | `qfloat8` | ~50% | CUDA only | Modern GPUs (H100/L40), preserves dynamic range |
| `fp8uz-quanto` | `qfloat8_e4m3fnuz` | ~50% | CUDA only | Alternative FP8 format |

**Platform Restrictions**: FP8 quantization (both variants) is not supported on MPS (Apple Silicon) devices and will raise a `ValueError` if attempted [packages/ltx-trainer/src/ltx_trainer/quantization.py:188-193]().

**Sources**: [packages/ltx-trainer/src/ltx_trainer/quantization.py:10-16](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:171-195]()

### 8-bit Text Encoder Loading

For the text encoder, the system allows loading in 8-bit precision via the `AccelerationConfig`. This is specifically utilized by the `ValidationRunner` when caching prompt embeddings and generating validation samples [packages/ltx-trainer/src/ltx_trainer/trainer.py:111-118](). This reduction is crucial when the text encoder (e.g., Gemma-12B) must coexist in VRAM with the transformer and VAE during validation steps.

**Sources**: [packages/ltx-trainer/src/ltx_trainer/trainer.py:111-118](), [packages/ltx-trainer/docs/configuration-reference.md:15-17]()

## Implementation Architecture

### Entry Point: `quantize_model()` Function

The primary interface for transformer quantization is the `quantize_model()` function [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-57]().

**Behavior**:
1. Maps the `precision` string to a `quanto` dtype via `_get_quanto_dtype()` [packages/ltx-trainer/src/ltx_trainer/quantization.py:78-78]().
2. Remembers the model's original device to restore it after the quantization process [packages/ltx-trainer/src/ltx_trainer/quantization.py:87-87]().
3. Checks for the presence of `transformer_blocks` to determine the efficiency strategy:
   - If present: Uses memory-efficient `_quantize_blockwise()` to avoid loading the full model into VRAM [packages/ltx-trainer/src/ltx_trainer/quantization.py:92-97]().
   - If absent: Quantizes the entire model at once on the target device [packages/ltx-trainer/src/ltx_trainer/quantization.py:100-102]().

**Sources**: [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107]()

### Quantization Strategy Decision Tree

```mermaid
graph TB
    Entry["quantize_model() called"]
    
    CheckBlocks{"model has<br/>transformer_blocks?"}
    
    Blockwise["_quantize_blockwise()<br/>Iterate through blocks<br/>GPU quantize + CPU offload"]
    
    Fullmodel["Full Model Quantization<br/>model.to(device)<br/>quantize(model, ...)<br/>freeze(model)"]
    
    Restore["model.to(original_device)"]
    Return["Return quantized model"]
    
    Entry --> CheckBlocks
    CheckBlocks -->|"Yes<br/>(LTX-2 transformer)"| Blockwise
    CheckBlocks -->|"No<br/>(VAE, upsampler)"| Fullmodel
    
    Blockwise --> Restore
    Fullmodel --> Restore
    Restore --> Return
```

**Sources**: [packages/ltx-trainer/src/ltx_trainer/quantization.py:89-106]()

## Block-by-Block Quantization Strategy

For models with `transformer_blocks` (like the LTX-2 transformer), the implementation uses `_quantize_blockwise()` to minimize peak VRAM usage during the conversion [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-115]().

**Algorithm**:
1. **Move block to GPU**: Moves a single transformer block to the target device (usually CUDA) with its original dtype [packages/ltx-trainer/src/ltx_trainer/quantization.py:141-141]().
2. **Quantize and Freeze**: Calls `optimum.quanto.quantize` followed by `freeze` on that specific block [packages/ltx-trainer/src/ltx_trainer/quantization.py:144-145]().
3. **Offload to CPU**: Moves the now-quantized block back to CPU memory (`non_blocking=True`) to free VRAM for the next block [packages/ltx-trainer/src/ltx_trainer/quantization.py:148-148]().
4. **Remaining Modules**: Iterates through `model.named_children()`, skipping the already processed `transformer_blocks` and any modules explicitly in `SKIP_ROOT_MODULES` [packages/ltx-trainer/src/ltx_trainer/quantization.py:156-162]().

**Sources**: [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-169]()

### Block-by-Block Process Diagram

```mermaid
graph TB
    subgraph "Preparation"
        Init["Store original_dtype<br/>Get transformer_blocks list"]
        Progress["Initialize rich.progress.Progress<br/>total = len(transformer_blocks)"]
    end
    
    subgraph "Block Iteration Loop"
        ForBlock["For each block in<br/>transformer_blocks"]
        
        ToGPU["block.to(device, dtype=original_dtype)<br/>Move block to GPU"]
        
        Quant["optimum.quanto.quantize(block,<br/>weights=weight_quant,<br/>activations=activations_quant,<br/>exclude=EXCLUDE_PATTERNS)"]
        
        Freeze["optimum.quanto.freeze(block)<br/>Convert to optimized format"]
        
        ToCPU["block.to('cpu')<br/>Free GPU memory"]
    end
    
    subgraph "Remaining Modules"
        Remaining["For each module in<br/>model.named_children()"]
        
        CheckSkip{"name in<br/>SKIP_ROOT_MODULES?"}
        
        Skip["Skip quantization"]
        
        QuantMod["module.to(device)<br/>quantize(module, ...)<br/>freeze(module)<br/>module.to('cpu')"]
    end
    
    Init --> Progress
    Progress --> ForBlock
    
    ForBlock --> ToGPU
    ToGPU --> Quant
    Quant --> Freeze
    Freeze --> ToCPU
    
    ToCPU -.->|"Next block"| ForBlock
    ToCPU -->|"All blocks done"| Remaining
    
    Remaining --> CheckSkip
    CheckSkip -->|"Yes"| Skip
    CheckSkip -->|"No"| QuantMod
```

**Sources**: [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-169]()

## Module Exclusion Patterns

### Why Exclude Modules?

Certain model components are preserved in full precision to maintain quality or ensure compatibility with specialized kernels that require `bfloat16` inputs.

#### 1. `EXCLUDE_PATTERNS` (Glob Patterns)

Used by `quanto`'s `exclude` parameter to identify sub-modules within blocks or the model that should remain unquantized [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]():

| Pattern | Reason |
|---------|--------|
| `"*adaln*"` | Timestep conditioning layers (Adaptive Layer Norm) |
| `"patchify_proj"` | Input video projection |
| `"audio_patchify_proj"` | Input audio projection |
| `"proj_out"` | Output video projection |
| `"audio_proj_out"` | Output audio projection |
| `"time_proj"` | Sinusoidal timestep embedding |
| `"timestep_embedder*"` | Timestep embedding layers |
| `"caption_projection*"` | Text conditioning projections |
| `"*norm*"` | Normalization layers (Standard practice to keep in FP32/BF16) |

#### 2. `SKIP_ROOT_MODULES` (Exact Matches)

These are used specifically in `_quantize_blockwise` to avoid calling `quantize()` on top-level modules where `quanto`'s exclusion patterns might fail due to the direct module call context [packages/ltx-trainer/src/ltx_trainer/quantization.py:43-49]():

```python
SKIP_ROOT_MODULES = {
    "patchify_proj",
    "audio_patchify_proj",
    "proj_out",
    "audio_proj_out",
    "audio_caption_projection",
}
```

**Sources**: [packages/ltx-trainer/src/ltx_trainer/quantization.py:18-49](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:156-162]()

## Interaction with Training

### LoRA Adapters
Quantization is applied to the base model weights before LoRA adapters are injected via PEFT [packages/ltx-trainer/src/ltx_trainer/trainer.py:49-49](). When weights are frozen via `optimum.quanto.freeze()`, they are converted into a specialized low-precision representation [packages/ltx-trainer/src/ltx_trainer/quantization.py:145-145](). LoRA layers then track the gradients of the low-rank updates while the base weights remain in their quantized, frozen state. Target modules for LoRA typically include attention components like `to_q`, `to_k`, `to_v`, and `to_out.0` [packages/ltx-trainer/docs/configuration-reference.md:136-141]().

### Activation Quantization
If `quantize_activations` is set to `True` in the `quantize_model` call, the system quantizes intermediate activation tensors to the same precision as the weights [packages/ltx-trainer/src/ltx_trainer/quantization.py:80-84](). This provides additional VRAM savings during the forward pass of training at the cost of potential accuracy degradation.

**Sources**: [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:17-19](), [packages/ltx-trainer/docs/configuration-reference.md:132-141]()

---

