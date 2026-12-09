<!-- source: DeepWiki mcp.deepwiki.com · repo intel/auto-round · page 3 Getting Started · fetched 2026-11-28 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [auto_round/autoround.py](auto_round/autoround.py)
- [auto_round/inference/backend.py](auto_round/inference/backend.py)
- [auto_round/inference/convert_model.py](auto_round/inference/convert_model.py)
- [auto_round/version.py](auto_round/version.py)
- [auto_round_extension/ark/auto_round_kernel/version.py](auto_round_extension/ark/auto_round_kernel/version.py)
- [docs/imgs/full_range_sym.png](docs/imgs/full_range_sym.png)
- [docs/step_by_step.md](docs/step_by_step.md)
- [docs/step_by_step_CN.md](docs/step_by_step_CN.md)
- [docs/tips_and_tricks.md](docs/tips_and_tricks.md)
- [requirements-cpu.txt](requirements-cpu.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide provides practical examples and recipes to help you quickly quantize models using AutoRound. It focuses on the most common quantization workflows and CLI/API usage patterns. For detailed installation instructions, see [Installation and Setup](#2). For in-depth configuration options, see [Core Concepts](#4) and [Python API Reference](#6).

## Quick Start Workflow

The typical AutoRound workflow consists of selecting a quantization scheme, running quantization with a recipe, and exporting the model.

```mermaid
flowchart LR
    Input["Input Model<br/>(HuggingFace/Local)"]
    SelectScheme["Select Scheme<br/>W4A16, W2A16, GGUF:Q4_K_M"]
    SelectRecipe["Select Recipe<br/>auto-round, auto-round-best, auto-round-light"]
    Quantize["Run Quantization<br/>CLI or API"]
    Export["Export Format<br/>auto_round, auto_gptq, auto_awq, gguf"]
    Inference["Inference<br/>Transformers, vLLM, SGLang"]
    
    Input --> SelectScheme
    SelectScheme --> SelectRecipe
    SelectRecipe --> Quantize
    Quantize --> Export
    Export --> Inference
```

Sources: [README.md:78-100](), [docs/step_by_step.md:120-157]()

## Basic Quantization Examples

### CLI: 4-Bit Quantization (Recommended)

The most common use case is 4-bit weight-only quantization with 16-bit activations (W4A16):

```bash
auto-round \
    --model Qwen/Qwen2.5-7B \
    --scheme "W4A16" \
    --format "auto_round" \
    --output_dir ./tmp_autoround
```

This command uses the default `auto-round` recipe. The `auto-round` CLI entry point is mapped to `auto_round.__main__:run` [setup.py:179]().

Sources: [README.md:129-134](), [docs/step_by_step.md:124-125](), [setup.py:179]()

### API: 4-Bit Quantization

The equivalent Python API usage:

```python
from auto_round import AutoRound

model_name_or_path = "Qwen/Qwen2.5-7B"
ar = AutoRound(model_name_or_path, scheme="W4A16")

# Quantize and save
ar.quantize_and_save(output_dir="./tmp_autoround", format="auto_round")
```

The `AutoRound` class [auto_round/autoround.py:192]() manages the quantization lifecycle. It uses `_get_compressor_class` to determine the appropriate compressor (LLM, MLLM, or Diffusion) based on the model type [auto_round/autoround.py:116-141]().

Sources: [README.md:172-190](), [auto_round/autoround.py:116-141](), [auto_round/autoround.py:192]()

## Quantization Recipes

AutoRound provides multiple recipes optimized for different accuracy/speed tradeoffs, accessible via CLI entry points defined in `setup.py` [setup.py:179]().

```mermaid
graph TB
    subgraph "Recipe Entry Points"
        CLI_Best["auto-round-best"]
        CLI_Default["auto-round"]
        CLI_Light["auto-round-light"]
        CLI_RTN["auto-round-rtn"]
    end
    
    subgraph "Internal Configuration"
        Best["AutoRound()<br/>nsamples=512<br/>iters=1000"]
        Default["AutoRound()<br/>nsamples=128<br/>iters=200"]
        Light["AutoRound()<br/>nsamples=128<br/>iters=50<br/>lr=5e-3"]
        RTN["AutoRound()<br/>iters=0<br/>disable_opt_rtn=True"]
    end
    
    subgraph "Compressor Logic"
        Factory["AutoRound Class<br/>auto_round/autoround.py:192"]
        Base["BaseCompressor"]
    end
    
    CLI_Best --> Best
    CLI_Default --> Default
    CLI_Light --> Light
    CLI_RTN --> RTN
    
    Best --> Factory
    Default --> Factory
    Light --> Factory
    RTN --> Factory
    
    Factory --> Base
```

Sources: [auto_round/autoround.py:192](), [setup.py:179](), [docs/step_by_step.md:18-24]()

### Default Recipe: `auto-round`
Balanced accuracy and speed.
- **Config:** `batch_size=8`, `iters=200`, `nsamples=128`.
- **Time:** ~10 minutes for 7B model [README.md:97]().

### Best Recipe: `auto-round-best`
Highest accuracy, recommended for 2-bit quantization.
- **Config:** Typically uses higher iterations (`iters=1000`) and more samples (`nsamples=512`).

### Light Recipe: `auto-round-light`
Fastest quantization for large models.
- **Config:** Reduced iterations (e.g., `iters=50`).

### RTN Recipe: `auto-round-rtn`
Pure Round-to-Nearest. This mode now defaults to a **model-free** approach [README.md:66]().
- **Config:** `iters=0`.
- **Usage:** `auto-round-rtn --scheme FP8_BLOCK` [README.md:68]().

Sources: [README.md:66](), [README.md:68]()

## Common Quantization Scenarios

### 2-Bit Quantization with Algorithm Extensions
For ultra-low bits, enable `enable_alg_ext` to improve accuracy (SignRoundV2) [README.md:64]():

```bash
auto-round-best \
    --model Qwen/Qwen2.5-7B \
    --scheme "W2A16" \
    --enable_alg_ext \
    --output_dir ./qwen-w2a16
```

Sources: [README.md:64](), [README.md:84]()

### GGUF Format Quantization
Optimized for CPU inference via `llama.cpp`. Supports various block types like `Q4_K_M` [docs/step_by_step.md:170]():

```bash
auto-round \
    --model Qwen/Qwen2.5-0.5B \
    --scheme "GGUF:Q4_K_M" \
    --format "gguf:q4_k_m" \
    --iters 0
```

Sources: [README.md:86](), [docs/step_by_step.md:170]()

### Mixed Precision Quantization
Assign different bit widths to specific layers via `layer_config` [auto_round/autoround.py:228](). This can be used to protect sensitive layers like the `lm_head` [docs/tips_and_tricks.md:90-91]().

```python
layer_config = {
    "model.layers.0.self_attn.q_proj": {"bits": 8, "data_type": "int"},
    "lm_head": {"bits": 8}
}
ar = AutoRound(model_name, scheme="W4A16", layer_config=layer_config)
```

Sources: [auto_round/autoround.py:228](), [docs/tips_and_tricks.md:90-91]()

### Block-wise FP8 Quantization
Available via the `FP8_BLOCK` scheme, recommended with RTN mode for speed [README.md:68]():

```bash
auto-round-rtn --model your_model --scheme FP8_BLOCK
```

Sources: [README.md:68]()

## Code Entity Mapping

The following diagram associates Natural Language concepts with specific code entities:

```mermaid
graph TB
    subgraph "User Interface"
        CLI_ENTRY["CLI Entry Points<br/>auto_round.__main__:run<br/>setup.py:179"]
        API_CLASS["AutoRound Class<br/>auto_round/autoround.py:192"]
    end
    
    subgraph "Scheme & Configuration"
        SCHEME_PARSE["resolve_entry_scheme<br/>auto_round/scheme_entry.py:31"]
        RESOLVE["preview_resolved_attrs<br/>auto_round/scheme_entry.py:29"]
        VALIDATE["eager_validate_scheme<br/>auto_round/scheme_entry.py:28"]
    end
    
    subgraph "Model Transformation"
        COMP_CLASS["_get_compressor_class<br/>auto_round/autoround.py:50"]
        MLLM_MIXIN["MLLMMixin<br/>auto_round/compressors/mllm_mixin.py"]
        DIFF_MIXIN["DiffusionMixin<br/>auto_round/compressors/diffusion_mixin.py"]
    end
    
    CLI_ENTRY --> API_CLASS
    API_CLASS --> RESOLVE
    RESOLVE --> SCHEME_PARSE
    API_CLASS --> VALIDATE
    API_CLASS --> COMP_CLASS
    COMP_CLASS --> MLLM_MIXIN
    COMP_CLASS --> DIFF_MIXIN
```

Sources: [auto_round/autoround.py:50-75](), [auto_round/autoround.py:192](), [auto_round/scheme_entry.py:28-31](), [setup.py:179]()

## Inference with Quantized Models

Load quantized models using standard Transformers APIs. AutoRound provides multiple export formats for different backends [README.md:102]().

```python
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained(
    "./tmp_autoround", 
    device_map="auto"
)
```

Sources: [README.md:102](), [docs/step_by_step.md:39-44]()

## Calibration Dataset

AutoRound supports diverse calibration datasets. By default, it uses `NeelNanda/pile-10k` [docs/step_by_step.md:64](). You can combine datasets or apply chat templates [docs/step_by_step.md:109-112]().

```bash
# Combine datasets with specific sample counts
auto-round --model your_model \
    --dataset "NeelNanda/pile-10k:num=256,mbpp:num=128" \
    --dataset "HuggingFaceH4/ultrachat_200k:apply_chat_template=True"
```

Sources: [docs/step_by_step.md:64-74](), [docs/step_by_step.md:109-112]()

---

