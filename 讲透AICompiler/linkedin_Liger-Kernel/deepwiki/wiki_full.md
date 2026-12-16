# Page: Introduction to Liger Kernel

# Introduction to Liger Kernel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmark/data/all_benchmark_data.csv](benchmark/data/all_benchmark_data.csv)
- [docs/images/compose.gif](docs/images/compose.gif)
- [docs/images/e2e-memory.png](docs/images/e2e-memory.png)
- [docs/images/e2e-tps.png](docs/images/e2e-tps.png)
- [docs/images/patch.gif](docs/images/patch.gif)
- [src/liger_kernel/ops/__init__.py](src/liger_kernel/ops/__init__.py)
- [src/liger_kernel/transformers/__init__.py](src/liger_kernel/transformers/__init__.py)
- [src/liger_kernel/transformers/functional.py](src/liger_kernel/transformers/functional.py)
- [src/liger_kernel/transformers/monkey_patch.py](src/liger_kernel/transformers/monkey_patch.py)
- [test/convergence/bf16/test_mini_models.py](test/convergence/bf16/test_mini_models.py)
- [test/convergence/bf16/test_mini_models_multimodal.py](test/convergence/bf16/test_mini_models_multimodal.py)
- [test/convergence/bf16/test_mini_models_with_logits.py](test/convergence/bf16/test_mini_models_with_logits.py)
- [test/convergence/fp32/test_mini_models.py](test/convergence/fp32/test_mini_models.py)
- [test/convergence/fp32/test_mini_models_multimodal.py](test/convergence/fp32/test_mini_models_multimodal.py)
- [test/convergence/fp32/test_mini_models_with_logits.py](test/convergence/fp32/test_mini_models_with_logits.py)
- [test/transformers/test_monkey_patch.py](test/transformers/test_monkey_patch.py)
- [test/utils.py](test/utils.py)

</details>



## Purpose and Scope

This document provides a high-level overview of Liger Kernel: its purpose, architecture, integration patterns, and performance characteristics. It introduces the core concepts and components that enable efficient LLM training through optimized Triton kernels.

For detailed information about specific topics:
- Installation and platform-specific setup → [Installation and Setup]()
- Integration methods and usage patterns → [Integration Patterns]()
- Monkey patching mechanism → [Monkey Patching System]()
- Individual kernel implementations → [Optimized Kernels]()
- Memory optimization techniques → [Memory Optimization Techniques]()

## What is Liger Kernel?

**Liger Kernel** is a collection of Triton-based GPU kernels specifically designed for efficient Large Language Model (LLM) training. It provides drop-in replacements for standard PyTorch operations in HuggingFace Transformers models, delivering significant improvements in training throughput (20%+) and memory efficiency (60%+ reduction) [README.md:63-65]().

The library implements optimized kernels for common LLM components including:
- Normalization layers (`LigerRMSNorm`, `LigerLayerNorm`) [src/liger_kernel/transformers/__init__.py:14-24]()
- Activation functions (`LigerSwiGLUMLP`, `LigerGEGLUMLP`) [src/liger_kernel/transformers/__init__.py:11-33]()
- Position embeddings (`liger_rotary_pos_emb`, `liger_llama4_text_rotary_pos_emb`) [src/liger_kernel/transformers/__init__.py:15-25]()
- Loss functions (`LigerCrossEntropyLoss`, `LigerFusedLinearCrossEntropyLoss`) [src/liger_kernel/transformers/__init__.py:6-9]()
- Alignment losses (DPO, CPO, ORPO, SimPO, KTO) [README.md:65-92]()

**Sources:** [README.md:1-67](), [src/liger_kernel/transformers/__init__.py:6-37]()

## Core Design Principles

Liger Kernel is built around four fundamental principles:

### 1. Non-Invasive Integration

The library uses **monkey patching** to replace HuggingFace Transformers components without requiring extensive code changes. Models can be optimized by calling a single function before instantiation:

```python
from liger_kernel.transformers import apply_liger_kernel_to_llama
apply_liger_kernel_to_llama()
model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-2-7b")
```

The patching system modifies module classes at import time, ensuring all subsequently created model instances use Liger's optimized implementations [src/liger_kernel/transformers/monkey_patch.py:219-295]().

**Sources:** [README.md:176-214](), [src/liger_kernel/transformers/monkey_patch.py:219-295]()

### 2. Exact Computation

Unlike some optimization libraries, Liger Kernel guarantees **exact numerical equivalence** with PyTorch reference implementations. Both forward and backward passes produce identical results (within floating-point precision), verified through extensive unit and convergence testing [README.md:115]().

**Sources:** [README.md:115](), [test/utils.py:148-208]()

### 3. Minimal Dependencies

The core library requires only PyTorch and Triton, with no additional framework dependencies. HuggingFace Transformers is a recommended dependency for the monkey patching APIs [src/liger_kernel/transformers/monkey_patch.py:49-58]().

| Dependency | Version | Purpose |
|------------|---------|---------|
| `torch` | ≥2.1.2 (CUDA) | Core tensor operations |
| `triton` | ≥2.3.1 (CUDA) | GPU kernel compilation |
| `transformers` | ≥4.52.0 | Model patching APIs |

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:53-60](), [test/transformers/test_monkey_patch.py:47-56]()

### 4. Multi-Platform Support

Liger Kernel abstracts hardware differences through the `infer_device()` utility and platform-specific kernel configurations [test/utils.py:30-32]().

```mermaid
graph TB
    subgraph "Device Detection"
        A["infer_device()"]
        B["torch.cuda.is_available()"]
        C["torch.xpu.is_available()"]
        D["torch.npu.is_available()"]
    end
    
    subgraph "Platform Outputs"
        F["cuda"]
        G["rocm"]
        H["xpu"]
        I["npu"]
    end
    
    subgraph "Kernel Configuration"
        K["calculate_settings()"]
        L["Platform-Specific Tuning:<br/>- CUDA: Standard config<br/>- XPU: Specific grf_mode<br/>- NPU: UB management"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> F
    B --> G
    C --> H
    D --> I
    
    F --> K
    G --> K
    H --> K
    I --> K
    
    K --> L
```

**Diagram 1:** Device detection flow and platform-specific kernel configuration

**Sources:** [test/utils.py:30-32](), [src/liger_kernel/utils.py:1-100]() (inferred from device detection patterns)

## System Architecture

### Layered Architecture Overview

Liger Kernel follows a five-layer architecture that separates user-facing APIs from low-level kernel implementations:

```mermaid
graph TB
    subgraph "Layer 1: User Interface"
        A1["AutoLigerKernelForCausalLM"]
        A2["apply_liger_kernel_to_llama()"]
        A3["apply_liger_kernel_to_qwen2()"]
        A4["Direct Kernel Usage:<br/>LigerRMSNorm, LigerFusedLinearCrossEntropyLoss"]
    end
    
    subgraph "Layer 2: Monkey Patch System"
        B1["MODEL_TYPE_TO_APPLY_LIGER_FN<br/>{llama: apply_liger_kernel_to_llama, ...}"]
        B2["_bind_method_to_module()"]
        B3["Class Replacement:<br/>modeling_llama.LlamaRMSNorm = LigerRMSNorm"]
    end
    
    subgraph "Layer 3: Optimization Layer"
        C1["LigerFusedLinearCrossEntropyLoss"]
        C2["LigerFusedLinearORPOLoss"]
        C3["LigerRMSNorm"]
        C4["LigerSwiGLUMLP"]
    end
    
    subgraph "Layer 4: Triton Kernels"
        D1["liger_cross_entropy_kernel"]
        D2["_rms_norm_forward_kernel"]
        D3["_swiglu_forward_kernel"]
    end
    
    subgraph "Layer 5: Infrastructure"
        E1["calculate_settings()"]
        E2["ensure_contiguous()"]
        E3["infer_device()"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    A4 --> C1
    A4 --> C3
    
    B1 --> B2
    B2 --> B3
    B3 --> C1
    B3 --> C3
    B3 --> C4
    
    C1 --> D1
    C2 --> D1
    C3 --> D2
    C4 --> D3
    
    D1 --> E1
    D2 --> E1
    D3 --> E1
    
    E1 --> E2
    E1 --> E3
```

**Diagram 2:** Five-layer architecture from user APIs to hardware abstraction

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:19-40](), [src/liger_kernel/transformers/__init__.py:6-37]()

### Integration with HuggingFace Transformers

The monkey patching system enables seamless integration with HuggingFace Transformers through dynamic module modification [src/liger_kernel/transformers/monkey_patch.py:63-66]():

```mermaid
graph LR
    subgraph "Before Patching"
        A1["import transformers"]
        A2["from transformers.models.llama<br/>import modeling_llama"]
        A3["modeling_llama.LlamaRMSNorm"]
        A4["modeling_llama.LlamaMLP"]
    end
    
    subgraph "Patching Process"
        B1["apply_liger_kernel_to_llama()"]
        B2["modeling_llama.LlamaRMSNorm = LigerRMSNorm"]
        B3["modeling_llama.LlamaMLP = LigerSwiGLUMLP"]
        B4["modeling_llama.apply_rotary_pos_emb<br/>= liger_rotary_pos_emb"]
        B5["LlamaForCausalLM.forward = llama_lce_forward"]
    end
    
    subgraph "After Patching"
        C1["model = LlamaForCausalLM.from_pretrained()"]
        C2["Model uses LigerRMSNorm"]
        C3["Model uses LigerSwiGLUMLP"]
        C4["Model uses liger_rotary_pos_emb"]
        C5["Model uses llama_lce_forward"]
    end
    
    A1 --> A2
    A2 --> A3
    A2 --> A4
    
    A3 --> B1
    A4 --> B1
    
    B1 --> B2
    B1 --> B3
    B1 --> B4
    B1 --> B5
    
    B2 --> C1
    B3 --> C1
    B4 --> C1
    B5 --> C1
    
    C1 --> C2
    C1 --> C3
    C1 --> C4
    C1 --> C5
```

**Diagram 3:** Monkey patching flow: replacing HuggingFace components before model instantiation

The patching occurs at the **module level** by default, but Liger also supports instance-level patching via the `model` parameter in patching functions [src/liger_kernel/transformers/monkey_patch.py:219-295]().

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:219-295](), [test/transformers/test_monkey_patch.py:43-45]()

## Three Integration Patterns

Liger Kernel provides three integration methods, each suited for different use cases:

### Pattern 1: AutoLigerKernelForCausalLM (Automatic)

- Automatically detects model type from config.
- Applies default optimizations for that model.
- Simplest integration, zero configuration required.

**Sources:** [src/liger_kernel/transformers/__init__.py:41]()

### Pattern 2: Model-Specific Patching (Configurable)

```python
from liger_kernel.transformers import apply_liger_kernel_to_llama

apply_liger_kernel_to_llama(
    rope=True,
    rms_norm=True,
    swiglu=True,
    cross_entropy=False,
    fused_linear_cross_entropy=True
)
```

- Selective kernel application through boolean flags [src/liger_kernel/transformers/monkey_patch.py:219-295]().
- Allows fine-grained control over optimizations.

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:219-295]()

### Pattern 3: Direct Kernel Usage (Compositional)

```python
from liger_kernel.chunked_loss import LigerFusedLinearORPOLoss
orpo_loss = LigerFusedLinearORPOLoss()
y = orpo_loss(lm_head.weight, x, target)
```

- Direct instantiation of kernel classes [README.md:94-98]().
- Useful for custom models or research experiments.

**Sources:** [README.md:94-98](), [src/liger_kernel/transformers/__init__.py:6-37]()

## Supported Models and Operations

### Model Coverage

Liger Kernel supports a wide array of architectures through the `MODEL_TYPE_TO_APPLY_LIGER_FN` registry [src/liger_kernel/transformers/monkey_patch.py:43]():

```mermaid
graph TB
    subgraph "MODEL_TYPE_TO_APPLY_LIGER_FN Registry"
        A["llama"]
        B["mistral"]
        C["gemma"]
        D["qwen2"]
        E["phi3"]
        F["mixtral"]
        G["mllama"]
        H["qwen2_vl"]
        I["internvl"]
    end
    
    subgraph "Patch Functions"
        A1["apply_liger_kernel_to_llama"]
        B1["apply_liger_kernel_to_mistral"]
        C1["apply_liger_kernel_to_gemma"]
        D1["apply_liger_kernel_to_qwen2"]
        E1["apply_liger_kernel_to_phi3"]
        F1["apply_liger_kernel_to_mixtral"]
        G1["apply_liger_kernel_to_mllama"]
        H1["apply_liger_kernel_to_qwen2_vl"]
        I1["apply_liger_kernel_to_internvl"]
    end
    
    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
    F --> F1
    G --> G1
    H --> H1
    I --> I1
```

**Diagram 4:** Model type registry mapping model identifiers to patching functions

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:23-43](), [test/convergence/bf16/test_mini_models.py:27-62]()

### Kernel Categories

| Category | Kernels |
|----------|---------|
| **Normalization** | `LigerRMSNorm`, `LigerLayerNorm`, `LigerFusedAddRMSNorm` [src/liger_kernel/transformers/__init__.py:8-24]() |
| **Activations** | `LigerSwiGLUMLP`, `LigerGEGLUMLP`, `LigerReLUSquared` [src/liger_kernel/transformers/__init__.py:11-33]() |
| **Position Embeddings** | `liger_rotary_pos_emb`, `liger_llama4_rope` [src/liger_kernel/transformers/__init__.py:15-25]() |
| **Loss Functions** | `LigerCrossEntropyLoss`, `LigerFusedLinearCrossEntropyLoss` [src/liger_kernel/transformers/__init__.py:6-9]() |
| **Alignment** | `LigerFusedLinearORPOLoss`, `LigerFusedLinearJSD` [src/liger_kernel/transformers/__init__.py:9-10]() |
| **MoE** | `LigerBlockSparseTop2MLP`, `LigerExperts` [src/liger_kernel/transformers/__init__.py:28-29]() |

**Sources:** [src/liger_kernel/transformers/__init__.py:6-37]()

## Performance Characteristics

### Benchmark Results

Liger Kernel delivers significant performance improvements [README.md:78-85]():

| Configuration | Throughput Improvement | Memory Reduction |
|---------------|------------------------|------------------|
| LLaMA 3-8B, BS=8, BF16, FSDP1, 8xA100 | **+20%** tokens/sec | **-60%** peak memory |
| Context Length Scaling | Enables 4K→16K context | Prevents OOM at 4K+ |

**Key Optimization: Fused Linear Cross-Entropy**
The `LigerFusedLinearCrossEntropyLoss` kernel achieves the largest memory savings by fusing the final linear layer with cross-entropy computation, avoiding the materialization of a huge logits tensor [README.md:63](), [benchmark/data/all_benchmark_data.csv:2-37]().

**Sources:** [README.md:71-85](), [benchmark/data/all_benchmark_data.csv:2-37]()

### Post-Training Memory Efficiency

For alignment and distillation tasks, Liger's optimized kernels reduce memory by up to **80%** [README.md:52](), [README.md:92]():

```mermaid
graph TB
    subgraph "Standard Implementation"
        A1["Concatenated Input<br/>[2*B, T, H]"]
        A2["Full Logits<br/>[2*B, T, V]"]
        A3["Preference Loss<br/>Compare chosen vs rejected"]
        A4["Peak Memory:<br/>2 * B * T * V * 4 bytes"]
    end
    
    subgraph "Liger Chunked Loss"
        B1["Chunked Input<br/>[chunk_size, T, H]"]
        B2["Incremental Logits<br/>[chunk_size, T, V]"]
        B3["Accumulate Gradients<br/>grad_weight, grad_input"]
        B4["Peak Memory:<br/>chunk_size * T * V * 4 bytes"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> A4
    
    B1 --> B2
    B2 --> B3
    B3 -.next chunk.-> B1
```

**Diagram 5:** Memory comparison between standard and chunked loss computation

**Sources:** [README.md:86-99]()

## Testing and Validation

Liger Kernel employs a comprehensive testing strategy to ensure correctness and reliability [test/utils.py:1-208]():

### Convergence Testing Methodology

Convergence tests train mini-models and compare [test/convergence/bf16/test_mini_models.py:64-108]():
- Loss values (must match within tolerance)
- Top-K logprobs [test/utils.py:143-146]()
- Gradient magnitudes

**Sources:** [test/utils.py:148-208](), [test/convergence/bf16/test_mini_models.py:64-108]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [dev/fmt-requirements.txt](dev/fmt-requirements.txt)
- [examples/huggingface/README.md](examples/huggingface/README.md)
- [examples/huggingface/callback.py](examples/huggingface/callback.py)
- [examples/huggingface/config/fsdp_config.json](examples/huggingface/config/fsdp_config.json)
- [examples/huggingface/training.py](examples/huggingface/training.py)
- [examples/huggingface/training_multimodal.py](examples/huggingface/training_multimodal.py)
- [examples/lightning/README.md](examples/lightning/README.md)
- [examples/lightning/requirements.txt](examples/lightning/requirements.txt)
- [examples/lightning/training.py](examples/lightning/training.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [src/liger_kernel/transformers/__init__.py](src/liger_kernel/transformers/__init__.py)
- [src/liger_kernel/transformers/monkey_patch.py](src/liger_kernel/transformers/monkey_patch.py)
- [test/convergence/bf16/test_mini_models.py](test/convergence/bf16/test_mini_models.py)
- [test/convergence/bf16/test_mini_models_multimodal.py](test/convergence/bf16/test_mini_models_multimodal.py)
- [test/convergence/bf16/test_mini_models_with_logits.py](test/convergence/bf16/test_mini_models_with_logits.py)
- [test/convergence/fp32/test_mini_models.py](test/convergence/fp32/test_mini_models.py)
- [test/convergence/fp32/test_mini_models_multimodal.py](test/convergence/fp32/test_mini_models_multimodal.py)
- [test/convergence/fp32/test_mini_models_with_logits.py](test/convergence/fp32/test_mini_models_with_logits.py)
- [test/transformers/test_monkey_patch.py](test/transformers/test_monkey_patch.py)
- [test/utils.py](test/utils.py)

</details>



## Purpose and Scope

This page guides you through installing Liger Kernel and running your first optimized model. It provides a quick-start path to begin using optimized Triton kernels with HuggingFace Transformers models.

For detailed installation instructions including hardware-specific configurations, see [Installation and Setup](#2.1). For comprehensive information about different ways to integrate Liger Kernel into your code, see [Integration Patterns](#2.2). For architecture details about how the optimizations work, see [Core Architecture](#3).

## System Requirements

Liger Kernel requires PyTorch and Triton, with specific versions depending on your hardware. The build system dynamically resolves these dependencies during installation [setup.py:11-30]().

| Platform | Core Dependencies | Minimum Versions |
|----------|------------------|------------------|
| **CUDA (NVIDIA)** | `torch`, `triton` | `torch>=2.1.2`, `triton>=2.3.1` |
| **ROCm (AMD)** | `triton` | `triton>=3.0.0` |
| **XPU (Intel)** | `torch` | `torch>=2.6.0` |
| **NPU (Ascend)** | `torch`, `torch_npu`, `triton-ascend` | `torch==2.7.1`, `torch_npu==2.7.1`, `triton-ascend==3.2.1` |
| **CPU** | `torch`, `triton` | `torch>=2.1.2`, `triton>=2.3.1` |

The `transformers` library is **optional** but required if you want to use the model patching APIs. The minimum supported version is `transformers>=4.52.0` [src/liger_kernel/transformers/monkey_patch.py:53-58]().

**Sources:** [setup.py:11-30](), [README.md:119-143](), [src/liger_kernel/transformers/monkey_patch.py:53-58]()

## Installation

### Quick Install

For most users with NVIDIA GPUs:

```bash
pip install liger-kernel
```

### Install from Source

```bash
git clone https://github.com/linkedin/Liger-Kernel.git
cd Liger-Kernel
pip install -e .
```

The `setup.py` script automatically detects your hardware platform via `get_platform()` which checks for `nvidia-smi`, `rocm-smi`, `xpu-smi`, or `npu-smi` to determine the correct dependencies [setup.py:106-131]().

**Sources:** [README.md:145-172](), [setup.py:106-131]()

## Installation Architecture

```mermaid
graph TB
    USER["pip install liger-kernel"]
    SETUP["setup.py::get_platform()"]
    
    USER --> SETUP
    
    SETUP --> CHECK_NVIDIA["subprocess.run(['nvidia-smi'])"]
    CHECK_NVIDIA -->|success| CUDA_DEPS["torch>=2.1.2<br/>triton>=2.3.1"]
    
    CHECK_NVIDIA -->|fail| CHECK_ROCM["subprocess.run(['rocm-smi'])"]
    CHECK_ROCM -->|success| ROCM_DEPS["triton>=3.0.0"]
    
    CHECK_ROCM -->|fail| CHECK_XPU["is_xpu_available()"]
    CHECK_XPU -->|success| XPU_DEPS["torch>=2.6.0"]
    
    CHECK_XPU -->|fail| CHECK_NPU["is_ascend_available()"]
    CHECK_NPU -->|success| NPU_DEPS["torch==2.7.1<br/>torch_npu==2.7.1<br/>triton-ascend==3.2.1"]
    
    CHECK_NPU -->|fail| CPU_DEPS["torch>=2.1.2<br/>triton>=2.3.1"]
    
    CUDA_DEPS --> INSTALL["Package Installation"]
    ROCM_DEPS --> INSTALL
    XPU_DEPS --> INSTALL
    NPU_DEPS --> INSTALL
    CPU_DEPS --> INSTALL
```

**Dynamic Dependency Resolution**: The installation process uses hardware detection to select appropriate dependencies at install time, ensuring a single package works across all platforms [setup.py:11-30]().

**Sources:** [setup.py:11-131](), [pyproject.toml:1-12]()

## Your First Liger-Optimized Model

The simplest way to use Liger Kernel is with `AutoLigerKernelForCausalLM`, which automatically detects and patches supported models:

```python
from liger_kernel.transformers import AutoLigerKernelForCausalLM

# Automatically applies Liger optimizations
model = AutoLigerKernelForCausalLM.from_pretrained("meta-llama/Llama-3-8B")

# Use the model normally - optimizations are transparent
output = model.generate(**inputs)
```

This approach:
1. Detects the model type from `config.model_type`.
2. Looks up the appropriate patching function in `MODEL_TYPE_TO_APPLY_LIGER_FN` [src/liger_kernel/transformers/monkey_patch.py:43]().
3. Applies all default optimizations (RoPE, RMSNorm, SwiGLU, FusedLinearCrossEntropy).
4. Returns a fully patched model ready for training or inference.

**Sources:** [README.md:179-189](), [src/liger_kernel/transformers/auto_model.py](), [src/liger_kernel/transformers/monkey_patch.py:43]()

## Integration Patterns Overview

Liger Kernel provides three integration patterns with increasing levels of control:

```mermaid
graph TB
    subgraph "Pattern 1: AutoModel (Simplest)"
        AUTO["AutoLigerKernelForCausalLM.from_pretrained()"]
        AUTO_DESC["• Auto-detects model type<br/>• Applies all default optimizations<br/>• Zero configuration required"]
        AUTO --> AUTO_DESC
    end
    
    subgraph "Pattern 2: Explicit Patching (Flexible)"
        PATCH["apply_liger_kernel_to_llama()"]
        PATCH_DESC["• Choose which kernels to apply<br/>• Configure kernel-specific parameters<br/>• Patch before or after model instantiation"]
        PATCH --> PATCH_DESC
    end
    
    subgraph "Pattern 3: Direct Import (Advanced)"
        DIRECT["from liger_kernel.transformers import<br/>LigerFusedLinearCrossEntropyLoss"]
        DIRECT_DESC["• Import individual kernels<br/>• Build custom model architectures<br/>• Maximum flexibility"]
        DIRECT --> DIRECT_DESC
    end
    
    USER["User Code"]
    USER --> AUTO
    USER --> PATCH
    USER --> DIRECT
```

**Sources:** [README.md:175-235](), [src/liger_kernel/transformers/__init__.py:1-86]()

### Pattern 1: AutoModel (Recommended for Most Users)

This pattern uses `AutoLigerKernelForCausalLM` which wraps `AutoModelForCausalLM.from_pretrained()`, extracts `model_type`, and calls the appropriate `apply_liger_kernel_to_*` function automatically [src/liger_kernel/transformers/auto_model.py]().

**Sources:** [README.md:179-189](), [test/transformers/test_monkey_patch.py:227-252]()

### Pattern 2: Explicit Patching (Control Over Optimizations)

Selective optimization allows you to pass boolean flags for each kernel type. The `model` parameter enables patching an already-instantiated model [src/liger_kernel/transformers/monkey_patch.py:219-295]().

```python
from liger_kernel.transformers import apply_liger_kernel_to_llama
import transformers

# Patch BEFORE model instantiation (patches the class globally)
apply_liger_kernel_to_llama(
    rope=True,
    swiglu=True,
    rms_norm=True
)
model = transformers.AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3-8B")
```

**Sources:** [README.md:192-213](), [src/liger_kernel/transformers/monkey_patch.py:219-295]()

### Pattern 3: Direct Kernel Import (Custom Architectures)

This pattern imports individual kernel implementations directly from `liger_kernel.transformers` [src/liger_kernel/transformers/__init__.py:6-37](), allowing you to compose custom models or use kernels in non-standard ways.

**Sources:** [README.md:216-234](), [src/liger_kernel/transformers/__init__.py:6-37]()

## Integration Pattern Selection Guide

| Use Case | Recommended Pattern | Reason |
|----------|-------------------|---------|
| Training standard HF models | Pattern 1 (AutoModel) | Zero configuration, all optimizations enabled |
| Fine-tuning with selective kernels | Pattern 2 (Explicit Patching) | Control over which kernels are applied |
| Custom model architectures | Pattern 3 (Direct Import) | Maximum flexibility to compose custom models |
| Multimodal models (Llava, Qwen2-VL) | Pattern 2 | Requires specific patching for vision/multimodal components |

**Sources:** [README.md:100-118](), [test/transformers/test_monkey_patch.py:386-413]()

## Verification

After installation, you can check your environment with the environment report utility [src/liger_kernel/env_report.py]():

```bash
python -m liger_kernel.env_report
```

This prints detailed information about your system, including PyTorch version, hardware backend, and Liger Kernel configuration.

**Sources:** [src/liger_kernel/env_report.py](), [test/convergence/bf16/test_mini_models.py:1-93]()

## Supported Models

Liger Kernel supports a wide range of architectures via the `MODEL_TYPE_TO_APPLY_LIGER_FN` registry [src/liger_kernel/transformers/monkey_patch.py:43]().

| Model Family | Patching Function | Supported Kernels |
|-------------|------------------|-------------------|
| **Llama (2, 3, 4)** | `apply_liger_kernel_to_llama` | RoPE, RMSNorm, SwiGLU, CrossEntropy, FusedLinearCE |
| **Mistral / Mixtral** | `apply_liger_kernel_to_mistral` | RoPE, RMSNorm, SwiGLU, CrossEntropy, FusedLinearCE |
| **Qwen2 / Qwen2.5** | `apply_liger_kernel_to_qwen2` | RoPE, RMSNorm, SwiGLU, CrossEntropy, FusedLinearCE |
| **Gemma (1, 2, 3, 4)** | `apply_liger_kernel_to_gemma` | RoPE, RMSNorm, GeGLU, CrossEntropy, FusedLinearCE |
| **Multimodal (Llava, VL)** | `apply_liger_kernel_to_llava` | Vision-specific RoPE, RMSNorm, FusedLinearCE |

**Sources:** [README.md:247-273](), [src/liger_kernel/transformers/monkey_patch.py:19-46]()

## Next Steps

- **Installation Details**: See [Installation and Setup](#2.1) for platform-specific configuration (ROCm, XPU, NPU).
- **Integration Patterns**: See [Integration Patterns](#2.2) for comprehensive coverage of patching mechanics and HuggingFace Trainer integration.
- **Architecture Deep Dive**: See [Core Architecture](#3) to understand how monkey patching works and how multimodal support is handled.
- **Kernel Documentation**: See [Optimized Kernels](#4) for detailed documentation of each kernel implementation.

**Sources:** [README.md:1-400](), [src/liger_kernel/transformers/monkey_patch.py:1-100]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [dev/fmt-requirements.txt](dev/fmt-requirements.txt)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [src/liger_kernel/env_report.py](src/liger_kernel/env_report.py)
- [src/liger_kernel/transformers/geglu.py](src/liger_kernel/transformers/geglu.py)
- [src/liger_kernel/transformers/model/gemma4.py](src/liger_kernel/transformers/model/gemma4.py)
- [src/liger_kernel/transformers/model/output_classes.py](src/liger_kernel/transformers/model/output_classes.py)
- [src/liger_kernel/transformers/model/qwen3_5_moe.py](src/liger_kernel/transformers/model/qwen3_5_moe.py)
- [test/resources/fake_configs/Google/Gemma4/gemma-4-e4b-it/tokenizer_config.json](test/resources/fake_configs/Google/Gemma4/gemma-4-e4b-it/tokenizer_config.json)

</details>



This document covers the installation process for Liger-Kernel, including hardware-specific dependency resolution, environment configuration, and verification procedures. For information about integration patterns after installation, see [Integration Patterns](). For development setup and contributing, see [Contributing Guide]().

## Overview

Liger-Kernel uses dynamic dependency resolution to automatically detect the target hardware platform (CUDA, ROCm, XPU, NPU, or CPU) and install appropriate dependencies. The package is distributed as a single wheel that works across all platforms, with dependencies resolved at installation time via the `get_platform()` function in [setup.py:106-131]().

## Prerequisites

Before installing Liger-Kernel, ensure you have:

| Requirement | Minimum Version | Notes |
|-------------|----------------|-------|
| Python | 3.10+ | Specified in [pyproject.toml:51]() |
| pip | Latest | For package installation |
| Hardware drivers | Platform-specific | CUDA Toolkit, ROCm drivers, Intel oneAPI, or Ascend drivers |

## Installation Methods

### Standard Installation

Install from PyPI using pip:

```bash
pip install liger-kernel
```

The installation process automatically:
1. Detects the hardware platform via `get_platform()` [setup.py:106-131]()
2. Resolves platform-specific dependencies [setup.py:11-30]()
3. Installs the appropriate version of PyTorch and Triton

### Development Installation

For contributing to Liger-Kernel, install with development dependencies:

```bash
# Clone the repository
git clone https://github.com/linkedin/Liger-Kernel.git
cd Liger-Kernel

# Install in editable mode with dev dependencies
pip install -e '.[dev]'
```

Development dependencies are defined in [setup.py:48-62]() and include:
- `transformers>=4.52.0` - For model integration testing
- `pytest>=7.1.2` - Testing framework
- `ruff>=0.12.0` - Linting and formatting
- `datasets>=2.19.2` - For dataset handling
- `prek>=0.2.28` - Pre-commit hooks

**Sources:** [setup.py:1-150](), [pyproject.toml:1-79]()

## Hardware Platform Detection System

The installation system uses a hierarchical hardware detection mechanism implemented in `get_platform()` to determine which dependencies to install.

### Detection Flow Diagram

```mermaid
graph TB
    [START] --> [get_platform]
    
    [get_platform] --> [CHECK_NVIDIA]
    
    [CHECK_NVIDIA] -- "nvidia-smi success" --> [CUDA_RET]
    [CHECK_NVIDIA] -- "fail" --> [CHECK_ROCM]
    
    [CHECK_ROCM] -- "rocm-smi success" --> [ROCM_RET]
    [CHECK_ROCM] -- "fail" --> [CHECK_XPU]
    
    [CHECK_XPU] -- "is_xpu_available" --> [XPU_RET]
    [CHECK_XPU] -- "fail" --> [CHECK_NPU]
    
    [CHECK_NPU] -- "is_ascend_available" --> [NPU_RET]
    [CHECK_NPU] -- "fail" --> [CPU_RET]
    
    [CUDA_RET] --> [get_default_dependencies]
    [ROCM_RET] --> [get_default_dependencies]
    [XPU_RET] --> [get_default_dependencies]
    [NPU_RET] --> [get_default_dependencies]
    [CPU_RET] --> [get_default_dependencies]
    
    [get_default_dependencies] --> [RESOLVE_DEPS]
    [RESOLVE_DEPS] --> [pip_install]

    subgraph "Detection Functions"
        [get_platform]
        [is_xpu_available]
        [is_ascend_available]
    end
```

### Platform-Specific Dependencies

The `get_default_dependencies()` function in [setup.py:11-30]() returns different dependency sets based on the detected platform:

| Platform | Detection Method | Dependencies |
|----------|-----------------|--------------|
| **CUDA** | `nvidia-smi` succeeds | `torch>=2.1.2`, `triton>=2.3.1` |
| **ROCm** | `rocm-smi` succeeds | `triton>=3.0.0` |
| **XPU** | `xpu-smi` or `sycl-ls` detects `level_zero:gpu` | `torch>=2.6.0` |
| **NPU** | `npu-smi info` succeeds | `torch==2.7.1`, `torch_npu==2.7.1`, `triton-ascend==3.2.1` |
| **CPU** | No GPU detected | `torch>=2.1.2`, `triton>=2.3.1` |

**Sources:** [setup.py:11-30](), [setup.py:71-131]()

### Detection Function Implementations

1. **`get_platform()`** [setup.py:106-131]() - Main detection orchestrator. It tries `nvidia-smi` first, then falls back to `rocm-smi`, `is_xpu_available()`, and `is_ascend_available()`.
2. **`is_xpu_available()`** [setup.py:71-89]() - Intel XPU detection. Attempts `xpu-smi` command, then falls back to checking `sycl-ls` output for `level_zero:gpu`.
3. **`is_ascend_available()`** [setup.py:92-103]() - Ascend NPU detection. Attempts `npu-smi info` command.

**Sources:** [setup.py:71-131]()

## Build System Configuration

### Package Metadata

The package metadata is defined in [pyproject.toml:5-12]():

```toml
[project]
name = "liger_kernel"
version = "0.8.2"
description = "Efficient Triton kernels for LLM Training"
urls = { "Homepage" = "https://github.com/linkedin/Liger-Kernel" }
readme = { file = "README.md", content-type = "text/markdown" }
license = { file = "LICENSE" }
dynamic = ["dependencies", "optional-dependencies"]
```

The `dynamic` field allows `setup.py` to resolve dependencies at runtime based on the detected hardware [pyproject.toml:12]().

### Build System Requirements

The build system is configured in [pyproject.toml:1-3]():

```toml
[build-system]
requires = ["setuptools>=42", "wheel", "setuptools-scm"]
build-backend = "setuptools.build_meta"
```

### Optional Dependencies (Extras)

Liger-Kernel defines several optional dependency groups in [setup.py:32-68]():
- `cutile`: Installs `cuda-tile` [setup.py:34-36]().
- `cutedsl`: Installs `nvidia-cutlass-dsl>=4.6.0` and `apache-tvm-ffi>=0.1.0` for high-performance SM90/SM100 kernels [setup.py:40-47]().
- `dev`: Full development suite including `transformers`, `ruff`, and `pytest` [setup.py:48-62]().

**Sources:** [pyproject.toml:1-21](), [setup.py:32-68]()

## Verifying Installation

### Environment Report Utility

Liger-Kernel provides an environment reporting utility to verify installation and debug issues. Run it via:

```bash
python -m liger_kernel.env_report
```

### Environment Report Output

The `print_env_report()` function in [src/liger_kernel/env_report.py:7-61]() displays:

| Information | Source |
|-------------|--------|
| Operating System | `platform.platform()` |
| Python version | `sys.version` |
| Liger Kernel version | `importlib.metadata.version('liger-kernel')` |
| PyTorch version | `torch.__version__` |
| CUDA version | `torch.version.cuda` |
| HIP/ROCm version | `torch.version.hip` |
| Triton version | `triton.__version__` |
| Transformers version | `transformers.__version__` |
| XPU version | `torch.version.xpu` |

**Sources:** [src/liger_kernel/env_report.py:1-63]()

## Development Environment Setup

### Available Make Targets

The [Makefile:1-88]() provides convenience commands for development:

| Command | Purpose | Configuration |
|---------|---------|---------------|
| `make test` | Run correctness tests (excluding convergence/cutedsl) | [Makefile:7-11]() |
| `make test-cutedsl` | Run CuTe DSL kernel tests (requires `[cutedsl]` extra) | [Makefile:15-16]() |
| `make checkstyle` | Run `ruff` for linting and formatting | [Makefile:34-41]() |
| `make test-convergence` | Run mini-model convergence tests (FP32 and BF16) | [Makefile:45-52]() |
| `make run-benchmarks` | Execute all benchmark scripts | [Makefile:61-69]() |
| `make serve` | Serve documentation locally using `mkdocs` | [Makefile:79-80]() |

### Tool Configurations

- **pytest**: Discovery in `test/`, uses `asyncio_mode = "auto"` [pyproject.toml:22-28]().
- **ruff**: Line length 120, target version `py310`, quote-style `double` [pyproject.toml:49-79]().
- **coverage**: Tracks `src/liger_kernel`, supports `multiprocessing` concurrency [pyproject.toml:30-47]().

**Sources:** [Makefile:1-88](), [pyproject.toml:22-79]()

## Hardware-Specific Notes

### Ascend NPU Backend

The NPU implementation requires specific version pinning: `torch==2.7.1`, `torch_npu==2.7.1`, and `triton-ascend==3.2.1` [setup.py:29](). Detection is handled by `is_ascend_available()` [setup.py:92-103]().

### CuTe DSL and CuTile

For users on NVIDIA Hopper (SM90) or Blackwell (SM100), the `cutedsl` and `cutile` extras provide access to native kernels. `cutedsl` requires `nvidia-cutlass-dsl` and `apache-tvm-ffi` for efficient kernel launching [setup.py:40-46]().

## Code Entity Association

The following diagram maps installation concepts to the specific code entities in the setup system.

```mermaid
graph LR
    subgraph "CLI Interface"
        [setup.py]
        [Makefile]
    end

    subgraph "Detection Logic"
        [setup.py] -- calls --> [get_platform]
        [get_platform] -- calls --> [is_xpu_available]
        [get_platform] -- calls --> [is_ascend_available]
    end

    subgraph "Dependency Sets"
        [get_default_dependencies] -- returns --> [CORE_DEPS]
        [get_optional_dependencies] -- returns --> [EXTRAS_DEPS]
    end

    subgraph "Metadata"
        [pyproject.toml] -- defines --> [project_metadata]
    end

    [get_platform] -.-> [CORE_DEPS]
    [project_metadata] -.-> [setup.py]
```

**Sources:** [setup.py:1-150](), [pyproject.toml:1-79](), [Makefile:1-88]()

---

# Page: Integration Patterns

# Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/huggingface/README.md](examples/huggingface/README.md)
- [examples/huggingface/callback.py](examples/huggingface/callback.py)
- [examples/huggingface/config/fsdp_config.json](examples/huggingface/config/fsdp_config.json)
- [examples/huggingface/launch_on_modal.py](examples/huggingface/launch_on_modal.py)
- [examples/huggingface/requirements.txt](examples/huggingface/requirements.txt)
- [examples/huggingface/run_benchmarks.sh](examples/huggingface/run_benchmarks.sh)
- [examples/huggingface/run_gemma.sh](examples/huggingface/run_gemma.sh)
- [examples/huggingface/run_llama.sh](examples/huggingface/run_llama.sh)
- [examples/huggingface/run_qwen.sh](examples/huggingface/run_qwen.sh)
- [examples/huggingface/run_qwen2_vl.sh](examples/huggingface/run_qwen2_vl.sh)
- [examples/huggingface/training.py](examples/huggingface/training.py)
- [examples/huggingface/training_multimodal.py](examples/huggingface/training_multimodal.py)
- [examples/lightning/README.md](examples/lightning/README.md)
- [examples/lightning/requirements.txt](examples/lightning/requirements.txt)
- [examples/lightning/training.py](examples/lightning/training.py)
- [src/liger_kernel/transformers/__init__.py](src/liger_kernel/transformers/__init__.py)
- [src/liger_kernel/transformers/auto_model.py](src/liger_kernel/transformers/auto_model.py)
- [src/liger_kernel/transformers/monkey_patch.py](src/liger_kernel/transformers/monkey_patch.py)
- [src/liger_kernel/transformers/trainer_integration.py](src/liger_kernel/transformers/trainer_integration.py)
- [test/convergence/bf16/test_mini_models.py](test/convergence/bf16/test_mini_models.py)
- [test/convergence/bf16/test_mini_models_multimodal.py](test/convergence/bf16/test_mini_models_multimodal.py)
- [test/convergence/bf16/test_mini_models_with_logits.py](test/convergence/bf16/test_mini_models_with_logits.py)
- [test/convergence/fp32/test_mini_models.py](test/convergence/fp32/test_mini_models.py)
- [test/convergence/fp32/test_mini_models_multimodal.py](test/convergence/fp32/test_mini_models_multimodal.py)
- [test/convergence/fp32/test_mini_models_with_logits.py](test/convergence/fp32/test_mini_models_with_logits.py)
- [test/transformers/test_auto_model.py](test/transformers/test_auto_model.py)
- [test/transformers/test_monkey_patch.py](test/transformers/test_monkey_patch.py)
- [test/transformers/test_trainer_integration.py](test/transformers/test_trainer_integration.py)
- [test/utils.py](test/utils.py)

</details>



## Overview

Liger Kernel provides three primary integration patterns for applying optimized Triton kernels to HuggingFace Transformers models:

| Method | Entry Point | Timing | Configuration |
|--------|------------|--------|---------------|
| **AutoModel** | `AutoLigerKernelForCausalLM.from_pretrained()` | Pre-instantiation | Automatic via `MODEL_TYPE_TO_APPLY_LIGER_FN` registry |
| **Patching APIs** | `apply_liger_kernel_to_<model>()` | Pre- or post-instantiation | Boolean flags per kernel |
| **Direct Usage** | Individual kernel imports | Runtime | Manual module composition |

This page documents the mechanics of each pattern, implementation details for monkey patching, and integration considerations for distributed training frameworks (FSDP, DeepSpeed) and parameter-efficient fine-tuning (PEFT).

**Sources:** [README.md:101-125](), [src/liger_kernel/transformers/__init__.py:5-86]()

---

## Method 1: AutoLigerKernelForCausalLM

### Registry-Based Automatic Patching

The `AutoLigerKernelForCausalLM` class provides automatic model type detection and kernel application through a registry-based dispatch system.

**Title:** AutoModel Patching Flow with Registry Lookup

```mermaid
graph TD
    UserCode["AutoLigerKernelForCausalLM.from_pretrained(model_id)"] --> FromPretrained["from_pretrained() method"]
    FromPretrained --> LoadConfig["config = AutoConfig.from_pretrained(model_id)"]
    LoadConfig --> ExtractType["model_type = config.model_type"]
    ExtractType --> CallApply["_apply_liger_kernel(model_type, **kwargs)"]
    
    CallApply --> RegistryLookup["MODEL_TYPE_TO_APPLY_LIGER_FN[model_type]"]
    RegistryLookup --> GetFunc["apply_liger_kernel_to_X function"]
    GetFunc --> InspectSig["inspect.signature(func).parameters"]
    InspectSig --> FilterKwargs["Filter kwargs to match function signature"]
    FilterKwargs --> ExecutePatch["func(**filtered_kwargs)"]
    
    ExecutePatch --> PatchModule["Modify transformers.models.X.modeling_X"]
    PatchModule --> LoadModel["AutoModelForCausalLM.from_pretrained(model_id)"]
    LoadModel --> ReturnModel["Return patched model instance"]
```

**Registry Structure:** The `MODEL_TYPE_TO_APPLY_LIGER_FN` dictionary at [src/liger_kernel/transformers/monkey_patch.py:1722-1746]() maps HuggingFace model types to patching functions.

**Implementation Details:** The `_apply_liger_kernel()` function at [src/liger_kernel/transformers/monkey_patch.py:1783-1824]() performs:
1. **Model type lookup:** Retrieves the patching function from the registry.
2. **Signature inspection:** Uses `inspect.signature()` to determine valid parameters.
3. **Keyword argument filtering:** Removes `kwargs` not accepted by the target function.
4. **Function invocation:** Calls the model-specific `apply_liger_kernel_to_X()` function.

**Supported Model Types:** `llama`, `mistral`, `mixtral`, `gemma`, `gemma2`, `gemma3`, `phi3`, `qwen2`, `qwen2_vl`, `mllama`, `llama4`, `granite`, `olmo2`, `glm4`, `internvl`, `falcon_h1`, `smollm3`, `llava`, `paligemma`, `gpt_oss`, `hunyuan_v1_dense`, `exaone4`, `smolvlm`, and more.

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:1722-1746](), [src/liger_kernel/transformers/monkey_patch.py:1783-1824](), [test/transformers/test_auto_model.py:10-50]()

---

## Method 2: Model-Specific Patching APIs

### Patching Function Catalog

**Title:** Model-Specific Patching Functions and Target Modules

```mermaid
graph TB
    subgraph "Patching APIs"
        LlamaAPI["apply_liger_kernel_to_llama"]
        MistralAPI["apply_liger_kernel_to_mistral"]
        GemmaAPI["apply_liger_kernel_to_gemma"]
        Qwen2API["apply_liger_kernel_to_qwen2"]
        Phi3API["apply_liger_kernel_to_phi3"]
        MllamaAPI["apply_liger_kernel_to_mllama"]
    end
    
    subgraph "Module-Level Targets"
        LlamaModule["transformers.models.llama.modeling_llama"]
        MistralModule["transformers.models.mistral.modeling_mistral"]
        MllamaModule["transformers.models.mllama.modeling_mllama"]
    end
    
    subgraph "Class Replacements"
        RMSNormClass["LlamaRMSNorm = LigerRMSNorm"]
        MLPClass["LlamaMLP = LigerSwiGLUMLP"]
        RoPEFunc["apply_rotary_pos_emb = liger_rotary_pos_emb"]
        ForwardMethod["LlamaForCausalLM.forward = llama_lce_forward"]
    end
    
    subgraph "Instance-Level Targets"
        ModelInstance["model: PreTrainedModel"]
        BaseModel["model.model or model.base_model_prefix"]
        Layers["model.model.layers[]"]
        ModuleInstances["norm, mlp, input_layernorm, etc."]
    end
    
    LlamaAPI -->|"model=None"| LlamaModule
    LlamaAPI -->|"model!=None"| ModelInstance
    MistralAPI -->|"model=None"| MistralModule
    MllamaAPI -->|"model=None"| MllamaModule
    
    LlamaModule --> RMSNormClass
    LlamaModule --> MLPClass
    LlamaModule --> RoPEFunc
    LlamaModule --> ForwardMethod
    
    ModelInstance --> BaseModel
    BaseModel --> Layers
    Layers --> ModuleInstances
    ModuleInstances -->|"_bind_method_to_module"| RMSNormClass
```

### Class-Level Patching (Pre-Instantiation)
Class-level patching modifies module classes before model instantiation. This ensures all subsequently created model instances use Liger kernels.

**Implementation Pattern [src/liger_kernel/transformers/monkey_patch.py:219-275]():**
```python
if rope:
    modeling_llama.apply_rotary_pos_emb = liger_rotary_pos_emb
if rms_norm:
    modeling_llama.LlamaRMSNorm = LigerRMSNorm
if swiglu:
    modeling_llama.LlamaMLP = LigerSwiGLUMLP
if fused_linear_cross_entropy:
    modeling_llama.LlamaForCausalLM.forward = llama_lce_forward
```

### Instance-Level Patching (Post-Instantiation)
Instance-level patching modifies existing model instances by rebinding methods on already-instantiated modules. This is required for models that have already been loaded or for specific distributed training setups.

**Traversal Logic [src/liger_kernel/transformers/monkey_patch.py:279-294]():**
The `_bind_method_to_module()` helper at [src/liger_kernel/transformers/monkey_patch.py:63-65]() uses Python's descriptor protocol to bind methods to specific instances:
```python
def _bind_method_to_module(module, method_name: str, new_method: Callable):
    module.__dict__[method_name] = new_method.__get__(module, module.__class__)
```

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:63-65](), [src/liger_kernel/transformers/monkey_patch.py:219-294](), [test/transformers/test_monkey_patch.py:415-453]()

---

## Method 3: Direct Kernel Usage

Direct usage allows developers to integrate Liger kernels into custom model architectures or research scripts by importing individual modules.

**Title:** Directly Importable Kernel Modules by Category

```mermaid
graph LR
    subgraph "Normalization"
        RMSNorm["LigerRMSNorm"]
        LayerNorm["LigerLayerNorm"]
        PolyNorm["LigerPolyNorm"]
    end
    
    subgraph "Activation Functions"
        SwiGLU["LigerSwiGLUMLP"]
        GeGLU["LigerGEGLUMLP"]
        Phi3SwiGLU["LigerPhi3SwiGLUMLP"]
    end
    
    subgraph "Loss Functions"
        CE["LigerCrossEntropyLoss"]
        FusedCE["LigerFusedLinearCrossEntropyLoss"]
        KL["LigerKLDIVLoss"]
        TVD["LigerTVDLoss"]
    end
    
    subgraph "Attention"
        MultiToken["LigerMultiTokenAttention"]
        Softmax["LigerSoftmax"]
    end
```

**Import Locations:** All kernels are exposed via the package `__init__` file at [src/liger_kernel/transformers/__init__.py:6-37]().

**Post-Training/Alignment Kernels:**
Optimized kernels for DPO, ORPO, and SimPO are available in the `chunked_loss` subpackage, providing up to 80% memory savings for alignment tasks [README.md:65-69](), [README.md:92-99]().

**Sources:** [src/liger_kernel/transformers/__init__.py:6-37](), [README.md:92-99]()

---

## Integration with Distributed Frameworks and PEFT

### HuggingFace Trainer Integration
Liger Kernel integrates seamlessly with the HuggingFace `Trainer` via `AutoLigerKernelForCausalLM` or manual patching before training begins.

**Example Implementation [examples/huggingface/training.py:79]():**
The `Trainer` is initialized with a model that has already been patched, either through the `AutoModel` wrapper or by calling `apply_liger_kernel_to_*` prior to `Trainer(model=model, ...)`.

### PEFT (Parameter-Efficient Fine-Tuning)
Instance-level patching handles PEFT `ModulesToSaveWrapper` by unwrapping the module and patching both the adapter and the original module.

**PEFT Unwrapping Logic [src/liger_kernel/transformers/monkey_patch.py:71-91]():**
```python
if PEFT_AVAILABLE and isinstance(module, peft.utils.other.ModulesToSaveWrapper):
    # Patch both the adapter (default) and the original frozen module
    _bind_method_to_module(module.modules_to_save.default, "forward", LigerRMSNorm.forward)
    _bind_method_to_module(module.original_module, "forward", LigerRMSNorm.forward)
```

### Distributed Training (FSDP & DeepSpeed)
For FSDP and DeepSpeed ZeRO-3, models must be patched **before** being wrapped by the distributed engine.

**FSDP Timing Example [examples/lightning/training.py:78-83]():**
```python
# In configure_model, before FSDP wrapping occurs
self.model = AutoLigerKernelForCausalLM.from_pretrained(
    self.args.model, use_cache=False
)
```

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:71-91](), [examples/huggingface/training.py:79](), [examples/lightning/training.py:78-83]()

---

## Version Compatibility

Liger Kernel maintains compatibility across different `transformers` versions, specifically handling changes in label shifting and gradient accumulation.

**Version Constraints [src/liger_kernel/transformers/monkey_patch.py:53-60]():**
- Requires `transformers >= 4.52.0`.
- Handles breaking changes in `transformers v5.0.0+`.

**Model-Specific Forward Variants:**
Models like Llama use different `lce_forward` implementations depending on the `transformers` version to ensure correct loss calculation and gradient alignment [src/liger_kernel/transformers/monkey_patch.py:26-30](), [test/utils.py:40-46]().

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:53-60](), [test/utils.py:40-46]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/liger_kernel/transformers/__init__.py](src/liger_kernel/transformers/__init__.py)
- [src/liger_kernel/transformers/model/gemma.py](src/liger_kernel/transformers/model/gemma.py)
- [src/liger_kernel/transformers/model/gemma2.py](src/liger_kernel/transformers/model/gemma2.py)
- [src/liger_kernel/transformers/model/llama.py](src/liger_kernel/transformers/model/llama.py)
- [src/liger_kernel/transformers/model/mistral.py](src/liger_kernel/transformers/model/mistral.py)
- [src/liger_kernel/transformers/model/mixtral.py](src/liger_kernel/transformers/model/mixtral.py)
- [src/liger_kernel/transformers/model/mllama.py](src/liger_kernel/transformers/model/mllama.py)
- [src/liger_kernel/transformers/model/olmo2.py](src/liger_kernel/transformers/model/olmo2.py)
- [src/liger_kernel/transformers/model/phi3.py](src/liger_kernel/transformers/model/phi3.py)
- [src/liger_kernel/transformers/model/qwen2.py](src/liger_kernel/transformers/model/qwen2.py)
- [src/liger_kernel/transformers/model/qwen2_5_vl.py](src/liger_kernel/transformers/model/qwen2_5_vl.py)
- [src/liger_kernel/transformers/model/qwen2_vl.py](src/liger_kernel/transformers/model/qwen2_vl.py)
- [src/liger_kernel/transformers/monkey_patch.py](src/liger_kernel/transformers/monkey_patch.py)
- [test/convergence/bf16/test_mini_models.py](test/convergence/bf16/test_mini_models.py)
- [test/convergence/bf16/test_mini_models_multimodal.py](test/convergence/bf16/test_mini_models_multimodal.py)
- [test/convergence/bf16/test_mini_models_with_logits.py](test/convergence/bf16/test_mini_models_with_logits.py)
- [test/convergence/fp32/test_mini_models.py](test/convergence/fp32/test_mini_models.py)
- [test/convergence/fp32/test_mini_models_multimodal.py](test/convergence/fp32/test_mini_models_multimodal.py)
- [test/convergence/fp32/test_mini_models_with_logits.py](test/convergence/fp32/test_mini_models_with_logits.py)
- [test/transformers/test_monkey_patch.py](test/transformers/test_monkey_patch.py)
- [test/utils.py](test/utils.py)

</details>



## Purpose and Scope

This document describes the core architectural components that enable Liger-Kernel's seamless integration with HuggingFace Transformers. It covers the three integration patterns, the monkey patching mechanism, and how class-level and instance-level modifications work together to replace standard Transformers components with optimized Triton kernels.

For information about individual kernel implementations (RMSNorm, SwiGLU, etc.), see [Optimized Kernels](#4). For details on the chunked loss system used in post-training, see [Chunked Loss System (FlexChunkLoss)](#5).

## Integration Patterns Overview

Liger-Kernel provides three approaches for integrating optimizations into existing models, each offering different levels of automation and control:

### Pattern Comparison

| Pattern | Use Case | API Entry Point | Control Level |
|---------|----------|-----------------|---------------|
| **Automatic** | Quick integration with zero code changes | `AutoLigerKernelForCausalLM.from_pretrained()` | Low (uses defaults) |
| **Explicit** | Fine-grained control over which kernels to apply | `apply_liger_kernel_to_llama()`, `apply_liger_kernel_to_mistral()`, etc. | High (per-kernel flags) |
| **Direct** | Custom model architectures or specific layer replacement | `LigerRMSNorm`, `LigerSwiGLUMLP`, etc. | Maximum (manual composition) |

```mermaid
graph TB
    subgraph "Integration Pattern 1: Automatic"
        A1["AutoLigerKernelForCausalLM.from_pretrained()"]
        A2["_apply_liger_kernel(model_type)"]
        A3["MODEL_TYPE_TO_APPLY_LIGER_FN[model_type]"]
        A1 --> A2 --> A3
    end
    
    subgraph "Integration Pattern 2: Explicit"
        B1["apply_liger_kernel_to_llama(rope=True, swiglu=True, ...)"]
        B2["modeling_llama.LlamaRMSNorm = LigerRMSNorm"]
        B3["modeling_llama.LlamaMLP = LigerSwiGLUMLP"]
        B1 --> B2
        B1 --> B3
    end
    
    subgraph "Integration Pattern 3: Direct"
        C1["from liger_kernel.transformers import LigerRMSNorm"]
        C2["norm = LigerRMSNorm(hidden_size=4096)"]
        C1 --> C2
    end
    
    subgraph "Resulting Model"
        D["LlamaForCausalLM instance with Liger optimizations"]
    end
    
    A3 --> D
    B3 --> D
    C2 --> D
```

**Sources**: [src/liger_kernel/transformers/monkey_patch.py:1740-1830](), [src/liger_kernel/transformers/__init__.py:6-86]()

## Architecture Layers

The system is organized into distinct layers that handle different aspects of integration:

```mermaid
graph TB
    subgraph "Layer 1: User API"
        L1A["AutoLigerKernelForCausalLM"]
        L1B["apply_liger_kernel_to_*"]
        L1C["Direct imports: LigerRMSNorm, LigerSwiGLUMLP"]
    end
    
    subgraph "Layer 2: Registration & Routing"
        L2A["MODEL_TYPE_TO_APPLY_LIGER_FN registry"]
        L2B["_apply_liger_kernel()"]
        L2C["_apply_liger_kernel_to_instance()"]
    end
    
    subgraph "Layer 3: Patching Logic"
        L3A["Class-level patching: modeling_llama.LlamaRMSNorm = LigerRMSNorm"]
        L3B["Instance-level patching: _patch_rms_norm_module()"]
        L3C["Forward method replacement: LlamaForCausalLM.forward = llama_lce_forward"]
    end
    
    subgraph "Layer 4: HuggingFace Transformers"
        L4A["transformers.models.llama.modeling_llama"]
        L4B["LlamaForCausalLM, LlamaRMSNorm, LlamaMLP"]
    end
    
    subgraph "Layer 5: Optimized Kernels"
        L5A["LigerRMSNorm.forward"]
        L5B["LigerSwiGLUMLP.forward"]
        L5C["llama_lce_forward"]
        L5D["Triton kernels: @triton.jit"]
    end
    
    L1A --> L2B
    L1B --> L2A
    L1C --> L5A
    
    L2B --> L2A
    L2C --> L3B
    L2A --> L3A
    L2A --> L3C
    
    L3A --> L4A
    L3B --> L4B
    L3C --> L4B
    
    L4B --> L5A
    L4B --> L5B
    L4B --> L5C
    
    L5A --> L5D
    L5B --> L5D
    L5C --> L5D
```

**Sources**: [src/liger_kernel/transformers/monkey_patch.py:63-101](), [src/liger_kernel/transformers/monkey_patch.py:1740-1830]()

## Monkey Patching Mechanism

### Registry-Based Model Type Mapping

The `MODEL_TYPE_TO_APPLY_LIGER_FN` dictionary serves as the central registry that maps HuggingFace model types to their corresponding patching functions. This enables automatic detection and patching in `AutoLigerKernelForCausalLM`.

```mermaid
graph LR
    subgraph "Model Type Registry"
        R1["MODEL_TYPE_TO_APPLY_LIGER_FN"]
        R2["'llama': apply_liger_kernel_to_llama"]
        R3["'mistral': apply_liger_kernel_to_mistral"]
        R4["'gemma': apply_liger_kernel_to_gemma"]
        R5["'qwen2': apply_liger_kernel_to_qwen2"]
        R1 --> R2
        R1 --> R3
        R1 --> R4
        R1 --> R5
    end
    
    subgraph "Detection Flow"
        D1["model.config.model_type"]
        D2["Registry lookup"]
        D3["Apply function with kwargs"]
    end
    
    R1 --> D2
    D1 --> D2
    D2 --> D3
```

The registry is populated with dozens of model types including Llama, Mistral, Mixtral, Gemma, Qwen2, Phi3, and many others. Each entry maps to a specific function that knows how to patch that model architecture.

**Sources**: [src/liger_kernel/transformers/monkey_patch.py:1850-1920](), [test/transformers/test_monkey_patch.py:43-46]()

### Class-Level Patching

Class-level patching modifies the module definitions before any instances are created. This is the primary mechanism for pre-instantiation optimization.

**Example: Llama Model Patching**

```mermaid
graph TB
    subgraph "Before Patching"
        B1["modeling_llama.LlamaRMSNorm"]
        B2["modeling_llama.LlamaMLP"]
        B3["modeling_llama.apply_rotary_pos_emb"]
    end
    
    subgraph "Patching Operations"
        P1["modeling_llama.LlamaRMSNorm = LigerRMSNorm"]
        P2["modeling_llama.LlamaMLP = LigerSwiGLUMLP"]
        P3["modeling_llama.apply_rotary_pos_emb = liger_rotary_pos_emb"]
        P4["modeling_llama.LlamaForCausalLM.forward = llama_lce_forward"]
    end
    
    subgraph "After Patching"
        A1["LlamaForCausalLM.from_pretrained()"]
        A2["Model instance uses Liger kernels automatically"]
    end
    
    B1 --> P1
    B2 --> P2
    B3 --> P3
    P1 --> A1
    P2 --> A1
    P3 --> A1
    P4 --> A1
    A1 --> A2
```

The key insight is that patching occurs at the module level (e.g., `transformers.models.llama.modeling_llama`), so when `LlamaForCausalLM.from_pretrained()` is called, it automatically uses the replaced classes.

**Sources**: [src/liger_kernel/transformers/monkey_patch.py:23-31](), [src/liger_kernel/transformers/monkey_patch.py:63-101]()

### Instance-Level Patching

Instance-level patching is used when the model has already been instantiated. This is necessary for scenarios like loading a pre-trained model and then applying optimizations, or when working with PEFT (Parameter-Efficient Fine-Tuning) wrapped modules.

```mermaid
graph TB
    subgraph "Instance Patching Flow"
        I1["model = LlamaForCausalLM.from_pretrained()"]
        I2["apply_liger_kernel_to_llama(model=model)"]
        I3["_patch_rms_norm_module(model.model.norm)"]
        I4["for layer in model.model.layers:"]
        I5["_patch_swiglu_module(layer.mlp)"]
        I6["_patch_rms_norm_module(layer.input_layernorm)"]
    end
    
    subgraph "Module Patching Details"
        M1["_bind_method_to_module()"]
        M2["module.forward = LigerRMSNorm.forward"]
        M3["module.extra_repr = LigerRMSNorm.extra_repr"]
        M4["Set attributes: offset, casting_mode, variance_epsilon"]
    end
    
    I1 --> I2
    I2 --> I3
    I2 --> I4
    I4 --> I5
    I4 --> I6
    
    I3 --> M1
    I5 --> M1
    I6 --> M1
    M1 --> M2
    M1 --> M3
    M1 --> M4
```

**Key Functions for Instance Patching:**

| Function | Purpose | File Location |
|----------|---------|---------------|
| `_bind_method_to_module()` | Binds a new method to a module instance | [src/liger_kernel/transformers/monkey_patch.py:63-65]() |
| `_patch_rms_norm_module()` | Patches RMSNorm instances with Liger implementation | [src/liger_kernel/transformers/monkey_patch.py:68-101]() |
| `_patch_layer_norm_module()` | Patches LayerNorm instances | [src/liger_kernel/transformers/monkey_patch.py:103-128]() |

**Sources**: [src/liger_kernel/transformers/monkey_patch.py:63-128](), [src/liger_kernel/transformers/monkey_patch.py:1770-1830]()

### PEFT Integration

Liger-Kernel provides special handling for PEFT (Parameter-Efficient Fine-Tuning) wrapped modules, specifically `ModulesToSaveWrapper`. When patching, both the `modules_to_save.default` and `original_module` attributes are updated to ensure consistency.

```mermaid
graph TB
    subgraph "PEFT Wrapped Module"
        P1["ModulesToSaveWrapper"]
        P2["modules_to_save.default"]
        P3["original_module"]
    end
    
    subgraph "Patching Logic"
        L1["if isinstance(module, peft.utils.other.ModulesToSaveWrapper):"]
        L2["Patch modules_to_save.default"]
        L3["Patch original_module"]
        L4["else: Patch module directly"]
    end
    
    subgraph "Patched Attributes"
        A1["forward method"]
        A2["extra_repr method"]
        A3["Configuration attributes"]
    end
    
    P1 --> L1
    L1 --> L2
    L1 --> L3
    L1 --> L4
    
    L2 --> P2
    L3 --> P3
    
    P2 --> A1
    P2 --> A2
    P2 --> A3
    P3 --> A1
    P3 --> A2
    P3 --> A3
```

**Sources**: [src/liger_kernel/transformers/monkey_patch.py:71-91](), [src/liger_kernel/transformers/monkey_patch.py:106-127]()

## Forward Method Replacement

A critical optimization is replacing the `forward` method of `*ForCausalLM` classes with fused linear cross-entropy implementations (`lce_forward` functions). This avoids materializing large vocabulary-sized logit tensors.

### Model-Specific lce_forward Implementations

Each supported model has its own `lce_forward` function that handles model-specific details like:
- Attention mask handling
- Logit scaling
- Cache management
- FSDP integration via `_FSDPForwardRedirection`
- Multimodal token handling

```mermaid
graph LR
    subgraph "lce_forward Variants"
        L1["llama_lce_forward"]
        L2["mistral_lce_forward"]
        L3["gemma_lce_forward"]
        L4["qwen2_lce_forward"]
        L5["phi3_lce_forward"]
    end
    
    subgraph "Model Classes"
        M1["LlamaForCausalLM"]
        M2["MistralForCausalLM"]
        M3["GemmaForCausalLM"]
        M4["Qwen2ForCausalLM"]
        M5["Phi3ForCausalLM"]
    end
    
    subgraph "Optimization"
        O1["LigerFusedLinearCrossEntropyLoss"]
        O2["Avoids logit materialization"]
        O3["Chunks computation"]
    end
    
    L1 --> M1
    L2 --> M2
    L3 --> M3
    L4 --> M4
    L5 --> M5
    
    M1 --> O1
    M2 --> O1
    M3 --> O1
    M4 --> O1
    M5 --> O1
    
    O1 --> O2
    O1 --> O3
```

**Sources**: [src/liger_kernel/transformers/model/llama.py:24-156](), [src/liger_kernel/transformers/monkey_patch.py:23-31]()

## Parameter Filtering

The `_apply_liger_kernel()` and `_apply_liger_kernel_to_instance()` functions implement intelligent parameter filtering to ensure only valid keyword arguments are passed to model-specific patching functions.

```mermaid
graph TB
    subgraph "Parameter Filtering Flow"
        F1["User kwargs: rope=True, swiglu=True, foobar=True"]
        F2["inspect.signature(apply_liger_kernel_to_llama)"]
        F3["Filter valid parameters"]
        F4["Call with: rope=True, swiglu=True"]
    end
    
    subgraph "Implementation"
        I1["supported_kwargs = set(inspect.signature(fn).parameters)"]
        I2["valid_kwargs = supported_kwargs & provided_kwargs"]
        I3["fn(**valid_kwargs)"]
    end
    
    F1 --> F2
    F2 --> F3
    F3 --> F4
    
    F2 --> I1
    I1 --> I2
    I2 --> I3
```

**Sources**: [src/liger_kernel/transformers/monkey_patch.py:1740-1830](), [test/transformers/test_monkey_patch.py:44-46]()

## Multimodal Model Handling

Multimodal models like Llava, MLlama, and Qwen2-VL require special handling because they combine multiple sub-models (e.g., text model + vision model). Liger-Kernel provides specific `lce_forward` implementations for these, such as `llava_lce_forward` and `qwen2vl_mrope`.

For details, see [Multimodal Model Support](#3.4).

**Sources**: [src/liger_kernel/transformers/monkey_patch.py:24](), [src/liger_kernel/transformers/monkey_patch.py:32](), [test/convergence/bf16/test_mini_models_multimodal.py:15-30]()

## Design Patterns

### Pattern 1: Non-Invasive Optimization

Liger-Kernel modifications happen at import time or through explicit function calls, never requiring changes to model code or training scripts.

### Pattern 2: Selective Optimization

Each `apply_liger_kernel_to_*` function accepts boolean flags for individual components, allowing fine-grained control over `rope`, `rms_norm`, `swiglu`, and `fused_linear_cross_entropy`.

### Pattern 3: Method Binding

The `_bind_method_to_module()` helper ensures methods are properly bound to instances, allowing `self` to work correctly when replacing `forward` or `extra_repr`.

**Sources**: [src/liger_kernel/transformers/monkey_patch.py:63-65](), [src/liger_kernel/transformers/monkey_patch.py:86-91]()

## Testing Strategy

The architecture includes comprehensive testing at multiple levels:
1. **Unit Tests**: Verifying patching API behavior and registry lookups.
2. **Convergence Tests**: Ensuring patched models produce identical results to vanilla Transformers in both FP32 and BF16.
3. **Multimodal Tests**: Validating complex vision-language model integrations.

**Sources**: [test/transformers/test_monkey_patch.py:1-46](), [test/convergence/bf16/test_mini_models.py:27-63](), [test/convergence/bf16/test_mini_models_multimodal.py:15-30]()

---

# Page: Monkey Patching System

# Monkey Patching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/liger_kernel/transformers/__init__.py](src/liger_kernel/transformers/__init__.py)
- [src/liger_kernel/transformers/layer_norm.py](src/liger_kernel/transformers/layer_norm.py)
- [src/liger_kernel/transformers/monkey_patch.py](src/liger_kernel/transformers/monkey_patch.py)
- [src/liger_kernel/triton/monkey_patch.py](src/liger_kernel/triton/monkey_patch.py)
- [test/convergence/bf16/test_mini_models.py](test/convergence/bf16/test_mini_models.py)
- [test/convergence/bf16/test_mini_models_multimodal.py](test/convergence/bf16/test_mini_models_multimodal.py)
- [test/convergence/bf16/test_mini_models_with_logits.py](test/convergence/bf16/test_mini_models_with_logits.py)
- [test/convergence/fp32/test_mini_models.py](test/convergence/fp32/test_mini_models.py)
- [test/convergence/fp32/test_mini_models_multimodal.py](test/convergence/fp32/test_mini_models_multimodal.py)
- [test/convergence/fp32/test_mini_models_with_logits.py](test/convergence/fp32/test_mini_models_with_logits.py)
- [test/transformers/test_monkey_patch.py](test/transformers/test_monkey_patch.py)
- [test/utils.py](test/utils.py)

</details>



## Overview

The monkey patching system is the core mechanism that enables Liger Kernel to replace HuggingFace Transformers implementations with optimized Triton kernels. It operates by dynamically modifying Python module definitions or existing model instances at runtime, enabling transparent kernel replacement without requiring user code changes.

This page documents the patching mechanism, dual patching modes (global vs instance), three types of patching targets (classes, functions, forward methods), and version-dependent implementations.

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:1-1616]()

---

## Entry Points and Registry

The system provides two entry points that access a centralized model registry:

```mermaid
graph TD
    UserCode["User Code"]
    
    subgraph "Entry Points"
        ApplyKernel["_apply_liger_kernel(model_type, **kwargs)"]
        ApplyInstance["_apply_liger_kernel_to_instance(model, **kwargs)"]
    end
    
    subgraph "Model Type Registry"
        Registry["MODEL_TYPE_TO_APPLY_LIGER_FN"]
        Registry --> LlamaFn["apply_liger_kernel_to_llama"]
        Registry --> MistralFn["apply_liger_kernel_to_mistral"]
        Registry --> GemmaFn["apply_liger_kernel_to_gemma"]
        Registry --> OtherFns["... 30+ other models"]
    end
    
    subgraph "Patching Targets"
        HFModules["transformers.models.*"]
        HFModules --> ModelingLlama["modeling_llama"]
        HFModules --> ModelingMistral["modeling_mistral"]
        HFModules --> ModelingGemma["modeling_gemma"]
    end
    
    subgraph "Liger Implementations"
        LigerKernels["Liger Kernel Implementations"]
        LigerKernels --> LigerRMSNorm["LigerRMSNorm"]
        LigerKernels --> LigerSwiGLUMLP["LigerSwiGLUMLP"]
        LigerKernels --> LigerRotary["liger_rotary_pos_emb"]
        LigerKernels --> LigerLCE["llama_lce_forward"]
    end
    
    UserCode --> ApplyKernel
    UserCode --> ApplyInstance
    
    ApplyKernel --> Registry
    ApplyInstance --> Registry
    
    LlamaFn --> ModelingLlama
    ModelingLlama -.->|"replaces classes/functions"| LigerKernels
    
    style ApplyKernel fill:#f9f9f9
    style ApplyInstance fill:#f9f9f9
    style Registry fill:#e8e8e8
```

The `MODEL_TYPE_TO_APPLY_LIGER_FN` registry maps model type strings (e.g., `"llama"`, `"mistral"`) to their corresponding patching functions. Each patching function encapsulates model-specific knowledge of which HuggingFace components to replace.

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:1575-1616]()

---

## Dual Patching Modes

The system supports two patching modes depending on when patching occurs relative to model instantiation:

### Global (Module-Level) Patching

Global patching modifies Python module definitions before model instantiation. This is the primary and most efficient mode, as all subsequently created model instances automatically use the patched implementations.

```mermaid
graph LR
    subgraph "Before Patching"
        HFClass["transformers.models.llama.LlamaRMSNorm"]
        HFForward["HuggingFace forward implementation"]
        HFClass --> HFForward
    end
    
    subgraph "Patching Operation"
        PatchFunc["apply_liger_kernel_to_llama(rms_norm=True)"]
        Assignment["modeling_llama.LlamaRMSNorm = LigerRMSNorm"]
    end
    
    subgraph "After Patching"
        LigerClass["transformers.models.llama.LlamaRMSNorm"]
        LigerForward["LigerRMSNorm.forward (Triton kernel)"]
        LigerClass --> LigerForward
    end
    
    HFClass --> PatchFunc
    PatchFunc --> Assignment
    Assignment --> LigerClass
```

**Example:** When `apply_liger_kernel_to_llama()` executes before instantiation:

```python
# Modifies the module-level definitions
modeling_llama.LlamaRMSNorm = LigerRMSNorm
modeling_llama.LlamaMLP = LigerSwiGLUMLP  
modeling_llama.apply_rotary_pos_emb = liger_rotary_pos_emb
modeling_llama.LlamaForCausalLM.forward = llama_lce_forward

# All subsequent instantiations use Liger kernels
model = LlamaForCausalLM(config)  # Already patched
```

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:219-277]()

### Instance (Object-Level) Patching

Instance patching modifies already-instantiated model objects by rebinding methods directly to instance `__dict__`. This mode is used when models exist before patching functions are called, or when used with `model` parameter.

```mermaid
graph TD
    subgraph "Instance Patching Flow"
        Model["PreTrainedModel instance"]
        BaseModel["base_model (LlamaModel)"]
        Layers["model.layers[i]"]
        
        Model --> BaseModel
        BaseModel --> Layers
    end
    
    subgraph "Patching Operations"
        BindForward["_bind_method_to_module(module, 'forward', LigerRMSNorm.forward)"]
        BindRepr["_bind_method_to_module(module, 'extra_repr', LigerRMSNorm.extra_repr)"]
        SetAttrs["Set module.variance_epsilon, module.in_place, etc."]
    end
    
    subgraph "Helper Function"
        BindHelper["_bind_method_to_module(module, method_name, new_method)"]
        GetBound["new_method.__get__(module, module.__class__)"]
    end
    
    Layers --> BindForward
    BindForward --> BindHelper
    BindHelper --> GetBound
    
    style BindHelper fill:#e8e8e8
```

**Method Binding Mechanism:**

```python
# From src/liger_kernel/transformers/monkey_patch.py:63-65
def _bind_method_to_module(module, method_name: str, new_method: Callable):
    # Binds a new method to a module instance so that self is passed as the first argument
    module.__dict__[method_name] = new_method.__get__(module, module.__class__)
```

The `__get__` descriptor protocol creates a bound method that correctly passes `self` to the new implementation.

**Example:** When `model` parameter is provided:

```python
# Patches both module definitions AND existing instance
apply_liger_kernel_to_llama(model=existing_model)

# Instance patching traverses the model tree
base_model = existing_model.model  # Get LlamaModel
_patch_rms_norm_module(base_model.norm)  # Patch final norm
for layer in base_model.layers:
    _patch_swiglu_module(layer.mlp, LigerSwiGLUMLP)  # Patch MLP
    _patch_rms_norm_module(layer.input_layernorm)  # Patch layer norms
    _patch_rms_norm_module(layer.post_attention_layernorm)
```

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:63-65](), [src/liger_kernel/transformers/monkey_patch.py:279-294]()

---

## Three Types of Patching Targets

The monkey patching system replaces three distinct types of code entities:

### 1. Class Replacements

Entire class definitions are replaced at the module level. This is the most common pattern for `nn.Module` subclasses.

**Title: Class Replacement Pattern**

```mermaid
graph LR
    Before["modeling_llama.LlamaRMSNorm"]
    Patch["modeling_llama.LlamaRMSNorm = LigerRMSNorm"]
    After["modeling_llama.LlamaRMSNorm"]
    
    Before -->|"apply_liger_kernel_to_llama(rms_norm=True)"| Patch
    Patch --> After
    
    HFForward["HuggingFace forward()"]
    LigerForward["LigerRMSNorm.forward()"]
    
    Before --> HFForward
    After --> LigerForward
```

**Common class replacements:**

| Original HuggingFace Class | Liger Replacement | Models |
|---------------------------|-------------------|---------|
| `LlamaRMSNorm` | `LigerRMSNorm` | Llama, Mistral, Qwen |
| `LlamaMLP` | `LigerSwiGLUMLP` | Llama, Mistral, Qwen |
| `GemmaMLP` | `LigerGEGLUMLP` | Gemma |
| `Phi3MLP` | `LigerPhi3SwiGLUMLP` | Phi3 |
| `LayerNorm` | `LigerLayerNorm` | Vision models |

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:252-255]()

### 2. Function Replacements

Standalone functions (not class methods) are replaced by assigning new functions to module attributes.

**Title: Function Replacement Pattern**

```mermaid
graph LR
    Before["modeling_llama.apply_rotary_pos_emb"]
    Patch["modeling_llama.apply_rotary_pos_emb = liger_rotary_pos_emb"]
    After["modeling_llama.apply_rotary_pos_emb"]
    
    Before -->|"apply_liger_kernel_to_llama(rope=True)"| Patch
    Patch --> After
    
    HFRoPE["HuggingFace RoPE implementation"]
    LigerRoPE["liger_rotary_pos_emb (Triton)"]
    
    Before --> HFRoPE
    After --> LigerRoPE
```

**Common function replacements:**

| Original Function | Liger Replacement | Purpose |
|------------------|-------------------|---------|
| `modeling_*.apply_rotary_pos_emb` | `liger_rotary_pos_emb` | Rotary position embeddings |
| `nn.functional.cross_entropy` | `liger_cross_entropy` | Cross-entropy loss |
| `modeling_qwen2_vl.apply_multimodal_rotary_pos_emb` | `liger_multimodal_rotary_pos_emb` | Multimodal RoPE |

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:250-251](), [src/liger_kernel/transformers/monkey_patch.py:258-261]()

### 3. Forward Method Replacements

Model forward methods are replaced to enable fused operations, particularly fused linear cross-entropy.

**Title: Forward Method Replacement for Fused Linear Cross-Entropy**

```mermaid
graph TD
    Model["LlamaForCausalLM"]
    
    subgraph "Standard Forward"
        StandardForward["def forward(self, input_ids, labels=None)"]
        ComputeHidden["hidden = self.model(input_ids)"]
        ComputeLogits["logits = self.lm_head(hidden)  # B×T×V materialized"]
        ComputeLoss["loss = F.cross_entropy(logits, labels)"]
        
        StandardForward --> ComputeHidden
        ComputeHidden --> ComputeLogits
        ComputeLogits --> ComputeLoss
    end
    
    subgraph "Liger Forward (llama_lce_forward)"
        LigerForward["def llama_lce_forward(self, input_ids, labels=None)"]
        LigerHidden["hidden = self.model(input_ids)"]
        FusedOp["loss = LigerFusedLinearCrossEntropyLoss()(self.lm_head.weight, hidden, labels)"]
        
        LigerForward --> LigerHidden
        LigerForward --> FusedOp
    end
    
    Model -->|"Standard"| StandardForward
    Model -->|"Patched"| LigerForward
    
    ComputeLogits -.->|"Memory: B×T×V"| Memory1["High Memory usage"]
    FusedOp -.->|"Memory: B×chunk×V"| Memory2["Low Memory usage"]
```

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:266-277](), [src/liger_kernel/transformers/model/llama.py:1-202]()

---

## Version-Dependent Implementations

### Transformers Version Compatibility

Liger Kernel requires `transformers >= 4.52.0` [src/liger_kernel/transformers/monkey_patch.py:53-58](). The system handles architectural differences between v4 and v5.

**Title: Version-Dependent Patching Logic**

```mermaid
graph TD
    CheckVersion{{"transformer_version >= 5.0.0?"}}
    
    subgraph "Transformers v5+"
        V5Logic["Uses v5 specific modeling patterns"]
    end
    
    subgraph "Transformers v4.x"
        V4Logic["Uses v4 specific modeling patterns"]
        RopeScaling["Explicit rope_scaling management"]
    end
    
    CheckVersion -->|"Yes"| V5Logic
    CheckVersion -->|"No"| V4Logic
    V4Logic --> RopeScaling
```

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:60-61](), [test/utils.py:40-47](), [test/utils.py:49-69]()

---

## Special Case Handling

### PEFT (Parameter-Efficient Fine-Tuning) Integration

When PEFT is used, modules are wrapped in `ModulesToSaveWrapper`. The patching system detects this and unwraps the modules to patch both the `modules_to_save.default` and `original_module`.

**Title: PEFT Wrapper Detection and Unwrapping**

```mermaid
graph TD
    Module["Module to patch"]
    Check{{"isinstance(module, ModulesToSaveWrapper)?"}}
    
    Module --> Check
    
    Check -->|"Yes (PEFT enabled)"| UnwrapDefault["Patch: module.modules_to_save.default"]
    Check -->|"Yes (PEFT enabled)"| UnwrapOriginal["Patch: module.original_module"]
    Check -->|"No (standard)"| DirectPatch["Patch: module directly"]
    
    UnwrapDefault --> SetAttrsDefault["Set attributes (offset, eps, etc.)"]
    UnwrapDefault --> BindMethodsDefault["Bind forward, extra_repr, _get_name"]
    
    UnwrapOriginal --> SetAttrsOrig["Set attributes"]
    UnwrapOriginal --> BindMethodsOrig["Bind methods"]
```

**Implementation:**

```python
# From src/liger_kernel/transformers/monkey_patch.py:71-91
if PEFT_AVAILABLE and isinstance(module, peft.utils.other.ModulesToSaveWrapper):
    module.modules_to_save.default.offset = offset
    # ... set other attributes ...
    _bind_method_to_module(module.modules_to_save.default, "forward", LigerRMSNorm.forward)
    _bind_method_to_module(module.original_module, "forward", LigerRMSNorm.forward)
```

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:68-91]()

---

## Instance Patching Helper Functions

The system provides specialized helper functions for patching different module types at the instance level:

### `_patch_rms_norm_module()`
Patches RMSNorm modules by setting attributes like `offset`, `casting_mode`, and `variance_epsilon`, then binding the Liger forward method.
**Sources:** [src/liger_kernel/transformers/monkey_patch.py:68-101]()

### `_patch_layer_norm_module()`
Patches LayerNorm modules, handling attribute mapping between HuggingFace's `normalized_shape` and Liger's `hidden_size`.
**Sources:** [src/liger_kernel/transformers/monkey_patch.py:103-134]()

---

## Model Registry and Keyword Filtering

### Registry Structure

The `MODEL_TYPE_TO_APPLY_LIGER_FN` dictionary maps model type strings to their patching functions:

```python
# From src/liger_kernel/transformers/monkey_patch.py:1575-1616
MODEL_TYPE_TO_APPLY_LIGER_FN = {
    "llama": apply_liger_kernel_to_llama,
    "mistral": apply_liger_kernel_to_mistral,
    "mixtral": apply_liger_kernel_to_mixtral,
    "gemma": apply_liger_kernel_to_gemma,
    "qwen2": apply_liger_kernel_to_qwen2,
    # ... over 30 models supported ...
}
```

### Keyword Argument Filtering

The `_apply_liger_kernel` entry point uses `inspect.signature()` to filter kwargs, ensuring only valid parameters are passed to model-specific patching functions.

**Title: Keyword Argument Filtering Flow**

```mermaid
graph TD
    Caller["User calls: _apply_liger_kernel('llama', rope=True, foobar=True)"]
    
    Lookup["Get: patch_func = MODEL_TYPE_TO_APPLY_LIGER_FN['llama']"]
    Inspect["Get: sig = inspect.signature(patch_func)"]
    
    Filter["Filter: valid_kwargs = {k: v for k, v in kwargs.items() if k in sig.parameters}"]
    
    ValidKwargs["valid_kwargs = {'rope': True}"]
    InvalidKwargs["Filtered out: 'foobar'"]
    
    Invoke["Call: patch_func(**valid_kwargs)"]
    
    Caller --> Lookup
    Lookup --> Inspect
    Inspect --> Filter
    Filter --> ValidKwargs
    Filter --> InvalidKwargs
    ValidKwargs --> Invoke
```

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:1544-1574]()

---

## Testing and Validation

The test suite validates patching by comparing source code of bound methods and verifying convergence.

**Title: Patching Validation Pattern**

```mermaid
graph TD
    Test["test_apply_liger_kernel_to_instance_for_llama"]
    Model["Instantiate AutoModelForCausalLM"]
    Patch["Call _apply_liger_kernel_to_instance"]
    Check["Verify inspect.getsource(model.forward) == liger_source"]
    
    Test --> Model
    Model --> Patch
    Patch --> Check
```

**Sources:** [test/transformers/test_monkey_patch.py:44-46](), [test/transformers/test_monkey_patch.py:277-310]()

---

## Complete Model Support Matrix

| Model Family | Patching Function | Kernels Applied |
|--------------|------------------|-----------------|
| Llama | `apply_liger_kernel_to_llama` | RoPE, RMSNorm, SwiGLU, FusedCE |
| Mistral | `apply_liger_kernel_to_mistral` | RoPE, RMSNorm, SwiGLU, FusedCE |
| Gemma | `apply_liger_kernel_to_gemma` | RoPE, RMSNorm, GeGLU, FusedCE |
| Qwen2 | `apply_liger_kernel_to_qwen2` | RoPE, RMSNorm, SwiGLU, FusedCE |
| Qwen2-VL | `apply_liger_kernel_to_qwen2_vl` | mMRoPE, RMSNorm, SwiGLU, FusedCE, LayerNorm |
| MLlama | `apply_liger_kernel_to_mllama` | RoPE, RMSNorm, SwiGLU, FusedCE, LayerNorm |

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:1575-1616](), [README.md:63-65]()

---

# Page: AutoLigerKernelForCausalLM

# AutoLigerKernelForCausalLM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/liger_kernel/transformers/__init__.py](src/liger_kernel/transformers/__init__.py)
- [src/liger_kernel/transformers/auto_model.py](src/liger_kernel/transformers/auto_model.py)
- [src/liger_kernel/transformers/monkey_patch.py](src/liger_kernel/transformers/monkey_patch.py)
- [src/liger_kernel/transformers/trainer_integration.py](src/liger_kernel/transformers/trainer_integration.py)
- [test/convergence/bf16/test_mini_models.py](test/convergence/bf16/test_mini_models.py)
- [test/convergence/bf16/test_mini_models_multimodal.py](test/convergence/bf16/test_mini_models_multimodal.py)
- [test/convergence/bf16/test_mini_models_with_logits.py](test/convergence/bf16/test_mini_models_with_logits.py)
- [test/convergence/fp32/test_mini_models.py](test/convergence/fp32/test_mini_models.py)
- [test/convergence/fp32/test_mini_models_multimodal.py](test/convergence/fp32/test_mini_models_multimodal.py)
- [test/convergence/fp32/test_mini_models_with_logits.py](test/convergence/fp32/test_mini_models_with_logits.py)
- [test/transformers/test_auto_model.py](test/transformers/test_auto_model.py)
- [test/transformers/test_monkey_patch.py](test/transformers/test_monkey_patch.py)
- [test/transformers/test_trainer_integration.py](test/transformers/test_trainer_integration.py)
- [test/utils.py](test/utils.py)

</details>



## Purpose and Scope

`AutoLigerKernelForCausalLM` is a drop-in replacement for HuggingFace's `AutoModelForCausalLM` that automatically detects the model architecture and applies appropriate Liger Kernel optimizations without requiring model-specific API imports. This class provides the simplest integration pattern for users who want to enable Liger Kernel optimizations with minimal code changes.

For explicit control over which kernels are applied to specific models, see [Integration Patterns](#2.2). For understanding the underlying monkey patching mechanism, see [Monkey Patching System](#3.1).

**Sources:** [README.md:179-189](), [src/liger_kernel/transformers/__init__.py:99-101]()

## Architecture Overview

The `AutoLigerKernelForCausalLM` acts as a wrapper around the standard HuggingFace `AutoModelForCausalLM`. When `from_pretrained` is called, it instantiates the model and then immediately invokes the internal patching registry to apply optimizations to that specific instance.

### Integration Flow

```mermaid
graph TB
    subgraph "User Code"
        USER["AutoLigerKernelForCausalLM.from_pretrained('model-id')"]
    end
    
    subgraph "AutoLigerKernelForCausalLM Wrapper"
        FROM_PRETRAINED["from_pretrained classmethod"]
        EXTRACT["Extract model_type from config"]
    end
    
    subgraph "Registry System"
        REGISTRY["MODEL_TYPE_TO_APPLY_LIGER_FN<br/>Dict[str, Callable]"]
        LOOKUP["Registry lookup using config.model_type"]
    end
    
    subgraph "Patching Functions (src/liger_kernel/transformers/monkey_patch.py)"
        APPLY_LLAMA["apply_liger_kernel_to_llama"]
        APPLY_MISTRAL["apply_liger_kernel_to_mistral"]
        APPLY_QWEN2["apply_liger_kernel_to_qwen2"]
        APPLY_OTHER["apply_liger_kernel_to_*<br/>(30+ architecture-specific functions)"]
    end
    
    subgraph "Model Instantiation"
        HF_AUTO["AutoModelForCausalLM.from_pretrained"]
        PATCHED_MODEL["Optimized Model Instance"]
    end
    
    USER --> FROM_PRETRAINED
    FROM_PRETRAINED --> HF_AUTO
    HF_AUTO --> EXTRACT
    EXTRACT --> LOOKUP
    LOOKUP --> REGISTRY
    REGISTRY --> APPLY_LLAMA
    REGISTRY --> APPLY_MISTRAL
    REGISTRY --> APPLY_QWEN2
    REGISTRY --> APPLY_OTHER
    APPLY_LLAMA --> PATCHED_MODEL
    APPLY_MISTRAL --> PATCHED_MODEL
    APPLY_QWEN2 --> PATCHED_MODEL
    APPLY_OTHER --> PATCHED_MODEL
    FROM_PRETRAINED --> PATCHED_MODEL
```

**Sources:** [src/liger_kernel/transformers/__init__.py:99-101](), [src/liger_kernel/transformers/monkey_patch.py:1000-1500]()

## Auto-Detection Mechanism

The auto-detection process extracts the `model_type` field from the model's configuration and uses it to look up the appropriate patching function in the `MODEL_TYPE_TO_APPLY_LIGER_FN` registry.

```mermaid
graph LR
    subgraph "Configuration Discovery"
        CONFIG["PretrainedConfig.from_pretrained"]
        MODEL_TYPE["config.model_type<br/>(e.g., 'llama', 'mistral', 'gemma')"]
    end
    
    subgraph "Registry Lookup"
        REGISTRY["MODEL_TYPE_TO_APPLY_LIGER_FN"]
        MATCH{Model type<br/>in registry?}
    end
    
    subgraph "Patching Decision"
        APPLY["_apply_liger_kernel_to_instance"]
        NO_OP["No-op: use original model"]
    end
    
    CONFIG --> MODEL_TYPE
    MODEL_TYPE --> REGISTRY
    REGISTRY --> MATCH
    MATCH -->|Yes| APPLY
    MATCH -->|No| NO_OP
```

The detection happens at the class level during `from_pretrained` execution. The implementation leverages HuggingFace's configuration system to identify the model architecture before applying patches via `_apply_liger_kernel_to_instance`.

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:254-277](), [test/transformers/test_monkey_patch.py:254-261]()

## Registry System

The `MODEL_TYPE_TO_APPLY_LIGER_FN` dictionary maps model type strings to their corresponding patching functions. This registry is the central coordination point for the auto-patching system.

### Registry Structure

| Model Type | Patching Function | Key Optimized Layers |
|------------|------------------|----------------------|
| `llama` | `apply_liger_kernel_to_llama` | RoPE, RMSNorm, SwiGLU, FusedLinearCE |
| `mistral` | `apply_liger_kernel_to_mistral` | RoPE, RMSNorm, SwiGLU, FusedLinearCE |
| `mixtral` | `apply_liger_kernel_to_mixtral` | BlockSparseTop2MLP, RoPE, RMSNorm |
| `gemma` | `apply_liger_kernel_to_gemma` | GeGLU, RoPE, RMSNorm, FusedLinearCE |
| `gemma2` | `apply_liger_kernel_to_gemma2` | GeGLU, RoPE, RMSNorm, FusedLinearCE |
| `qwen2` | `apply_liger_kernel_to_qwen2` | RoPE, RMSNorm, SwiGLU, FusedLinearCE |
| `phi3` | `apply_liger_kernel_to_phi3` | Phi3SwiGLUMLP, RoPE, RMSNorm |
| `mllama` | `apply_liger_kernel_to_mllama` | Multimodal RoPE, LayerNorm, SwiGLU |
| `qwen2_vl` | `apply_liger_kernel_to_qwen2_vl` | liger_multimodal_rotary_pos_emb, RMSNorm |

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:19-40](), [README.md:246-273]()

### Registry Access and Kwarg Filtering

The system ensures that only valid parameters are passed to the underlying patching functions.

```mermaid
graph TB
    subgraph "Registry Lookup"
        MODEL_TYPE["model_type string"]
        REGISTRY["MODEL_TYPE_TO_APPLY_LIGER_FN.get(model_type)"]
        FUNCTION["Patching function (e.g. apply_liger_kernel_to_llama)"]
    end
    
    subgraph "Signature Inspection"
        INSPECT["inspect.signature(FUNCTION)"]
        PARAMS["Valid parameters (e.g. rope, swiglu)"]
    end
    
    subgraph "Filtering"
        USER_KWARGS["User-provided **kwargs"]
        FILTER["Filter kwargs against valid params"]
        FILTERED_KWARGS["Filtered kwargs"]
    end
    
    MODEL_TYPE --> REGISTRY
    REGISTRY --> FUNCTION
    FUNCTION --> INSPECT
    INSPECT --> PARAMS
    USER_KWARGS --> FILTER
    PARAMS --> FILTER
    FILTER --> FILTERED_KWARGS
    FILTERED_KWARGS --> CALL["FUNCTION(**filtered_kwargs, model=instance)"]
```

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:254-277](), [test/transformers/test_monkey_patch.py:279-312]()

## Usage Patterns

### Basic Usage

The simplest way to use `AutoLigerKernelForCausalLM` is as a direct replacement for `AutoModelForCausalLM`:

```python
from liger_kernel.transformers import AutoLigerKernelForCausalLM

# Automatically detects Llama-3 architecture and applies kernels
model = AutoLigerKernelForCausalLM.from_pretrained("meta-llama/Llama-3-8B")
```

**Sources:** [README.md:179-189]()

### Advanced Usage with Keyword Arguments

Users can pass model-specific keyword arguments to customize which kernels are applied. Arguments that do not apply to the detected architecture are filtered out.

```python
from liger_kernel.transformers import AutoLigerKernelForCausalLM

model = AutoLigerKernelForCausalLM.from_pretrained(
    "meta-llama/Llama-3-8B",
    rope=True,
    rms_norm=True,
    swiglu=True,
    cross_entropy=False,
    fused_linear_cross_entropy=True,  # Recommended for memory efficiency
)
```

### Lazy Import Pattern

The class is lazily imported to avoid requiring `transformers` as a hard dependency at the package level.

```python
# src/liger_kernel/transformers/__init__.py
# Accessing AutoLigerKernelForCausalLM triggers a dynamic import
from liger_kernel.transformers import AutoLigerKernelForCausalLM
```

**Sources:** [src/liger_kernel/transformers/__init__.py:88-101]()

## Implementation Architecture

### Instance vs Global Patching

The system distinguishes between global patching (modifying classes in the `transformers` library) and instance patching (modifying a specific object). `AutoLigerKernelForCausalLM` uses **instance patching**.

```mermaid
graph LR
    subgraph "Global Mode"
        GLOBAL["apply_liger_kernel_to_llama()"]
        GLOBAL_PATCH["Modifies LlamaForCausalLM.forward globally"]
    end
    
    subgraph "Instance Mode (AutoModel)"
        INSTANCE["_apply_liger_kernel_to_instance(model)"]
        BIND["_bind_method_to_module(model, 'forward', lce_forward)"]
        EFFECT["Only affects the specific model instance"]
    end
    
    AUTO["AutoLigerKernelForCausalLM"] --> INSTANCE
    INSTANCE --> BIND
    BIND --> EFFECT
```

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:63-66](), [src/liger_kernel/transformers/monkey_patch.py:254-277]()

### Keyword Argument Filtering Logic

The intelligent filtering mechanism prevents errors when passing generic optimization flags to models that do not support them (e.g., passing `layer_norm=True` to a Llama model which only uses `rms_norm`).

```python
# test/transformers/test_monkey_patch.py:279-312
# Logic inside _apply_liger_kernel_to_instance:
sig = inspect.signature(patching_fn)
valid_kwargs = {k: v for k, v in kwargs.items() if k in sig.parameters}
patching_fn(**valid_kwargs, model=model)
```

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:254-277](), [test/transformers/test_monkey_patch.py:345-384]()

## Error Handling and Compatibility

### Unsupported Models
If a model type is not found in the registry, the system falls back to the standard `AutoModelForCausalLM.from_pretrained` result without applying any patches. No error is raised.

### Transformers Versioning
Liger Kernel requires `transformers >= 4.52.0`. The `monkey_patch.py` module performs a version check upon import and raises an `ImportError` if the version is insufficient.

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:53-59](), [test/transformers/test_monkey_patch.py:47-54]()

### PEFT Integration
The patching system detects if a module is a PEFT `ModulesToSaveWrapper`. If so, it patches both the `modules_to_save.default` and the `original_module` to ensure optimizations persist through adapter application.

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:71-91]()

## Testing Infrastructure

The testing suite for `AutoLigerKernelForCausalLM` ensures that:
1. **Registry Parity**: All `apply_liger_kernel_to_*` functions are correctly mapped in the `MODEL_TYPE_TO_APPLY_LIGER_FN` registry.
2. **Kwarg Robustness**: Passing extra or irrelevant arguments does not crash the model loading process.
3. **Instance Isolation**: Patching one model instance via the Auto class does not inadvertently patch other instances or global classes.

**Sources:** [test/transformers/test_monkey_patch.py:386-413](), [test/transformers/test_auto_model.py:1-50]()

---

# Page: Model-Specific Implementations

# Model-Specific Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [src/liger_kernel/env_report.py](src/liger_kernel/env_report.py)
- [src/liger_kernel/ops/rope.py](src/liger_kernel/ops/rope.py)
- [src/liger_kernel/transformers/geglu.py](src/liger_kernel/transformers/geglu.py)
- [src/liger_kernel/transformers/model/gemma.py](src/liger_kernel/transformers/model/gemma.py)
- [src/liger_kernel/transformers/model/gemma2.py](src/liger_kernel/transformers/model/gemma2.py)
- [src/liger_kernel/transformers/model/gemma3.py](src/liger_kernel/transformers/model/gemma3.py)
- [src/liger_kernel/transformers/model/gemma4.py](src/liger_kernel/transformers/model/gemma4.py)
- [src/liger_kernel/transformers/model/glm4v.py](src/liger_kernel/transformers/model/glm4v.py)
- [src/liger_kernel/transformers/model/glm4v_moe.py](src/liger_kernel/transformers/model/glm4v_moe.py)
- [src/liger_kernel/transformers/model/llama.py](src/liger_kernel/transformers/model/llama.py)
- [src/liger_kernel/transformers/model/loss_utils.py](src/liger_kernel/transformers/model/loss_utils.py)
- [src/liger_kernel/transformers/model/mistral.py](src/liger_kernel/transformers/model/mistral.py)
- [src/liger_kernel/transformers/model/mixtral.py](src/liger_kernel/transformers/model/mixtral.py)
- [src/liger_kernel/transformers/model/mllama.py](src/liger_kernel/transformers/model/mllama.py)
- [src/liger_kernel/transformers/model/olmo2.py](src/liger_kernel/transformers/model/olmo2.py)
- [src/liger_kernel/transformers/model/output_classes.py](src/liger_kernel/transformers/model/output_classes.py)
- [src/liger_kernel/transformers/model/paligemma.py](src/liger_kernel/transformers/model/paligemma.py)
- [src/liger_kernel/transformers/model/phi3.py](src/liger_kernel/transformers/model/phi3.py)
- [src/liger_kernel/transformers/model/qwen2.py](src/liger_kernel/transformers/model/qwen2.py)
- [src/liger_kernel/transformers/model/qwen2_5_vl.py](src/liger_kernel/transformers/model/qwen2_5_vl.py)
- [src/liger_kernel/transformers/model/qwen2_vl.py](src/liger_kernel/transformers/model/qwen2_vl.py)
- [src/liger_kernel/transformers/model/qwen3_5_moe.py](src/liger_kernel/transformers/model/qwen3_5_moe.py)
- [src/liger_kernel/transformers/model/qwen3_vl.py](src/liger_kernel/transformers/model/qwen3_vl.py)
- [src/liger_kernel/transformers/model/qwen3_vl_moe.py](src/liger_kernel/transformers/model/qwen3_vl_moe.py)
- [src/liger_kernel/transformers/rope.py](src/liger_kernel/transformers/rope.py)
- [test/resources/fake_configs/Google/Gemma4/gemma-4-e4b-it/tokenizer_config.json](test/resources/fake_configs/Google/Gemma4/gemma-4-e4b-it/tokenizer_config.json)

</details>



This document covers the model-specific forward pass implementations that replace standard HuggingFace model forward methods with optimized Liger Kernel versions. These implementations provide memory-efficient training through fused linear cross-entropy operations and other optimizations.

For information about the high-level integration framework, see [Monkey Patching System (3.1)](). For details about the underlying kernel operations, see [Optimized Kernels (4)](). For multimodal-specific features beyond the forward implementations, see [Multimodal Model Support (3.4)]().

## Forward Pass Architecture

All model-specific implementations follow a common pattern that replaces the standard forward pass with memory-optimized versions. The key innovation is avoiding materialization of logits during training by using fused operations.

```mermaid
flowchart TD
    A["causal_forward() / lce_forward()"] --> B["Parse Configuration"]
    B --> C["Call self.model() / self.language_model()"]
    C --> D["Get hidden_states"]
    D --> E{"skip_logits?"}
    E -->|Yes| F["LigerForCausalLMLoss"]
    E -->|No| G["Standard Path"]
    
    F --> H["liger_fused_linear_cross_entropy"]
    
    G --> J["self.lm_head(kept_hidden_states)"]
    G --> K["Standard Loss Computation"]
    
    H --> L["Memory Efficient Loss"]
    J --> M["Standard Loss"]
    K --> M
    
    L --> N["Return LigerCausalLMOutputWithPast"]
    M --> N
```

**Sources:** [src/liger_kernel/transformers/model/llama.py:24-155](), [src/liger_kernel/transformers/model/qwen2.py:13-141](), [src/liger_kernel/transformers/model/gemma.py:15-144]()

## Supported Model Families

Liger Kernel provides optimized implementations for major transformer model families, each with tailored optimizations for their specific architectures.

| Model Family | Implementation File | Key Features |
|-------------|-------------------|--------------|
| **Llama (1/2/3/3.1/3.2)** | `llama.py` | FSDP support, PEFT/LoRA compatibility [src/liger_kernel/transformers/model/llama.py:24-155]() |
| **Gemma / Gemma2** | `gemma.py`, `gemma2.py` | Standard decoder & softcapping support [src/liger_kernel/transformers/model/gemma2.py:18-157]() |
| **Gemma3 / Gemma4** | `gemma3.py`, `gemma4.py` | Multimodal and next-gen Gemma support [src/liger_kernel/transformers/model/gemma3.py:19-149]() |
| **Qwen2 / Qwen2.5** | `qwen2.py` | Efficient token processing [src/liger_kernel/transformers/model/qwen2.py:13-141]() |
| **Phi3** | `phi3.py` | Microsoft Phi-3 architecture [src/liger_kernel/transformers/model/phi3.py:15-123]() |
| **Mistral / Mixtral** | `mistral.py`, `mixtral.py` | MoE routing and load balancing [src/liger_kernel/transformers/model/mixtral.py:16-167]() |
| **Olmo2** | `olmo2.py` | Allen AI Olmo architecture |
| **GLM4V** | `glm4v.py` | ChatGLM vision-language support |

**Sources:** [src/liger_kernel/transformers/model/]()

## Core Optimization Features

### Skip Logits Mechanism

The primary optimization is the `skip_logits` mechanism that avoids materializing the full logits tensor during training, significantly reducing memory usage.

```mermaid
flowchart LR
    A["kept_hidden_states"] --> B{"skip_logits?"}
    B -->|Yes| C["LigerForCausalLMLoss"]
    B -->|No| D["self.lm_head()"]
    
    C --> E["Fused Linear + CrossEntropy"]
    D --> F["Materialized Logits"]
    F --> G["Standard CrossEntropy"]
    
    E --> H["Memory Efficient"]
    G --> I["High Memory Usage"]
    
    style E fill:#ffffff
    style H stroke-dasharray: 5 5
```

The skip logic is typically inferred from the training state:
```python
if skip_logits is None:
    skip_logits = self.training and (labels is not None or shift_labels is not None)
```

**Sources:** [src/liger_kernel/transformers/model/llama.py:113-115](), [src/liger_kernel/transformers/model/qwen2.py:98-100](), [src/liger_kernel/transformers/model/phi3.py:81-83]()

### Selective Logit Computation

The `logits_to_keep` parameter enables computing logits only for specific tokens (e.g., the last token during generation), reducing memory during inference.

```mermaid
graph TD
    A["hidden_states"] --> B["logits_to_keep"]
    B --> C{"Type?"}
    C -->|int| D["slice(-logits_to_keep, None)"]
    C -->|torch.Tensor| E["Use index tensor"]
    D --> F["kept_hidden_states"]
    E --> F
    F --> G["Kernel/Head Computation"]
```

**Sources:** [src/liger_kernel/transformers/model/llama.py:96-98](), [src/liger_kernel/transformers/model/gemma.py:86-88](), [src/liger_kernel/transformers/model/mistral.py:89-91]()

## Model-Specific Adaptations

### Llama Family - FSDP and PEFT Support

The Llama implementation includes `lce_maybe_trainable_lm_head` to handle distributed training and LoRA fine-tuning:

1.  **PEFT Integration**: If `lm_head` is a `ModulesToSaveWrapper`, it unwraps to the default module [src/liger_kernel/transformers/model/llama.py:165-166]().
2.  **FSDP Integration**: If `lm_head` is wrapped in `FullyShardedDataParallel`, it uses `_FSDPForwardRedirection` to ensure the kernel runs within the correct FSDP communication context [src/liger_kernel/transformers/model/llama.py:173-178]().

**Sources:** [src/liger_kernel/transformers/model/llama.py:158-185]()

### Gemma2/Gemma3 - Logit Softcapping

Gemma2 and Gemma3 models implement `final_logit_softcapping`, which applies a `tanh` scaling to logits to prevent overflow and stabilize training:

```python
if self.config.final_logit_softcapping is not None:
    logits = logits / self.config.final_logit_softcapping
    logits = torch.tanh(logits)
    logits = logits * self.config.final_logit_softcapping
```

**Sources:** [src/liger_kernel/transformers/model/gemma2.py:126-129](), [src/liger_kernel/transformers/model/gemma3.py:120-123]()

### Mixtral - MoE Router Handling

Mixtral handles load balancing losses for Mixture of Experts:

```python
if output_router_logits:
    aux_loss = load_balancing_loss_func(
        outputs.router_logits if return_dict else outputs[-1],
        self.num_experts,
        self.num_experts_per_tok,
        attention_mask,
    )
    if labels is not None:
        loss += self.router_aux_loss_coef * aux_loss.to(loss.device)
```

**Sources:** [src/liger_kernel/transformers/model/mixtral.py:136-144]()

## Vision-Language Model Support

### Multimodal Parameter Handling

Vision-language models like Qwen2-VL and PaliGemma extend the interface to handle image/video inputs and specific RoPE configurations.

```mermaid
graph LR
    subgraph "Standard"
        A["input_ids"]
        B["attention_mask"] 
    end
    
    subgraph "Vision-Specific"
        D["pixel_values"]
        E["image_grid_thw"]
        F["video_grid_thw"]
        G["rope_deltas"]
    end
    
    A --> H["self.model()"]
    D --> H
    E --> H
    G --> H
```

**Sources:** [src/liger_kernel/transformers/model/qwen2_vl.py:34-54](), [src/liger_kernel/transformers/model/paligemma.py:20-37]()

### MLlama Cross-Attention

MLlama utilizes `cross_attention_states` and `cross_attention_mask` to integrate vision features into the text transformer layers [src/liger_kernel/transformers/model/mllama.py:15-34]().

## Loss Computation Utilities

### LigerForCausalLMLoss

Most modern implementations use `LigerForCausalLMLoss` from `loss_utils.py` as a unified interface to the fused kernels. It accepts `hidden_states`, `lm_head_weight`, and `labels` to compute the loss in a single step without full logit materialization.

**Sources:** [src/liger_kernel/transformers/model/loss_utils.py](), [src/liger_kernel/transformers/model/qwen2.py:104-111](), [src/liger_kernel/transformers/model/gemma2.py:113-121]()

### Output Classes

To maintain compatibility with HuggingFace, these implementations return custom output classes like `LigerCausalLMOutputWithPast`, which include the calculated `loss`, `logits` (if not skipped), and optional metrics like `token_accuracy`.

**Sources:** [src/liger_kernel/transformers/model/output_classes.py](), [src/liger_kernel/transformers/model/gemma3.py:141-149]()

---

# Page: Multimodal Model Support

# Multimodal Model Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liger_kernel/ops/qwen2vl_mrope.py](src/liger_kernel/ops/qwen2vl_mrope.py)
- [src/liger_kernel/ops/rope.py](src/liger_kernel/ops/rope.py)
- [src/liger_kernel/transformers/model/gemma3.py](src/liger_kernel/transformers/model/gemma3.py)
- [src/liger_kernel/transformers/model/glm4v.py](src/liger_kernel/transformers/model/glm4v.py)
- [src/liger_kernel/transformers/model/glm4v_moe.py](src/liger_kernel/transformers/model/glm4v_moe.py)
- [src/liger_kernel/transformers/model/llava.py](src/liger_kernel/transformers/model/llava.py)
- [src/liger_kernel/transformers/model/loss_utils.py](src/liger_kernel/transformers/model/loss_utils.py)
- [src/liger_kernel/transformers/model/paligemma.py](src/liger_kernel/transformers/model/paligemma.py)
- [src/liger_kernel/transformers/model/qwen3_vl.py](src/liger_kernel/transformers/model/qwen3_vl.py)
- [src/liger_kernel/transformers/model/qwen3_vl_moe.py](src/liger_kernel/transformers/model/qwen3_vl_moe.py)
- [src/liger_kernel/transformers/qwen2vl_mrope.py](src/liger_kernel/transformers/qwen2vl_mrope.py)
- [src/liger_kernel/transformers/rope.py](src/liger_kernel/transformers/rope.py)
- [test/transformers/test_qwen2vl_mrope.py](test/transformers/test_qwen2vl_mrope.py)

</details>



Liger Kernel provides optimized kernels for multimodal models that combine vision and language components. This page documents the architecture patterns, patching strategies, and model-specific implementations for vision-language models, including specialized handling for multimodal RoPE (mMRoPE) and vision token integration.

For text-only model patching, see [Model-Specific Implementations](#3.3). For the base patching system, see [Monkey Patching System](#3.1).

## Overview

Multimodal models in Liger Kernel follow a compositional architecture where a language model is combined with a vision encoder. The patching system must handle both components separately, applying appropriate optimizations to the text decoder while preserving the vision encoder's functionality.

**Supported Model Families:**

| Model Family | Patching Function | Forward Function | Key Components |
|-------------|-------------------|------------------|----------------|
| LLaVa | `apply_liger_kernel_to_llava` | `lce_forward` | CLIP + Llama |
| MLlama (Llama 3.2-Vision) | `apply_liger_kernel_to_mllama` | `lce_forward` | MllamaVisionModel + MllamaTextModel |
| Llama4 | `apply_liger_kernel_to_llama4` | `lce_forward` | Llama4VisionModel + Llama4TextModel |
| Qwen2-VL | `apply_liger_kernel_to_qwen2_vl` | `lce_forward` | Qwen2VLVisionModel + Qwen2 |
| Qwen2.5-VL | `apply_liger_kernel_to_qwen2_5_vl` | `lce_forward` | Qwen2_5_VLVisionModel + Qwen2 |
| Qwen3-VL | `apply_liger_kernel_to_qwen3_vl` | `lce_forward` | Qwen3VLVisionModel + Qwen3 |
| Qwen3-VL-MoE | `apply_liger_kernel_to_qwen3_vl_moe` | `lce_forward` | Qwen3VLMoeVisionModel + Qwen3MoE |
| Paligemma | `apply_liger_kernel_to_paligemma` | `lce_forward` | SigLIP + Gemma/Gemma2 |
| Gemma3 | `apply_liger_kernel_to_gemma3` | `multimodal_forward` | SigLIP + Gemma3Text |
| InternVL | `apply_liger_kernel_to_internvl` | `lce_forward` | InternViT + Qwen2 |
| SmolVLM | `apply_liger_kernel_to_smolvlm` | `lce_forward` | SigLIP + Llama |
| GLM4v | `apply_liger_kernel_to_glm4v` | `lce_forward` | EVA-CLIP + GLM4 |
| GLM4v-MoE | `apply_liger_kernel_to_glm4v_moe` | `lce_forward` | EVA-CLIP + GLM4-MoE |

Sources: [src/liger_kernel/transformers/model/gemma3.py:152-152](), [src/liger_kernel/transformers/model/paligemma.py:20-20](), [src/liger_kernel/transformers/model/llava.py:13-13](), [src/liger_kernel/transformers/model/qwen3_vl.py:16-16](), [src/liger_kernel/transformers/model/qwen3_vl_moe.py:17-17](), [src/liger_kernel/transformers/model/glm4v_moe.py:12-12]()

## Multimodal Architecture Pattern

```mermaid
graph TB
    subgraph "User Input"
        I1["text: str"]
        I2["images: List[PIL.Image]"]
        I3["videos: List[frames]"]
    end
    
    subgraph "Processor Layer"
        P1["Tokenizer"]
        P2["ImageProcessor"]
        P3["VideoProcessor"]
        P4["Processor<br/>(combines all)"]
    end
    
    subgraph "Model Architecture"
        M1["VisionModel<br/>(e.g., CLIPVisionModel,<br/>MllamaVisionModel)"]
        M2["LanguageModel<br/>(e.g., LlamaModel,<br/>Qwen2Model)"]
        M3["CrossAttention<br/>(optional)"]
    end
    
    subgraph "Liger Patching Scope"
        L1["Text Components<br/>RMSNorm, SwiGLU, RoPE"]
        L2["Vision Components<br/>LayerNorm<br/>(minimal patching)"]
        L3["LM Head<br/>FusedLinearCrossEntropy"]
    end
    
    subgraph "Forward Pass Flow"
        F1["pixel_values"]
        F2["input_ids"]
        F3["image_grid_thw<br/>video_grid_thw"]
        F4["cross_attention_states"]
        F5["hidden_states"]
        F6["loss + logits"]
    end
    
    I1 --> P1
    I2 --> P2
    I3 --> P3
    P1 --> P4
    P2 --> P4
    P3 --> P4
    
    P4 --> F1
    P4 --> F2
    P4 --> F3
    
    F1 --> M1
    F2 --> M2
    F3 --> M1
    M1 --> F4
    F4 --> M3
    M3 --> M2
    M2 --> F5
    
    M2 --> L1
    M1 --> L2
    F5 --> L3
    L3 --> F6
    
    style L1 fill:#e1f5ff
    style L2 fill:#fff4e1
    style L3 fill:#e1ffe1
```

**Multimodal Model Component Structure**

The diagram shows how multimodal models process visual and textual inputs through separate pathways that are fused in the language model. Liger Kernel focuses optimization on text components while providing targeted support for vision-related structures like multimodal RoPE.

Sources: [src/liger_kernel/transformers/model/qwen3_vl.py:92-110](), [src/liger_kernel/transformers/model/paligemma.py:106-120](), [src/liger_kernel/transformers/model/gemma3.py:152-180]()

## Multimodal RoPE (mMRoPE) Support

Models like Qwen2-VL, Qwen2.5-VL, and Qwen3-VL introduce Multimodal Rotary Positional Embeddings (mMRoPE) to handle the complex spatial-temporal positioning of vision tokens.

### Qwen2-VL mMRoPE Implementation
Qwen2-VL uses a 3D RoPE mechanism where position IDs are provided for temporal, height, and width dimensions. Liger Kernel optimizes this via `LigerQwen2VLMRopeFunction`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        T1["Text Tokens"]
        V1["Vision Tokens (3D Grid)"]
    end

    subgraph "Code Entity Space"
        F1["liger_multimodal_rotary_pos_emb"]
        K1["LigerQwen2VLMRopeFunction"]
        T2["_triton_rope (modified for 3D)"]
    end

    T1 --> F1
    V1 --> F1
    F1 --> K1
    K1 --> T2
```

**Key Code Entities:**
- `liger_multimodal_rotary_pos_emb`: The functional wrapper for applying multimodal RoPE [src/liger_kernel/transformers/qwen2vl_mrope.py:4-20]().
- `LigerQwen2VLMRopeFunction`: The `torch.autograd.Function` that handles forward and backward dispatch [src/liger_kernel/transformers/qwen2vl_mrope.py:20-20]().
- `mrope_section`: A list of integers (e.g., `[16, 24, 24]`) defining the channel split for temporal, height, and width dimensions [test/transformers/test_qwen2vl_mrope.py:30-34]().

Sources: [src/liger_kernel/transformers/qwen2vl_mrope.py:4-20](), [test/transformers/test_qwen2vl_mrope.py:15-17](), [src/liger_kernel/ops/rope.py:7-27]()

### Qwen3-VL Vision RoPE
Qwen3-VL utilizes a specialized vision RoPE function. Liger Kernel provides `liger_rotary_pos_emb_vision` which handles the specific transposition and casting requirements of the Qwen3 vision stack.

- **Transposition Logic**: Input tensors of shape `(seq_length, num_heads, head_dim)` are unsqueezed and transposed to `(1, num_heads, seq_length, head_dim)` to match the standard `LigerRopeFunction` requirements [src/liger_kernel/transformers/rope.py:53-54]().
- **Casting**: Tensors are cast to `float32` for precision during RoPE application and cast back to the original dtype (e.g., `bfloat16`) afterward [src/liger_kernel/transformers/rope.py:53-63]().

Sources: [src/liger_kernel/transformers/rope.py:27-64]()

## Fused Linear Cross Entropy in Multimodal Contexts

Multimodal models often have large sequence lengths due to visual tokens (e.g., 576 tokens per image). Fused Linear Cross Entropy (LCE) is critical for reducing memory pressure during training.

### Vision Token Handling
In models like **PaliGemma**, vision features are merged into the `inputs_embeds` by replacing specific `image_token_index` placeholders:

[src/liger_kernel/transformers/model/paligemma.py:106-120]()
```python
special_image_mask = (input_ids == self.config.image_token_index).unsqueeze(-1)
inputs_embeds = inputs_embeds.masked_scatter(special_image_mask, image_features)
```

### Logits Skipping Pattern
Multimodal forward functions in Liger Kernel follow a consistent `skip_logits` pattern to save memory by avoiding the materialization of the full logit tensor when only the loss is required.

1. **Hidden State Slicing**: Only the necessary hidden states are kept based on `logits_to_keep` [src/liger_kernel/transformers/model/llava.py:105-106]().
2. **Fused Loss Calculation**: `LigerForCausalLMLoss` is called with the `lm_head.weight` to compute loss directly from hidden states [src/liger_kernel/transformers/model/loss_utils.py:67-106]().
3. **Output Packaging**: Custom output classes like `LigerLlavaCausalLMOutputWithPast` or `LigerQwen3VLMoeCausalLMOutputWithPast` are used to return the loss, past KV values, and additional multimodal metadata (like `rope_deltas` or `image_hidden_states`) [src/liger_kernel/transformers/model/llava.py:151-160](), [src/liger_kernel/transformers/model/qwen3_vl_moe.py:134-144]().

Sources: [src/liger_kernel/transformers/model/llava.py:121-130](), [src/liger_kernel/transformers/model/qwen3_vl_moe.py:91-100](), [src/liger_kernel/transformers/model/gemma3.py:107-117]()

## Model-Specific Integration Challenges

### MoE Multimodal Models (Qwen3-VL-MoE, GLM4v-MoE)
For MoE-based multimodal models, the forward pass must also handle auxiliary load-balancing losses.

- **Auxiliary Loss Integration**: The `lce_forward` implementation for Qwen3-VL-MoE computes the `aux_loss` using `load_balancing_loss_func` and adds it to the Liger-computed cross-entropy loss [src/liger_kernel/transformers/model/qwen3_vl_moe.py:113-124]().
- **Output Classes**: These models use specialized output classes that include an `aux_loss` field [src/liger_kernel/transformers/model/qwen3_vl_moe.py:141-141]().

### Gemma3 Multimodal Logic
Gemma3 introduces a `multimodal_forward` that handles both text and vision inputs, featuring specific warning logic for attention implementations:

[src/liger_kernel/transformers/model/gemma3.py:68-72]()
```python
if self.training and self.config._attn_implementation != "eager":
    logger.warning_once(
        "It is strongly recommended to train Gemma3 models with the `eager` attention implementation..."
    )
```

### GLM4v RoPE Deltas
GLM4v and its MoE variant include `rope_deltas` in their forward signature and output classes. These deltas represent the index difference between sequence length and multimodal RoPE, which must be preserved through the Liger-patched forward pass [src/liger_kernel/transformers/model/glm4v_moe.py:24-43](), [src/liger_kernel/transformers/model/glm4v_moe.py:166-166]().

Sources: [src/liger_kernel/transformers/model/qwen3_vl_moe.py:113-144](), [src/liger_kernel/transformers/model/gemma3.py:68-72](), [src/liger_kernel/transformers/model/glm4v_moe.py:24-171]()

---

# Page: Optimized Kernels

# Optimized Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/data/all_benchmark_data.csv](benchmark/data/all_benchmark_data.csv)
- [src/liger_kernel/ops/__init__.py](src/liger_kernel/ops/__init__.py)
- [src/liger_kernel/ops/fused_add_rms_norm.py](src/liger_kernel/ops/fused_add_rms_norm.py)
- [src/liger_kernel/ops/group_norm.py](src/liger_kernel/ops/group_norm.py)
- [src/liger_kernel/ops/layer_norm.py](src/liger_kernel/ops/layer_norm.py)
- [src/liger_kernel/ops/poly_norm.py](src/liger_kernel/ops/poly_norm.py)
- [src/liger_kernel/transformers/functional.py](src/liger_kernel/transformers/functional.py)
- [src/liger_kernel/utils.py](src/liger_kernel/utils.py)
- [test/transformers/test_utils.py](test/transformers/test_utils.py)

</details>



This document provides a comprehensive overview of all optimized Triton kernel implementations in Liger-Kernel, organized by functional category. These kernels replace standard PyTorch operations with memory-efficient, GPU-optimized implementations that reduce memory usage by up to 60-80% while maintaining numerical accuracy.

For information about how these kernels integrate with HuggingFace models, see [Integration Patterns](#2.2). For details about alignment and distillation losses, see [Chunked Loss System (FlexChunkLoss)](#5).

---

## Kernel Architecture Overview

Liger-Kernel provides two primary categories of optimized kernels: **Model Training Kernels** for standard LLM training operations, and **Post-Training Kernels** for alignment and distillation tasks. All kernels are implemented using Triton for GPU acceleration and are exposed through both high-level `torch.nn.Module` wrappers and low-level functional APIs.

### Kernel Organization Diagram

```mermaid
graph TB
    subgraph API["Public API Layer (transformers/functional.py)"]
        MODULES["nn.Module Wrappers<br/>LigerRMSNorm<br/>LigerSwiGLUMLP<br/>LigerFusedLinearCrossEntropyLoss"]
        FUNCTIONAL["Functional APIs<br/>liger_cross_entropy()<br/>liger_fused_linear_cross_entropy()<br/>liger_rotary_pos_emb()"]
    end
    
    subgraph OPS["Core Operations (liger_kernel.ops)"]
        NORM_OPS["Normalization Functions<br/>LigerRMSNormFunction<br/>LigerLayerNormFunction<br/>LigerPolyNormFunction<br/>LigerGroupNormFunction"]
        
        ACT_OPS["Activation Functions<br/>LigerSiLUMulFunction<br/>LigerGELUMulFunction<br/>LigerReLUSquaredFunction"]
        
        LOSS_OPS["Loss Functions<br/>LigerCrossEntropyFunction<br/>LigerFusedLinearCrossEntropyFunction<br/>LigerKLDivLossFunction"]
        
        POS_OPS["Positional Encoding<br/>LigerRopeFunction<br/>LigerQwen2VLMRopeFunction<br/>LigerLlama4RopeFunction"]
        
        ATT_OPS["Attention Components<br/>LigerSoftmaxFunction<br/>LigerSparsemaxFunction<br/>LigerMultiTokenAttentionFunction"]
    end
    
    subgraph KERNELS["Triton Kernel Layer"]
        RMS_K["@triton.jit<br/>_rms_norm_forward_kernel"]
        CE_K["@triton.jit<br/>liger_cross_entropy_kernel"]
        ROPE_K["@triton.jit<br/>_triton_rope"]
        SOFTMAX_K["@triton.jit<br/>_softmax_kernel"]
        LN_K["@triton.jit<br/>_layer_norm_forward_kernel"]
    end
    
    MODULES --> FUNCTIONAL
    FUNCTIONAL --> NORM_OPS
    FUNCTIONAL --> ACT_OPS
    FUNCTIONAL --> LOSS_OPS
    FUNCTIONAL --> POS_OPS
    FUNCTIONAL --> ATT_OPS
    
    NORM_OPS --> RMS_K
    NORM_OPS --> LN_K
    LOSS_OPS --> CE_K
    POS_OPS --> ROPE_K
    ATT_OPS --> SOFTMAX_K
```

**Sources:** [src/liger_kernel/transformers/functional.py:6-31](), [src/liger_kernel/ops/__init__.py:35-100](), [src/liger_kernel/ops/layer_norm.py:27-43]()

---

## Model Training Kernels

Model training kernels optimize the core computational operations used during LLM pre-training and fine-tuning. These kernels are organized into functional categories.

### Kernel Taxonomy by Category

```mermaid
graph TB
    subgraph NORM["Normalization Kernels"]
        RMS["LigerRMSNorm<br/>src/liger_kernel/ops/rms_norm.py"]
        LAYER["LigerLayerNorm<br/>src/liger_kernel/ops/layer_norm.py"]
        POLY["LigerPolyNorm<br/>src/liger_kernel/ops/poly_norm.py"]
        GROUP["LigerGroupNorm<br/>src/liger_kernel/ops/group_norm.py"]
        FUSED_ADD["LigerFusedAddRMSNorm<br/>src/liger_kernel/ops/fused_add_rms_norm.py"]
        MOD_RMS["LigerModulatedRMSNorm<br/>src/liger_kernel/ops/modulated_rms_norm.py"]
    end
    
    subgraph ACT["Activation Kernels"]
        SWIGLU["LigerSiLUMulFunction<br/>src/liger_kernel/ops/swiglu.py"]
        GEGLU["LigerGELUMulFunction<br/>src/liger_kernel/ops/geglu.py"]
        RELU2["LigerReLUSquaredFunction<br/>src/liger_kernel/ops/relu_squared.py"]
        DYT["LigerDyTFunction<br/>Dynamic Tanh"]
    end
    
    subgraph LOSS["Loss Function Kernels"]
        CE["LigerCrossEntropyFunction<br/>src/liger_kernel/ops/cross_entropy.py"]
        FLCE["LigerFusedLinearCrossEntropyFunction<br/>src/liger_kernel/ops/fused_linear_cross_entropy.py"]
        VPC["LigerVocabParallelCEFunction<br/>Distributed CE"]
    end
    
    subgraph POS["Positional Encoding Kernels"]
        ROPE["LigerRopeFunction<br/>src/liger_kernel/ops/rope.py"]
        L4_ROPE["LigerLlama4RopeFunction<br/>src/liger_kernel/ops/llama4_rope.py"]
        MROPE["LigerQwen2VLMRopeFunction<br/>src/liger_kernel/ops/qwen2vl_mrope.py"]
    end
    
    subgraph ATT["Attention Component Kernels"]
        SOFTMAX["LigerSoftmaxFunction<br/>src/liger_kernel/ops/softmax.py"]
        SPARSE["LigerSparsemaxFunction<br/>src/liger_kernel/ops/sparsemax.py"]
        MTA["LigerMultiTokenAttentionFunction<br/>src/liger_kernel/ops/multi_token_attention.py"]
        ATTN_RES["LigerAttnResFunction<br/>Residual Attention"]
    end
```

**Sources:** [src/liger_kernel/ops/__init__.py:35-100](), [src/liger_kernel/transformers/functional.py:6-31]()

### Category Details

| Category | Key Kernels | Key Optimization | Link |
|----------|-------------|------------------|------|
| **Normalization** | RMSNorm, LayerNorm, PolyNorm, GroupNorm | In-place computation, casting modes (Llama/Gemma), NPU/XPU optimizations | [Normalization Layers](#4.2) |
| **Activation** | SwiGLU, GeGLU, ReLU² | Fused gate + up projection, memory-efficient backward | [Activation Functions](#4.4) |
| **Loss** | CrossEntropy, FusedLinearCE | Chunked processing, online softmax, no full logit materialization | [Cross Entropy and Fused Linear Cross Entropy](#4.1) |
| **Positional** | RoPE, MRoPE, Llama4 RoPE | Unified forward/backward kernel, multimodal dimension handling | [Rotary Position Embeddings](#4.3) |
| **Attention** | Softmax, Sparsemax, MTA | Online algorithms, block processing, Medusa multi-head support | [Attention Mechanisms](#4.5) |
| **Mixture of Experts** | FusedMoE, MHC | Fused expert-parallel kernels, manifold-constrained connections | [Mixture of Experts Kernels](#4.7) |

---

## Functional API Reference

All kernels expose functional APIs in `liger_kernel.transformers.functional` for direct usage. These mirror PyTorch's functional conventions and return the `CrossEntropyOutput` dataclass for loss functions.

### CrossEntropyOutput Dataclass
```python
@dataclass
class CrossEntropyOutput:
    loss: torch.Tensor
    z_loss: Optional[torch.Tensor] = None
    token_accuracy: Optional[torch.Tensor] = None
    predicted_tokens: Optional[torch.Tensor] = None
```
**Sources:** [src/liger_kernel/transformers/functional.py:34-40]()

For a complete list of parameters and return types, see [Functional API Reference](#4.6).

---

## Kernel Implementation Details

### Normalization Layers
Normalization kernels like `LigerLayerNormFunction` and `LigerRMSNormFunction` use online statistics computation to avoid multiple passes over input data. They support `casting_mode` parameters to match specific model behaviors (e.g., Llama vs. Gemma).
- **LayerNorm**: Implements statistics in fp32 for numerical stability [src/liger_kernel/ops/layer_norm.py:69-75]().
- **FusedAddRMSNorm**: Fuses `residual + hidden_states` followed by RMSNorm, a common pattern in Llama4 and Qwen3 [src/liger_kernel/ops/fused_add_rms_norm.py:53-65]().
- **PolyNorm**: Implements an experimental polynomial normalization formula $y = w_0 \cdot \text{norm}(x^3) + w_1 \cdot \text{norm}(x^2) + w_2 \cdot \text{norm}(x) + b$ [src/liger_kernel/ops/poly_norm.py:38-44]().

For details, see [Normalization Layers](#4.2).

### Hardware Backends and Dispatch
Liger-Kernel uses an implementation discovery and dispatch system to select the best kernel for the current hardware.
- **Backend Selection**: `select_impl()` picks implementations based on `infer_device()` (CUDA, NPU, XPU) or the `LIGER_KERNEL_IMPL` environment variable [src/liger_kernel/ops/__init__.py:112-125]().
- **Device Arch Detection**: `infer_device_arch()` detects specific families like `blackwell`, `hopper`, `cdna3`, or `pvc` to apply hardware-specific tuning [src/liger_kernel/utils.py:126-152]().

For details on hardware-specific backends, see [Hardware Backends](#7).

---

## Memory Reduction Example: Fused Linear Cross Entropy

The `LigerFusedLinearCrossEntropyFunction` achieves up to 80% memory savings by processing logits in chunks. Instead of materializing a `[Batch * Seq, Vocab]` tensor (which can be several gigabytes), it computes the loss and gradients chunk-by-chunk.

```mermaid
graph TB
    subgraph CHUNK_LOGIC["Fused Linear CE Chunking Strategy"]
        CALC_SIZE["Calculate optimal chunk_size based on H and V<br/>(src/liger_kernel/ops/fused_linear_cross_entropy.py)"]
        LOOP["Loop through input in chunks"]
        MATMUL["Logit Chunk = Input Chunk @ Weight.T"]
        KERNEL["Triton CE Kernel (In-place Grad)"]
        ACCUM["Accumulate grad_weight += Logit Chunk.T @ Input Chunk"]
        FREE["Discard Logit Chunk"]
    end
    
    INPUT["Input (BT x H)"] --> CALC_SIZE
    CALC_SIZE --> LOOP
    LOOP --> MATMUL
    MATMUL --> KERNEL
    KERNEL --> ACCUM
    ACCUM --> FREE
    FREE -- Next Chunk --> LOOP
```

**Sources:** [src/liger_kernel/ops/fused_linear_cross_entropy.py:46-68](), [benchmark/data/all_benchmark_data.csv:26-37]() (Memory benchmarks showing Liger vs HF).

---

# Page: Cross Entropy and Fused Linear Cross Entropy

# Cross Entropy and Fused Linear Cross Entropy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/scripts/benchmark_cross_entropy.py](benchmark/scripts/benchmark_cross_entropy.py)
- [benchmark/scripts/benchmark_fused_linear_cross_entropy.py](benchmark/scripts/benchmark_fused_linear_cross_entropy.py)
- [benchmark/scripts/benchmark_fused_linear_jsd.py](benchmark/scripts/benchmark_fused_linear_jsd.py)
- [benchmark/scripts/benchmark_jsd.py](benchmark/scripts/benchmark_jsd.py)
- [benchmark/scripts/benchmark_kl_div.py](benchmark/scripts/benchmark_kl_div.py)
- [benchmark/scripts/benchmark_llama4_rope.py](benchmark/scripts/benchmark_llama4_rope.py)
- [benchmark/scripts/benchmark_qwen2vl_mrope.py](benchmark/scripts/benchmark_qwen2vl_mrope.py)
- [benchmark/scripts/benchmark_rope.py](benchmark/scripts/benchmark_rope.py)
- [benchmark/scripts/benchmark_tvd.py](benchmark/scripts/benchmark_tvd.py)
- [src/liger_kernel/ops/cross_entropy.py](src/liger_kernel/ops/cross_entropy.py)
- [src/liger_kernel/ops/fused_linear_cross_entropy.py](src/liger_kernel/ops/fused_linear_cross_entropy.py)
- [src/liger_kernel/transformers/cross_entropy.py](src/liger_kernel/transformers/cross_entropy.py)
- [src/liger_kernel/transformers/fused_linear_cross_entropy.py](src/liger_kernel/transformers/fused_linear_cross_entropy.py)
- [test/transformers/test_cross_entropy.py](test/transformers/test_cross_entropy.py)
- [test/transformers/test_fused_linear_cross_entropy.py](test/transformers/test_fused_linear_cross_entropy.py)

</details>



## Purpose and Scope

This page documents Liger Kernel's optimized cross-entropy loss implementations: `LigerCrossEntropyLoss` and `LigerFusedLinearCrossEntropyLoss`. These kernels provide memory-efficient and computationally optimized alternatives to PyTorch's standard cross-entropy loss for large language model training.

For information about how these losses are integrated into specific model architectures, see [Model-Specific Implementations](src/liger_kernel/transformers/model/loss_utils.py). For preference optimization losses that build on fused linear cross-entropy, see [Preference Optimization Losses](src/liger_kernel/ops/fused_linear_preference_base.py).

## Overview

Liger Kernel provides two cross-entropy implementations with distinct use cases:

| Implementation | Use Case | Key Benefit | Memory Savings |
|---------------|----------|-------------|----------------|
| `LigerCrossEntropyLoss` | Pre-computed logits | Optimized kernel execution | Moderate |
| `LigerFusedLinearCrossEntropyLoss` | Language model heads | Avoids logits materialization | Up to 80% |

**Sources:** [src/liger_kernel/transformers/cross_entropy.py:9-61](), [src/liger_kernel/transformers/fused_linear_cross_entropy.py:9-69]()

## Architecture Overview

```mermaid
graph TB
    subgraph "User Interface"
        API1["liger_cross_entropy<br/>(functional)"]
        API2["LigerCrossEntropyLoss<br/>(nn.Module)"]
        API3["liger_fused_linear_cross_entropy<br/>(functional)"]
        API4["LigerFusedLinearCrossEntropyLoss<br/>(nn.Module)"]
    end
    
    subgraph "Autograd Functions"
        AF1["LigerCrossEntropyFunction"]
        AF2["LigerFusedLinearCrossEntropyFunction"]
    end
    
    subgraph "Forward/Backward Implementation"
        FW1["liger_cross_entropy_forward"]
        BW1["liger_cross_entropy_backward"]
        FW2["fused_linear_cross_entropy_forward"]
        BW2["fused_linear_cross_entropy_backward"]
    end
    
    subgraph "Triton Kernels"
        K1["liger_cross_entropy_kernel"]
        K2["element_mul_kernel"]
    end
    
    subgraph "Output"
        OUT["CrossEntropyOutput<br/>loss, z_loss, token_accuracy"]
    end
    
    API1 --> AF1
    API2 --> AF1
    API3 --> AF2
    API4 --> AF2
    
    AF1 --> FW1
    AF1 --> BW1
    AF2 --> FW2
    AF2 --> BW2
    
    FW1 --> K1
    BW1 --> K2
    FW2 --> K1
    FW2 --> K2
    BW2 --> K2
    
    AF1 --> OUT
    AF2 --> OUT
```

**Diagram: Cross Entropy Architecture - Components and Data Flow**

**Sources:** [src/liger_kernel/ops/cross_entropy.py:432-527](), [src/liger_kernel/ops/fused_linear_cross_entropy.py:279-377](), [src/liger_kernel/transformers/functional.py:28-107]()

## LigerCrossEntropyLoss

### Basic Usage

`LigerCrossEntropyLoss` is a drop-in replacement for `torch.nn.CrossEntropyLoss` with optimized Triton kernels.

```mermaid
graph LR
    subgraph "Input"
        I1["input<br/>(BT, V)<br/>logits"]
        I2["target<br/>(BT,)<br/>class indices"]
    end
    
    subgraph "LigerCrossEntropyLoss"
        CE["LigerCrossEntropyFunction.apply"]
    end
    
    subgraph "Triton Kernel"
        K["liger_cross_entropy_kernel<br/>- Online softmax<br/>- In-place gradients<br/>- FP32 accumulation"]
    end
    
    subgraph "Output"
        O1["loss"]
        O2["z_loss (optional)"]
        O3["token_accuracy (optional)"]
    end
    
    I1 --> CE
    I2 --> CE
    CE --> K
    K --> O1
    K --> O2
    K --> O3
```

**Diagram: LigerCrossEntropyLoss Data Flow**

**Sources:** [src/liger_kernel/transformers/cross_entropy.py:9-61](), [src/liger_kernel/ops/cross_entropy.py:432-527]()

### Parameters

The loss accepts the following configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `weight` | `torch.FloatTensor` | `None` | Per-class weights of shape `(V,)` |
| `ignore_index` | `int` | `-100` | Target value to ignore in loss computation |
| `lse_square_scale` | `float` | `0.0` | Scale factor for z-loss term |
| `label_smoothing` | `float` | `0.0` | Label smoothing factor in [0.0, 1.0] |
| `reduction` | `str` | `"mean"` | Reduction mode: `"mean"`, `"sum"`, or `"none"` |
| `softcap` | `float` | `None` | Logit soft-capping threshold |
| `return_z_loss` | `bool` | `False` | Whether to return z-loss separately |
| `return_token_accuracy` | `bool` | `False` | Whether to compute per-token accuracy |
| `return_predicted_tokens`| `bool` | `False` | Whether to return the argmax tokens |

**Sources:** [src/liger_kernel/transformers/cross_entropy.py:10-41](), [src/liger_kernel/ops/cross_entropy.py:31-60]()

### Forward Pass Implementation

The forward pass implements an efficient online softmax algorithm:

```mermaid
graph TB
    subgraph "Input Processing"
        A["Load target y<br/>Check ignore_index"]
    end
    
    subgraph "Online Softmax Pass 1"
        B["Iterate over blocks<br/>BLOCK_SIZE chunks"]
        C["Track max value m<br/>Track sum d"]
        D["Track argmax for accuracy"]
        E["Apply label smoothing"]
    end
    
    subgraph "LSE Computation"
        F["lse = m + log(d)"]
    end
    
    subgraph "Gradient Pass (if needed)"
        G["Iterate over blocks again"]
        H["Compute softmax<br/>X_block = exp(X - m) / d"]
        I["Apply z-loss derivative<br/>2 * lse_square_scale * lse * softmax"]
        J["Apply label smoothing<br/>subtract eps"]
        K["Special handling for target<br/>X_y -= (1 - label_smoothing)"]
        L["Reduction scaling<br/>divide by n_non_ignore"]
        M["Softcap chain rule<br/>(1 - tanh^2)"]
        N["Store gradients in-place"]
    end
    
    subgraph "Loss Computation"
        O["loss = lse - X_y"]
        P["Add label smoothing term"]
        Q["z_loss = lse_square_scale * lse^2"]
        R["token_accuracy = (argmax == y)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> N
    F --> O
    O --> P
    P --> Q
    D --> R
```

**Diagram: Cross Entropy Forward Pass Algorithm**

**Sources:** [src/liger_kernel/ops/cross_entropy.py:95-290](), [src/liger_kernel/ops/cross_entropy.py:304-403]()

The kernel uses Algorithm 3 from the "Online normalizer calculation for softmax" paper (https://arxiv.org/pdf/1805.02867). Key optimizations:

1. **Single-pass softmax**: Computes max and sum in one pass without requiring pre-computation [src/liger_kernel/ops/cross_entropy.py:135-171]().
2. **In-place gradients**: Stores gradients directly in the input tensor to save memory [src/liger_kernel/ops/cross_entropy.py:239-269]().
3. **Block-based processing**: Processes data in `BLOCK_SIZE` chunks for efficient memory access [src/liger_kernel/ops/cross_entropy.py:151-171]().
4. **FP32 accumulation**: All loss and gradient computations use float32 for numerical stability [src/liger_kernel/ops/cross_entropy.py:157-158]().

## LigerFusedLinearCrossEntropyLoss

### Overview

`LigerFusedLinearCrossEntropyLoss` fuses the final linear projection with cross-entropy loss computation, avoiding the materialization of large logits tensors. This is the primary optimization for language model training.

```mermaid
graph TB
    subgraph "Standard Approach"
        S1["hidden_states<br/>(BT, H)"]
        S2["Linear Layer<br/>logits = input @ weight.t()"]
        S3["Logits Materialized<br/>(BT, V)<br/>LARGE MEMORY"]
        S4["CrossEntropyLoss"]
        S5["loss"]
        
        S1 --> S2
        S2 --> S3
        S3 --> S4
        S4 --> S5
    end
    
    subgraph "Fused Approach"
        F1["hidden_states<br/>(BT, H)"]
        F2["Chunking<br/>chunk_size tokens"]
        F3["Chunk i<br/>(chunk_size, H)"]
        F4["Linear matmul<br/>logits_chunk = chunk @ weight.t()"]
        F5["liger_cross_entropy_kernel<br/>compute loss + gradients"]
        F6["Accumulate grad_weight<br/>grad_weight += logits_chunk.t() @ chunk"]
        F7["Next chunk"]
        F8["Final loss"]
        
        F1 --> F2
        F2 --> F3
        F3 --> F4
        F4 --> F5
        F5 --> F6
        F6 --> F7
        F7 -.loop.-> F3
        F6 --> F8
    end
```

**Diagram: Standard vs Fused Linear Cross Entropy**

The fused approach processes data in chunks, never materializing the full `(BT, V)` logits tensor.

**Sources:** [src/liger_kernel/ops/fused_linear_cross_entropy.py:57-108](), [src/liger_kernel/ops/fused_linear_cross_entropy.py:108-230]()

### Chunking Strategy

The chunking strategy adaptively determines chunk size based on tensor dimensions to keep memory usage proportional to the hidden states:

```mermaid
graph TB
    subgraph "Dimension Analysis"
        D1["BT = batch_size * seq_len"]
        D2["H = hidden_size"]
        D3["V = vocab_size"]
    end
    
    subgraph "Chunk Size Calculation"
        C1["inc_factor = ceil(V / H)<br/>Memory increase factor"]
        C2["chunk_size = next_power_of_2(ceil(BT / inc_factor))<br/>Normalize memory usage"]
        C3["num_chunks = ceil(BT / chunk_size)<br/>Number of iterations"]
    end
    
    subgraph "Example"
        E1["BT=16384, V=32000, H=4096"]
        E2["inc_factor = ceil(32000/4096) = 8"]
        E3["chunk_size = next_power_of_2(ceil(16384/8)) = 2048"]
        E4["num_chunks = ceil(16384/2048) = 8"]
    end
    
    D1 --> C1
    D2 --> C1
    D3 --> C1
    C1 --> C2
    C2 --> C3
    
    E1 --> E2
    E2 --> E3
    E3 --> E4
```

**Diagram: Chunking Size Calculation**

**Sources:** [src/liger_kernel/ops/fused_linear_cross_entropy.py:64-70]()

### Forward Pass with Chunking

The forward pass processes each chunk through multiple stages, accumulating gradients incrementally:

1. **Linear Projection**: Computes `logits_chunk = _input_chunk @ weight.t()` [src/liger_kernel/ops/fused_linear_cross_entropy.py:114-116]().
2. **Kernel Execution**: Calls `liger_cross_entropy_kernel` to compute loss and store gradients in the `logits_chunk` tensor [src/liger_kernel/ops/fused_linear_cross_entropy.py:196-222]().
3. **Gradient Accumulation**: 
    - `grad_input` is calculated as `grad_logits_chunk @ weight` [src/liger_kernel/ops/fused_linear_cross_entropy.py:226]().
    - `grad_weight` accumulates `grad_logits_chunk.t() @ _input_chunk` [src/liger_kernel/ops/fused_linear_cross_entropy.py:227]().

**Sources:** [src/liger_kernel/ops/fused_linear_cross_entropy.py:108-230]()

### Backward Pass

The backward pass is minimal because gradients were computed during the forward pass. It scales the saved gradients by `grad_output` if necessary (e.g., when not the final loss).

**Sources:** [src/liger_kernel/ops/fused_linear_cross_entropy.py:350-376]()

## Triton Kernel Implementation

### Kernel Structure and Online Softmax

The `liger_cross_entropy_kernel` is a highly optimized Triton kernel that handles the heavy lifting of the loss computation.

- **Early Exit**: If a target matches the `ignore_index`, the kernel zeros out the corresponding gradient and returns early [src/liger_kernel/ops/cross_entropy.py:104-116]().
- **Online Softmax**: Implements the Algorithm 3 from the online normalizer paper to compute `logsumexp` (LSE) in a numerically stable way while iterating over blocks [src/liger_kernel/ops/cross_entropy.py:135-171]().
- **Softcapping**: If `softcap` is provided, the kernel applies `softcap * tanh(x / softcap)` to the logits [src/liger_kernel/ops/cross_entropy.py:143-144]().

**Sources:** [src/liger_kernel/ops/cross_entropy.py:95-290]()

## Advanced Features

### Z-Loss (Log-Sum-Exp Regularization)
Z-loss adds a regularization term `lse_square_scale * (lse^2)` to the total loss, which helps stabilize training by preventing logit explosion.
**Sources:** [src/liger_kernel/ops/cross_entropy.py:270-281](), [src/liger_kernel/transformers/cross_entropy.py:22-61]()

### Label Smoothing
Label smoothing mixes the target label with a uniform distribution, controlled by the `label_smoothing` parameter. The kernel efficiently incorporates this into the LSE and gradient calculations.
**Sources:** [src/liger_kernel/ops/cross_entropy.py:149-268]()

### Hardware-Specific Tuning
The kernels use platform-specific `MAX_FUSED_SIZE` and warp configurations. For example, on NPU, `MAX_FUSED_SIZE` is reduced to `2048` to avoid register spilling [src/liger_kernel/ops/fused_linear_cross_entropy.py:16]().

## API Reference

### Functional APIs

- `liger_cross_entropy`: Optimized cross-entropy for pre-materialized logits [src/liger_kernel/transformers/functional.py:37-68]().
- `liger_fused_linear_cross_entropy`: Fused linear and cross-entropy for language model heads [src/liger_kernel/transformers/functional.py:70-107]().

### Module APIs

- `LigerCrossEntropyLoss`: `nn.Module` wrapper for `liger_cross_entropy` [src/liger_kernel/transformers/cross_entropy.py:9-61]().
- `LigerFusedLinearCrossEntropyLoss`: `nn.Module` wrapper for `liger_fused_linear_cross_entropy` [src/liger_kernel/transformers/fused_linear_cross_entropy.py:9-69]().

### CrossEntropyOutput Dataclass
A structured container for returning the main `loss`, and optional `z_loss`, `token_accuracy`, and `predicted_tokens`.
**Sources:** [src/liger_kernel/transformers/functional.py:28-33]()

---

# Page: Normalization Layers

# Normalization Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/scripts/benchmark_fused_add_rms_norm.py](benchmark/scripts/benchmark_fused_add_rms_norm.py)
- [benchmark/scripts/benchmark_group_norm.py](benchmark/scripts/benchmark_group_norm.py)
- [benchmark/scripts/benchmark_layer_norm.py](benchmark/scripts/benchmark_layer_norm.py)
- [benchmark/scripts/benchmark_modulated_rms_norm.py](benchmark/scripts/benchmark_modulated_rms_norm.py)
- [benchmark/scripts/benchmark_poly_norm.py](benchmark/scripts/benchmark_poly_norm.py)
- [benchmark/scripts/benchmark_rms_norm.py](benchmark/scripts/benchmark_rms_norm.py)
- [docs/Low-Level-APIs.md](docs/Low-Level-APIs.md)
- [src/liger_kernel/ops/attn_res.py](src/liger_kernel/ops/attn_res.py)
- [src/liger_kernel/ops/backends/_ascend/ops/attn_res.py](src/liger_kernel/ops/backends/_ascend/ops/attn_res.py)
- [src/liger_kernel/ops/fused_add_rms_norm.py](src/liger_kernel/ops/fused_add_rms_norm.py)
- [src/liger_kernel/ops/geglu.py](src/liger_kernel/ops/geglu.py)
- [src/liger_kernel/ops/group_norm.py](src/liger_kernel/ops/group_norm.py)
- [src/liger_kernel/ops/layer_norm.py](src/liger_kernel/ops/layer_norm.py)
- [src/liger_kernel/ops/modulated_rms_norm.py](src/liger_kernel/ops/modulated_rms_norm.py)
- [src/liger_kernel/ops/poly_norm.py](src/liger_kernel/ops/poly_norm.py)
- [src/liger_kernel/ops/rms_norm.py](src/liger_kernel/ops/rms_norm.py)
- [src/liger_kernel/ops/swiglu.py](src/liger_kernel/ops/swiglu.py)
- [src/liger_kernel/ops/utils.py](src/liger_kernel/ops/utils.py)
- [src/liger_kernel/transformers/group_norm.py](src/liger_kernel/transformers/group_norm.py)
- [src/liger_kernel/transformers/modulated_rms_norm.py](src/liger_kernel/transformers/modulated_rms_norm.py)
- [src/liger_kernel/transformers/poly_norm.py](src/liger_kernel/transformers/poly_norm.py)
- [src/liger_kernel/transformers/rms_norm.py](src/liger_kernel/transformers/rms_norm.py)
- [src/liger_kernel/utils.py](src/liger_kernel/utils.py)
- [test/conftest.py](test/conftest.py)
- [test/transformers/test_fused_add_rms_norm.py](test/transformers/test_fused_add_rms_norm.py)
- [test/transformers/test_group_norm.py](test/transformers/test_group_norm.py)
- [test/transformers/test_modulated_rms_norm.py](test/transformers/test_modulated_rms_norm.py)
- [test/transformers/test_poly_norm.py](test/transformers/test_poly_norm.py)
- [test/transformers/test_rms_norm.py](test/transformers/test_rms_norm.py)
- [test/transformers/test_utils.py](test/transformers/test_utils.py)

</details>



This document details the optimized normalization layer implementations in Liger-Kernel, including RMSNorm, LayerNorm, FusedAddRMSNorm, GroupNorm, PolyNorm, and ModulatedRMSNorm. These kernels replace standard PyTorch operations with Triton-optimized implementations that provide memory efficiency and performance improvements while maintaining numerical accuracy.

---

## Overview

Liger-Kernel provides a suite of normalization layers designed for high-performance LLM training. These implementations leverage Triton to fuse operations, reduce memory traffic via in-place updates, and handle hardware-specific constraints (e.g., NPU memory limits).

### High-Level Architecture

```mermaid
graph TB
    subgraph "User Interface"
        A1["LigerRMSNorm"]
        A2["LigerLayerNorm"]
        A3["LigerFusedAddRMSNorm"]
        A4["LigerGroupNorm"]
    end
    
    subgraph "Autograd Functions"
        B1["LigerRMSNormFunction"]
        B2["LigerLayerNormFunction"]
        B3["LigerFusedAddRMSNormFunction"]
        B4["LigerGroupNormFunction"]
    end
    
    subgraph "Core Triton Kernels"
        D1["_rms_norm_forward_kernel"]
        D2["_rms_norm_backward_kernel"]
        D3["_layer_norm_forward_kernel"]
        D4["_fused_add_rms_norm_forward_kernel"]
        D5["_group_norm_forward_kernel"]
    end
    
    subgraph "Hardware Specifics"
        H1["Ascend NPU Tiling"]
        H2["XPU Large GRF"]
        H3["Blackwell Column Tiling"]
    end
    
    A1 --> B1 --> D1
    A2 --> B2 --> D3
    A3 --> B3 --> D4
    A4 --> B4 --> D5
    
    D1 -.-> H1
    D1 -.-> H2
    D4 -.-> H3
```

**Sources:** [src/liger_kernel/ops/rms_norm.py:57-73](), [src/liger_kernel/ops/layer_norm.py:27-43](), [src/liger_kernel/ops/fused_add_rms_norm.py:33-51](), [src/liger_kernel/ops/group_norm.py:29-48]()

---

## RMSNorm and Casting Modes

RMSNorm (Root Mean Square Normalization) is a key component in models like Llama and Gemma. Liger-Kernel supports specialized casting modes to match the numerical behavior of different model families.

### Casting Mode Definitions
Liger-Kernel defines three constants for casting behavior:
- `_CASTING_MODE_NONE` (-1): No upcasting; computation occurs in the input dtype.
- `_CASTING_MODE_LLAMA` (0): Upcasts only the variance calculation to FP32; weight multiplication happens in the original dtype.
- `_CASTING_MODE_GEMMA` (1): Upcasts all inputs (X and W) to FP32, computes the result, and casts the output back to the original dtype.

**Sources:** [src/liger_kernel/ops/rms_norm.py:52-54](), [src/liger_kernel/ops/rms_norm.py:97-105]()

### Model-Specific Variants
Liger-Kernel provides pre-configured classes for various architectures:

| Class | Model Family | Key Parameters |
| :--- | :--- | :--- |
| `LigerRMSNorm` | Llama, Mistral | `offset=0.0`, `casting_mode="llama"` |
| `LigerRMSNormForGemma` | Gemma | `offset=1.0`, `casting_mode="gemma"`, `init_fn="zeros"` |
| `LigerRMSNormForGemma4` | Gemma 4 | `offset=0.0`, `casting_mode="gemma"`, `init_fn="ones"` |
| `LigerRMSNormForOlmo2` | OLMo 2 | `in_place=False` |

**Sources:** [src/liger_kernel/transformers/rms_norm.py:7-35](), [src/liger_kernel/transformers/rms_norm.py:52-57](), [src/liger_kernel/transformers/rms_norm.py:73-100]()

---

## FusedAddRMSNorm

This kernel fuses the common transformer pattern: `residual = hidden_states + residual` followed by `hidden_states = RMSNorm(residual)`.

### Data Flow

```mermaid
graph LR
    X["Input X"] --> ADD["Addition"]
    R["Residual R"] --> ADD
    ADD --> S["New Residual S"]
    S --> STORE_S["Store S to Memory"]
    S --> RMS["RMS Calculation"]
    RMS --> NORM["Normalize S"]
    NORM --> W["Weight W"]
    W --> Y["Output Y"]
```

**Implementation Details:**
- **Forward:** The kernel loads `X` and `R`, computes `S = X + R`, and stores `S` back to memory (output residual). It then proceeds with standard RMSNorm on `S`. [src/liger_kernel/ops/fused_add_rms_norm.py:77-80]()
- **Backward:** Structured to reduce register pressure. `dW` is accumulated before `dX` to allow the compiler to reuse registers. The `dX` formula is factored as `rstd * m + c * X` to minimize live vectors. [src/liger_kernel/ops/fused_add_rms_norm.py:161-164]()

---

## GroupNorm Implementation

GroupNorm divides channels into groups and computes mean and variance per group. Liger-Kernel optimizes this by using an online algorithm for statistics and a flat loop over the hidden dimension to avoid padding waste.

### Kernel Logic
1. **Online Statistics:** Computes `sum(X)` and `sum(X^2)` in a single pass over the hidden dimension per group. [src/liger_kernel/ops/group_norm.py:61-75]()
2. **Flat Loop Normalization:** Instead of nested loops for channels and features, it iterates linearly. It calculates the `global_channel` for each offset to load the correct weight `W` and bias `B`. [src/liger_kernel/ops/group_norm.py:84-93]()
3. **Atomic Accumulation:** In the backward pass, gradients for shared weights and biases across the batch are accumulated using `tl.atomic_add`. [src/liger_kernel/ops/group_norm.py:176-177]()

---

## Specialized Normalization Layers

### PolyNorm
PolyNorm is a variant that uses polynomial normalization. Liger-Kernel provides `LigerPolyNorm` and `LigerPolyNormFunction`.
**Sources:** [src/liger_kernel/transformers/poly_norm.py:7-25]()

### ModulatedRMSNorm
Used in architectures requiring modulation (often vision or conditional models), where the normalization parameters are conditioned on an external embedding.
**Sources:** [src/liger_kernel/transformers/modulated_rms_norm.py:7-35]()

---

## Hardware-Specific Optimizations

### Ascend NPU (Unified Buffer Management)
On Ascend NPUs, memory is constrained by the Unified Buffer (UB).
- **Tiling:** Kernels like `attn_res` (Attention Residuals) use a tiling strategy along the feature dimension `D` to stay within UB limits. [src/liger_kernel/ops/backends/_ascend/ops/attn_res.py:50-65]()
- **Alignment:** Features are padded to `_FEAT_ALIGN = 16` to ensure aligned vector loads into the UB. [src/liger_kernel/ops/backends/_ascend/ops/attn_res.py:33-39]()

### XPU (Intel GPU)
For Intel XPU, kernels are launched with specific configurations to maximize throughput:
- **Large GRF:** The `grf_mode` is set to `"256"` or `"large"` to increase the available register file. [src/liger_kernel/ops/utils.py:156-164]()

### Blackwell (NVIDIA B200)
For very wide rows (e.g., `n_cols >= 16384`), Liger-Kernel uses **column tiling**.
- **Occupancy:** Splitting rows into `1024`-wide column tiles over a 2D grid prevents occupancy starvation and allows HBM saturation. [src/liger_kernel/ops/swiglu.py:10-15]()

---

## Technical Reference: Forward Kernel (RMSNorm)

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `Y_ptr` | Pointer | Output tensor pointer |
| `X_ptr` | Pointer | Input tensor pointer |
| `W_ptr` | Pointer | Weight tensor pointer |
| `RSTD_ptr` | Pointer | Pointer to store reciprocal standard deviation (cached for backward) |
| `eps` | float | Epsilon for numerical stability |
| `casting_mode` | constexpr | Logic switch for Llama/Gemma/None modes |

**Sources:** [src/liger_kernel/ops/rms_norm.py:58-73]()

---

# Page: Rotary Position Embeddings

# Rotary Position Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/scripts/benchmark_cross_entropy.py](benchmark/scripts/benchmark_cross_entropy.py)
- [benchmark/scripts/benchmark_fused_linear_cross_entropy.py](benchmark/scripts/benchmark_fused_linear_cross_entropy.py)
- [benchmark/scripts/benchmark_fused_linear_jsd.py](benchmark/scripts/benchmark_fused_linear_jsd.py)
- [benchmark/scripts/benchmark_jsd.py](benchmark/scripts/benchmark_jsd.py)
- [benchmark/scripts/benchmark_kl_div.py](benchmark/scripts/benchmark_kl_div.py)
- [benchmark/scripts/benchmark_llama4_rope.py](benchmark/scripts/benchmark_llama4_rope.py)
- [benchmark/scripts/benchmark_qwen2vl_mrope.py](benchmark/scripts/benchmark_qwen2vl_mrope.py)
- [benchmark/scripts/benchmark_rope.py](benchmark/scripts/benchmark_rope.py)
- [benchmark/scripts/benchmark_tvd.py](benchmark/scripts/benchmark_tvd.py)
- [src/liger_kernel/ops/backends/_ascend/ops/llama4_rope.py](src/liger_kernel/ops/backends/_ascend/ops/llama4_rope.py)
- [src/liger_kernel/ops/llama4_rope.py](src/liger_kernel/ops/llama4_rope.py)
- [src/liger_kernel/ops/qwen2vl_mrope.py](src/liger_kernel/ops/qwen2vl_mrope.py)
- [src/liger_kernel/ops/rope.py](src/liger_kernel/ops/rope.py)
- [src/liger_kernel/transformers/llama4_rope.py](src/liger_kernel/transformers/llama4_rope.py)
- [src/liger_kernel/transformers/model/glm4v.py](src/liger_kernel/transformers/model/glm4v.py)
- [src/liger_kernel/transformers/model/glm4v_moe.py](src/liger_kernel/transformers/model/glm4v_moe.py)
- [src/liger_kernel/transformers/model/qwen3_vl.py](src/liger_kernel/transformers/model/qwen3_vl.py)
- [src/liger_kernel/transformers/model/qwen3_vl_moe.py](src/liger_kernel/transformers/model/qwen3_vl_moe.py)
- [src/liger_kernel/transformers/qwen2vl_mrope.py](src/liger_kernel/transformers/qwen2vl_mrope.py)
- [src/liger_kernel/transformers/rope.py](src/liger_kernel/transformers/rope.py)
- [test/transformers/test_llama4_rope.py](test/transformers/test_llama4_rope.py)
- [test/transformers/test_qwen2vl_mrope.py](test/transformers/test_qwen2vl_mrope.py)

</details>



This document covers the Liger Kernel implementation of Rotary Position Embeddings (RoPE), a positional encoding mechanism used in modern transformer architectures. RoPE applies rotation matrices to query and key vectors to encode position information directly into attention computations.

For information about other attention components, see [Attention Mechanisms](#4.5). For the functional API that wraps this implementation, see [Functional API Reference](#4.6).

## Overview and Purpose

Rotary Position Embeddings provide an alternative to absolute or relative position encodings by rotating query and key vectors in a high-dimensional space based on their position in the sequence. The Liger implementation provides Triton-optimized kernels that perform this rotation efficiently for both forward and backward passes.

Liger Kernel supports three primary RoPE variants:
1.  **Standard RoPE:** Optimized for Llama, Mistral, and Qwen text models.
2.  **Llama4 RoPE:** Optimized for the interleaved complex layout used in Llama 4.
3.  **Multimodal RoPE (mMRoPE):** Specialized for Qwen2-VL/Qwen3-VL to handle 3D positional information for images and videos.

**Sources:** [src/liger_kernel/ops/rope.py:7-27](), [src/liger_kernel/ops/backends/_ascend/ops/llama4_rope.py:40-44](), [src/liger_kernel/transformers/qwen2vl_mrope.py:8-17]()

## Architecture

```mermaid
graph TB
    subgraph "Standard RoPE (Llama/Mistral)"
        S_FUNC["liger_rotary_pos_emb"]
        S_CLASS["LigerRopeFunction"]
        S_KERN["_triton_rope"]
    end
    
    subgraph "Llama4 RoPE"
        L4_FUNC["liger_llama4_rope"]
        L4_CLASS["LigerLlama4RopeFunction"]
        L4_KERN["_triton_llama4_rope"]
    end
    
    subgraph "Qwen Multimodal RoPE"
        MM_FUNC["liger_multimodal_rotary_pos_emb"]
        MM_CLASS["LigerQwen2VLMRopeFunction"]
        MM_KERN["_triton_qwen2vl_mrope"]
    end

    S_FUNC --> S_CLASS --> S_KERN
    L4_FUNC --> L4_CLASS --> L4_KERN
    MM_FUNC --> MM_CLASS --> MM_KERN
```

**Sources:** [src/liger_kernel/transformers/rope.py:8-24](), [src/liger_kernel/transformers/llama4_rope.py:8-21](), [src/liger_kernel/transformers/qwen2vl_mrope.py:17-20]()

## Core Components

### Standard RoPE (Llama/Mistral)

The standard implementation follows the HuggingFace Llama variant. The key optimization is a unified Triton kernel that handles both forward and backward operations with minimal memory overhead through in-place modifications.

| Function | Role |
|----------|------|
| `liger_rotary_pos_emb` | Functional API wrapper. [src/liger_kernel/transformers/rope.py:8-24]() |
| `rope_forward` | Prepares tensors (transposition, contiguity) and launches kernel. [src/liger_kernel/ops/rope.py:115-158]() |
| `_triton_rope` | JIT kernel performing in-place rotation using a split-half strategy. [src/liger_kernel/ops/rope.py:7-27]() |

### Llama4 RoPE Implementation

Llama4 RoPE uses an interleaved complex layout where real and imaginary parts are adjacent in the last dimension, rather than split into two halves.

```mermaid
graph LR
    subgraph "Llama4 Interleaved Layout"
        VEC["[r0, i0, r1, i1, ..., r(d/2), i(d/2)]"]
    end
    subgraph "Complex Rotation"
        ROT["new_r = r*cos - i*sin<br/>new_i = r*sin + i*cos"]
    end
    VEC --> ROT
```

**Sources:** [src/liger_kernel/ops/backends/_ascend/ops/llama4_rope.py:81-86](), [src/liger_kernel/ops/backends/_ascend/ops/llama4_rope.py:158-160]()

### Qwen Multimodal RoPE (mMRoPE)

For models like Qwen2-VL and Qwen3-VL, positional embeddings must account for temporal (T), height (H), and width (W) dimensions. The `mrope_section` parameter defines how the head dimension is partitioned to receive these different positional signals.

- **Data Flow:** The kernel `_triton_qwen2vl_mrope` loads three sets of `cos`/`sin` values corresponding to T, H, and W, and applies them to specific sections of the query/key vectors.
- **Vision Support:** `liger_rotary_pos_emb_vision` provides a modified interface for Qwen3-VL vision tokens, handling the necessary transpositions for (Seq, Head, Dim) layouts.

**Sources:** [src/liger_kernel/transformers/qwen2vl_mrope.py:17-20](), [src/liger_kernel/transformers/rope.py:27-64](), [test/transformers/test_qwen2vl_mrope.py:27-34]()

## Triton Kernel Implementation Details

### Mathematical Formulations

#### Standard RoPE (Split-Half)
For each position $m$, the kernel splits the head dimension $d$ into two halves $x_1, x_2$:
- $new\_x_1 = x_1 \cdot \cos(m\theta) - x_2 \cdot \sin(m\theta)$
- $new\_x_2 = x_2 \cdot \cos(m\theta) + x_1 \cdot \sin(m\theta)$
**Sources:** [src/liger_kernel/ops/rope.py:90-100]()

#### Llama4 RoPE (Interleaved)
For each pair $(r, i)$ in the head dimension:
- $new\_r = r \cdot \cos - i \cdot \sin$
- $new\_i = r \cdot \sin + i \cdot \cos$
Implemented using `tl.math.fma` for precision on NPU backends.
**Sources:** [src/liger_kernel/ops/backends/_ascend/ops/llama4_rope.py:84-85]()

### Hardware-Specific Optimizations

#### Ascend NPU Backend
The NPU implementation utilizes a `ub_manager` to compute a default tiling strategy, ensuring that the `BLOCK_Q` and `BLOCK_K` sizes fit within the Unified Buffer (UB).
**Sources:** [src/liger_kernel/ops/backends/_ascend/ops/llama4_rope.py:179-185]()

#### Contiguity and Transposition
Triton kernels expect physical storage to align with logical access patterns. Liger performs `transpose(1, 2)` to convert `(Batch, Head, Seq, Dim)` to `(Batch, Seq, Head, Dim)` before kernel execution.
**Sources:** [src/liger_kernel/ops/rope.py:118-119](), [src/liger_kernel/ops/rope.py:131-134]()

## Integration and Usage

### Model-Specific Patching
RoPE optimizations are integrated into models via the `lce_forward` method in model-specific files (e.g., Qwen3-VL, GLM4V). These models use the optimized RoPE kernels to reduce memory overhead during training.

| Model | Implementation File |
|-------|---------------------|
| Qwen3-VL | [src/liger_kernel/transformers/model/qwen3_vl.py]() |
| Qwen3-VL-MoE | [src/liger_kernel/transformers/model/qwen3_vl_moe.py]() |
| GLM4V-MoE | [src/liger_kernel/transformers/model/glm4v_moe.py]() |

### Benchmarking and Testing

Liger Kernel includes comprehensive benchmarks for RoPE variants, comparing them against standard HuggingFace implementations.

- **Speed/Memory:** Benchmarks sweep across sequence lengths and model configurations (hidden size, heads).
- **Correctness:** Tests validate forward and backward pass gradients using `torch.testing.assert_close`.

**Sources:** [benchmark/scripts/benchmark_rope.py:80-123](), [benchmark/scripts/benchmark_qwen2vl_mrope.py:85-129](), [test/transformers/test_qwen2vl_mrope.py:47-81]()

---

# Page: Activation Functions

# Activation Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liger_kernel/ops/dyt.py](src/liger_kernel/ops/dyt.py)
- [src/liger_kernel/ops/geglu.py](src/liger_kernel/ops/geglu.py)
- [src/liger_kernel/ops/relu_squared.py](src/liger_kernel/ops/relu_squared.py)
- [src/liger_kernel/ops/rms_norm.py](src/liger_kernel/ops/rms_norm.py)
- [src/liger_kernel/ops/swiglu.py](src/liger_kernel/ops/swiglu.py)
- [src/liger_kernel/ops/utils.py](src/liger_kernel/ops/utils.py)
- [src/liger_kernel/transformers/dyt.py](src/liger_kernel/transformers/dyt.py)
- [src/liger_kernel/transformers/relu_squared.py](src/liger_kernel/transformers/relu_squared.py)
- [src/liger_kernel/transformers/rms_norm.py](src/liger_kernel/transformers/rms_norm.py)
- [src/liger_kernel/transformers/swiglu.py](src/liger_kernel/transformers/swiglu.py)
- [test/transformers/test_dyt.py](test/transformers/test_dyt.py)
- [test/transformers/test_geglu.py](test/transformers/test_geglu.py)
- [test/transformers/test_layer_norm.py](test/transformers/test_layer_norm.py)
- [test/transformers/test_relu_squared.py](test/transformers/test_relu_squared.py)
- [test/transformers/test_rms_norm.py](test/transformers/test_rms_norm.py)
- [test/transformers/test_rope.py](test/transformers/test_rope.py)
- [test/transformers/test_swiglu.py](test/transformers/test_swiglu.py)

</details>



## Purpose and Scope

This document covers the fused activation function implementations in Liger Kernel, specifically the gated linear unit (GLU) variants and specialized functions like Dynamic Tanh (DyT) and ReLU-squared. These kernels fuse activation computation with element-wise multiplication or scaling to reduce memory overhead and improve throughput on hardware including NVIDIA GPUs (Hopper/Blackwell), AMD GPUs, and Ascend NPUs.

The implementations documented here include:
*   **SwiGLU**: SiLU (Swish) activation with gating, optimized for architectures like Llama, Mistral, and Falcon.
*   **GeGLU**: GELU activation with gating, optimized for Gemma and other models using tanh-approximated GELU.
*   **ReLU-squared**: Squared ReLU activation used in architectures like Primer and specific variants of MoE.
*   **Dynamic Tanh (DyT)**: A learnable activation function with alpha, gamma, and beta parameters.
*   **Hardware Optimizations**: Specific tiling strategies for NVIDIA Blackwell (B200) and NPU-specific core management.

---

## Gated Linear Unit Architecture

Most optimized activations in Liger Kernel follow the gated MLP structure where two parallel projections are combined via an activation function.

### Natural Language to Code Entity Mapping: GLU
The following diagram bridges the conceptual GLU architecture to the specific Triton kernel entities.

**Diagram: GLU Implementation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Input Tensor X"]
        Gate["Gate Projection"]
        Up["Up Projection"]
        Act["Activation Function"]
        Mul["Element-wise Mul"]
    end

    subgraph "Code Entity Space (Triton/Python)"
        A_ptr["a_ptr (Gate)"]
        B_ptr["b_ptr (Up)"]
        C_ptr["c_ptr (Output)"]
        
        SWI_FWD["_swiglu_forward_kernel"]
        GE_FWD["_geglu_tanh_forward_kernel"]
        
        SILU["silu(x) = x * tl.sigmoid(x)"]
        TANH["tanh_approx(x)"]
    end

    Input --> A_ptr
    Input --> B_ptr
    Gate --> A_ptr
    Up --> B_ptr
    Act --> SILU
    Act --> TANH
    A_ptr --> SWI_FWD
    B_ptr --> SWI_FWD
    SWI_FWD --> SILU
    SILU --> C_ptr
    
    A_ptr --> GE_FWD
    GE_FWD --> TANH
    TANH --> C_ptr
```
**Sources:** [src/liger_kernel/ops/swiglu.py:34-66](), [src/liger_kernel/ops/geglu.py:24-47]()

---

## SwiGLU Implementations

SwiGLU is the primary activation for Llama-style models. Liger Kernel implements this using `LigerSiLUMulFunction`.

### Mathematical Formulation
*   **Forward**: $y = \text{SiLU}(a \cdot \text{gate\_multiplier}) \odot b$
*   **Backward**: 
    *   $db = dc \odot \text{SiLU}(a)$
    *   $da = dc \odot (\text{SiLU}(a) \cdot (1 - \sigma(a)) + \sigma(a)) \odot b \odot \text{gate\_multiplier}$

### Hardware-Specific Optimizations
For NVIDIA Blackwell (B200) architectures, Liger Kernel implements a 2D column-tiling strategy to prevent occupancy starvation on wide rows (e.g., `n_cols >= 16384`).
*   **Tile Size**: Fixed at 1024 columns `_SWIGLU_TILE` [src/liger_kernel/ops/swiglu.py:15-15]().
*   **Grid**: Uses a 2D grid where `axis 0` selects the row and `axis 1` selects the column tile [src/liger_kernel/ops/swiglu.py:100-102]().

### Specialized Variants
*   **LigerFalconH1SwiGLUMLP**: Supports custom `gate_multiplier` and `down_multiplier` for Falcon H1 models [src/liger_kernel/transformers/swiglu.py:140-161]().
*   **LigerPhi3SwiGLUMLP**: Handles the fused `gate_up_proj` by chunking the input before applying the fused kernel [src/liger_kernel/transformers/swiglu.py:80-99]().

**Sources:** [src/liger_kernel/ops/swiglu.py:10-31](), [src/liger_kernel/ops/swiglu.py:69-96](), [src/liger_kernel/transformers/swiglu.py:8-22]()

---

## GeGLU Implementations

Used primarily in Gemma models, this implementation uses the tanh approximation of GELU.

### Implementation Details
The kernel `_geglu_tanh_forward_kernel` implements the following approximation:
$GELU(a) \approx 0.5 \cdot a \cdot (1 + \tanh(\sqrt{2/\pi} \cdot (a + 0.044715 \cdot a^3)))$ [src/liger_kernel/ops/geglu.py:38-46]().

**Forward Data Flow:**
1.  Load `a_row` (gate) and `b_row` (up).
2.  Cast `a_row` to `tl.float32` for numerical stability.
3.  Compute `tanh_arg` and `tanh_result`.
4.  Compute `geglu_a` and multiply by `b_row`.
5.  Store result in `c_row`.

**Sources:** [src/liger_kernel/ops/geglu.py:24-47](), [src/liger_kernel/transformers/geglu.py:14-16]()

---

## Dynamic Tanh (DyT)

Dynamic Tanh is a learnable activation function that scales the input and output using alpha, gamma, and beta parameters.

### Natural Language to Code Entity Mapping: DyT
**Diagram: DyT Kernel Mapping**
```mermaid
graph LR
    subgraph "Model Parameters"
        Alpha["Alpha (Scalar)"]
        Gamma["Gamma (Vector)"]
        Beta["Beta (Vector)"]
    end

    subgraph "Triton Kernels"
        FWD["_dyt_fwd_kernel"]
        BWD["_dyt_bwd_kernel"]
    end

    subgraph "Math Operations"
        T["tanh(alpha * x)"]
        Y["y = T * gamma + beta"]
    end

    Alpha --> FWD
    Gamma --> FWD
    Beta --> FWD
    FWD --> T
    T --> Y
    
    BWD --> DA["da (grad_alpha)"]
    BWD --> DG["dg (grad_gamma)"]
    BWD --> DB["db (grad_beta)"]
```
**Sources:** [src/liger_kernel/ops/dyt.py:34-52](), [src/liger_kernel/ops/dyt.py:70-99]()

### Key Features
*   **Autotuning**: Uses `triton.autotune` to pick optimal `BLOCK_N`, `num_stages`, and `num_warps` based on the input dimension `N` [src/liger_kernel/ops/dyt.py:24-32]().
*   **Hardware Diversity**: The backward pass calculates `NUM_SMS` dynamically for CUDA, XPU, and NPU (using `get_npu_core_count`) to manage gradient accumulation buffers `da`, `dg`, and `db` [src/liger_kernel/ops/dyt.py:130-137]().
*   **Memory Efficiency**: The backward kernel uses a reset-to-zero strategy for the `DA` buffer during autotuning to prevent stale data leaks [src/liger_kernel/ops/dyt.py:55-67]().

**Sources:** [src/liger_kernel/ops/dyt.py:34-52](), [src/liger_kernel/ops/dyt.py:70-99]()

---

## Summary of Activation Functions

| Activation | Function Class | Triton Kernel | Models |
| :--- | :--- | :--- | :--- |
| **SwiGLU** | `LigerSiLUMulFunction` | `_swiglu_forward_kernel` | Llama, Mistral, Phi3, Falcon |
| **GeGLU** | `LigerGELUMulFunction` | `_geglu_tanh_forward_kernel` | Gemma, Gemma2 |
| **DyT** | `LigerDyTFunction` | `_dyt_fwd_kernel` | Research/Custom |
| **ReLU^2** | `LigerReLU2MulFunction` | `_relu2_forward_kernel` | Primer, Specialized MoE |

### Global Utilities
*   **`calculate_settings(n)`**: Standardizes `BLOCK_SIZE` and `num_warps` selection, raising a `RuntimeError` if `n` exceeds `MAX_FUSED_SIZE` (65536) [src/liger_kernel/ops/utils.py:57-74]().
*   **`ensure_contiguous`**: A decorator used across all activation functions to ensure input tensors are contiguous before Triton kernel execution [src/liger_kernel/ops/utils.py:44-54]().
*   **`device_context(device)`**: Manages backend-specific device context (CUDA, XPU, NPU) for kernel launches [src/liger_kernel/ops/utils.py:33-41]().

**Sources:** [src/liger_kernel/ops/utils.py:29-74](), [src/liger_kernel/ops/swiglu.py:1-9]()

---

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/scripts/benchmark_attn_res.py](benchmark/scripts/benchmark_attn_res.py)
- [benchmark/scripts/benchmark_modulated_rms_norm.py](benchmark/scripts/benchmark_modulated_rms_norm.py)
- [docs/Low-Level-APIs.md](docs/Low-Level-APIs.md)
- [src/liger_kernel/ops/attn_res.py](src/liger_kernel/ops/attn_res.py)
- [src/liger_kernel/ops/backends/_ascend/ops/__init__.py](src/liger_kernel/ops/backends/_ascend/ops/__init__.py)
- [src/liger_kernel/ops/backends/_ascend/ops/fused_neighborhood_attention.py](src/liger_kernel/ops/backends/_ascend/ops/fused_neighborhood_attention.py)
- [src/liger_kernel/ops/backends/_ascend/ops/group_norm.py](src/liger_kernel/ops/backends/_ascend/ops/group_norm.py)
- [src/liger_kernel/ops/backends/_ascend/ops/mhc.py](src/liger_kernel/ops/backends/_ascend/ops/mhc.py)
- [src/liger_kernel/ops/modulated_rms_norm.py](src/liger_kernel/ops/modulated_rms_norm.py)
- [src/liger_kernel/ops/multi_token_attention.py](src/liger_kernel/ops/multi_token_attention.py)
- [src/liger_kernel/ops/softmax.py](src/liger_kernel/ops/softmax.py)
- [src/liger_kernel/transformers/modulated_rms_norm.py](src/liger_kernel/transformers/modulated_rms_norm.py)
- [src/liger_kernel/transformers/multi_token_attention.py](src/liger_kernel/transformers/multi_token_attention.py)
- [src/liger_kernel/transformers/softmax.py](src/liger_kernel/transformers/softmax.py)
- [test/transformers/test_attn_res.py](test/transformers/test_attn_res.py)
- [test/transformers/test_modulated_rms_norm.py](test/transformers/test_modulated_rms_norm.py)
- [test/transformers/test_softmax.py](test/transformers/test_softmax.py)

</details>



## Purpose and Scope

This page documents Liger Kernel's optimized attention-related operations: softmax, sparsemax, multi-token attention, fused neighborhood attention, and attention residuals (AttnRes). These kernels provide memory-efficient and high-performance implementations for attention computations in transformer models, including specialized mechanisms for multimodal and deep residual architectures.

For rotary position embeddings (RoPE), see [Rotary Position Embeddings](#4.3). For full model integration examples, see [Model-Specific Implementations](#3.3).

---

## Overview

Liger Kernel provides several attention-related optimizations:

| Operation | Class / Function | Key Features |
|-----------|-------|--------------|
| **Softmax** | `LigerSoftmaxFunction` | Single-block and multi-block kernels with online algorithm. [src/liger_kernel/ops/softmax.py:179-201]() |
| **Sparsemax** | `LigerSparsemaxFunction` | Sparse alternative to softmax with exact sparsity. [src/liger_kernel/ops/sparsemax.py:165-177]() |
| **Multi-Token Attention** | `LigerMultiTokenAttentionFunction` | Fused causal masking with softmax/sparsemax and conv2d. [src/liger_kernel/ops/multi_token_attention.py:118-207]() |
| **Neighborhood Attention** | `LigerFusedNeighborhoodAttentionFunction` | Optimized for Ascend NPU with unified buffer management. [src/liger_kernel/ops/backends/_ascend/ops/fused_neighborhood_attention.py:39-40]() |
| **Attention Residuals** | `LigerAttnResFunction` | Fused RMSNorm, softmax attention over depth blocks (Kimi/Moonshot AI). [src/liger_kernel/ops/attn_res.py:1-20]() |

**Sources:** [src/liger_kernel/ops/softmax.py](), [src/liger_kernel/ops/sparsemax.py](), [src/liger_kernel/ops/multi_token_attention.py](), [src/liger_kernel/ops/attn_res.py](), [src/liger_kernel/ops/backends/_ascend/ops/fused_neighborhood_attention.py]()

---

## Attention Residuals (AttnRes)

### Implementation Detail
`LigerAttnResFunction` implements the mechanism introduced by Moonshot AI to solve PreNorm dilution in deep transformers. It replaces standard residual connections with a softmax-weighted sum across multiple depth blocks.

```mermaid
graph TD
    V["V: Stacked Blocks [N, B, T, D]"]
    Wq["w_query: [D]"]
    Wn["w_norm: [D]"]
    
    subgraph "Triton Kernel: _attn_res_fwd_kernel"
        RMS["RMSNorm(V) per block"]
        Dot["Dot(w_query, normalized_V * w_norm)"]
        Softmax["Softmax over block dim N"]
        Sum["Weighted Sum: Σ(alpha_i * V_i)"]
    end
    
    Out["Output: [B, T, D]"]
    
    V --> RMS
    Wq --> Dot
    Wn --> Dot
    RMS --> Dot
    Dot --> Softmax
    Softmax --> Sum
    V --> Sum
    Sum --> Out
```
**Sources:** [src/liger_kernel/ops/attn_res.py:34-108](), [test/transformers/test_attn_res.py:23-36]()

### Key Optimizations
1. **Fission/Fusion**: The kernel fuses RMSNorm, dot products, softmax, and weighted summation into a single program per token position [src/liger_kernel/ops/attn_res.py:48-49]().
2. **Register Management**: Since the number of blocks $N$ is typically small ($\le 16$), scores are kept in registers using `tl.where` to avoid global memory spilling [src/liger_kernel/ops/attn_res.py:57-61]().
3. **Backward Pass**: The backward kernel `_attn_res_bwd_kernel` computes gradients for $V$, $w_{query}$, and $w_{norm}$ in a single pass, utilizing saved `Alpha` and `RSTD` tensors from the forward pass [src/liger_kernel/ops/attn_res.py:117-210]().

**Sources:** [src/liger_kernel/ops/attn_res.py:16-20, 117-210]()

---

## Softmax Implementation

### Architecture
`LigerSoftmaxFunction` at [src/liger_kernel/ops/softmax.py:179-201]() implements numerically stable softmax with adaptive kernel selection based on input size.

```mermaid
graph TB
    Input["Input Tensor x<br/>(arbitrary shape)"]
    Reshape["Reshape to 2D<br/>(*batch, n_cols)"]
    
    Decision{"n_cols <= BLOCK_SIZE?"}
    
    SingleBlock["_softmax_single_block_forward_kernel<br/>Single pass computation"]
    MultiBlock["_softmax_multi_block_forward_kernel<br/>Two-pass online algorithm"]
    
    Output["Output Tensor y<br/>Restore original shape"]
    
    Input --> Reshape
    Reshape --> Decision
    
    Decision -->|Yes| SingleBlock
    Decision -->|No| MultiBlock
    
    SingleBlock --> Output
    MultiBlock --> Output
```
**Sources:** [src/liger_kernel/ops/softmax.py:116-176]()

### Multi-Block Kernel
For large inputs ($n_{cols} > BLOCK\_SIZE$), the forward kernel at [src/liger_kernel/ops/softmax.py:33-60]() uses an online algorithm to avoid materializing full rows in memory:
- **Pass 1**: Iteratively updates running max and denominator sum using blocks.
- **Pass 2**: Computes final probabilities using the global statistics.

**Sources:** [src/liger_kernel/ops/softmax.py:33-60]()

---

## Fused Neighborhood Attention (Ascend NPU)

For Ascend NPU backends, Liger Kernel provides a specialized neighborhood attention implementation. It uses a **Unified Buffer (UB) Manager** to compute tiling strategies that fit within the NPU's local memory constraints.

### Kernel Components
1. **QK + Softmax**: `_sparse_neighborhood_qk_softmax_kernel` computes dot products between queries and keys within a local neighborhood defined by `kernel_size` and `dilation`, followed by a row-wise softmax [src/liger_kernel/ops/backends/_ascend/ops/fused_neighborhood_attention.py:22-123]().
2. **Attention-Value (AV)**: `_fused_neighborhood_attention_av_kernel` performs the weighted sum of values $V$ based on the computed attention scores [src/liger_kernel/ops/backends/_ascend/ops/fused_neighborhood_attention.py:126-224]().

### Tiling Strategy
The implementation calls `compute_default_tiling_strategy` at [src/liger_kernel/ops/backends/_ascend/ops/fused_neighborhood_attention.py:8]() to dynamically determine block sizes that maximize throughput while staying within NPU hardware limits.

**Sources:** [src/liger_kernel/ops/backends/_ascend/ops/fused_neighborhood_attention.py:8, 22-224]()

---

## Sparsemax Implementation

### Forward Computation
The forward kernel at [src/liger_kernel/ops/sparsemax.py:12-70]() implements the sparsemax projection:
1. **Sort**: Input is sorted descending [src/liger_kernel/ops/sparsemax.py:117]().
2. **Thresholding**: Computes threshold $\tau$ such that the output is the Euclidean projection onto the probability simplex.
3. **Sparsity**: Elements $x_i - \tau \le 0$ are set to exactly zero.

**Sources:** [src/liger_kernel/ops/sparsemax.py:12-70, 117]()

---

## Multi-Token Attention

### Overview
`LigerMultiTokenAttentionFunction` implements a mechanism used in specialized Meta Research models. It fuses:
- **Causal Masking**: Future token prevention via `_mask_inf_forward` [src/liger_kernel/ops/multi_token_attention.py:66-76]().
- **Activation**: Softmax or Sparsemax selection [src/liger_kernel/ops/multi_token_attention.py:129-135]().
- **Convolution**: Post-activation `conv2d` for spatial token interaction [src/liger_kernel/ops/multi_token_attention.py:151-160]().

### Integration
The `LigerMultiTokenAttention` module at [src/liger_kernel/transformers/multi_token_attention.py:11-64]() wraps the Triton kernels, providing a standard `nn.Module` interface with parameters for convolution weight and bias.

**Sources:** [src/liger_kernel/ops/multi_token_attention.py:118-207](), [src/liger_kernel/transformers/multi_token_attention.py:11-64]()

---

## Performance and Benchmarking

Performance is verified using dedicated scripts that compare Triton implementations against PyTorch baselines for speed and memory.

- **AttnRes**: Benchmarked in `benchmark/scripts/benchmark_attn_res.py` [benchmark/scripts/benchmark_attn_res.py:1-120]().
- **Multi-Token**: Benchmarked for both sparse and non-sparse modes [benchmark/scripts/benchmark_multi_token_attention.py]().
- **Softmax**: Verified for 3D inputs and large row sizes [test/transformers/test_softmax.py:16-26]().

**Sources:** [benchmark/scripts/benchmark_attn_res.py](), [test/transformers/test_softmax.py]()

---

# Page: Functional API Reference

# Functional API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/data/all_benchmark_data.csv](benchmark/data/all_benchmark_data.csv)
- [src/liger_kernel/ops/__init__.py](src/liger_kernel/ops/__init__.py)
- [src/liger_kernel/ops/experimental/mm_int8int2.py](src/liger_kernel/ops/experimental/mm_int8int2.py)
- [src/liger_kernel/ops/kl_div.py](src/liger_kernel/ops/kl_div.py)
- [src/liger_kernel/ops/tvd.py](src/liger_kernel/ops/tvd.py)
- [src/liger_kernel/transformers/functional.py](src/liger_kernel/transformers/functional.py)
- [src/liger_kernel/transformers/kl_div.py](src/liger_kernel/transformers/kl_div.py)
- [src/liger_kernel/transformers/tvd.py](src/liger_kernel/transformers/tvd.py)
- [test/resources/fake_configs/Qwen/Qwen2-VL-7B-Instruct/tokenizer_config.json](test/resources/fake_configs/Qwen/Qwen2-VL-7B-Instruct/tokenizer_config.json)
- [test/resources/fake_configs/meta-llama/Llama-3.2-11B-Vision-Instruct/tokenizer_config.json](test/resources/fake_configs/meta-llama/Llama-3.2-11B-Vision-Instruct/tokenizer_config.json)
- [test/transformers/test_embedding.py](test/transformers/test_embedding.py)
- [test/transformers/test_kl_div.py](test/transformers/test_kl_div.py)
- [test/transformers/test_mm_int8int2.py](test/transformers/test_mm_int8int2.py)
- [test/transformers/test_tvd.py](test/transformers/test_tvd.py)

</details>



This page provides reference documentation for Liger Kernel's functional APIs, which offer a PyTorch-native interface to the optimized Triton kernels. These functions follow PyTorch conventions and can be used as drop-in replacements for standard PyTorch operations.

For higher-level `nn.Module` wrappers, see [Cross Entropy and Fused Linear Cross Entropy](#4.1) through [Attention Mechanisms](#4.5). For the underlying Triton kernel implementations, refer to the Core Operations Layer documentation.

## API Organization

Liger Kernel's functional APIs are organized across two main modules:

1.  **`liger_kernel.transformers.functional`** - High-level functional APIs with enhanced features (z-loss, token accuracy, dataclass outputs). [src/liger_kernel/transformers/functional.py:1-260]()
2.  **`liger_kernel.ops`** - Lower-level autograd functions that map directly to Triton kernels (e.g., `LigerRMSNormFunction`, `LigerRopeFunction`). [src/liger_kernel/ops/__init__.py:1-100]()

### Functional API Data Flow

```mermaid
graph TB
    subgraph "User Code Space"
        USER["User Application / HF Trainer"]
    end
    
    subgraph "Natural Language Space (Functional API)"
        FUNC_MOD["liger_kernel.transformers.functional"]
        LCE["liger_cross_entropy"]
        LFLCE["liger_fused_linear_cross_entropy"]
        LKL["liger_kl_div"]
        LTVD["liger_tvd"]
    end
    
    subgraph "Code Entity Space (Autograd & Kernels)"
        CE_FUNC["LigerCrossEntropyFunction"]
        FLCE_FUNC["LigerFusedLinearCrossEntropyFunction"]
        KL_FUNC["LigerKLDivLossFunction"]
        TVD_FUNC["LigerTVDLossFunction"]
        KERNELS["Triton Kernels (@triton.jit)"]
    end
    
    USER --> LCE
    USER --> LFLCE
    USER --> LKL
    USER --> LTVD
    
    LCE --> CE_FUNC
    LFLCE --> FLCE_FUNC
    LKL --> KL_FUNC
    LTVD --> TVD_FUNC
    
    CE_FUNC --> KERNELS
    FLCE_FUNC --> KERNELS
    KL_FUNC --> KERNELS
    TVD_FUNC --> KERNELS
```
**Sources:** [src/liger_kernel/transformers/functional.py:44-245](), [src/liger_kernel/ops/__init__.py:35-100]()

---

## CrossEntropyOutput Dataclass

The `CrossEntropyOutput` dataclass is a structured return type for cross entropy operations that supports optional auxiliary outputs beyond the loss value. [src/liger_kernel/transformers/functional.py:34-40]()

### Definition
[src/liger_kernel/transformers/functional.py:34-40]()

| Field | Type | Description |
|-------|------|-------------|
| `loss` | `torch.Tensor` | The computed cross entropy loss value |
| `z_loss` | `Optional[torch.Tensor]` | Auxiliary z-loss term (LSE² scaling) for training stability. |
| `token_accuracy` | `Optional[torch.Tensor]` | Per-token accuracy metric. |
| `predicted_tokens` | `Optional[torch.Tensor]` | The argmax tokens predicted by the model. |

### Usage Pattern
Functions like `liger_cross_entropy` return either a scalar `torch.Tensor` (default) or a `CrossEntropyOutput` instance if any auxiliary flags (`return_z_loss`, `return_token_accuracy`, `return_predicted_tokens`) are set to `True`. [src/liger_kernel/transformers/functional.py:73-78]()

**Sources:** [src/liger_kernel/transformers/functional.py:34-40](), [src/liger_kernel/transformers/functional.py:73-78]()

---

## Cross Entropy Functions

### liger_cross_entropy
[src/liger_kernel/transformers/functional.py:44-58]()

Memory-efficient cross entropy loss using the online softmax algorithm. It computes loss and gradients in a single fused kernel pass without materializing full softmax probabilities.

*   **Key Parameters**: `input`, `target`, `ignore_index`, `label_smoothing`, `lse_square_scale`, `softcap`.
*   **Auxiliary Returns**: Supports `return_z_loss`, `return_token_accuracy`, and `return_predicted_tokens`. [src/liger_kernel/transformers/functional.py:55-57]()
*   **Implementation**: Wraps `LigerCrossEntropyFunction.apply`. [src/liger_kernel/transformers/functional.py:59-71]()

### liger_fused_linear_cross_entropy
[src/liger_kernel/transformers/functional.py:81-97]()

Fused linear projection and cross entropy loss. This optimization avoids materializing the `(B×T×V)` logit tensor by processing the projection and loss calculation in chunks.

*   **Key Parameters**: `input` (hidden states), `weight` (LM head), `target`, `bias`, `accum_dtype`.
*   **Memory Savings**: The `accum_dtype` parameter allows for high-precision gradient accumulation (e.g., `torch.float32`) while keeping inputs in `bfloat16` or `float16`. [src/liger_kernel/transformers/functional.py:93]()
*   **Implementation**: Wraps `LigerFusedLinearCrossEntropyFunction.apply`. [src/liger_kernel/transformers/functional.py:98-114]()

**Sources:** [src/liger_kernel/transformers/functional.py:44-121](), [src/liger_kernel/ops/fused_linear_cross_entropy.py:1-100]()

---

## Distillation and Divergence Losses

### liger_kl_div
[src/liger_kernel/transformers/functional.py:188-196]()

Functional interface for Kullback-Leibler divergence. It conforms to the PyTorch `torch.nn.functional.kl_div` signature.

*   **Kernel**: `LigerKLDivLossFunction`. [src/liger_kernel/ops/kl_div.py:187-209]()
*   **Behavior**: Default reduction in Liger is `batchmean` to match standard LLM training practices. [src/liger_kernel/transformers/functional.py:197]()
*   **Precision**: Supports `log_target` for numerical stability when targets are already in log-space. [src/liger_kernel/ops/kl_div.py:76-79]()

### liger_tvd
[src/liger_kernel/transformers/functional.py:241-245]()

Total Variation Distance (TVD) loss, commonly used in alignment or distillation tasks to measure the distance between two probability distributions.

*   **Kernel**: `LigerTVDLossFunction`. [src/liger_kernel/ops/tvd.py:163-177]()
*   **Optimization**: The kernel fuses reduction scaling (e.g., division by batch size) into the gradient computation to eliminate separate Python-level divisions. [src/liger_kernel/ops/tvd.py:88-100]()

**Sources:** [src/liger_kernel/transformers/functional.py:188-204](), [src/liger_kernel/ops/kl_div.py:1-209](), [src/liger_kernel/ops/tvd.py:1-201]()

---

## Normalization and Position Embeddings

### liger_rms_norm
[src/liger_kernel/transformers/functional.py:252-260]()

Optimized Root Mean Square Layer Normalization.

*   **Parameters**: `X` (input), `gamma` (weight), `eps`, `offset`, `casting_mode`.
*   **Casting Modes**: Supports `llama` (intermediate FP32 for RSTD) and `gemma` (full FP32 for normalization) to match specific architecture requirements. [src/liger_kernel/ops/rms_norm.py:1-50]()

### liger_rope
[src/liger_kernel/transformers/functional.py:248-250]()

Standard Rotary Position Embedding (RoPE) functional interface.

*   **Kernel**: `LigerRopeFunction`. [src/liger_kernel/ops/rope.py:1-185]()
*   **Data Flow**: Rotates query (`q`) and key (`k`) tensors using pre-computed `cos` and `sin` frequencies.

**Sources:** [src/liger_kernel/transformers/functional.py:248-260](), [src/liger_kernel/ops/rms_norm.py:85-87](), [src/liger_kernel/ops/rope.py:88-90]()

---

## Experimental and Specialized APIs

### liger_swiglu / liger_geglu
*   **liger_swiglu**: SiLU-gated linear unit. [src/liger_kernel/transformers/functional.py:263-265]()
*   **liger_geglu**: GELU-gated linear unit. [src/liger_kernel/transformers/functional.py:148-149]()
*   **Optimization**: These functions fuse the gating mechanism (element-wise multiplication after activation) into a single Triton kernel to reduce memory read/writes.

### liger_multi_token_attention
[src/liger_kernel/transformers/functional.py:214-223]()

A functional interface for multi-token attention, supporting both dense and sparse score tensors.

```mermaid
graph LR
    subgraph "Input Tensors"
        SCORES["scores: (B, C_in, L, L)"]
        WEIGHT["weight: (C_out, C_in//G, K, K)"]
    end
    
    subgraph "LigerMultiTokenAttentionFunction"
        CONV["Fused Convolution / Attention Kernel"]
    end
    
    subgraph "Output"
        OUT["Attentional Features"]
    end
    
    SCORES --> CONV
    WEIGHT --> CONV
    CONV --> OUT
```
**Sources:** [src/liger_kernel/transformers/functional.py:214-239](), [src/liger_kernel/ops/multi_token_attention.py:1-50]()

---

## Summary Table

| API Name | Autograd Class | Primary Use Case |
| :--- | :--- | :--- |
| `liger_cross_entropy` | `LigerCrossEntropyFunction` | Standard Language Modeling Loss |
| `liger_fused_linear_cross_entropy` | `LigerFusedLinearCrossEntropyFunction` | Memory-efficient LM Head + Loss |
| `liger_kl_div` | `LigerKLDivLossFunction` | Knowledge Distillation |
| `liger_tvd` | `LigerTVDLossFunction` | Distribution Alignment |
| `liger_rms_norm` | `LigerRMSNormFunction` | Llama/Gemma Normalization |
| `liger_rope` | `LigerRopeFunction` | Rotary Position Embeddings |
| `liger_swiglu` | `LigerSiLUMulFunction` | MLP Activation Gating |

**Sources:** [src/liger_kernel/transformers/functional.py:1-265](), [src/liger_kernel/ops/__init__.py:35-100]()

---

# Page: Mixture of Experts Kernels

# Mixture of Experts Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/scripts/benchmark_embedding.py](benchmark/scripts/benchmark_embedding.py)
- [benchmark/scripts/benchmark_fused_moe.py](benchmark/scripts/benchmark_fused_moe.py)
- [benchmark/scripts/benchmark_fused_neighborhood_attention.py](benchmark/scripts/benchmark_fused_neighborhood_attention.py)
- [benchmark/scripts/benchmark_mhc.py](benchmark/scripts/benchmark_mhc.py)
- [benchmark/scripts/benchmark_mhc_lm.py](benchmark/scripts/benchmark_mhc_lm.py)
- [benchmark/scripts/benchmark_multi_token_attention.py](benchmark/scripts/benchmark_multi_token_attention.py)
- [benchmark/scripts/benchmark_relu_squared.py](benchmark/scripts/benchmark_relu_squared.py)
- [benchmark/scripts/benchmark_softmax.py](benchmark/scripts/benchmark_softmax.py)
- [benchmark/scripts/benchmark_sparse_multi_token_attention.py](benchmark/scripts/benchmark_sparse_multi_token_attention.py)
- [benchmark/scripts/benchmark_sparsemax.py](benchmark/scripts/benchmark_sparsemax.py)
- [benchmark/scripts/benchmark_tiled_mlp.py](benchmark/scripts/benchmark_tiled_mlp.py)
- [src/liger_kernel/ops/backends/_ascend/ops/fused_moe.py](src/liger_kernel/ops/backends/_ascend/ops/fused_moe.py)
- [src/liger_kernel/ops/backends/_ascend/ops/fused_moe_kernels.py](src/liger_kernel/ops/backends/_ascend/ops/fused_moe_kernels.py)
- [src/liger_kernel/ops/fused_moe.py](src/liger_kernel/ops/fused_moe.py)
- [src/liger_kernel/ops/fused_moe_kernels.py](src/liger_kernel/ops/fused_moe_kernels.py)
- [src/liger_kernel/ops/mhc.py](src/liger_kernel/ops/mhc.py)
- [src/liger_kernel/transformers/mhc.py](src/liger_kernel/transformers/mhc.py)
- [test/transformers/test_fused_moe.py](test/transformers/test_fused_moe.py)
- [test/transformers/test_mhc.py](test/transformers/test_mhc.py)

</details>



The Mixture of Experts (MoE) subsystem in Liger Kernel provides highly optimized Triton implementations for sparse expert routing and computation. It addresses the memory and speed bottlenecks inherent in standard MoE implementations, which typically rely on expensive Python loops or inefficient scatter/gather operations.

## Fused MoE Implementation

The core of the MoE optimization is the `LigerFusedMoEFunction` [src/liger_kernel/ops/fused_moe.py:160-290](). It implements a fused grouped GEMM approach that combines token routing, expert computation (Gate-Up projection + SwiGLU activation), and down-projection into a single efficient pipeline.

### Architecture and Data Flow

The implementation is split into two primary phases: **Routing Metadata Generation** and **Fused Computation**.

#### 1. Routing Metadata Generation
Liger Kernel uses a three-kernel sequence to prepare the permutation arrays required for grouped GEMM without involving the CPU [src/liger_kernel/ops/fused_moe.py:35-133]():

*   **Kernel 1 (Histogram):** Counts `(token, k)` assignments per expert per tile [src/liger_kernel/ops/fused_moe_kernels.py:75-128]().
*   **Kernel 2 (Prefix Sum):** Converts tile counts into exclusive prefix sums and computes expert/tile offsets [src/liger_kernel/ops/fused_moe_kernels.py:137-233]().
*   **Kernel 3 (Scatter):** Sorts tokens by expert and assigns globally sorted positions, writing the final gather/scatter indices [src/liger_kernel/ops/fused_moe_kernels.py:236-357]().

#### 2. Fused Computation
The computation phase utilizes the metadata to execute expert layers efficiently:
*   **Up-Proj + SwiGLU:** Fuses the gate and up projections with the SiLU-based activation [src/liger_kernel/ops/fused_moe_kernels.py:465-594]().
*   **Down-Proj:** Executes the final linear transformation for each expert [src/liger_kernel/ops/fused_moe_kernels.py:614-724]().
*   **Token Aggregation:** A weighted gather-sum operation that reconstructs the original token order [src/liger_kernel/ops/fused_moe.py:136-152]().

### Code Entity Space Mapping

The following diagram maps the high-level MoE concepts to the specific Triton kernels and Python classes in the codebase.

**MoE System Entity Map**
```mermaid
graph TD
    subgraph "Python API Layer"
        LFM["LigerFusedMoEFunction"]
        CRM["compute_routing_metadata"]
    end

    subgraph "Routing Kernels (Triton)"
        K1["_moe_router_histogram_kernel"]
        K2["_moe_router_prefix_sum_kernel"]
        K3["_moe_router_scatter_kernel"]
    end

    subgraph "Computation Kernels (Triton)"
        UP["_fused_up_proj_swiglu_kernel"]
        DN["_fused_down_proj_kernel"]
        AGG["_token_gather_weighted_sum_kernel"]
    end

    LFM --> CRM
    CRM --> K1
    CRM --> K2
    CRM --> K3
    LFM --> UP
    LFM --> DN
    LFM --> AGG
```
**Sources:** [src/liger_kernel/ops/fused_moe.py:35-191](), [src/liger_kernel/ops/fused_moe_kernels.py:75-724]()

### Memory Efficiency
A key feature of `LigerFusedMoEFunction` is its memory-efficient backward pass. To avoid caching the large intermediate activation `Y` (sized $T \times K \times H$), the backward kernel recomputes $dA' = dO \times W_2^T$ on the fly [src/liger_kernel/ops/fused_moe.py:4-6]().

## Manifold-Constrained Hyper-Connections (MHC)

The MHC subsystem implements a specialized routing and connection mechanism designed for manifold-constrained architectures. It is implemented as a set of functional ops and a high-level `LigerMHC` module.

### MHC Components
The MHC implementation is broken down into three functional sub-kernels:
1.  **`liger_mhc_coeffs`:** Computes the coefficients ($h_{pre}$, $h_{post}$, $h_{res}$) used for routing and residual connections [benchmark/scripts/benchmark_mhc.py:59-69]().
2.  **`liger_mhc_pre`:** Performs the pre-layer weighted sum of tokens based on the manifold constraints [benchmark/scripts/benchmark_mhc.py:70-91]().
3.  **`liger_mhc_post_res`:** Handles the post-layer transformation and residual hyper-connections [benchmark/scripts/benchmark_mhc.py:92-117]().

**MHC Data Flow**
```mermaid
graph LR
    Input["Input Tokens (x)"] --> Coeffs["liger_mhc_coeffs"]
    Input --> Pre["liger_mhc_pre"]
    Coeffs --> Pre
    Pre --> Layer["Expert Layer (f)"]
    Layer --> PostRes["liger_mhc_post_res"]
    Coeffs --> PostRes
    Input --> PostRes
    PostRes --> Output["Output Tokens"]
```
**Sources:** [src/liger_kernel/transformers/mhc.py:1-50](), [benchmark/scripts/benchmark_mhc.py:29-118]()

## Ascend NPU Backend

Liger Kernel provides a specialized backend for Ascend NPU hardware located in `src/liger_kernel/ops/backends/_ascend/`. The NPU implementation accounts for specific hardware constraints:
*   **Grid Limits:** The launch grid is restricted to approximately 32K programs [src/liger_kernel/ops/backends/_ascend/ops/fused_moe_kernels.py:15]().
*   **Block Sizes:** Uses fixed block sizes (e.g., `ASCEND_GEMM_BLOCK_N = 192`, `ASCEND_GEMM_BLOCK_K = 64`) to optimize for vector-core UB/D-cache [src/liger_kernel/ops/backends/_ascend/ops/fused_moe_kernels.py:12-13]().
*   **Routing Logic:** Since `tl.sort` is unavailable on Ascend, ranks are assigned via vectorized per-expert cumsum operations in the scatter kernel [src/liger_kernel/ops/backends/_ascend/ops/fused_moe_kernels.py:148-150]().

**Sources:** [src/liger_kernel/ops/backends/_ascend/ops/fused_moe.py:43-141](), [src/liger_kernel/ops/backends/_ascend/ops/fused_moe_kernels.py:1-26]()

## Performance and Benchmarking

The MoE kernels are benchmarked against standard HuggingFace reference implementations (which typically use Python loops over experts).

| Feature | Liger MoE Kernel | Reference (HF) |
| :--- | :--- | :--- |
| **Routing** | Fused Triton Kernels | Python loop + `one_hot` |
| **GEMM** | Grouped GEMM | Sequential `nn.Linear` |
| **Backward** | Recomputed (Memory Efficient) | Cached Activations |
| **Hardware** | CUDA, NPU, XPU | Standard PyTorch |

**Sources:** [benchmark/scripts/benchmark_fused_moe.py:40-57](), [test/transformers/test_fused_moe.py:32-54]()

### Troubleshooting: Autotune OOM
If Triton's autotuner causes Out-Of-Memory (OOM) errors during the `do_bench` phase, users can set the environment variable `LIGER_FUSED_MOE_AUTOTUNE=0` to skip the benchmarking loop and use pinned configurations [src/liger_kernel/ops/fused_moe.py:168-171]().

---

# Page: Chunked Loss System (FlexChunkLoss)

# Chunked Loss System (FlexChunkLoss)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liger_kernel/chunked_loss/README.md](src/liger_kernel/chunked_loss/README.md)
- [src/liger_kernel/chunked_loss/__init__.py](src/liger_kernel/chunked_loss/__init__.py)
- [src/liger_kernel/chunked_loss/cosine_similarity_loss.py](src/liger_kernel/chunked_loss/cosine_similarity_loss.py)
- [src/liger_kernel/chunked_loss/cpo_loss.py](src/liger_kernel/chunked_loss/cpo_loss.py)
- [src/liger_kernel/chunked_loss/dpo_loss.py](src/liger_kernel/chunked_loss/dpo_loss.py)
- [src/liger_kernel/chunked_loss/functional.py](src/liger_kernel/chunked_loss/functional.py)
- [src/liger_kernel/chunked_loss/fused_linear_distillation.py](src/liger_kernel/chunked_loss/fused_linear_distillation.py)
- [src/liger_kernel/chunked_loss/fused_linear_preference.py](src/liger_kernel/chunked_loss/fused_linear_preference.py)
- [src/liger_kernel/chunked_loss/jsd_loss.py](src/liger_kernel/chunked_loss/jsd_loss.py)
- [src/liger_kernel/chunked_loss/orpo_loss.py](src/liger_kernel/chunked_loss/orpo_loss.py)
- [src/liger_kernel/chunked_loss/simpo_loss.py](src/liger_kernel/chunked_loss/simpo_loss.py)
- [test/chunked_loss/test_cosine_loss.py](test/chunked_loss/test_cosine_loss.py)
- [test/chunked_loss/test_cpo_loss.py](test/chunked_loss/test_cpo_loss.py)
- [test/chunked_loss/test_dpo_loss.py](test/chunked_loss/test_dpo_loss.py)
- [test/chunked_loss/test_jsd_loss.py](test/chunked_loss/test_jsd_loss.py)
- [test/chunked_loss/test_orpo_loss.py](test/chunked_loss/test_orpo_loss.py)
- [test/chunked_loss/test_simpo_loss.py](test/chunked_loss/test_simpo_loss.py)

</details>



The Chunked Loss System (FlexChunkLoss) implements memory-efficient optimization losses for post-training alignment and knowledge distillation of large language models. This system processes large vocabulary-sized tensors in chunks to achieve up to 80% memory reduction by avoiding the materialization of full logit tensors during forward and backward passes.

For information about the fused linear cross-entropy kernel used in pretraining, see [Cross Entropy and Fused Linear Cross Entropy](#4.1). For trainer integration patterns, see [Integration Patterns](#2.2).

## System Architecture

The FlexChunkLoss system is built upon abstract base classes that provide chunking infrastructure, with specialized implementations for preference optimization, distillation, and reinforcement learning. All losses fuse the final linear layer computation with the loss calculation to avoid storing $B \times T \times V$ logit tensors.

```mermaid
graph TB
    subgraph "Base Classes"
        PB["LigerFusedLinearPreferenceBase<br/>(Paired Preferences)"]
        UB["LigerFusedLinearUnpairedPreferenceBase<br/>(Unpaired Preferences)"]
        DB["LigerFusedLinearDistillationBase<br/>(Knowledge Distillation)"]
    end
    
    subgraph "Preference Optimization"
        DPO["LigerFusedLinearDPOLoss"]
        CPO["LigerFusedLinearCPOLoss"]
        ORPO["LigerFusedLinearORPOLoss"]
        SimPO["LigerFusedLinearSimPOLoss"]
        KTO["LigerFusedLinearKTOLoss"]
    end
    
    subgraph "Distillation & RL"
        JSD["LigerFusedLinearJSDLoss"]
        COS["LigerFusedLinearCosineSimilarityLoss"]
        GRPO["LigerFusedLinearGRPOLoss"]
    end
    
    subgraph "Core Logic"
        CF["chunk_forward()<br/>Compute logits and log probs"]
        CL["_compute_loss()<br/>Calculate chunk loss"]
        GA["torch.func.grad_and_value<br/>Auto-diff over chunks"]
    end
    
    PB --> DPO
    PB --> CPO
    PB --> ORPO
    PB --> SimPO
    UB --> KTO
    DB --> JSD
    DB --> COS
    
    PB --> CF
    UB --> CF
    DB --> CF
    
    CF --> CL
    CL --> GA
```
**Sources:** [src/liger_kernel/chunked_loss/fused_linear_preference.py:9-69](), [src/liger_kernel/chunked_loss/fused_linear_distillation.py:11-171](), [src/liger_kernel/chunked_loss/dpo_loss.py:7-153](), [src/liger_kernel/chunked_loss/jsd_loss.py:12-57]()

## Subsystems

FlexChunkLoss is organized into four main categories, each detailed in its own child page:

### Base Architecture
The foundation of the system relies on `torch.func.grad_and_value` to compute gradients for a single chunk of data, which are then accumulated into the main gradient tensors. This eliminates the need for a global backward pass over the entire batch.

For details, see [Base Architecture](#5.1).

**Sources:** [src/liger_kernel/chunked_loss/fused_linear_preference.py:106-127](), [src/liger_kernel/chunked_loss/fused_linear_distillation.py:202-225]()

### Preference Optimization Losses
Implements memory-efficient versions of popular alignment algorithms. These losses handle paired data (chosen vs. rejected responses) by stacking them on the batch dimension and processing them through a fused linear layer.
*   **DPO**: Direct Preference Optimization (and variants like APO, SPPO, DiscoPOP).
*   **CPO**: Conservative Policy Optimization.
*   **ORPO**: Odds-Ratio Preference Optimization (reference-model free).
*   **SimPO**: Simple Preference Optimization with length-normalized margins.
*   **KTO**: Kahneman-Tversky Optimization (unpaired data support).

For details, see [Preference Optimization Losses](#5.2).

**Sources:** [src/liger_kernel/chunked_loss/dpo_loss.py:60-145](), [src/liger_kernel/chunked_loss/cpo_loss.py:32-40](), [src/liger_kernel/chunked_loss/orpo_loss.py:31-43](), [src/liger_kernel/chunked_loss/simpo_loss.py:40-48]()

### Distillation Losses
The `LigerFusedLinearDistillationBase` provides the framework for Knowledge Distillation (KD). It computes student logits and gradients while treating teacher logits as fixed targets, supporting vocabularies where the teacher and student might have different padding.
*   **JSD**: Jensen-Shannon Divergence loss.
*   **Cosine Similarity**: Logit-based similarity loss.

For details, see [Distillation Losses](#5.3).

**Sources:** [src/liger_kernel/chunked_loss/fused_linear_distillation.py:67-148](), [src/liger_kernel/chunked_loss/jsd_loss.py:30-57]()

### GRPO and PPO Losses
Specialized support for Group Relative Policy Optimization (GRPO), commonly used in reasoning model training (e.g., DeepSeek-R1). This includes a fused selective log-softmax that computes log-probabilities only for relevant tokens within a group, significantly reducing the memory footprint of large-group RL training.

For details, see [GRPO and PPO Losses](#5.4).

**Sources:** [src/liger_kernel/chunked_loss/grpo_loss.py:1-200]() (inferred from `__init__.py`)

## Chunking Logic Overview

The chunking mechanism is implemented in the `forward` method of the base classes. It iterates through the input tensor along the batch dimension, creating slices of size `chunk_size`.

| Component | Role |
| :--- | :--- |
| `CHUNK_SIZE` | Configurable parameter determining how many batch elements to process at once. |
| `fused_fwd_bwd` | A `torch.func.grad_and_value` wrapped function that performs the forward and backward pass for one chunk. |
| `grad_weight` | Accumulator for the linear layer weight gradients, updated via `add_`. |
| `loss_acc` | Accumulator for the total loss, summed across all chunks. |

```mermaid
graph LR
    subgraph "Input Space"
        Input["_input [B*T, H]"]
        Target["target [B*T]"]
    end

    subgraph "Processing Space"
        direction TB
        C1["Chunk 1"]
        C2["Chunk 2"]
        CN["Chunk N"]
    end

    subgraph "Gradient Space"
        GW["grad_weight [V, H]"]
        GI["grad_input [B*T, H]"]
    end

    Input --> C1 & C2 & CN
    C1 -->|"grad_and_value"| GW & GI
    C2 -->|"grad_and_value"| GW & GI
    CN -->|"grad_and_value"| GW & GI
```
**Sources:** [src/liger_kernel/chunked_loss/fused_linear_preference.py:71-174](), [src/liger_kernel/chunked_loss/fused_linear_distillation.py:202-255]()

## Key Files and Classes

| Class Name | File Path | Description |
| :--- | :--- | :--- |
| `LigerFusedLinearPreferenceBase` | [src/liger_kernel/chunked_loss/fused_linear_preference.py:9]() | Base class for paired preference alignment. |
| `LigerFusedLinearDistillationBase` | [src/liger_kernel/chunked_loss/fused_linear_distillation.py:11]() | Base class for knowledge distillation. |
| `LigerFusedLinearDPOFunction` | [src/liger_kernel/chunked_loss/dpo_loss.py:7]() | Implementation of the DPO autograd function. |
| `LigerFusedLinearJSDFunction` | [src/liger_kernel/chunked_loss/jsd_loss.py:12]() | Implementation of the JSD autograd function. |
| `liger_fused_linear_dpo` | [src/liger_kernel/chunked_loss/functional.py]() | Functional API for DPO. |

**Sources:** [src/liger_kernel/chunked_loss/__init__.py:1-8](), [src/liger_kernel/chunked_loss/functional.py:1-17]()

---

# Page: Base Architecture

# Base Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liger_kernel/chunked_loss/README.md](src/liger_kernel/chunked_loss/README.md)
- [src/liger_kernel/chunked_loss/__init__.py](src/liger_kernel/chunked_loss/__init__.py)
- [src/liger_kernel/chunked_loss/cosine_similarity_loss.py](src/liger_kernel/chunked_loss/cosine_similarity_loss.py)
- [src/liger_kernel/chunked_loss/cpo_loss.py](src/liger_kernel/chunked_loss/cpo_loss.py)
- [src/liger_kernel/chunked_loss/dpo_loss.py](src/liger_kernel/chunked_loss/dpo_loss.py)
- [src/liger_kernel/chunked_loss/functional.py](src/liger_kernel/chunked_loss/functional.py)
- [src/liger_kernel/chunked_loss/fused_linear_distillation.py](src/liger_kernel/chunked_loss/fused_linear_distillation.py)
- [src/liger_kernel/chunked_loss/fused_linear_preference.py](src/liger_kernel/chunked_loss/fused_linear_preference.py)
- [src/liger_kernel/chunked_loss/fused_linear_unpaired_preference.py](src/liger_kernel/chunked_loss/fused_linear_unpaired_preference.py)
- [src/liger_kernel/chunked_loss/jsd_loss.py](src/liger_kernel/chunked_loss/jsd_loss.py)
- [src/liger_kernel/chunked_loss/kto_loss.py](src/liger_kernel/chunked_loss/kto_loss.py)
- [src/liger_kernel/chunked_loss/orpo_loss.py](src/liger_kernel/chunked_loss/orpo_loss.py)
- [src/liger_kernel/chunked_loss/simpo_loss.py](src/liger_kernel/chunked_loss/simpo_loss.py)
- [test/chunked_loss/test_cosine_loss.py](test/chunked_loss/test_cosine_loss.py)
- [test/chunked_loss/test_cpo_loss.py](test/chunked_loss/test_cpo_loss.py)
- [test/chunked_loss/test_dpo_loss.py](test/chunked_loss/test_dpo_loss.py)
- [test/chunked_loss/test_jsd_loss.py](test/chunked_loss/test_jsd_loss.py)
- [test/chunked_loss/test_kto_loss.py](test/chunked_loss/test_kto_loss.py)
- [test/chunked_loss/test_orpo_loss.py](test/chunked_loss/test_orpo_loss.py)
- [test/chunked_loss/test_simpo_loss.py](test/chunked_loss/test_simpo_loss.py)

</details>



This page documents the foundational architecture for fused linear preference and distillation losses in Liger Kernel. It covers the abstract base classes: `LigerFusedLinearPreferenceBase` for paired preference losses (DPO, CPO, ORPO, SimPO), `LigerFusedLinearUnpairedPreferenceBase` for unpaired preference losses (KTO), and `LigerFusedLinearDistillationBase` for distillation objectives (JSD, Cosine Similarity).

**Scope**: This page focuses on the abstract base architecture and chunking mechanism. For details on specific preference loss implementations, see page 5.2. For distillation loss implementations, see page 5.3.

---

## Overview

The chunked loss architecture provides a memory-efficient framework for computing losses that combine linear projections with preference or distillation objectives. By processing inputs in chunks and fusing the linear layer with loss computation, it achieves ~80% memory savings compared to materializing full logits.

Three abstract base classes provide the foundation:
- **`LigerFusedLinearPreferenceBase`**: For paired preference losses where chosen and rejected examples are provided together (DPO, CPO, ORPO, SimPO). [src/liger_kernel/chunked_loss/fused_linear_preference.py:9-16]()
- **`LigerFusedLinearUnpairedPreferenceBase`**: For unpaired preference losses where examples have binary labels (KTO). [src/liger_kernel/chunked_loss/fused_linear_unpaired_preference.py:9-16]()
- **`LigerFusedLinearDistillationBase`**: For knowledge distillation losses where a student model learns from a teacher model (JSD, Cosine Similarity). [src/liger_kernel/chunked_loss/fused_linear_distillation.py:11-28]()

**Sources**: 
- [src/liger_kernel/chunked_loss/fused_linear_preference.py:1-433]()
- [src/liger_kernel/chunked_loss/fused_linear_unpaired_preference.py:1-314]()
- [src/liger_kernel/chunked_loss/fused_linear_distillation.py:1-264]()

---

## Class Hierarchy Diagram

```mermaid
graph TD
    AutogradFunc["torch.autograd.Function"]
    
    PairedBase["LigerFusedLinearPreferenceBase"]
    UnpairedBase["LigerFusedLinearUnpairedPreferenceBase"]
    DistillBase["LigerFusedLinearDistillationBase"]
    
    AutogradFunc --> PairedBase
    AutogradFunc --> UnpairedBase
    AutogradFunc --> DistillBase
    
    subgraph "Paired Preference Losses"
        DPO["LigerFusedLinearDPOFunction"]
        CPO["LigerFusedLinearCPOFunction"]
        ORPO["LigerFusedLinearORPOFunction"]
        SimPO["LigerFusedLinearSimPOFunction"]
    end
    
    subgraph "Unpaired Preference Losses"
        KTO["LigerFusedLinearKTOFunction"]
    end

    subgraph "Distillation Losses"
        JSD["LigerFusedLinearJSDFunction"]
    end
    
    PairedBase --> DPO
    PairedBase --> CPO
    PairedBase --> ORPO
    PairedBase --> SimPO
    UnpairedBase --> KTO
    DistillBase --> JSD
    
    subgraph "nn.Module Wrappers"
        DPOModule["LigerFusedLinearDPOLoss"]
        CPOModule["LigerFusedLinearCPOLoss"]
        ORPOModule["LigerFusedLinearORPOLoss"]
        SimPOModule["LigerFusedLinearSimPOLoss"]
        KTOModule["LigerFusedLinearKTOLoss"]
        JSDModule["LigerFusedLinearJSDLoss"]
    end
    
    DPO -.->|"apply()"| DPOModule
    CPO -.->|"apply()"| CPOModule
    ORPO -.->|"apply()"| ORPOModule
    SimPO -.->|"apply()"| SimPOModule
    KTO -.->|"apply()"| KTOModule
    JSD -.->|"apply()"| JSDModule
```

**Sources**: 
- [src/liger_kernel/chunked_loss/fused_linear_preference.py:9-433]()
- [src/liger_kernel/chunked_loss/fused_linear_unpaired_preference.py:9-314]()
- [src/liger_kernel/chunked_loss/fused_linear_distillation.py:11-264]()
- [src/liger_kernel/chunked_loss/dpo_loss.py:7-162]()
- [src/liger_kernel/chunked_loss/jsd_loss.py:12-134]()

---

## Core Components

### LigerFusedLinearPreferenceBase

The base class is a `torch.autograd.Function` that implements custom forward and backward passes with chunked computation. It expects input batches where chosen and rejected examples are stacked along the batch dimension. [src/liger_kernel/chunked_loss/fused_linear_preference.py:9-16]()

**Key responsibilities**:
- Chunk input/target tensors to control memory usage. [src/liger_kernel/chunked_loss/fused_linear_preference.py:220-230]()
- Accumulate gradients across chunks using `torch.func.grad_and_value`. [src/liger_kernel/chunked_loss/fused_linear_preference.py:106-127]()
- Orchestrate forward/backward fusion via `torch.compile`. [src/liger_kernel/chunked_loss/fused_linear_preference.py:192-200]()
- Aggregate metrics (log probabilities, logits means, auxiliary outputs). [src/liger_kernel/chunked_loss/fused_linear_preference.py:252-264]()

### LigerFusedLinearDistillationBase

Specifically designed for knowledge distillation. Unlike preference bases, it computes gradients only for the student model while treating the teacher model outputs as targets (via `torch.no_grad`). [src/liger_kernel/chunked_loss/fused_linear_distillation.py:49-53]()

**Sources**: [src/liger_kernel/chunked_loss/fused_linear_distillation.py:11-28]()

### Implementation Examples

| Loss Type | Base Class | preference_loss_fn / distillation_loss_fn | Formula |
|-----------|------------|------------------------------------------|---------|
| **DPO** | Paired | [dpo_loss.py:9-153]() | `-log(σ(β(log π/π_ref chosen - log π/π_ref rejected)))` |
| **CPO** | Paired | [cpo_loss.py:9-40]() | `-log(σ(β(chosen_logps - rejected_logps)))` |
| **ORPO** | Paired | [orpo_loss.py:9-43]() | `-β·log(σ(log_odds_chosen - log_odds_rejected))` |
| **SimPO** | Paired | [simpo_loss.py:9-48]() | `-log(σ(β(chosen_logps - rejected_logps) - γ))` |
| **KTO** | Unpaired | [kto_loss.py:9-69]() | `1 - σ(β·(logratios - KL)·multiplier)` |
| **JSD** | Distill | [jsd_loss.py:14-57]() | `β·KL(mean||teacher) + (1-β)·KL(mean||student)` |

**Sources**: 
- [src/liger_kernel/chunked_loss/dpo_loss.py:9-153]()
- [src/liger_kernel/chunked_loss/cpo_loss.py:9-40]()
- [src/liger_kernel/chunked_loss/orpo_loss.py:9-43]()
- [src/liger_kernel/chunked_loss/simpo_loss.py:9-48]()
- [src/liger_kernel/chunked_loss/kto_loss.py:9-69]()
- [src/liger_kernel/chunked_loss/jsd_loss.py:14-57]()

---

## Execution Flow Diagram

```mermaid
graph TD
    Start["forward() entry"]
    
    Start --> Init["Initialize gradient accumulators:<br/>grad_weight, grad_bias<br/>grad_chosen_inputs, grad_rejected_inputs"]
    
    Init --> Chunk["Split inputs into chunks:<br/>chunks = max(1, batch_size // (2·CHUNK_SIZE))"]
    
    Chunk --> Loop{For each<br/>chunk}
    
    Loop -->|next chunk| FusedFwdBwd["fused_fwd_bwd():<br/>torch.func.grad_and_value"]
    
    FusedFwdBwd --> ComputeLoss["_compute_loss()"]
    
    ComputeLoss --> ChunkFwd["chunk_forward():<br/>- Linear projection<br/>- Log softmax<br/>- Gather log probs"]
    
    ChunkFwd --> RefModel{use_ref_model?}
    
    RefModel -->|Yes| RefFwd["Reference model<br/>chunk_forward()"]
    RefModel -->|No| PrefLoss
    
    RefFwd --> PrefLoss["preference_loss_fn():<br/>Subclass-specific loss"]
    
    PrefLoss --> NLL{compute_nll_loss?}
    
    NLL -->|Yes| AddNLL["loss = α·nll_loss + preference_loss"]
    NLL -->|No| ReturnLoss["loss = preference_loss"]
    
    AddNLL --> Accumulate
    ReturnLoss --> Accumulate
    
    Accumulate["Accumulate:<br/>- gradients (weight, bias, input)<br/>- loss<br/>- metrics (logps, logits_mean)<br/>- auxiliary outputs"]
    
    Accumulate --> Loop
    
    Loop -->|done| Concat["Concatenate accumulated:<br/>- grad_inputs (chosen + rejected)<br/>- metrics tensors"]
    
    Concat --> SaveCtx["Save for backward:<br/>ctx.save_for_backward(grad_input, grad_weight, grad_bias)"]
    
    SaveCtx --> Return["Return: (loss, metrics_tuple)"]
```

**Sources**: [src/liger_kernel/chunked_loss/fused_linear_preference.py:17-264]()

---

## Gradient Accumulation with torch.func

The base classes use `torch.func.grad_and_value` to compute gradients and loss values simultaneously for each chunk. This functional approach allows Liger to compute gradients for a chunk and then immediately free the large intermediate logit tensors. [src/liger_kernel/chunked_loss/fused_linear_preference.py:106-127]()

### Implementation Detail

```python
def fused_fwd_bwd(input_chunk, target_chunk, ref_input_chunk, chosen_nll_target_chunk):
    if bias is not None:
        # Compute gradients for input, weight, and bias
        return torch.func.grad_and_value(compute_loss, argnums=(0, 1, 3), has_aux=True)(
            input_chunk, weight, target_chunk, bias, ...
        )
    else:
        # Compute gradients for input and weight only
        return torch.func.grad_and_value(compute_loss, argnums=(0, 1), has_aux=True)(
            input_chunk, weight, target_chunk, ...
        )
```

**Sources**: [src/liger_kernel/chunked_loss/fused_linear_preference.py:110-126]()

---

## Chunking Strategy

Chunking is the primary mechanism for memory reduction. Instead of computing the full logit matrix, Liger splits the batch into smaller pieces.

### Paired Preference Chunking
In `LigerFusedLinearPreferenceBase`, the batch is assumed to be stacked chosen and rejected responses. Chunks are created by taking slices from both halves:

```python
len_chosen = target.shape[0] // 2
chunks = max(1, _input.shape[0] // (2 * CHUNK_SIZE))

_chosen_input_chunks = torch.chunk(_input[:len_chosen], chunks=chunks, dim=0)
_rejected_input_chunks = torch.chunk(_input[len_chosen:], chunks=chunks, dim=0)
```

**Sources**: [src/liger_kernel/chunked_loss/fused_linear_preference.py:220-224]()

### Distillation Chunking
In `LigerFusedLinearDistillationBase`, the input is chunked directly as student and teacher hidden states are processed in parallel.

```python
student_input_chunks = torch.chunk(student_input, chunks=chunks, dim=0)
teacher_input_chunks = torch.chunk(teacher_input, chunks=chunks, dim=0)
target_chunks = torch.chunk(target, chunks=chunks, dim=0)
```

**Sources**: [src/liger_kernel/chunked_loss/fused_linear_distillation.py:214-216]()

---

## Memory Optimization Summary

The FlexChunkLoss architecture achieves memory savings through:

1. **Chunked Processing**: Never materializes full `(batch_size, seq_len, vocab_size)` logits tensor. [src/liger_kernel/chunked_loss/fused_linear_preference.py:70-71]()
2. **Fused Linear + Loss**: Computes logits chunk-by-chunk and immediately consumes them in loss computation via `torch.func.grad_and_value`. [src/liger_kernel/chunked_loss/fused_linear_preference.py:128-145]()
3. **Gradient Accumulation**: Accumulates gradients for weights and biases across chunks, storing only the input gradients. [src/liger_kernel/chunked_loss/fused_linear_preference.py:161-164]()
4. **Teacher no_grad**: In distillation, teacher model projections are wrapped in `torch.no_grad()` to avoid storing teacher-side activations. [src/liger_kernel/chunked_loss/fused_linear_distillation.py:49-53]()

**Sources**: 
- [src/liger_kernel/chunked_loss/fused_linear_preference.py:70-264]()
- [src/liger_kernel/chunked_loss/fused_linear_distillation.py:173-255]()

---

# Page: Preference Optimization Losses

# Preference Optimization Losses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/scripts/benchmark_cpo_loss.py](benchmark/scripts/benchmark_cpo_loss.py)
- [benchmark/scripts/benchmark_distill_cosine_loss.py](benchmark/scripts/benchmark_distill_cosine_loss.py)
- [benchmark/scripts/benchmark_distill_jsd_loss.py](benchmark/scripts/benchmark_distill_jsd_loss.py)
- [benchmark/scripts/benchmark_dpo_loss.py](benchmark/scripts/benchmark_dpo_loss.py)
- [benchmark/scripts/benchmark_grpo_loss.py](benchmark/scripts/benchmark_grpo_loss.py)
- [benchmark/scripts/benchmark_kto_loss.py](benchmark/scripts/benchmark_kto_loss.py)
- [benchmark/scripts/benchmark_orpo_loss.py](benchmark/scripts/benchmark_orpo_loss.py)
- [benchmark/scripts/benchmark_simpo_loss.py](benchmark/scripts/benchmark_simpo_loss.py)
- [docs/images/post-training.png](docs/images/post-training.png)
- [src/liger_kernel/chunked_loss/cpo_loss.py](src/liger_kernel/chunked_loss/cpo_loss.py)
- [src/liger_kernel/chunked_loss/dpo_loss.py](src/liger_kernel/chunked_loss/dpo_loss.py)
- [src/liger_kernel/chunked_loss/fused_linear_preference.py](src/liger_kernel/chunked_loss/fused_linear_preference.py)
- [src/liger_kernel/chunked_loss/fused_linear_unpaired_preference.py](src/liger_kernel/chunked_loss/fused_linear_unpaired_preference.py)
- [src/liger_kernel/chunked_loss/kto_loss.py](src/liger_kernel/chunked_loss/kto_loss.py)
- [src/liger_kernel/chunked_loss/orpo_loss.py](src/liger_kernel/chunked_loss/orpo_loss.py)
- [src/liger_kernel/chunked_loss/simpo_loss.py](src/liger_kernel/chunked_loss/simpo_loss.py)
- [src/liger_kernel/transformers/fsdp.py](src/liger_kernel/transformers/fsdp.py)
- [src/liger_kernel/transformers/trainer/orpo_trainer.py](src/liger_kernel/transformers/trainer/orpo_trainer.py)
- [test/chunked_loss/test_cpo_loss.py](test/chunked_loss/test_cpo_loss.py)
- [test/chunked_loss/test_dpo_loss.py](test/chunked_loss/test_dpo_loss.py)
- [test/chunked_loss/test_kto_loss.py](test/chunked_loss/test_kto_loss.py)
- [test/chunked_loss/test_orpo_loss.py](test/chunked_loss/test_orpo_loss.py)
- [test/chunked_loss/test_simpo_loss.py](test/chunked_loss/test_simpo_loss.py)

</details>



This document details the preference optimization loss functions implemented in Liger Kernel for alignment training. These losses enable memory-efficient training with chosen/rejected preference pairs by fusing the final linear layer (LM head) with the loss computation and utilizing a chunked processing framework to minimize peak memory usage.

## Architecture Overview

The preference optimization losses in Liger Kernel are built on a unified architecture that combines linear layer computations with preference-based loss calculations.

### Core Components Architecture

```mermaid
graph TB
    subgraph "Base Framework"
        Base["LigerFusedLinearPreferenceBase"]
        UnpairedBase["LigerFusedLinearUnpairedPreferenceBase"]
    end
    
    subgraph "Paired Losses (Chosen + Rejected)"
        Base --> DPO["LigerFusedLinearDPOFunction"]
        Base --> ORPO["LigerFusedLinearORPOFunction"] 
        Base --> CPO["LigerFusedLinearCPOFunction"]
        Base --> SimPO["LigerFusedLinearSimPOFunction"]
    end

    subgraph "Unpaired Losses"
        UnpairedBase --> KTO["LigerFusedLinearKTOFunction"]
    end
    
    subgraph "Internal Processing Logic"
        BaseFwd["forward()"]
        ChunkFwd["chunk_forward()"]
        ComputeLoss["_compute_loss()"]
        PrefLoss["preference_loss_fn()"]
    end
    
    Base --> BaseFwd
    BaseFwd --> ChunkFwd
    BaseFwd --> ComputeLoss
    ComputeLoss --> PrefLoss
    
    style Base fill:#f9f9f9
    style UnpairedBase fill:#f9f9f9
```
Sources: [src/liger_kernel/chunked_loss/fused_linear_preference.py:9-40](), [src/liger_kernel/chunked_loss/fused_linear_unpaired_preference.py:7-15](), [src/liger_kernel/chunked_loss/dpo_loss.py:7-19]()

### Data Flow and Code Entity Mapping

This diagram maps the natural language steps of the preference optimization process to specific code entities within `LigerFusedLinearPreferenceBase`.

```mermaid
graph LR
    subgraph "Policy Model Forward"
        Step1["1. Stack Chosen/Rejected Inputs"] --> Entity1["_input (Tensor)"]
        Entity1 --> Entity2["chunk_forward()"]
        Entity2 --> Entity3["torch.func.grad_and_value()"]
    end
    
    subgraph "Loss Computation"
        Entity3 --> Entity4["_compute_loss()"]
        Entity4 --> Entity5["preference_loss_fn()"]
    end
    
    subgraph "Reference Model (Optional)"
        Ref1["ref_input"] --> Entity2
        Ref2["ref_weight"] --> Entity2
    end

    subgraph "Gradient Flow"
        Entity5 --> Entity6["grad_weight.add_()"]
        Entity5 --> Entity7["grad_chosen_inputs.append()"]
    end

    style Entity2 stroke-dasharray: 5 5
    style Entity5 stroke-width:4px
```
Sources: [src/liger_kernel/chunked_loss/fused_linear_preference.py:106-126](), [src/liger_kernel/chunked_loss/fused_linear_preference.py:161-164](), [src/liger_kernel/chunked_loss/fused_linear_preference.py:277-326]()

## Base Frameworks

### LigerFusedLinearPreferenceBase (Paired)
This class handles data where each training example consists of a chosen and a rejected completion. It orchestrates the chunking logic, calculating logits and log probabilities for both completions within the same forward pass to optimize cache locality and memory.

**Key Implementation Details:**
- **Chunking Strategy**: It loops over chunks of size `chunk_size` (number of batch pairs) [src/liger_kernel/chunked_loss/fused_linear_preference.py:71-208]().
- **Gradient Fusion**: Uses `torch.func.grad_and_value` to compute gradients of the input, weight, and bias with respect to the fused loss in a single functional call [src/liger_kernel/chunked_loss/fused_linear_preference.py:110-126]().
- **NLL Integration**: Optionally computes a standard Cross-Entropy (NLL) loss component alongside the preference loss [src/liger_kernel/chunked_loss/fused_linear_preference.py:404-432]().

### LigerFusedLinearUnpairedPreferenceBase
Used for methods like KTO where chosen and rejected samples are not necessarily paired in the same batch. It uses `preference_labels` to mask and route log probabilities correctly during the preference loss calculation.

Sources: [src/liger_kernel/chunked_loss/fused_linear_unpaired_preference.py:7-20](), [src/liger_kernel/chunked_loss/kto_loss.py:7-15]()

## DPO and Variants

`LigerFusedLinearDPOFunction` implements Direct Preference Optimization and a wide array of research variants through the `loss_type` parameter.

### Supported Loss Types

| `loss_type` | Description | Formula / Reference |
| :--- | :--- | :--- |
| `sigmoid` | Standard DPO | `-F.logsigmoid(beta * (logratios_w - logratios_l))` [src/liger_kernel/chunked_loss/dpo_loss.py:60-61]() |
| `hinge` | Hinge loss on normalized likelihood | `torch.relu(1 - beta * (logratios_w - logratios_l))` [src/liger_kernel/chunked_loss/dpo_loss.py:63-66]() |
| `exo_pair` | EXO-pref variant | Minimizes KL divergence between policy and target distribution [src/liger_kernel/chunked_loss/dpo_loss.py:74-87]() |
| `nca_pair` | NCA-style preference loss | Uses `log_sigmoid` on individual rewards [src/liger_kernel/chunked_loss/dpo_loss.py:89-95]() |
| `robust` | cDPO (Robust DPO) | Assumes a fraction of labels are flipped [src/liger_kernel/chunked_loss/dpo_loss.py:97-106]() |
| `sppo_hard` | Hard probability SPPO | Quadratic penalty on log ratios [src/liger_kernel/chunked_loss/dpo_loss.py:112-120]() |
| `apo_zero` | APO (chosen > default) | `1 - sigmoid(beta * chosen_logratios) + sigmoid(beta * rejected_logratios)` [src/liger_kernel/chunked_loss/dpo_loss.py:122-128]() |
| `apo_down` | APO (chosen < default) | Decreases both likelihoods with specific margins [src/liger_kernel/chunked_loss/dpo_loss.py:130-137]() |
| `discopop` | DiscoPOP | Modulation term using `discopop_tau` temperature [src/liger_kernel/chunked_loss/dpo_loss.py:139-145]() |

Sources: [src/liger_kernel/chunked_loss/dpo_loss.py:60-151]()

## ORPO (Odds Ratio Preference Optimization)

ORPO (`LigerFusedLinearORPOFunction`) is designed to align models without a reference model by optimizing the odds ratio.

**Mathematical Formulation:**
The odds ratio loss is computed as:
`log_odds = (chosen_logps - rejected_logps) - (log1p(-exp(chosen_logps)) - log1p(-exp(rejected_logps)))`
`loss = -beta * F.logsigmoid(log_odds)`

Sources: [src/liger_kernel/chunked_loss/orpo_loss.py:9-35]()

## CPO (Conservative Policy Optimization)

CPO (`LigerFusedLinearCPOFunction`) focuses on conservative updates, often used in scenarios where reference models are unavailable or undesirable.

**Mathematical Formulation:**
`logits = beta * (chosen_logps - rejected_logps)`
`loss = -F.logsigmoid(logits) * (1 - label_smoothing) - F.logsigmoid(-logits) * label_smoothing`

Sources: [src/liger_kernel/chunked_loss/cpo_loss.py:9-35]()

## SimPO (Simple Preference Optimization)

SimPO (`LigerFusedLinearSimPOFunction`) improves upon standard preference optimization by adding a margin term `gamma` and typically using length-normalized log probabilities.

**Mathematical Formulation:**
`logits = beta * (chosen_logps - rejected_logps) - gamma`
`loss = -F.logsigmoid(logits)`

Sources: [src/liger_kernel/chunked_loss/simpo_loss.py:9-43]()

## KTO (Kahneman-Tversky Optimization)

KTO (`LigerFusedLinearKTOFunction`) implements a loss based on prospect theory, handling unpaired data by comparing log ratios against a precomputed KL divergence term.

**Mathematical Formulation:**
- **Chosen samples**: `1 - F.sigmoid(beta * (chosen_logratios - kl))`
- **Rejected samples**: `1 - F.sigmoid(beta * (kl - rejected_logratios))`

Sources: [test/chunked_loss/test_kto_loss.py:60-81](), [src/liger_kernel/chunked_loss/kto_loss.py:7-19]()

## Usage and Benchmarking

Liger Kernel provides `torch.nn.Module` wrappers for these functions, such as `LigerFusedLinearDPOLoss` [src/liger_kernel/chunked_loss/dpo_loss.py:232-286]() and `LigerFusedLinearORPOLoss` [src/liger_kernel/chunked_loss/orpo_loss.py:97-144]().

### Benchmarking Performance
The implementation includes comprehensive benchmark scripts for speed and memory verification:
- `benchmark/scripts/benchmark_dpo_loss.py`
- `benchmark/scripts/benchmark_orpo_loss.py`
- `benchmark/scripts/benchmark_cpo_loss.py`
- `benchmark/scripts/benchmark_simpo_loss.py`
- `benchmark/scripts/benchmark_kto_loss.py`

These scripts compare Liger implementations against standard HuggingFace/TRL implementations, measuring "forward", "backward", and "full" operation modes [benchmark/scripts/benchmark_dpo_loss.py:109-124]().

Sources: [benchmark/scripts/benchmark_dpo_loss.py:1-124](), [benchmark/scripts/benchmark_orpo_loss.py:1-102](), [benchmark/scripts/benchmark_simpo_loss.py:1-102]()

---

# Page: Distillation Losses

# Distillation Losses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/scripts/benchmark_cpo_loss.py](benchmark/scripts/benchmark_cpo_loss.py)
- [benchmark/scripts/benchmark_distill_cosine_loss.py](benchmark/scripts/benchmark_distill_cosine_loss.py)
- [benchmark/scripts/benchmark_distill_jsd_loss.py](benchmark/scripts/benchmark_distill_jsd_loss.py)
- [benchmark/scripts/benchmark_dpo_loss.py](benchmark/scripts/benchmark_dpo_loss.py)
- [benchmark/scripts/benchmark_grpo_loss.py](benchmark/scripts/benchmark_grpo_loss.py)
- [benchmark/scripts/benchmark_kto_loss.py](benchmark/scripts/benchmark_kto_loss.py)
- [benchmark/scripts/benchmark_orpo_loss.py](benchmark/scripts/benchmark_orpo_loss.py)
- [benchmark/scripts/benchmark_simpo_loss.py](benchmark/scripts/benchmark_simpo_loss.py)
- [docs/images/post-training.png](docs/images/post-training.png)
- [src/liger_kernel/chunked_loss/README.md](src/liger_kernel/chunked_loss/README.md)
- [src/liger_kernel/chunked_loss/__init__.py](src/liger_kernel/chunked_loss/__init__.py)
- [src/liger_kernel/chunked_loss/cosine_similarity_loss.py](src/liger_kernel/chunked_loss/cosine_similarity_loss.py)
- [src/liger_kernel/chunked_loss/functional.py](src/liger_kernel/chunked_loss/functional.py)
- [src/liger_kernel/chunked_loss/fused_linear_distillation.py](src/liger_kernel/chunked_loss/fused_linear_distillation.py)
- [src/liger_kernel/chunked_loss/jsd_loss.py](src/liger_kernel/chunked_loss/jsd_loss.py)
- [src/liger_kernel/ops/fused_linear_jsd.py](src/liger_kernel/ops/fused_linear_jsd.py)
- [src/liger_kernel/ops/jsd.py](src/liger_kernel/ops/jsd.py)
- [src/liger_kernel/transformers/fused_linear_jsd.py](src/liger_kernel/transformers/fused_linear_jsd.py)
- [src/liger_kernel/transformers/jsd.py](src/liger_kernel/transformers/jsd.py)
- [test/chunked_loss/test_cosine_loss.py](test/chunked_loss/test_cosine_loss.py)
- [test/chunked_loss/test_jsd_loss.py](test/chunked_loss/test_jsd_loss.py)
- [test/transformers/test_fused_linear_jsd.py](test/transformers/test_fused_linear_jsd.py)
- [test/transformers/test_jsd.py](test/transformers/test_jsd.py)

</details>



## Purpose and Scope

This page documents the distillation loss implementations in Liger Kernel for knowledge distillation workflows. Knowledge distillation transfers knowledge from a larger "teacher" model to a smaller "student" model by training the student to match the teacher's output distributions.

Liger Kernel provides a flexible base class `LigerFusedLinearDistillationBase` [src/liger_kernel/chunked_loss/fused_linear_distillation.py:11-28]() for memory-efficient distillation. Currently, it supports `LigerFusedLinearJSD` (Jensen-Shannon Divergence) and `LigerFusedLinearCosineLoss` (Cosine Similarity). These losses achieve significant memory efficiency through chunked processing and operator fusion, avoiding the materialization of full vocabulary logits for large models.

For preference optimization losses (DPO, CPO, ORPO, etc.), see [5.2](). For the base architecture patterns shared across all chunked losses, see [5.1]().

---

## Overview

Distillation losses enable knowledge transfer between models by matching output distributions or feature representations. Unlike preference optimization losses that compare chosen vs. rejected sequences, distillation losses compare the student model's predictions against a teacher model's predictions at each token position.

### Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Input Structure** | Student and teacher hidden states, weights, and optional biases |
| **Comparison** | Student distribution/features vs. teacher distribution/features |
| **Teacher Model** | Typically frozen (no gradients) during training [src/liger_kernel/chunked_loss/fused_linear_distillation.py:49-52]() |
| **Memory Optimization** | Fused variants avoid materializing full vocabulary logits (B × T × V) |
| **Temperature Scaling** | Controls the smoothness of probability distributions [src/liger_kernel/chunked_loss/fused_linear_distillation.py:119-120]() |

### Supported Loss Functions

| Loss Type | Class Name | Implementation Details |
|-----------|-----------|-------------------|
| Jensen-Shannon Divergence | `LigerFusedLinearJSD` | Symmetric KL-based divergence [src/liger_kernel/chunked_loss/jsd_loss.py:12-57]() |
| Cosine Similarity | `LigerFusedLinearCosineLoss` | Feature-level similarity matching [src/liger_kernel/chunked_loss/cosine_similarity_loss.py]() |

Sources: [src/liger_kernel/chunked_loss/fused_linear_distillation.py:11-171](), [src/liger_kernel/chunked_loss/jsd_loss.py:12-116]()

---

## Core Architecture: LigerFusedLinearDistillationBase

The `LigerFusedLinearDistillationBase` class provides the infrastructure for chunked distillation. It handles the linear projection of hidden states into logits, temperature scaling, and the integration of "hard" (Cross-Entropy) and "soft" (Distillation) losses.

### Implementation Logic
1. **Chunking**: The input is split into chunks of size `chunk_size` [src/liger_kernel/chunked_loss/fused_linear_distillation.py:202-203]().
2. **Forward Chunk**: For each chunk, it computes student and teacher logits [src/liger_kernel/chunked_loss/fused_linear_distillation.py:42-53]().
3. **Vocab Padding**: If the teacher and student have different vocabulary sizes (common in some Qwen models), the student logits are padded to match the teacher [src/liger_kernel/chunked_loss/fused_linear_distillation.py:128-135]().
4. **Combined Loss**: The total loss is a weighted sum: `weight_hard_loss * hard_loss + weight_soft_loss * soft_loss` [src/liger_kernel/chunked_loss/fused_linear_distillation.py:147]().

### Distillation Data Flow

```mermaid
graph TB
    subgraph "Input Space"
        S_In["student_input<br/>(BT, H_s)"]
        T_In["teacher_input<br/>(BT, H_t)"]
        S_Wt["student_weight<br/>(V, H_s)"]
        T_Wt["teacher_weight<br/>(V, H_t)"]
        Labels["target<br/>(BT)"]
    end

    subgraph "LigerFusedLinearDistillationBase._compute_loss"
        direction TB
        LogitGen["chunk_forward()<br/>(Linear Proj)"]
        TempScale["/= temperature"]
        SoftLoss["distillation_loss_fn()"]
        HardLoss["F.nll_loss()"]
        TotalLoss["Weighted Sum"]
    end

    subgraph "Concrete Implementations"
        JSD["LigerFusedLinearJSDFunction"]
        Cosine["LigerFusedLinearCosineFunction"]
    end

    S_In & T_In & S_Wt & T_Wt --> LogitGen
    LogitGen --> TempScale
    TempScale --> SoftLoss
    Labels --> HardLoss
    SoftLoss & HardLoss --> TotalLoss
    JSD -- "implements" --> SoftLoss
    Cosine -- "implements" --> SoftLoss
```

Sources: [src/liger_kernel/chunked_loss/fused_linear_distillation.py:30-149](), [src/liger_kernel/chunked_loss/jsd_loss.py:12-57]()

---

## Jensen-Shannon Divergence (JSD)

`LigerFusedLinearJSD` implements a generalized JSD loss. It is symmetric and often more stable than standard KL divergence.

### Mathematical Formulation
The JSD between student ($Q$) and teacher ($P$) is computed as:
$$M = (1-\beta)Q + \beta P$$
$$JSD = (1-\beta)KL(Q || M) + \beta KL(P || M)$$

In the implementation [src/liger_kernel/chunked_loss/jsd_loss.py:33-47]():
- `beta=0`: Equivalent to Forward KL ($KL(P||Q)$).
- `beta=1`: Equivalent to Reverse KL ($KL(Q||P)$).
- `beta=0.5`: Standard symmetric JSD.

### Fused JSD Implementation Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        BaseClass["LigerFusedLinearDistillationBase"]
        JSDFunc["LigerFusedLinearJSDFunction"]
        JSDModule["LigerFusedLinearJSDLoss"]
        TritonJSD["_jsd_kernel (Triton)"]
    end

    subgraph "Logic Flow"
        CallSite["User Model Forward"]
        ChunkLoop["Chunked Forward/Backward"]
        KLComp["KL Divergence Sum"]
    end

    CallSite --> JSDModule
    JSDModule --> JSDFunc
    JSDFunc -- "overrides distillation_loss_fn" --> BaseClass
    BaseClass -- "chunking logic" --> ChunkLoop
    JSDFunc -- "calls for non-fused" --> TritonJSD
    TritonJSD --> KLComp
```

Sources: [src/liger_kernel/chunked_loss/jsd_loss.py:12-171](), [src/liger_kernel/ops/fused_linear_jsd.py:23-157](), [src/liger_kernel/ops/jsd.py:12-94]()

---

## Memory Optimization Details

The primary benefit of the fused distillation kernels is the reduction of peak memory by avoiding large intermediate logit tensors.

### Memory Comparison
For a batch size $B$, sequence length $T$, and vocabulary size $V$:

| Approach | Logit Memory | Gradient Memory |
| :--- | :--- | :--- |
| **Standard PyTorch** | $2 \times (B \times T \times V) \times \text{dtype\_size}$ | $1 \times (B \times T \times V) \times \text{dtype\_size}$ |
| **Liger Fused** | $2 \times (\text{chunk\_size} \times V) \times \text{dtype\_size}$ | $0$ (Fused into weight grads) |

For $V=128,000$ and $BT=4096$, standard distillation requires ~2.6GB just for logits (FP32). Liger reduces this to a few megabytes per chunk [src/liger_kernel/ops/fused_linear_jsd.py:45-51]().

Sources: [src/liger_kernel/ops/fused_linear_jsd.py:38-51](), [src/liger_kernel/chunked_loss/fused_linear_distillation.py:202-220]()

---

## Usage Example

The `LigerFusedLinearJSDLoss` module can be used as a drop-in replacement for standard distillation heads.

```python
from liger_kernel.chunked_loss import LigerFusedLinearJSDLoss

# Initialize the loss module
distill_loss = LigerFusedLinearJSDLoss(
    weight_hard_loss=0.5,
    weight_soft_loss=0.5,
    beta=0.5,
    temperature=2.0,
    chunk_size=1024
)

# In the training loop:
# student_hidden: (BT, H_s)
# teacher_hidden: (BT, H_t)
# target: (BT,)
loss = distill_loss(
    student_input=student_hidden,
    student_weight=model.lm_head.weight,
    teacher_input=teacher_hidden,
    teacher_weight=teacher_model.lm_head.weight,
    true_labels=target
)
```

Sources: [src/liger_kernel/chunked_loss/jsd_loss.py:136-171](), [test/chunked_loss/test_jsd_loss.py:180-210]()

---

## Technical Implementation Notes

### Gradient Computation
The backward pass for the student model is handled by `torch.func.grad_and_value` within the chunk loop [src/liger_kernel/chunked_loss/fused_linear_distillation.py:221-236](). This allows Liger to support any differentiable `distillation_loss_fn` without manual Triton gradient derivation for every new loss type.

### Teacher Logits
Teacher logits are always computed under `torch.no_grad()` [src/liger_kernel/chunked_loss/fused_linear_distillation.py:49-52](), as distillation typically assumes a frozen teacher.

### Numerical Stability
- Log-softmax is computed in `float32` regardless of input precision to avoid overflow [src/liger_kernel/chunked_loss/fused_linear_distillation.py:46]().
- Temperature scaling is applied before the distillation loss function to control distribution entropy [src/liger_kernel/chunked_loss/fused_linear_distillation.py:119-120]().

Sources: [src/liger_kernel/chunked_loss/fused_linear_distillation.py:42-64](), [src/liger_kernel/chunked_loss/fused_linear_distillation.py:221-236]()

---

# Page: GRPO and PPO Losses

# GRPO and PPO Losses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/scripts/benchmark_cpo_loss.py](benchmark/scripts/benchmark_cpo_loss.py)
- [benchmark/scripts/benchmark_distill_cosine_loss.py](benchmark/scripts/benchmark_distill_cosine_loss.py)
- [benchmark/scripts/benchmark_distill_jsd_loss.py](benchmark/scripts/benchmark_distill_jsd_loss.py)
- [benchmark/scripts/benchmark_dpo_loss.py](benchmark/scripts/benchmark_dpo_loss.py)
- [benchmark/scripts/benchmark_grpo_loss.py](benchmark/scripts/benchmark_grpo_loss.py)
- [benchmark/scripts/benchmark_grpo_loss_kernel.py](benchmark/scripts/benchmark_grpo_loss_kernel.py)
- [benchmark/scripts/benchmark_kto_loss.py](benchmark/scripts/benchmark_kto_loss.py)
- [benchmark/scripts/benchmark_orpo_loss.py](benchmark/scripts/benchmark_orpo_loss.py)
- [benchmark/scripts/benchmark_simpo_loss.py](benchmark/scripts/benchmark_simpo_loss.py)
- [docs/images/post-training.png](docs/images/post-training.png)
- [src/liger_kernel/chunked_loss/fused_linear_ppo.py](src/liger_kernel/chunked_loss/fused_linear_ppo.py)
- [src/liger_kernel/chunked_loss/grpo_loss.py](src/liger_kernel/chunked_loss/grpo_loss.py)
- [src/liger_kernel/ops/grpo_loss.py](src/liger_kernel/ops/grpo_loss.py)
- [src/liger_kernel/transformers/grpo_loss.py](src/liger_kernel/transformers/grpo_loss.py)
- [test/chunked_loss/test_grpo_loss.py](test/chunked_loss/test_grpo_loss.py)
- [test/transformers/test_grpo_loss.py](test/transformers/test_grpo_loss.py)

</details>



This page documents the implementation of Group Relative Policy Optimization (GRPO) and its variants within the Liger Kernel. The system is designed to provide memory-efficient, high-performance loss computation for reinforcement learning from human feedback (RLHF) and alignment tasks, specifically optimized for integration with frameworks like HuggingFace `trl`.

## Overview

Liger Kernel provides a fused and chunked implementation of GRPO and PPO-style losses. By fusing the linear projection (LM Head) with the log-softmax and policy gradient calculations, the system avoids materializing large logit tensors (shape `[B, L, V]`), which are the primary memory bottleneck in alignment training [src/liger_kernel/chunked_loss/fused_linear_ppo.py:19-23]().

### Supported Loss Variants
The system supports a wide array of policy optimization algorithms through a unified interface:
*   **GRPO / DAPO / BNPO / DR_GRPO / LUSPO**: Standard PPO-style clipping applied at different granularities [src/liger_kernel/ops/grpo_loss.py:12-17]().
*   **CISPO (Clipped Importance Sampling Policy Optimization)**: Uses upper-bound only clipping with detached coefficients and a log-probability multiplication term [src/liger_kernel/ops/grpo_loss.py:168-174]().
*   **SAPO (Soft Adaptive Policy Optimization)**: Replaces hard clipping with a sigmoid-based soft gate controlled by temperature [src/liger_kernel/chunked_loss/grpo_loss.py:54-74]().
*   **VESPO (Value-Enhanced Sequence-level Policy Optimization)**: Implements detached gamma weighting $\phi(w)$ per sequence, acting as a gradient-scaling coefficient [src/liger_kernel/chunked_loss/grpo_loss.py:27-51]().

**Sources:** [src/liger_kernel/chunked_loss/grpo_loss.py:111-122](), [src/liger_kernel/ops/grpo_loss.py:7-21]()

---

## Technical Architecture

The GRPO implementation bridges the gap between high-level policy definitions and low-level Triton kernels.

### Data Flow and Component Mapping

The following diagram illustrates how natural language loss concepts map to specific code entities and their data flow.

**Diagram: Loss Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PPO["PPO Clipping"]
        SAPO_Gate["Soft Sigmoid Gating"]
        VESPO_Gamma["Gamma Weighting"]
        IS_Level["Importance Sampling (Token/Seq)"]
    end

    subgraph "Code Entity Space (Python/Triton)"
        LigerGRPO["triton_grpo_loss"]
        GrpoLossFn["GrpoLossFunction (Autograd)"]
        FusedLogSoftmax["fused_selective_log_softmax"]
        GRPO_Kernel["_grpo_loss_fwd_kernel (Triton)"]
        GammaWeightFn["get_gamma_weights"]
    end

    PPO -->|loss_type='grpo'| GRPO_Kernel
    SAPO_Gate -->|loss_type='sapo'| GRPO_Kernel
    VESPO_Gamma -->|loss_type='vespo'| GammaWeightFn
    GammaWeightFn -->|phi_seq| GRPO_Kernel
    IS_Level -->|importance_sampling_level| LigerGRPO
    
    LigerGRPO --> GrpoLossFn
    GrpoLossFn --> FusedLogSoftmax
    GrpoLossFn --> GRPO_Kernel
```
**Sources:** [src/liger_kernel/transformers/grpo_loss.py:9-145](), [src/liger_kernel/ops/grpo_loss.py:89-116](), [src/liger_kernel/chunked_loss/grpo_loss.py:17-51]()

---

## Fused Selective Log-Softmax

A critical component of the GRPO pipeline is `fused_selective_log_softmax`. This function computes log-probabilities for specific target tokens without storing the full logit matrix.

*   **Memory Efficiency**: It uses dual chunking (sequence $\times$ vocab) to bound peak memory to `seq_chunk_size * vocab_chunk_size` [src/liger_kernel/chunked_loss/fused_linear_ppo.py:19-23]().
*   **Implementation**: The Triton kernel `_selective_log_softmax_kernel` iterates through vocab blocks to compute the Log-Sum-Exp (LSE) online, then extracts the log-probability for the `INPUT_IDS` [src/liger_kernel/ops/grpo_loss.py:25-64]().

**Sources:** [src/liger_kernel/ops/grpo_loss.py:68-80](), [src/liger_kernel/chunked_loss/fused_linear_ppo.py:16-68]()

---

## Group Relative Policy Optimization (GRPO)

The core logic resides in `LigerFusedLinearGRPOFunction`, which inherits from `LigerFusedLinearPPOBase` [src/liger_kernel/chunked_loss/grpo_loss.py:99]().

### Key Parameters
| Parameter | Description |
| :--- | :--- |
| `importance_sampling_level` | Can be `"token"` (standard) or `"sequence"` (GSPO) [src/liger_kernel/chunked_loss/grpo_loss.py:113](). |
| `beta` | KL divergence penalty coefficient [src/liger_kernel/chunked_loss/grpo_loss.py:110](). |
| `vllm_is_ratio` | Importance sampling ratio used to correct distribution mismatch when using vLLM for generation [src/liger_kernel/transformers/grpo_loss.py:55-57](). |
| `use_bias_correction_kl` | Multiplies KL by the importance ratio (DeepSeek-V3.2 optimization) [src/liger_kernel/transformers/grpo_loss.py:61-62](). |

### Kernel Logic Flow

The Triton forward kernel `_grpo_loss_fwd_kernel` performs the following steps:
1.  **Online LSE**: Computes the partition function across the vocabulary dimension [src/liger_kernel/ops/grpo_loss.py:135-142]().
2.  **Log-Prob Extraction**: Calculates `logp = x - lse` for the target token [src/liger_kernel/ops/grpo_loss.py:146]().
3.  **Policy Gradient**: Branches based on `LOSS_TYPE` (GRPO, CISPO, SAPO, or VESPO) to compute the per-token loss [src/liger_kernel/ops/grpo_loss.py:155-190]().
4.  **KL Penalty**: Computes $k_3$ estimate of KL divergence: $\exp(\text{log\_p} - \text{log\_q}) - (\text{log\_p} - \text{log\_q}) - 1.0$ [src/liger_kernel/chunked_loss/grpo_loss.py:10-13](), [src/liger_kernel/ops/grpo_loss.py:199-203]().

**Sources:** [src/liger_kernel/ops/grpo_loss.py:89-215](), [src/liger_kernel/chunked_loss/grpo_loss.py:126-200]()

---

## Integration with TRL

Liger Kernel provides `triton_grpo_loss` as a drop-in replacement for TRL's internal loss calculations.

**Diagram: TRL GRPOTrainer Integration**
```mermaid
sequenceDiagram
    participant Trainer as trl.GRPOTrainer
    participant Wrapper as liger_kernel.transformers.grpo_loss
    participant Kernel as Triton Kernel (_grpo_loss_fwd_kernel)

    Trainer->>Wrapper: triton_grpo_loss(logits, advantages, ...)
    Note over Wrapper: Handle VESPO gamma weights if needed
    Wrapper->>Kernel: GrpoLossFunction.apply(...)
    Kernel-->>Wrapper: (loss, metrics)
    Wrapper-->>Trainer: return reduced_loss, metrics
```

### Usage in GRPOTrainer
To integrate, the `compute_loss` method of the trainer is typically patched or replaced to call `triton_grpo_loss`. This allows for full-gradient training of the LM Head while significantly reducing the VRAM required for the large vocabulary space of modern LLMs.

**Sources:** [src/liger_kernel/transformers/grpo_loss.py:9-157](), [src/liger_kernel/chunked_loss/grpo_loss.py:31]()

---

# Page: Memory Optimization Techniques

# Memory Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liger_kernel/ops/cross_entropy.py](src/liger_kernel/ops/cross_entropy.py)
- [src/liger_kernel/ops/fused_linear_cross_entropy.py](src/liger_kernel/ops/fused_linear_cross_entropy.py)
- [src/liger_kernel/ops/geglu.py](src/liger_kernel/ops/geglu.py)
- [src/liger_kernel/ops/rms_norm.py](src/liger_kernel/ops/rms_norm.py)
- [src/liger_kernel/ops/swiglu.py](src/liger_kernel/ops/swiglu.py)
- [src/liger_kernel/ops/utils.py](src/liger_kernel/ops/utils.py)
- [src/liger_kernel/transformers/cross_entropy.py](src/liger_kernel/transformers/cross_entropy.py)
- [src/liger_kernel/transformers/fused_linear_cross_entropy.py](src/liger_kernel/transformers/fused_linear_cross_entropy.py)
- [src/liger_kernel/transformers/rms_norm.py](src/liger_kernel/transformers/rms_norm.py)
- [test/transformers/test_cross_entropy.py](test/transformers/test_cross_entropy.py)
- [test/transformers/test_fused_linear_cross_entropy.py](test/transformers/test_fused_linear_cross_entropy.py)
- [test/transformers/test_rms_norm.py](test/transformers/test_rms_norm.py)

</details>



This page provides a comprehensive guide to the memory optimization strategies employed throughout Liger-Kernel to enable efficient training of large language models. These techniques are fundamental to achieving the 60-80% memory savings advertised by the library.

**Scope**: This page covers low-level memory optimization patterns including chunking strategies, Triton kernel design, precision management, and in-place computation. For higher-level loss function implementations that use these techniques, see [Chunked Loss System (FlexChunkLoss)](#5) and [Cross Entropy and Fused Linear Cross Entropy](#4.1). For Triton kernel configuration details, see [Triton Kernel Design](#6.2).

---

## The Memory Problem in LLM Training

### Vocabulary Size Memory Explosion

The fundamental memory challenge in LLM training arises from the vocabulary projection layer, where hidden states (dimension `H`) are projected to vocabulary logits (dimension `V`):

```
Traditional Approach:
  Hidden States: (B×T, H)  →  Linear Layer  →  Logits: (B×T, V)  →  Loss Function
  
Memory Required: O(B×T×V)
```

For modern LLMs, vocabulary sizes (`V`) often range from 32K to 128K tokens, while hidden dimensions (`H`) typically range from 4K to 8K. This disparity creates a memory bottleneck: **V >> H**, causing memory usage to explode when materializing full logit tensors.

**Example**: For LLaMA-style models:
- Batch size × Sequence length (B×T): 4096 tokens
- Hidden dimension (H): 4096
- Vocabulary size (V): 32000

Memory for logits: 4096 × 32000 × 4 bytes (fp32) = **512 MB** per forward pass.

**Sources**: [src/liger_kernel/ops/fused_linear_cross_entropy.py:57-64]()

---

## Chunking Strategy

### Core Principle: Avoid Full Logit Materialization

The chunking strategy eliminates the need to materialize the full `(B×T, V)` logit tensor by processing inputs in smaller chunks. This is the primary memory optimization technique used across all fused linear losses.

```mermaid
graph TB
    subgraph "Traditional Approach"
        H1["Hidden States<br/>(BT × H)"]
        L1["Linear Layer<br/>W: (V × H)"]
        Logits1["Logits (BT × V)<br/>MEMORY BOTTLENECK"]
        Loss1["Loss Function"]
        H1 --> L1
        L1 --> Logits1
        Logits1 --> Loss1
    end
    
    subgraph "Liger Chunked Approach"
        H2["Hidden States<br/>(BT × H)"]
        Split["Split into chunks<br/>chunk_size × H"]
        Chunk1["Chunk 1"]
        Chunk2["Chunk 2"]
        ChunkN["Chunk N"]
        Process["Process Each Chunk:<br/>1. Compute logits (chunk_size × V)<br/>2. Compute loss<br/>3. Compute gradients<br/>4. Accumulate"]
        Accum["Gradient Accumulator"]
        
        H2 --> Split
        Split --> Chunk1
        Split --> Chunk2
        Split --> ChunkN
        Chunk1 --> Process
        Chunk2 --> Process
        ChunkN --> Process
        Process --> Accum
    end
    
    style Logits1 fill:#fff,stroke:#333,stroke-width:2px
    style Process fill:#fff,stroke:#333,stroke-width:2px
```

### Chunk Size Calculation

The chunk size is mathematically derived to ensure memory usage remains comparable to the hidden state size. For details, see [Chunking Strategy](#6.1).

[src/liger_kernel/ops/fused_linear_cross_entropy.py:60-70]()

```python
# Key calculation from fused_linear_cross_entropy.py:68-70
inc_factor = triton.cdiv(V, H)  # (V + H - 1) // H
chunk_size = triton.next_power_of_2(triton.cdiv(BT, inc_factor))
num_chunks = triton.cdiv(BT, chunk_size)
```

**Formula Derivation**:

1. **Memory target**: Keep chunk memory ≈ hidden state memory
   - Hidden state: `BT × H`
   - Chunk logits: `chunk_size × V`
   - Target: `chunk_size × V ≈ BT × H`

2. **Solving for chunk_size**:
   - `inc_factor = V / H` (increase factor from H to V)
   - `chunk_size = BT / inc_factor = (BT × H) / V`

3. **Rounding for efficiency**: Use power-of-2 sizes for Triton optimization.

**Sources**: [src/liger_kernel/ops/fused_linear_cross_entropy.py:60-70]()

---

## Triton Kernel Memory Optimizations

### Online Softmax Algorithm

The cross entropy kernel uses an online softmax algorithm to avoid storing intermediate exponentials, processing the vocabulary dimension in blocks. For details, see [Triton Kernel Design](#6.2).

[src/liger_kernel/ops/cross_entropy.py:135-144]()

```mermaid
graph LR
    subgraph "Traditional Softmax (3 passes)"
        T1["Pass 1: Find max"]
        T2["Pass 2: Compute exp, sum"]
        T3["Pass 3: Normalize"]
        T1 --> T2
        T2 --> T3
    end
    
    subgraph "Online Softmax (2 passes)"
        O1["Pass 1: Find max + sum<br/>m = max(x)<br/>d = sum(exp(x - m))"]
        O2["Pass 2: Compute gradients<br/>grad = exp(x - m) / d"]
        O1 --> O2
    end
    
    subgraph "Block Processing"
        B1["Block 0<br/>BLOCK_SIZE tokens"]
        B2["Block 1<br/>BLOCK_SIZE tokens"]
        BN["Block N<br/>BLOCK_SIZE tokens"]
        Update["Running max (m)<br/>Running sum (d)"]
        B1 --> Update
        B2 --> Update
        BN --> Update
    end
```

**Memory benefit**: No intermediate storage of `exp(logits)` required.

**Sources**: [src/liger_kernel/ops/cross_entropy.py:135-144]()

### In-Place Gradient Computation

A critical memory optimization is computing gradients directly into the logit tensor, eliminating the need for separate gradient storage. This is implemented in `liger_cross_entropy_kernel` [src/liger_kernel/ops/cross_entropy.py:31-60]().

[src/liger_kernel/ops/cross_entropy.py:218-232]()

```python
# From cross_entropy.py - gradients written in-place
# X_ptr initially contains logits, afterwards contains gradients
for i in range(0, n_cols, BLOCK_SIZE):
    X_block = tl.load(X_ptr + X_offsets, ...)  # Load logits
    # ... computation ...
    tl.store(X_ptr + X_offsets, X_block, ...)   # Store gradient
```

**Memory savings**: No separate `grad_logits` tensor required.

**Sources**: [src/liger_kernel/ops/cross_entropy.py:218-232]()

---

## Precision Management for Memory and Accuracy

### Multi-Precision Strategy

Liger-Kernel uses a multi-precision approach that balances memory efficiency with numerical accuracy. For details, see [Data Type Handling and Precision](#6.3).

```mermaid
graph TD
    subgraph "Forward Pass"
        Input["Input Tensor<br/>(bfloat16/float16)"]
        Matmul["Linear Layer<br/>(original dtype)"]
        Logits["Logits<br/>(original dtype)"]
        Cast1["Cast to float32"]
        Softmax["Softmax/Loss<br/>(float32)"]
        Loss["Loss Value<br/>(float32)"]
        
        Input --> Matmul
        Matmul --> Logits
        Logits --> Cast1
        Cast1 --> Softmax
        Softmax --> Loss
    end
    
    subgraph "Gradient Accumulation"
        GradInit["Initialize Accumulators"]
        CheckDtype{"accum_dtype<br/>specified?"}
        FP32Acc["grad_weight = zeros(V, H, float32)<br/>grad_bias = zeros(V, float32)"]
        OrigAcc["grad_weight = zeros(V, H, orig_dtype)<br/>grad_bias = zeros(V, orig_dtype)"]
        Accumulate["Accumulate across chunks<br/>(higher precision)"]
        CastBack["Cast back to original dtype"]
        
        GradInit --> CheckDtype
        CheckDtype -->|Yes| FP32Acc
        CheckDtype -->|No| OrigAcc
        FP32Acc --> Accumulate
        OrigAcc --> Accumulate
        Accumulate --> CastBack
    end
```

### Precision Configuration

[src/liger_kernel/ops/fused_linear_cross_entropy.py:75-84]()

```python
# Gradient accumulator dtype management
if input_requires_grad:
    if accum_dtype is None:
        grad_weight = torch.zeros_like(weight, device=device) if weight_needs_grad else None
        grad_bias = torch.zeros_like(bias, device=device) if bias is not None else None
    else:
        grad_weight = torch.zeros_like(weight, dtype=accum_dtype, device=device) if weight_needs_grad else None
        grad_bias = torch.zeros_like(bias, dtype=accum_dtype, device=device) if bias is not None else None
```

**Key insight**: Using `accum_dtype=torch.float32` prevents gradient drift across many accumulation steps.

**Sources**: [src/liger_kernel/ops/fused_linear_cross_entropy.py:75-84](), [src/liger_kernel/ops/cross_entropy.py:157-160]()

---

## Hardware-Specific Tiling

### Blackwell Column-Tiling

For wide rows on Blackwell (B200) architectures, Liger Kernel employs a 2D grid tiling strategy to maintain high SM occupancy and prevent register starvation.

[src/liger_kernel/ops/swiglu.py:10-24]()

```python
# Blackwell tiling parameters in swiglu.py
_SWIGLU_TILE = 1024
_SWIGLU_TILE_MIN_BLOCK = 16384

def _should_tile(n_cols):
    return infer_device_arch().startswith("blackwell") and triton.next_power_of_2(n_cols) >= _SWIGLU_TILE_MIN_BLOCK
```

**Sources**: [src/liger_kernel/ops/swiglu.py:10-24](), [src/liger_kernel/ops/swiglu.py:99-116]()

---

## Implementation Mapping

### Key Classes and Functions

```mermaid
graph TB
    subgraph "Natural Language Space"
        FLCE["Fused Linear Cross Entropy"]
        RMS["RMS Normalization"]
        SWI["SwiGLU Activation"]
    end

    subgraph "Code Entity Space"
        FLCE_Class["LigerFusedLinearCrossEntropyLoss<br/>(fused_linear_cross_entropy.py:9)"]
        FLCE_Func["LigerFusedLinearCrossEntropyFunction<br/>(fused_linear_cross_entropy.py:255)"]
        RMS_Class["LigerRMSNorm<br/>(rms_norm.py:7)"]
        SWI_Func["LigerGELUMulFunction<br/>(geglu.py:133)"]
        
        FLCE --- FLCE_Class
        FLCE --- FLCE_Func
        RMS --- RMS_Class
        SWI --- SWI_Func
    end
```

### Memory Optimization Locations

| Optimization | Primary Location | Key Lines |
|--------------|------------------|-----------|
| Chunk size calculation | `src/liger_kernel/ops/fused_linear_cross_entropy.py` | [68-70]() |
| Online softmax | `src/liger_kernel/ops/cross_entropy.py` | [135-144]() |
| In-place gradients | `src/liger_kernel/ops/cross_entropy.py` | [218-232]() |
| Precision management | `src/liger_kernel/ops/fused_linear_cross_entropy.py` | [75-84]() |
| Blackwell Tiling | `src/liger_kernel/ops/swiglu.py` | [158-173]() |
| GEMMA Casting | `src/liger_kernel/ops/rms_norm.py` | [100-105]() |

**Sources**: [src/liger_kernel/ops/fused_linear_cross_entropy.py:1-346](), [src/liger_kernel/ops/cross_entropy.py:1-464](), [src/liger_kernel/ops/rms_norm.py:57-141](), [src/liger_kernel/ops/swiglu.py:1-188]()

---

# Page: Chunking Strategy

# Chunking Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liger_kernel/chunked_loss/cpo_loss.py](src/liger_kernel/chunked_loss/cpo_loss.py)
- [src/liger_kernel/chunked_loss/dpo_loss.py](src/liger_kernel/chunked_loss/dpo_loss.py)
- [src/liger_kernel/chunked_loss/fused_linear_ppo.py](src/liger_kernel/chunked_loss/fused_linear_ppo.py)
- [src/liger_kernel/chunked_loss/fused_linear_preference.py](src/liger_kernel/chunked_loss/fused_linear_preference.py)
- [src/liger_kernel/chunked_loss/grpo_loss.py](src/liger_kernel/chunked_loss/grpo_loss.py)
- [src/liger_kernel/chunked_loss/orpo_loss.py](src/liger_kernel/chunked_loss/orpo_loss.py)
- [src/liger_kernel/chunked_loss/simpo_loss.py](src/liger_kernel/chunked_loss/simpo_loss.py)
- [src/liger_kernel/ops/cross_entropy.py](src/liger_kernel/ops/cross_entropy.py)
- [src/liger_kernel/ops/fused_linear_cross_entropy.py](src/liger_kernel/ops/fused_linear_cross_entropy.py)
- [src/liger_kernel/ops/grpo_loss.py](src/liger_kernel/ops/grpo_loss.py)
- [src/liger_kernel/transformers/cross_entropy.py](src/liger_kernel/transformers/cross_entropy.py)
- [src/liger_kernel/transformers/fused_linear_cross_entropy.py](src/liger_kernel/transformers/fused_linear_cross_entropy.py)
- [src/liger_kernel/transformers/grpo_loss.py](src/liger_kernel/transformers/grpo_loss.py)
- [test/chunked_loss/test_cpo_loss.py](test/chunked_loss/test_cpo_loss.py)
- [test/chunked_loss/test_dpo_loss.py](test/chunked_loss/test_dpo_loss.py)
- [test/chunked_loss/test_grpo_loss.py](test/chunked_loss/test_grpo_loss.py)
- [test/chunked_loss/test_orpo_loss.py](test/chunked_loss/test_orpo_loss.py)
- [test/chunked_loss/test_simpo_loss.py](test/chunked_loss/test_simpo_loss.py)
- [test/transformers/test_cross_entropy.py](test/transformers/test_cross_entropy.py)
- [test/transformers/test_fused_linear_cross_entropy.py](test/transformers/test_fused_linear_cross_entropy.py)
- [test/transformers/test_grpo_loss.py](test/transformers/test_grpo_loss.py)

</details>



## Purpose and Scope

This document explains the chunking strategy employed in Liger-Kernel to achieve significant memory reductions during training. Chunking is a memory optimization technique that processes input data in smaller segments (chunks) rather than materializing large intermediate tensors all at once. This strategy is critical for three main use cases:

1.  **Fused Linear Cross-Entropy**: Avoiding materialization of the full logits tensor ($BT \times V$) during language modeling [src/liger_kernel/ops/fused_linear_cross_entropy.py:57-60]().
2.  **Preference Losses**: Processing chosen/rejected pairs for alignment methods like DPO, CPO, ORPO, SimPO, and KTO [src/liger_kernel/chunked_loss/fused_linear_preference.py:41-49]().
3.  **Distillation and PPO/GRPO**: Processing sequence and vocabulary chunks to compute log-probabilities efficiently for reinforcement learning and distillation [src/liger_kernel/chunked_loss/fused_linear_ppo.py:19-23]().

## Memory Problem in Large Vocabulary Models

In standard language model training, computing cross-entropy loss requires steps that create memory bottlenecks by materializing the massive logits tensor.

```mermaid
graph TB
    subgraph "Standard Approach: Memory Intensive"
        INPUT1["hidden_states<br/>(B×T×H)"]
        LINEAR1["Linear Projection<br/>lm_head @ hidden_states"]
        LOGITS1["logits (B×T×V)<br/>⚠️ HUGE: 4×B×T×V bytes"]
        CE1["CrossEntropyLoss"]
        LOSS1["loss (scalar)"]
        BACKWARD1["Backward Pass<br/>Stores gradients for logits"]
        
        INPUT1 --> LINEAR1
        LINEAR1 --> LOGITS1
        LOGITS1 --> CE1
        CE1 --> LOSS1
        LOSS1 --> BACKWARD1
    end
    
    subgraph "Memory Calculation Example"
        EX["B=8, T=2048, V=32000, H=4096<br/>logits size = 8×2048×32000×4 bytes<br/>= 2,097,152,000 bytes ≈ 2 GB<br/>+ gradients ≈ 4 GB total"]
    end
    
    LOGITS1 -.contributes to.-> EX
```

**Sources:** [src/liger_kernel/ops/fused_linear_cross_entropy.py:57-63]()

The problem is that for typical large language models, the vocabulary size ($V$) is much larger than the hidden size ($H$). The logits tensor ($BT \times V$) is significantly larger than the input hidden states ($BT \times H$).

## Fused Linear Cross-Entropy Chunking

### Chunk Size Calculation

The fused linear cross-entropy implementation automatically calculates the optimal chunk size based on the increase factor between vocabulary and hidden dimensions to keep memory consumption roughly equal to the input hidden states [src/liger_kernel/ops/fused_linear_cross_entropy.py:61-63]().

```mermaid
graph LR
    subgraph "Chunk Size Formula [src/liger_kernel/ops/fused_linear_cross_entropy.py:68-70]"
        BT["BT<br/>(batch × seq_len)"]
        V["V<br/>(vocab_size)"]
        H["H<br/>(hidden_size)"]
        
        INC["inc_factor =<br/>⌈V / H⌉"]
        CHUNK_RAW["chunk_size_raw =<br/>⌈BT / inc_factor⌉"]
        CHUNK["chunk_size =<br/>next_power_of_2(chunk_size_raw)"]
        
        V --> INC
        H --> INC
        BT --> CHUNK_RAW
        INC --> CHUNK_RAW
        CHUNK_RAW --> CHUNK
    end
    
    subgraph "Example Calculation"
        EX_IN["BT=16384, V=32000, H=4096"]
        EX_INC["inc_factor = ⌈32000/4096⌉ = 8"]
        EX_RAW["chunk_size_raw = ⌈16384/8⌉ = 2048"]
        EX_OUT["chunk_size = 2048"]
        
        EX_IN --> EX_INC
        EX_INC --> EX_RAW
        EX_RAW --> EX_OUT
    end
```

**Sources:** [src/liger_kernel/ops/fused_linear_cross_entropy.py:61-70]()

### Implementation Details

| Component | Location | Description |
| :--- | :--- | :--- |
| `MAX_FUSED_SIZE` | [src/liger_kernel/ops/fused_linear_cross_entropy.py:16]() | Max block size (32768 for CUDA, 2048 for NPU) |
| `inc_factor` | [src/liger_kernel/ops/fused_linear_cross_entropy.py:68]() | `triton.cdiv(V, H)` - increase factor |
| `chunk_size` | [src/liger_kernel/ops/fused_linear_cross_entropy.py:69]() | Power-of-2 sized chunk to bound memory |
| `num_chunks` | [src/liger_kernel/ops/fused_linear_cross_entropy.py:70]() | Total segments to process |
| `liger_cross_entropy_kernel` | [src/liger_kernel/ops/cross_entropy.py:31]() | Triton kernel for chunk-wise CE loss and gradient |

**Sources:** [src/liger_kernel/ops/fused_linear_cross_entropy.py:61-70](), [src/liger_kernel/ops/cross_entropy.py:31-60]()

## Preference and PPO/GRPO Loss Chunking

### FlexChunkLoss Architecture

For alignment losses, Liger uses a "Dual-Chunking" strategy or a base class approach to manage memory.

#### 1. Fused Linear Preference Base
Classes like `LigerFusedLinearPreferenceBase` use `torch.func.grad_and_value` to compute gradients and loss values in a single fused operation per chunk, avoiding the storage of massive intermediate logits [src/liger_kernel/chunked_loss/fused_linear_preference.py:106-126]().

```mermaid
graph TB
    subgraph "Preference Loss Chunking [src/liger_kernel/chunked_loss/fused_linear_preference.py]"
        INPUT["_input (2×B×T×H)"]
        LOOP{"For each chunk"}
        F_BWD["fused_fwd_bwd<br/>(grad_and_value)"]
        COMP_L["_compute_loss"]
        CHUNK_F["chunk_forward<br/>(Matmul + LogProb)"]
        PREF_L["preference_loss_fn<br/>(DPO/CPO/etc)"]
        
        INPUT --> LOOP
        LOOP --> F_BWD
        F_BWD --> COMP_L
        COMP_L --> CHUNK_F
        CHUNK_F --> PREF_L
        PREF_L --> LOOP
    end
```

**Sources:** [src/liger_kernel/chunked_loss/fused_linear_preference.py:41-50](), [src/liger_kernel/chunked_loss/fused_linear_preference.py:106-126]()

#### 2. Dual-Chunking for PPO/GRPO
The `_selective_logprob_forward` implementation introduces **Dual-Chunking** (Sequence $\times$ Vocab). This bounds peak temporary memory to `seq_chunk_size × vocab_chunk_size` regardless of total sequence length $N$ or vocabulary size $V$ [src/liger_kernel/chunked_loss/fused_linear_ppo.py:19-23]().

| Variable | Value | Source |
| :--- | :--- | :--- |
| `_SELECTIVE_LOGPROB_VOCAB_CHUNK_SIZE` | 4096 | [src/liger_kernel/chunked_loss/fused_linear_ppo.py:7]() |
| `_SELECTIVE_LOGPROB_SEQ_CHUNK_SIZE` | 2048 | [src/liger_kernel/chunked_loss/fused_linear_ppo.py:8]() |

**Sources:** [src/liger_kernel/chunked_loss/fused_linear_ppo.py:7-23]()

## Memory vs. Computation Tradeoff

### Memory Reduction Analysis

The chunked approach reduces peak memory from $O(BT \times V)$ to $O(\text{chunk\_size} \times V)$.

```mermaid
graph LR
    subgraph "Standard Memory"
        STD_TOTAL["Peak:<br/>~4×BT×V bytes"]
    end
    
    subgraph "Liger Chunked Memory"
        CH_TOTAL["Peak:<br/>~4×chunk_size×V bytes"]
    end
    
    subgraph "Example: BT=16384, V=32000, chunk_size=2048"
        EX_STD["Standard: ≈ 2 GB"]
        EX_CHUNK["Chunked: ≈ 0.25 GB"]
        EX_REDUCTION["Reduction: 8×"]
        
        EX_STD --> EX_REDUCTION
        EX_CHUNK --> EX_REDUCTION
    end
```

**Sources:** [src/liger_kernel/ops/fused_linear_cross_entropy.py:57-63]()

### Tuning Considerations

*   **Fused Linear Cross-Entropy**: Chunking is automatic. The implementation uses original precision for matmul but accumulates loss and gradients in FP32 for stability [src/liger_kernel/ops/fused_linear_cross_entropy.py:74-81]().
*   **Preference Losses**: Users can configure `chunk_size` (default is 1). Increasing this can improve GPU utilization at the cost of memory [src/liger_kernel/chunked_loss/fused_linear_preference.py:70-71]().
*   **GRPO/PPO**: Uses fixed sequence (2048) and vocab (4096) chunks to ensure stability across diverse hardware [src/liger_kernel/chunked_loss/fused_linear_ppo.py:7-8]().

**Sources:** [src/liger_kernel/ops/fused_linear_cross_entropy.py:74-81](), [src/liger_kernel/chunked_loss/fused_linear_preference.py:70-71](), [src/liger_kernel/chunked_loss/fused_linear_ppo.py:7-8]()

---

# Page: Triton Kernel Design

# Triton Kernel Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/data/all_benchmark_data.csv](benchmark/data/all_benchmark_data.csv)
- [src/liger_kernel/ops/__init__.py](src/liger_kernel/ops/__init__.py)
- [src/liger_kernel/ops/backends/README.md](src/liger_kernel/ops/backends/README.md)
- [src/liger_kernel/ops/backends/__init__.py](src/liger_kernel/ops/backends/__init__.py)
- [src/liger_kernel/ops/backends/_ascend/__init__.py](src/liger_kernel/ops/backends/_ascend/__init__.py)
- [src/liger_kernel/ops/backends/registry.py](src/liger_kernel/ops/backends/registry.py)
- [src/liger_kernel/ops/cutile/__init__.py](src/liger_kernel/ops/cutile/__init__.py)
- [src/liger_kernel/ops/geglu.py](src/liger_kernel/ops/geglu.py)
- [src/liger_kernel/ops/rms_norm.py](src/liger_kernel/ops/rms_norm.py)
- [src/liger_kernel/ops/swiglu.py](src/liger_kernel/ops/swiglu.py)
- [src/liger_kernel/ops/utils.py](src/liger_kernel/ops/utils.py)
- [src/liger_kernel/transformers/functional.py](src/liger_kernel/transformers/functional.py)
- [src/liger_kernel/transformers/rms_norm.py](src/liger_kernel/transformers/rms_norm.py)
- [test/transformers/test_rms_norm.py](test/transformers/test_rms_norm.py)

</details>



This page details the Triton kernel architecture used throughout Liger-Kernel, including `BLOCK_SIZE` selection, `num_warps` configuration, and hardware-specific optimizations for NVIDIA Blackwell and Ascend NPU devices. Triton kernels form the computational core of Liger-Kernel, providing GPU-accelerated implementations of normalization layers, positional encodings, activation functions, and loss computations.

For memory optimization strategies that complement kernel design, see [Chunking Strategy](6.1) and [Data Type Handling and Precision](6.3).

## Triton Kernel Architecture Overview

Liger-Kernel implements GPU kernels using Triton, a domain-specific language for writing highly efficient custom operations. Triton kernels are marked with the `@triton.jit` decorator and operate on blocks of data in parallel, with configuration parameters that control parallelism and memory access patterns.

**Typical Triton Kernel Structure**

```mermaid
graph TD
    KernelDef["@triton.jit<br/>def kernel_name(...)"] --> Params["Kernel Parameters"]
    Params --> DataPtrs["Data Pointers<br/>Y_ptr, X_ptr, W_ptr"]
    Params --> Strides["Stride Information<br/>Y_row_stride, X_row_stride"]
    Params --> Dims["Dimension Info<br/>n_rows, n_cols"]
    Params --> Constexpr["tl.constexpr Parameters<br/>BLOCK_SIZE, casting_mode"]
    
    KernelDef --> Compute["Computation Logic"]
    Compute --> PID["tl.program_id(0)<br/>Get program instance"]
    Compute --> Offsets["Calculate offsets<br/>tl.arange(0, BLOCK_SIZE)"]
    Compute --> Load["tl.load()<br/>Load data with masking"]
    Compute --> Process["Process data<br/>Normalization, RoPE, etc"]
    Compute --> Store["tl.store()<br/>Store results with masking"]
    
    KernelDef --> Launch["Kernel Launch"]
    Launch --> Grid["grid = (n_programs,)"]
    Launch --> KernelArgs["BLOCK_SIZE=...<br/>num_warps=..."]
    Launch --> DeviceArgs["Device-specific args<br/>grf_mode='large' for XPU"]
```

Sources: [src/liger_kernel/ops/rms_norm.py:57-141](), [src/liger_kernel/ops/geglu.py:24-47](), [src/liger_kernel/ops/utils.py:108-142]()

## BLOCK_SIZE and Warp Selection

The `BLOCK_SIZE` parameter determines how many elements are processed per thread block and is critical for performance. Liger-Kernel uses the `calculate_settings` function to determine optimal `BLOCK_SIZE` and `num_warps` based on the input dimension `n`.

**BLOCK_SIZE Calculation Strategy**

```mermaid
graph TD
    Input["Input dimension n"] --> NextPow2["BLOCK_SIZE =<br/>triton.next_power_of_2(n)"]
    NextPow2 --> Check["BLOCK_SIZE > 65536?"]
    Check -->|"Yes"| Error["RuntimeError:<br/>Exceeds MAX_FUSED_SIZE"]
    Check -->|"No"| Valid["Valid BLOCK_SIZE"]
    
    Valid --> Warp32K["BLOCK_SIZE >= 32768<br/>num_warps = 32 (non-HIP)<br/>num_warps = 16 (HIP/ROCm)"]
    Valid --> Warp8K["BLOCK_SIZE >= 8192<br/>num_warps = 16"]
    Valid --> Warp2K["BLOCK_SIZE >= 2048<br/>num_warps = 8"]
    Valid --> Warp256["BLOCK_SIZE < 2048<br/>num_warps = 4"]
```

The `calculate_settings` function ensures `BLOCK_SIZE` is a power of 2 for efficient GPU memory coalescing and occupancy:

| Input Dimension Range | BLOCK_SIZE | num_warps (CUDA/XPU) | num_warps (ROCm/HIP) |
|----------------------|------------|----------------------|----------------------|
| n < 2048 | next_power_of_2(n) | 4 | 4 |
| 2048 ≤ n < 8192 | next_power_of_2(n) | 8 | 8 |
| 8192 ≤ n < 32768 | next_power_of_2(n) | 16 | 16 |
| 32768 ≤ n < 65536 | next_power_of_2(n) | 32 | 16 |
| n ≥ 65536 | RuntimeError | - | - |

Sources: [src/liger_kernel/ops/utils.py:57-74]()

## Hardware-Specific Optimizations

### NVIDIA Blackwell (B200) Column-Tiling
For wide rows (e.g., in SwiGLU), the standard one-row-per-program layout can leave the GPU occupancy-starved on Blackwell architectures. Liger-Kernel introduces a 2D grid path that tiles columns.

- **Tile Size**: Fixed at 1024 elements [src/liger_kernel/ops/swiglu.py:15]().
- **Activation Threshold**: Only applies when `next_power_of_2(n_cols)` >= 16384 [src/liger_kernel/ops/swiglu.py:19-24]().
- **Mechanism**: The grid is defined as `(n_rows, triton.cdiv(n_cols, BLOCK_SIZE))` [src/liger_kernel/ops/swiglu.py:161]().

Sources: [src/liger_kernel/ops/swiglu.py:10-31](), [src/liger_kernel/ops/swiglu.py:99-147]()

### Ascend NPU (昇腾) Support
Liger-Kernel supports Huawei Ascend NPUs via a dedicated backend dispatch system. The NPU kernels manage Unified Buffer (UB) tiling and core counts.

- **Core Discovery**: `get_npu_core_count()` queries the Triton runtime driver for `num_vectorcore` [src/liger_kernel/ops/utils.py:144-153]().
- **Backend Registration**: The NPU backend registers itself as the default for `"npu"` devices [src/liger_kernel/ops/backends/_ascend/__init__.py:7-14]().

Sources: [src/liger_kernel/ops/utils.py:144-153](), [src/liger_kernel/ops/backends/_ascend/__init__.py:1-14]()

### Intel XPU Optimization
For Intel XPU devices, Liger-Kernel can trigger a "large GRF" (General Register File) mode to improve performance for register-heavy kernels.
- **Implementation**: `set_large_grf_mode` sets `grf_mode` to `"256"` or `"large"` depending on the Triton version [src/liger_kernel/ops/utils.py:156-164]().

Sources: [src/liger_kernel/ops/utils.py:156-164]()

## Backend Dispatch System

Liger-Kernel uses a modular dispatch system to select implementation variants (e.g., `cutile` vs standard Triton) based on hardware or environment variables.

### Dispatch Logic
1. **Discovery**: `_discover_impls()` scans `backends/` and top-level DSL folders like `cutile/` [src/liger_kernel/ops/__init__.py:112-120]().
2. **Selection**: `select_impl()` reads the `LIGER_KERNEL_IMPL` environment variable or auto-detects the device [src/liger_kernel/ops/backends/registry.py]().
3. **Replacement**: Symbols in `liger_kernel.ops` are dynamically replaced by the selected backend's versions [src/liger_kernel/ops/__init__.py:22-26]().

```mermaid
graph TD
    subgraph "Dispatch Logic"
        A["import liger_kernel.ops"] --> B["_discover_impls()"]
        B --> C["infer_device()"]
        C --> D["Read LIGER_KERNEL_IMPL"]
        D --> E["select_impl()"]
        E --> F["Replace ops in __init__.py"]
    end

    subgraph "Registry Entities"
        G["ImplInfo"]
        H["IMPL_REGISTRY"]
        I["register_impl()"]
    end

    E -- "Uses" --> H
    I -- "Populates" --> H
```

Sources: [src/liger_kernel/ops/__init__.py:1-27](), [src/liger_kernel/ops/backends/README.md:43-57](), [src/liger_kernel/ops/backends/registry.py]()

## Normalization Layer Design (RMSNorm)

The `_rms_norm_forward_kernel` demonstrates Liger's approach to handling model-specific variations (Llama vs Gemma) within a single Triton kernel using `tl.constexpr` for zero-overhead branching.

| Casting Mode | Implementation Details |
| :--- | :--- |
| `_CASTING_MODE_LLAMA` | `rstd` computed in FP32; weights applied in original dtype [src/liger_kernel/ops/rms_norm.py:97-98, 129-130](). |
| `_CASTING_MODE_GEMMA` | Everything computed in FP32; result cast back at the end [src/liger_kernel/ops/rms_norm.py:101-105, 137-138](). |
| `_CASTING_MODE_NONE` | No casting; params cast to input dtype [src/liger_kernel/ops/rms_norm.py:106-108](). |

Sources: [src/liger_kernel/ops/rms_norm.py:52-141](), [src/liger_kernel/transformers/rms_norm.py:7-46]()

## Functional API Mapping

Liger-Kernel provides a functional interface that bridges PyTorch Autograd and the underlying Triton kernels.

```mermaid
classDiagram
    class liger_cross_entropy {
        +input
        +target
        +softcap
    }
    class LigerCrossEntropyFunction {
        +forward(ctx, ...)
        +backward(ctx, ...)
    }
    class cross_entropy_forward {
        +triton_kernel
    }

    liger_cross_entropy --> LigerCrossEntropyFunction : calls .apply()
    LigerCrossEntropyFunction --> cross_entropy_forward : calls
```

Sources: [src/liger_kernel/transformers/functional.py:44-78](), [src/liger_kernel/ops/cross_entropy.py:38-40](), [src/liger_kernel/ops/__init__.py:38-40]()

---

# Page: Data Type Handling and Precision

# Data Type Handling and Precision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/liger_kernel/ops/cross_entropy.py](src/liger_kernel/ops/cross_entropy.py)
- [src/liger_kernel/ops/fused_add_rms_norm.py](src/liger_kernel/ops/fused_add_rms_norm.py)
- [src/liger_kernel/ops/fused_linear_cross_entropy.py](src/liger_kernel/ops/fused_linear_cross_entropy.py)
- [src/liger_kernel/ops/geglu.py](src/liger_kernel/ops/geglu.py)
- [src/liger_kernel/ops/group_norm.py](src/liger_kernel/ops/group_norm.py)
- [src/liger_kernel/ops/layer_norm.py](src/liger_kernel/ops/layer_norm.py)
- [src/liger_kernel/ops/poly_norm.py](src/liger_kernel/ops/poly_norm.py)
- [src/liger_kernel/ops/rms_norm.py](src/liger_kernel/ops/rms_norm.py)
- [src/liger_kernel/ops/swiglu.py](src/liger_kernel/ops/swiglu.py)
- [src/liger_kernel/ops/utils.py](src/liger_kernel/ops/utils.py)
- [src/liger_kernel/transformers/cross_entropy.py](src/liger_kernel/transformers/cross_entropy.py)
- [src/liger_kernel/transformers/fused_linear_cross_entropy.py](src/liger_kernel/transformers/fused_linear_cross_entropy.py)
- [src/liger_kernel/transformers/rms_norm.py](src/liger_kernel/transformers/rms_norm.py)
- [src/liger_kernel/utils.py](src/liger_kernel/utils.py)
- [test/transformers/test_cross_entropy.py](test/transformers/test_cross_entropy.py)
- [test/transformers/test_fused_linear_cross_entropy.py](test/transformers/test_fused_linear_cross_entropy.py)
- [test/transformers/test_rms_norm.py](test/transformers/test_rms_norm.py)
- [test/transformers/test_utils.py](test/transformers/test_utils.py)

</details>



## Purpose and Scope

This document describes how Liger Kernel manages data types and numerical precision across its optimized Triton kernels. It covers the casting modes used in normalization layers, FP32 accumulation strategies for numerical stability, mixed-precision training support, and the specific precision handling in cross-entropy kernels (including true-class correction and Z-loss).

For information about memory optimization strategies that complement precision handling, see [6.1 Chunking Strategy](). For details on how these kernels integrate with models, see [3. Core Architecture]().

## Precision Strategy Overview

Liger Kernel employs a two-tier precision strategy: operations are performed at the precision necessary for numerical stability while minimizing memory overhead. The codebase distinguishes between:

1.  **Computation precision**: Operations like statistics calculation, softmax online accumulation, and gradient accumulation that require FP32 for accuracy.
2.  **Storage precision**: Input/output tensors that remain in their original dtype (FP16, BF16, FP32) to minimize memory usage and HBM bandwidth.

**Key Principles:**

| Principle | Implementation | Benefit |
| :--- | :--- | :--- |
| **Selective upcasting** | Convert only sensitive operations to FP32 within Triton kernels | Minimizes register pressure and memory overhead |
| **FP32 accumulation** | Gradients and loss components accumulated in FP32 | Prevents gradient underflow and loss divergence |
| **Configurable casting** | Multiple casting modes (Llama, Gemma, None) for normalization | Matches HuggingFace reference implementations exactly |
| **True-class correction** | Precise handling of target class logits in Cross Entropy | Improves numerical stability of the log-sum-exp term |

Sources: [src/liger_kernel/ops/rms_norm.py:96-140](), [src/liger_kernel/ops/cross_entropy.py:138-180](), [src/liger_kernel/ops/fused_linear_cross_entropy.py:74-89]()

## Cross-Entropy Precision Handling

The Cross Entropy and Fused Linear Cross Entropy kernels implement several precision-critical features to ensure stable LLM training.

### Online Softmax and Accumulation
The `liger_cross_entropy_kernel` uses an online softmax approach (Algorithm 3 from the FlashAttention paper) to compute the log-sum-exp (LSE) term in a single pass while maintaining FP32 precision for the running max and sum.

```mermaid
graph TD
    subgraph "liger_cross_entropy_kernel Precision Flow"
        IN["Load X_ptr (original dtype)"]
        CAST["Cast to tl.float32"]
        SOFTCAP{"HAS_SOFTCAPPING?"}
        TANH["softcap * tanh(X/softcap)"]
        ONLINE["Online Softmax (FP32)<br/>Update m (max) and d (sum)"]
        LSE["Compute LSE = m + log(d)"]
        LOSS["Compute Loss (FP32)"]
        ZLOSS["Compute Z-Loss: lse_square_scale * LSE^2"]
    end

    IN --> CAST --> SOFTCAP
    SOFTCAP -->|Yes| TANH --> ONLINE
    SOFTCAP -->|No| ONLINE
    ONLINE --> LSE --> LOSS
    LSE --> ZLOSS
```

### True-Class Correction
To avoid numerical instability when the target class logit is very small, the kernel performs a "true-class correction". It explicitly loads the target logit `ori_X_y` in FP32 at the start and uses it for the final loss calculation `loss = lse - ori_X_y`.

### Mixed-Precision Support in Fused Linear CE
In `fused_linear_cross_entropy_forward`, the matmul `_input_chunk @ weight.t()` is performed in the original input precision (e.g., BF16) to leverage hardware accelerators (Tensor Cores), while the subsequent loss and gradient accumulation are handled in FP32 or a user-specified `accum_dtype`.

Sources: [src/liger_kernel/ops/cross_entropy.py:138-160](), [src/liger_kernel/ops/cross_entropy.py:255-265](), [src/liger_kernel/ops/fused_linear_cross_entropy.py:74-81](), [src/liger_kernel/ops/fused_linear_cross_entropy.py:114-116]()

## Casting Modes in Normalization Layers

RMSNorm and LayerNorm implement distinct casting modes to match different model architectures' reference implementations.

### Casting Mode Constants
- `_CASTING_MODE_NONE` (-1): No automatic upcasting.
- `_CASTING_MODE_LLAMA` (0): Upcasts statistics (mean/variance) to FP32, but performs weight multiplication in the original dtype.
- `_CASTING_MODE_GEMMA` (1): Upcasts everything to FP32, including weights and final addition, then casts the result back to the original dtype.

```mermaid
graph TB
    subgraph "RMSNorm Forward Dispatch"
        MODE_SELECT{casting_mode}
        
        subgraph "LLAMA Mode (0)"
            L_UP["X_row to FP32"]
            L_STAT["Compute RSTD (FP32)"]
            L_NORM["Normalize (FP32)"]
            L_DOWN["Cast to Original Dtype"]
            L_AFFINE["Multiply by W (Original Dtype)"]
        end
        
        subgraph "GEMMA Mode (1)"
            G_UP["X_row & W to FP32"]
            G_STAT["Compute RSTD (FP32)"]
            G_NORM["Normalize (FP32)"]
            G_AFFINE["Affine: (1 + W) * X (FP32)"]
            G_DOWN["Cast to Original Dtype"]
        end
    end

    MODE_SELECT -->|0| L_UP
    MODE_SELECT -->|1| G_UP
```

Sources: [src/liger_kernel/ops/rms_norm.py:52-55](), [src/liger_kernel/ops/rms_norm.py:97-117](), [src/liger_kernel/ops/rms_norm.py:128-140]()

## FP32 Accumulation Patterns

All Liger kernels follow a consistent pattern for gradient accumulation to prevent numerical underflow.

### Weight Gradient Accumulation
In kernels like `_rms_norm_backward_kernel` and `_layer_norm_backward_kernel`, the gradients for weights (`dW`) and biases (`dB`) are accumulated in FP32 across all rows assigned to a Triton program.

1.  **Local Accumulation**: Within the kernel loop, `dW_row` is maintained as a `tl.float32` register.
2.  **Global Buffer**: Results are stored in a global FP32 buffer.
3.  **Final Reduction**: The PyTorch wrapper reduces the global buffer and casts the result to the parameter's native dtype.

### Dataclass for Precision
For kernels returning multiple components (like Cross Entropy with Z-Loss), the `CrossEntropyOutput` dataclass ensures that the individual loss components maintain their computed precision until the final reduction.

Sources: [src/liger_kernel/ops/rms_norm.py:177-183](), [src/liger_kernel/ops/layer_norm.py:159-166](), [src/liger_kernel/transformers/functional.py:11-16]()

## Activation Function Precision

Activation functions like SwiGLU and GeGLU use FP32 for transcendental operations while keeping linear operations in the original dtype where possible.

### SwiGLU Precision Flow
In `_swiglu_forward_kernel`, the gating logit `a_row` is upcast to `tl.float32` specifically for the `tl.sigmoid` operation. The result of the SiLU activation is then cast back to the dtype of `b_row` for the element-wise multiplication.

### GeGLU Precision Flow
Similarly, `_geglu_tanh_forward_kernel` upcasts to FP32 for the `tanh` approximation of GELU: `0.5 * a * (1 + tanh(sqrt(2/pi) * (a + 0.044715 * a^3)))`.

Sources: [src/liger_kernel/ops/swiglu.py:61-64](), [src/liger_kernel/ops/geglu.py:35-46]()

## Data Type Mapping and Utilities

Liger Kernel provides utilities to bridge PyTorch dtypes to Triton dtypes and ensure numerical stability during kernel launches.

### torch_to_triton_dtype
A mapping dictionary in `src/liger_kernel/ops/utils.py` converts PyTorch types (`float32`, `float16`, `bfloat16`) to their corresponding Triton language types (`tl.float32`, etc.).

### amp_custom_fwd / amp_custom_bwd
These decorators are used in `LigerFusedLinearCrossEntropyFunction` and other autograd functions to ensure that kernels are executed with the correct Automatic Mixed Precision (AMP) settings, preventing unexpected downcasting of FP32 inputs.

Sources: [src/liger_kernel/ops/utils.py:101-105](), [src/liger_kernel/ops/utils.py:86-98](), [src/liger_kernel/ops/fused_linear_cross_entropy.py:7-8]()

## Testing for Precision Correctness

Precision is validated using `assert_verbose_allclose` in the test suite, comparing Triton kernels against high-precision Torch reference implementations.

| Test Case | Reference Dtype | Target Dtype | Tolerance (atol/rtol) |
| :--- | :--- | :--- | :--- |
| `test_fused_linear_cross_entropy` | FP32 | BF16 | 5e-3 / 5e-2 |
| `test_rms_norm` (Llama) | FP32 | BF16 | 2e-1 / 2e-2 |
| `test_rms_norm` (Llama) | FP32 | FP32 | 1e-4 / 1e-6 |

Sources: [test/transformers/test_fused_linear_cross_entropy.py:116-123](), [test/transformers/test_rms_norm.py:112-122](), [test/utils.py:9-25]()

---

# Page: Hardware Backends

# Hardware Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/data/all_benchmark_data.csv](benchmark/data/all_benchmark_data.csv)
- [src/liger_kernel/ops/__init__.py](src/liger_kernel/ops/__init__.py)
- [src/liger_kernel/ops/backends/README.md](src/liger_kernel/ops/backends/README.md)
- [src/liger_kernel/ops/backends/__init__.py](src/liger_kernel/ops/backends/__init__.py)
- [src/liger_kernel/ops/backends/_ascend/__init__.py](src/liger_kernel/ops/backends/_ascend/__init__.py)
- [src/liger_kernel/ops/backends/registry.py](src/liger_kernel/ops/backends/registry.py)
- [src/liger_kernel/ops/cutile/__init__.py](src/liger_kernel/ops/cutile/__init__.py)
- [src/liger_kernel/transformers/functional.py](src/liger_kernel/transformers/functional.py)

</details>



Liger Kernel provides a multi-hardware support architecture that allows optimized kernels to run across different accelerators, including NVIDIA GPUs (CUDA), Ascend NPUs, and future platforms like ROCm and XPU. This is achieved through a modular backend dispatch system that separates the high-level operator logic from hardware-specific implementations.

## Backend Dispatch System

The core of Liger Kernel's multi-hardware support is the implementation registry and dispatch mechanism. This system allows the library to automatically select the most appropriate kernel implementation based on the detected hardware or user preference.

### Core Components

*   **`ImplInfo`**: A dataclass that stores metadata about a specific implementation, including its name, supported devices, and the module path for its operators [src/liger_kernel/ops/backends/registry.py:31-51]().
*   **`register_impl`**: A function used by backends to register themselves during module initialization [src/liger_kernel/ops/backends/registry.py:69-71]().
*   **`select_impl`**: The logic that determines which implementation to use. It first checks for an explicit override via the `LIGER_KERNEL_IMPL` environment variable, then falls back to auto-detection based on `default_devices` [src/liger_kernel/ops/backends/registry.py:74-108]().

### Dispatch Flow

The following diagram illustrates how the system bridges the "Natural Language Space" (user intent/hardware state) to the "Code Entity Space" (specific kernel modules).

**Backend Selection Logic**
```mermaid
graph TD
    A["Import liger_kernel.ops"] --> B["_discover_impls()"]
    B --> C["pkgutil.iter_modules(backends/)"]
    C --> D["register_impl(ImplInfo)"]
    D --> E["_replace_with_impl_ops()"]
    E --> F["infer_device()"]
    F --> G{"LIGER_KERNEL_IMPL set?"}
    G -- "Yes" --> H["select_impl(explicit=env)"]
    G -- "No" --> I["select_impl(default_devices)"]
    H --> J["Import module_path"]
    I --> J
    J --> K["Replace symbols in liger_kernel.ops"]
```
**Sources:** [src/liger_kernel/ops/__init__.py:108-120](), [src/liger_kernel/ops/backends/README.md:43-57](), [src/liger_kernel/ops/backends/registry.py:74-108]()

## Hardware Implementations

Liger Kernel supports two flavors of implementations: **Auto-applied** (hardware-specific defaults) and **Opt-in** (alternative DSLs for existing hardware) [src/liger_kernel/ops/backends/README.md:16-20]().

### Ascend NPU Backend
The Ascend backend is automatically applied when an NPU device is detected [src/liger_kernel/ops/backends/_ascend/__init__.py:7-14](). It includes specialized memory management for the Unified Buffer (UB) and custom tiling strategies to handle NPU-specific grid limits.

For details, see [Ascend NPU Backend](#7.1).

### NVIDIA CUDA Backends
While the default Triton kernels are the primary implementation for NVIDIA hardware, Liger Kernel supports high-performance alternatives:

*   **CuTe DSL and CuTile**: A CUDA-only backend using NVIDIA's Cutlass/CuTe DSL for SM90 (Hopper) and SM100 (Blackwell) specific optimizations [src/liger_kernel/ops/cutile/__init__.py:12-18]().
*   **LigerCute MoE**: Native kernels designed for Mixture of Experts (MoE) architectures, utilizing NVSHMEM for expert-parallelism on Blackwell and Hopper GPUs.

For details, see [CuTe DSL and CuTile Backends](#7.2) and [LigerCute MoE Native Kernels](#7.3).

### Megatron-Core Integration
Liger Kernel provides a dedicated integration layer for Megatron-Core, allowing users to apply optimized kernels (like RMSNorm and CrossEntropy) to Megatron models via monkey-patching or manual specification.

For details, see [Megatron-Core Integration](#7.4).

## Summary of Backend Registry

| Implementation Name | Target Devices | Default Status | Module Path |
| :--- | :--- | :--- | :--- |
| `ascend` | `npu` | Default on NPU | `liger_kernel.ops.backends._ascend.ops` |
| `cutile` | `cuda` | Opt-in | `liger_kernel.ops.cutile.ops` |
| `default` | `cuda`, `rocm`, `xpu` | Default on others | `liger_kernel.ops` |

**Sources:** [src/liger_kernel/ops/backends/_ascend/__init__.py:7-14](), [src/liger_kernel/ops/cutile/__init__.py:12-18](), [src/liger_kernel/ops/backends/README.md:21-41]()

## Implementation Mapping
This diagram shows how specific hardware backends map to the internal `IMPL_REGISTRY`.

**Code Entity Mapping**
```mermaid
classDiagram
    class IMPL_REGISTRY {
        <<dict>>
        "ascend": ImplInfo
        "cutile": ImplInfo
    }
    class ImplInfo {
        +name: str
        +devices: Tuple
        +default_devices: Tuple
        +module_path: str
    }
    class AscendOps {
        <<module>>
        liger_kernel.ops.backends._ascend.ops
    }
    class CuTileOps {
        <<module>>
        liger_kernel.ops.cutile.ops
    }

    IMPL_REGISTRY --> ImplInfo
    ImplInfo ..> AscendOps : module_path
    ImplInfo ..> CuTileOps : module_path
```
**Sources:** [src/liger_kernel/ops/backends/registry.py:31-66](), [src/liger_kernel/ops/backends/_ascend/__init__.py:7-14](), [src/liger_kernel/ops/cutile/__init__.py:12-18]()

---

# Page: Ascend NPU Backend

# Ascend NPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/scripts/benchmark_attn_res.py](benchmark/scripts/benchmark_attn_res.py)
- [src/liger_kernel/ops/backends/_ascend/ascend-ub-manager-design.md](src/liger_kernel/ops/backends/_ascend/ascend-ub-manager-design.md)
- [src/liger_kernel/ops/backends/_ascend/ops/__init__.py](src/liger_kernel/ops/backends/_ascend/ops/__init__.py)
- [src/liger_kernel/ops/backends/_ascend/ops/cross_entropy.py](src/liger_kernel/ops/backends/_ascend/ops/cross_entropy.py)
- [src/liger_kernel/ops/backends/_ascend/ops/embedding.py](src/liger_kernel/ops/backends/_ascend/ops/embedding.py)
- [src/liger_kernel/ops/backends/_ascend/ops/fused_add_rms_norm.py](src/liger_kernel/ops/backends/_ascend/ops/fused_add_rms_norm.py)
- [src/liger_kernel/ops/backends/_ascend/ops/fused_linear_cross_entropy.py](src/liger_kernel/ops/backends/_ascend/ops/fused_linear_cross_entropy.py)
- [src/liger_kernel/ops/backends/_ascend/ops/fused_neighborhood_attention.py](src/liger_kernel/ops/backends/_ascend/ops/fused_neighborhood_attention.py)
- [src/liger_kernel/ops/backends/_ascend/ops/geglu.py](src/liger_kernel/ops/backends/_ascend/ops/geglu.py)
- [src/liger_kernel/ops/backends/_ascend/ops/group_norm.py](src/liger_kernel/ops/backends/_ascend/ops/group_norm.py)
- [src/liger_kernel/ops/backends/_ascend/ops/grpo_loss.py](src/liger_kernel/ops/backends/_ascend/ops/grpo_loss.py)
- [src/liger_kernel/ops/backends/_ascend/ops/mhc.py](src/liger_kernel/ops/backends/_ascend/ops/mhc.py)
- [src/liger_kernel/ops/backends/_ascend/ops/poly_norm.py](src/liger_kernel/ops/backends/_ascend/ops/poly_norm.py)
- [src/liger_kernel/ops/backends/_ascend/ops/qwen2vl_mrope.py](src/liger_kernel/ops/backends/_ascend/ops/qwen2vl_mrope.py)
- [src/liger_kernel/ops/backends/_ascend/ops/rms_norm.py](src/liger_kernel/ops/backends/_ascend/ops/rms_norm.py)
- [src/liger_kernel/ops/backends/_ascend/ops/rope.py](src/liger_kernel/ops/backends/_ascend/ops/rope.py)
- [src/liger_kernel/ops/backends/_ascend/ops/softmax.py](src/liger_kernel/ops/backends/_ascend/ops/softmax.py)
- [src/liger_kernel/ops/backends/_ascend/ops/sparsemax.py](src/liger_kernel/ops/backends/_ascend/ops/sparsemax.py)
- [src/liger_kernel/ops/backends/_ascend/ops/swiglu.py](src/liger_kernel/ops/backends/_ascend/ops/swiglu.py)
- [src/liger_kernel/ops/backends/_ascend/ops/tvd.py](src/liger_kernel/ops/backends/_ascend/ops/tvd.py)
- [src/liger_kernel/ops/backends/_ascend/ub_manager.py](src/liger_kernel/ops/backends/_ascend/ub_manager.py)
- [src/liger_kernel/ops/sparsemax.py](src/liger_kernel/ops/sparsemax.py)
- [test/transformers/test_attn_res.py](test/transformers/test_attn_res.py)

</details>



The Ascend NPU backend provides specialized Triton kernel implementations optimized for Huawei's Ascend architecture. It addresses hardware-specific constraints such as **Unified Buffer (UB)** capacity, grid limits, and memory alignment to ensure high performance and numerical stability during LLM training.

## Core Architecture and UB Management

The primary challenge on Ascend NPUs is managing the **Unified Buffer (UB)**, a high-speed on-chip memory. Triton kernels on Ascend must carefully tile operations to prevent UB overflow, which occurs if the data required for a block exceeds the physical UB capacity (typically 192 KB on Ascend 910 series) [src/liger_kernel/ops/backends/_ascend/ops/embedding.py:11-12]().

### UB Manager and Tiling Strategy
The `UBManager` class and the `compute_default_tiling_strategy` function are the heart of the Ascend backend. They calculate optimal `BLOCK_SIZE` parameters dynamically based on the NPU model and the memory pressure of specific kernels [src/liger_kernel/ops/backends/_ascend/ub_manager.py:4-7]().

Key logic in `_default_strategy` includes:
1.  **Memory Estimation**: Calculating bits required as `memory_multiplier * BLOCK_SIZE * unit_param * dtype_size * 8` [src/liger_kernel/ops/backends/_ascend/ub_manager.py:114-115]().
2.  **Safety Margin**: Applying a configurable `safety_margin` (default ~0.9) to the detected UB capacity [src/liger_kernel/ops/backends/_ascend/ub_manager.py:115-116]().
3.  **Power-of-2 Alignment**: Solving for the largest power-of-2 `BLOCK_SIZE` that fits within the safe UB capacity [src/liger_kernel/ops/backends/_ascend/ub_manager.py:122-124]().

### System Data Flow Diagram
The following diagram illustrates how the `UBManager` interacts with kernel dispatchers to determine tiling parameters.

**Ascend Tiling Strategy Flow**
```mermaid
graph TD
    subgraph "NPU Hardware Layer"
        [torch.npu.get_device_properties] --> UB_Manager["UBManager"]
    end

    subgraph "Tiling Logic (ub_manager.py)"
        UB_Manager --> |ub_capacity_bits| DefaultStrategy["_default_strategy"]
        Params["Kernel Params (multiplier, dtype)"] --> DefaultStrategy
    end

    subgraph "Operator Implementation"
        OpForward["Op Forward (e.g., rms_norm_forward)"] --> |Request Tiling| ComputeTiling["compute_default_tiling_strategy"]
        ComputeTiling --> DefaultStrategy
        DefaultStrategy --> |Optimal BLOCK_SIZE| KernelLaunch["Triton Kernel Launch"]
    end
```
**Sources:** [src/liger_kernel/ops/backends/_ascend/ub_manager.py:39-127](), [src/liger_kernel/ops/backends/_ascend/ops/rms_norm.py:7-9]()

---

## Operator Implementations

The backend exports a comprehensive suite of optimized functions via `liger_kernel.ops.backends._ascend.ops` [src/liger_kernel/ops/backends/_ascend/ops/__init__.py:1-90]().

### Cross Entropy and Fused Linear Cross Entropy
The Ascend implementation of Cross Entropy includes optimizations for large vocabularies and specific NPU memory layouts.

*   **Tiling**: It uses `compute_default_tiling_strategy` to determine the block size along the vocabulary dimension [src/liger_kernel/ops/backends/_ascend/ops/cross_entropy.py:9-10]().
*   **Plain Fast Path**: For standard cross-entropy (no softcapping, no smoothing), the `fused_linear_cross_entropy` implementation uses a specialized "plain" path that materializes full logits once to reduce kernel launch overhead [src/liger_kernel/ops/backends/_ascend/ops/fused_linear_cross_entropy.py:118-127]().
*   **Memory Capping**: It includes a `_get_logits_save_limit_bytes` check to avoid OOM when deciding whether to cache logits for the backward pass [src/liger_kernel/ops/backends/_ascend/ops/fused_linear_cross_entropy.py:31-43]().

### Normalization Layers (RMSNorm, GroupNorm)
Normalization kernels on Ascend utilize **2D vector loading** to maximize UB utilization for small column sizes while switching to a **tiled pass algorithm** for large column sizes.

| Feature | RMSNorm Implementation | GroupNorm Implementation |
| :--- | :--- | :--- |
| **Small Columns** | `_rms_norm_forward_kernel_no_tiling` processes multiple rows simultaneously using 2D blocks [src/liger_kernel/ops/backends/_ascend/ops/rms_norm.py:31-59](). | `_group_norm_forward_single_task_kernel` handles small groups in a single pass [src/liger_kernel/ops/backends/_ascend/ops/group_norm.py:118-132](). |
| **Large Columns** | `_rms_norm_forward_kernel_tiled` uses a two-pass algorithm (accumulate squares, then normalize) with column blocking [src/liger_kernel/ops/backends/_ascend/ops/rms_norm.py:142-170](). | `_group_norm_forward_stats_kernel` and `_group_norm_forward_affine_kernel` split computation to avoid UB overflow [src/liger_kernel/ops/backends/_ascend/ops/group_norm.py:171-181](). |

### Softmax Optimization
The softmax implementation provides two distinct strategies based on the number of columns (`n_cols`):
1.  **Single-block**: When `n_cols <= BLOCK_SIZE`, the kernel processes multiple rows simultaneously using 2D tensors to maximize UB utilization [src/liger_kernel/ops/backends/_ascend/ops/softmax.py:10-35]().
2.  **Multi-block**: For large column sizes, it employs a numerically stable two-pass algorithm (online max/sum followed by normalization) [src/liger_kernel/ops/backends/_ascend/ops/softmax.py:66-89]().

**Sources:** [src/liger_kernel/ops/backends/_ascend/ops/cross_entropy.py:130-170](), [src/liger_kernel/ops/backends/_ascend/ops/rms_norm.py:50-59](), [src/liger_kernel/ops/backends/_ascend/ops/softmax.py:21-25]()

---

## Grid Limits and Constraints

Ascend Triton has a hard limit on the launch grid size (typically **65,535** blocks). If the product of grid dimensions exceeds this, the kernel launch will fail.

The backend manages this by dynamically adjusting `BLOCK_BATCH` sizes. For example, in `GroupNorm` backward:
*   The kernel calculates `num_partial_rows = cdiv(batch_size, block_batch)` [src/liger_kernel/ops/backends/_ascend/ops/group_norm.py:101-102]().
*   If `num_groups * num_partial_rows > MAX_GRID_SIZE`, it iteratively increases `block_batch` to stay within limits [src/liger_kernel/ops/backends/_ascend/ops/group_norm.py:106-114]().

### Code Entity Association Diagram
This diagram maps the high-level hardware constraints to the specific code entities that manage them.

**Hardware Constraint Mapping**
```mermaid
graph LR
    subgraph "Hardware Constraint"
        UB_Capacity["UB Capacity (192KB)"]
        Grid_Limit["Grid Limit (65535)"]
        Core_Count["Core Count (NPU Cores)"]
    end

    subgraph "Code Entity"
        UB_Manager["ub_manager.py: UBManager"]
        Tiling_Fn["ub_manager.py: compute_default_tiling_strategy"]
        Grid_Config["group_norm.py: _group_norm_backward_dx_dwdb_launch_config"]
        Core_Util["utils.py: get_npu_core_count"]
    end

    UB_Capacity --> UB_Manager
    UB_Manager --> Tiling_Fn
    Grid_Limit --> Grid_Config
    Core_Count --> Core_Util
```
**Sources:** [src/liger_kernel/ops/backends/_ascend/ub_manager.py:130-146](), [src/liger_kernel/ops/backends/_ascend/ops/group_norm.py:86-95](), [src/liger_kernel/ops/utils.py:9-10]()

---

## GRPO Loss Subsystem

The backend includes a highly optimized implementation for **Group Relative Policy Optimization (GRPO)** and its variants (CISPO, SAPO, VESPO) [src/liger_kernel/ops/backends/_ascend/ops/grpo_loss.py:10-25]().

### Selective Log-Softmax
Instead of computing a full log-softmax over the vocabulary, the `_selective_log_softmax_kernel` only computes values for the specific `input_ids` provided. This significantly reduces memory writes and bandwidth usage [src/liger_kernel/ops/backends/_ascend/ops/grpo_loss.py:85-95]().

### Tiling for GRPO
GRPO kernels use specific memory multipliers to account for register pressure:
*   **Forward**: `multiplier = 4.0` [src/liger_kernel/ops/backends/_ascend/ops/grpo_loss.py:61-62]().
*   **Backward**: `multiplier = 8.0` (higher pressure due to loading logits, probs, and gradients) [src/liger_kernel/ops/backends/_ascend/ops/grpo_loss.py:73-76]().

**Sources:** [src/liger_kernel/ops/backends/_ascend/ops/grpo_loss.py:40-81](), [src/liger_kernel/ops/backends/_ascend/ops/grpo_loss.py:126-140]()

---

# Page: CuTe DSL and CuTile Backends

# CuTe DSL and CuTile Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/README.md](benchmark/README.md)
- [benchmark/data/all_benchmark_data_cutedsl.csv](benchmark/data/all_benchmark_data_cutedsl.csv)
- [benchmark/scripts/run_cutedsl_compare.py](benchmark/scripts/run_cutedsl_compare.py)
- [benchmark/scripts/run_cutile_compare.py](benchmark/scripts/run_cutile_compare.py)
- [src/liger_kernel/ops/cutedsl/ops/__init__.py](src/liger_kernel/ops/cutedsl/ops/__init__.py)
- [src/liger_kernel/ops/cutedsl/ops/_fused_scaled_cross_entropy_forward_fragment_sm90.py](src/liger_kernel/ops/cutedsl/ops/_fused_scaled_cross_entropy_forward_fragment_sm90.py)
- [src/liger_kernel/ops/cutedsl/ops/_fused_scaled_cross_entropy_utils_sm90.py](src/liger_kernel/ops/cutedsl/ops/_fused_scaled_cross_entropy_utils_sm90.py)
- [src/liger_kernel/ops/cutedsl/ops/_sm100_gemm.py](src/liger_kernel/ops/cutedsl/ops/_sm100_gemm.py)
- [src/liger_kernel/ops/cutedsl/ops/cross_entropy.py](src/liger_kernel/ops/cutedsl/ops/cross_entropy.py)
- [src/liger_kernel/ops/cutedsl/ops/fused_linear_cross_entropy.py](src/liger_kernel/ops/cutedsl/ops/fused_linear_cross_entropy.py)
- [src/liger_kernel/ops/cutedsl/ops/fused_scaled_cross_entropy_sm90.py](src/liger_kernel/ops/cutedsl/ops/fused_scaled_cross_entropy_sm90.py)
- [src/liger_kernel/ops/cutedsl/ops/rms_norm.py](src/liger_kernel/ops/cutedsl/ops/rms_norm.py)
- [src/liger_kernel/ops/cutedsl/ops/rms_norm_fastpath.py](src/liger_kernel/ops/cutedsl/ops/rms_norm_fastpath.py)
- [src/liger_kernel/ops/cutedsl/ops/rope.py](src/liger_kernel/ops/cutedsl/ops/rope.py)
- [src/liger_kernel/ops/cutedsl/ops/swiglu.py](src/liger_kernel/ops/cutedsl/ops/swiglu.py)
- [src/liger_kernel/ops/cutedsl/ops/utils.py](src/liger_kernel/ops/cutedsl/ops/utils.py)
- [src/liger_kernel/ops/cutile/ops/__init__.py](src/liger_kernel/ops/cutile/ops/__init__.py)
- [src/liger_kernel/ops/fused_linear_scaled_cross_entropy.py](src/liger_kernel/ops/fused_linear_scaled_cross_entropy.py)
- [test/cutedsl/test_fused_linear_cross_entropy.py](test/cutedsl/test_fused_linear_cross_entropy.py)
- [test/cutedsl/test_fused_scaled_cross_entropy_forward_fragment_sm90.py](test/cutedsl/test_fused_scaled_cross_entropy_forward_fragment_sm90.py)
- [test/cutedsl/test_fused_scaled_cross_entropy_sm90.py](test/cutedsl/test_fused_scaled_cross_entropy_sm90.py)
- [test/cutedsl/test_sm100_gemm.py](test/cutedsl/test_sm100_gemm.py)
- [test/transformers/test_cutedsl_rms_norm.py](test/transformers/test_cutedsl_rms_norm.py)
- [test/transformers/test_cutedsl_rms_norm_fastpath.py](test/transformers/test_cutedsl_rms_norm_fastpath.py)
- [test/transformers/test_cutedsl_rope.py](test/transformers/test_cutedsl_rope.py)
- [test/transformers/test_cutile_backend.py](test/transformers/test_cutile_backend.py)
- [test/transformers/test_swiglu_cutedsl.py](test/transformers/test_swiglu_cutedsl.py)

</details>



Liger Kernel provides two alternative backends for high-performance NVIDIA GPU operators: **CuTe DSL** (utilizing the NVIDIA CUTLASS Python DSL) and **cuTile** (utilizing the `cuda-tile` library). These backends offer specialized implementations for core LLM operators like RMSNorm, RoPE, SwiGLU, and Cross-Entropy, often providing superior performance on newer architectures like Hopper (SM90) and Blackwell (SM100/SM120).

## 1. Backend Architecture and Dispatch

The choice of backend is controlled primarily via the `LIGER_KERNEL_IMPL` environment variable [benchmark/scripts/run_cutedsl_compare.py:51-52](). When set to `cutedsl` or `cutile`, the `liger_kernel.ops` frontend routes function calls to the respective backend implementations [test/transformers/test_cutile_backend.py:33-50]().

### Backend Comparison Table

| Feature | CuTe DSL (`cutedsl`) | cuTile (`cutile`) |
| :--- | :--- | :--- |
| **Technology** | NVIDIA CUTLASS Python DSL | `cuda-tile` library |
| **Primary Target** | SM90 (Hopper), SM100 (Blackwell) | General CUDA |
| **Key Optimization** | TVM-FFI fast path, SM90/SM100 specialized GEMM | Tiled execution, Sparsemax support |
| **RMSNorm** | Vectorized, packed-f32x2 (Blackwell) | Standard tiled |
| **Cross Entropy** | Fused Scaled (SM90/SM100) | Standard & JSD variants |

**Sources:** [src/liger_kernel/ops/cutedsl/ops/__init__.py:5-32](), [src/liger_kernel/ops/cutile/ops/__init__.py:5-45](), [benchmark/README.md:153-162]().

---

## 2. CuTe DSL Backend (NVIDIA CUTLASS DSL)

The CuTe DSL backend leverages `cutlass.cute` to emit device kernels that are compiled host-side and cached [src/liger_kernel/ops/cutedsl/ops/rms_norm.py:4-9]().

### 2.1 Implementation Details: RMSNorm
The RMSNorm implementation in CuTe DSL is a drop-in replacement for the Triton version but includes specific optimizations for Blackwell (SM10x) [src/liger_kernel/ops/cutedsl/ops/rms_norm.py:10-14]().

*   **TVM-FFI Fast Path:** To minimize host-side overhead, kernels are compiled once per (dtype, geometry) against abstract tensors. PyTorch tensors are passed directly to the compiled function, skipping `from_dlpack` and memref construction [src/liger_kernel/ops/cutedsl/ops/rms_norm.py:93-99]().
*   **Packed Math (Blackwell):** On SM100/SM103, the fused backward uses `fma_packed_f32x2` SFU instructions to process two fp32 lanes per instruction, halving the math issue rate for dX/dW inner products [src/liger_kernel/ops/cutedsl/ops/rms_norm.py:100-105]().

### 2.2 Fused Scaled Cross Entropy (SM90/SM100)
For Hopper and Blackwell, Liger provides a highly optimized fused linear cross-entropy kernel [src/liger_kernel/ops/cutedsl/ops/fused_scaled_cross_entropy_sm90.py:2-7]().

*   **Fusion Strategy:** Fuses the classifier projection $Z = XW^T$ with the cross-entropy softmax, avoiding writing the large $[M, V]$ logits matrix to HBM [src/liger_kernel/ops/cutedsl/ops/fused_scaled_cross_entropy_sm90.py:4-6]().
*   **Memory Efficiency:** Uses a persistent cluster-2 CUDA kernel. It processes tokens in waves (e.g., 1024 tokens per wave), reusing a small dZ buffer (~256 MiB) instead of a full buffer (~1 GiB) [src/liger_kernel/ops/cutedsl/ops/fused_scaled_cross_entropy_sm90.py:48-59]().
*   **SM100 Persistent GEMM:** The `_sm100_gemm.py` utility provides a reusable persistent GEMM framework for Blackwell, supporting operator-defined fragment epilogues [src/liger_kernel/ops/cutedsl/ops/_sm100_gemm.py:29-30]().

### Data Flow: Fused Scaled Cross Entropy
```mermaid
graph TD
    subgraph "Host Space (PyTorch)"
        A["LigerFusedLinearScaledCrossEntropyFunction.apply"] --> B["_validate_inputs"]
        B --> C["scaled_ce_forward_fragment"]
    end

    subgraph "Device Space (SM90/SM100)"
        C --> D["WGMMA (X @ W.T)"]
        D --> E["Online Softmax (Per-token)"]
        E --> F["NLL / Entropy Calculation"]
        F --> G["Store nll[M] to HBM"]
    end

    subgraph "Backward Pass"
        H["grad_output[M]"] --> I["Fused dZ + dX + dW Kernel"]
        I --> J["Persistent Cluster Loop"]
        J --> K["TMA Reduce-Add (dW)"]
    end
```
**Sources:** [src/liger_kernel/ops/cutedsl/ops/fused_scaled_cross_entropy_sm90.py:4-66](), [src/liger_kernel/ops/cutedsl/ops/_sm100_gemm.py:29-87]().

---

## 3. cuTile Backend

The cuTile backend focuses on tiled operator implementations that offer high performance across a wider range of CUDA-capable GPUs [src/liger_kernel/ops/cutile/ops/__init__.py:5-13]().

### 3.1 Supported Operators
The cuTile backend implements a comprehensive set of LLM layers:
*   **Normalization:** `LigerLayerNormFunction` [src/liger_kernel/ops/cutile/ops/__init__.py:33](), `LigerGroupNormFunction` [src/liger_kernel/ops/cutile/ops/__init__.py:26]().
*   **Position Embeddings:** `LigerRopeFunction` [src/liger_kernel/ops/cutile/ops/__init__.py:39](), `LigerLlama4RopeFunction` [src/liger_kernel/ops/cutile/ops/__init__.py:36](), and `LigerQwen2VLMRopeFunction` (mMRoPE) [src/liger_kernel/ops/cutile/ops/__init__.py:38]().
*   **Loss Functions:** Fused Linear Cross Entropy [src/liger_kernel/ops/cutile/ops/__init__.py:18](), KL Divergence [src/liger_kernel/ops/cutile/ops/__init__.py:32](), and Jensen-Shannon Divergence (JSD) [src/liger_kernel/ops/cutile/ops/__init__.py:29]().
*   **Activations:** `LigerGELUMulFunction` (GeGLU) [src/liger_kernel/ops/cutile/ops/__init__.py:23]().

### 3.2 System Entity Mapping
This diagram maps high-level backend concepts to the specific code entities implementing them.

```mermaid
classDiagram
    class LigerOpsFrontend {
        <<Interface>>
        LigerRMSNormFunction
        LigerCrossEntropyFunction
        LigerRopeFunction
    }
    
    class CuTeDSL_Backend {
        liger_kernel.ops.cutedsl.ops
        LigerRMSNormFunction
        LigerFusedLinearCrossEntropySM90Function
        LigerSiLUMulFunction
    }
    
    class CuTile_Backend {
        liger_kernel.ops.cutile.ops
        LigerLayerNormFunction
        LigerQwen2VLMRopeFunction
        LigerSparsemaxFunction
    }

    LigerOpsFrontend ..> CuTeDSL_Backend : LIGER_KERNEL_IMPL=cutedsl
    LigerOpsFrontend ..> CuTile_Backend : LIGER_KERNEL_IMPL=cutile
```
**Sources:** [src/liger_kernel/ops/cutedsl/ops/__init__.py:14-59](), [src/liger_kernel/ops/cutile/ops/__init__.py:15-77](), [test/transformers/test_cutile_backend.py:9-19]().

---

## 4. Performance Benchmarking

Liger provides specialized scripts to compare the Triton baseline against these alternative backends [benchmark/README.md:153-156]().

*   **`run_cutedsl_compare.py`**: Spawns two benchmark runs (Triton vs CuTe DSL) and merges results into a single CSV for side-by-side plotting [benchmark/scripts/run_cutedsl_compare.py:7-15]().
*   **`run_cutile_compare.py`**: Similar workflow for comparing Triton against cuTile [benchmark/README.md:172-173]().

### Benchmarking Command Example
To compare the Triton and CuTe DSL implementations of `rms_norm`:
```bash
python benchmark/scripts/run_cutedsl_compare.py --kernel rms_norm --model llama_3_8b
```
**Sources:** [benchmark/scripts/run_cutedsl_compare.py:1-26](), [benchmark/README.md:163-189]().

---

## 5. Shared Utilities and Helpers

Both backends share common utility patterns for tensor management:
*   **`to_cute_tensor`**: Converts a `torch.Tensor` to a `cute.Tensor` via DLPack, marking the layout as dynamic to support both contiguous and transposed views [src/liger_kernel/ops/cutedsl/ops/utils.py:65-71]().
*   **`ensure_cuda_context`**: A critical helper that ensures the CUDA primary context is current on worker threads during `autograd` backward passes, preventing `CUDA_ERROR_INVALID_CONTEXT` when calling driver APIs [src/liger_kernel/ops/cutedsl/ops/utils.py:27-50]().
*   **`torch2cute_dtype_map`**: Maps PyTorch dtypes to CUTLASS types (e.g., `torch.bfloat16` to `BFloat16`) [src/liger_kernel/ops/cutedsl/ops/utils.py:18-24]().

**Sources:** [src/liger_kernel/ops/cutedsl/ops/utils.py:1-111]().

---

# Page: LigerCute MoE Native Kernels

# LigerCute MoE Native Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [liger_cute_kernels/CMakeLists.txt](liger_cute_kernels/CMakeLists.txt)
- [liger_cute_kernels/README.md](liger_cute_kernels/README.md)
- [liger_cute_kernels/assets/hopper_gpu_scaling.png](liger_cute_kernels/assets/hopper_gpu_scaling.png)
- [liger_cute_kernels/assets/hopper_token_scaling.png](liger_cute_kernels/assets/hopper_token_scaling.png)
- [liger_cute_kernels/assets/hopper_training.png](liger_cute_kernels/assets/hopper_training.png)
- [liger_cute_kernels/cmake/FindCUTLASS.cmake](liger_cute_kernels/cmake/FindCUTLASS.cmake)
- [liger_cute_kernels/cmake/FindNVSHMEM.cmake](liger_cute_kernels/cmake/FindNVSHMEM.cmake)
- [liger_cute_kernels/csrc/core/CMakeLists.txt](liger_cute_kernels/csrc/core/CMakeLists.txt)
- [liger_cute_kernels/csrc/core/include/liger_cute/check.h](liger_cute_kernels/csrc/core/include/liger_cute/check.h)
- [liger_cute_kernels/csrc/core/include/liger_cute/detail/comm_schedule.cuh](liger_cute_kernels/csrc/core/include/liger_cute/detail/comm_schedule.cuh)
- [liger_cute_kernels/csrc/core/include/liger_cute/detail/symmetric_memory.h](liger_cute_kernels/csrc/core/include/liger_cute/detail/symmetric_memory.h)
- [liger_cute_kernels/csrc/core/src/moe/combine.cuh](liger_cute_kernels/csrc/core/src/moe/combine.cuh)
- [liger_cute_kernels/csrc/core/src/moe/mlp.cuh](liger_cute_kernels/csrc/core/src/moe/mlp.cuh)
- [liger_cute_kernels/csrc/core/src/moe/mlp1_fused.cuh](liger_cute_kernels/csrc/core/src/moe/mlp1_fused.cuh)
- [liger_cute_kernels/csrc/core/src/moe/mlp1_fused_act.cuh](liger_cute_kernels/csrc/core/src/moe/mlp1_fused_act.cuh)
- [liger_cute_kernels/csrc/core/src/moe/mlp2_fused.cuh](liger_cute_kernels/csrc/core/src/moe/mlp2_fused.cuh)
- [liger_cute_kernels/csrc/core/src/moe/mlp2_t_fused.cuh](liger_cute_kernels/csrc/core/src/moe/mlp2_t_fused.cuh)
- [liger_cute_kernels/csrc/core/src/moe/mlp3.cuh](liger_cute_kernels/csrc/core/src/moe/mlp3.cuh)
- [liger_cute_kernels/csrc/core/src/moe/mlp4.cuh](liger_cute_kernels/csrc/core/src/moe/mlp4.cuh)
- [liger_cute_kernels/csrc/core/src/moe/mlp5_fused.cuh](liger_cute_kernels/csrc/core/src/moe/mlp5_fused.cuh)
- [liger_cute_kernels/csrc/core/src/moe/mlp_bwd.cuh](liger_cute_kernels/csrc/core/src/moe/mlp_bwd.cuh)
- [liger_cute_kernels/csrc/core/src/moe/moe.cu](liger_cute_kernels/csrc/core/src/moe/moe.cu)
- [liger_cute_kernels/csrc/core/src/moe/moe_bwd.cu](liger_cute_kernels/csrc/core/src/moe/moe_bwd.cu)
- [liger_cute_kernels/csrc/core/src/moe/moe_dispatch_configs_sm100.cuh](liger_cute_kernels/csrc/core/src/moe/moe_dispatch_configs_sm100.cuh)
- [liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tune_configs.hpp](liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tune_configs.hpp)
- [liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tuning_configs_multi_sm100.cuh](liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tuning_configs_multi_sm100.cuh)
- [liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tuning_configs_single_sm100.cuh](liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tuning_configs_single_sm100.cuh)
- [liger_cute_kernels/csrc/core/src/moe/moe_launch.h](liger_cute_kernels/csrc/core/src/moe/moe_launch.h)
- [liger_cute_kernels/csrc/core/src/moe/tune/tune_moe_fwd_bwd.cu](liger_cute_kernels/csrc/core/src/moe/tune/tune_moe_fwd_bwd.cu)
- [liger_cute_kernels/liger_cute_kernels/tvm_ffi_bindings.cpp](liger_cute_kernels/liger_cute_kernels/tvm_ffi_bindings.cpp)
- [liger_cute_kernels/test/test_moe_bindings.py](liger_cute_kernels/test/test_moe_bindings.py)
- [liger_cute_kernels/test/test_moe_cuda_graph.py](liger_cute_kernels/test/test_moe_cuda_graph.py)
- [liger_cute_kernels/tests/cpp/test_mlp3.cu](liger_cute_kernels/tests/cpp/test_mlp3.cu)
- [liger_cute_kernels/tests/cpp/test_mlp4.cu](liger_cute_kernels/tests/cpp/test_mlp4.cu)
- [src/liger_kernel/ops/cute/ops/moe.py](src/liger_kernel/ops/cute/ops/moe.py)
- [test/transformers/test_cute_moe_autograd.py](test/transformers/test_cute_moe_autograd.py)

</details>



The `liger_cute_kernels` subpackage provides a high-performance, fused Mixture-of-Experts (MoE) implementation designed specifically for NVIDIA Hopper (SM90) and Blackwell (SM100) architectures. It leverages the **CuTe DSL** (from CUTLASS) and **NVSHMEM** to achieve expert-parallel execution with overlapping communication and computation.

## System Architecture

The implementation uses a "two-wheel" build system where the core performance-critical kernels are housed in a separate native subpackage (`liger_cute_kernels`) to manage complex dependencies like NVSHMEM and CUTLASS independently from the main Triton-based `liger_kernel` package.

### Data Flow and Pipeline

The MoE implementation fuses the entire expert execution pipeline—including token sorting, expert dispatch, MLP computation (gate, up, and down projections), and result combination—into a single kernel launch for forward and backward passes.

1.  **Routing (Torch-side):** Top-K gating is computed in standard PyTorch [liger_cute_kernels/test/test_moe_cuda_graph.py:77-87]().
2.  **Sort & Dispatch:** Tokens are sorted by expert ID and dispatched to the appropriate processing rank using NVSHMEM symmetric memory [liger_cute_kernels/csrc/core/src/moe/moe.cu:1-8]().
3.  **Fused MLP:** The core GEMMs for the experts (MLP1: Gate/Up, MLP2: Down) are executed using SM90 WGMMA or SM100 UMMA instructions [liger_cute_kernels/csrc/core/src/moe/mlp.cuh:4-19]().
4.  **Expert Parallelism:** Communication (NVSHMEM) is overlapped with GEMM execution using a specialized warp partition (typically 10 MLP warps + 2 comm warps) [liger_cute_kernels/csrc/core/src/moe/moe.cu:87-88]().

### Code Entity Mapping: Forward Pass
The following diagram bridges the high-level forward pass logic to the C++/CUDA entities.

**Forward Pass Execution Flow**
```mermaid
graph TD
    subgraph "Python / FFI Layer"
        PY["moe.py"] -- "TVM FFI" --> FFI["tvm_ffi_bindings.cpp"]
    end

    subgraph "C++ Core (liger_cute)"
        FFI -- "MoeFwdArgs" --> MOE_CU["moe.cu: moe_fused_fwd_bf16"]
        MOE_CU -- "Launches" --> KERNEL["moe.cuh: moe_fused_fwd_kernel"]
    end

    subgraph "Device Kernel Phases"
        KERNEL --> SORT["radix_sort.cuh"]
        SORT --> DISPATCH["dispatch.cuh (NVSHMEM)"]
        DISPATCH --> MLP["mlp.cuh: mlp_fused_fwd"]
        MLP --> COMBINE["combine.cuh"]
    end

    subgraph "MLP GEMM Details"
        MLP --> M1["mlp1_fused.cuh (Gate/Up)"]
        MLP --> M2["mlp2_fused.cuh (Down)"]
    end
```
**Sources:** [src/liger_kernel/ops/cute/ops/moe.py:1-20](), [liger_cute_kernels/liger_cute_kernels/tvm_ffi_bindings.cpp:1-50](), [liger_cute_kernels/csrc/core/src/moe/moe.cu:157-164](), [liger_cute_kernels/csrc/core/src/moe/mlp.cuh:94-131]().

---

## Implementation Details

### Hopper vs. Blackwell Specialization
The kernels are specialized for the target architecture at compile time via `LIGER_CUTE_DISPATCH_COMPUTE` [liger_cute_kernels/csrc/core/src/moe/moe.cu:52-54]().

*   **Hopper (SM90):** Uses `WGMMA` (Warpgroup MMA) and standard TMA (Tensor Memory Accelerator) loads [liger_cute_kernels/csrc/core/src/moe/mlp3.cuh:21-26]().
*   **Blackwell (SM100):** Utilizes `UMMA` and a **paired-CTA (2SM) cluster** architecture. In this mode, two CTAs form a cluster to share TMEM (Texture Memory) and perform joint TMA multicast loads [liger_cute_kernels/csrc/core/src/moe/mlp_bwd.cuh:42-50](), [liger_cute_kernels/csrc/core/src/moe/mlp3.cuh:78-110]().

### Communication Overlap
Communication is handled by `PeSync` and `init_comm_schedule` [liger_cute_kernels/csrc/core/src/moe/moe.cu:58-59](). To support **CUDA Graph capture**, the implementation uses a device-resident iteration counter (`moe_fwd_iter_counter` / `moe_bwd_iter_counter`) instead of host-side atomics. This ensures that every replay of a captured graph re-evaluates the monotonic target for cross-PE synchronization [liger_cute_kernels/csrc/core/src/moe/moe.cu:63-80]().

### Backward Pass Architecture
The backward pass is significantly more complex, involving five MLP phases (mlp1, mlp2_t, mlp3, mlp4, mlp5) to compute gradients for inputs and weights [liger_cute_kernels/csrc/core/src/moe/moe_bwd.cu:1-8]().

**Backward Phase Mapping**
| Phase | Operation | Purpose |
| :--- | :--- | :--- |
| **Phase 1a** | `mlp1_fused_act` | Input gradient / Activation backward [liger_cute_kernels/csrc/core/src/moe/mlp_bwd.cuh:119]() |
| **Phase 1b'**| `mlp2_t_fused` | Transposed MLP2 for input gradient [liger_cute_kernels/csrc/core/src/moe/mlp_bwd.cuh:120]() |
| **Phase 2** | `mlp3` | Weight gradient for Down-projection ($dA = dY^T \cdot Z$) [liger_cute_kernels/csrc/core/src/moe/mlp3.cuh:4-10]() |
| **Phase 2** | `mlp4` | Weight gradients for Gate/Up-projections ($dB = dU^T \cdot X$) [liger_cute_kernels/csrc/core/src/moe/mlp4.cuh:4-12]() |

**Backward Kernel Data Flow**
```mermaid
graph LR
    subgraph "Phase 1: Input Grads"
        P1["mlp_bwd.cuh: Phase 1"] --> M1A["mlp1_fused_act.cuh"]
        P1 --> M2T["mlp2_t_fused.cuh"]
    end

    subgraph "Phase 2: Weight Grads"
        P2["mlp_bwd.cuh: Phase 2"] --> M3["mlp3.cuh (dA)"]
        P2 --> M4["mlp4.cuh (dB, dC)"]
    end

    M1A -- "Sync" --> P2
    M2T -- "Sync" --> P2
```
**Sources:** [liger_cute_kernels/csrc/core/src/moe/mlp_bwd.cuh:10-16](), [liger_cute_kernels/csrc/core/src/moe/mlp3.cuh:4-10](), [liger_cute_kernels/csrc/core/src/moe/mlp4.cuh:4-12]().

---

## Build System and Tuning

### The Two-Wheel Architecture
Liger Kernel uses a dual-package approach:
1.  **`liger_kernel`:** The main Python package containing Triton kernels.
2.  **`liger_cute_kernels`:** A native C++/CUDA extension package. It is only required for MoE features and is built using CMake [liger_cute_kernels/CMakeLists.txt:1-10]().

### Autotuning Infrastructure
Given the vast parameter space of CuTe kernels (TileM, TileN, TileK, Stages, EpiChunkN), a dedicated autotuner `tune_moe_fwd_bwd` is provided [liger_cute_kernels/csrc/core/src/moe/tune/tune_moe_fwd_bwd.cu:1-10]().

*   **Tuning Logic:** It sweeps candidates for forward and backward independently [liger_cute_kernels/csrc/core/src/moe/tune/tune_moe_fwd_bwd.cu:3-10]().
*   **X-Macros:** Kernel configurations are managed via X-macros in `moe_fwd_bwd_tune_configs.hpp` to ensure consistency between the tuner and the runtime library [liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tune_configs.hpp:3-18]().
*   **Dispatch Tables:** The results are stored in static dispatch tables like `kTunedConfigsSingleSm100` [liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tuning_configs_single_sm100.cuh:20-44]().

### Performance Characteristics
The MoE implementation is designed for massive scale:
*   **Memory Efficiency:** Uses `TMA_REDUCE_ADD` for weight gradients to avoid large intermediate buffers [liger_cute_kernels/csrc/core/src/moe/mlp3.cuh:10-20]().
*   **Smem Management:** Kernels are statically asserted against a 224 KiB budget to ensure they fit on Hopper/Blackwell hardware [liger_cute_kernels/csrc/core/src/moe/moe.cu:133-137]().
*   **Scaling:** Optimized for high token counts (T) and hidden dimensions (D), with specific tuning for world sizes up to 8 GPUs [liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tune_configs.hpp:101-114]().

**Sources:** [liger_cute_kernels/csrc/core/src/moe/tune/tune_moe_fwd_bwd.cu:1-19](), [liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tune_configs.hpp:1-40](), [liger_cute_kernels/csrc/core/src/moe/moe.cu:133-137]().

---

# Page: Megatron-Core Integration

# Megatron-Core Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/scripts/benchmark_megatron_cross_entropy.py](benchmark/scripts/benchmark_megatron_cross_entropy.py)
- [benchmark/scripts/benchmark_megatron_rms_norm.py](benchmark/scripts/benchmark_megatron_rms_norm.py)
- [benchmark/scripts/benchmark_megatron_swiglu.py](benchmark/scripts/benchmark_megatron_swiglu.py)
- [examples/megatron/README.md](examples/megatron/README.md)
- [examples/megatron/run_mode1_monkey_patch.py](examples/megatron/run_mode1_monkey_patch.py)
- [examples/megatron/run_mode2_hand_spec.py](examples/megatron/run_mode2_hand_spec.py)
- [src/liger_kernel/megatron/__init__.py](src/liger_kernel/megatron/__init__.py)
- [src/liger_kernel/megatron/cross_entropy.py](src/liger_kernel/megatron/cross_entropy.py)
- [src/liger_kernel/megatron/monkey_patch.py](src/liger_kernel/megatron/monkey_patch.py)
- [src/liger_kernel/megatron/swiglu.py](src/liger_kernel/megatron/swiglu.py)
- [src/liger_kernel/ops/vocab_parallel_cross_entropy.py](src/liger_kernel/ops/vocab_parallel_cross_entropy.py)
- [src/liger_kernel/transformers/vocab_parallel_cross_entropy.py](src/liger_kernel/transformers/vocab_parallel_cross_entropy.py)
- [test/megatron/test_cross_entropy.py](test/megatron/test_cross_entropy.py)
- [test/megatron/test_monkey_patch.py](test/megatron/test_monkey_patch.py)

</details>



The `liger_kernel.megatron` module provides a specialized adapter for integrating Liger Triton kernels into the [Megatron-Core](https://github.com/NVIDIA/Megatron-LM) framework. It offers two primary integration patterns: an idempotent monkey-patching system for zero-code-change adoption, and a set of explicit `nn.Module` wrappers for hand-assembled model specifications.

Sources: [src/liger_kernel/megatron/__init__.py:1-23](), [src/liger_kernel/megatron/monkey_patch.py:12-64]()

## Integration Modes

Liger Kernel supports two distinct ways to interface with Megatron-Core, catering to different levels of control and infrastructure complexity.

### Mode 1: Monkey Patching
The `apply_liger_kernel_to_megatron` function serves as the primary entry point for transparent integration. It targets Megatron's internal spec providers and functional entry points to ensure that models routing through the standard spec system pick up Liger kernels without per-model code changes.

*   **Idempotency**: The system uses a `_PATCH_MARKER` (`__liger_patched__`) to ensure that multiple calls do not stack wrappers.
*   **Targeting**: It specifically displaces the "local" (pure-PyTorch) backend, leaving TransformerEngine (TE) or Apex implementations untouched to avoid breaking hardware-specific fusions.

Sources: [src/liger_kernel/megatron/monkey_patch.py:9-73](), [src/liger_kernel/megatron/monkey_patch.py:119-130]()

### Mode 2: Hand-Assembled Spec
For users requiring granular control or mixing backends (e.g., using Liger for norms but TE for linear layers), Liger provides direct module wrappers.

*   **`LigerMegatronRMSNorm`**: Conforms to the `LayerNormBuilder` protocol.
*   **`LigerMegatronCrossEntropy`**: A drop-in for vocab-parallel cross-entropy with Megatron-specific defaults.
*   **`LigerMegatronSwiGLU`**: An `MLP` subclass wrapper for the fused SiLU-multiply activation.

Sources: [src/liger_kernel/megatron/__init__.py:25-35](), [examples/megatron/run_mode2_hand_spec.py:81-85]()

## Supported Operations

### RMSNorm
Liger patches two locations to ensure total coverage of RMSNorm layers:
1.  **`LocalSpecProvider.layer_norm`**: Replaces the per-layer norm slots (input norm, post-attention norm).
2.  **`transformer_block.LayerNormImpl`**: Replaces the block-level `final_layernorm` slot. This is necessary because `TransformerBlock` selects its implementation at import time, often falling back to `WrappedTorchNorm`.

Sources: [src/liger_kernel/megatron/monkey_patch.py:65-67](), [src/liger_kernel/megatron/monkey_patch.py:75-151]()

### Vocab-Parallel Cross Entropy
Liger supports all Tensor Parallel (TP) sizes (TP=1 and TP>1 share the same kernel). It replaces two entry points:
*   **Fused Path**: `megatron.core.fusions.fused_cross_entropy.fused_vocab_parallel_cross_entropy`
*   **Unfused Path**: `megatron.core.tensor_parallel.cross_entropy.vocab_parallel_cross_entropy`

`LigerMegatronCrossEntropy` is a thin subclass of `LigerVocabParallelCrossEntropy` that overrides defaults to match Megatron's NeMo formula (`formula="megatron"`, `mode="partition"`) bit-for-bit.

Sources: [src/liger_kernel/megatron/monkey_patch.py:161-224](), [src/liger_kernel/megatron/cross_entropy.py:23-43]()

### SwiGLU Activation
Liger replaces `megatron.core.fusions.fused_bias_swiglu.SwiGLUFunction`. This covers the dense `MLP` and the MoE `SharedExpertMLP`.
*   **Fused Kernel**: Uses `LigerFusedGateUpSiLUMulFunction` to read gate and up halves from a single concatenated buffer via column offsets, avoiding expensive `torch.chunk` and `torch.cat` operations.
*   **Fallbacks**: Automatically falls back to Megatron's native implementation if `bias` is present, if `fp8_input_store` is enabled, or if CPU activation offloading is used.

Sources: [src/liger_kernel/megatron/swiglu.py:21-32](), [src/liger_kernel/megatron/swiglu.py:69-97](), [src/liger_kernel/megatron/swiglu.py:134-143]()

## Data Flow and Logic

### Monkey Patching Logic
The following diagram illustrates how `apply_liger_kernel_to_megatron` intercepts Megatron-Core components.

**Megatron-Core Patching Architecture**
```mermaid
graph TD
    subgraph "Megatron-Core Space"
        LSP["LocalSpecProvider"]
        TBI["transformer_block.LayerNormImpl"]
        FCE["fused_vocab_parallel_cross_entropy"]
        SF["SwiGLUFunction"]
    end

    subgraph "Liger Kernel Space"
        APPLY["apply_liger_kernel_to_megatron"]
        LMRN["LigerMegatronRMSNorm"]
        LMCE["LigerMegatronCrossEntropy"]
        LMSW["LigerMegatronSwiGLU"]
    end

    APPLY -- "patches" --> LSP
    APPLY -- "patches" --> TBI
    APPLY -- "patches" --> FCE
    APPLY -- "patches" --> SF

    LSP -. "returns" .-> LMRN
    TBI -. "routes to" .-> LMRN
    FCE -. "calls" .-> LMCE
    SF -. "wrapped by" .-> LMSW
```
Sources: [src/liger_kernel/megatron/monkey_patch.py:12-73](), [src/liger_kernel/megatron/monkey_patch.py:131-142]()

### Cross-Entropy Data Flow
The cross-entropy implementation handles the distribution of vocabulary across tensor-parallel ranks.

**Vocab-Parallel Cross-Entropy Flow**
```mermaid
graph LR
    subgraph "Rank N"
        Logits["Logits [S, B, V/TP]"]
        Target["Target [S, B]"]
        
        subgraph "LigerMegatronCrossEntropy"
            Kernel["LigerVocabParallelCEFunction"]
        end
        
        Logits --> Kernel
        Target --> Kernel
        Kernel --> AllReduce["torch.distributed.all_reduce"]
        AllReduce --> Loss["Loss [S, B]"]
    end
```
Sources: [src/liger_kernel/megatron/cross_entropy.py:1-16](), [benchmark/scripts/benchmark_megatron_cross_entropy.py:1-8]()

## Implementation Details

### RMSNorm Dispatch
The `_patch_transformer_block_layernorm_impl` function uses a dynamic class `_LigerOrTorchNorm` to ensure that only configurations explicitly requesting `RMSNorm` are diverted to Liger. If a user requests standard `LayerNorm`, it delegates back to the original `WrappedTorchNorm`.

Sources: [src/liger_kernel/megatron/monkey_patch.py:100-151]()

### SwiGLU Memory Optimization
`LigerMegatronSwiGLU` supports an `in_place` mode. When enabled, it writes the backward gradient directly into the `fc1` output buffer. This reduces peak memory usage by one activation-sized allocation, which can be significant at large hidden sizes (e.g., `ffn_local=32768`).

Sources: [src/liger_kernel/megatron/swiglu.py:82-96](), [benchmark/scripts/benchmark_megatron_swiglu.py:7-11]()

### Summary of Patched Symbols

| Operation | Megatron Symbol | Liger Replacement |
| :--- | :--- | :--- |
| **RMSNorm** | `LocalSpecProvider.layer_norm` | `LigerMegatronRMSNorm` |
| **RMSNorm** | `transformer_block.LayerNormImpl` | `LigerMegatronRMSNorm` |
| **Cross-Entropy** | `fused_cross_entropy.fused_vocab_parallel_cross_entropy` | `LigerMegatronCrossEntropy` |
| **Cross-Entropy** | `tensor_parallel.cross_entropy.vocab_parallel_cross_entropy` | `LigerMegatronCrossEntropy` |
| **SwiGLU** | `fusions.fused_bias_swiglu.SwiGLUFunction` | `LigerMegatronSwiGLU` |

Sources: [src/liger_kernel/megatron/monkey_patch.py:65-72](), [examples/megatron/README.md:10-14]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [dev/fmt-requirements.txt](dev/fmt-requirements.txt)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [src/liger_kernel/transformers/__init__.py](src/liger_kernel/transformers/__init__.py)
- [src/liger_kernel/transformers/monkey_patch.py](src/liger_kernel/transformers/monkey_patch.py)
- [test/convergence/bf16/test_mini_models.py](test/convergence/bf16/test_mini_models.py)
- [test/convergence/bf16/test_mini_models_multimodal.py](test/convergence/bf16/test_mini_models_multimodal.py)
- [test/convergence/bf16/test_mini_models_with_logits.py](test/convergence/bf16/test_mini_models_with_logits.py)
- [test/convergence/fp32/test_mini_models.py](test/convergence/fp32/test_mini_models.py)
- [test/convergence/fp32/test_mini_models_multimodal.py](test/convergence/fp32/test_mini_models_multimodal.py)
- [test/convergence/fp32/test_mini_models_with_logits.py](test/convergence/fp32/test_mini_models_with_logits.py)
- [test/transformers/test_monkey_patch.py](test/transformers/test_monkey_patch.py)
- [test/utils.py](test/utils.py)

</details>



This page documents the comprehensive testing strategy in Liger-Kernel that ensures correctness and performance of optimized implementations. The testing framework validates that Liger kernels maintain mathematical equivalence to reference implementations across multiple precisions (FP32, BF16) while delivering significant performance improvements.

## Overview

Liger-Kernel employs a three-tier quality assurance strategy to ensure correctness and performance:

1.  **Unit Testing**: Validates individual kernel correctness against PyTorch reference implementations using `pytest`.
2.  **Convergence Testing**: Verifies end-to-end training behavior using `MiniModelConfig` [test/utils.py:65]() instances in FP32 and BF16 precision.
3.  **Performance Benchmarking**: Measures speed and memory metrics via `triton.testing.do_bench` on H100 GPUs.

**Testing Architecture Overview**

```mermaid
graph TB
    subgraph "Unit Tests"
        TestTransformers["test/transformers/<br/>test_cross_entropy.py<br/>test_rms_norm.py<br/>test_rope.py<br/>test_swiglu.py"]
        TestChunkedLoss["test/chunked_loss/<br/>test_dpo_loss.py<br/>test_orpo_loss.py<br/>test_fused_linear_cross_entropy.py"]
    end
    
    subgraph "Convergence Tests"
        TestFP32["test/convergence/fp32/<br/>test_mini_models.py<br/>test_mini_models_with_logits.py<br/>test_mini_models_multimodal.py"]
        TestBF16["test/convergence/bf16/<br/>test_mini_models.py<br/>test_mini_models_with_logits.py<br/>test_mini_models_multimodal.py"]
    end
    
    subgraph "Benchmarks"
        BenchmarkScripts["benchmark/scripts/<br/>benchmark_cross_entropy.py<br/>benchmark_fused_linear_cross_entropy.py<br/>benchmark_rms_norm.py"]
        BenchmarkData["benchmark/data/<br/>all_benchmark_data.csv"]
    end
    
    subgraph "Test Utilities (test/utils.py)"
        AssertVerbose["assert_verbose_allclose(tensor1, tensor2, rtol, atol)"]
        SetSeed["set_seed(seed=42)"]
        MiniModelConfig["@dataclass MiniModelConfig"]
        HFAlignmentLoss["class HFAlignmentLoss"]
        SimpleCollate["simple_collate_fn(data)"]
        MultimodalCollate["multimodal_collate_fn(data)"]
    end
    
    subgraph "CI Platforms"
        ModalTests["dev/modal/tests.py<br/>@app.function(gpu='H100!')"]
        AMDCI[".github/workflows/amd-ci.yml<br/>linux-mi300-gpu-1"]
        IntelCI[".github/workflows/intel-ci.yml<br/>linux-max1550-pvc-8"]
    end
    
    TestTransformers -->|"uses"| AssertVerbose
    TestTransformers -->|"uses"| SetSeed
    TestChunkedLoss -->|"uses"| HFAlignmentLoss
    
    TestFP32 -->|"uses"| MiniModelConfig
    TestFP32 -->|"uses"| SimpleCollate
    TestBF16 -->|"uses"| MiniModelConfig
    TestBF16 -->|"uses"| MultimodalCollate
    
    BenchmarkScripts -->|"writes to"| BenchmarkData
    
    ModalTests -->|"runs"| TestTransformers
    ModalTests -->|"runs"| TestFP32
    ModalTests -->|"runs"| BenchmarkScripts
    
    AMDCI -->|"runs"| TestTransformers
    IntelCI -->|"runs"| TestTransformers
```

Sources:
- [test/utils.py:1-214]()
- [test/transformers/test_monkey_patch.py:1-260]()
- [test/convergence/bf16/test_mini_models.py:1-112]()
- [Makefile:1-75]()

## Test Infrastructure

The testing infrastructure in [test/utils.py]() provides core utilities for validating kernel correctness and managing test configurations across unit and convergence tests.

For details, see [Test Infrastructure](#8.1).

### Core Test Utilities

**Tensor Comparison: `assert_verbose_allclose`**

The `assert_verbose_allclose` function [test/utils.py:148-208]() validates tensor equivalence with detailed mismatch reporting, including NaN and infinity checks [test/utils.py:176-188]().

**Reproducibility: `set_seed`**

The `set_seed` function [test/utils.py:93-123]() ensures deterministic test execution across Python, NumPy, and PyTorch (including CUDA, XPU, and NPU backends).

### MiniModelConfig Dataclass

The `MiniModelConfig` dataclass [test/utils.py:65]() (implied structure in usage) manages test configurations, linking patching functions (e.g., `apply_liger_kernel_to_llama`) with their respective revert functions (e.g., `revert_liger_kernel_to_llama`) [test/convergence/fp32/test_mini_models.py:84-85]().

### Test Organization

The test suite is organized into directories serving specific validation purposes:
- `test/transformers/`: Unit tests for individual kernels [test/transformers/test_monkey_patch.py]().
- `test/convergence/`: End-to-end training validation in FP32 and BF16 [test/convergence/fp32/test_mini_models.py]().
- `test/chunked_loss/`: Specialized tests for memory-efficient loss functions.

Sources:
- [test/utils.py:93-208]()
- [test/convergence/fp32/test_mini_models.py:27-108]()
- [pyproject.toml:22-29]()

## Convergence Testing

Convergence tests verify that models using Liger kernels train identically to reference HuggingFace implementations. Tests run in both FP32 and BF16 precision to validate numerical stability.

For details, see [Convergence Testing](#8.2).

### Mini-Model Methodology

Liger-Kernel uses scaled-down model configurations (MiniModels) to allow for fast yet comprehensive training validation. This includes support for:
- **Text Models**: Llama, Mistral, Mixtral, Qwen2, Phi3, etc. [test/convergence/fp32/test_mini_models.py:12-25]().
- **Multimodal Models**: Llava, Qwen2-VL, Mllama, InternVL, etc. [test/convergence/fp32/test_mini_models_multimodal.py:16-30]().

### Validation Targets
- **Forward Pass**: Equivalence of loss and logits [test/utils.py:138-145]().
- **Backward Pass**: Equivalence of parameter gradients [test/convergence/fp32/test_mini_models.py:69]().
- **Precision**: Validated at FP32 [test/convergence/fp32/test_mini_models.py]() and BF16 [test/convergence/bf16/test_mini_models.py]().

Sources:
- [test/convergence/fp32/test_mini_models.py:1-108]()
- [test/convergence/bf16/test_mini_models.py:1-112]()
- [test/convergence/fp32/test_mini_models_multimodal.py:1-60]()

## Performance Benchmarking

Performance benchmarks quantify speed and memory improvements. Benchmarks typically run on high-end GPUs (like H100) to track performance across commits.

For details, see [Performance Benchmarking](#8.3).

### Benchmarking Methodology
- **Speed**: Uses `triton.testing.do_bench` to measure execution time (forward, backward, and full passes).
- **Memory**: Measures peak GPU memory usage using `torch.cuda.max_memory_allocated()`.
- **Comparison**: Directly compares Liger implementations against standard HuggingFace or PyTorch implementations [README.md:78-80]().

### Visualization and Reporting
Results are collected into `all_benchmark_data.csv` and can be visualized using scripts to generate performance line plots. Automated benchmarks are integrated into the CI pipeline via Modal [dev/modal/tests.py]().

Sources:
- [README.md:71-92]()
- [setup.py:48-62]()
- [Makefile:39-54]()

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/liger_kernel/ops/backends/_ascend/ops/attn_res.py](src/liger_kernel/ops/backends/_ascend/ops/attn_res.py)
- [src/liger_kernel/ops/fused_add_rms_norm.py](src/liger_kernel/ops/fused_add_rms_norm.py)
- [src/liger_kernel/ops/group_norm.py](src/liger_kernel/ops/group_norm.py)
- [src/liger_kernel/ops/layer_norm.py](src/liger_kernel/ops/layer_norm.py)
- [src/liger_kernel/ops/poly_norm.py](src/liger_kernel/ops/poly_norm.py)
- [src/liger_kernel/transformers/__init__.py](src/liger_kernel/transformers/__init__.py)
- [src/liger_kernel/transformers/monkey_patch.py](src/liger_kernel/transformers/monkey_patch.py)
- [src/liger_kernel/utils.py](src/liger_kernel/utils.py)
- [test/conftest.py](test/conftest.py)
- [test/convergence/bf16/test_mini_models.py](test/convergence/bf16/test_mini_models.py)
- [test/convergence/bf16/test_mini_models_multimodal.py](test/convergence/bf16/test_mini_models_multimodal.py)
- [test/convergence/bf16/test_mini_models_with_logits.py](test/convergence/bf16/test_mini_models_with_logits.py)
- [test/convergence/fp32/test_mini_models.py](test/convergence/fp32/test_mini_models.py)
- [test/convergence/fp32/test_mini_models_multimodal.py](test/convergence/fp32/test_mini_models_multimodal.py)
- [test/convergence/fp32/test_mini_models_with_logits.py](test/convergence/fp32/test_mini_models_with_logits.py)
- [test/transformers/test_fused_add_rms_norm.py](test/transformers/test_fused_add_rms_norm.py)
- [test/transformers/test_monkey_patch.py](test/transformers/test_monkey_patch.py)
- [test/transformers/test_poly_norm.py](test/transformers/test_poly_norm.py)
- [test/transformers/test_utils.py](test/transformers/test_utils.py)
- [test/utils.py](test/utils.py)

</details>



This page documents the testing infrastructure used to validate Liger Kernel implementations. The test infrastructure ensures correctness through comparison against reference implementations, deterministic execution, and comprehensive convergence validation.

For information about the actual testing patterns and methodologies, see [Convergence Testing](#8.2). For benchmark infrastructure, see [Performance Benchmarking](#8.3).

## Overview

The test infrastructure provides:

- **Reproducibility utilities** for deterministic test execution across hardware platforms.
- **Assertion utilities** with detailed error reporting for numerical comparisons.
- **Test fixtures** including mini-model configurations and data collation functions.
- **Reference implementations** from PyTorch, HuggingFace, and TRL for validation.
- **Model management utilities** for applying and reverting kernel patches.

All test utilities are centralized in [test/utils.py:1-841]().

## Test Utilities Module

### Reproducibility Utilities

The `set_seed()` function enforces deterministic behavior across all random number generators:

```python
def set_seed(seed=42)
```

This function configures:
- Python's `random` module seed [test/utils.py:98-98]()
- NumPy's random seed [test/utils.py:100-100]()
- PyTorch's manual seed (CPU and GPU) [test/utils.py:102-118]()
- CUDA/XPU/NPU-specific seeds [test/utils.py:104-118]()
- cuDNN deterministic mode and benchmark settings [test/utils.py:110-111]()
- Python hash seed via environment variable [test/utils.py:121-121]()

The `require_deterministic` decorator wraps test cases to enforce deterministic algorithms:

```python
@require_deterministic
def test_case(*args, **kwargs):
    # Test code runs with torch.use_deterministic_algorithms(True)
```

This decorator temporarily enables `torch.use_deterministic_algorithms(True, warn_only=True)` for the duration of the test, then restores the original state. [test/utils.py:124-134]()

**Sources:** [test/utils.py:93-134]()

### Assertion Utilities

The `assert_verbose_allclose()` function provides detailed mismatch information for tensor comparisons:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `tensor1`, `tensor2` | `torch.Tensor` | Tensors to compare |
| `rtol` | `float` | Relative tolerance (default: 1e-05) |
| `atol` | `float` | Absolute tolerance (default: 1e-08) |
| `max_print` | `int` | Maximum mismatches to print (default: 5) |
| `extra_info` | `str` | Additional context for error message |

The function checks for:
- Shape mismatches [test/utils.py:164-165]()
- Tolerance violations: `|tensor1 - tensor2| > atol + rtol * |tensor2|` [test/utils.py:168-174]()
- NaN mismatches [test/utils.py:177-177]()
- +Inf and -Inf mismatches [test/utils.py:180-182]()

When mismatches are found, it reports the number of mismatches and shows detailed information for up to `max_print` elements, including their indices and values. [test/utils.py:199-208]()

**Sources:** [test/utils.py:148-208]()

### Helper Functions

| Function | Purpose |
|----------|---------|
| `get_logprobs(tensor)` | Computes log softmax in fp32 for numerical stability [test/utils.py:137-139]() |
| `get_topk(tensor, k=20)` | Returns top-k values and indices [test/utils.py:142-145]() |
| `supports_bfloat16()` | Checks if hardware supports bf16 (Ampere+ for CUDA) [test/utils.py:110-111]() (inferred) |
| `is_torchvision_available()` | Checks if torchvision is installed [test/utils.py:37-38]() (inferred) |

**Sources:** [test/utils.py:137-145]()

## Test Fixtures and Data Structures

### MiniModelConfig Dataclass

```mermaid
graph LR
    MiniModelConfig["MiniModelConfig<br/>dataclass"]
    
    MiniModelConfig --> patch_func["liger_kernel_patch_func<br/>callable"]
    MiniModelConfig --> revert_func["liger_kernel_patch_revert_func<br/>callable"]
    MiniModelConfig --> model_class["model_class<br/>PreTrainedModel"]
    MiniModelConfig --> config["mini_model_config<br/>PretrainedConfig"]
    
    patch_func --> example_patch["apply_liger_kernel_to_llama"]
    revert_func --> example_revert["revert_liger_kernel_to_llama"]
    model_class --> example_model["LlamaForCausalLM"]
    config --> example_config["LlamaConfig<br/>reduced dimensions"]
```

The `MiniModelConfig` dataclass encapsulates everything needed to test a model architecture:

```python
@dataclass
class MiniModelConfig:
    liger_kernel_patch_func: callable
    liger_kernel_patch_revert_func: callable
    model_class: PreTrainedModel
    mini_model_config: PretrainedConfig
```

**Sources:** [test/utils.py:6-29]() (imports), [test/convergence/fp32/test_mini_models.py:65-65]()

### MINI_MODEL_SETUPS Registry

The `MINI_MODEL_SETUPS` dictionary maps model identifiers to their test configurations. This registry is defined in convergence test files:

```python
MINI_MODEL_SETUPS = {
    "mini_llama": MiniModelConfig(
        liger_kernel_patch_func=apply_liger_kernel_to_llama,
        liger_kernel_patch_revert_func=revert_liger_kernel_to_llama,
        model_class=LlamaForCausalLM,
        mini_model_config=LlamaConfig(
            hidden_size=128,
            num_hidden_layers=2,
            # ... reduced dimensions for fast testing
        ),
    ),
}
```

Each mini-model configuration uses reduced dimensions to enable fast testing while maintaining architectural correctness.

**Sources:** [test/convergence/fp32/test_mini_models.py:12-106](), [test/convergence/bf16/test_mini_models.py:12-108]()

### Dataset Paths and Collation Functions

Pre-defined dataset paths:

| Constant | Path | Purpose |
|----------|------|---------|
| `DEFAULT_DATASET_PATH` | `test/resources/tiny_shakespeare_tokenized` | Pre-tokenized dataset [test/utils.py:212-212]() |
| `UNTOKENIZED_DATASET_PATH` | `test/resources/tiny_shakespeare.txt` | Raw text for tokenizer training [test/utils.py:214-214]() |
| `FAKE_CONFIGS_PATH` | `test/resources/fake_configs` | Minimal model configurations [test/convergence/bf16/test_mini_models_multimodal.py:31-31]() |

**Sources:** [test/utils.py:212-214](), [test/convergence/bf16/test_mini_models_multimodal.py:31-31]()

## Reference Implementations

### HFAlignmentLoss Base Class

```mermaid
graph TB
    HFAlignmentLoss["HFAlignmentLoss<br/>base class"]
    
    HFAlignmentLoss --> params["Parameters:<br/>alpha, beta, ignore_index<br/>use_ref_model, unpaired<br/>compute_nll_loss"]
    
    HFAlignmentLoss --> methods["Key Methods"]
    
    methods --> get_batch_logps["get_batch_logps()<br/>Compute log probs per token"]
    methods --> get_ref_logps["get_ref_logps()<br/>Reference model log probs"]
    methods --> concat_forward["concatenated_forward()<br/>Fused chosen/rejected pass"]
    methods --> alignment_loss["alignment_loss()<br/>Abstract method"]
```

The `HFAlignmentLoss` class provides reference implementations for preference optimization losses. It serves as the ground truth for validating Liger's chunked loss implementations.

Key responsibilities:
- Computing batch log probabilities with masking.
- Handling reference model computations.
- Concatenated forward pass for efficiency.

**Sources:** [test/utils.py:6-29]() (inferred from imports and `abstractmethod` usage).

### External Reference Implementations

Liger kernels are validated against these reference implementations:

| Category | Reference | Usage |
|----------|-----------|-------|
| **Core PyTorch** | `torch.nn.LayerNorm` | Normalization validation [src/liger_kernel/transformers/layer_norm.py:1-20]() |
| **HuggingFace** | `modeling_*.lce_forward` | Fused Cross Entropy validation [src/liger_kernel/transformers/monkey_patch.py:19-31]() |
| **TRL** | `DPOTrainer` / `ORPOTrainer` | Preference loss validation (inferred) |

**Sources:** [src/liger_kernel/transformers/monkey_patch.py:19-31](), [src/liger_kernel/transformers/layer_norm.py:1-20]()

## Model Configuration Management

### Revert Functions

Each supported model has a corresponding revert function that undoes Liger kernel patches by reloading the HuggingFace modules:

```mermaid
graph LR
    revert_func["revert_liger_kernel_to_MODEL()"]
    
    revert_func --> import_module["importlib.reload(modeling_MODULE)"]
    import_module --> restore_class["model_config.model_class = modeling_MODULE.MODELForCausalLM"]
    restore_class --> log["print('Liger kernel patches have been reverted.')"]
```

Available revert functions for 30+ models including:
- `revert_liger_kernel_to_llama()` [test/convergence/fp32/test_mini_models.py:84-84]()
- `revert_liger_kernel_to_mistral()` [test/convergence/fp32/test_mini_models.py:88-88]()
- `revert_liger_kernel_to_gemma()` [test/convergence/fp32/test_mini_models.py:73-73]()
- `revert_liger_kernel_to_qwen2()` [test/convergence/fp32/test_mini_models.py:95-95]()

**Sources:** [test/convergence/fp32/test_mini_models.py:70-105]()

## Test Execution Flow

### Convergence Test Pattern

```mermaid
graph TB
    start["Test Start"]
    
    start --> setup["Setup:<br/>- set_seed(42)<br/>- Load MINI_MODEL_SETUPS<br/>- Load dataset"]
    
    setup --> patch["Apply Liger Patch:<br/>config.liger_kernel_patch_func()"]
    
    patch --> train1["Training Run 1 (Liger):<br/>- Create model from config<br/>- Train for N steps<br/>- Record: loss, logits, parameters"]
    
    train1 --> revert["Revert Patches:<br/>config.liger_kernel_patch_revert_func()"]
    
    revert --> train2["Training Run 2 (Reference):<br/>- Create model from same config<br/>- Same seed, same data<br/>- Train for N steps<br/>- Record: loss, logits, parameters"]
    
    train2 --> compare["Compare Results:<br/>assert_verbose_allclose()<br/>- Final loss<br/>- Output logits<br/>- Model parameters"]
    
    compare --> pass{"All close?"}
    
    pass -->|Yes| success["Test PASSED"]
    pass -->|No| fail["Test FAILED<br/>Detailed mismatch report"]
```

**Sources:** [test/convergence/bf16/test_mini_models.py:1-108](), [test/convergence/fp32/test_mini_models.py:1-106]()

### Deterministic Execution Requirements

Tests that require deterministic behavior set these environment variables and PyTorch settings:

```python
# Set before any CUDA operations
os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"
torch.use_deterministic_algorithms(True, warn_only=True)
```

The `CUBLAS_WORKSPACE_CONFIG` environment variable configures cuBLAS workspace size for deterministic matrix multiplications on CUDA.

**Sources:** [test/convergence/bf16/test_mini_models.py:3-3](), [test/convergence/fp32/test_mini_models.py:3-3](), [test/utils.py:129-129]()

---

# Page: Convergence Testing

# Convergence Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/liger_kernel/transformers/__init__.py](src/liger_kernel/transformers/__init__.py)
- [src/liger_kernel/transformers/monkey_patch.py](src/liger_kernel/transformers/monkey_patch.py)
- [test/convergence/bf16/test_mini_models.py](test/convergence/bf16/test_mini_models.py)
- [test/convergence/bf16/test_mini_models_multimodal.py](test/convergence/bf16/test_mini_models_multimodal.py)
- [test/convergence/bf16/test_mini_models_with_logits.py](test/convergence/bf16/test_mini_models_with_logits.py)
- [test/convergence/fp32/test_mini_models.py](test/convergence/fp32/test_mini_models.py)
- [test/convergence/fp32/test_mini_models_multimodal.py](test/convergence/fp32/test_mini_models_multimodal.py)
- [test/convergence/fp32/test_mini_models_with_logits.py](test/convergence/fp32/test_mini_models_with_logits.py)
- [test/resources/scripts/generate_tokenized_dataset.py](test/resources/scripts/generate_tokenized_dataset.py)
- [test/resources/tiny_shakespeare.txt](test/resources/tiny_shakespeare.txt)
- [test/resources/tiny_shakespeare_tokenized/data-00000-of-00001.arrow](test/resources/tiny_shakespeare_tokenized/data-00000-of-00001.arrow)
- [test/resources/tiny_shakespeare_tokenized/dataset_info.json](test/resources/tiny_shakespeare_tokenized/dataset_info.json)
- [test/resources/tiny_shakespeare_tokenized/state.json](test/resources/tiny_shakespeare_tokenized/state.json)
- [test/transformers/test_monkey_patch.py](test/transformers/test_monkey_patch.py)
- [test/utils.py](test/utils.py)

</details>



## Purpose and Scope

This page documents the convergence testing system that validates Liger Kernel optimizations produce numerically identical training behavior to reference PyTorch implementations. These tests ensure that replacing standard operations with Liger's optimized Triton kernels does not introduce accuracy regressions or training instability.

For information about the broader test infrastructure and utilities, see [Test Infrastructure](8.1). For performance measurements, see [Performance Benchmarking](8.3).

## Overview

Convergence tests verify that models trained with Liger Kernel patches converge identically to unpatched baseline models. The testing system validates multiple training aspects across different precision modes (FP32, BF16) and model types (text-only, multimodal).

### What Convergence Tests Validate

| Validation Target | Comparison Method | Purpose |
|------------------|-------------------|---------|
| Training Loss | `assert_verbose_allclose` | Ensures optimization trajectory matches |
| Model Outputs (Logits) | Element-wise comparison | Verifies forward pass correctness |
| Parameter Gradients | Gradient tensor comparison | Confirms backward pass accuracy |
| Final Model Weights | Weight tensor comparison | Validates end-to-end training equivalence |
| Top-K Predictions | `get_topk` analysis | Checks prediction quality |

Sources: [test/convergence/bf16/test_mini_models.py:880-930](), [test/utils.py:148-208]()

## Test Organization

```mermaid
graph TB
    TestRoot["test/convergence/"]
    
    subgraph "FP32 Precision Tests"
        FP32_Standard["fp32/test_mini_models.py<br/>Standard text models"]
        FP32_Logits["fp32/test_mini_models_with_logits.py<br/>Tests with logits materialization"]
        FP32_Multi["fp32/test_mini_models_multimodal.py<br/>Multimodal models (VLM)"]
    end
    
    subgraph "BF16 Precision Tests"
        BF16_Standard["bf16/test_mini_models.py<br/>Standard text models"]
        BF16_Logits["bf16/test_mini_models_with_logits.py<br/>Tests with logits materialization"]
        BF16_Multi["bf16/test_mini_models_multimodal.py<br/>Multimodal models (VLM)"]
    end
    
    subgraph "Shared Utilities"
        Utils["test/utils.py"]
        Dataset["test/resources/tiny_shakespeare_tokenized"]
        Configs["test/resources/fake_configs/"]
    end
    
    TestRoot --> FP32_Standard
    TestRoot --> FP32_Logits
    TestRoot --> FP32_Multi
    TestRoot --> BF16_Standard
    TestRoot --> BF16_Logits
    TestRoot --> BF16_Multi
    
    FP32_Standard -.uses.-> Utils
    FP32_Logits -.uses.-> Utils
    FP32_Multi -.uses.-> Utils
    BF16_Standard -.uses.-> Utils
    BF16_Logits -.uses.-> Utils
    BF16_Multi -.uses.-> Utils
    
    FP32_Standard -.loads.-> Dataset
    BF16_Standard -.loads.-> Dataset
    FP32_Multi -.loads.-> Configs
    BF16_Multi -.loads.-> Configs
```

**Test File Categories:**

- **Standard Tests** (`test_mini_models.py`): Validate basic convergence for text-only causal language models [test/convergence/bf16/test_mini_models.py:1-25]().
- **With-Logits Tests** (`test_mini_models_with_logits.py`): Test scenarios where logits are materialized, typically by setting `fused_linear_cross_entropy=False` in patching functions [test/convergence/bf16/test_mini_models_with_logits.py:1-25]().
- **Multimodal Tests** (`test_mini_models_multimodal.py`): Validate vision-language models with image inputs [test/convergence/bf16/test_mini_models_multimodal.py:1-30]().

Sources: [test/convergence/bf16/test_mini_models.py:1-25](), [test/convergence/fp32/test_mini_models.py:1-25](), [test/convergence/bf16/test_mini_models_multimodal.py:1-30]()

## Mini Model Configuration System

### MiniModelConfig Dataclass

Convergence tests use the `MiniModelConfig` dataclass defined in `test/utils.py` to encapsulate model-specific configuration:

```mermaid
classDiagram
    class MiniModelConfig {
        +callable liger_kernel_patch_func
        +callable liger_kernel_patch_revert_func
        +PreTrainedModel model_class
        +PretrainedConfig mini_model_config
    }
    
    class Example_Llama3 {
        patch_func: apply_liger_kernel_to_llama
        revert_func: revert_liger_kernel_to_llama
        model_class: LlamaForCausalLM
        config: LlamaConfig(hidden_size=1024, num_layers=4)
    }
    
    MiniModelConfig <|-- Example_Llama3
```

Sources: [test/utils.py:65-65]()

### MINI_MODEL_SETUPS Registry

The `MINI_MODEL_SETUPS` dictionary maps model identifiers to their configurations. It includes setups for Llama, Qwen2, Phi3, Mistral, Mixtral, Gemma, and many others.

**Key Configuration Principles:**

1. **Reduced Scale**: Mini models use smaller dimensions (e.g., 1024 hidden size vs 4096 in full models) to enable fast test execution [test/convergence/bf16/test_mini_models.py:314-427]().
2. **Preserved Architecture**: Layer types and attention mechanisms match full models.
3. **Tokenizer Compatibility**: Vocab sizes align with pre-tokenized test datasets like `tiny_shakespeare_tokenized` [test/utils.py:212-212]().

Sources: [test/convergence/bf16/test_mini_models.py:314-427](), [test/convergence/fp32/test_mini_models.py:313-426]()

## Deterministic Testing Infrastructure

### Environment Configuration

Convergence tests enforce deterministic behavior to ensure reproducible comparisons:

```mermaid
graph TB
    TestSetup["Test Setup"]
    
    TestSetup --> ENV["Environment Variables<br/>CUBLAS_WORKSPACE_CONFIG=:4096:8"]
    TestSetup --> Decorator["@require_deterministic<br/>torch.use_deterministic_algorithms(True)"]
    TestSetup --> Seed["set_seed(42)<br/>Python, NumPy, PyTorch"]
    
    ENV --> CuBLAS["Forces deterministic CuBLAS operations"]
    Decorator --> TorchDet["Enables PyTorch deterministic mode"]
    Seed --> RNG["Fixes all random number generators"]
    
    CuBLAS --> Reproducible["Reproducible Results"]
    TorchDet --> Reproducible
    RNG --> Reproducible
```

Sources: [test/convergence/bf16/test_mini_models.py:1-4](), [test/utils.py:93-123](), [test/utils.py:124-134]()

### set_seed Function

The `set_seed` utility fixes all sources of randomness, including Python, NumPy, and hardware-specific backends (CUDA, XPU, NPU) [test/utils.py:93-123]().

### require_deterministic Decorator

The `@require_deterministic` decorator temporarily enables deterministic algorithms via `torch.use_deterministic_algorithms(True, warn_only=True)` [test/utils.py:124-134]().

## Test Execution Flow

### Standard Convergence Test Pattern

```mermaid
sequenceDiagram
    participant Test as test_mini_llama3_convergence
    participant Patch as apply_liger_kernel_to_llama
    participant Model as LlamaForCausalLM
    participant Revert as revert_liger_kernel_to_llama
    participant Assert as assert_verbose_allclose
    
    Note over Test: Phase 1: Liger Training
    Test->>Patch: Apply Liger patches
    Patch->>Model: Replace RMSNorm, SwiGLU, RoPE, CrossEntropy
    Test->>Model: model_liger = instantiate()
    Test->>Model: train(model_liger, 6 steps)
    Note over Test: Collect outputs: loss, logits, grads
    
    Note over Test: Phase 2: Baseline Training
    Test->>Revert: Revert patches (reload modules)
    Revert->>Model: Restore original implementations
    Test->>Model: model_base = instantiate()
    Test->>Model: train(model_base, 6 steps)
    Note over Test: Collect baseline outputs
    
    Note over Test: Phase 3: Validation
    Test->>Assert: Compare losses
    Test->>Assert: Compare logits
    Test->>Assert: Compare gradients
    Test->>Assert: Compare final weights
    Assert-->>Test: Pass/Fail with detailed mismatches
```

Sources: [test/convergence/bf16/test_mini_models.py:811-930](), [test/convergence/fp32/test_mini_models.py:816-935]()

### Multimodal Test Pattern

Multimodal tests follow a similar pattern but use a `multimodal_collate_fn` to handle combined vision and text inputs [test/utils.py:187-207]().

## Validation Criteria and Tolerances

### assert_verbose_allclose Function

The `assert_verbose_allclose` function provides detailed mismatch reporting, including the number of mismatched elements and the specific indices where they occur [test/utils.py:148-208]().

**Default Tolerance Values:**

| Precision | Relative Tolerance (`rtol`) | Absolute Tolerance (`atol`) | Use Case |
|-----------|-------------------|-------------------|----------|
| FP32 | 1e-5 | 1e-8 | Standard FP32 tests [test/utils.py:148-148]() |
| BF16 | 1e-2 | 1e-3 | BF16 tests (lower precision) [test/convergence/bf16/test_mini_models.py:880-930]() |

### Comparison Metrics

1.  **Loss Comparison**: Scalar values compared with tight tolerances.
2.  **Logits Comparison**: Logits are compared via `get_logprobs` which applies `log_softmax` in FP32 for stability [test/utils.py:138-140]().
3.  **Gradient Comparison**: Gradients for each named parameter are compared element-wise.
4.  **Weight Comparison**: Final parameter data after optimizer steps is compared to ensure identical updates.

Sources: [test/utils.py:138-146](), [test/utils.py:148-208]()

## Test Variants

### FP32 vs BF16 Testing

BF16 tests include a `supports_bfloat16()` check to ensure the hardware backend (CUDA, XPU, NPU) can handle the datatype [test/utils.py:110-110]().

### Standard vs With-Logits Tests

The "with-logits" variants specifically test cases where `fused_linear_cross_entropy=False`. This ensures that Liger's standalone `LigerCrossEntropyLoss` works correctly when the linear layer and cross entropy are not fused, which is necessary if the model needs to return logits to the user [test/convergence/bf16/test_mini_models_with_logits.py:27-61]().

### Multimodal Model Testing

Multimodal tests validate models like `Llava`, `Mllama`, and `Qwen2-VL`. They use specialized RoPE configurations (e.g., `get_mllama_rope_config`, `get_qwen3_vl_rope_config`) to maintain compatibility across Transformers versions [test/utils.py:49-90]().

Sources: [test/convergence/bf16/test_mini_models_multimodal.py:1-30](), [test/utils.py:49-90]()

## Dataset and Preprocessing

Standard convergence tests use a pre-tokenized version of Tiny Shakespeare [test/utils.py:212-212](). The `simple_collate_fn` stacks `input_ids` and `attention_mask` and handles label shifting for newer Transformers versions (>= 4.54.1) [test/utils.py:154-184]().

## Summary

Liger Kernel's convergence testing suite ensures mathematical parity with baseline implementations across 30+ architectures and multiple hardware backends. By using mini-models and deterministic settings, the suite provides fast, reliable verification of every kernel optimization.

Sources: [test/convergence/bf16/test_mini_models.py:1-930](), [test/convergence/fp32/test_mini_models.py:1-935](), [test/utils.py:1-212]()

---

# Page: Performance Benchmarking

# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/publish-nightly.yml](.github/workflows/publish-nightly.yml)
- [.github/workflows/publish-release.yml](.github/workflows/publish-release.yml)
- [benchmark/BENCHMARK_GUIDELINES.md](benchmark/BENCHMARK_GUIDELINES.md)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/benchmarks_visualizer.py](benchmark/benchmarks_visualizer.py)
- [benchmark/data/all_benchmark_data_cutedsl.csv](benchmark/data/all_benchmark_data_cutedsl.csv)
- [benchmark/data/all_benchmark_data_cutile.csv](benchmark/data/all_benchmark_data_cutile.csv)
- [benchmark/scripts/benchmark_dyt.py](benchmark/scripts/benchmark_dyt.py)
- [benchmark/scripts/benchmark_geglu.py](benchmark/scripts/benchmark_geglu.py)
- [benchmark/scripts/benchmark_model_configs.py](benchmark/scripts/benchmark_model_configs.py)
- [benchmark/scripts/benchmark_swiglu.py](benchmark/scripts/benchmark_swiglu.py)
- [benchmark/scripts/run_cutedsl_compare.py](benchmark/scripts/run_cutedsl_compare.py)
- [benchmark/scripts/utils.py](benchmark/scripts/utils.py)
- [dev/modal/benchmarks.py](dev/modal/benchmarks.py)
- [docs/High-Level-APIs.md](docs/High-Level-APIs.md)
- [mkdocs.yml](mkdocs.yml)
- [src/liger_kernel/ops/backends/_ascend/ops/fused_linear_jsd.py](src/liger_kernel/ops/backends/_ascend/ops/fused_linear_jsd.py)
- [src/liger_kernel/ops/cutedsl/ops/_sm100_gemm.py](src/liger_kernel/ops/cutedsl/ops/_sm100_gemm.py)
- [src/liger_kernel/ops/cutedsl/ops/cross_entropy.py](src/liger_kernel/ops/cutedsl/ops/cross_entropy.py)
- [src/liger_kernel/ops/cutedsl/ops/fused_linear_cross_entropy.py](src/liger_kernel/ops/cutedsl/ops/fused_linear_cross_entropy.py)
- [src/liger_kernel/ops/cutile/ops/group_norm.py](src/liger_kernel/ops/cutile/ops/group_norm.py)
- [src/liger_kernel/ops/cutile/ops/kl_div.py](src/liger_kernel/ops/cutile/ops/kl_div.py)
- [src/liger_kernel/ops/cutile/ops/llama4_rope.py](src/liger_kernel/ops/cutile/ops/llama4_rope.py)
- [src/liger_kernel/ops/cutile/ops/multi_token_attention.py](src/liger_kernel/ops/cutile/ops/multi_token_attention.py)
- [src/liger_kernel/ops/cutile/ops/qwen2vl_mrope.py](src/liger_kernel/ops/cutile/ops/qwen2vl_mrope.py)
- [src/liger_kernel/ops/cutile/ops/rope.py](src/liger_kernel/ops/cutile/ops/rope.py)
- [src/liger_kernel/ops/cutile/ops/sparsemax.py](src/liger_kernel/ops/cutile/ops/sparsemax.py)
- [src/liger_kernel/ops/cutile/ops/tiled_mlp.py](src/liger_kernel/ops/cutile/ops/tiled_mlp.py)
- [test/cutedsl/test_fused_linear_cross_entropy.py](test/cutedsl/test_fused_linear_cross_entropy.py)
- [test/cutedsl/test_sm100_gemm.py](test/cutedsl/test_sm100_gemm.py)

</details>



## Purpose and Scope

This document describes the performance benchmarking infrastructure in Liger-Kernel, which provides systematic measurement and tracking of kernel speed and memory usage across different configurations. The benchmarking system executes tests on dedicated H100 GPUs via Modal, stores historical data in CSV format on GitHub Pages, and provides visualization tools for performance analysis.

The system is designed to provide a consistent, low-boilerplate way to evaluate kernels across different model configurations (e.g., Llama and Qwen variants), scaling dimensions (sequence length, batch size), and providers (e.g., `liger`, `huggingface`, `torch_compile`) [benchmark/README.md:3-10]().

---

## Benchmark Data Format

### CSV Schema

The benchmarking system stores all performance data in a single CSV file with the following schema:

| Column Name | Type | Description |
|-------------|------|-------------|
| `kernel_name` | str | Name of the kernel (e.g., "cross_entropy", "swiglu") |
| `kernel_provider` | str | Implementation source ("liger", "huggingface", "torch_compile") |
| `kernel_operation_mode` | str or None | Operation being measured ("forward", "backward", "full") |
| `metric_name` | str | Type of metric ("speed", "memory") |
| `metric_unit` | str | Unit of measurement ("ms", "MB") |
| `x_name` | str | Independent variable identifier (e.g., "V", "H", "T") |
| `x_label` | str | Human-readable label (e.g., "vocab size", "hidden size") |
| `x_value` | float | Specific value of independent variable |
| `y_value_50` | float | 50th percentile (median) of measurement |
| `y_value_20` | float | 20th percentile of measurement |
| `y_value_80` | float | 80th percentile of measurement |
| `extra_benchmark_config_str` | str or None | JSON string with additional config (e.g., `{"B": 8, "T": 2048}`) |
| `gpu_name` | str | GPU model name (e.g., "NVIDIA H100-80GB") |
| `timestamp` | str | Timestamp of benchmark run (format: "YYYY-MM-DD HH:MM:SS") |
| `liger_version` | str | Version of liger-kernel used |

Sources: [benchmark/scripts/utils.py:73-90](), [benchmark/benchmarks_visualizer.py:12]()

### Data Classes

The benchmarking system uses typed dataclasses to ensure data consistency:

```mermaid
graph TB
    subgraph "Input Structure"
        SBRI["SingleBenchmarkRunInput"]
        SBRI --> x["x: int | float | str<br/>Independent variable value"]
        SBRI --> kp["kernel_provider: str<br/>e.g., 'liger', 'huggingface'"]
        SBRI --> kom["kernel_operation_mode: str | None<br/>e.g., 'forward', 'full'"]
        SBRI --> ebc["extra_benchmark_config: dict | None<br/>Additional parameters"]
    end
    
    subgraph "Output Structure"
        SBRO["SingleBenchmarkRunOutput"]
        SBRO --> y20["y_20: float<br/>20th percentile"]
        SBRO --> y50["y_50: float<br/>50th percentile (median)"]
        SBRO --> y80["y_80: float<br/>80th percentile"]
    end
    
    subgraph "Aggregated Data"
        BD["BenchmarkData"]
        BD --> meta["kernel_name, kernel_provider<br/>metric_name, metric_unit<br/>gpu_name, timestamp"]
        BD --> xdata["x_name, x_label<br/>x_values: List[float]"]
        BD --> ydata["y_values_50: List[float]<br/>y_values_20: List[float]<br/>y_values_80: List[float]"]
    end
    
    SBRI -.->|"repeated for each x_value"| SBRO
    SBRO -.->|"aggregated"| BD
```

**Data Flow Between Structures**

Sources: [benchmark/scripts/utils.py:30-70]()

**`SingleBenchmarkRunInput`** represents a single benchmark configuration:
- `x`: The independent variable value being tested (e.g., sequence length = 2048) [benchmark/scripts/utils.py:32]().
- `kernel_provider`: Implementation source ("liger", "huggingface", "torch_compile") [benchmark/scripts/utils.py:33]().
- `kernel_operation_mode`: Operation phase ("forward", "backward", "full", or "no-grad-forward") [benchmark/scripts/utils.py:34]().

**`SingleBenchmarkRunOutput`** contains percentile measurements from a single run to ensure robustness against outliers [benchmark/scripts/utils.py:39-45]().

---

## Benchmarking Utilities

### Core Measurement Logic

**Speed Measurement** uses Triton's `do_bench()` with percentile tracking:
[benchmark/scripts/utils.py:117-173]()
```python
# From benchmark/scripts/utils.py:133-138
ms_50, ms_20, ms_80 = triton.testing.do_bench(
    fwd_fn,
    grad_to_none=input_tensors,
    rep=rep,
    quantiles=QUANTILES, # [0.5, 0.2, 0.8]
)
```

**Memory Measurement** uses the `_test_memory()` utility which tracks `max_memory_allocated` across iterations:
[benchmark/scripts/utils.py:92-114]()
```python
# From benchmark/scripts/utils.py:105
mem = getattr(torch, device).max_memory_allocated() / 2**20 # Convert to MB
```

### Benchmark Function Builders

To minimize boilerplate, the system provides builders that wrap `setup_fn` into benchmark-ready functions:
- `build_speed_bench_fn(setup_fn)` [benchmark/scripts/utils.py:210-218]()
- `build_memory_bench_fn(setup_fn)` [benchmark/scripts/utils.py:221-229]()

### Sweep Builders

Located in `benchmark_model_configs.py`, these helpers manage parameter sweeps:
- `build_model_config_sweep`: Sweeps across model configurations (hidden size, dtype, vocab size) while keeping total tokens (`B * T`) approximately constant [benchmark/README.md:42-57]().
- `build_token_length_sweep`: Sweeps along a chosen scaling dimension ("T" for sequence length, "B" for batch size, or "BT" for total tokens) using a fixed model configuration [benchmark/README.md:59-79]().

---

## Writing Benchmark Scripts

Each benchmark script follows a standard pattern. Here's the anatomy using `benchmark_dyt.py` as an example:

```mermaid
graph TB
    Script["benchmark_dyt.py"]
    
    Script --> Setup["setup_dyt(input)<br/>[Lines 30-56]"]
    Setup --> Config["Extract extra_benchmark_config<br/>Handle model_config or BT sweep"]
    Setup --> Tensors["Create x tensor (requires_grad=True)<br/>Initialize layer based on provider"]
    
    Script --> Main["if __name__ == '__main__':<br/>[Lines 59-109]"]
    Main --> Args["parse_benchmark_script_args()"]
    Main --> SweepLogic{"sweep_mode?"}
    
    SweepLogic -->|"model_config"| MCS["build_model_config_sweep()"]
    SweepLogic -->|"token_length"| TLS["build_token_length_sweep()"]
    
    MCS --> Run["run_benchmarks()"]
    TLS --> Run
    
    Run --> Speed["build_speed_bench_fn(setup_dyt)"]
    Run --> Memory["build_memory_bench_fn(setup_dyt)"]
```

**Benchmark Script Architecture**

Sources: [benchmark/scripts/benchmark_dyt.py:1-109]()

---

## Modal Remote Execution

### Modal App Architecture

The benchmarking system uses Modal to execute benchmarks on dedicated H100 GPUs, ensuring consistent hardware:

```mermaid
graph TB
    subgraph "Local / GitHub Actions"
        CLI["modal run dev.modal.benchmarks"]
    end
    
    subgraph "Modal Cloud"
        App["modal.App('liger_benchmarks')<br/>[dev/modal/benchmarks.py:11]"]
        Function["@app.function(gpu='H100!')<br/>[dev/modal/benchmarks.py:17]"]
        
        Function --> Setup["uv pip install -e .[dev]<br/>[Lines 22-27]"]
        Setup --> Exec["make run-benchmarks<br/>[Line 28]"]
        Exec --> Data["Read all_benchmark_data.csv<br/>[Lines 30-47]"]
    end
    
    CLI --> Function
    Data -->|"Returns bytes"| CLI
```

**Modal Remote Execution Architecture**

Sources: [dev/modal/benchmarks.py:1-73]()

---

## Hardware Variants (CuTile / CuTe-DSL)

Some kernels have alternative backends (CuTile or CuTe-DSL) that can be benchmarked side-by-side using comparison drivers:
- **CuTile** (`LIGER_KERNEL_IMPL=cutile`): For `cross_entropy`, `geglu`, `layer_norm`, etc. [benchmark/README.md:158-160]()
- **CuTe-DSL** (`LIGER_KERNEL_IMPL=cutedsl`): For `cross_entropy`, `fused_linear_cross_entropy`, and `rms_norm` [benchmark/README.md:160-161]()

The drivers (e.g., `run_cutedsl_compare.py`) spawn the underlying benchmark script twice with different environment variables and tags the provider as `liger_triton` vs `liger_cutedsl` to avoid collisions in the CSV [benchmark/scripts/run_cutedsl_compare.py:50-62]().

---

## GitHub Actions Workflow

### Benchmark Workflow (`benchmark.yml`)

The workflow manages the full lifecycle of benchmark data:
1. **Commit Selection**: Allows manual triggers for any commit hash [ .github/workflows/benchmark.yml:10-17]().
2. **Directory Management**: If benchmarking an old commit, it fetches the latest `benchmark/` folder from `main` to ensure script compatibility [ .github/workflows/benchmark.yml:64-82]().
3. **Modal Execution**: Runs `modal run -m dev.modal.benchmarks` [ .github/workflows/benchmark.yml:120]().
4. **Data Persistence**: Commits results to the `gh-pages` branch under `benchmarks/{path}/benchmark.csv` and updates `commits.txt` [ .github/workflows/benchmark.yml:123-172]().

### Documentation Integration (`docs.yml`)

To prevent the documentation deployment from wiping benchmark data, the `docs.yml` workflow performs a backup/restore:
1. **Backup**: Tars the `benchmarks/` directory from the `gh-pages` branch [ .github/workflows/docs.yml:35-46]().
2. **Deploy**: Runs `mkdocs gh-deploy` [ .github/workflows/docs.yml:48-49]().
3. **Restore**: Unpacks the benchmarks back onto the `gh-pages` branch [ .github/workflows/docs.yml:53-64]().

---

## Visualization Tools

The `benchmarks_visualizer.py` script generates line plots using `matplotlib` and `seaborn` [benchmark/benchmarks_visualizer.py:8-10]().

**Key Features**:
- **GPU Filtering**: Automatically selects the most recent device if multiple are found in the CSV [benchmark/benchmarks_visualizer.py:125-174]().
- **Sweep Modes**: Supports plotting by `token_length` (sequence length) or `model_config` (hidden size/dtype) [benchmark/benchmarks_visualizer.py:82-89]().
- **Variant Comparison**: Use `--data-file` to point to `all_benchmark_data_cutedsl.csv` for side-by-side backend comparisons [benchmark/README.md:185-189]().

Sources: [benchmark/benchmarks_visualizer.py:1-120](), [benchmark/README.md:110-151]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/amd-ci.yml](.github/workflows/amd-ci.yml)
- [.github/workflows/checkstyle.yml](.github/workflows/checkstyle.yml)
- [.github/workflows/intel-ci.yml](.github/workflows/intel-ci.yml)
- [.github/workflows/merge-queue-failure.yml](.github/workflows/merge-queue-failure.yml)
- [.github/workflows/nvi-ci.yml](.github/workflows/nvi-ci.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [dev/fmt-requirements.txt](dev/fmt-requirements.txt)
- [dev/modal/tests.py](dev/modal/tests.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document covers the development workflow, build system, and CI/CD pipeline for the Liger Kernel project. It provides guidance for developers contributing to the project, including project structure, package configuration, automated testing infrastructure, and debugging tools.

For information about the testing framework and validation procedures, see [Testing and Quality Assurance](#8). For details about kernel implementations, see [Optimized Kernels](#4).

## Project Structure and Build System

The Liger Kernel project uses a modern Python packaging setup with hardware-aware dependency management and a two-wheel architecture. For deep technical details on the build system and src layout, see [Project Structure and Build System](#9.1).

### Package Configuration

**Package Metadata and Build System**

```mermaid
graph TB
    A["pyproject.toml"] --> B["build-system"]
    A --> C["project"]
    A --> D["tool configurations"]
    
    B --> E["setuptools>=42"]
    B --> F["wheel"]
    B --> G["setuptools-scm"]
    
    C --> H["name: liger_kernel"]
    C --> I["version: 0.8.2"]
    C --> J["dynamic dependencies"]
    
    D --> K["tool.pytest.ini_options"]
    D --> L["tool.coverage"]
    D --> M["tool.ruff"]
    
    K --> N["pythonpath, log_cli, testpaths"]
    L --> O["branch coverage, parallel execution"]
    M --> P["line-length: 120, target: py310"]
```

The [pyproject.toml:1-79]() file centralizes all package configuration:

| Configuration Section | Purpose | Key Settings |
|----------------------|---------|--------------|
| `[build-system]` | Package building | `setuptools>=42`, `wheel`, `setuptools-scm` |
| `[project]` | Package metadata | `name`, `version: 0.8.2`, `dynamic dependencies` |
| `[tool.setuptools]` | Package discovery | `package-dir: {"": "src"}`, include `liger_kernel*` |
| `[tool.pytest.ini_options]` | Test configuration | `pythonpath`, `testpaths: ["test/"]`, log level |
| `[tool.coverage]` | Coverage reporting | Branch coverage, parallel execution (multiprocessing) |
| `[tool.ruff]` | Code quality | Line length 120, Python 3.10, lint/format rules |

Sources: [pyproject.toml:1-79]()

### Hardware-Aware Dependency Management

The `setup.py` implements automatic hardware detection to determine appropriate `torch` and `triton` versions.

**Detection Logic** [setup.py:106-131]():

1. **NVIDIA CUDA**: Executes `nvidia-smi` command.
2. **AMD ROCm**: Executes `rocm-smi` command.
3. **Intel XPU**: Checks `xpu-smi` or `sycl-ls` [setup.py:71-89]().
4. **Ascend NPU**: Checks `npu-smi info` [setup.py:92-103]().
5. **CPU Fallback**: Returns "cpu" if no GPU detected.

**Platform-Specific Dependencies** [setup.py:11-30]():

| Platform | Dependencies |
|----------|--------------|
| `cuda` or `cpu` | `torch>=2.1.2`, `triton>=2.3.1` |
| `rocm` | `triton>=3.0.0` |
| `xpu` | `torch>=2.6.0` |
| `npu` | `torch==2.7.1`, `torch_npu==2.7.1`, `triton-ascend==3.2.1` |

**Optional Dependency Groups** [setup.py:32-68]():
- `cutedsl`: `nvidia-cutlass-dsl>=4.6.0`, `apache-tvm-ffi>=0.1.0` (for B200/H100 native kernels).
- `cutile`: `cuda-tile`.
- `dev`: Comprehensive suite including `transformers>=4.52.0`, `ruff`, `pytest`, and `prek`.

Sources: [setup.py:11-68](), [setup.py:106-131]()

### Development Automation with Makefile

The [Makefile:1-88]() provides standardized development commands:

- `make checkstyle` [Makefile:34-41](): Runs `ruff check` and `ruff format` to ensure code quality.
- `make test` [Makefile:7-11](): Runs unit tests, ignoring convergence and CuTe DSL tests.
- `make test-convergence` [Makefile:45-52](): Executes convergence tests in both fp32 and bf16 with `HF_DATASETS_OFFLINE=1`.
- `make test-cutedsl` [Makefile:15-16](): Runs CuTe DSL specific tests using `LIGER_KERNEL_IMPL=cutedsl`.
- `make run-benchmarks` [Makefile:61-69](): Executes all benchmark scripts in `benchmark/scripts/`.

Sources: [Makefile:1-88]()

## CI/CD Pipeline

The project utilizes GitHub Actions and Modal cloud to ensure stability across hardware backends. For a detailed breakdown of workflows, see [CI/CD Pipeline](#9.2).

### Multi-Platform CI

```mermaid
graph TB
    subgraph "GitHub Actions"
        A["NVIDIA GPU (via Modal)"]
        B["AMD GPU (linux-mi300)"]
        C["Intel GPU (linux-max1550)"]
        D["Checkstyle"]
    end
    
    A --> E["modal run liger_correctness_tests"]
    B --> F["make test + test-convergence"]
    C --> G["container: intel/oneapi-basekit"]
    D --> H["make checkstyle"]
    
    subgraph "Modal Cloud"
        E --> I["H100! GPU"]
        I --> J["transformers 4.52.0 (oldest)"]
        I --> K["transformers latest"]
    end
```

**Workflow Highlights**:
- **NVIDIA GPU CI**: Uses Modal to run tests on H100 GPUs [nvi-ci.yml:1-121](). It tests against both the latest and the oldest supported transformers versions (4.52.0) [dev/modal/tests.py:9-13]().
- **AMD GPU CI**: Runs on `linux-mi300-gpu-1` runners using ROCm 7.1 [amd-ci.yml:33-62]().
- **Intel GPU CI**: Uses a privileged container with `intel/oneapi-basekit` to access XPU devices [intel-ci.yml:27-64]().
- **Merge Queue Failure Handler**: Automatically comments on and reopens PRs if they fail during the merge group validation [merge-queue-failure.yml:1-79]().

Sources: [.github/workflows/nvi-ci.yml](), [.github/workflows/amd-ci.yml](), [.github/workflows/intel-ci.yml](), [dev/modal/tests.py](), [.github/workflows/merge-queue-failure.yml]()

## Contributing Guide

Developers are encouraged to contribute new model support and kernel optimizations. For a complete guide, see [Contributing Guide](#9.3).

### Development Workflow
1. **Setup**: Install with dev extras: `pip install -e ".[dev]"` [setup.py:53]().
2. **Formatting**: Use `ruff` as configured in [pyproject.toml:49-79]().
3. **Testing**: New kernels must include unit tests in `test/` and convergence tests in `test/convergence/` [Makefile:45-52]().
4. **AI Skill**: Use the `liger-autopatch` AI skill for automated model patching assistance.

Sources: [pyproject.toml:49-79](), [Makefile:1-52]()

## Environment Reporting and Debugging

For issues related to specific hardware or library versions, Liger Kernel provides utilities to capture environment state. For debugging strategies and reporting templates, see [Environment Reporting and Debugging](#9.4).

- **Environment Report**: Use the `print_env_report` utility to gather diagnostic info (PyTorch version, Triton version, detected hardware).
- **Checkstyle**: Ensure local environment matches CI by running `make checkstyle` which uses requirements from `dev/fmt-requirements.txt` [checkstyle.yml:36]().

Sources: [.github/workflows/checkstyle.yml:36](), [dev/fmt-requirements.txt:1]()

---

# Page: Project Structure and Build System

# Project Structure and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [dev/fmt-requirements.txt](dev/fmt-requirements.txt)
- [docs/Getting-Started.md](docs/Getting-Started.md)
- [docs/acknowledgement.md](docs/acknowledgement.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/index.md](docs/index.md)
- [docs/license.md](docs/license.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document describes the organizational structure, build configuration, and dependency management system of the Liger Kernel project. It covers the package layout, build toolchain (setuptools with dynamic dependencies), development environment setup, and the relationships between various configuration files that define the project's structure.

For information about the CI/CD pipeline and automated testing workflows, see page 9.2. For development guidelines and contribution processes, see page 9.3.

## Project Directory Structure

The Liger Kernel project follows a standard Python package structure with clear separation between source code, tests, documentation, and development tooling.

```mermaid
graph TD
    subgraph "Root Directory"
        A["pyproject.toml"] 
        B["setup.py"]
        C["Makefile"]
        D["mkdocs.yml"]
        E[".gitignore"]
    end
    
    subgraph "Source Code"
        F["src/liger_kernel/"]
        G["src/liger_kernel/ops/"]
        H["src/liger_kernel/transformers/"]
        I["src/liger_kernel/chunked_loss/"]
        J["liger_cute_kernels/"]
    end
    
    subgraph "Testing Infrastructure" 
        K["test/"]
        L["test/convergence/"]
        M["test/cutedsl/"]
    end
    
    subgraph "Documentation & Examples"
        N["docs/"]
        O["examples/"]
        P["benchmark/"]
    end
    
    subgraph "Development Tools"
        Q["dev/"]
        R[".github/workflows/"]
        S["dev/fmt-requirements.txt"]
    end
    
    A --> F
    B --> F
    F --> G
    F --> H
    F --> I
    
    K --> L
    K --> M
    
    C --> K
    C --> N
    D --> N
    
    R --> K
    Q --> S
```

**Project Structure Overview**

The project uses a `src`-based layout where all Python packages are contained within the `src/` directory [pyproject.toml:15-20](). The core logic is divided into `ops/` for Triton operations, `transformers/` for HuggingFace-compatible modules, and `chunked_loss/` for memory-efficient post-training [docs/contributing.md:38-41](). A separate subpackage, `liger_cute_kernels/`, handles high-performance C++/CUDA kernels using the CUTLASS DSL [docs/contributing.md:29-30]().

Sources: [pyproject.toml:15-20](), [setup.py:135-136](), [docs/contributing.md:38-41]()

## Package Configuration and Metadata

### Primary Configuration Files

The project uses modern Python packaging standards with `pyproject.toml` as the primary configuration file, supplemented by a dynamic `setup.py` for hardware-aware dependency resolution.

```mermaid
graph LR
    subgraph "Package Configuration"
        A["pyproject.toml"]
        B["setup.py"] 
        C["setuptools"]
    end
    
    subgraph "Metadata Definition"
        D["name: liger_kernel"]
        E["version: 0.8.2"]
        F["description"]
        G["license"]
        H["readme"]
    end
    
    subgraph "Build System"
        I["setuptools>=42"]
        J["wheel"]
        K["setuptools-scm"]
    end
    
    subgraph "Package Discovery"
        L["package-dir: src"]
        M["packages: liger_kernel*"]
        N["namespaces: false"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    
    A --> I
    A --> J
    A --> K
    
    A --> L
    A --> M
    A --> N
    
    B --> C
    C --> A
```

**Package Metadata Configuration**

The package is configured with core metadata including name (`liger_kernel`), version (`0.8.2`), and description as "Efficient Triton kernels for LLM Training" [pyproject.toml:6-8](). The `[project]` section in `pyproject.toml` declares `dynamic = ["dependencies", "optional-dependencies"]` [pyproject.toml:12](), which delegates dependency resolution to `setup.py`. This allows for runtime hardware detection to determine appropriate dependencies via the `get_default_dependencies()` and `get_optional_dependencies()` functions in `setup.py`.

Sources: [pyproject.toml:5-12](), [setup.py:133-140]()

### Hardware-Aware Dependency Management

The build system implements dynamic dependency resolution based on detected hardware capabilities, supporting NVIDIA CUDA, AMD ROCm, Intel XPU, Ascend NPU, and CPU-only environments.

```mermaid
graph TD
    subgraph "Hardware Detection Logic"
        A["get_platform()"]
        B["nvidia-smi"]
        C["rocm-smi"] 
        D["is_xpu_available()"]
        E["is_ascend_available()"]
    end
    
    subgraph "Platform Targets"
        I["'cuda'"]
        J["'rocm'"]
        K["'xpu'"]
        L["'npu'"]
        M["'cpu'"]
    end
    
    subgraph "Dependencies (get_default_dependencies)"
        N["torch>=2.1.2<br/>triton>=2.3.1"]
        O["triton>=3.0.0"]
        P["torch>=2.6.0"]
        Q["torch==2.7.1<br/>torch_npu==2.7.1<br/>triton-ascend==3.2.1"]
        R["torch>=2.1.2<br/>triton>=2.3.1"]
    end
    
    A --> B
    B -->|Found| I
    B -->|Not Found| C
    C -->|Found| J
    C -->|Not Found| D
    D -->|Found| K
    D -->|Not Found| E
    E -->|Found| L
    E -->|Not Found| M
    
    I --> N
    J --> O
    K --> P
    L --> Q
    M --> R
```

**Dynamic Dependency Resolution Implementation**

The `get_platform()` function [setup.py:106-131]() uses `subprocess.run()` to detect hardware-specific CLI tools:

1. **NVIDIA CUDA**: Checks `nvidia-smi` [setup.py:112]() and returns `"cuda"`.
2. **AMD ROCm**: Checks `rocm-smi` [setup.py:118]() and returns `"rocm"`.
3. **Intel XPU**: The `is_xpu_available()` helper [setup.py:71-89]() checks `xpu-smi` and `sycl-ls` (searching for `"level_zero:gpu"`).
4. **Ascend NPU**: The `is_ascend_available()` helper [setup.py:92-103]() checks `npu-smi info`.
5. **CPU fallback**: Returns `"cpu"` if no GPU is detected [setup.py:130]().

The detected platform string is passed to `get_default_dependencies()` [setup.py:11-30]() which returns platform-specific requirements:

| Platform | Dependencies | Source Line |
|----------|-------------|-------------|
| `"cuda"` / `"cpu"` | `torch>=2.1.2`, `triton>=2.3.1` | [setup.py:15-19]() |
| `"rocm"` | `triton>=3.0.0` | [setup.py:20-23]() |
| `"xpu"` | `torch>=2.6.0` | [setup.py:24-27]() |
| `"npu"` | `torch==2.7.1`, `torch_npu==2.7.1`, `triton-ascend==3.2.1` | [setup.py:28-29]() |

Sources: [setup.py:11-30](), [setup.py:71-131]()

## Build System Configuration

### Core Build Settings

The project uses setuptools as the build backend with configuration defined in `pyproject.toml`.

| Configuration | Value | Line Reference |
|---------------|-------|----------------|
| `build-system.requires` | `setuptools>=42`, `wheel`, `setuptools-scm` | [pyproject.toml:2]() |
| `build-system.build-backend` | `setuptools.build_meta` | [pyproject.toml:3]() |
| `tool.setuptools.package-dir` | `{"": "src"}` | [pyproject.toml:15]() |
| `tool.setuptools.packages.find.where` | `["src"]` | [pyproject.toml:18]() |

### Two-Wheel Architecture

Liger Kernel utilizes a "two-wheel" architecture to support both high-level Triton kernels and low-level C++/CUDA optimizations:
1. **liger_kernel**: The main package containing Triton-based operations and HuggingFace integrations [pyproject.toml:6]().
2. **liger_cute_kernels**: A subpackage/artifact for native kernels (e.g., expert-parallel MoE) built with CUTLASS. Build artifacts for this are explicitly ignored in version control [ .gitignore:30]().

### Optional Dependencies

The project defines several `extras_require` groups in `get_optional_dependencies()` [setup.py:32-68]():

- **cutile**: Includes `cuda-tile` [setup.py:34-36]().
- **cutedsl**: Includes `nvidia-cutlass-dsl>=4.6.0` and `apache-tvm-ffi>=0.1.0` for high-performance CuTe kernels [setup.py:40-47]().
- **dev**: A comprehensive suite for developers including `transformers`, `ruff`, `pytest`, `mkdocs-material`, and `prek` [setup.py:48-62]().

Sources: [setup.py:32-68](), [pyproject.toml:1-21]()

## Development Tooling Configuration

### Code Quality and Formatting

The project uses **Ruff** for linting and formatting, configured to target Python 3.10 [pyproject.toml:49-79]().
- **Line Length**: 120 characters [pyproject.toml:50]().
- **Lint Selection**: `E` (pycodestyle), `F` (pyflakes), and `I` (isort) [pyproject.toml:56-60]().
- **Format**: Double quotes and space indentation [pyproject.toml:71-72]().

### Testing Configuration

pytest and coverage are configured in `pyproject.toml` [pyproject.toml:22-47]():
- **pythonpath**: Includes `src` and `.` [pyproject.toml:23]().
- **Coverage**: Measures `src/liger_kernel`, utilizing `multiprocessing` for `pytest-xdist` compatibility [pyproject.toml:33-35]().

Sources: [pyproject.toml:22-79]()

## Build Automation and Makefile Targets

The `Makefile` provides a unified interface for development tasks [Makefile:1-88]().

| Target | Command / Purpose | Source |
|--------|-------------------|--------|
| `make test` | Runs core correctness tests, ignoring convergence and cutedsl | [Makefile:7-11]() |
| `make test-cutedsl` | Runs CuTe DSL kernel tests with `LIGER_KERNEL_IMPL=cutedsl` | [Makefile:15-16]() |
| `make checkstyle` | Runs `ruff` for linting, formatting, and auto-fixing | [Makefile:34-41]() |
| `make test-convergence` | Runs intensive training convergence tests for FP32/BF16 | [Makefile:45-52]() |
| `make run-benchmarks` | Iterates through `benchmark/scripts/` to collect performance data | [Makefile:61-69]() |
| `make build` | Generates static documentation using `mkdocs` | [Makefile:83-84]() |

Sources: [Makefile:1-88]()

## Version Control Exclusions

The `.gitignore` file manages build artifacts and environment-specific files:
- **Build Artifacts**: `build/`, `dist/`, and `liger_cute_kernels/build*` [.gitignore:15-16, 30]().
- **Environments**: `.venv/`, `venv/`, and `uv.lock` [.gitignore:5-6, 22]().
- **Metadata**: `*.egg-info/`, `.coverage`, and `.cache/` [.gitignore:2, 4, 27]().

Sources: [.gitignore:1-30]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/amd-ci.yml](.github/workflows/amd-ci.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/checkstyle.yml](.github/workflows/checkstyle.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/intel-ci.yml](.github/workflows/intel-ci.yml)
- [.github/workflows/merge-queue-failure.yml](.github/workflows/merge-queue-failure.yml)
- [.github/workflows/nvi-ci.yml](.github/workflows/nvi-ci.yml)
- [.github/workflows/publish-nightly.yml](.github/workflows/publish-nightly.yml)
- [.github/workflows/publish-release.yml](.github/workflows/publish-release.yml)
- [dev/modal/benchmarks.py](dev/modal/benchmarks.py)
- [dev/modal/tests.py](dev/modal/tests.py)
- [docs/High-Level-APIs.md](docs/High-Level-APIs.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for Liger Kernel, covering automated testing, performance validation, and package distribution. The pipeline ensures code quality through comprehensive GPU testing and maintains consistent releases to PyPI.

For information about the project structure and build configuration, see [Project Structure and Build System](9.1). For details about development practices and contribution workflow, see [Contributing Guide](9.3).

## Overview

The Liger Kernel CI/CD pipeline orchestrates multi-platform GPU testing, code quality enforcement, performance benchmarking, documentation deployment, and package distribution. The system ensures correctness across AMD ROCm, NVIDIA CUDA, and Intel XPU platforms while maintaining automated release processes for both stable and nightly builds.

### Pipeline Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        TriggerPush["Push to main"]
        TriggerPR["Pull Request"]
        TriggerRelease["GitHub Release"]
        TriggerManual["workflow_dispatch"]
        TriggerMerge["Merge Queue"]
    end
    
    subgraph "Multi-Platform CI"
        AMDJob["amd-ci.yml<br/>linux-mi300-gpu-1"]
        NVIDIAJob["nvi-ci.yml<br/>Modal H100"]
        IntelJob["intel-ci.yml<br/>linux-max1550-pvc-8"]
        StyleJob["checkstyle.yml<br/>ruff linter"]
    end
    
    subgraph "Quality Gates"
        UnitTests["make test"]
        ConvergenceTests["make test-convergence"]
        BenchmarkExec["benchmark.yml<br/>Modal H100"]
    end
    
    subgraph "Deployment"
        DocsWorkflow["docs.yml<br/>MkDocs + gh-pages"]
        ReleaseWorkflow["publish-release.yml<br/>PyPI: liger-kernel"]
        NightlyWorkflow["publish-nightly.yml<br/>PyPI: liger-kernel-nightly"]
    end
    
    TriggerPush --> AMDJob
    TriggerPush --> NVIDIAJob
    TriggerPush --> IntelJob
    TriggerPush --> DocsWorkflow
    TriggerPush --> NightlyWorkflow
    
    TriggerPR --> AMDJob
    TriggerPR --> NVIDIAJob
    TriggerPR --> IntelJob
    
    TriggerMerge --> NVIDIAJob
    
    TriggerRelease --> ReleaseWorkflow
    TriggerRelease --> BenchmarkExec
    
    AMDJob --> UnitTests
    NVIDIAJob --> UnitTests
    IntelJob --> UnitTests
    
    StyleJob --> UnitTests
```

**Diagram: Complete CI/CD Pipeline Architecture**

Sources: [.github/workflows/amd-ci.yml:1-61](), [.github/workflows/nvi-ci.yml:1-120](), [.github/workflows/intel-ci.yml:1-63](), [.github/workflows/docs.yml:1-64](), [.github/workflows/publish-release.yml:1-38](), [.github/workflows/publish-nightly.yml:1-49](), [.github/workflows/benchmark.yml:1-172]()

## Multi-Platform CI Workflows

The CI system executes parallel test suites across three GPU platforms, each with platform-specific dependency resolution and hardware configurations.

### Platform-Specific Configurations

```mermaid
graph TB
    subgraph "AMD ROCm Platform"
        AMDRunner["linux-mi300-gpu-1"]
        AMDPython["Python 3.10"]
        AMDTorch["torch/torchvision<br/>ROCm 7.1 index"]
        AMDTest["make test + test-convergence"]
    end
    
    subgraph "NVIDIA CUDA Platform"
        NVIDIARunner["Modal remote execution"]
        NVIDIAGPU["H100 GPU"]
        NVIDIAEnv["liger_tests + transformers compatibility"]
        NVIDIATest["make test + test-convergence"]
    end
    
    subgraph "Intel XPU Platform"
        IntelRunner["linux-max1550-pvc-8"]
        IntelContainer["intel/oneapi-basekit:2025.0.1"]
        IntelPython["Python 3.12 venv"]
        IntelTest["make test + test-convergence"]
    end
    
    AMDRunner --> AMDPython
    AMDPython --> AMDTorch
    AMDTorch --> AMDTest
    
    NVIDIARunner --> NVIDIAGPU
    NVIDIAGPU --> NVIDIAEnv
    NVIDIAEnv --> NVIDIATest
    
    IntelRunner --> IntelContainer
    IntelContainer --> IntelPython
    IntelPython --> IntelTest
```

**Diagram: Multi-Platform GPU Testing Architecture**

| Platform | Workflow File | Runner | GPU | Python | Special Configuration |
|----------|--------------|--------|-----|--------|----------------------|
| AMD | `amd-ci.yml` | `linux-mi300-gpu-1` | MI300 | 3.10 | ROCm 7.1 PyTorch index [.github/workflows/amd-ci.yml:52]() |
| NVIDIA | `nvi-ci.yml` | `ubuntu-latest` + Modal | H100 | 3.10 | Modal H100 remote execution [.github/workflows/nvi-ci.yml:21]() |
| Intel | `intel-ci.yml` | `linux-max1550-pvc-8` | Max 1550 | 3.12 | OneAPI container with XPU support [.github/workflows/intel-ci.yml:31]() |

Sources: [.github/workflows/amd-ci.yml:34-61](), [.github/workflows/nvi-ci.yml:21-120](), [.github/workflows/intel-ci.yml:27-63]()

### Checkstyle Job

The `checkstyle.yml` workflow runs on `ubuntu-latest` for all pushes and PRs:

```mermaid
graph LR
    CheckoutCode["actions/checkout@v6"]
    SetupPython["actions/setup-python@v6<br/>Python 3.10"]
    InstallDeps["pip install -r dev/fmt-requirements.txt"]
    RunCheck["make checkstyle"]
    
    CheckoutCode --> SetupPython
    SetupPython --> InstallDeps
    InstallDeps --> RunCheck
```

**Diagram: Code Style Verification Flow**

The checkstyle job installs dependencies from `dev/fmt-requirements.txt` and executes `make checkstyle` to enforce code quality [.github/workflows/checkstyle.yml:36-39]().

Sources: [.github/workflows/checkstyle.yml:1-39]()

### Concurrency Control

All platform workflows implement GitHub Actions concurrency groups to prevent redundant test runs by canceling previous in-progress actions on the same PR or branch [.github/workflows/amd-ci.yml:27-30](), [.github/workflows/nvi-ci.yml:16-18](), [.github/workflows/intel-ci.yml:21-24]().

## NVIDIA GPU Testing via Modal

The NVIDIA CI workflow uses Modal for remote H100 GPU execution. Unlike other platforms, this workflow is specifically triggered by `merge_group` events [.github/workflows/nvi-ci.yml:10-13]().

### Modal Test Execution Flow

The workflow defines four distinct jobs to verify correctness and convergence across different `transformers` versions:

1.  **nvi-correctness-tests**: Runs `make test` on H100 [.github/workflows/nvi-ci.yml:21-44]().
2.  **nvi-convergence-tests**: Runs `make test-convergence` on H100 [.github/workflows/nvi-ci.yml:46-69]().
3.  **nvi-correctness-tests-with-transformers-4-52-0**: Tests backward compatibility with the oldest supported version [.github/workflows/nvi-ci.yml:71-94]().
4.  **nvi-convergence-tests-with-transformers-4-52-0**: Verifies convergence on the oldest supported version [.github/workflows/nvi-ci.yml:97-120]().

The Modal apps are configured in `dev/modal/tests.py`:
- `liger_correctness_tests`: Executes `make test` in the remote container [dev/modal/tests.py:20-29]().
- `liger_convergence_tests`: Executes `make test-convergence` [dev/modal/tests.py:33-42]().
- `liger_oldest_v4_correctness_tests`: Pins `transformers==4.52.0` before testing [dev/modal/tests.py:49-64]().

Sources: [.github/workflows/nvi-ci.yml:1-120](), [dev/modal/tests.py:1-85]()

## Benchmark Automation

The `benchmark.yml` workflow automates performance tracking on H100 GPUs via Modal, triggering on releases, schedules, or manual dispatch [.github/workflows/benchmark.yml:3-9]().

### Benchmark Workflow Data Flow

```mermaid
graph TB
    subgraph "GitHub Actions Runner"
        Checkout["Checkout History"]
        ChooseCommit["Determine Commit Hash"]
        InstallModal["Install Modal CLI"]
    end
    
    subgraph "Modal H100 Container"
        RunBench["make run-benchmarks"]
        GenCSV["all_benchmark_data.csv"]
    end
    
    subgraph "GitHub Pages Deployment"
        GHPages["Checkout gh-pages branch"]
        UpdateCommits["Update commits.txt"]
        PushCSV["Push benchmark.csv to /benchmarks/{hash}/"]
    end
    
    Checkout --> ChooseCommit
    ChooseCommit --> RunBench
    RunBench --> GenCSV
    GenCSV --> GHPages
    GHPages --> UpdateCommits
    UpdateCommits --> PushCSV
```

**Diagram: Automated Benchmark Data Flow**

The workflow executes `modal run -m dev.modal.benchmarks` [.github/workflows/benchmark.yml:120](), which calls `liger_benchmarks()` in [dev/modal/benchmarks.py:18-47](). This function runs the benchmark suite and returns the binary content of `all_benchmark_data.csv`. The workflow then commits this data to the `gh-pages` branch [.github/workflows/benchmark.yml:165-172]().

Sources: [.github/workflows/benchmark.yml:1-172](), [dev/modal/benchmarks.py:1-73]()

## Release Publishing Pipeline

### Stable Release Workflow

The `publish-release.yml` workflow activates on GitHub release publication [.github/workflows/publish-release.yml:4-5](). It builds the package using `python -m build` and uploads it to PyPI via `twine` [.github/workflows/publish-release.yml:25-34]().

### Nightly Build Workflow

The `publish-nightly.yml` workflow triggers on every push to `main` [.github/workflows/publish-nightly.yml:6-8](). It dynamically updates the package name to `liger_kernel_nightly` and appends a timestamped `.dev` suffix to the version string in `pyproject.toml` before publishing to PyPI [.github/workflows/publish-nightly.yml:28-45]().

Sources: [.github/workflows/publish-release.yml:1-38](), [.github/workflows/publish-nightly.yml:1-49]()

## Documentation Deployment

The `docs.yml` workflow deploys documentation to GitHub Pages using MkDocs. It includes a specialized mechanism to preserve benchmark data stored on the `gh-pages` branch.

### Documentation Preservation Mechanism

Because `mkdocs gh-deploy` can overwrite existing files on the target branch, the workflow performs a backup/restore of the `benchmarks/` directory:

1.  **Backup**: Fetches `gh-pages`, creates a worktree, and tars the `benchmarks/` folder to `/tmp/benchmarks.tgz` [.github/workflows/docs.yml:35-45]().
2.  **Deploy**: Runs `mkdocs gh-deploy --force` [.github/workflows/docs.yml:48-49]().
3.  **Restore**: Extracts the tarball back into the new `gh-pages` branch and pushes the changes [.github/workflows/docs.yml:53-64]().

Sources: [.github/workflows/docs.yml:1-64](), [mkdocs.yml:1-87]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/Getting-Started.md](docs/Getting-Started.md)
- [docs/acknowledgement.md](docs/acknowledgement.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/index.md](docs/index.md)
- [docs/license.md](docs/license.md)

</details>



This document provides instructions for contributing to the Liger-Kernel project, including environment setup, development workflow, code style requirements, and instructions for adding new model support.

---

## Setting Up Your Development Environment

To begin contributing, clone the repository and install the package in editable mode with development dependencies.

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/linkedin/Liger-Kernel.git
    cd Liger-Kernel
    ```
    [docs/contributing.md:14-17]()

2.  **Install Dependencies and Editable Package**
    ```bash
    pip install -e ".[dev]"
    ```
    [docs/contributing.md:19-26]()

3.  **Install Pre-commit Hooks**
    Liger-Kernel uses `prek` (a Rust-based `pre-commit` alternative) to manage hooks.
    ```bash
    prek install 
    prek run -a  # Run checks on all files
    ```
    [docs/contributing.md:27-34]()

Sources: [docs/contributing.md:12-34]()

---

## Development Workflow

The development workflow is orchestrated through a `Makefile` to ensure consistency across environments.

### Core Workflow Diagram

```mermaid
graph TD
    "Dev[Developer makes changes]" --> "CS[make checkstyle]"
    "CS" --> "UT[make test]"
    "UT" --> "CT[make test-convergence]"
    "CT" --> "BM[make run-benchmarks]"
    "BM" --> "PR[Submit Pull Request]"

    subgraph "Verification Steps"
        "CS"
        "UT"
        "CT"
        "BM"
    end

    style "CS" stroke-dasharray: 5 5
    style "UT" stroke-dasharray: 5 5
```

Sources: [docs/contributing.md:77-94](), [.github/pull_request_template.md:1-22]()

### Local Development Commands

| Command | Purpose |
| :--- | :--- |
| `make checkstyle` | Runs `ruff` for linting and formatting. |
| `make test` | Runs unit tests for Triton kernels and `nn.Module` wrappers. |
| `make test-convergence` | Runs training tests to ensure weights and loss match reference models. |
| `make run-benchmarks` | Executes performance scripts and updates `all_benchmark_data.csv`. |

Sources: [docs/contributing.md:79-90]()

---

## Adding Support for a New Model

Adding a new model typically involves identifying which components (RMSNorm, RoPE, etc.) can be replaced and implementing the necessary monkey-patching logic.

### Implementation Flow

```mermaid
graph LR
    subgraph "Source Space"
        "Ops[src/liger_kernel/ops/]"
        "Trans[src/liger_kernel/transformers/model/]"
        "Patch[src/liger_kernel/transformers/monkey_patch.py]"
    end

    subgraph "Logical Steps"
        "Step1[Identify Kernels]"
        "Step2[Create lce_forward]"
        "Step3[Register Patch]"
    end

    "Step1" --> "Ops"
    "Step2" --> "Trans"
    "Step3" --> "Patch"
```

1.  **Identify Kernels**: Check `src/liger_kernel/ops` for existing Triton kernels (e.g., Cross Entropy, RMSNorm) that match the target model architecture. [docs/contributing.md:54-55]()
2.  **Create Model-Specific Forward**: For kernels like Fused Linear Cross Entropy, create a custom `lce_forward` function in `src/liger_kernel/transformers/model/{model_name}.py`. [docs/contributing.md:56]()
3.  **Monkey-patching**: Add the patching logic in `src/liger_kernel/transformers/monkey_patch.py` and expose the `apply_liger_kernel_to_{model}` function in `src/liger_kernel/transformers/__init__.py`. [docs/contributing.md:58-60]()
4.  **Verification**: Add unit tests in `test/transformers/` and convergence tests in `test/convergence/`. [docs/contributing.md:62-63]()

Sources: [docs/contributing.md:51-63]()

---

## Adding a New Kernel

When introducing a completely new Triton operation:

1.  **Implementation**: Add the Triton kernel in `src/liger_kernel/ops/`. [docs/contributing.md:68-69]()
2.  **Testing**: Create unit tests comparing the output against a PyTorch reference implementation. [docs/contributing.md:71-72]()
3.  **Benchmarking**: Add a script to `benchmark/scripts/benchmark_{kernel_name}.py`. Use the script to demonstrate speed and memory improvements over Hugging Face or standard PyTorch implementations. [docs/contributing.md:74-75]()

Sources: [docs/contributing.md:65-75]()

---

## Code Style and Quality

Liger-Kernel enforces strict code style using **Ruff**. The configuration is defined in `pyproject.toml` and enforced via pre-commit hooks.

*   **Linter/Formatter**: Ruff (rules `E`, `F`, `I`). [.pre-commit-config.yaml:2-10]()
*   **Line Length**: 120 characters.
*   **Pull Request Requirements**: Every PR must include successful logs for `make test`, `make checkstyle`, and `make test-convergence`. [.github/pull_request_template.md:20-22]()

Sources: [.pre-commit-config.yaml:1-10](), [.github/pull_request_template.md:1-22]()

---

## Submitting a Pull Request

1.  **Fork the repository** and create a feature branch.
2.  **Fill out the PR Template**: Ensure the "Testing Done" section is complete, specifying the hardware type (e.g., A100-80G). [.github/pull_request_template.md:9-19]()
3.  **License Agreement**: By submitting code, you license the work to LinkedIn and the community under the **BSD 2-Clause** license. [docs/contributing.md:99-100]()

### Maintainer Release Process
1.  Bump version in `pyproject.toml`. [docs/contributing.md:103]()
2.  Create a GitHub release with a tag (e.g., `v0.2.0`). [docs/contributing.md:105]()
3.  Pip uploading is triggered automatically upon release creation. [docs/contributing.md:107]()

Sources: [docs/contributing.md:96-107](), [.github/pull_request_template.md:1-22]()

---

# Page: Environment Reporting and Debugging

# Environment Reporting and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [src/liger_kernel/env_report.py](src/liger_kernel/env_report.py)
- [src/liger_kernel/transformers/geglu.py](src/liger_kernel/transformers/geglu.py)
- [src/liger_kernel/transformers/model/gemma4.py](src/liger_kernel/transformers/model/gemma4.py)
- [src/liger_kernel/transformers/model/output_classes.py](src/liger_kernel/transformers/model/output_classes.py)
- [src/liger_kernel/transformers/model/qwen3_5_moe.py](src/liger_kernel/transformers/model/qwen3_5_moe.py)
- [test/resources/fake_configs/Google/Gemma4/gemma-4-e4b-it/tokenizer_config.json](test/resources/fake_configs/Google/Gemma4/gemma-4-e4b-it/tokenizer_config.json)

</details>



## Purpose and Scope

This page documents Liger Kernel's environment reporting and diagnostic tools, which assist users and contributors in troubleshooting installation issues, verifying hardware compatibility, and ensuring correct dependency versions. The `env_report` module provides a standardized way to capture and display critical environment information needed for debugging and reproducibility. Additionally, this page covers the bug report infrastructure and specific debugging considerations for model-specific implementations.

For information about the build system and dependency resolution during installation, see [Project Structure and Build System](src/liger_kernel/env_report.py:7-14). For CI/CD platform-specific configurations, see [CI/CD Pipeline]().

## Overview

The environment reporting tool is implemented as a standalone Python module at [src/liger_kernel/env_report.py]() that can be invoked from the command line or programmatically. It detects and reports versions of all critical dependencies and hardware backends, handling missing or unavailable components gracefully.

### Key Features

| Feature | Description |
|---------|-------------|
| **Zero Dependencies** | The module uses only Python standard library imports (`platform`, `sys`, `importlib.metadata`) [src/liger_kernel/env_report.py:1-4](). |
| **Graceful Failure** | All dependency checks are wrapped in try-except blocks to handle missing packages [src/liger_kernel/env_report.py:22-60](). |
| **Multi-Backend Support** | Detects CUDA, ROCm/HIP, and Intel XPU hardware backends [src/liger_kernel/env_report.py:31-57](). |
| **Command-Line Interface** | Can be run as `python -m liger_kernel.env_report` [src/liger_kernel/env_report.py:11-14](). |
| **Programmatic Access** | The `print_env_report()` function can be called from Python code [src/liger_kernel/env_report.py:7-8](). |

Sources: [src/liger_kernel/env_report.py:1-63]()

## Usage

### Command-Line Execution

The primary usage pattern is via the Python module runner:

```bash
python -m liger_kernel.env_report
```

This invokes the `__main__` block at [src/liger_kernel/env_report.py:62-63](), which calls `print_env_report()`.

### Programmatic Usage

The function can also be imported and called directly:

```python
from liger_kernel.env_report import print_env_report

print_env_report()
```

### Sample Output

```
Environment Report:
-------------------
Operating System: Linux-5.15.0-1057-aws-x86_64-with-glibc2.35
Python version: 3.10.12
Liger Kernel version: 0.4.1
PyTorch version: 2.5.1
CUDA version: 12.4
HIP(ROCm) version: Not available
Triton version: 3.1.0
Transformers version: 4.46.3
XPU version: XPU Not Available
```

Sources: [src/liger_kernel/env_report.py:7-63]()

## Dependency Detection Architecture

The following diagram illustrates the execution flow of `print_env_report()` and how it detects each dependency:

```mermaid
graph TD
    Entry["print_env_report()"] --> Header["Print 'Environment Report:' header"]
    Header --> OS["platform.platform()"]
    OS --> Python["sys.version.split()[0]"]
    
    Python --> LigerCheck{"Try: version('liger-kernel')"}
    LigerCheck -->|Success| LigerVersion["Print 'Liger Kernel version: X.Y.Z'"]
    LigerCheck -->|ImportError| LigerMissing["Print 'Liger Kernel: Not installed'"]
    
    LigerVersion --> TorchCheck
    LigerMissing --> TorchCheck
    
    TorchCheck{"Try: import torch"}
    TorchCheck -->|Success| TorchVersion["Print 'PyTorch version: torch.__version__'"]
    TorchCheck -->|ImportError| TorchMissing["Print 'PyTorch: Not installed'"]
    
    TorchVersion --> CUDACheck{"torch.cuda.is_available()"}
    CUDACheck -->|True| CUDAVersion["Print 'CUDA version: torch.version.cuda'"]
    CUDACheck -->|False| CUDANone["Print 'CUDA version: Not available'"]
    
    CUDAVersion --> HIPCheck
    CUDANone --> HIPCheck
    
    HIPCheck{"torch.cuda.is_available() AND torch.version.hip"}
    HIPCheck -->|True| HIPVersion["Print 'HIP(ROCm) version: torch.version.hip'"]
    HIPCheck -->|False| HIPNone["Print 'HIP(ROCm) version: Not available'"]
    
    TorchMissing --> SkipHW["Print 'CUDA/HIP version: Unable to query'"]
    
    HIPVersion --> TritonCheck
    HIPNone --> TritonCheck
    SkipHW --> TritonCheck
    
    TritonCheck{"Try: import triton"}
    TritonCheck -->|Success| TritonVersion["Print 'Triton version: triton.__version__'"]
    TritonCheck -->|ImportError| TritonMissing["Print 'Triton: Not installed'"]
    
    TritonVersion --> TransformersCheck
    TritonMissing --> TransformersCheck
    
    TransformersCheck{"Try: import transformers"}
    TransformersCheck -->|Success| TransformersVersion["Print 'Transformers version: transformers.__version__'"]
    TransformersCheck -->|ImportError| TransformersMissing["Print 'Transformers: Not installed'"]
    
    TransformersVersion --> XPUCheck
    TransformersMissing --> XPUCheck
    
    XPUCheck{"Try: torch.xpu.is_available()"}
    XPUCheck -->|True| XPUVersion["Print 'XPU version: torch.version.xpu'"]
    XPUCheck -->|False| XPUNone["Print 'XPU version: XPU Not Available'"]
    XPUCheck -->|ImportError| XPUUnable["Print 'XPU version: Unable to query'"]
    
    XPUVersion --> End
    XPUNone --> End
    XPUUnable --> End
```

Sources: [src/liger_kernel/env_report.py:7-63]()

## Reported Components

The environment report checks and displays information for the following components in order:

### System Information

| Component | Detection Method | Location |
|-----------|-----------------|----------|
| **Operating System** | `platform.platform()` | [src/liger_kernel/env_report.py:19]() |
| **Python Version** | `sys.version.split()[0]` | [src/liger_kernel/env_report.py:20]() |

### Python Packages

| Package | Detection Method | Error Handling | Location |
|---------|-----------------|----------------|----------|
| **liger-kernel** | `importlib.metadata.version('liger-kernel')` | ImportError → "Not installed" | [src/liger_kernel/env_report.py:23-25]() |
| **PyTorch** | `import torch; torch.__version__` | ImportError → "Not installed" | [src/liger_kernel/env_report.py:28-37]() |
| **Triton** | `import triton; triton.__version__` | ImportError → "Not installed" | [src/liger_kernel/env_report.py:42-46]() |
| **Transformers** | `import transformers; transformers.__version__` | ImportError → "Not installed" | [src/liger_kernel/env_report.py:49-53]() |

### Hardware Backends

| Backend | Detection Method | Availability Check | Location |
|---------|-----------------|-------------------|----------|
| **CUDA** | `torch.version.cuda` | `torch.cuda.is_available()` | [src/liger_kernel/env_report.py:31-32]() |
| **HIP/ROCm** | `torch.version.hip` | `torch.cuda.is_available() and torch.version.hip` | [src/liger_kernel/env_report.py:33-34]() |
| **Intel XPU** | `torch.version.xpu` | `torch.xpu.is_available()` | [src/liger_kernel/env_report.py:56-59]() |

Sources: [src/liger_kernel/env_report.py:17-59]()

## Debugging Model-Specific Issues

When debugging issues related to specific model implementations (e.g., Gemma 4, Qwen 3.5 MoE), it is crucial to verify that the custom output classes and forward functions are correctly integrated.

### Custom Output Verification
Liger Kernel uses custom output classes like `LigerCausalLMOutputWithPast` [src/liger_kernel/transformers/model/output_classes.py:97-99]() and `LigerMoeCausalLMOutputWithPast` [src/liger_kernel/transformers/model/output_classes.py:103-105]() to include metrics like `token_accuracy`. If a model fails to return these fields, check if the specific output class was successfully imported (guarded by try/except blocks) [src/liger_kernel/transformers/model/output_classes.py:17-93]().

### Logits and Loss Flow
Debugging the `lce_forward` implementation involves checking the `skip_logits` logic. For instance, in `Qwen3_5Moe`, `skip_logits` is determined based on whether the model is in training mode and if labels are provided [src/liger_kernel/transformers/model/qwen3_5_moe.py:104-105]().

```mermaid
graph TD
    Forward["lce_forward()"] --> CheckSkip{"skip_logits is None?"}
    CheckSkip -->|Yes| SetSkip["skip_logits = training AND labels exists"]
    CheckSkip -->|No| UseSkip["Use provided skip_logits"]
    
    SetSkip --> Decision{"skip_logits == True?"}
    UseSkip --> Decision
    
    Decision -->|True| LigerLoss["Call LigerForCausalLMLoss<br/>(Fused Path)"]
    Decision -->|False| Materialize["Call self.lm_head(hidden_states)<br/>(Standard Path)"]
    
    LigerLoss --> Unpack["unpack_cross_entropy_result()"]
    Materialize --> StandardLoss["self.loss_function()"]
```

Sources: [src/liger_kernel/transformers/model/qwen3_5_moe.py:104-126](), [src/liger_kernel/transformers/model/gemma4.py:113-142]()

## Bug Reporting Process

When a bug is identified, users should follow the template provided in [.github/ISSUE_TEMPLATE/bug_report.yaml]().

### Required Information for Bug Reports
1. **Description**: A clear and concise description of the bug [.github/ISSUE_TEMPLATE/bug_report.yaml:11-17]().
2. **Reproduction**: A minimal, self-contained code snippet [.github/ISSUE_TEMPLATE/bug_report.yaml:21-30]().
3. **Environment Versions**: The output of `python -m liger_kernel.env_report` [.github/ISSUE_TEMPLATE/bug_report.yaml:34-43]().

### Common Debugging Scenarios

#### Scenario: Missing Hardware Support
If the environment report shows `CUDA version: Not available` [src/liger_kernel/env_report.py:31](), but the user expects GPU support, this indicates a mismatch between the installed PyTorch version and the hardware drivers.

#### Scenario: Transformers Version Incompatibility
Certain model implementations like `Gemma4` or `Qwen3_5` rely on specific versions of the `transformers` library. If these models are unreachable, check if the import guards in [src/liger_kernel/transformers/model/output_classes.py:17-93]() are failing due to an outdated `transformers` installation.

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-48](), [src/liger_kernel/env_report.py:31](), [src/liger_kernel/transformers/model/output_classes.py:17-93]()

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Examples.md](docs/Examples.md)
- [examples/alignment/run_orpo.py](examples/alignment/run_orpo.py)
- [examples/huggingface/README.md](examples/huggingface/README.md)
- [examples/huggingface/callback.py](examples/huggingface/callback.py)
- [examples/huggingface/config/fsdp_config.json](examples/huggingface/config/fsdp_config.json)
- [examples/huggingface/training.py](examples/huggingface/training.py)
- [examples/huggingface/training_multimodal.py](examples/huggingface/training_multimodal.py)
- [examples/lightning/README.md](examples/lightning/README.md)
- [examples/lightning/requirements.txt](examples/lightning/requirements.txt)
- [examples/lightning/training.py](examples/lightning/training.py)
- [examples/medusa/callback.py](examples/medusa/callback.py)
- [examples/medusa/fsdp/acc-fsdp.conf](examples/medusa/fsdp/acc-fsdp.conf)
- [examples/medusa/medusa_util.py](examples/medusa/medusa_util.py)
- [examples/medusa/requirements.txt](examples/medusa/requirements.txt)
- [examples/medusa/scripts/llama3_8b_medusa.sh](examples/medusa/scripts/llama3_8b_medusa.sh)
- [examples/medusa/train.py](examples/medusa/train.py)

</details>



The Liger Kernel project provides a comprehensive set of examples demonstrating how to integrate memory-efficient Triton kernels into modern LLM training workflows. These examples cover a range of scenarios, from standard supervised fine-tuning (SFT) using popular frameworks to advanced use cases like multimodal training, preference alignment, and speculative decoding.

### Integration Frameworks

Liger Kernel is designed to be framework-agnostic but provides deep integration for the most common ecosystems in the AI community. The examples demonstrate how to achieve significant memory savings and throughput improvements with minimal code changes.

#### HuggingFace and Lightning
The examples showcase integration with:
*   **HuggingFace Transformers/TRL**: Using `AutoLigerKernelForCausalLM` [examples/huggingface/training.py:47-56]() or manual monkey patching [examples/huggingface/training_multimodal.py:48-55]() to wrap models like Llama, Qwen, and Gemma.
*   **PyTorch Lightning**: Demonstrating how to use Liger Kernel within a `LightningModule` [examples/lightning/training.py:67-80]() while utilizing distributed strategies like FSDP and DeepSpeed [examples/lightning/training.py:13-16]().
*   **Efficiency Callbacks**: Custom `EfficiencyCallback` implementations [examples/huggingface/callback.py:92-108]() are provided to track throughput (TPS) and peak memory usage [examples/huggingface/callback.py:215-230]() during training.

For details, see [HuggingFace and Lightning Examples](#10.1).

#### Multimodal Training
Support for vision-language models is demonstrated using `Qwen2-VL` [examples/huggingface/training_multimodal.py:28-63](). These examples highlight how Liger Kernel handles specific multimodal requirements, such as ignoring image token indices during loss computation [examples/huggingface/training_multimodal.py:148-150]().

### Advanced Use Cases

Beyond standard next-token prediction, Liger Kernel supports specialized training objectives and architectural extensions.

#### Alignment Training
Liger Kernel provides optimized trainers for preference alignment, such as `LigerORPOTrainer` [examples/alignment/run_orpo.py:8-33](). These trainers leverage chunked loss implementations to reduce the memory overhead typically associated with alignment algorithms like ORPO.

#### Speculative Decoding (Medusa)
The Medusa example demonstrates how to apply Liger's `LigerFusedLinearCrossEntropyLoss` [examples/medusa/medusa_util.py:13]() to models with multiple prediction heads [examples/medusa/medusa_util.py:109-118](). This setup allows for training speculative decoding heads while maintaining the memory efficiency of fused kernels [examples/medusa/medusa_util.py:179-190]().

For details, see [Alignment and Speculative Decoding Examples](#10.2).

### System Overview: Training Integration

The following diagram illustrates how Liger Kernel entities bridge the gap between user training scripts and optimized hardware execution.

**Training Workflow and Code Entities**
```mermaid
graph TD
    subgraph "User Space"
        Script["training.py"]
        Args["CustomArguments / Args"]
    end

    subgraph "Liger Kernel Integration"
        AutoLiger["AutoLigerKernelForCausalLM"]
        Patch["monkey_patch.apply_liger_kernel_to_*"]
        FusedLoss["LigerFusedLinearCrossEntropyLoss"]
    end

    subgraph "Frameworks"
        SFT["trl.SFTTrainer"]
        LTrainer["lightning.pytorch.Trainer"]
        FSDP["FSDPStrategy / DeepSpeedStrategy"]
    end

    Script --> Args
    Script --> AutoLiger
    AutoLiger -.-> Patch
    Script --> SFT
    Script --> LTrainer
    SFT --> FusedLoss
    LTrainer --> FSDP
```
**Sources:** [examples/huggingface/training.py:47-74](), [examples/lightning/training.py:78-84](), [examples/medusa/medusa_util.py:13-102]()

### Speculative Decoding Integration

The Medusa implementation serves as a primary example of extending Liger Kernel to custom architectures.

**Medusa Multi-Head Loss Architecture**
```mermaid
graph LR
    subgraph "Model Architecture"
        Base["Base Model (Llama/Qwen)"]
        MedusaHeads["nn.ModuleList (medusa_head)"]
    end

    subgraph "Loss Computation"
        LigerFLCE["LigerFusedLinearCrossEntropyLoss"]
        Contrib["calculate_loss_contribution"]
    end

    Base --> MedusaHeads
    MedusaHeads --> LigerFLCE
    LigerFLCE --> Contrib
    Contrib --> TotalLoss["Final Scalar Loss"]
```
**Sources:** [examples/medusa/medusa_util.py:87-126](), [examples/medusa/medusa_util.py:73-84](), [examples/medusa/medusa_util.py:179-200]()

### Summary of Example Components

| Component | File Reference | Purpose |
| :--- | :--- | :--- |
| **HuggingFace SFT** | [examples/huggingface/training.py]() | Standard supervised fine-tuning with Llama/Qwen. |
| **Lightning FSDP** | [examples/lightning/training.py]() | Distributed training with PyTorch Lightning and FSDP. |
| **Multimodal** | [examples/huggingface/training_multimodal.py]() | Training Qwen2-VL with optimized kernels. |
| **ORPO Alignment** | [examples/alignment/run_orpo.py]() | Memory-efficient Odds Ratio Preference Optimization. |
| **Medusa Heads** | [examples/medusa/train.py]() | Training multiple heads for speculative decoding. |
| **Efficiency Metrics** | [examples/huggingface/callback.py]() | Tracking memory and throughput gains. |

**Sources:** [examples/huggingface/training.py:1-79](), [examples/lightning/training.py:1-105](), [examples/huggingface/training_multimodal.py:1-169](), [examples/alignment/run_orpo.py:1-35](), [examples/medusa/train.py:1-193](), [examples/huggingface/callback.py:1-230]()

---

# Page: HuggingFace and Lightning Examples

# HuggingFace and Lightning Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/huggingface/README.md](examples/huggingface/README.md)
- [examples/huggingface/callback.py](examples/huggingface/callback.py)
- [examples/huggingface/config/fsdp_config.json](examples/huggingface/config/fsdp_config.json)
- [examples/huggingface/launch_on_modal.py](examples/huggingface/launch_on_modal.py)
- [examples/huggingface/requirements.txt](examples/huggingface/requirements.txt)
- [examples/huggingface/run_benchmarks.sh](examples/huggingface/run_benchmarks.sh)
- [examples/huggingface/run_gemma.sh](examples/huggingface/run_gemma.sh)
- [examples/huggingface/run_llama.sh](examples/huggingface/run_llama.sh)
- [examples/huggingface/run_qwen.sh](examples/huggingface/run_qwen.sh)
- [examples/huggingface/run_qwen2_vl.sh](examples/huggingface/run_qwen2_vl.sh)
- [examples/huggingface/training.py](examples/huggingface/training.py)
- [examples/huggingface/training_multimodal.py](examples/huggingface/training_multimodal.py)
- [examples/lightning/README.md](examples/lightning/README.md)
- [examples/lightning/requirements.txt](examples/lightning/requirements.txt)
- [examples/lightning/training.py](examples/lightning/training.py)

</details>



This page documents the practical implementation of Liger Kernel within the HuggingFace and PyTorch Lightning ecosystems. It covers high-level integration patterns, multimodal training configurations, and efficiency monitoring via custom callbacks.

## Overview of Integration Examples

Liger Kernel provides end-to-end training scripts to demonstrate memory and throughput gains. These examples serve as templates for fine-tuning Large Language Models (LLMs) and Vision-Language Models (VLMs) using distributed strategies like FSDP and DeepSpeed.

### Integration Data Flow

The following diagram illustrates how Liger Kernel entities bridge the gap between standard training frameworks and optimized Triton kernels.

**Training Framework to Liger Kernel Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        USER_CONFIG["Training Config (e.g., use_liger=True)"]
        MODEL_ID["Model Name (e.g., Llama-3-8B)"]
    end

    subgraph "Code Entity Space (Implementation)"
        HF_TRAINER["transformers.Trainer / SFTTrainer"]
        PL_TRAINER["lightning.pytorch.Trainer"]
        
        AUTO_LIGER["AutoLigerKernelForCausalLM"]
        MONKEY_PATCH["monkey_patch.apply_liger_kernel_to_*"]
        
        EFF_CALLBACK["EfficiencyCallback"]
        
        subgraph "Optimized Kernels"
            LCE["LigerFusedLinearCrossEntropy"]
            RMS["LigerRMSNorm"]
        end
    end

    USER_CONFIG --> HF_TRAINER
    MODEL_ID --> AUTO_LIGER
    HF_TRAINER --> AUTO_LIGER
    PL_TRAINER --> AUTO_LIGER
    
    AUTO_LIGER -- "calls" --> MONKEY_PATCH
    MONKEY_PATCH -- "replaces modules with" --> LCE
    MONKEY_PATCH -- "replaces modules with" --> RMS
    
    HF_TRAINER -- "monitored by" --> EFF_CALLBACK
```
**Sources:** [examples/huggingface/training.py:46-56](), [examples/lightning/training.py:78-80](), [examples/huggingface/callback.py:92-106]()

---

## HuggingFace Trainer Integration

The HuggingFace integration utilizes `SFTTrainer` from the `trl` library combined with `AutoLigerKernelForCausalLM` to apply optimizations with a single line of code change.

### Key Components
- **`AutoLigerKernelForCausalLM`**: A wrapper around HuggingFace's `AutoModelForCausalLM` that automatically detects the model type and applies the corresponding Liger monkey patches [examples/huggingface/training.py:47-56]().
- **`EfficiencyCallback`**: A custom `TrainerCallback` that tracks step time, peak memory allocation, and throughput (tokens per second) [examples/huggingface/callback.py:92-106]().

### Efficiency Monitoring
To accurately track performance, the `EfficiencyCallback` requires:
1. `logging_steps=1` in `TrainingArguments` [examples/huggingface/callback.py:134-135]().
2. `--include_num_input_tokens_seen` to calculate throughput [examples/huggingface/callback.py:130-133]().

The callback calculates metrics like `step_peak_memory_allocated_MB` and `avg_tokens_per_second` by hooking into `on_step_begin` and `on_step_end` [examples/huggingface/callback.py:174-214]().

**Sources:** [examples/huggingface/training.py:65-75](), [examples/huggingface/callback.py:1-224]()

---

## PyTorch Lightning Integration

The Lightning example demonstrates using Liger Kernel within a `pl.LightningModule`.

### Implementation Pattern
The `LanguageModel` class overrides `configure_model` to initialize the model using `AutoLigerKernelForCausalLM` [examples/lightning/training.py:74-80](). This ensures that the model is patched before being wrapped by Lightning's distributed strategies (FSDP or DeepSpeed).

| Feature | Implementation Detail |
| :--- | :--- |
| **Model Loading** | Uses `AutoLigerKernelForCausalLM.from_pretrained` [examples/lightning/training.py:78-80]() |
| **Strategy Support** | Compatible with `FSDPStrategy` and `DeepSpeedStrategy` [examples/lightning/training.py:13-14]() |
| **Optimization** | Gradient checkpointing enabled for DeepSpeed paths [examples/lightning/training.py:83]() |

**Sources:** [examples/lightning/training.py:67-140]()

---

## Multimodal Training (Qwen2-VL)

Liger Kernel supports Vision-Language Models like Qwen2-VL, which present unique challenges due to high visual token counts.

### Vision Token Management
In `examples/huggingface/training_multimodal.py`, specific configurations are used to manage memory:
- **Pixel Limits**: `min_pixels` and `max_pixels` are calculated based on a fixed number of visual tokens (e.g., 256) to prevent OOM when processing high-resolution images [examples/huggingface/training_multimodal.py:35-43]().
- **Loss Masking**: The `collate_fn` explicitly masks out image token IDs (`image_token_id`) in the labels by setting them to `-100`, ensuring the loss is only computed on text responses [examples/huggingface/training_multimodal.py:145-150]().

### Patching Logic
The script calls `monkey_patch.apply_liger_kernel_to_qwen2_vl()` directly to ensure the specific multimodal RoPE and fused kernels are applied to the `Qwen2VLForConditionalGeneration` architecture [examples/huggingface/training_multimodal.py:50-54]().

**Sources:** [examples/huggingface/training_multimodal.py:27-64](), [examples/huggingface/training_multimodal.py:127-152]()

---

## Execution and Shell Scripts

The repository provides shell scripts tailored for specific models and hardware configurations.

### FSDP Configuration
Most HuggingFace examples use `torchrun` with FSDP `full_shard` and `auto_wrap` [examples/huggingface/run_qwen.sh:3-19](). The FSDP configuration is defined in `config/fsdp_config.json`.

### Model-Specific Scripts
- **Llama 3**: `run_llama.sh` - Optimizes Llama-3-8B.
- **Qwen 2**: `run_qwen.sh` - Configured for Qwen2-7B with large batch sizes (e.g., 48 per device on A100s) [examples/huggingface/run_qwen.sh:4-7]().
- **Gemma**: `run_gemma.sh` - Tailored for Gemma-7B-it [examples/huggingface/run_gemma.sh:4]().

### Benchmark Automation
The `run_benchmarks.sh` script automates the comparison between Liger-enabled and vanilla training across different batch sizes and model types, logging results for throughput and memory analysis [examples/huggingface/run_benchmarks.sh:17-52]().

**Sources:** [examples/huggingface/run_qwen.sh:1-22](), [examples/huggingface/run_benchmarks.sh:1-52](), [examples/huggingface/run_qwen2_vl.sh:1-22]()

---

# Page: Alignment and Speculative Decoding Examples

# Alignment and Speculative Decoding Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Examples.md](docs/Examples.md)
- [examples/alignment/run_orpo.py](examples/alignment/run_orpo.py)
- [examples/medusa/README.md](examples/medusa/README.md)
- [examples/medusa/callback.py](examples/medusa/callback.py)
- [examples/medusa/docs/images/Memory_Stage1_num_head_3.png](examples/medusa/docs/images/Memory_Stage1_num_head_3.png)
- [examples/medusa/docs/images/Memory_Stage1_num_head_5.png](examples/medusa/docs/images/Memory_Stage1_num_head_5.png)
- [examples/medusa/docs/images/Memory_Stage2_num_head_3.png](examples/medusa/docs/images/Memory_Stage2_num_head_3.png)
- [examples/medusa/docs/images/Memory_Stage2_num_head_5.png](examples/medusa/docs/images/Memory_Stage2_num_head_5.png)
- [examples/medusa/docs/images/Throughput_Stage1_num_head_3.png](examples/medusa/docs/images/Throughput_Stage1_num_head_3.png)
- [examples/medusa/docs/images/Throughput_Stage1_num_head_5.png](examples/medusa/docs/images/Throughput_Stage1_num_head_5.png)
- [examples/medusa/docs/images/Throughput_Stage2_num_head_3.png](examples/medusa/docs/images/Throughput_Stage2_num_head_3.png)
- [examples/medusa/docs/images/Throughput_Stage2_num_head_5.png](examples/medusa/docs/images/Throughput_Stage2_num_head_5.png)
- [examples/medusa/fsdp/acc-fsdp.conf](examples/medusa/fsdp/acc-fsdp.conf)
- [examples/medusa/medusa_util.py](examples/medusa/medusa_util.py)
- [examples/medusa/requirements.txt](examples/medusa/requirements.txt)
- [examples/medusa/scripts/llama3_8b_medusa.sh](examples/medusa/scripts/llama3_8b_medusa.sh)
- [examples/medusa/train.py](examples/medusa/train.py)

</details>



This page documents the integration of Liger Kernel into advanced LLM training workflows, specifically focusing on Alignment (ORPO) and Speculative Decoding (Medusa). These techniques often involve high memory overhead due to multiple decoding heads or complex loss calculations; Liger Kernel mitigates this by using fused kernels that avoid materializing large logit tensors.

## Medusa Speculative Decoding

Medusa is a framework that accelerates LLM generation by adding multiple decoding heads to the hidden states of a base model [examples/medusa/README.md:3-3](). Each head $k$ predicts the $(t+k+1)$-th token, while the original head predicts the $(t+1)$-th token [examples/medusa/README.md:5-5]().

### Implementation Detail

The Medusa integration utilizes `LigerFusedLinearCrossEntropyLoss` to handle the massive vocabulary size (e.g., 128k for Llama-3) across multiple heads without encountering Out-of-Memory (OOM) errors [examples/medusa/README.md:7-7]().

#### Key Components

*   **`MedusaConfig`**: Extends `PretrainedConfig` to include parameters for the number of heads and layers [examples/medusa/medusa_util.py:16-39]().
*   **`ResBlock`**: A residual block consisting of a `nn.Linear` layer followed by a `SiLU` activation, used within the Medusa heads [examples/medusa/medusa_util.py:41-70]().
*   **`add_medusa_heads`**: A utility function that patches a base model by adding a `nn.ModuleList` of Medusa heads and overriding the `forward` method [examples/medusa/medusa_util.py:87-129]().

### Medusa Data and Logic Flow

The following diagram illustrates how hidden states are processed through multiple Medusa heads and how Liger Kernel optimizes the loss calculation.

**Medusa Training Flow with Liger Kernel**

```mermaid
graph TD
    subgraph "Base Model Architecture"
        Input["input_ids"] --> Backbone["Base Model Backbone"]
        Backbone --> Hidden["hidden_states"]
    end

    subgraph "Medusa Heads [ModuleList]"
        Hidden --> Head0["Head 0 (Base LM Head)"]
        Hidden --> Head1["Medusa Head 1"]
        Hidden --> HeadK["Medusa Head K"]
    end

    subgraph "Loss Calculation (liger_kernel optimized)"
        Head0 -- "hidden_states + weight" --> LigerCE0["LigerFusedLinearCrossEntropyLoss"]
        Head1 -- "hidden_states + weight" --> LigerCE1["LigerFusedLinearCrossEntropyLoss"]
        HeadK -- "hidden_states + weight" --> LigerCEK["LigerFusedLinearCrossEntropyLoss"]
    end

    LigerCE0 --> TotalLoss["Weighted Total Loss"]
    LigerCE1 --> TotalLoss
    LigerCEK --> TotalLoss
    
    TotalLoss --> Backprop["In-place Gradient Calculation"]

    style LigerCE0 stroke-dasharray: 5 5
    style LigerCE1 stroke-dasharray: 5 5
    style LigerCEK stroke-dasharray: 5 5
```
**Sources:** [examples/medusa/medusa_util.py:104-118](), [examples/medusa/medusa_util.py:182-217](), [examples/medusa/README.md:7-7]()

### Training Configuration

Training is typically split into two stages:
1.  **Stage 1**: Backbone model is frozen; only Medusa heads are trained [examples/medusa/README.md:37-37]().
2.  **Stage 2**: Full model fine-tuning where both backbone and heads are updated [examples/medusa/README.md:61-61]().

The training script `train.py` supports FSDP via `accelerate` and provides a `use_liger` flag to toggle the kernel optimizations [examples/medusa/train.py:102-105](), [examples/medusa/scripts/llama3_8b_medusa.sh:22-25]().

**Sources:** [examples/medusa/README.md:35-71](), [examples/medusa/scripts/llama3_8b_medusa.sh:45-53]()

---

## Alignment: ORPO (Odds Ratio Preference Optimization)

Liger Kernel provides a specialized `LigerORPOTrainer` to optimize the ORPO alignment algorithm. ORPO eliminates the need for a separate reference model during preference optimization, but still requires calculating logits for both "chosen" and "rejected" responses, which is memory-intensive.

### Implementation

The example `run_orpo.py` demonstrates how to use `LigerORPOTrainer` with Llama 3.2 models. By using the Liger variant of the trainer, memory usage is reduced by approximately 50% [examples/alignment/run_orpo.py:8-8](), [docs/Examples.md:9-9]().

**Alignment Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Pref["Preference Data (TL;DR)"]
        Chosen["Chosen Response"]
        Rejected["Rejected Response"]
    end

    subgraph "Code Entity Space"
        LigerTrainer["LigerORPOTrainer"]
        LigerTrainer -- "loads" --> Dataset["load_dataset('trl-lib/tldr-preference')"]
        LigerTrainer -- "uses" --> ORPOConfig["ORPOConfig"]
        LigerTrainer -- "patches" --> Llama["AutoModelForCausalLM ('Llama-3.2-1B')"]
    end

    Pref -.-> Dataset
    Chosen -.-> LigerTrainer
    Rejected -.-> LigerTrainer
```
**Sources:** [examples/alignment/run_orpo.py:3-33](), [docs/Examples.md:9-9]()

### ORPO Example Configuration

| Parameter | Value | File Reference |
| :--- | :--- | :--- |
| **Model** | `meta-llama/Llama-3.2-1B-Instruct` | [examples/alignment/run_orpo.py:11-11]() |
| **Trainer** | `LigerORPOTrainer` | [examples/alignment/run_orpo.py:33-33]() |
| **Dataset** | `trl-lib/tldr-preference` | [examples/alignment/run_orpo.py:22-22]() |
| **Batch Size** | 32 | [examples/alignment/run_orpo.py:28-28]() |
| **Dtype** | `torch.bfloat16` | [examples/alignment/run_orpo.py:12-12]() |

---

## Alignment Examples Directory

The `examples/alignment/` directory serves as a repository for memory-efficient alignment scripts. These examples typically leverage the `liger_kernel.transformers.trainer` module to provide drop-in replacements for standard Hugging Face/TRL trainers.

### Efficiency Monitoring

Both Medusa and Alignment examples often include the `EfficiencyCallback` to track performance metrics:
*   **Throughput**: Measured in tokens per second (TPS) [examples/medusa/callback.py:87-94]().
*   **Memory**: Peak memory allocated and reserved in MB [examples/medusa/callback.py:76-85]().
*   **MFU**: Model Flops Utilization [examples/medusa/callback.py:97-104]().

**Sources:** [examples/medusa/callback.py:106-121](), [examples/medusa/train.py:31-31]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmark/data/all_benchmark_data.csv](benchmark/data/all_benchmark_data.csv)
- [benchmark/scripts/benchmark_attn_res.py](benchmark/scripts/benchmark_attn_res.py)
- [liger_cute_kernels/csrc/core/src/moe/mlp3.cuh](liger_cute_kernels/csrc/core/src/moe/mlp3.cuh)
- [liger_cute_kernels/csrc/core/src/moe/mlp4.cuh](liger_cute_kernels/csrc/core/src/moe/mlp4.cuh)
- [liger_cute_kernels/csrc/core/src/moe/mlp_bwd.cuh](liger_cute_kernels/csrc/core/src/moe/mlp_bwd.cuh)
- [liger_cute_kernels/csrc/core/src/moe/moe_bwd.cu](liger_cute_kernels/csrc/core/src/moe/moe_bwd.cu)
- [liger_cute_kernels/csrc/core/src/moe/moe_dispatch_configs_sm100.cuh](liger_cute_kernels/csrc/core/src/moe/moe_dispatch_configs_sm100.cuh)
- [liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tune_configs.hpp](liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tune_configs.hpp)
- [liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tuning_configs_multi_sm100.cuh](liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tuning_configs_multi_sm100.cuh)
- [liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tuning_configs_single_sm100.cuh](liger_cute_kernels/csrc/core/src/moe/moe_fwd_bwd_tuning_configs_single_sm100.cuh)
- [liger_cute_kernels/csrc/core/src/moe/tune/tune_moe_fwd_bwd.cu](liger_cute_kernels/csrc/core/src/moe/tune/tune_moe_fwd_bwd.cu)
- [liger_cute_kernels/tests/cpp/test_mlp3.cu](liger_cute_kernels/tests/cpp/test_mlp3.cu)
- [liger_cute_kernels/tests/cpp/test_mlp4.cu](liger_cute_kernels/tests/cpp/test_mlp4.cu)
- [src/liger_kernel/chunked_loss/cpo_loss.py](src/liger_kernel/chunked_loss/cpo_loss.py)
- [src/liger_kernel/chunked_loss/dpo_loss.py](src/liger_kernel/chunked_loss/dpo_loss.py)
- [src/liger_kernel/chunked_loss/fused_linear_ppo.py](src/liger_kernel/chunked_loss/fused_linear_ppo.py)
- [src/liger_kernel/chunked_loss/fused_linear_preference.py](src/liger_kernel/chunked_loss/fused_linear_preference.py)
- [src/liger_kernel/chunked_loss/grpo_loss.py](src/liger_kernel/chunked_loss/grpo_loss.py)
- [src/liger_kernel/chunked_loss/orpo_loss.py](src/liger_kernel/chunked_loss/orpo_loss.py)
- [src/liger_kernel/chunked_loss/simpo_loss.py](src/liger_kernel/chunked_loss/simpo_loss.py)
- [src/liger_kernel/ops/__init__.py](src/liger_kernel/ops/__init__.py)
- [src/liger_kernel/ops/backends/_ascend/ops/__init__.py](src/liger_kernel/ops/backends/_ascend/ops/__init__.py)
- [src/liger_kernel/ops/backends/_ascend/ops/fused_neighborhood_attention.py](src/liger_kernel/ops/backends/_ascend/ops/fused_neighborhood_attention.py)
- [src/liger_kernel/ops/backends/_ascend/ops/group_norm.py](src/liger_kernel/ops/backends/_ascend/ops/group_norm.py)
- [src/liger_kernel/ops/backends/_ascend/ops/mhc.py](src/liger_kernel/ops/backends/_ascend/ops/mhc.py)
- [src/liger_kernel/ops/cross_entropy.py](src/liger_kernel/ops/cross_entropy.py)
- [src/liger_kernel/ops/fused_linear_cross_entropy.py](src/liger_kernel/ops/fused_linear_cross_entropy.py)
- [src/liger_kernel/ops/geglu.py](src/liger_kernel/ops/geglu.py)
- [src/liger_kernel/ops/grpo_loss.py](src/liger_kernel/ops/grpo_loss.py)
- [src/liger_kernel/ops/rms_norm.py](src/liger_kernel/ops/rms_norm.py)
- [src/liger_kernel/ops/swiglu.py](src/liger_kernel/ops/swiglu.py)
- [src/liger_kernel/ops/utils.py](src/liger_kernel/ops/utils.py)
- [src/liger_kernel/transformers/__init__.py](src/liger_kernel/transformers/__init__.py)
- [src/liger_kernel/transformers/cross_entropy.py](src/liger_kernel/transformers/cross_entropy.py)
- [src/liger_kernel/transformers/functional.py](src/liger_kernel/transformers/functional.py)
- [src/liger_kernel/transformers/fused_linear_cross_entropy.py](src/liger_kernel/transformers/fused_linear_cross_entropy.py)
- [src/liger_kernel/transformers/grpo_loss.py](src/liger_kernel/transformers/grpo_loss.py)
- [src/liger_kernel/transformers/monkey_patch.py](src/liger_kernel/transformers/monkey_patch.py)
- [src/liger_kernel/transformers/rms_norm.py](src/liger_kernel/transformers/rms_norm.py)
- [test/chunked_loss/test_cpo_loss.py](test/chunked_loss/test_cpo_loss.py)
- [test/chunked_loss/test_dpo_loss.py](test/chunked_loss/test_dpo_loss.py)
- [test/chunked_loss/test_grpo_loss.py](test/chunked_loss/test_grpo_loss.py)
- [test/chunked_loss/test_orpo_loss.py](test/chunked_loss/test_orpo_loss.py)
- [test/chunked_loss/test_simpo_loss.py](test/chunked_loss/test_simpo_loss.py)
- [test/convergence/bf16/test_mini_models.py](test/convergence/bf16/test_mini_models.py)
- [test/convergence/bf16/test_mini_models_multimodal.py](test/convergence/bf16/test_mini_models_multimodal.py)
- [test/convergence/bf16/test_mini_models_with_logits.py](test/convergence/bf16/test_mini_models_with_logits.py)
- [test/convergence/fp32/test_mini_models.py](test/convergence/fp32/test_mini_models.py)
- [test/convergence/fp32/test_mini_models_multimodal.py](test/convergence/fp32/test_mini_models_multimodal.py)
- [test/convergence/fp32/test_mini_models_with_logits.py](test/convergence/fp32/test_mini_models_with_logits.py)
- [test/transformers/test_attn_res.py](test/transformers/test_attn_res.py)
- [test/transformers/test_cross_entropy.py](test/transformers/test_cross_entropy.py)
- [test/transformers/test_fused_linear_cross_entropy.py](test/transformers/test_fused_linear_cross_entropy.py)
- [test/transformers/test_grpo_loss.py](test/transformers/test_grpo_loss.py)
- [test/transformers/test_monkey_patch.py](test/transformers/test_monkey_patch.py)
- [test/transformers/test_rms_norm.py](test/transformers/test_rms_norm.py)
- [test/utils.py](test/utils.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout Liger Kernel. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the optimization suite.

## Core Concepts

### Chunking Strategy
A fundamental memory optimization technique used in Liger Kernel to reduce the peak memory footprint of large tensors (like logits) during the forward and backward passes. Instead of materializing a full `[Batch * Sequence, Vocab]` tensor, the operation is partitioned into smaller chunks.

*   **Implementation**: In `LigerFusedLinearCrossEntropyLoss`, the input is processed in segments. For each chunk, Liger computes the linear projection, calculates the loss and gradients, and then discards the materialized logits before moving to the next chunk [src/liger_kernel/ops/fused_linear_cross_entropy.py:60-70]().
*   **inc_factor**: A calculated ratio `(V + H - 1) // H` used to determine the optimal chunk size to keep memory consumption roughly equivalent to the input activation size [src/liger_kernel/ops/fused_linear_cross_entropy.py:68-69]().

### Monkey Patching
The mechanism by which Liger Kernel replaces standard HuggingFace Transformer modules with optimized Triton-based versions at runtime without requiring manual model code modification.

*   **Registry**: The `MODEL_TYPE_TO_APPLY_LIGER_FN` dictionary maps model types (e.g., "llama", "qwen2") to specific patching functions [src/liger_kernel/transformers/monkey_patch.py:43]().
*   **Binding**: Liger uses `_bind_method_to_module` to dynamically attach new `forward` methods to existing class instances, ensuring `self` is correctly passed [src/liger_kernel/transformers/monkey_patch.py:63-65]().

### Online Softmax
An optimized softmax algorithm (based on the "Online Normalizer" approach) that computes the max and sum of exponentials in a single pass (or fewer passes than standard softmax) to improve hardware utilization and numerical stability.

*   **Logic**: Implemented within the Triton kernels to avoid multiple global memory accesses [src/liger_kernel/ops/cross_entropy.py:135-140]().

---

## Codebase Terminology

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **LCE** | Short for **Linear Cross Entropy**. Refers to the fused operation where the final `lm_head` linear layer and the `CrossEntropyLoss` are computed together. | [src/liger_kernel/transformers/model/llama.py:23]() |
| **mMRoPE** | **Multimodal Rotary Positional Embedding**. A variant of RoPE used in models like Qwen2-VL to handle positional encoding across multiple dimensions (time, height, width). | [src/liger_kernel/transformers/monkey_patch.py:32]() |
| **Z-Loss** | An auxiliary loss term `log(sum(exp(logits)))^2` used to encourage the log-sum-exp to be close to zero, improving training stability in large-scale models. | [src/liger_kernel/ops/cross_entropy.py:82]() |
| **Softcapping** | A technique (often used in Gemma 2) that scales logits using a `tanh` function to prevent them from growing too large: `softcap * tanh(logits / softcap)`. | [src/liger_kernel/ops/cross_entropy.py:84]() |
| **DTensor** | **Distributed Tensor**. Used in PyTorch FSDP2/DeviceMesh. Liger kernels include defensive checks to handle these specialized tensor types. | [src/liger_kernel/ops/rms_norm.py:46-49]() |

---

## Architecture Diagrams

### From Natural Language to Code: The Patching System
This diagram maps the high-level concept of "Applying Liger to a Model" to the specific code entities responsible for the transformation.

```mermaid
graph TD
    subgraph "Natural Language Concept"
        A["'Apply Liger to Llama'"]
    end

    subgraph "Code Entity Space"
        B["apply_liger_kernel_to_llama()"]
        C["MODEL_TYPE_TO_APPLY_LIGER_FN"]
        D["_patch_rms_norm_module()"]
        E["llama_lce_forward()"]
        F["LigerRMSNorm.forward"]
    end

    A --> B
    B --> C
    B -- "Patches Norms" --> D
    D -- "Replaces with" --> F
    B -- "Patches LM Head" --> E
```
**Sources:** [src/liger_kernel/transformers/monkey_patch.py:23-43](), [src/liger_kernel/transformers/monkey_patch.py:68-101]()

### Data Flow: Fused Linear Cross Entropy (LCE)
This diagram bridges the mathematical concept of Cross Entropy to the Liger implementation, showing how chunking and Triton kernels interact.

```mermaid
graph LR
    subgraph "Mathematical Space"
        Input["Input (X)"]
        Weight["Weight (W)"]
        Target["Target (Y)"]
        Softmax["Softmax(XW)"]
        Loss["-log(Softmax)"]
    end

    subgraph "Liger Implementation Space"
        LCE["fused_linear_cross_entropy_forward"]
        Chunk["Chunk Loop (num_chunks)"]
        Kernel["liger_cross_entropy_kernel (Triton)"]
        Grad["grad_input / grad_weight"]
    end

    Input --> LCE
    Weight --> LCE
    LCE --> Chunk
    Chunk -- "Materialize Logits Chunk" --> Kernel
    Kernel -- "Compute Loss/Grad" --> Grad
    Kernel -- "Online Softmax" --> Softmax
```
**Sources:** [src/liger_kernel/ops/fused_linear_cross_entropy.py:21-108](), [src/liger_kernel/ops/cross_entropy.py:30-60]()

---

## Hardware Backends & Precision

### Backends
*   **Ascend NPU**: Optimized implementations for Huawei Ascend hardware, utilizing specific tiling and memory management strategies (e.g., `ub_manager`).
    *   **Source**: [src/liger_kernel/ops/backends/_ascend/ops/__init__.py:1-15]()
*   **CuTile / CuTe**: Backends leveraging NVIDIA's Cutlass DSL for high-performance kernels on Hopper (SM90) and Blackwell (SM100) architectures.

### Precision Modes
*   **Casting Mode**: Defines how normalization layers handle precision.
    *   `LLAMA`: Computes `rstd` in FP32, but performs weight multiplication in the original dtype [src/liger_kernel/ops/rms_norm.py:97-99]().
    *   `GEMMA`: Computes the entire operation in FP32 and casts back at the end [src/liger_kernel/ops/rms_norm.py:101-104]().
*   **accum_dtype**: The data type used for accumulating gradients in the backward pass, typically `torch.float32` to maintain numerical stability during large-scale training [src/liger_kernel/ops/fused_linear_cross_entropy.py:74-81]().

---

## Testing & QA Jargon

*   **MiniModel**: A scaled-down version of a transformer model (e.g., 2 layers, small hidden size) used for fast convergence testing and gradient verification.
    *   **Source**: [test/utils.py:65](), [test/convergence/fp32/test_mini_models.py:65]()
*   **assert_verbose_allclose**: A specialized assertion utility that provides detailed indices and values when two tensors fail the `allclose` check, aiding in debugging kernel precision issues.
    *   **Source**: [test/utils.py:148-208]()
*   **Revert Functions**: Utilities used in the test suite to undo monkey patches and return a model to its original HuggingFace implementation to ensure clean state between tests.
    *   **Source**: [test/convergence/fp32/test_mini_models.py:70-105]()