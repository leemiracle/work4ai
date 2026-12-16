<!-- source: DeepWiki mcp.deepwiki.com · repo liguodongiot/llm-action · page 10 DevOps and Infrastructure · fetched 2026-11-19 -->

# DevOps and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [README.md](README.md)
- [faq/FAQ.md](faq/FAQ.md)
- [llm-localization/ascend/firefly-ascend.md](llm-localization/ascend/firefly-ascend.md)
- [llmops/FAQ.md](llmops/FAQ.md)
- [llmops/tq-llm/train/README.md](llmops/tq-llm/train/README.md)
- [llmops/tq-llm/train/bootstrap-llm.sh](llmops/tq-llm/train/bootstrap-llm.sh)
- [paper/training/GaLore.md](paper/training/GaLore.md)
- [pic/damodel.jpeg](pic/damodel.jpeg)
- [pic/llm-action-v4.jpg](pic/llm-action-v4.jpg)

</details>



## Purpose and Scope

This document outlines the DevOps practices and infrastructure configurations used for deploying, managing, and monitoring large language models (LLMs) within the `llm-action` repository. It focuses on containerization strategies, hardware management (NVIDIA and Huawei Ascend), resource optimization, and deployment patterns.

For detailed information on specific sub-topics, refer to the following child pages:
- **[LLMOps and Kubernetes](#10.1)**: Detailed Kubernetes patterns, S3 storage integration, and the `tq-llm` training bootstrap pipeline.
- **[Profiling and Observability](#10.2)**: GPU/NPU profiling tools (Nsight, NVTX, PyTorch Profiler) and bottleneck identification.
- **[AI Compiler and Frameworks](#10.3)**: AI compiler concepts (TVM, Triton, XLA) and deep learning framework integration.

## Infrastructure Architecture Overview

The infrastructure supports the full LLM lifecycle, from training to production serving, across diverse hardware backends.

```mermaid
flowchart TB
    subgraph "LLM Infrastructure Stack"
        direction TB
        
        subgraph "Orchestration & Storage"
            K8s["Kubernetes / Slurm"]
            S3["S3 Object Storage"]
            K8s -- "Fetch Weights/Data" --> S3
        end
        
        subgraph "Containerization"
            Docker["Docker Engine"]
            BaseImages["Base Images (CUDA/CANN)"]
            Docker --> BaseImages
        end
        
        subgraph "Hardware Management"
            NVIDIA["NVIDIA GPU (H800/A800)"]
            Ascend["Huawei Ascend 910/310"]
            NVIDIA_Tools["nvidia-smi / DCGM"]
            Ascend_Tools["npu-smi / ascend-dmi"]
            NVIDIA --> NVIDIA_Tools
            Ascend --> Ascend_Tools
        end
        
        subgraph "Resource Optimization"
            Mem["Memory Tuning"]
            Alloc["PYTORCH_CUDA_ALLOC_CONF"]
            SHM["Shared Memory (shm)"]
            Mem --> Alloc
            Mem --> SHM
        end
    end
```

Sources:
- [README.md:46-51]()
- [llmops/FAQ.md:11-15]()
- [llmops/tq-llm/train/README.md:4-11]()

## LLMOps and Kubernetes

The repository utilizes Kubernetes for orchestrated model serving and training. A key component is the `tq-llm` bootstrap pipeline, which automates the setup of training environments using S3-based data and model paths.

### Training Bootstrap Pattern
The `bootstrap-llm.sh` script manages the initialization of the training environment, including environment variable parsing, S3 data downloading, and model weight preparation.

```mermaid
flowchart LR
    subgraph "tq-llm Bootstrap Flow"
        Start["bootstrap-llm.sh"] --> Env["init_env.sh"]
        Env --> Data["data_prehandle.sh (S3 Download)"]
        Data --> TrainType{"sft_type?"}
        TrainType -- "full" --> Full["bootstrap-llm-full.sh"]
        TrainType -- "lora" --> LoRA["bootstrap-llm-lora.sh"]
    end
```

For details on Kubernetes deployment patterns and storage connectivity, see [LLMOps and Kubernetes](#10.1).

Sources:
- [llmops/tq-llm/train/bootstrap-llm.sh:9-63]()
- [llmops/tq-llm/train/bootstrap-llm.sh:150-184]()
- [llmops/tq-llm/train/README.md:4-11]()

## Resource Optimization

### Memory Management and Troubleshooting
Efficient memory usage is critical to avoid `OutOfMemory` (OOM) errors and "Killed" signals during high-concurrency inference or large-scale training.

| Issue | Resolution / Parameter | Source |
| :--- | :--- | :--- |
| **DataLoader Killed** | Increase `--shm-size` (e.g., 4G+) or reduce `num_workers` | [faq/FAQ.md:93-117]() |
| **Memory Fragmentation** | Set `PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512` | [llmops/kubernetes.md:12-26]() |
| **Meta Tensor Copy** | Set `empty_init=False` in `from_pretrained` for DeepSpeed | [faq/FAQ.md:37-46]() |
| **LoRA Memory** | Use `gradient_checkpointing` and `gradient_accumulation_steps` | [llmops/tq-llm/train/README.md:25-33]() |

### Quantization and Low-Rank Adaptation
Infrastructure must support specific libraries like `bitsandbytes` for 8-bit/4-bit operations. Note that certain hardware (e.g., H100) may have compatibility issues with older `LLM.int8()` implementations due to `cuBLASLt` format changes.

Sources:
- [faq/FAQ.md:127-141]()
- [paper/training/GaLore.md:23-45]()

## Profiling and Observability

Identifying bottlenecks in the LLM stack requires specialized tooling for both compute and communication. The repository references several tools for analyzing training and inference performance:

- **Hardware Level**: `nvidia-smi` and `npu-smi` for real-time utilization.
- **Framework Level**: PyTorch Profiler and TensorBoard for operator-level analysis.
- **LLM Specific**: `llm-analysis` and `LLM-Viewer` for parameter and FLOPs estimation.

For a deep dive into identifying bottlenecks and using Nsight tools, see [Profiling and Observability](#10.2).

Sources:
- [README.md:51-51]()
- [llm-localization/ascend/mindie/docker/README.md:229-236]()

## AI Compiler and Frameworks

AI compilers like OpenAI Triton, TVM, and XLA are used to optimize the execution graph of LLMs. These tools perform operator fusion and kernel generation to maximize hardware utilization.

- **Frameworks**: Support for PyTorch, JAX, and MindSpore.
- **Optimization**: Techniques such as `GaLore` (Gradient Low-Rank Projection) allow training 7B models on consumer hardware like the RTX 4090 by using 8-bit optimizers and per-layer updates.

For more information on graph optimization and kernel generation, see [AI Compiler and Frameworks](#10.3).

Sources:
- [README.md:45-45]()
- [paper/training/GaLore.md:8-48]()

## Hardware-Specific Deployments

### NVIDIA GPU Infrastructure
Support for A800, H800, and RTX 4090. Key configurations include CUDA 11.8/12.x setup and handling specific architecture errors like `compute_89` (RTX 4090) by updating CUDA versions.

### Huawei Ascend Environment
The repository provides extensive guides for the Ascend LLM stack, including the CANN toolkit, MindIE for inference, and MindFormers for training.

Example of environment setup for Ascend:
```bash
source /usr/local/Ascend/ascend-toolkit/set_env.sh
conda activate llm-dev
```

Sources:
- [faq/FAQ.md:58-85]()
- [llm-localization/ascend/firefly-ascend.md:6-11]()
- [llm-localization/ascend/mindie/docker/README.md:18-25]()

---

