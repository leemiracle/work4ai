<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · page 6 Hardware-Specific Features · fetched 2026-11-22 -->

# Hardware-Specific Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh](dapo/run_dapo_qwen2.5_32b_fsdp2_4k_npu.sh)
- [dapo/run_dapo_qwen2.5_32b_npu.sh](dapo/run_dapo_qwen2.5_32b_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh](dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh)
- [dapo/run_dapo_qwen3_14b_base_npu.sh](dapo/run_dapo_qwen3_14b_base_npu.sh)
- [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh](dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh)
- [dapo/run_dapo_qwen3_8b_base_npu.sh](dapo/run_dapo_qwen3_8b_base_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh](dapo/run_dapo_qwen3_moe_30b_base_fsdp_npu.sh)
- [dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh](dapo/run_dapo_qwen3_moe_30b_megatron_npu.sh)
- [dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh](dapo/run_dapo_qwen3_vl_30b_fsdp2_npu.sh)
- [qat/README.md](qat/README.md)
- [qat/config/dapo_qat_trainer.yaml](qat/config/dapo_qat_trainer.yaml)
- [qat/img/image4.png](qat/img/image4.png)
- [qat/img/image5.png](qat/img/image5.png)
- [qat/run_qwen3_30b_w4a16.sh](qat/run_qwen3_30b_w4a16.sh)
- [qat/run_qwen3_30b_w4a16_FFN_only.sh](qat/run_qwen3_30b_w4a16_FFN_only.sh)

</details>



This document describes hardware backend support and platform-specific optimizations in `verl-recipe`. The system supports NVIDIA GPU and Huawei Ascend NPU hardware with specialized communication libraries, memory management strategies, and quantization techniques.

For general parallelism strategies that apply across hardware backends, see [Model Parallelism Strategies](#4.2). For training infrastructure that uses these hardware features, see [Training Infrastructure](#4).

---

## Overview of Hardware Backend Support

`verl-recipe` implements a hardware abstraction layer supporting two primary backends:

| Hardware | Communication Library | Primary Use Case | Key Features |
|----------|----------------------|------------------|--------------|
| **NVIDIA GPU** | NCCL | Production training, inference | CUDA graphs, Flash Attention, FP8/NVFP4 QAT |
| **Huawei Ascend NPU** | HCCL | Production training | Flash-RL INT8 quantization, FlashComm, CANN toolkit |

The hardware backend is configured via the `trainer.device` parameter, which accepts values `"cuda"` (GPU) or `"npu"` (Ascend NPU) [dapo/run_dapo_qwen2.5_vl_3b_fsdp2_npu.sh:150]().

---

## NPU Training (Ascend)

### Communication and Environment Setup
Ascend NPU devices use **HCCL** (Huawei Collective Communication Library). This requires specific environment variables and extended timeout values to accommodate NPU communication patterns [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:5-8]().

#### Core Environment Variables
```bash
export HCCL_CONNECT_TIMEOUT=5400      # Connection timeout (seconds)
export HCCL_EXEC_TIMEOUT=3600         # Execution timeout (seconds)
export VLLM_ASCEND_ENABLE_NZ=0        # Disable non-zero optimization for RLHF stability
export VLLM_ASCEND_ENABLE_FLASHCOMM=1 # Enable FlashComm for faster communication
export LD_PRELOAD=/usr/local/lib/libjemalloc.so.2 # Use jemalloc for memory management
```
Sources: [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:4-7](), [dapo/run_dapo_qwen2.5_32b_fsdp2_20k_npu.sh:4-8]()

### NPU-Specific Training Configuration
NPU recipes typically utilize the **FSDP2** strategy [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:129-131]().

```yaml
trainer:
  device: npu
  n_gpus_per_node: 16    # NPUs per node
actor_rollout_ref:
  nccl_timeout: 7200    # Applies to HCCL when device=npu
  actor:
    strategy: fsdp2
```
Sources: [dapo/run_dapo_qwen3_30b_fsdp_6k_npu.sh:150, 160](), [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:149, 129]()

For detailed NPU setup including FlashComm and CANN toolkit integration, see [NPU Training (Ascend)](#6.1).

---

## Flash-RL Quantization (NPU)

Flash-RL provides **online INT8 quantization** for NPU rollout inference while maintaining BF16 precision for training updates.

### System Architecture
The system uses a profiling-based approach to generate quantization configurations that minimize precision loss during RLHF [flash_rl_ascend/README.md:75-84]().

1.  **Profiling**: Compare BF16 and INT8 models to generate `profile.pt`.
2.  **Setup**: Generate `flashrl_config.yaml` for runtime patching.
3.  **Runtime**: Patch `vLLM` to perform online BF16 → INT8 conversion.

For configuration details and `lmhead` precision settings, see [Flash-RL Quantization](#6.2).
Sources: [flash_rl_ascend/README.md:1-122]()

---

## NVFP4 Quantization-Aware Training (GPU)

For NVIDIA Blackwell and Hopper architectures, `verl-recipe` supports **NVFP4 W4A16 QAT**. This injects fake quantization noise during the forward pass to let the model learn to tolerate quantization error [qat/README.md:158-160]().

### Implementation Overview
Training keeps weights in **BF16**, while the forward pass uses `Custom QATLinear` with Triton kernels (FSDP) or `NVIDIA ModelOpt` (Megatron) to simulate FP4 precision [qat/README.md:173-177]().

| Feature | FSDP Backend | Megatron Backend |
|---------|--------------|------------------|
| **Fake Quant** | Custom QATLinear + Triton | NVIDIA ModelOpt |
| **Weight Packing** | `compressed-tensors` | `modelopt` |
| **Ignore Patterns** | Regex (`re:.*mlp.gate$`) | Glob (`*mlp.gate`) |

Sources: [qat/README.md:59, 137, 173-177]()

### Bridging Training to Rollout
```mermaid
graph TD
    subgraph "Training (BF16)"
        A["Forward: Fake Quantize<br/>(Weight -> FP4 -> BF16)"]
        B["Backward: STE<br/>(Straight-Through Estimator)"]
        C["Optimizer Step on BF16"]
    end
    
    subgraph "Rollout (NVFP4)"
        D["Gather Full Params"]
        E["Pack Weights to NVFP4"]
        F["Load into vLLM"]
        G["Inference (Marlin kernel)"]
    end
    
    C --> D
    E --> F
```
Sources: [qat/README.md:162-171]()

For detailed QAT configuration and importance sampling, see [Flash-RL Quantization](#6.2) (covers both NPU and GPU quantization strategies).

---

## GPU Optimizations

### CUDA-Specific Features
GPU training leverages NVIDIA's mature ecosystem for performance:
*   **NCCL Communication**: High-performance collective communication.
*   **Flash Attention**: Memory-efficient attention mechanisms [qat/README.md:33]().
*   **Memory Management**: Parameter and optimizer offloading to CPU to handle large models [qat/run_qwen3_30b_w4a16.sh:127-128]().

### Configuration Example
```bash
export TORCH_NCCL_AVOID_RECORD_STREAMS=1
export TORCH_DIST_TIMEOUT=4000
```
Sources: [qat/run_qwen3_30b_w4a16.sh:79-80]()

For Nsight profiling and FP8 training details, see [GPU Optimizations](#6.3).

---

## Hardware Selection Guidelines

### NPU vs GPU Comparison

| Feature | NPU (Ascend) | GPU (NVIDIA) |
|---------|--------------|--------------|
| **Communication** | HCCL | NCCL |
| **RLHF Quantization** | Flash-RL (INT8) | NVFP4 QAT (FP4) |
| **Strategy Support** | FSDP, FSDP2 | FSDP, FSDP2, Megatron |
| **Vision Cache** | MM Processor Cache GB: 0 [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:128]() | Standard vLLM Cache |

### System Entity Mapping
```mermaid
classDiagram
    class HardwareBackend {
        <<Interface>>
        +device: str
        +communication_lib: str
    }
    class NPU_Backend {
        +device: "npu"
        +lib: "HCCL"
        +optimization: "FlashComm"
    }
    class GPU_Backend {
        +device: "cuda"
        +lib: "NCCL"
        +optimization: "CUDA Graphs"
    }
    HardwareBackend <|-- NPU_Backend
    HardwareBackend <|-- GPU_Backend
    
    class QAT_Config {
        +enable: bool
        +mode: "w4a16"
        +ignore_patterns: list
    }
    GPU_Backend ..> QAT_Config : supports
```
Sources: [qat/README.md:52-60](), [dapo/run_dapo_qwen2.5_vl_32b_fsdp2_npu.sh:149-150]()

---

