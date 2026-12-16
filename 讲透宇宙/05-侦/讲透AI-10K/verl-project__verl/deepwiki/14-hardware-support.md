<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · page 14 Hardware Support · fetched 2026-11-19 -->

# Hardware Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/utils/test_check_ipc_version_support_on_npu.py](tests/utils/test_check_ipc_version_support_on_npu.py)
- [tests/utils/test_shared_memory.py](tests/utils/test_shared_memory.py)
- [verl/plugin/platform/platform_npu.py](verl/plugin/platform/platform_npu.py)
- [verl/utils/attention_utils.py](verl/utils/attention_utils.py)
- [verl/utils/device.py](verl/utils/device.py)

</details>



This page provides a high-level overview of the multi-vendor hardware accelerators supported by `verl` and their integration with training and inference backends. `verl` abstracts compute infrastructure from orchestration via a plugin-based platform layer, enabling seamless execution across NVIDIA GPUs, AMD GPUs, Huawei Ascend NPUs, and other platforms [verl/utils/device.py:11-16]().

For deep technical details, platform-specific optimizations, and installation guides, please refer to the child pages linked throughout this document.

## Platform Management and Detection

`verl` uses a unified platform management layer to handle hardware-specific logic transparently [verl/utils/device.py:11-16](). Device properties, resource naming, and communication backends are dynamically queried at runtime using platform helpers [verl/utils/device.py:65-130]().

### Platform Architecture and Code Entity Mapping

Title: "Platform Architecture Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NV["NvidiaGPU"]
        AMD["AmdGPU"]
        ASC["AscendNpu"]
    end
    
    subgraph "PlatformAbstraction"
        BASE["PlatformBase<br/>(platform_base.py)"]
        PNPU["PlatformNPU<br/>(platform_npu.py)"]
    end

    subgraph "TrainingAndRolloutEntities"
        VLLM["vLLMReplica<br/>verl/workers/rollout/vllm_rollout/"]
        MS_ENG["MindSpeedEngine<br/>verl/workers/engine/megatron/"]
        FSDP_ENG["FSDPEngine<br/>verl/workers/engine/fsdp/"]
    end

    NV -.-> BASE
    AMD -.-> BASE
    ASC -.-> PNPU

    PNPU -- "inherits" --> BASE

    BASE --> VLLM
    BASE --> FSDP_ENG
    PNPU --> MS_ENG
    PNPU --> VLLM
```

Sources: [verl/plugin/platform/platform_npu.py:38-39](), [verl/utils/device.py:65-80]()

## Supported Hardware Platforms

| Platform | Accelerator Models | Training Backends | Inference Backends | Maturity |
|----------|-------------------|-------------------|-------------------|----------|
| NVIDIA GPU | H100, A100, L20 | FSDP, Megatron-LM, TorchTitan | vLLM, SGLang, TensorRT-LLM | Production |
| AMD GPU | MI300X, MI250X | FSDP, Megatron-LM | vLLM, SGLang | Stable |
| Ascend NPU | Atlas 910B, Atlas 800T A2/A3 | FSDP, MindSpeed | vLLM (vllm-ascend), SGLang | Stable |

### NVIDIA GPU Support
NVIDIA serves as the primary development platform, supporting robust optimizations including Flash Attention, Megatron-LM parallelisms, FSDP, and low-precision quantization routines. 

For details, see [NVIDIA GPU Support](#14.1).

Sources: [verl/utils/attention_utils.py:27-35]()

### AMD GPU Support
AMD support leverages HIP and ROCm-optimized runtimes, integrating with distributed backends and specialized execution pathways for MoE and attention mechanisms.

For details, see [AMD GPU Support](#14.2).

### Ascend NPU Support
Huawei Ascend NPUs are integrated via the CANN software stack and `torch_npu`. The `PlatformNPU` class handles NPU-specific device initialization, memory allocators, and communication backends like `hccl` or `flagcx` [verl/plugin/platform/platform_npu.py:38-131](). Version compatibility checks for IPC support and CANN toolkits are managed via `get_npu_versions()` and `AscendHardwareVersion` [verl/utils/device.py:187-201]().

Title: "NPU-Specific Resource Management"
```mermaid
graph LR
    subgraph "RayResourceMapping"
        RNPU["get_resource_name<br/>(device.py)"]
        ROPT["ray_resource_options<br/>(platform_npu.py)"]
    end

    subgraph "PlatformEntity"
        PNPU["PlatformNPU<br/>(platform_npu.py)"]
        HCCL["communication_backend_name<br/>(platform_npu.py)"]
        GET_NPU_VERSIONS["get_npu_versions<br/>(device.py)"]
    end

    PNPU -- "returns 'NPU'" --> RNPU
    PNPU -- "returns 'hccl'" --> HCCL
    PNPU -- "configures num_npus" --> ROPT
    PNPU -- "uses" --> GET_NPU_VERSIONS
```

Sources: [verl/plugin/platform/platform_npu.py:38-144](), [verl/utils/device.py:65-70](), [verl/utils/device.py:187-201]()

For details, see [Ascend NPU Support](#14.3).

### Multi-Chip Platform Plugin System
`verl` includes a pluggable architecture allowing custom hardware vendors to register platform implementations and custom device bindings without altering core training loops.

For details, see [Multi-Chip Platform Plugin System](#14.4).

Sources: [verl/utils/device.py:11-16]()

## Device Management Best Practices

Core training loops remain hardware-agnostic by relying on helper functions in `verl.utils.device` and dynamic kernel dispatchers in `verl.utils.attention_utils` [verl/utils/attention_utils.py:20-25](). For example, attention padding and unpadding routines dynamically switch between vendor-optimized implementations and pure-PyTorch fallbacks based on accelerator availability [verl/utils/attention_utils.py:27-40]().

Title: "Device Utility Delegation"
```mermaid
graph TD
    A["verl.utils.device"] --> B["get_platform()"]
    B --> C["PlatformCUDA"]
    B --> D["PlatformROCm"]
    B --> E["PlatformNPU"]

    subgraph "verl.utils.device functions"
        F["is_cuda_available()"]
        G["is_npu_available()"]
        H["get_resource_name()"]
        I["get_vendor()"]
        J["get_device_name()"]
        K["get_torch_device()"]
        L["get_device_id()"]
        M["get_nccl_backend()"]
        N["set_expandable_segments()"]
        O["auto_set_device()"]
        P["get_device_capability()"]
    end

    F --> B
    G --> B
    H --> B
    I --> B
    J --> B
    K --> B
    L --> B
    M --> B
    N --> B
    O --> B
    P --> B
```

Sources: [verl/utils/device.py:37-184]()

---

**Related Pages:**
- [NVIDIA GPU Support](#14.1)
- [AMD GPU Support](#14.2)
- [Ascend NPU Support](#14.3)
- [Multi-Chip Platform Plugin System](#14.4)

---

