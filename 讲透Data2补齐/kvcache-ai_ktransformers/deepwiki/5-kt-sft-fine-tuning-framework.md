<!-- source: DeepWiki mcp.deepwiki.com · repo kvcache-ai/ktransformers · page 5 kt-sft: Fine-Tuning Framework · fetched 2026-11-22 -->

# kt-sft: Fine-Tuning Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_ZH.md](README_ZH.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md](doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md](doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md)
- [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md](doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md)
- [doc/en/SFT/README.md](doc/en/SFT/README.md)
- [doc/en/SFT/injection_tutorial.md](doc/en/SFT/injection_tutorial.md)
- [doc/en/kt-kernel/README.md](doc/en/kt-kernel/README.md)
- [doc/en/kt-kernel/kt-cli.md](doc/en/kt-kernel/kt-cli.md)
- [doc/en/kt-kernel/kt-kernel_intro.md](doc/en/kt-kernel/kt-kernel_intro.md)

</details>



## Purpose and Scope

The `kt-sft` module is KTransformers' fine-tuning framework that enables efficient LoRA-based training of ultra-large MoE models on consumer hardware. It acts as a pluggable backend for LLaMA-Factory, implementing heterogeneous CPU-GPU training strategies to fine-tune models like DeepSeek-V3 (671B parameters) using only 2-4 RTX 4090 GPUs [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:18-24]().

This page provides an architectural overview of the fine-tuning system. For specific implementation details, see:
- **Architecture details and design patterns**: [Architecture Overview](#5.1)
- **LLaMA-Factory integration mechanics**: [LLaMA-Factory Integration](#5.2)
- **YAML configuration and optimization rules**: [Training Configuration](#5.3)
- **LoRA Adapter Management**: [LoRA Adapter Management](#5.4)
- **DPO Training workflow**: [DPO Training](#5.5)

For inference-related features, see [kt-kernel: Inference Engine](#4). For operator injection mechanisms shared between training and inference, see [Optimization Rules (YAML)](#10.1).

---

## System Architecture

The `kt-sft` framework is designed as a backend module that integrates with LLaMA-Factory's training orchestration. LLaMA-Factory handles high-level concerns (data processing, training loops, configuration management), while `kt-sft` provides the low-level operator implementations that enable heterogeneous execution [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:24-26]().

**Diagram 1: kt-sft Integration with LLaMA-Factory**

```mermaid
graph TB
    subgraph "LLaMA-Factory_Layer"
        ["Config: YAML Configuration"]
        ["DataProc: Data Processing"]
        ["TrainLoop: transformers.Trainer"]
    end
    
    subgraph "kt-sft_Backend"
        ["KTrainer: Custom Trainer"]
        ["OptRules: YAML Injection Rules"]
        
        subgraph "Attention_Path"
            ["KTLinearLora: Inherits KTransformersLinear + LoraLayer"]
            ["LoRAParams: lora_A, lora_B matrices"]
        end
        
        subgraph "MoE_Path"
            ["AutogradFunc: KSFTExpertsCPU"]
            ["CPPBackend: pybind11 Extension"]
            ["AMXKernel: AMXBF16 / AMXINT8 / llamafile"]
        end
    end
    
    subgraph "Execution_Hardware"
        ["GPU: Attention + LoRA"]
        ["CPU: Offloaded MoE Experts"]
    end
    
    ["Config"] --> ["KTrainer"]
    ["DataProc"] --> ["TrainLoop"]
    ["TrainLoop"] --> ["KTrainer"]
    
    ["KTrainer"] --> ["OptRules"]
    ["OptRules"] --> ["KTLinearLora"]
    ["OptRules"] --> ["AutogradFunc"]
    
    ["KTLinearLora"] --> ["LoRAParams"]
    ["AutogradFunc"] --> ["CPPBackend"]
    ["CPPBackend"] --> ["AMXKernel"]
    
    ["KTLinearLora"] --> ["GPU"]
    ["AutogradFunc"] --> ["CPU"]
```
**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:45-50](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:66-77]()

---

## Core Components

### KTrainer: Custom Training Orchestrator

The `KTrainer` class extends `transformers.Trainer` to implement explicit layer placement instead of standard DataParallel. When `USE_KT=1` is set, it [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:81-88]():

1. **Prevents automatic model-to-device transfer**: Blocks the default `.to(device)` call that would copy the entire model to a single GPU.
2. **Applies YAML-based placement rules**: Uses the `kt_optimize_rule` file to assign each layer to a specific device (`cuda:0`, `cuda:1`, or `cpu`).
3. **Manages construction**: Layers are constructed directly on the target device to avoid extra copies [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:87-88]().

### LoRA Integration for Attention Layers

**Diagram 2: KTransformersLinearLora Class Hierarchy**

```mermaid
classDiagram
    class BaseInjectedModule {
        <<ktransformers>>
        +inject_forward()
    }
    
    class KTransformersLinear {
        <<ktransformers>>
        +prefill_linear()
        +generate_linear()
    }
    
    class LoraLayer {
        <<peft>>
        +lora_A
        +lora_B
    }
    
    class KTransformersLinearLora {
        <<kt-sft>>
        +forward()
        +prefill_linear_lora()
    }
    
    BaseInjectedModule <|-- KTransformersLinear
    KTransformersLinear <|-- KTransformersLinearLora
    LoraLayer <|-- KTransformersLinearLora
```
**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:51-62](), [doc/en/SFT/injection_tutorial.md:61-68]()

The `KTransformersLinearLora` class achieves dual inheritance to combine KTransformers optimizations (prefill/generate kernels) with LoRA trainability (low-rank matrices A and B) [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:53-56]().

### MoE Operator Encapsulation

MoE layers are wrapped as a differentiable black-box node (`KSFTExpertsCPU`) in PyTorch's computation graph using a custom Autograd Function [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:68-71]().

1. **Upstream**: The MoE layer behaves like a standard `nn.Module` with gradients.
2. **Downstream**: Calls C++ extensions for forward/backward passes.
3. **Backward Optimizations**: Pre-computes weight transposes ($W^\top$) and caches intermediate activations (e.g., expert projections) to reduce recomputation during the backward pass [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:76-79]().

---

## Training Workflow

**Diagram 3: End-to-End Training Data Flow**

```mermaid
sequenceDiagram
    participant User
    participant LF as LLaMA-Factory CLI
    participant KT as KTrainer
    participant GPU as GPU (Attention + LoRA)
    participant CPU as CPU (MoE Experts)
    
    User->>LF: accelerate launch src/train.py --use_kt true
    LF->>KT: Initialize with kt_optimize_rule
    
    Note over KT,CPU: Initialization Phase
    KT->>GPU: Construct Attention layers (CUDA)
    KT->>CPU: Construct MoE Experts (CPU)
    
    Note over KT,CPU: Training Step
    KT->>GPU: Forward pass (Attention + LoRA A/B)
    GPU->>CPU: Transfer hidden states
    CPU->>CPU: Forward pass (Experts via AMX/llamafile)
    CPU->>GPU: Transfer outputs
    GPU->>GPU: Compute Loss & Backward
    CPU->>CPU: Backward pass (Using cached Wᵀ)
    
    KT->>User: Save adapter_model.safetensors
```
**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:81-88](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:76-79](), [README_ZH.md:107-111]()

---

## Performance Characteristics

| Model | Backend | Throughput | GPU Memory |
|-------|---------|------------|------------|
| DeepSeek-V2-Lite 14B | HuggingFace | 303.58 token/s | 32.12 GB |
| DeepSeek-V2-Lite 14B | Unsloth | 455.37 token/s | 9.64 GB |
| DeepSeek-V2-Lite 14B | **KTransformers** | **530.38 token/s** | **6.08 GB** |
| DeepSeek-V3 671B | **KTransformers** | **40.35 token/s** | **70 GB** (Total) |

**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_User-Guide.md:30-35](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:30-35]()

---

## Configuration Summary

Training is controlled through YAML configuration. Key parameters include:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `use_kt` | Enable KTransformers backend | `true` |
| `kt_optimize_rule` | Path to placement strategy YAML | `qwen3_5moe_lora_sft_kt.yaml` |
| `backend` | CPU computation backend | `AMXBF16`, `llamafile` |
| `finetuning_type` | Training method | `lora` |

**Sources:** [doc/en/SFT/KTransformers-Fine-Tuning_Quick-Start.md:112-115](), [doc/en/SFT/KTransformers-Fine-Tuning_Developer-Technical-Notes.md:71](), [doc/en/SFT/injection_tutorial.md:20-31]()

For details on installation and environment setup, see [Installation](#2.1).

---

