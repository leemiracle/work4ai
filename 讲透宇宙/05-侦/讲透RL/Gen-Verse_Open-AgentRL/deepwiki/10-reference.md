<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/Open-AgentRL · page 10 Reference · fetched 2026-11-13 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/desktop_env/actions.py](OSWorld-main/desktop_env/actions.py)
- [OSWorld-main/desktop_env/evaluators/getters/__init__.py](OSWorld-main/desktop_env/evaluators/getters/__init__.py)

</details>



This page provides authoritative reference documentation for the Open-AgentRL codebase. It covers core dependencies, hardware requirements, and licensing information, with direct mapping to code entities and files. This page is intended for users and developers who need precise technical details about the system’s components, their roles, and legal terms.

- For a high-level system overview, see [Overview](#1).
- For detailed guides on installation, training, and evaluation workflows, see [Quick Start](#1.1), [Training Workflows](#2), and [Evaluation](#4).
- For a comprehensive list and explanation of core dependencies, see [Core Dependencies](#6.1).
- For hardware and compute requirements, see [Hardware Requirements](#6.2).
- For licensing and copyright, see [License and Copyright](#6.3).

---

## Purpose and Scope

This document serves as a technical reference for:

- The core software and hardware dependencies required by Open-AgentRL.
- The mapping between high-level system components and their code-level representations.
- The legal terms under which the codebase is distributed.

It does **not** provide step-by-step usage instructions or development workflow guidance; for those, see [Development and Contributing](#5).

---

## 1. Core System Dependencies

Open-AgentRL integrates multiple frameworks and libraries for reinforcement learning, distributed training, inference, and optimization. The following table summarizes the main dependencies, their roles, and typical code locations.

| Dependency           | Role/Functionality                                 | Key Code Entities / Files                |
|----------------------|----------------------------------------------------|------------------------------------------|
| `verl`               | RL orchestration, policy optimization, reward      | `verl/`, `verl.model_merger`, `verl.utils.reward_score` |
| `vllm`               | High-throughput LLM inference                      | Dockerfiles, `verl` integration          |
| `sglang`             | Structured/constrained generation                  | Dockerfiles, `verl` integration          |
| `torch` (PyTorch)    | Core tensor computation, FSDP, model training      | Training scripts, Dockerfiles            |
| `flash-attn`         | Memory-efficient attention kernels                 | Dockerfiles, `verl` integration          |
| `TransformerEngine`  | FP8, fused ops, attention optimizations            | Dockerfiles, `verl` integration          |
| `Megatron-Core`      | Tensor/pipeline/3D parallelism                     | Dockerfiles, `verl` integration          |
| `Ray`                | Distributed execution, resource management         | Dockerfiles, `verl` integration          |
| `datasets`           | Data loading, preprocessing                        | Training scripts, Dockerfiles            |
| `peft`               | Parameter-efficient fine-tuning (LoRA, adapters)   | Training scripts, Dockerfiles            |
| `Weights & Biases`   | Experiment tracking, metrics visualization         | Training scripts, Dockerfiles            |
| `SandboxFusion`      | Safe code execution for agentic RL and evaluation  | `verl` integration, evaluation scripts   |

**Sources:**  
- [LICENSE:1-203]()  
- [Notice.txt:1-1]()  
- docker/README.md  
- docker/Dockerfile.ngc.vllm  
- docker/Dockerfile.rocm  
- docker/Dockerfile.ngc.vllm0.8.sagemaker  
- docker/Dockerfile.extention.awsefa  

---

### Diagram 1: "System Dependency Mapping to Code Entities"

```mermaid
flowchart TB
    "verl"["verl/"]
    "verl.model_merger"["verl.model_merger"]
    "verl.utils.reward_score"["verl.utils.reward_score"]
    "vllm"["vllm (Dockerfile.ngc.vllm)"]
    "sglang"["sglang (Dockerfile.ngc.vllm)"]
    "torch"["torch (PyTorch)"]
    "flash-attn"["flash-attn (Dockerfile.ngc.vllm)"]
    "TransformerEngine"["TransformerEngine (Dockerfile.ngc.vllm)"]
    "Megatron-Core"["Megatron-Core (Dockerfile.ngc.vllm)"]
    "Ray"["Ray (Dockerfile.ngc.vllm)"]
    "datasets"["datasets (training scripts)"]
    "peft"["peft (training scripts)"]
    "WANDB"["Weights & Biases (training scripts)"]
    "SandboxFusion"["SandboxFusion (verl integration)"]

    "verl" --> "verl.model_merger"
    "verl" --> "verl.utils.reward_score"
    "verl" --> "vllm"
    "verl" --> "sglang"
    "verl" --> "torch"
    "verl" --> "flash-attn"
    "verl" --> "TransformerEngine"
    "verl" --> "Megatron-Core"
    "verl" --> "Ray"
    "verl" --> "datasets"
    "verl" --> "peft"
    "verl" --> "WANDB"
    "verl" --> "SandboxFusion"
```

**Sources:**  
- [LICENSE:1-203]()  
- docker/README.md  
- docker/Dockerfile.ngc.vllm  

---

## 2. Hardware and Platform Requirements

Open-AgentRL is designed for high-performance training and inference on both NVIDIA and AMD GPU architectures, as well as for deployment in cloud environments such as AWS.

### Supported GPU Architectures

| Vendor   | Model         | Architecture | Required Toolchain | Notes                        |
|----------|--------------|--------------|--------------------|------------------------------|
| NVIDIA   | A100         | Ampere       | CUDA 11.x/12.x     | Compute Capability 8.0       |
| NVIDIA   | H100         | Hopper       | CUDA 12.x          | Compute Capability 9.0, FP8  |
| AMD      | MI250X       | CDNA2        | ROCm 5.x/6.x       | gfx90a, NUMA optimizations   |
| AMD      | MI300X       | CDNA3        | ROCm 6.x           | gfx942, FP8, NUMA            |

### Platform-Specific Features

| Feature                | NVIDIA (A100/H100) | AMD (MI250X/MI300X) | AWS (SageMaker/EFA) |
|------------------------|--------------------|---------------------|---------------------|
| Precision Support      | FP16, BF16, FP8    | FP16, BF16, FP8     | FP16, BF16, FP8     |
| Memory Optimization    | PagedAttention     | NUMA, FSDP Sharding | Huge Pages, EFA     |
| Distributed Training   | NCCL, FSDP         | RCCL, FSDP          | EFA NCCL, FSDP      |

### Minimum Compute and Memory

- **GPU Memory:** 80GB per GPU recommended for 4B+ parameter models.
- **CPU:** Sufficient for data loading and orchestration; NUMA-aware for AMD.
- **Storage:** High-speed SSD recommended for dataset and checkpoint storage.
- **Networking:** 100Gbps+ for multi-node distributed training.

**Sources:**  
- docker/Dockerfile.ngc.vllm  
- docker/Dockerfile.rocm  
- docker/Dockerfile.ngc.vllm0.8.sagemaker  
- docker/Dockerfile.extention.awsefa  

---

### Diagram 2: "Hardware and Platform Support Matrix"

```mermaid
flowchart LR
    "NVIDIA_A100"["NVIDIA A100 (CUDA 11.x/12.x)"]
    "NVIDIA_H100"["NVIDIA H100 (CUDA 12.x)"]
    "AMD_MI250X"["AMD MI250X (ROCm 5.x/6.x)"]
    "AMD_MI300X"["AMD MI300X (ROCm 6.x)"]
    "AWS_SageMaker"["AWS SageMaker (EFA)"]

    "NVIDIA_A100" -->|"FP16, BF16"| "PagedAttention"
    "NVIDIA_H100" -->|"FP8"| "PagedAttention"
    "AMD_MI250X" -->|"NUMA"| "FSDP_Sharding"
    "AMD_MI300X" -->|"FP8, NUMA"| "FSDP_Sharding"
    "AWS_SageMaker" -->|"EFA, HugePages"| "FSDP_Sharding"
```

**Sources:**  
- docker/Dockerfile.ngc.vllm  
- docker/Dockerfile.rocm  
- docker/Dockerfile.ngc.vllm0.8.sagemaker  
- docker/Dockerfile.extention.awsefa  

---

## 3. License and Copyright

Open-AgentRL is distributed under the Apache License, Version 2.0. This license permits use, modification, and distribution under defined terms.

### Key License Terms

- **Permissive Use:** You may use, modify, and distribute the code, including for commercial purposes, provided you comply with the license terms.
- **Attribution:** You must retain the copyright notice and license.
- **Patent Grant:** Contributors grant a patent license for their contributions.
- **No Warranty:** The software is provided "as is", without warranty.

### Copyright

- Copyright 2023-2024 Bytedance Ltd. and/or its affiliates.

### License Files

- The full license text is available in [LICENSE:1-203]().
- Copyright notice is in [Notice.txt:1-1]().

**Sources:**  
- [LICENSE:1-203]()  
- [Notice.txt:1-1]()  

---

### Diagram 3: "Legal Entity and License File Mapping"

```mermaid
flowchart TB
    "Open-AgentRL"["Open-AgentRL"]
    "LICENSE"["LICENSE"]
    "Notice"["Notice.txt"]
    "Apache2"["Apache License 2.0"]
    "Bytedance"["Bytedance Ltd. and/or its affiliates"]

    "Open-AgentRL" --> "LICENSE"
    "Open-AgentRL" --> "Notice"
    "LICENSE" --> "Apache2"
    "Notice" --> "Bytedance"
```

**Sources:**  
- [LICENSE:1-203]()  
- [Notice.txt:1-1]()  

---

## 4. Bridging System Names to Code Entities

The following diagram illustrates how high-level system components map to specific code entities and files, enabling users to quickly locate relevant implementation details.

### Diagram 4: "System-to-Code Entity Bridge"

```mermaid
flowchart TD
    "SupervisedFineTuning"["Supervised Fine-Tuning"]
    "AgenticRLTraining"["Agentic RL Training"]
    "ModelMerger"["Model Merger"]
    "RewardScoring"["Reward Scoring"]
    "SandboxFusion"["SandboxFusion"]
    "Evaluation"["Evaluation"]

    "verl.model_merger"["verl.model_merger"]
    "verl.utils.reward_score"["verl.utils.reward_score"]
    "verl"["verl/"]
    "eval_scripts"["eval_qwen3_4b_aime_gpqa.sh, eval_qwen3_4b_livecodebench.sh"]

    "SupervisedFineTuning" --> "verl"
    "AgenticRLTraining" --> "verl"
    "ModelMerger" --> "verl.model_merger"
    "RewardScoring" --> "verl.utils.reward_score"
    "SandboxFusion" --> "verl"
    "Evaluation" --> "eval_scripts"
```

**Sources:**  
- [LICENSE:1-203]()  
- docker/README.md  

---

## 5. Further Reading

- For a detailed breakdown of each dependency and its role, see [Core Dependencies](#6.1).
- For hardware and compute details, see [Hardware Requirements](#6.2).
- For legal and licensing details, see [License and Copyright](#6.3).

---

**End of Reference Documentation**

---

