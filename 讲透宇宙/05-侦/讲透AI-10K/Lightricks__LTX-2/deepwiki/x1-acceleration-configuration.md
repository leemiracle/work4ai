<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Acceleration Configuration · fetched 2026-11-19 -->

# Acceleration Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py](packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py)

</details>



## Purpose and Scope

The `AccelerationConfig` section controls hardware acceleration and memory optimization settings for training. This configuration determines precision modes, quantization strategies, and memory-efficient loading options that directly impact GPU VRAM usage and training speed.

For general training parameters like learning rate and batch size, see [Optimization Configuration](#5.3.4). For model loading paths and training mode, see [Model Configuration](#5.3.1).

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:15-15](), [packages/ltx-trainer/docs/configuration-reference.md:212-230]()

## Configuration Parameters

The `AccelerationConfig` class provides primary controls for hardware acceleration:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mixed_precision_mode` | `str` | `"bf16"` | Precision mode: `"no"` (fp32), `"fp16"` (half), or `"bf16"` (bfloat16) |
| `quantization` | `str \| None` | `null` | Model quantization: `"int8-quanto"`, `"int4-quanto"`, `"int2-quanto"`, `"fp8-quanto"`, `"fp8uz-quanto"`, or `null` |
| `load_text_encoder_in_8bit` | `bool` | `false` | Whether to load Gemma text encoder in 8-bit precision |

Example configuration:

```yaml
acceleration:
  mixed_precision_mode: "bf16"
  quantization: "int8-quanto"
  load_text_encoder_in_8bit: true
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:212-230](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:10-16]()

## Acceleration Configuration Architecture

```mermaid
graph TB
    subgraph "AccelerationConfig"
        MixedPrecision["mixed_precision_mode<br/>(fp32/fp16/bf16)"]
        Quantization["quantization<br/>(int8/int4/int2/fp8)"]
        TextEnc8bit["load_text_encoder_in_8bit<br/>(bool)"]
    end
    
    subgraph "Impact on Components"
        Transformer["LTX-2 Transformer<br/>(transformer_blocks)"]
        TextEncoder["GemmaTextEncoder<br/>(text_encoder)"]
        Optimizer["AdamW/AdamW8bit<br/>(optimizer)"]
        GradAccum["Gradient Accumulation<br/>(activations)"]
    end
    
    subgraph "Memory Benefits"
        VRAM["GPU VRAM Usage"]
        Speed["Training Speed"]
    end
    
    MixedPrecision -->|"reduces activation<br/>and gradient memory"| GradAccum
    MixedPrecision -->|"affects compute speed"| Speed
    
    Quantization -->|"reduces model<br/>weight memory"| Transformer
    Quantization -->|"faster on GPU"| Speed
    
    TextEnc8bit -->|"reduces text encoder<br/>memory by ~50%"| TextEncoder
    
    Transformer -->|"25-30GB → 12-15GB"| VRAM
    TextEncoder -->|"~5GB → ~2.5GB"| VRAM
    GradAccum -->|"fp32 → bf16 = ~50%"| VRAM
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:212-230](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107]()

## Mixed Precision Training

The `mixed_precision_mode` parameter controls the floating-point precision used during training. This affects activations, gradients, and intermediate computations.

### Available Precision Modes

| Mode | Description | VRAM Impact | Compatibility |
|------|-------------|-------------|---------------|
| `"no"` | Full fp32 precision | Baseline (highest) | All GPUs |
| `"fp16"` | Half precision (16-bit float) | ~50% reduction | Most GPUs with fp16 support |
| `"bf16"` | Bfloat16 (16-bit brain float) | ~50% reduction | Modern GPUs (Ampere+, H100) |

### Recommended Settings

- **Modern GPUs (RTX 3090+, A100, H100):** Use `"bf16"` - better numerical stability than fp16.
- **Older GPUs:** Use `"fp16"` if `"bf16"` is not supported.
- **Debugging or numerical issues:** Use `"no"` for full precision.

Mixed precision training is handled by HuggingFace Accelerate and does not require code changes. The setting is passed to the `Accelerator` initialization.

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:218-228]()

## Model Quantization

The `quantization` parameter enables reduced-precision weight storage using the `optimum-quanto` library. Quantization reduces the memory footprint of the base transformer model while maintaining acceptable training quality.

### Quantization Options

```mermaid
graph LR
    subgraph "Quantization Methods"
        INT8["int8-quanto<br/>8-bit integers"]
        INT4["int4-quanto<br/>4-bit integers"]
        INT2["int2-quanto<br/>2-bit integers"]
        FP8["fp8-quanto<br/>8-bit float (E4M3)"]
        FP8UZ["fp8uz-quanto<br/>8-bit float (E4M3FNUZ)"]
    end
    
    subgraph "Trade-offs"
        Memory["Memory Savings"]
        Quality["Training Quality"]
        Speed["Computation Speed"]
    end
    
    INT8 -->|"~50% savings"| Memory
    INT4 -->|"~75% savings"| Memory
    INT2 -->|"~87.5% savings"| Memory
    FP8 -->|"~50% savings"| Memory
    
    INT8 -->|"excellent"| Quality
    INT4 -->|"good"| Quality
    INT2 -->|"fair"| Quality
    FP8 -->|"excellent"| Quality
    
    INT8 -->|"fast on GPU"| Speed
    INT4 -->|"fast on GPU"| Speed
    INT2 -->|"slower"| Speed
    FP8 -->|"fastest (H100)"| Speed
```

### Quantization Implementation

The `quantize_model` function in [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107]() implements a block-by-block quantization strategy for memory efficiency:

1. **Block-by-block quantization:** Each `transformer_block` is moved to GPU, quantized, frozen, then moved back to CPU [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-149]().
2. **GPU-accelerated:** Quantization operations run on GPU for speed [packages/ltx-trainer/src/ltx_trainer/quantization.py:144-144]().
3. **Module exclusion:** Critical modules are excluded from quantization to maintain quality [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-49]().

### Excluded Module Patterns

The following module patterns are excluded from quantization via `EXCLUDE_PATTERNS` [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]():

| Pattern | Reason for Exclusion |
|---------|----------------------|
| `patchify_proj`, `audio_patchify_proj` | Input projection layers |
| `proj_out`, `audio_proj_out` | Output projection layers |
| `*adaln*`, `time_proj`, `timestep_embedder*` | Timestep embedding layers (require strict bfloat16 input) |
| `caption_projection*`, `audio_caption_projection*` | Caption/text projection layers |
| `*norm*` | Normalization layers (standard exclusion) |

Additionally, `SKIP_ROOT_MODULES` defines top-level modules that are skipped entirely during the block-by-block process to prevent errors when `quantize()` is called directly on sub-modules [packages/ltx-trainer/src/ltx_trainer/quantization.py:43-49]().

```mermaid
graph TB
    Model["LTX-2 Model"]
    
    subgraph "Quantized Components"
        TransformerBlocks["transformer_blocks<br/>(30 blocks)"]
        VideoAttn["Video Attention<br/>(attn1, attn2)"]
        AudioAttn["Audio Attention<br/>(audio_attn1, audio_attn2)"]
        CrossModal["Cross-modal Attention<br/>(audio_to_video_attn,<br/>video_to_audio_attn)"]
        FF["Feed-forward Networks<br/>(ff, audio_ff)"]
    end
    
    subgraph "Excluded Components"
        PatchifyProj["patchify_proj<br/>audio_patchify_proj"]
        ProjOut["proj_out<br/>audio_proj_out"]
        TimeEmbed["timestep_embedder<br/>adaln modules"]
        CaptionProj["caption_projection"]
        Norms["Normalization layers"]
    end
    
    Model --> TransformerBlocks
    Model --> PatchifyProj
    Model --> ProjOut
    Model --> TimeEmbed
    Model --> CaptionProj
    
    TransformerBlocks --> VideoAttn
    TransformerBlocks --> AudioAttn
    TransformerBlocks --> CrossModal
    TransformerBlocks --> FF
    TransformerBlocks --> Norms
    
    VideoAttn -.quantized.-> Quantized["Reduced Memory"]
    AudioAttn -.quantized.-> Quantized
    CrossModal -.quantized.-> Quantized
    FF -.quantized.-> Quantized
    
    PatchifyProj -.full precision.-> FullPrecision["Critical Path<br/>Maintained"]
    ProjOut -.full precision.-> FullPrecision
    TimeEmbed -.full precision.-> FullPrecision
    CaptionProj -.full precision.-> FullPrecision
    Norms -.full precision.-> FullPrecision
```

### Block-by-Block Quantization Process

The `_quantize_blockwise` function [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-169]() implements the following workflow:

```mermaid
sequenceDiagram
    participant CPU as CPU Memory
    participant GPU as GPU Memory
    participant Block as Transformer Block
    participant Quanto as optimum-quanto
    
    Note over CPU,GPU: Initial state: All blocks on CPU
    
    loop For each transformer_block
        CPU->>GPU: Move block to GPU (block.to)
        Note over GPU: Block in original dtype (bf16/fp32)
        
        GPU->>Quanto: quantize(block, weights=qint8)
        Note over Quanto: Quantize on GPU (fast)
        
        Quanto->>GPU: Return quantized block
        GPU->>Quanto: freeze(block)
        Note over Quanto: Freeze quantized weights
        
        GPU->>CPU: Move quantized block back to CPU
        Note over CPU: Block now in quantized format
    end
    
    Note over CPU: Quantize remaining modules (embeddings, etc.)
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-169]()

## 8-bit Text Encoder

The `load_text_encoder_in_8bit` parameter loads the Gemma text encoder using `bitsandbytes` 8-bit quantization. This is independent of the base model quantization setting.

### Implementation and Rationale

Quantizing the Gemma backbone to `LLM.int8()` roughly halves the VRAM it occupies [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:5-7](). This is critical because the encoder competes with the transformer and optimizer state for GPU memory [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:7-7]().

The encoder is built first via `ltx-core`'s normal loading path on CPU (to avoid VRAM peaks) and then quantized in-place [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:8-15]().

### Quantization Logic

The function `quantize_gemma_to_8bit` [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:57-96]() performs the conversion:
1. **Device Selection:** Defaults to the process's `LOCAL_RANK` to avoid collisions in multi-GPU setups [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:45-54]().
2. **Layer Replacement:** Recursively replaces `torch.nn.Linear` layers with `bitsandbytes.nn.Linear8bitLt` [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:99-113]().
3. **Outlier Threshold:** Uses an outlier threshold of `6.0` (matching `LLM.int8()` defaults), keeping high-activation columns in fp16 [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:33-36]().
4. **Full Precision Exclusion:** The `lm_head` is kept in full precision to maintain logit quality [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:38-42]().

```mermaid
graph TD
    subgraph "Gemma 8-bit Loading"
        Start["load_text_encoder"] --> Build["LTX-Core Builder<br/>(CPU)"]
        Build --> QCheck{"load_in_8bit?"}
        QCheck -->|Yes| Quantize["quantize_gemma_to_8bit"]
        Quantize --> Replace["_replace_linear_with_8bit"]
        Replace --> To8Bit["_to_8bit_linear"]
        To8Bit --> Move["Move to GPU<br/>(Lazy Quantization)"]
    end

    subgraph "Code Entities"
        LTXGemmaTextEncoder["LTXGemmaTextEncoder"]
        Linear8bitLt["bnb.nn.Linear8bitLt"]
        Int8Params["bnb.nn.Int8Params"]
    end

    Replace -- "Iterates over" --> LTXGemmaTextEncoder
    To8Bit -- "Creates" --> Linear8bitLt
    To8Bit -- "Wraps weights in" --> Int8Params
```

### Memory Savings

| Component | Full Precision | 8-bit | Savings |
|-----------|----------------|-------|---------|
| Gemma-3-12b-it text encoder | ~5 GB VRAM | ~2.5 GB VRAM | ~50% |

The text encoder is frozen during training, so 8-bit loading does not affect gradient computations or LoRA training quality.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:1-145](), [packages/ltx-trainer/docs/configuration-reference.md:228-230]()

## Memory Impact Comparison

The following table shows approximate VRAM usage for different acceleration configurations when training LTX-2 with LoRA (rank 32):

| Configuration | Transformer | Text Encoder | Optimizer | Total VRAM | Notes |
|---------------|-------------|--------------|-----------|------------|-------|
| **Default (no optimization)** | 25-30 GB | 5 GB | 8-10 GB | **38-45 GB** | Requires high-end GPUs |
| **bf16 only** | 25-30 GB | 5 GB | 4-5 GB | **34-40 GB** | Mixed precision reduces gradients |
| **bf16 + int8 quantization** | 12-15 GB | 5 GB | 4-5 GB | **21-25 GB** | ~50% model size reduction |
| **Low VRAM (bf16 + int8 + 8bit text encoder + adamw8bit)** | 12-15 GB | 2.5 GB | 1-1.5 GB | **15-19 GB** | Fits on RTX 5090 (32GB) |

### Low VRAM Configuration Example

The `t2v_lora_low_vram.yaml` demonstrates a complete setup [packages/ltx-trainer/docs/configuration-reference.md:42-42]():

```yaml
acceleration:
  mixed_precision_mode: "bf16"      # 50% reduction in activations/gradients
  quantization: "int8-quanto"        # 50% reduction in model weights
  load_text_encoder_in_8bit: true    # 50% reduction in text encoder

optimization:
  optimizer_type: "adamw8bit"        # 75% reduction in optimizer states
  enable_gradient_checkpointing: true # Trade speed for memory
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:42-42](), [packages/ltx-trainer/docs/configuration-reference.md:212-230]()

## Quantization Type Selection Guide

```mermaid
flowchart TD
    Start["Choose Quantization"]
    
    Start --> Q1{"VRAM constraint?"}
    
    Q1 -->|"40GB+"| None["quantization: null<br/>(no quantization)"]
    Q1 -->|"32-40GB"| Q2{"Training quality priority?"}
    Q1 -->|"<32GB"| Q3{"GPU generation?"}
    
    Q2 -->|"Highest quality"| INT8["quantization: int8-quanto<br/>(recommended)"]
    Q2 -->|"More aggressive"| INT4["quantization: int4-quanto"]
    
    Q3 -->|"H100 / Hopper+"| FP8["quantization: fp8-quanto<br/>(best on H100)"]
    Q3 -->|"Ampere / older"| INT4
    
    None --> Result1["Best: No degradation<br/>VRAM: Highest"]
    INT8 --> Result2["Best: Minimal degradation<br/>VRAM: ~50% reduction"]
    INT4 --> Result3["Good: Some degradation<br/>VRAM: ~75% reduction"]
    FP8 --> Result4["Best: Minimal degradation<br/>VRAM: ~50% reduction<br/>Speed: Fastest on H100"]
```

### Recommendations by Use Case

| Use Case | Recommended Setting | Reasoning |
|----------|-------------------|-----------|
| **High-quality fine-tuning** | `null` or `"int8-quanto"` | Maximize training quality |
| **Memory-constrained (32GB)** | `"int8-quanto"` | Good quality/memory balance |
| **Extreme memory constraints** | `"int4-quanto"` | Aggressive memory savings |
| **H100 GPUs** | `"fp8-quanto"` | Hardware-accelerated FP8 |
| **Debugging / baseline** | `null` | Full precision for verification |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/quantization.py:10-16](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:171-195]()

## Quantization Options Type Mapping

The `_get_quanto_dtype` function [packages/ltx-trainer/src/ltx_trainer/quantization.py:171-195]() maps configuration strings to `optimum-quanto` data types:

| Config String | Quanto Type | Description |
|---------------|-------------|-------------|
| `"int2-quanto"` | `qint2` | 2-bit integer quantization |
| `"int4-quanto"` | `qint4` | 4-bit integer quantization |
| `"int8-quanto"` | `qint8` | 8-bit integer quantization |
| `"fp8-quanto"` | `qfloat8` | 8-bit float (E4M3FN format) |
| `"fp8uz-quanto"` | `qfloat8_e4m3fnuz` | 8-bit float (E4M3FNUZ format, for specific hardware) |

### FP8 Platform Restrictions

FP8 quantization is not supported on Apple MPS devices. The implementation raises a `ValueError` if FP8 is requested on MPS [packages/ltx-trainer/src/ltx_trainer/quantization.py:188-189]():

```python
if torch.backends.mps.is_available():
    raise ValueError("FP8 quantization is not supported on MPS devices. Use int2, int4, or int8 instead.")
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/quantization.py:171-195]()

## Integration with Training System

The acceleration configuration integrates with the broader training system through the following components:

```mermaid
graph TB
    subgraph "Configuration"
        AccelConfig["AccelerationConfig"]
        OptimConfig["OptimizationConfig"]
        ModelConfig["ModelConfig"]
    end
    
    subgraph "Training Components"
        Trainer["LtxvTrainer"]
        Accelerator["HF Accelerate"]
        ModelLoader["Model Loading"]
    end
    
    subgraph "Runtime Effects"
        Precision["Mixed Precision<br/>(Accelerate)"]
        Quantization["Model Quantization<br/>(quantize_model)"]
        TextEnc8bit["Text Encoder 8-bit<br/>(quantize_gemma_to_8bit)"]
    end
    
    AccelConfig -->|"mixed_precision_mode"| Accelerator
    AccelConfig -->|"quantization"| ModelLoader
    AccelConfig -->|"load_text_encoder_in_8bit"| ModelLoader
    
    OptimConfig -->|"enable_gradient_checkpointing"| ModelLoader
    OptimConfig -->|"optimizer_type"| Trainer
    
    Accelerator --> Precision
    ModelLoader --> Quantization
    ModelLoader --> TextEnc8bit
    
    Trainer -->|"uses"| Accelerator
    Trainer -->|"loads models via"| ModelLoader
    
    Precision -.reduces.-> VRAM1["Activation VRAM"]
    Quantization -.reduces.-> VRAM2["Model VRAM"]
    TextEnc8bit -.reduces.-> VRAM3["Text Encoder VRAM"]
```

The `AccelerationConfig` is consumed during trainer initialization, where:
1. `mixed_precision_mode` is passed to the HuggingFace `Accelerator`.
2. `quantization` is applied to the transformer model after loading via `quantize_model()` [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107]().
3. `load_text_encoder_in_8bit` triggers `quantize_gemma_to_8bit()` after the encoder is built on CPU [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:57-60]().

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:212-230](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107](), [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:57-96]()

## Configuration Validation and Constraints

When configuring acceleration settings, consider these constraints:

### Precision and Quantization Compatibility

| Mixed Precision | Compatible Quantization | Notes |
|-----------------|------------------------|-------|
| `"bf16"` | All | Recommended for modern GPUs |
| `"fp16"` | All | May have numerical instability with some quantization |
| `"no"` | All | Highest memory usage |

### Hardware Requirements

- **FP8 quantization:** Requires Hopper architecture (H100) for optimal performance; not supported on MPS [packages/ltx-trainer/src/ltx_trainer/quantization.py:188-189]().
- **INT4/INT2 quantization:** May be slower on older GPU architectures.
- **8-bit Text Encoder:** Requires `bitsandbytes` and a CUDA device; does not work on CPU [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:71-86]().

### Performance Considerations

**Quantization overhead:**
- Block-by-block quantization adds 1-2 minutes to startup time as it moves each block to GPU and back [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-149]().
- Quantized inference may be 5-10% slower than full precision.
- Memory savings typically outweigh speed overhead for large models.

**Mixed precision impact:**
- `bf16`: Minimal quality impact, ~2x speed improvement.
- `fp16`: May require loss scaling for numerical stability.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:188-189](), [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:82-86]()

---

