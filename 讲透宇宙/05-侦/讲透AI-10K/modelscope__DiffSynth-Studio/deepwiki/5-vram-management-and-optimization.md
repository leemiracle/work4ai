<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 5 VRAM Management and Optimization · fetched 2026-11-19 -->

# VRAM Management and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/core/device/__init__.py](diffsynth/core/device/__init__.py)
- [diffsynth/core/device/npu_compatible_device.py](diffsynth/core/device/npu_compatible_device.py)
- [diffsynth/core/vram/layers.py](diffsynth/core/vram/layers.py)
- [diffsynth/diffusion/base_pipeline.py](diffsynth/diffusion/base_pipeline.py)
- [diffsynth/models/dinov3_image_encoder.py](diffsynth/models/dinov3_image_encoder.py)
- [diffsynth/models/siglip2_image_encoder.py](diffsynth/models/siglip2_image_encoder.py)
- [diffsynth/models/z_image_dit.py](diffsynth/models/z_image_dit.py)
- [diffsynth/pipelines/z_image.py](diffsynth/pipelines/z_image.py)
- [diffsynth/utils/state_dict_converters/dino_v3.py](diffsynth/utils/state_dict_converters/dino_v3.py)
- [docs/en/Pipeline_Usage/GPU_support.md](docs/en/Pipeline_Usage/GPU_support.md)
- [docs/en/Pipeline_Usage/Setup.md](docs/en/Pipeline_Usage/Setup.md)
- [docs/zh/Pipeline_Usage/GPU_support.md](docs/zh/Pipeline_Usage/GPU_support.md)
- [docs/zh/Pipeline_Usage/Setup.md](docs/zh/Pipeline_Usage/Setup.md)
- [examples/qwen_image/model_training/special/npu_training/Qwen-Image-Edit-2509-NPU.sh](examples/qwen_image/model_training/special/npu_training/Qwen-Image-Edit-2509-NPU.sh)

</details>



This page documents the VRAM (Video RAM / GPU memory) management system in DiffSynth-Studio, which enables running large diffusion models on consumer hardware with limited GPU memory.

**Scope**: This page covers the VRAM configuration system, memory hierarchy, automatic model loading strategies, and optimization techniques. For details on the four-stage VRAM state machine, see [VRAM Configuration System](#5.1). For hardware-specific support and device detection, see [Multi-Device Support](#5.2). For advanced speed and memory techniques like TeaCache and tiled processing, see [Performance Optimizations](#5.3).

---

## System Overview

DiffSynth-Studio's VRAM management system enables models like FLUX.1 (requiring ~30GB in standard implementations) or Wan2.1 (14B parameters) to run on GPUs with as little as 8GB VRAM. The system achieves this through a sophisticated state machine that manages model parameters across a multi-tier memory hierarchy.

### Memory Hierarchy and Code Entities

The following diagram bridges the natural language concepts of memory management to the specific classes and functions in the codebase.

**Diagram: VRAM Management Architecture**
```mermaid
graph TD
    subgraph "Core_Logic"
        [AutoTorchModule] --> [AutoWrappedModule]
        [AutoWrappedModule] --> [AutoWrappedLinear]
        [ModelPool] -- "orchestrates" --> [AutoWrappedModule]
    end

    subgraph "State_Machine"
        S0["State_0:_offload()"]
        S1["State_1:_onload()"]
        S2["State_2:_preparing()"]
        S3["State_3:_computation()"]
        
        S0 --> S1
        S1 --> S2
        S2 --> S3
    end

    subgraph "Storage_Backends"
        [DiskMap] -- "offload_device='disk'" --> S0
        [CPU_RAM] -- "offload_device='cpu'" --> S0
        [GPU_VRAM] -- "computation_device='cuda/npu'" --> S3
    end

    [ModelPool] -- "uses" --> [VRAM_MANAGEMENT_MODULE_MAPS]
    [VRAM_MANAGEMENT_MODULE_MAPS] -- "maps_to" --> [AutoWrappedModule]
```
**Sources**: [diffsynth/core/vram/layers.py:8-35](), [diffsynth/core/vram/layers.py:150-180](), [diffsynth/core/vram/disk_map.py:4-5](), [diffsynth/models/model_loader.py:9-10]()

---

## Configuration System

### The Four-Stage State Machine

The VRAM management system is defined by four distinct stages for every model component. These are configured via a configuration dictionary passed to the model initialization.

| Stage | Method in `AutoTorchModule` | Description |
|-----------|------|-------------|
| **Offload** | `offload()` | The resting state of the model. Can be stored on `"disk"` or `"cpu"`. |
| **Onload** | `onload()` | The state when a model is "warm" but not yet active. |
| **Preparing** | `preparing()` | The transition state, often used for moving data to the target device. |
| **Computation** | `computation()` | The active state where `forward()` passes occur. |

**Example Configuration (Wan2.1 NPU Inference)**:
```python
vram_config = {
    "offload_dtype": "disk",
    "offload_device": "disk",
    "onload_dtype": torch.bfloat16,
    "onload_device": "cpu",
    "preparing_dtype": torch.bfloat16,
    "preparing_device": "npu",
    "computation_dtype": torch.bfloat16,
    "computation_device": "npu",
}
```
**Sources**: [diffsynth/core/vram/layers.py:150-190](), [docs/en/Pipeline_Usage/GPU_support.md:27-38]()

For more details on stage transitions and dtype configurations, see [VRAM Configuration System](#5.1).

---

## Automatic Model Loading and Wrapping

### Module Mapping
The system does not wrap the entire model as a single block. Instead, it uses module mapping to identify specific sub-modules (like `torch.nn.Linear` or model-specific blocks) and replaces them with VRAM-managed versions such as `AutoWrappedLinear` or `AutoWrappedModule`. This granular control allows for fine-grained memory offloading.

**Diagram: Module Injection Flow**
```mermaid
graph LR
    A["Standard_Model_Class"] --> B{"Model_Loader_Logic"}
    B -- "ModelPool.fetch_model" --> C["VRAM_MANAGEMENT_lookup"]
    C --> D["Inject_AutoWrappedModule"]
    D --> E["Managed_Model_Instance"]
    
    subgraph "Managed_Entities"
        E --> [AutoWrappedLinear]
        E --> [AutoWrappedModule]
        E --> [AutoTorchModule]
    end
```
**Sources**: [diffsynth/core/vram/layers.py:8-10](), [diffsynth/core/vram/layers.py:88-105](), [diffsynth/pipelines/z_image.py:71-82]()

---

## Multi-Device and Platform Support

DiffSynth-Studio provides a device abstraction layer that supports:
* **NVIDIA CUDA**: Standard backend supported by default.
* **Ascend NPU**: Support via `torch_npu`. Requires replacing `"cuda"` with `"npu"` in configuration and supports USP (Unified Sequence Parallel).
* **AMD GPU**: Support via ROCm-based PyTorch packages.

The system uses `parse_device_type` and `get_device_name` to ensure that memory queries (like `mem_get_info`) work across different hardware vendors.

**Sources**: [docs/en/Pipeline_Usage/GPU_support.md:7-19](), [diffsynth/core/device/npu_compatible_device.py:25-25](), [diffsynth/core/vram/layers.py:65-69](), [docs/en/Pipeline_Usage/Setup.md:23-29]()

For details on NPU-specific optimizations and backend selection, see [Multi-Device Support](#5.2).

---

## Performance and Memory Optimizations

Beyond basic offloading, the framework implements several high-level optimizations:

1.  **Tiled Processing**: Enabled via `tiled=True` in pipeline calls, allowing the VAE to process large inputs in chunks to prevent Out-Of-Memory (OOM) errors.
2.  **TeaCache**: A mechanism to skip redundant computations in DiT blocks to accelerate inference.
3.  **Gradient Checkpointing**: Enabled during training (e.g., `--use_gradient_checkpointing`) to reduce memory consumption by recomputing activations.
4.  **NPU Fusion Operators**: Specifically for Z-Image models, `--enable_npu_patch` replaces standard operators with NPU-optimized fusion operators.
5.  **Disk Mapping**: The `DiskMap` class allows loading parameters directly from storage, supporting `offload_device="disk"`.

**Sources**: [docs/en/Pipeline_Usage/GPU_support.md:56-58](), [examples/qwen_image/model_training/special/npu_training/Qwen-Image-Edit-2509-NPU.sh:20-20](), [docs/en/Pipeline_Usage/GPU_support.md:94-94](), [diffsynth/core/vram/layers.py:118-124](), [diffsynth/core/gradient.py:1-5]()

For a deep dive into these techniques, see [Performance Optimizations](#5.3).

---

## Best Practices for VRAM Management

*   **SSD Requirement**: When using `offload_device="disk"`, an SSD is required to maintain acceptable performance during the `load_from_disk` operation.
*   **VRAM Budgeting**: Use `vram_limit` (in GB) to specify the threshold for the memory management system. A typical calculation is `total_vram / (1024 ** 3) - 2`.
*   **Initialization**: For very large models (e.g., Wan 14B or Qwen-Image), use `--initialize_model_on_cpu` to avoid OOM during the initial model construction phase.

**Sources**: [docs/en/Pipeline_Usage/GPU_support.md:49-51](), [diffsynth/core/vram/layers.py:65-69](), [docs/en/Pipeline_Usage/GPU_support.md:89-93](), [examples/qwen_image/model_training/special/npu_training/Qwen-Image-Edit-2509-NPU.sh:22-22]()

---

