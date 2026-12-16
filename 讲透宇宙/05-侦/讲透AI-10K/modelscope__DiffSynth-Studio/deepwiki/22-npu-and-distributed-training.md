<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 22 NPU and Distributed Training · fetched 2026-11-19 -->

# NPU and Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/core/device/__init__.py](diffsynth/core/device/__init__.py)
- [diffsynth/core/device/npu_compatible_device.py](diffsynth/core/device/npu_compatible_device.py)
- [diffsynth/core/npu_patch/npu_fused_operator.py](diffsynth/core/npu_patch/npu_fused_operator.py)
- [diffsynth/core/vram/layers.py](diffsynth/core/vram/layers.py)
- [docs/en/Pipeline_Usage/GPU_support.md](docs/en/Pipeline_Usage/GPU_support.md)
- [docs/en/Pipeline_Usage/Setup.md](docs/en/Pipeline_Usage/Setup.md)
- [docs/zh/Pipeline_Usage/GPU_support.md](docs/zh/Pipeline_Usage/GPU_support.md)
- [docs/zh/Pipeline_Usage/Setup.md](docs/zh/Pipeline_Usage/Setup.md)
- [examples/flux/model_training/special/npu_training/FLUX.1-Kontext-dev-NPU.sh](examples/flux/model_training/special/npu_training/FLUX.1-Kontext-dev-NPU.sh)
- [examples/flux/model_training/special/npu_training/FLUX.1-dev-NPU.sh](examples/flux/model_training/special/npu_training/FLUX.1-dev-NPU.sh)
- [examples/qwen_image/model_training/special/npu_training/Qwen-Image-Edit-2509-LoRA-NPU.sh](examples/qwen_image/model_training/special/npu_training/Qwen-Image-Edit-2509-LoRA-NPU.sh)
- [examples/qwen_image/model_training/special/npu_training/Qwen-Image-Edit-2509-NPU.sh](examples/qwen_image/model_training/special/npu_training/Qwen-Image-Edit-2509-NPU.sh)
- [examples/qwen_image/model_training/special/npu_training/Qwen-Image-LoRA-NPU.sh](examples/qwen_image/model_training/special/npu_training/Qwen-Image-LoRA-NPU.sh)
- [examples/wanvideo/model_training/special/npu_training/Wan2.1-T2V-14B-NPU.sh](examples/wanvideo/model_training/special/npu_training/Wan2.1-T2V-14B-NPU.sh)
- [examples/wanvideo/model_training/special/npu_training/Wan2.2-T2V-A14B-NPU.sh](examples/wanvideo/model_training/special/npu_training/Wan2.2-T2V-A14B-NPU.sh)
- [examples/wanvideo/model_training/special/npu_training/Wan2.2-VACE-Fun-A14B-NPU.sh](examples/wanvideo/model_training/special/npu_training/Wan2.2-VACE-Fun-A14B-NPU.sh)
- [examples/z_image/model_training/special/npu_training/Z-Image-Turbo-NPU.sh](examples/z_image/model_training/special/npu_training/Z-Image-Turbo-NPU.sh)

</details>



This page provides a high-level overview of Ascend NPU support and distributed training capabilities in DiffSynth-Studio. It details the device abstraction layer that enables unified code across CUDA, NPU, and CPU backends, as well as the Unified Sequence Parallel (USP) system for large-scale model processing.

## Overview

DiffSynth-Studio is designed to be hardware-agnostic, supporting NVIDIA GPUs, AMD GPUs (via ROCm), and Ascend NPUs. The framework provides a unified interface for both inference and training, allowing users to switch between hardware backends with minimal code changes.

For detailed technical documentation on these topics, see the following child pages:
- **[NPU Support](#22.1)**: Details on `torch_npu` integration, device detection, environment variables, and model-specific NPU parameters.
- **[Unified Sequence Parallel (USP)](#22.2)**: Technical deep-dive into xFuser integration, sequence chunking, distributed attention (Ring/Ulysses), and RoPE handling for long-context models.

---

## Device Abstraction Layer

The codebase utilizes a device abstraction layer to handle hardware differences. This system automatically detects the available backend and configures the appropriate communication protocols (NCCL for CUDA, HCCL for NPU).

### Device Detection Flow

The following diagram illustrates how the system identifies the hardware environment and selects the corresponding distributed backend using utilities from `diffsynth.core.device`.

**Diagram: Device and Backend Selection Logic**
```mermaid
graph TD
    subgraph "diffsynth.core.device.npu_compatible_device"
        Start["get_available_device_type()"]
        CheckCUDA{"torch.cuda.is_available()"}
        CheckNPU{"import torch_npu success?"}
        
        ReturnCUDA["Return 'cuda'"]
        ReturnNPU["Return 'npu'"]
        ReturnCPU["Return 'cpu'"]
        
        BackendCall["parse_nccl_backend(device_type)"]
        IsNPU{"device_type == 'npu'"}
        HCCL["Return 'hccl'"]
        NCCL["Return 'nccl'"]
    end

    Start --> CheckCUDA
    CheckCUDA -- "Yes" --> ReturnCUDA
    CheckCUDA -- "No" --> CheckNPU
    CheckNPU -- "Yes" --> ReturnNPU
    CheckNPU -- "No" --> ReturnCPU
    
    ReturnNPU --> BackendCall
    ReturnCUDA --> BackendCall
    BackendCall --> IsNPU
    IsNPU -- "Yes" --> HCCL
    IsNPU -- "No" --> NCCL
```
**Sources:** [diffsynth/core/device/npu_compatible_device.py:1-40](), [diffsynth/core/device/__init__.py:1-3]()

---

## NPU Integration and Performance

Running models on Ascend NPU typically requires changing the device string from `"cuda"` to `"npu"` in the pipeline configuration [docs/en/Pipeline_Usage/GPU_support.md:16-17](). The `AutoTorchModule` and `AutoWrappedModule` classes handle the transition between devices during the VRAM state transitions (offload, onload, preparing, computation) [diffsynth/core/vram/layers.py:8-105]().

### NPU-Specific Optimizations
*   **Memory Management**: Scripts enable virtual memory features via `export PYTORCH_NPU_ALLOC_CONF=expandable_segments:True` [docs/en/Pipeline_Usage/GPU_support.md:75-78]().
*   **CPU Affinity**: Performance is optimized using `export CPU_AFFINITY_CONF=1` for kernel binding [docs/en/Pipeline_Usage/GPU_support.md:80-86]().
*   **Initialization**: Large models like **Wan 14B** and **Qwen-Image** require `--initialize_model_on_cpu` to avoid OOM during the initial model construction phase [docs/en/Pipeline_Usage/GPU_support.md:89-93](), [examples/wanvideo/model_training/special/npu_training/Wan2.2-T2V-A14B-NPU.sh:21-21]().
*   **Fused Operators**: The `Z-Image` series supports `--enable_npu_patch` to replace standard operators (like `RMSNorm` and `RotaryEmbedding`) with NPU-optimized fusion operators [docs/en/Pipeline_Usage/GPU_support.md:94-94](), [diffsynth/core/npu_patch/npu_fused_operator.py:9-30]().

For details on NPU setup and specific parameters, see [NPU Support](#22.1).

---

## Distributed Training and USP

DiffSynth-Studio supports distributed training through `accelerate` and `DeepSpeed` (specifically ZeRO-2 and ZeRO-3) [examples/qwen_image/model_training/special/npu_training/Qwen-Image-Edit-2509-NPU.sh:7-7](). For high-resolution video or large DiT models, it integrates **Unified Sequence Parallel (USP)**.

### USP Architecture

USP partitions the sequence dimension of Transformer/DiT blocks across multiple NPUs or GPUs. This allows processing of sequences (like those in **Wan2.1**) that exceed the memory of a single device.

**Diagram: Distributed Training Integration**
```mermaid
graph LR
    subgraph "Training Launch"
        ACC["accelerate launch"]
        SH["npu_training/*.sh"]
    end

    subgraph "Hardware Backend"
        NPU["torch_npu"]
        HCCL["HCCL Backend"]
    end

    subgraph "Optimization Strategies"
        USP["Unified Sequence Parallel"]
        ZERO["DeepSpeed ZeRO-3"]
        GC["Gradient Checkpointing"]
    end

    SH --> ACC
    ACC --> NPU
    NPU --> HCCL
    ACC --> USP
    ACC --> ZERO
    ACC --> GC
```
**Sources:** [examples/qwen_image/model_training/special/npu_training/Qwen-Image-Edit-2509-NPU.sh:2-22](), [docs/en/Pipeline_Usage/GPU_support.md:61-66](), [examples/flux/model_training/special/npu_training/FLUX.1-dev-NPU.sh:6-17]()

USP utilizes external libraries like `xDiT` and `long-context-attention` to implement efficient Ring and Ulysses attention patterns [docs/en/Pipeline_Usage/GPU_support.md:61-66]().

For details on sequence chunking and distributed attention implementation, see [Unified Sequence Parallel (USP)](#22.2).

---

## Related Documentation
*   [VRAM Management and Optimization](#5) — For details on `AutoTorchModule` and memory states.
*   [Multi-Device Support](#5.2) — For general device abstraction logic.
*   [Training Framework](#21) — For general training infrastructure and LoRA support.

---

