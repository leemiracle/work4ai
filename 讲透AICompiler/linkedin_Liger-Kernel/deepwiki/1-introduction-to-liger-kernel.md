<!-- source: DeepWiki mcp.deepwiki.com · repo linkedin/Liger-Kernel · page 1 Introduction to Liger Kernel · fetched 2026-11-17 -->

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

