<!-- source: DeepWiki mcp.deepwiki.com · repo liguodongiot/llm-action · page 6 Hardware Platforms · fetched 2026-11-19 -->

# Hardware Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-compiler/treelit/xgb.md](ai-compiler/treelit/xgb.md)
- [docs/llm-base/a800-env-install.md](docs/llm-base/a800-env-install.md)
- [docs/llm-base/h800-env-install.md](docs/llm-base/h800-env-install.md)
- [docs/llm-base/nvidia-smi.md](docs/llm-base/nvidia-smi.md)

</details>



This document provides a high-level overview of the hardware platforms supported in the `llm-action` repository for training and deploying Large Language Models (LLMs). It summarizes hardware specifications, foundational environment requirements, and monitoring capabilities. For detailed setup guides, see [NVIDIA GPU Setup](#6.1) and [Huawei Ascend Environment](#6.2).

## Supported Hardware Platforms

The repository focuses on two primary hardware ecosystems for high-performance LLM tasks: NVIDIA GPUs and Huawei Ascend NPUs.

```mermaid
graph TB
    subgraph "Hardware_Platforms"
        NVIDIA["NVIDIA GPUs (H800, A800, A100)"]
        Ascend["Huawei Ascend NPUs (910B/910)"]
    end
    
    subgraph "Hardware_to_Code_Entities"
        direction LR
        NV_Tool["nvidia-smi"]
        NPU_Tool["npu-smi"]
        NV_Lib["lib64/libcudnn*"]
        NPU_Lib["ascend-toolkit/set_env.sh"]
    end

    subgraph "Software_Frameworks"
        PyTorch["PyTorch (torch-2.0.0+cu118)"]
        DeepSpeed["DeepSpeed (0.9.5)"]
        MindIE["MindIE-LLM"]
        CANN["CANN Toolkit"]
    end
    
    NVIDIA --> NV_Tool
    NVIDIA --> NV_Lib
    Ascend --> NPU_Tool
    Ascend --> NPU_Lib
    
    NV_Lib --> PyTorch
    PyTorch --> DeepSpeed
    NPU_Lib --> CANN
    CANN --> MindIE
```

Sources: [docs/llm-base/h800-env-install.md:2-6](), [docs/llm-base/nvidia-smi.md:12-20](), [docs/llm-base/a800-env-install.md:23-24]()

## NVIDIA GPU Platform

NVIDIA GPUs are the primary hardware for most LLM training and inference workloads in this repository. Recent high-end models like the H800 (Hopper architecture) and A800 (Ampere architecture) are supported.

### GPU Architecture and Software Compatibility
Different GPU generations (identified by `sm_xx` compute capabilities) require specific software versions. For example, the H800 (`sm_90`) necessitates CUDA 11.8+ and PyTorch 2.0.0+ [docs/llm-base/h800-env-install.md:15-20]().

| Architecture | Compute Capability | Example GPUs | Minimum Software |
| :--- | :--- | :--- | :--- |
| **Hopper** | `sm_90` | H800 / H100 | CUDA 11.8+, PyTorch 2.0+ |
| **Ampere** | `sm_80`, `sm_86` | A100 / A800 / 3090 | CUDA 11.0+ |
| **Volta** | `sm_70` | V100 | CUDA 9.0+ |

Sources: [docs/llm-base/h800-env-install.md:2-10](), [docs/llm-base/h800-env-install.md:15-20]()

### Key NVIDIA Components
- **CUDA Toolkit**: The base parallel computing platform [docs/llm-base/h800-env-install.md:22-31]().
- **NCCL**: The Collective Communications Library used for multi-GPU training [docs/llm-base/h800-env-install.md:37-46]().
- **Fabric Manager**: Enables NVSwitch interconnect for high-speed multi-GPU communication on A100/H100 systems [docs/llm-base/a800-env-install.md:94-124]().
- **Apex**: NVIDIA's library for mixed-precision and distributed training utilities [docs/llm-base/h800-env-install.md:117-124]().

For details, see [NVIDIA GPU Setup](#6.1).

## Huawei Ascend NPU Platform

Huawei Ascend NPUs (Neural Processing Units), specifically the Ascend 910 series, provide a powerful alternative for LLM workloads. The stack relies on the CANN (Compute Architecture for Neural Networks) toolkit.

### Ascend Software Stack
The Ascend environment is centered around:
1. **Driver & Firmware**: Hardware-level interface [docs/llm-base/a800-env-install.md:16-24]().
2. **CANN Toolkit**: Provides the compiler, libraries, and runtime for NPUs.
3. **MindSpore/PyTorch**: Frameworks adapted for Ascend hardware.

### Hardware Interconnect
Ascend systems utilize high-speed interconnects (HCCS) to manage communication between NPUs. Multi-device topology can be inspected using `npu-smi info -t topo`.

For details, see [Huawei Ascend Environment](#6.2).

## Hardware Monitoring Tools

Monitoring is critical for identifying bottlenecks in LLM workloads. The repository documents the use of standard vendor tools to track utilization, memory, and temperature.

```mermaid
graph LR
    subgraph "NVIDIA Monitoring"
        SMI["nvidia-smi"]
        SMI_Q["nvidia-smi -q -i 0"]
        SMI_L["nvidia-smi -L"]
    end

    subgraph "Hardware_Metrics"
        Mem["FB Memory Usage"]
        Power["Power Draw"]
        Temp["GPU Current Temp"]
        Topo["Topology (NVLink/PCIe)"]
    end

    SMI_Q --> Mem
    SMI_Q --> Power
    SMI_Q --> Temp
    SMI --> Topo
```

### Common Monitoring Commands
- **NVIDIA**: `nvidia-smi` provides real-time stats like memory usage (e.g., `FB Memory Usage` [docs/llm-base/nvidia-smi.md:120-124]()) and power consumption [docs/llm-base/nvidia-smi.md:181-188]().
- **Ascend**: `npu-smi` provides similar metrics for Huawei NPUs.
- **Topology**: Commands like `nvidia-smi topo --matrix` are used to verify GPUDirect and NVLink connections [docs/llm-base/a800-env-install.md:26-59]().

Sources: [docs/llm-base/nvidia-smi.md:12-45](), [docs/llm-base/a800-env-install.md:26-37]()

## Platform Comparison

| Feature | NVIDIA (Hopper/Ampere) | Huawei Ascend (910B) |
| :--- | :--- | :--- |
| **Acceleration Core** | CUDA Core / Tensor Core | Da Vinci Architecture |
| **Communication** | NCCL / NVLink | HCCL / HCCS |
| **Monitoring** | `nvidia-smi` | `npu-smi` |
| **Primary Framework** | PyTorch / DeepSpeed | MindSpore / MindIE |
| **Library Suite** | cuDNN / Apex | CANN / MsModelSlim |

Sources: [docs/llm-base/h800-env-install.md:112-124](), [docs/llm-base/nvidia-smi.md:12-25](), [docs/llm-base/a800-env-install.md:28-41]()

---

