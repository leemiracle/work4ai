<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Low VRAM Configuration · fetched 2026-11-19 -->

# Low VRAM Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



## Purpose and Scope

This page documents the memory-optimized training setup for LTX-2 models, specifically focusing on the `t2v_lora_low_vram.yaml` configuration. This setup is designed for GPUs with approximately 32GB of VRAM (such as the RTX 5090 or high-end workstation cards) and utilizes a stack of optimization techniques including quantization, 8-bit optimizers, and gradient checkpointing to enable training of the 19B+ parameter model on consumer-grade hardware.

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:42-42](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-70]()

---

## Optimization Stack Overview

The low VRAM configuration achieves its memory footprint by combining multiple reduction strategies. These strategies target the three primary consumers of VRAM during training: model weights, optimizer states, and activations.

### Stacked Optimizations and Memory Impact

```mermaid
graph TB
    subgraph "Memory Budget: 32GB Target"
        Total["Total Available VRAM<br/>(e.g., RTX 5090)"]
    end
    
    subgraph "Optimization Layers"
        Opt1["8-bit AdamW<br/>optimizer_type: adamw8bit"]
        Opt2["Quantization<br/>quantization: int8-quanto"]
        Opt3["LoRA Rank<br/>lora.rank: 16-32"]
        Opt4["Gradient Checkpointing<br/>enable_gradient_checkpointing: true"]
        Opt5["8-bit Text Encoder<br/>load_text_encoder_in_8bit: true"]
    end
    
    subgraph "Memory Reduction Effect"
        Reduction1["Optimizer state: ~75% reduction<br/>8-bit vs 32-bit states"]
        Reduction2["Model weights: ~50-75% reduction<br/>FP16 to INT8/INT4"]
        Reduction3["Trainable params: Lower overhead<br/>Reduced rank adapters"]
        Reduction4["Activations: Temporal trade-off<br/>Recompute during backward pass"]
        Reduction5["Text encoder: ~50% reduction<br/>Gemma in 8-bit"]
    end
    
    Total --> Opt1
    Total --> Opt2
    Total --> Opt3
    Total --> Opt4
    Total --> Opt5
    
    Opt1 --> Reduction1
    Opt2 --> Reduction2
    Opt3 --> Reduction3
    Opt4 --> Reduction4
    Opt5 --> Reduction5
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:14-15](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-70]()

---

## Configuration Implementation

The configuration parameters map directly to Pydantic models within the `ltx-trainer` package. When `t2v_lora_low_vram.yaml` is loaded, it populates the `LtxTrainerConfig` [packages/ltx-trainer/src/ltx_trainer/config.py:8-21]() which orchestrates the setup of the `LtxvTrainer` [packages/ltx-trainer/src/ltx_trainer/trainer.py:95-120]().

### Configuration Section Mapping

```mermaid
graph LR
    subgraph "YAML Configuration (t2v_lora_low_vram.yaml)"
        YModel["model:<br/>training_mode: lora"]
        YLora["lora:<br/>rank: 16"]
        YOpt["optimization:<br/>optimizer_type: adamw8bit<br/>enable_gradient_checkpointing: true"]
        YAccel["acceleration:<br/>quantization: int8-quanto<br/>load_text_encoder_in_8bit: true"]
    end
    
    subgraph "Code Entity Space (config.py)"
        PModel["ModelConfig"]
        PLora["LoraConfig"]
        POpt["OptimizationConfig"]
        PAccel["AccelerationConfig"]
    end

    subgraph "Implementation (quantization.py / trainer.py)"
        Quant["quantize_model()"]
        Optim["AdamW8bit"]
        GradCheck["torch.utils.checkpoint"]
    end
    
    YModel --> PModel
    YLora --> PLora
    YOpt --> POpt
    YAccel --> PAccel
    
    PAccel -- "triggers" --> Quant
    POpt -- "selects" --> Optim
    POpt -- "enables" --> GradCheck
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:8-21](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-57](), [packages/ltx-trainer/src/ltx_trainer/config.py:8-21]()

---

## Key Optimization Components

### 1. Model Quantization
The trainer uses `optimum-quanto` to compress the transformer weights. In the low VRAM config, `int8-quanto` is typically used. The implementation performs "block-by-block" quantization to avoid peak VRAM spikes during the quantization process itself.

*   **Function:** `quantize_model` [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-70]()
*   **Behavior:** It detects if the model has `transformer_blocks` and calls `_quantize_blockwise` [packages/ltx-trainer/src/ltx_trainer/quantization.py:90-97](). This moves one `transformer_block` to the GPU at a time, quantizes it, freezes the weights, and moves it back to CPU before processing the next block [packages/ltx-trainer/src/ltx_trainer/quantization.py:139-151]().
*   **Exclusions:** Critical layers like `patchify_proj`, `adaln` (timestep embeddings), and normalization layers are defined in `EXCLUDE_PATTERNS` and `SKIP_ROOT_MODULES` to maintain numerical stability [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-49]().
*   **Dtype Mapping:** The `_get_quanto_dtype` function maps string identifiers like `int8-quanto` or `fp8-quanto` to the internal types used by the engine [packages/ltx-trainer/src/ltx_trainer/quantization.py:171-195]().

### 2. 8-bit Optimizer
The configuration specifies `optimizer_type: "adamw8bit"`. This reduces the memory required for the first and second moments of the Adam optimizer from 32-bit to 8-bit. This is critical because for a 19B model, 32-bit optimizer states alone can consume over 150GB of memory. The trainer silences `bitsandbytes` casting warnings to keep logs clean [packages/ltx-trainer/src/ltx_trainer/trainer.py:59-62]().

### 3. Gradient Checkpointing
Enabled via `enable_gradient_checkpointing: true`. This technique discards intermediate activations during the forward pass and recomputes them during the backward pass, significantly reducing the memory required for storing activations at the cost of approximately 30% slower training speed.

### 4. Text Encoder Optimization
The Gemma text encoder is a significant memory consumer (approx 24GB in BF16). The config uses `load_text_encoder_in_8bit: true` to load the encoder in 8-bit precision, reducing its footprint on the GPU during the validation and embedding processing phases [packages/ltx-trainer/src/ltx_trainer/trainer.py:117-118]().

---

## Trade-offs and Limitations

While the low VRAM configuration enables training on 32GB hardware, it involves several trade-offs:

| Feature | Low VRAM Impact | Trade-off |
| :--- | :--- | :--- |
| **Training Speed** | Slower | Gradient checkpointing and block-by-block quantization overhead increase step time and initialization time. |
| **Precision** | Reduced | INT8 quantization and 8-bit optimizers may lead to slightly slower convergence or lower fine-grained quality compared to BF16 full-rank. |
| **Batch Size** | Restricted | Usually limited to `batch_size: 1`. Users must use `gradient_accumulation_steps` to achieve higher effective batch sizes [packages/ltx-trainer/docs/configuration-reference.md:143-150](). |
| **Resolution** | Restricted | High-resolution or high-frame-count videos may still OOM. Recommended to start with lower resolution buckets. |

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:99-103](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:116-124]()

---

## Usage

To use the low VRAM configuration, specify the pre-configured YAML file when launching the training script:

```bash
uv run python scripts/train.py configs/t2v_lora_low_vram.yaml
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:42-42]()

---

