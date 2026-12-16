# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [llm-localization/ascend/firefly-ascend.md](llm-localization/ascend/firefly-ascend.md)
- [llmops/FAQ.md](llmops/FAQ.md)
- [pic/damodel.jpeg](pic/damodel.jpeg)
- [pic/llm-action-v3.png](pic/llm-action-v3.png)
- [pic/llm-action-v4.jpg](pic/llm-action-v4.jpg)

</details>



The LLM Action repository (`https://github.com/liguodongiot/llm-action`) provides a comprehensive collection of resources, code examples, and tutorials for working with Large Language Models (LLMs) across their entire lifecycle. This repository covers the full spectrum of LLM engineering, from training and fine-tuning to inference, compression, evaluation, and deployment. [README.md:1-57]()

This overview introduces the repository's purpose, structure, and core components. For detailed information about specific systems, refer to their dedicated pages in this wiki.

## Repository Purpose and Scope

The LLM Action repository serves as a practical guide and reference implementation for AI engineers working with LLMs. It focuses on the technical aspects of implementing, optimizing, and deploying large language models, with particular emphasis on:

- **Training methodologies**: Full fine-tuning and Parameter-Efficient Fine-Tuning (PEFT) like LoRA/QLoRA. [README.md:100-143]()
- **Inference acceleration**: Frameworks like vLLM, SGLang, and TensorRT-LLM. [README.md:283-338]()
- **Model compression**: Quantization (GPTQ, AWQ, SmoothQuant) and pruning. [README.md:395-460]()
- **Hardware adaptation**: Support for NVIDIA GPUs and Huawei Ascend NPUs. [README.md:691-766]()
- **Performance evaluation**: Accuracy benchmarks and inference stress testing. [README.md:507-550]()

Sources: [README.md:15-54](), [README.md:100-143](), [README.md:283-338](), [README.md:395-460](), [README.md:691-766]()

## Repository Structure

The repository is organized into functional areas representing the LLM lifecycle.

### High-Level Component Map
```mermaid
flowchart TD
    Root["LLM-Action Repository"]
    
    Root --> Training["Training Systems"]
    Root --> Inference["Inference Systems"]
    Root --> Compression["Model Compression"]
    Root --> Evaluation["Model Evaluation"]
    Root --> Hardware["Hardware Platforms"]
    Root --> Applications["LLM Applications"]
    Root --> Infrastructure["AI Infrastructure"]
    Root --> Localization["Huawei Ascend Stack"]
    
    Training --> DistTraining["Distributed Training"]
    Training --> PEFT["PEFT (LoRA/QLoRA)"]
    Training --> DataEng["Data Engineering"]
    Training --> Alignment["Alignment (RLHF/DPO)"]
    
    Inference --> InferFrameworks["Inference Frameworks"]
    Inference --> InferOptimization["Inference Optimization"]
    
    Compression --> Quantization["Quantization Techniques"]
    Compression --> Pruning["Pruning & Distillation"]
    
    Hardware --> NVIDIA["NVIDIA GPU Setup"]
    Hardware --> Ascend["Huawei Ascend Environment"]
    
    Infrastructure --> DevOps["LLMOps & K8s"]
    Infrastructure --> Profiling["Profiling & Observability"]
    Infrastructure --> CompilerTech["AI Compiler & Frameworks"]
```
Sources: [README.md:17-53]()

## Core Components

### Training Systems
The repository contains resources for LLM training from 6B to 65B parameters. [README.md:106-109]() It covers:
1. **SFT/Full Fine-Tuning**: Reproducing Stanford Alpaca. [README.md:108]()
2. **PEFT**: Extensive implementations of LoRA, QLoRA, and P-Tuning v2 for models like ChatGLM, LLaMA, and Baichuan. [README.md:109-122]()
3. **Distributed Training**: Strategies including Data, Tensor, and Pipeline parallelism using DeepSpeed and Megatron-LM. [README.md:144-176]()

### Inference and Optimization
Resources for high-performance serving:
1. **Frameworks**: vLLM, SGLang, TensorRT-LLM, and LMDeploy. [README.md:283-338]()
2. **Techniques**: PagedAttention, Continuous Batching, and Speculative Decoding. [README.md:343-394]()

### Model Compression
Techniques to reduce memory footprint:
1. **Quantization**: GPTQ, AWQ, SmoothQuant, and FP8 formats. [README.md:395-460]()
2. **Pruning/Sparsity**: SparseGPT and Wanda. [README.md:461-482]()

### System Integration and Code Entity Space
The following diagram bridges the conceptual lifecycle to specific code entities and directory structures found in the repository.

```mermaid
graph TB
    subgraph "Training & Fine-Tuning"
        TrainDir["llm-train/"]
        Alpaca["alpaca/"]
        LoRA["alpaca-lora/"]
        DS["deepspeed/"]
        Megatron["megatron/"]
        TrainDir --> Alpaca & LoRA & DS & Megatron
    end
    
    subgraph "Inference & Serving"
        InferDir["llm-inference/"]
        vLLM["vllm/"]
        TRT["tensorrt-llm/"]
        SGLang["sglang/"]
        InferDir --> vLLM & TRT & SGLang
    end

    subgraph "Compression & Quant"
        CompDir["llm-compression/"]
        Quant["quantization/"]
        Prune["pruning/"]
        CompDir --> Quant & Prune
    end

    subgraph "Evaluation"
        EvalDir["llm-evaluate/"]
        Perf["performance/"]
        Precision["precision/"]
        EvalDir --> Perf & Precision
    end

    subgraph "Hardware Adaptation"
        LocalDir["llm-localization/"]
        Ascend["ascend/"]
        NPU_Env["firefly-ascend.md"]
        LocalDir --> Ascend --> NPU_Env
    end

    TrainDir --> Models["Model Weights"]
    Models --> CompDir
    CompDir --> InferDir
    InferDir --> EvalDir
    NPU_Env -.-> InferDir
```
Sources: [README.md:108-113](), [README.md:144-148](), [README.md:289-310](), [README.md:401-410](), [README.md:513-520](), [llm-localization/ascend/firefly-ascend.md:1-44]()

## Hardware Platforms and Localization

A significant portion of the repository is dedicated to **Huawei Ascend** hardware localization. [README.md:691-766]() This includes:
- **Environment Setup**: Using `ascend-toolkit` and `set_env.sh`. [llm-localization/ascend/firefly-ascend.md:8-17]()
- **MindIE**: Huawei's inference engine for NPUs. [README.md:738-745]()
- **MindFormers**: Training framework for Ascend. [README.md:746-753]()

### Cross-Platform Workflow
```mermaid
flowchart LR
    subgraph "NVIDIA Stack"
        CUDA["CUDA/NCCL"]
        PyTorch["PyTorch"]
        TRT_LLM["TensorRT-LLM"]
    end

    subgraph "Ascend Stack"
        CANN["CANN/HCCL"]
        MindSpore["MindSpore"]
        MindIE["MindIE-LLM"]
    end

    Model["Model Architecture"] --> PyTorch & MindSpore
    PyTorch --> TRT_LLM
    MindSpore --> MindIE
    
    TRT_LLM --> NV_GPU["NVIDIA H800/A800"]
    MindIE --> ASC_NPU["Ascend 910B"]
```
Sources: [README.md:691-766](), [llm-localization/ascend/firefly-ascend.md:8-17]()

## LLMOps and Infrastructure

The repository addresses production challenges such as:
- **Kubernetes (k8s)**: Deploying LLM pods and troubleshooting S3 storage connectivity. [llmops/FAQ.md:11-15]()
- **Data Engineering**: Efficient data selection and cleaning for SFT. [README.md:576-610]()
- **Profiling**: Identifying bottlenecks using tools like NVIDIA Nsight and PyTorch Profiler. [README.md:783-808]()

Sources: [llmops/FAQ.md:11-15](), [README.md:576-610](), [README.md:783-808]()

---

# Page: Training Systems

# Training Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [README.md](README.md)
- [ai-framework/pytorch/install.md](ai-framework/pytorch/install.md)
- [llm-algo/glm4.md](llm-algo/glm4.md)
- [llm-algo/qwen2.md](llm-algo/qwen2.md)
- [llm-localization/ascend/firefly-ascend.md](llm-localization/ascend/firefly-ascend.md)
- [llm-localization/ascend/mindformers/trick.md](llm-localization/ascend/mindformers/trick.md)
- [llm-train/README.md](llm-train/README.md)
- [llm-train/peft/Prefix-Tuning.md](llm-train/peft/Prefix-Tuning.md)
- [llmops/FAQ.md](llmops/FAQ.md)
- [paper/README.md](paper/README.md)
- [pic/damodel.jpeg](pic/damodel.jpeg)
- [pic/llm-action-v4.jpg](pic/llm-action-v4.jpg)
- [pic/llm/model/llm-timeline-v2.png](pic/llm/model/llm-timeline-v2.png)
- [pic/llm/train/pretrain/llm-pretrain-pipeline-v2.png](pic/llm/train/pretrain/llm-pretrain-pipeline-v2.png)

</details>



This document provides an overview of the Large Language Model (LLM) training components and techniques available in the `llm-action` repository. It covers different training approaches, distributed training strategies, parameter-efficient fine-tuning methods, and training optimization techniques.

## Training Approaches Overview

The repository supports multiple approaches for training and adapting LLMs, ranging from full-parameter updates to alignment with human preferences.

```mermaid
flowchart TD
    A["LLM Training"] --> B["Pre-training"]
    A --> C["Fine-tuning"]
    A --> D["Alignment"]
    
    C --> C1["Full Fine-tuning"]
    C --> C2["Parameter-Efficient Fine-tuning"]
    
    C2 --> P1["LoRA"]
    C2 --> P2["P-Tuning v2"]
    C2 --> P3["QLoRA"]
    C2 --> P4["Prefix Tuning"]
    C2 --> P5["GaLore"]
    
    D --> D1["RLHF"]
    D --> D2["DPO"]
    D --> D3["GRPO"]
```

Sources: [README.md:100-165](), [README.md:19-27]()

### Pre-training
Pre-training involves training a model from scratch or continuing pre-training on a large corpus. The repository provides implementations for models like LLaMA, Bloom, and GPT2 [README.md:108-113]().

### Fine-tuning
Fine-tuning adapts a pre-trained model to specific tasks:
1.  **Full Fine-tuning**: Updates all model parameters (e.g., Stanford Alpaca 7B) [README.md:108-108]().
2.  **Parameter-Efficient Fine-tuning (PEFT)**: Updates a small subset of parameters (LoRA, QLoRA, P-Tuning v2) [README.md:115-132](). For details, see [Parameter-Efficient Fine-Tuning](#2.2).

### Alignment Training
Alignment techniques ensure model outputs follow human intent:
- **RLHF**: Reinforcement Learning from Human Feedback, supported via DeepSpeed-Chat [README.md:164-173]().
- **DPO/GRPO**: Direct Preference Optimization and Group Relative Policy Optimization for efficient alignment [README.md:27-27]().

## Distributed Training Frameworks

Training large models requires distributing the workload across multiple GPUs or NPUs.

```mermaid
graph TD
    subgraph "Distributed Frameworks"
        DS["DeepSpeed"]
        M-LM["Megatron-LM"]
        M-DS["Megatron-DeepSpeed"]
        MF["MindFormers (Ascend)"]
    end

    subgraph "Code Entities"
        DS_Config["deepspeed_config.json"]
        M_Train["pretrain_gpt.py"]
        MF_Yaml["qwen2_5_72b_config.yaml"]
    end

    DS --- DS_Config
    M-LM --- M_Train
    MF --- MF_Yaml
```

Sources: [README.md:134-150](), [llm-localization/ascend/mindformers/trick.md:5-19]()

### Frameworks Supported
- **DeepSpeed**: Features ZeRO (Zero Redundancy Optimizer) stages 1, 2, and 3 [README.md:134-150]().
- **Megatron-LM**: Specialized in Tensor and Pipeline parallelism [README.md:144-144]().
- **MindFormers**: Huawei Ascend-specific training framework [llm-localization/ascend/mindformers/trick.md:5-19]().

For details on parallelism strategies, see [Distributed Training](#2.1).

## Parameter-Efficient Fine-Tuning (PEFT)

PEFT methods reduce the memory footprint by only training auxiliary weights.

```mermaid
graph TD
    subgraph "PEFT Logic"
        LoRA["LoRA (Low-Rank)"]
        PT2["P-Tuning v2"]
        PreT["Prefix Tuning"]
    end

    subgraph "Implementation Space"
        L_Code["peft/tuners/lora.py"]
        P_Code["Prefix-Tuning.md"]
        SFT_Arg["--sft_type=lora"]
    end

    LoRA --- L_Code
    PT2 --- SFT_Arg
    PreT --- P_Code
```

Sources: [README.md:115-132](), [llm-train/peft/Prefix-Tuning.md:1-10]()

- **LoRA/QLoRA**: Adds low-rank matrices; QLoRA uses 4-bit quantization [README.md:123-132]().
- **P-Tuning v2**: Uses deep prompt tuning for better performance on small models like ChatGLM-6B [README.md:121-121]().

For details, see [Parameter-Efficient Fine-Tuning](#2.2).

## Data Engineering

High-quality data is critical for both pre-training and fine-tuning.

- **Data Processing**: Deduplication, filtering, and cleaning of large-scale corpora [README.md:39-40]().
- **Data Selection**: Techniques like **LESS** for selecting high-influence samples for fine-tuning [README.md:40-40]().
- **Formatting**: Supporting SFT datasets (e.g., Alpaca format) and chat templates using Jinja [README.md:108-108]().

For details, see [Data Engineering](#2.3).

## Training Optimization Techniques

The repository highlights several techniques to improve training efficiency:

- **Mixed Precision**: Using FP16 or BF16 to speed up computation and reduce memory [llm-localization/ascend/mindformers/trick.md:14-14]().
- **Gradient Checkpointing**: Trading compute for memory by not storing intermediate activations.
- **FlashAttention**: Optimized attention kernels for faster throughput.
- **Throughput Calculation**: Calculated as `global_batch_size / device_num / per_step_seconds` [llm-localization/ascend/mindformers/trick.md:17-19]().

Sources: [llm-localization/ascend/mindformers/trick.md:17-19](), [README.md:26-26]()

## Practical Training Execution

A standard training bootstrap script (`bootstrap-llm.sh`) manages the environment and execution parameters:

| Parameter | Description |
| :--- | :--- |
| `--sft_type` | Type of fine-tuning (full, lora, etc.) |
| `--pre_model_path` | Path to the base model weights |
| `--train_dataset_path` | S3 or local path to training data |
| `--global_batch_size` | `batch_size * DP * micro_batch_num` |

Sources: [llm-localization/ascend/mindformers/trick.md:5-14](), [README.md:102-113]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/llm-base/distribution-parallelism/README.md](docs/llm-base/distribution-parallelism/README.md)
- [docs/llm-base/distribution-parallelism/auto-parallel/Alpa.md](docs/llm-base/distribution-parallelism/auto-parallel/Alpa.md)
- [docs/llm-base/distribution-parallelism/auto-parallel/Flexflow.md](docs/llm-base/distribution-parallelism/auto-parallel/Flexflow.md)
- [docs/llm-base/distribution-parallelism/auto-parallel/Galvatron.md](docs/llm-base/distribution-parallelism/auto-parallel/Galvatron.md)
- [docs/llm-base/distribution-parallelism/auto-parallel/Mesh-Tensorflow.md](docs/llm-base/distribution-parallelism/auto-parallel/Mesh-Tensorflow.md)
- [docs/llm-base/distribution-parallelism/auto-parallel/README.md](docs/llm-base/distribution-parallelism/auto-parallel/README.md)
- [docs/llm-base/distribution-parallelism/auto-parallel/Unity.md](docs/llm-base/distribution-parallelism/auto-parallel/Unity.md)
- [docs/llm-base/distribution-parallelism/auto-parallel/auto-parallel.md](docs/llm-base/distribution-parallelism/auto-parallel/auto-parallel.md)
- [docs/llm-base/distribution-parallelism/auto-parallel/gspmd.md](docs/llm-base/distribution-parallelism/auto-parallel/gspmd.md)
- [docs/llm-base/distribution-parallelism/data-parallelism/README.md](docs/llm-base/distribution-parallelism/data-parallelism/README.md)
- [docs/llm-base/distribution-parallelism/moe-parallel/README.md](docs/llm-base/distribution-parallelism/moe-parallel/README.md)
- [docs/llm-base/distribution-parallelism/moe-parallel/moe-framework.md](docs/llm-base/distribution-parallelism/moe-parallel/moe-framework.md)
- [docs/llm-base/distribution-parallelism/moe-parallel/moe-parallel.md](docs/llm-base/distribution-parallelism/moe-parallel/moe-parallel.md)
- [docs/llm-base/distribution-parallelism/moe-parallel/paddle_moe.py](docs/llm-base/distribution-parallelism/moe-parallel/paddle_moe.py)
- [docs/llm-base/distribution-parallelism/multidimensional-hybrid-parallel/README.md](docs/llm-base/distribution-parallelism/multidimensional-hybrid-parallel/README.md)
- [docs/llm-base/distribution-parallelism/pipeline-parallelism/README.md](docs/llm-base/distribution-parallelism/pipeline-parallelism/README.md)
- [docs/llm-base/distribution-parallelism/tensor-parallel/README.md](docs/llm-base/distribution-parallelism/tensor-parallel/README.md)
- [docs/llm-base/distribution-parallelism/tensor-parallel/tensor-parallel.md](docs/llm-base/distribution-parallelism/tensor-parallel/tensor-parallel.md)
- [docs/llm-base/distribution-training/README.md](docs/llm-base/distribution-training/README.md)
- [docs/llm-base/rlhf/README.md](docs/llm-base/rlhf/README.md)
- [llm-train/slurm/deepspeed/pp-standalone-singularity-v2.slurm](llm-train/slurm/deepspeed/pp-standalone-singularity-v2.slurm)

</details>



This document provides a technical overview of distributed training techniques for Large Language Models (LLMs). Training modern LLMs requires partitioning models and data across hundreds or thousands of GPUs/NPUs to overcome memory limitations and reduce training time.

## Parallelism Strategies

Distributed training employs multiple strategies to partition the workload. These strategies are often combined into hybrid approaches like 3D parallelism (DP + TP + PP).

```mermaid
graph TD
    subgraph "Parallelism Space"
        DP["Data Parallelism (DP)"]
        ZeRO["ZeRO (Redundancy Elimination)"]
        subgraph "Model Parallelism (MP)"
            TP["Tensor Parallelism (TP)"]
            PP["Pipeline Parallelism (PP)"]
            MoE["MoE Parallelism"]
        end
        AP["Auto Parallelism"]
    end

    subgraph "Framework Implementation"
        MLM["Megatron-LM (TP, PP)"]
        DS["DeepSpeed (ZeRO, PP)"]
        MDS["Megatron-DeepSpeed (Hybrid)"]
        Alpa["Alpa (Auto DP/ILP)"]
        FF["FlexFlow (SOAP Search)"]
    end

    DP --> DS
    ZeRO --> DS
    TP --> MLM
    PP --> MLM
    PP --> DS
    AP --> Alpa
    AP --> FF
```
Sources: 
- `docs/llm-base/distribution-parallelism/multidimensional-hybrid-parallel/README.md`
- `docs/llm-base/distribution-parallelism/auto-parallel/Alpa.md`
- `docs/llm-base/distribution-parallelism/auto-parallel/Flexflow.md`

### Data Parallelism (DP)
In DP, the model is replicated across all devices, but each device processes a different subset of the global batch. Gradients are synchronized via `All-Reduce` [docs/llm-base/distribution-parallelism/auto-parallel/Mesh-Tensorflow.md:9-11]().

**ZeRO (Zero Redundancy Optimizer)**
Standard DP replicates optimizer states, gradients, and parameters. ZeRO (implemented in DeepSpeed) shards these states:
*   **ZeRO-1**: Shards Optimizer States [docs/llm-base/distribution-parallelism/multidimensional-hybrid-parallel/README.md:13]().
*   **ZeRO-2**: Shards Gradients + Optimizer States [docs/llm-base/distribution-parallelism/multidimensional-hybrid-parallel/README.md:14]().
*   **ZeRO-3**: Shards Parameters + Gradients + Optimizer States [docs/llm-base/distribution-parallelism/multidimensional-hybrid-parallel/README.md:192-195]().

### Tensor Parallelism (TP)
TP partitions individual tensors (e.g., Attention or MLP layers) across multiple GPUs. This is typically used for intra-node communication due to high bandwidth requirements (NVLink) [docs/llm-base/distribution-parallelism/multidimensional-hybrid-parallel/README.md:231-234]().
*   **Example**: Megatron-LM uses TP to split the Feed-Forward Network (FFN) and Attention heads [docs/llm-base/distribution-parallelism/multidimensional-hybrid-parallel/README.md:163-165]().

### Pipeline Parallelism (PP)
PP partitions model layers across devices. Micro-batches are processed sequentially through stages to minimize "bubbles" (idle time) [docs/llm-base/distribution-parallelism/pipeline-parallelism/README.md:5-7]().
*   **Global Batch Size Formula**: `mbs * chunks * dp_degree` [docs/llm-base/distribution-parallelism/pipeline-parallelism/README.md:7]().
*   **Scheduling**: Common strategies include GPipe and 1F1B (One-Forward-One-Backward) [docs/llm-base/distribution-parallelism/auto-parallel/Alpa.md:127-128]().

### Mixture-of-Experts (MoE) Parallelism
MoE models replace standard FFN layers with a智囊团 (think tank) of experts. A `Gating` network (router) dispatches tokens to specific experts [docs/llm-base/distribution-parallelism/moe-parallel/README.md:66-76]().
*   **GShard**: Uses Top-2 gating; expert layers are sharded across devices [docs/llm-base/distribution-parallelism/moe-parallel/README.md:28-30]().
*   **Switch Transformer**: Routes to only 1 expert for maximum sparsity [docs/llm-base/distribution-parallelism/moe-parallel/README.md:34-36]().

## Auto-Parallelism Frameworks

Auto-parallelism systems aim to find the optimal partitioning strategy automatically.

| Framework | Strategy | Optimization Method |
| :--- | :--- | :--- |
| **FlexFlow** | SOAP (Sample, Operator, Attribute, Parameter) | MCMC search + Execution Simulator [docs/llm-base/distribution-parallelism/auto-parallel/Flexflow.md:80-83]() |
| **Alpa** | Intra-op (TP/DP) & Inter-op (PP) | ILP (Integer Linear Programming) & DP (Dynamic Programming) [docs/llm-base/distribution-parallelism/auto-parallel/Alpa.md:55-62]() |
| **GSPMD** | SPMD (Single Program Multiple Data) | User annotations + Compiler-based partitioning [docs/llm-base/distribution-parallelism/auto-parallel/gspmd.md:18-20]() |
| **Mesh-TF** | Generalized Batch Splitting | Domain Specific Language (DSL) for tensor layout [docs/llm-base/distribution-parallelism/auto-parallel/Mesh-Tensorflow.md:21-24]() |

### Alpa Workflow
Alpa partitions the problem into two levels to match cluster hierarchy:
1.  **Inter-op Pass**: Uses Dynamic Programming to slice the computation graph into stages and assign them to device meshes [docs/llm-base/distribution-parallelism/auto-parallel/Alpa.md:57-58]().
2.  **Intra-op Pass**: Uses ILP to optimize tensor sharding (TP/DP) within a single mesh, minimizing communication cost [docs/llm-base/distribution-parallelism/auto-parallel/Alpa.md:59-60]().

Sources:
- `docs/llm-base/distribution-parallelism/auto-parallel/Alpa.md`
- `docs/llm-base/distribution-parallelism/auto-parallel/Flexflow.md`
- `docs/llm-base/distribution-parallelism/auto-parallel/gspmd.md`

## Hybrid Parallelism in Practice

Large models use "Multi-dimensional Hybrid Parallelism" to scale to thousands of GPUs.

### Training Configuration Examples
| Model | Parameters | DP | TP | PP | ZeRO | Hardware |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Bloom** | 176B | 8 | 4 | 12 | ZeRO-1 | 384x A100 80G [docs/llm-base/distribution-parallelism/multidimensional-hybrid-parallel/README.md:13]() |
| **MT-NLG** | 530B | 16 | 8 | 35 | - | 4480x A100 80G [docs/llm-base/distribution-parallelism/multidimensional-hybrid-parallel/README.md:17]() |
| **GLM** | 130B | 24 | 4 | 8 | ZeRO-1 | 768x A100 40G [docs/llm-base/distribution-parallelism/multidimensional-hybrid-parallel/README.md:15]() |
| **CodeGeeX** | 13B | 192 | 8 | - | ZeRO-2 | 1536x Ascend 910 [docs/llm-base/distribution-parallelism/multidimensional-hybrid-parallel/README.md:14]() |

### Execution Script Example (DeepSpeed PP)
A Slurm script for pipeline parallelism using Singularity containers:
[llm-train/slurm/deepspeed/pp-standalone-singularity-v2.slurm:23-30]()
```bash
srun --mpi=pmix_v3 singularity run --nv \
  deepspeed.sif \
  python -m torch.distributed.run \
  --nproc_per_node 4 \
  train.py --deepspeed_config=ds_config.json -p 2 --steps=200
```
Sources:
- `docs/llm-base/distribution-parallelism/multidimensional-hybrid-parallel/README.md`
- `llm-train/slurm/deepspeed/pp-standalone-singularity-v2.slurm`

## Data Flow and Communication

Distributed training relies on efficient collective communication primitives.

```mermaid
flowchart LR
    subgraph "Intra-Node (High Bandwidth)"
        GPU0 <-->|NVLink| GPU1
    end
    subgraph "Inter-Node (Low Bandwidth)"
        NodeA <-->|InfiniBand/EFA| NodeB
    end
    
    subgraph "Collective Ops"
        AR["All-Reduce (Sum Gradients)"]
        RS["Reduce-Scatter (ZeRO Sharding)"]
        AG["All-Gather (Parameter Re-collection)"]
        P2P["P2P Send/Recv (Pipeline Stages)"]
    end
```

### Key Considerations
*   **Precision**: Using FP16 for massive LLMs can lead to stability issues; BF16 is preferred for larger models like Bloom-176B [docs/llm-base/distribution-training/README.md:5](), [docs/llm-base/distribution-parallelism/multidimensional-hybrid-parallel/README.md:79]().
*   **Cross-mesh Resharding**: In Alpa, when adjacent pipeline stages have different sharding specs, the system generates P2P send/recv primitives to redistribute tensors [docs/llm-base/distribution-parallelism/auto-parallel/Alpa.md:145]().

Sources:
- `docs/llm-base/distribution-parallelism/multidimensional-hybrid-parallel/README.md`
- `docs/llm-base/distribution-parallelism/auto-parallel/Alpa.md`
- `docs/llm-base/distribution-training/README.md`

---

# Page: Parameter-Efficient Fine-Tuning

# Parameter-Efficient Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-framework/jax/README.md](ai-framework/jax/README.md)
- [docs/llm-peft/LoRA-FA.md](docs/llm-peft/LoRA-FA.md)
- [docs/llm-peft/MAM_Adapter.md](docs/llm-peft/MAM_Adapter.md)
- [docs/llm-peft/README.md](docs/llm-peft/README.md)
- [docs/llm-peft/ReLoRA.md](docs/llm-peft/ReLoRA.md)
- [faq/FAQ.md](faq/FAQ.md)
- [llm-application/.DS_Store](llm-application/.DS_Store)
- [llm-application/langchain/.DS_Store](llm-application/langchain/.DS_Store)
- [llm-application/langchain/README.md](llm-application/langchain/README.md)
- [llm-application/langchain/serve.py](llm-application/langchain/serve.py)
- [llm-application/langchain/tutorials/client.py](llm-application/langchain/tutorials/client.py)
- [llm-application/langchain/tutorials/serve.py](llm-application/langchain/tutorials/serve.py)
- [llmops/tq-llm/train/README.md](llmops/tq-llm/train/README.md)
- [llmops/tq-llm/train/bootstrap-llm.sh](llmops/tq-llm/train/bootstrap-llm.sh)
- [paper/training/GaLore.md](paper/training/GaLore.md)

</details>



Parameter-Efficient Fine-Tuning (PEFT) encompasses techniques that allow adapting large language models (LLMs) to specific tasks without updating all model parameters. This page documents the PEFT approaches implemented in the LLM Action repository, their principles, and practical usage. For information about distributed training techniques, see [Distributed Training](2.1).

## Introduction to Parameter-Efficient Fine-Tuning

Fine-tuning large language models for specific tasks can be computationally expensive due to the billions of parameters in modern LLMs. PEFT addresses this challenge by updating only a small subset of parameters or introducing a limited number of new trainable parameters, significantly reducing computational and memory requirements while maintaining performance comparable to full fine-tuning.

```mermaid
flowchart TD
    subgraph "Fine-Tuning Approaches"
        FT["Full Fine-Tuning\n(All parameters updated)"]
        PEFT_M["Parameter-Efficient Fine-Tuning\n(Subset of parameters updated)"]
    end

    PEFT_M --> ADAPTER["Adapter-based Methods"]
    PEFT_M --> PROMPT["Prompt-based Methods"]
    PEFT_M --> LOWRANK["Low-Rank Methods"]
    PEFT_M --> GRADIENT["Gradient-based Methods"]

    ADAPTER --> AT["Adapter Tuning"]
    ADAPTER --> MAM["MAM Adapter"]

    PROMPT --> PT["Prompt Tuning"]
    PROMPT --> PTUNING["P-Tuning"]
    PROMPT --> PTUNINGV2["P-Tuning v2"]
    PROMPT --> PREFIX["Prefix Tuning"]

    LOWRANK --> LORA["LoRA"]
    LOWRANK --> ADALORA["AdaLoRA"]
    LOWRANK --> QLORA["QLoRA"]

    GRADIENT --> GALORE["GaLore"]
```

Sources: [llmops/tq-llm/train/bootstrap-llm.sh:168-200](), [paper/training/GaLore.md:8-45]()

## PEFT Methods Overview

### Low-Rank Adaptation (LoRA) and Variants

LoRA represents weight updates as products of low-rank matrices, significantly reducing the number of trainable parameters.

*   **LoRA**: Updates weights $W$ with $W + \Delta W$, where $\Delta W = BA$ ($B$ and $A$ are low-rank matrices).
*   **QLoRA**: Combines LoRA with 4-bit quantization (NF4) to enable fine-tuning of large models on consumer hardware.
*   **AdaLoRA**: Dynamically allocates parameter budget among weight matrices based on their importance.

**Code Entity Mapping: LoRA Training Configuration**
The following diagram bridges the conceptual LoRA parameters to the implementation found in the training bootstrap scripts.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Rank["Rank (Capacity)"]
        Alpha["Scaling Factor"]
        Dropout["Regularization"]
    end

    subgraph "Code Entity Space (bootstrap-llm.sh)"
        Rank --> lora_rank["--lora_rank"]
        Alpha --> lora_alpha["--lora_alpha"]
        Dropout --> lora_dropout["--lora_dropout"]
    end

    subgraph "PEFT Framework (HuggingFace)"
        lora_rank --> LoraConfig["LoraConfig(r=...)"]
        lora_alpha --> LoraConfig
        lora_dropout --> LoraConfig
    end
```

Sources: [llmops/tq-llm/train/bootstrap-llm.sh:54-62](), [llmops/tq-llm/train/bootstrap-llm.sh:186-198]()

### GaLore (Gradient Low-Rank Projection)

GaLore is a memory-efficient strategy that allows full-parameter learning but with the memory efficiency of low-rank methods. Unlike LoRA, which adds adapters, GaLore projects the gradients into a low-rank space.

*   **Key Feature**: Can train a 7B model on a single consumer GPU (e.g., RTX 4090) by specifying `--optimizer=galore_adamw8bit_per_layer`.
*   **Implementation**: Uses `GaLoreAdamW8bit` and supports per-layer weight updates to further save memory.
*   **Restriction**: Currently, per-layer updates only support single GPU training (`--single_gpu`) and cannot be used with `DistributedDataParallel`.

Sources: [paper/training/GaLore.md:8-48]()

## Practical Implementation and Training Scripts

The repository provides a unified entry point for different fine-tuning types via `bootstrap-llm.sh`.

### Memory Optimization Techniques
When performing PEFT (especially LoRA), the following techniques are used to reduce VRAM consumption:
1.  **Gradient Checkpointing**: Trades compute for memory by not storing all intermediate activations.
2.  **Gradient Accumulation**: Simulates larger batch sizes with limited memory.
3.  **BitsAndBytes**: Used for 8-bit or 4-bit quantization.

Sources: [llmops/tq-llm/train/README.md:25-33](), [faq/FAQ.md:125-141]()

### Data Flow for Fine-Tuning Task
The following diagram illustrates how the system transitions from configuration to execution within the `tq-llm` training pipeline.

```mermaid
sequenceDiagram
    participant User
    participant BS as bootstrap-llm.sh
    participant DS as data_prehandle.sh
    participant BT as bootstrap-llm-lora.sh
    participant HF as HuggingFace/PEFT

    User->>BS: Run with --sft_type=lora
    BS->>BS: Parse --lora_rank, --lora_alpha
    BS->>DS: Download data/model from S3
    BS->>BT: Invoke LoRA specific script
    BT->>HF: Initialize LoraConfig
    BT->>HF: get_peft_model()
    HF-->>BT: Return model with adapters
    BT->>BT: Start Training Loop
```

Sources: [llmops/tq-llm/train/bootstrap-llm.sh:7-63](), [llmops/tq-llm/train/bootstrap-llm.sh:150-153](), [llmops/tq-llm/train/bootstrap-llm.sh:184-201]()

## Troubleshooting and FAQ

### Common PEFT Issues
*   **Gradient Issues**: If "element 0 of tensors does not require grad" occurs during LoRA (FP16), use `model.enable_input_require_grads()` or ensure `is_trainable=True` when loading the `PeftModel`.
*   **Hardware Constraints**: 
    *   H100/H800 GPUs may encounter `cublasLt` errors when using `LLM.int8()` for fine-tuning. Upgrading CUDA to 12+ is recommended.
    *   On RTX 4090, if DeepSpeed Zero3 Offload fails with "Unsupported gpu architecture", ensure CUDA 11.8+ is used to support `compute_89`.
*   **Initialization**: When using DeepSpeed with PEFT, set `empty_init=False` in `AutoModel.from_pretrained` to avoid `NotImplementedError: Cannot copy out of meta tensor`.

Sources: [faq/FAQ.md:22-47](), [faq/FAQ.md:58-85](), [faq/FAQ.md:127-152](), [faq/FAQ.md:158-174]()

## Best Practices for PEFT

| Feature | Recommendation |
| :--- | :--- |
| **Quantization** | Use `BitsAndBytesConfig` for QLoRA to fit large models in small VRAM. |
| **Rank Selection** | Start with `lora_rank=8` or `16`. For complex tasks, increase to `64`. |
| **Optimizer** | For GaLore, use `galore_adamw8bit_per_layer` on single GPUs. |
| **Environment** | Use `conda activate` via the `--conda_env` flag in bootstrap scripts. |

Sources: [llmops/tq-llm/train/bootstrap-llm.sh:9-11](), [llmops/tq-llm/train/bootstrap-llm.sh:186-192](), [paper/training/GaLore.md:23-45](), [faq/FAQ.md:8-10]()

---

# Page: Data Engineering

# Data Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-framework/pai-megatron-patch/README.md](ai-framework/pai-megatron-patch/README.md)
- [docs/llm-base/multimodal/sora.md](docs/llm-base/multimodal/sora.md)
- [llm-data-engineering/README.md](llm-data-engineering/README.md)
- [llm-data-engineering/dataset/README.md](llm-data-engineering/dataset/README.md)
- [llm-data-engineering/dataset/baichuan2.md](llm-data-engineering/dataset/baichuan2.md)
- [llm-data-engineering/dataset/chinese-corpus-all.md](llm-data-engineering/dataset/chinese-corpus-all.md)
- [llm-data-engineering/dataset/english-corpus-all.md](llm-data-engineering/dataset/english-corpus-all.md)
- [llm-data-engineering/reference.md](llm-data-engineering/reference.md)
- [llm-data-engineering/sft-dataset/baichuan2_test.py](llm-data-engineering/sft-dataset/baichuan2_test.py)
- [llm-data-engineering/sft-dataset/firefly-template.py](llm-data-engineering/sft-dataset/firefly-template.py)
- [llm-data-engineering/sft-dataset/jinja-demo.py](llm-data-engineering/sft-dataset/jinja-demo.py)
- [llm-data-engineering/sft-dataset/jinja-llm-baichuan.py](llm-data-engineering/sft-dataset/jinja-llm-baichuan.py)
- [llm-data-engineering/sft-dataset/jinja-llm-baichuan2.py](llm-data-engineering/sft-dataset/jinja-llm-baichuan2.py)
- [llm-data-engineering/sft-dataset/jinja-llm-bloom.py](llm-data-engineering/sft-dataset/jinja-llm-bloom.py)
- [llm-data-engineering/sft-dataset/jinja-llm-chatglm3.py](llm-data-engineering/sft-dataset/jinja-llm-chatglm3.py)
- [llm-data-engineering/sft-dataset/jinja-llm.py](llm-data-engineering/sft-dataset/jinja-llm.py)
- [paper/data/LESS.md](paper/data/LESS.md)

</details>



This page covers the data engineering components and processes used for preparing, processing, and selecting data for Large Language Model (LLM) training and fine-tuning in the `llm-action` repository. Data engineering is a critical foundation for successful LLM development, as the quality and characteristics of training data directly impact model performance.

For information about the actual training processes that use this data, see [Distributed Training](#2.1) and [Parameter-Efficient Fine-Tuning](#2.2).

## Overview of LLM Data Engineering

Data engineering for LLMs encompasses the entire lifecycle of data preparation - from collection and cleaning to formatting and efficient selection. The repository implements several data processing pipelines tailored for different stages of LLM development, including pretraining, supervised fine-tuning (SFT), and targeted instruction tuning.

```mermaid
flowchart TB
    subgraph "LLM Data Engineering"
        DataCollection["Data Collection"]
        DataProcessing["Data Processing"]
        DataFormatting["Data Formatting & Templating"]
        DataSelection["Efficient Data Selection"]
        
        DataCollection --> DataProcessing
        DataProcessing --> DataFormatting
        DataFormatting --> DataSelection
    end
    
    subgraph "LLM Training"
        PreTraining["Pre-training"]
        SFT["Supervised Fine-Tuning"]
        RLHF["Reinforcement Learning from Human Feedback"]
    end
    
    DataFormatting --> PreTraining
    DataFormatting --> SFT
    DataSelection --> SFT
    DataSelection --> RLHF
```

Sources: [README.md:626-643]()

## Pretraining Data Pipeline

The pretraining data pipeline focuses on processing large volumes of text data. This involves extensive cleaning, deduplication, and quality filtering. The repository references major datasets such as WuDaoCorpus 2.0 and the Pile to demonstrate data variety and volume requirements [llm-data-engineering/dataset/README.md:35-46]().

### Pre-training Corpus Composition
Industry models often utilize a mixture of filtered documents:
*   **OPT-175B**: Uses BookCorpus, CC-Stories, The Pile (including Wikipedia, HackerNews), and CCNewsV2 [llm-data-engineering/dataset/README.md:37-45]().
*   **Bloom-176B**: 41.5TB of deduplicated text covering 46 natural languages and 13 programming languages [llm-data-engineering/dataset/README.md:61-64]().

### Data Preparation Workflow
The repository provides scripts for preparing pre-training data for frameworks like Megatron-LM, including downloading raw samples and converting them to binary formats like `.bin` and `.idx` for efficient loading [ai-framework/pai-megatron-patch/README.md:9-26]().

```mermaid
flowchart LR
    Raw["Raw Text (JSON/JSONL)"] -- "Pai-Megatron-Patch" --> Conversion["model_convertor.sh"]
    Conversion --> Binary["Binary Data (.bin/.idx)"]
    Binary --> Pretrain["run_pretrain_megatron_llama.sh"]
```

Sources: [ai-framework/pai-megatron-patch/README.md:146-156](), [ai-framework/pai-megatron-patch/README.md:201-221]()

## Data Templating and Formatting

The repository contains extensive support for formatting conversational data for different LLM architectures. These templates standardize how system prompts, user inputs, and assistant responses are structured.

### Template Structure
The repository uses a `Template` dataclass to define formatting rules for different models.

```mermaid
classDiagram
    class Template {
        +template_name: str
        +system_format: str
        +user_format: str
        +assistant_format: str
        +system: str
        +stop_word: str
    }
    
    class TemplateRegistry {
        +template_dict: Dict
        +register_template(name, system, user, assistant, system_prompt, stop)
    }
    
    TemplateRegistry --> Template : manages
```

Sources: [llm-data-engineering/sft-dataset/firefly-template.py:5-28]()

### Supported Model Templates
Standardized templates are registered for numerous popular LLM architectures:

| Model Family | System Format | User Format | Assistant Format | Stop Word |
|--------------|--------------|-------------|------------------|-----------|
| **Qwen** | `<|im_start|>system\n{content}<|im_end|>\n` | `<|im_start|>user\n{content}<|im_end|>\n<|im_start|>assistant\n` | `{content}<|im_end|>\n` | `<|im_end|>` |
| **ChatGLM3** | `{content}` | `{content}` | `{content}` | `</s>` |
| **Baichuan** | N/A | `<reserved_102>{content}<reserved_103>` | `{content}</s>` | `</s>` |
| **Baichuan2** | N/A | `<reserved_106>{content}<reserved_107>` | `{content}</s>` | `</s>` |
| **LLaMA2** | `<<SYS>>\n{content}\n<</SYS>>\n\n` | `[INST]{content}[/INST]` | `{content} </s>` | `</s>` |
| **InternLM2**| `<|im_start|>system\n{content}<|im_end|>\n` | `<|im_start|>user\n{content}<|im_end|>\n<|im_start|>assistant\n` | `{content}<|im_end|>\n` | `<|im_end|>` |

Sources: [llm-data-engineering/sft-dataset/firefly-template.py:64-116](), [llm-data-engineering/sft-dataset/firefly-template.py:173-188](), [llm-data-engineering/sft-dataset/firefly-template.py:201-214]()

### Jinja2 Template Rendering
The repository leverages Jinja2 for dynamic rendering of chat messages. This allows for logic like `add_generation_prompt` which appends the final assistant prefix for inference [llm-data-engineering/sft-dataset/jinja-llm.py:21-23]().

```python
# Compiled template rendering logic
jinja_env = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True)
compiled_template = jinja_env.from_string(chat_template)

rendered_chat = compiled_template.render(
    messages=chat, 
    add_generation_prompt=True,
    prompt=prompt
)
```

Sources: [llm-data-engineering/sft-dataset/jinja-llm-chatglm3.py:29-52](), [llm-data-engineering/sft-dataset/jinja-llm-baichuan2.py:51-78]()

## Efficient Data Selection: LESS

The repository implements **LESS** (Low-rank gradient Similarity Search), an optimization-aware method to select influential data for targeted instruction tuning.

### LESS Core Algorithm
LESS identifies a small subset (typically 5%) of a large dataset that is most relevant to a specific target capability [paper/data/LESS.md:5-7]().

```mermaid
flowchart TB
    subgraph "Data Entity Space"
        CandidateData["Candidate Dataset D"]
        TargetData["Target Examples D_val"]
        Store["Gradient Data Store"]
    end

    subgraph "Implementation Flow"
        Warmup["LoRA Warmup Training"]
        Proj["Random Projection"]
        Compute["Gradient Similarity Scoring"]
    end

    CandidateData --> Warmup
    Warmup -- "Optimizer State" --> Proj
    Proj --> Store
    TargetData --> Compute
    Store --> Compute
    Compute --> FinalSubset["5% Influential Subset"]
```

Sources: [paper/data/LESS.md:9-15](), [paper/data/LESS.md:160-166]()

### Key Technical Innovations in LESS
1.  **Adam Compatibility**: Unlike previous SGD-based methods, LESS adapts influence formulas for the Adam optimizer by using the optimizer's first and second moment terms ($\Gamma(z;\theta^t)$) [paper/data/LESS.md:110-118]().
2.  **Sequence-Level Normalization**: To prevent the selection of biased short sequences (which naturally have higher gradient norms), LESS uses **cosine similarity** instead of raw dot products for influence estimation [paper/data/LESS.md:120-136]().
3.  **Low-Rank Projection**: Uses LoRA and random projection to reduce high-dimensional model gradients into manageable low-dimensional features for the Gradient Data Store [paper/data/LESS.md:161-166]().

Sources: [paper/data/LESS.md:135-141](), [paper/data/LESS.md:159-166]()

## Data Processing for Chat Models

Fine-tuning chat models requires specific handling of multi-turn history.

### Chat History Management
The repository includes logic in `build_chat_input` to parse messages into rounds and truncate history based on `max_history_tokens` [llm-data-engineering/sft-dataset/baichuan2_test.py:6-25]().

```python
# Truncation logic from most recent back to oldest
for round in rounds[::-1]:
    # ... build round_tokens ...
    if len(history_tokens) == 0 or len(history_tokens) + len(round_tokens) <= max_history_tokens:
        history_tokens = round_tokens + history_tokens
    else:
        break
```

Sources: [llm-data-engineering/sft-dataset/baichuan2_test.py:42-54]()

## Conclusion

The data engineering suite in `llm-action` provides a robust pipeline for preparing high-quality datasets. By combining standardized Jinja2 templating with advanced influence-based selection methods like LESS, the repository enables efficient training that focuses on the most impactful data samples.

---

# Page: Inference Systems

# Inference Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [README.md](README.md)
- [docs/llm-inference/README.md](docs/llm-inference/README.md)
- [llm-algo/FLOPs.md](llm-algo/FLOPs.md)
- [llm-application/Higress.md](llm-application/Higress.md)
- [llm-application/one-api.md](llm-application/one-api.md)
- [llm-compression/quantization/fp6.md](llm-compression/quantization/fp6.md)
- [llm-inference/deepspeed-mii/README.md](llm-inference/deepspeed-mii/README.md)
- [llm-inference/huggingface-tgi/README.md](llm-inference/huggingface-tgi/README.md)
- [llm-inference/huggingface-transformer/README.md](llm-inference/huggingface-transformer/README.md)
- [llm-localization/ascend/firefly-ascend.md](llm-localization/ascend/firefly-ascend.md)
- [llmops/FAQ.md](llmops/FAQ.md)
- [pic/damodel.jpeg](pic/damodel.jpeg)
- [pic/llm-action-v4.jpg](pic/llm-action-v4.jpg)

</details>



This document provides a high-level overview of the inference engines and optimization techniques for Large Language Models (LLMs) within the `llm-action` repository. It serves as a central hub for understanding how models are deployed, managed, and accelerated in production environments.

For information about the end-to-end lifecycle, see [Overview](#1).

## Overview of LLM Inference

Inference systems bridge the gap between trained model weights and real-time user applications. The core challenge in LLM inference is managing the autoregressive nature of generation, which is memory-bound and computationally intensive. Modern systems address these through specialized scheduling and memory management techniques. [README.md:28-30]().

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        prompt["User Prompt"]
        response["Generated Text"]
    end

    subgraph "Code Entity Space: Inference Engine"
        direction TB
        tokenizer["Tokenizer"]
        scheduler["Continuous Batching Scheduler"]
        engine["Model Executor"]
        kvcache["KV Cache Manager"]
    end

    prompt --> tokenizer
    tokenizer --> scheduler
    scheduler --> engine
    engine <--> kvcache
    engine --> response

    subgraph "Optimization Layer"
        pagedAttn["PagedAttention"]
        specDec["Speculative Decoding"]
    end

    pagedAttn -.-> kvcache
    specDec -.-> engine
```
Sources: [README.md:28-30](), [llm-inference/README.md:5-14]()

## Inference Frameworks

The repository covers a wide array of inference frameworks, each optimized for specific hardware or deployment scenarios. These frameworks handle the complexities of loading weights, managing GPU memory, and providing high-performance APIs.

*   **vLLM**: Highly popular for its `PagedAttention` mechanism which optimizes KV cache memory. [README.md:180]().
*   **TensorRT-LLM**: NVIDIA's official library for high-performance inference on Tensor Cores. [llm-inference/tensorrt-llm/README.md:20-28]().
*   **LMDeploy**: A toolkit for compressing, deploying, and serving LLMs, featuring the TurboMind engine. [llm-inference/lmdeploy/README.md:15-21]().
*   **DeepSpeed-Inference**: Part of the DeepSpeed suite, often combined with `DeepSpeed-MII` for fast generation. [llm-inference/deepspeed-mii/README.md:7-8]().
*   **MindIE**: Huawei's specialized inference engine for Ascend NPU hardware. [README.md:44]().
*   **HuggingFace TGI**: A toolkit for deploying and serving LLMs with optimized transformers. [llm-inference/huggingface-tgi/README.md:3]().

For details, see [Inference Frameworks](#3.1).

## Decoding Methods

Decoding strategies determine how the model selects the next token from its predicted probability distribution. This repo covers both standard sampling and advanced acceleration techniques.

| Method | Description | Code Reference |
| :--- | :--- | :--- |
| **Greedy/Sampling** | Basic next-token selection (Top-K, Top-P, Temperature). | [llm-inference/huggingface-transformer/README.md:4-5]() |
| **Speculative Decoding** | Using a small "draft" model to predict tokens for a larger "target" model to verify. | [docs/llm-inference/README.md:14-15]() |
| **Medusa** | Accelerating generation with multiple decoding heads without a separate draft model. | [docs/llm-inference/README.md:17-21]() |
| **Guided Generation** | Constraining output to specific formats (e.g., JSON) using tools like `Outlines`. | [README.md:41]() |

For details, see [Decoding Methods](#3.2).

## Inference Optimization

Optimization techniques are critical for reducing latency (Time to First Token - TTFT) and increasing throughput (Tokens Per Second - TPS).

### Memory and Throughput Optimizations
1.  **PagedAttention**: Manages KV cache in non-contiguous memory blocks to eliminate fragmentation, implemented in `vLLM`. [README.md:180]().
2.  **Continuous Batching**: Allows new requests to be inserted into a batch as soon as others finish, rather than waiting for the whole batch to complete. [llm-inference/lmdeploy/README.md:15-21]().
3.  **FlashAttention / FlashDecoding**: IO-aware attention kernels that significantly speed up long-context processing. [llm-localization/ascend/firefly-ascend.md:3-8]().

### Hardware Acceleration Architecture
The following diagram maps high-level optimization concepts to specific system implementations and hardware interfaces.

```mermaid
graph TD
    subgraph "Optimization Technique"
        CB["Continuous Batching"]
        PA["PagedAttention"]
        FA["FlashAttention"]
    end

    subgraph "System Implementation"
        VLLM["vLLM Engine"]
        TRT["TensorRT-LLM"]
        MIE["MindIE-LLM"]
    end

    subgraph "Hardware Interface"
        CUDA["NVIDIA CUDA / NCCL"]
        CANN["Huawei CANN / HCCL"]
    end

    CB --> VLLM & TRT & MIE
    PA --> VLLM
    FA --> CUDA & CANN
    
    VLLM --> CUDA
    TRT --> CUDA
    MIE --> CANN
```
Sources: [README.md:180-189](), [llm-localization/ascend/firefly-ascend.md:8-17](), [llm-inference/tensorrt-llm/README.md:20-28]()

For details, see [Inference Optimization](#3.3).

## Performance and Monitoring

Effective inference requires rigorous benchmarking of metrics like throughput, latency, and GPU memory utilization. Tools like `nvidia-smi` and `npu-smi` are used to monitor hardware health during stress tests. [llm-localization/ascend/ascend-npu-smi.md:14-48]().

For evaluation and benchmarking details, see [Model Evaluation](#5).

Sources:
- [README.md:28-30, 180-189]()
- [llm-inference/README.md:4-41]()
- [docs/llm-inference/README.md:5-21]()
- [llm-inference/lmdeploy/README.md:15-21]()
- [llm-localization/ascend/firefly-ascend.md:3-17]()

---

# Page: Inference Frameworks

# Inference Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-framework/TensorRT-Model-Optimizer.md](ai-framework/TensorRT-Model-Optimizer.md)
- [ai-framework/cuda/README.md](ai-framework/cuda/README.md)
- [ai-framework/huggingface-transformers/FSDP.md](ai-framework/huggingface-transformers/FSDP.md)
- [ai-framework/openai-triton/README.md](ai-framework/openai-triton/README.md)
- [ai-infra/ai-hardware/GPU-network.md](ai-infra/ai-hardware/GPU-network.md)
- [ai-infra/ai-hardware/NIXL.md](ai-infra/ai-hardware/NIXL.md)
- [docs/llm-inference/DeepSpeed-Inference.md](docs/llm-inference/DeepSpeed-Inference.md)
- [docs/llm-inference/blog.md](docs/llm-inference/blog.md)
- [docs/llm-inference/flexflow/spec_infer_demo.gif](docs/llm-inference/flexflow/spec_infer_demo.gif)
- [docs/llm-inference/vllm.md](docs/llm-inference/vllm.md)
- [llm-algo/deepseek/DeepSeek-V3.md](llm-algo/deepseek/DeepSeek-V3.md)
- [llm-application/rag/embedding.md](llm-application/rag/embedding.md)
- [llm-compression/README.md](llm-compression/README.md)
- [llm-compression/quantization/kv-cache-quant.md](llm-compression/quantization/kv-cache-quant.md)
- [llm-eval/llm-precision/C-Eval.md](llm-eval/llm-precision/C-Eval.md)
- [llm-inference/DeepSpeed-Inference.md](llm-inference/DeepSpeed-Inference.md)
- [llm-inference/README.md](llm-inference/README.md)
- [llm-inference/RTP-LLM.md](llm-inference/RTP-LLM.md)
- [llm-inference/lightllm/README.md](llm-inference/lightllm/README.md)
- [llm-inference/lmdeploy/README.md](llm-inference/lmdeploy/README.md)
- [llm-inference/sglang/README.md](llm-inference/sglang/README.md)
- [llm-inference/tensorrt-llm/Memory Usage of TensorRT-LLM.md](llm-inference/tensorrt-llm/Memory Usage of TensorRT-LLM.md)
- [llm-inference/tensorrt-llm/README.md](llm-inference/tensorrt-llm/README.md)
- [llm-inference/triton/REAEME.md](llm-inference/triton/REAEME.md)
- [llm-inference/vllm/README.md](llm-inference/vllm/README.md)
- [llm-inference/vllm/REF.md](llm-inference/vllm/REF.md)
- [llm-inference/vllm/cmd.md](llm-inference/vllm/cmd.md)
- [llm-inference/xinference/README.md](llm-inference/xinference/README.md)
- [llm-localization/ascend/mindie/mindie-1.0.RC2.md](llm-localization/ascend/mindie/mindie-1.0.RC2.md)
- [llm-localization/ascend/openmind/README.md](llm-localization/ascend/openmind/README.md)
- [llm-localization/tianshuzhixin/README.md](llm-localization/tianshuzhixin/README.md)
- [llm-localization/tianshuzhixin/ixsmi.md](llm-localization/tianshuzhixin/ixsmi.md)
- [llm-maas/OpenAI-ChatGPT.md](llm-maas/OpenAI-ChatGPT.md)
- [llm-optimizer/README.md](llm-optimizer/README.md)
- [llm-optimizer/SplitFuse.md](llm-optimizer/SplitFuse.md)
- [llm-optimizer/kv-cache.md](llm-optimizer/kv-cache.md)
- [llm-tools/README.md](llm-tools/README.md)
- [llm-tools/nsight.md](llm-tools/nsight.md)
- [llm-tools/nvtx.md](llm-tools/nvtx.md)
- [paper/PagedAttention.md](paper/PagedAttention.md)

</details>



This document provides a comprehensive overview of the inference frameworks used for deploying and serving Large Language Models (LLMs) in the repository. We focus on the architecture, capabilities, and optimization techniques of various inference engines that enable efficient model deployment.

## Introduction to Inference Frameworks

Inference frameworks are specialized software systems designed to efficiently execute trained LLMs with optimized performance, reduced memory footprint, and high throughput. These frameworks are critical for serving LLMs in production environments where computational resources are constrained and low latency is required.

```mermaid
flowchart TB
    subgraph "LLM Inference Pipeline"
        Model[["Trained LLM Model"]] --> Optimization["Model Optimization"]
        Optimization --> Framework["Inference Framework"]
        Framework --> Serving["Serving System"]
        
        subgraph "Optimization Techniques"
            Quant["Quantization"]
            KVCache["KV Cache Optimization"]
            Batch["Continuous Batching"]
            Spec["Speculative Decoding"]
        end
        
        Optimization --> Quant & KVCache & Batch & Spec
    end
```

Sources: [llm-inference/README.md](), [llm-compression/README.md]()

## Framework Comparison

The repository includes support for multiple inference frameworks, each with different characteristics, optimization capabilities, and hardware targets.

| Framework | Language/Base | Key Features | Quantization Support | Hardware Support |
|-----------|---------------|--------------|---------------------|------------------|
| **TensorRT-LLM** | C++/Python | High performance, Tensor/Pipeline parallelism | FP8, INT8, INT4, AWQ, GPTQ, SmoothQuant | NVIDIA GPUs |
| **vLLM** | Python | PagedAttention, Continuous batching | AWQ, GPTQ, FP8 | NVIDIA GPUs |
| **SGLang** | Python/C++ | RadixAttention, Zero-Overhead Batch Scheduler | Various via backend | NVIDIA GPUs |
| **LMDeploy** | C++/Python | TurboMind engine, persistent threads | AWQ, W4A16 | NVIDIA, Ascend |
| **LightLLM** | Python | Pure Python, Token-based memory management | Various | NVIDIA GPUs |
| **MindIE** | C++/Python | Ascend-native stack, PageAttention | W8A8 (MsModelSlim) | Huawei Ascend |
| **TGI** | Rust/Python | HuggingFace ecosystem, gRPC | GPTQ, AWQ, bitsandbytes | NVIDIA GPUs |
| **Xinference** | Python | Model management, distributed deployment | GGUF, AWQ, GPTQ | CPU, NVIDIA, NPU |

Sources: [llm-inference/tensorrt-llm/README.md:20-62](), [llm-inference/sglang/README.md:42-46](), [llm-inference/lmdeploy/README.md:8-21](), [llm-inference/lightllm/README.md:3-9](), [llm-localization/ascend/mindie/mindie-1.0.RC2.md:5-58](), [llm-inference/README.md:4-38]()

## TensorRT-LLM

TensorRT-LLM is NVIDIA's inference optimization toolkit designed for high-performance execution of LLMs on NVIDIA GPUs. It provides Python and C++ APIs for building and optimizing models.

### Architecture and Components

The architecture maps high-level model definitions to optimized CUDA kernels through a build-time engine generation process.

```mermaid
graph TD
    subgraph "Code Entity Mapping"
        API["Python API (tensorrt_llm.models)"] --> Builder["Builder (tensorrt_llm.builder)"]
        Builder --> Engine["TensorRT Engine (.engine)"]
        Engine --> Runtime["C++ Runtime (GptSession)"]
        Runtime --> BatchMgr["Batch Manager (BatchManager)"]
        BatchMgr --> Triton["Triton Backend (tensorrtllm_backend)"]
    end

    subgraph "Functional Modules"
        Models["Models: LLaMA, Bloom, ChatGLM"]
        Layers["Layers: Attention, MLP, Transformer"]
        Ops["Ops: einsum, softmax, matmul"]
    end

    API --- Models
    Models --- Layers
    Layers --- Ops
```

TensorRT-LLM's architecture provides functional modules (einsum, softmax, matmul, view), layer modules (Attention, MLP, Transformer), and predefined model implementations [llm-inference/tensorrt-llm/README.md:24-26]().

### Precision and Model Support

TensorRT-LLM supports multiple precision formats depending on the GPU architecture [llm-inference/tensorrt-llm/README.md:36-42]():

- **FP32/FP16**: Supported across Volta (SM70), Turing (SM75), Ampere (SM80), Ada (SM89), and Hopper (SM90).
- **BF16**: Supported on Ampere, Ada, and Hopper.
- **FP8**: Supported on Ada and Hopper.
- **Quantization**: Supports INT4/INT8 weight-only and SmoothQuant (SQ) [llm-inference/tensorrt-llm/README.md:28-29]().

Sources: [llm-inference/tensorrt-llm/README.md:20-64]()

## SGLang

SGLang is a fast serving framework featuring `RadixAttention` and a specialized runtime for structured outputs.

### Key Innovations
- **RadixAttention**: Automatic KV cache reuse across multiple requests [llm-inference/sglang/README.md:43]().
- **Zero-Overhead Batch Scheduler**: Optimized in v0.4 to reduce scheduling latency [llm-inference/sglang/README.md:46]().
- **Multi-Image/Video Support**: Enhanced support for LLaVA-OneVision in v0.3 [llm-inference/sglang/README.md:45]().

### Profiling and Benchmarking
SGLang provides a dedicated benchmarking utility `sglang.bench_serving` [llm-tools/README.md:64]().
```bash
python -m sglang.bench_serving --backend sglang --model meta-llama/Llama-3.1-8B-Instruct --num-prompts 2 --profile
```
Sources: [llm-inference/sglang/README.md:42-46](), [llm-tools/README.md:64]()

## LMDeploy and TurboMind

LMDeploy is an end-to-end toolkit for compressing, deploying, and serving LLMs.

### Request Flow
The internal execution flow involves a request queue and persistent threads to maximize GPU utilization.

```mermaid
sequenceDiagram
    participant Q as Request Queue
    participant PT as Persistent Thread
    participant GPU as Forward Engine (TurboMind)
    
    Note over Q, PT: [lmdeploy/cli/utils.py]
    Q->>PT: Fetch Request (if slots free)
    loop Every Forward Pass
        PT->>GPU: Execute Forward
        GPU-->>PT: Output Tokens
        PT->>PT: Check for EOS
        alt Request Finished
            PT->>Q: Release Slot
            PT->>Q: Send Results
        end
    end
```

The request processing logic follows these steps:
1. Requests are added to a queue [llm-inference/lmdeploy/README.md:16]().
2. The `Persistent` thread pulls requests to fill empty slots in the batch [llm-inference/lmdeploy/README.md:18]().
3. After each `Forward` pass, the system checks for finished requests to release slots [llm-inference/lmdeploy/README.md:20]().

Sources: [llm-inference/lmdeploy/README.md:8-21]()

## MindIE (Huawei Ascend)

MindIE is the native inference acceleration service for Huawei Ascend hardware.

### Configuration and Deployment
Deployment involves configuring the `mindieservice_daemon` and mapping NPU devices in Docker.

- **Configuration**: Managed via `config.json` [llm-localization/ascend/mindie/mindie-1.0.RC2.md:49]().
- **Environment**: Requires sourcing CANN, ATB, and MindIE environment variables [llm-localization/ascend/mindie/mindie-1.0.RC2.md:42-45]().
- **Execution**: Run via `./mindieservice_daemon` [llm-localization/ascend/mindie/mindie-1.0.RC2.md:58]().

### Deployment Example
```bash
# Running Qwen2-72B on 8 NPUs
docker run -it --rm \
-e ASCEND_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 \
--env AIE_LLM_CONTINUOUS_BATCHING=1 \
-v /data/model_from_hf/Qwen2-72B-Instruct:/workspace/model \
harbor/ascend/mindie-base:1.0.RC2 \
/workspace/llm-server.sh --model_name=qwen-chat --world_size=8 --npu_mem_size=8
```
Sources: [llm-localization/ascend/mindie/mindie-1.0.RC2.md:133-150]()

## Performance Profiling Tools

Optimizing inference requires deep visibility into kernel execution and system resource usage.

| Tool | Scope | Key Functionality |
|------|-------|-------------------|
| **PyTorch Profiler** | Framework | Operator-level timing and memory [llm-tools/README.md:29-33]() |
| **NVIDIA Nsight Systems** | System | CPU/GPU/IO interaction, system-wide trace [llm-tools/README.md:54-57]() |
| **NVIDIA Nsight Compute** | Kernel | Detailed CUDA kernel analysis (registers, occupancy) [llm-tools/README.md:68-70]() |
| **NVTX** | Annotation | Custom code instrumentation with labels/colors [llm-tools/nvtx.md:8-40]() |
| **LLM-Viewer** | Visualization | Hardware-specific performance analysis [llm-tools/README.md:5]() |

### NVTX Instrumentation
Developers can use `nvtx.annotate` to mark specific regions in the inference pipeline for analysis in Nsight Systems [llm-tools/nvtx.md:8-22]().

```python
import nvtx

@nvtx.annotate(message="attention_layer", color="blue")
def forward_attention():
    # ... logic ...
    pass

with nvtx.annotate("batch_processing", color="green"):
    # ... processing ...
    pass
```

Sources: [llm-tools/README.md:5-78](), [llm-tools/nvtx.md:2-40]()

---

# Page: Decoding Methods

# Decoding Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/llm-base/README.md](docs/llm-base/README.md)
- [docs/llm-base/autoregressive-lm-decoding-methods.md](docs/llm-base/autoregressive-lm-decoding-methods.md)
- [llm-alignment/DPO.md](llm-alignment/DPO.md)
- [llm-alignment/README.md](llm-alignment/README.md)
- [llm-alignment/RLHF.md](llm-alignment/RLHF.md)
- [llm-inference/GuidedGeneration.md](llm-inference/GuidedGeneration.md)
- [paper/inference/orca.md](paper/inference/orca.md)

</details>



This page explains the different decoding methods used to generate text from autoregressive language models (LLMs). Decoding methods are algorithms that determine how to select the next token during text generation based on the probability distribution output by the model. These methods directly impact the quality, diversity, and coherence of generated text.

## Overview of Decoding Methods

Decoding methods can be broadly categorized into two main types:

1.  **Deterministic methods**: These follow fixed rules to select tokens, producing the same output given the same input and parameters.
    *   Greedy search
    *   Beam search
2.  **Stochastic (sampling-based) methods**: These introduce randomness into the token selection process to generate more diverse outputs.
    *   Pure sampling
    *   Top-K sampling
    *   Top-p (nucleus) sampling

### Architecture Context
Autoregressive models are typically **Decoder-only** architectures (e.g., GPT series, LLaMA, Bloom). They function by adding the output of the current step back into the input for the next step, allowing the model to consider all previously generated vectors when predicting the next one [docs/llm-base/autoregressive-lm-decoding-methods.md:6-7]().

```mermaid
flowchart TB
    subgraph "Text Generation Pipeline"
        Input["Input Context"] --> Model["Language Model (Decoder-only)"]
        Model --> ProbDist["Token Probability Distribution"]
        ProbDist --> DecodingMethod["Decoding Method"]
        DecodingMethod --> OutputText["Generated Text"]
    end

    subgraph "Decoding Methods"
        DecodingMethod --- Deterministic["Deterministic Methods"]
        DecodingMethod --- Stochastic["Stochastic Methods"]
        
        Deterministic --- Greedy["Greedy Search"]
        Deterministic --- Beam["Beam Search"]
        
        Stochastic --- PureSampling["Pure Sampling"]
        Stochastic --- TopK["Top-K Sampling"]
        Stochastic --- TopP["Top-p Sampling"]
        Stochastic --- Temperature["Temperature Scaling"]
    end
```
Sources: [docs/llm-base/autoregressive-lm-decoding-methods.md:1-14]()

## Deterministic Methods

### Greedy Search
Greedy search selects the token with the highest conditional probability at each time step $t$: $w_t = \text{argmax}_w P(w | w_{1:t-1})$ [docs/llm-base/autoregressive-lm-decoding-methods.md:68]().

**Limitations**: It misses high-probability sequences that might be hidden behind a low-probability initial token. For example, a sequence with probabilities (0.4, 0.9) might be better than (0.5, 0.4), but greedy search will choose the latter because 0.5 > 0.4 at the first step [docs/llm-base/autoregressive-lm-decoding-methods.md:82-84]().

### Beam Search
Beam search reduces the risk of missing high-probability sequences by keeping the `num_beams` most likely hypotheses at each step [docs/llm-base/autoregressive-lm-decoding-methods.md:89]().

```mermaid
graph TD
    subgraph "Beam Search Logic"
        Step1["Step 1: Keep num_beams top tokens"]
        Step2["Step 2: Expand all beams"]
        Step3["Step 3: Select top num_beams total sequences"]
        Step1 --> Step2 --> Step3 --> Step2
    end
    
    subgraph "Code Entity Mapping"
        GenerationUtils["generation_utils.py"]
        BeamSearchFunc["beam_search()"]
        Params["num_beams, early_stopping"]
        
        GenerationUtils --- BeamSearchFunc
        BeamSearchFunc --- Params
    end
```

**Optimization Techniques**:
*   **n-gram Penalty**: Setting `no_repeat_ngram_size` (e.g., 2) ensures that no sequence of $n$ tokens appears twice, helping to mitigate the repetition problem common in beam search [docs/llm-base/autoregressive-lm-decoding-methods.md:107-110]().
*   **Early Stopping**: Setting `early_stopping=True` stops generation when all beams reach the EOS (End of Sentence) token [docs/llm-base/autoregressive-lm-decoding-methods.md:100]().

Sources: [docs/llm-base/autoregressive-lm-decoding-methods.md:88-128]()

## Stochastic Methods

### Sampling and Temperature
Sampling involves randomly picking the next token $w_t$ based on the distribution $P(w|w_{1:t-1})$ [docs/llm-base/autoregressive-lm-decoding-methods.md:149]().

**Temperature Scaling**: Modifies the distribution to be "sharper" or "flatter."
*   **Low Temperature**: Increases the likelihood of high-probability words, making the model more confident and less "random" [docs/llm-base/autoregressive-lm-decoding-methods.md:182]().
*   **Implementation**: In `transformers`, this is controlled via the `temperature` parameter [docs/llm-base/autoregressive-lm-decoding-methods.md:24]().

### Top-K and Top-P (Nucleus) Sampling
*   **Top-K**: Filters the distribution to the top $K$ most likely tokens before redistributing probability mass [docs/llm-base/autoregressive-lm-decoding-methods.md:202]().
*   **Top-P**: Selects the smallest set of tokens whose cumulative probability exceeds $P$. This allows the "nucleus" of tokens to expand or contract based on the model's certainty [docs/llm-base/autoregressive-lm-decoding-methods.md:228-230]().

## Advanced Decoding Techniques

### Speculative Decoding
While not detailed in the primary decoding methods document, speculative decoding is a performance optimization where a smaller "draft" model predicts multiple tokens that are then verified in parallel by the larger "target" model.

### Guided Generation
Guided generation (or structured generation) ensures the LLM output follows a specific format (e.g., JSON, Regex). Tools like `outlines` provide efficient implementation for vLLM and other frameworks [llm-inference/GuidedGeneration.md:11-15]().

## Implementation: HuggingFace generate() API

The `generate()` function in `generation_utils.py` is the primary interface for these methods [docs/llm-base/autoregressive-lm-decoding-methods.md:15-16]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `do_sample` | bool | Whether to use sampling; defaults to greedy if False [docs/llm-base/autoregressive-lm-decoding-methods.md:21]() |
| `num_beams` | int | Number of beams for beam search [docs/llm-base/autoregressive-lm-decoding-methods.md:23]() |
| `temperature` | float | Value used to module next token probabilities [docs/llm-base/autoregressive-lm-decoding-methods.md:24]() |
| `top_k` | int | Number of highest probability vocabulary tokens to keep [docs/llm-base/autoregressive-lm-decoding-methods.md:25]() |
| `top_p` | float | Cumulative probability threshold for nucleus sampling [docs/llm-base/autoregressive-lm-decoding-methods.md:26]() |
| `repetition_penalty` | float | Penalty for repeated tokens [docs/llm-base/autoregressive-lm-decoding-methods.md:28]() |
| `use_cache` | bool | Whether to use KV cache to speed up generation [docs/llm-base/autoregressive-lm-decoding-methods.md:41]() |

### Data Flow in generate()
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["User Prompt"]
    end

    subgraph "Code Entity Space (transformers)"
        InputIds["input_ids (Tensor)"]
        ModelCall["PreTrainedModel.generate()"]
        LogitsProc["LogitsProcessorList"]
        StopCrit["StoppingCriteriaList"]
        Output["GenerateOutput"]
    end

    UserPrompt --> InputIds
    InputIds --> ModelCall
    ModelCall --> LogitsProc
    LogitsProc --> StopCrit
    StopCrit --> Output
```

Sources: [docs/llm-base/autoregressive-lm-decoding-methods.md:15-60](), [llm-inference/GuidedGeneration.md:21-27]()

---

# Page: Inference Optimization

# Inference Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm-algo/deepseek/DeepSeek-V3.md](llm-algo/deepseek/DeepSeek-V3.md)
- [llm-compression/README.md](llm-compression/README.md)
- [llm-compression/quantization/QQQ-W4A8.md](llm-compression/quantization/QQQ-W4A8.md)
- [llm-compression/quantization/SpinQuant.md](llm-compression/quantization/SpinQuant.md)
- [llm-inference/Flash-Decoding.md](llm-inference/Flash-Decoding.md)
- [llm-inference/FlashInfer.md](llm-inference/FlashInfer.md)
- [llm-inference/NanoFlow.md](llm-inference/NanoFlow.md)
- [llm-optimizer/README.md](llm-optimizer/README.md)
- [llm-optimizer/SplitFuse.md](llm-optimizer/SplitFuse.md)
- [llm-tools/Pytorch-Profiler.md](llm-tools/Pytorch-Profiler.md)
- [llm-tools/README.md](llm-tools/README.md)
- [llm-tools/nsight.md](llm-tools/nsight.md)
- [llm-tools/nvtx.md](llm-tools/nvtx.md)

</details>



This document details techniques and strategies for optimizing the inference speed and efficiency of Large Language Models (LLMs). It covers memory management, computational kernels, scheduling strategies, and specialized inference engines designed to maximize throughput and minimize latency.

## Memory Management Optimizations

Memory bandwidth and capacity are the primary bottlenecks in LLM inference. Efficient management of the KV (Key-Value) cache is critical for handling long sequences and large batch sizes.

### PagedAttention
PagedAttention, pioneered by vLLM, manages the KV cache by partitioning it into fixed-size blocks, similar to virtual memory in operating systems. This prevents memory fragmentation and allows for non-contiguous storage.

*   **Implementation**: KV cache is stored in a pool of blocks. A block table maps logical token positions to physical block addresses.
*   **Benefits**: Reduces memory waste from near 60-80% to under 4%, enabling significantly higher batch sizes.
*   **FlashInfer Integration**: FlashInfer implements a version of PagedAttention that prefetches page table indices to minimize the performance impact of small page sizes [llm-inference/FlashInfer.md:22-22]().

### KV Cache Optimization
Beyond paging, reducing the footprint of the KV cache is achieved through quantization and architectural improvements.

| Technique | Description | Source |
| :--- | :--- | :--- |
| **KV Cache Quantization** | Reducing KV cache to 4-bit or 8-bit. FlashInfer supports 4-bit quantized KV-Cache. | [llm-inference/FlashInfer.md:21-21]() |
| **Multi-Head Latent Attention (MLA)** | Used in DeepSeek models to compress KV cache. FlashInfer provides optimized MLA kernels. | [llm-inference/FlashInfer.md:32-32]() |
| **RoPE Fusion** | Fusing Rotary Positional Embeddings (RoPE) into the attention kernel to avoid separate sin/cos computation overhead. | [llm-inference/FlashInfer.md:20-20]() |

## Computational Optimizations

### Flash Attention & Flash Decoding
Flash Attention optimizes the attention mechanism by reducing memory I/O through tiling and recomputation. Flash Decoding extends this for the inference phase (decoding), where the query length is 1 but the KV cache is long.

*   **Flash Decoding**: Parallelizes the loading of K-V blocks across multiple thread blocks and uses a final reduction step to combine results.
*   **FlashInfer GQA**: Traditional Grouped Query Attention (GQA) implementations are often compute-bound on CUDA cores. FlashInfer utilizes Tensor Cores (normally used in the prefill stage) to accelerate GQA during the decoding phase [llm-inference/FlashInfer.md:19-19]().

### Multi-Token Prediction (MTP)
Introduced in models like DeepSeek-V3, MTP predicts multiple subsequent tokens in a single forward pass.
*   **Inference Impact**: By generating multiple tokens at once, it achieves multiplicative speedups in inference performance [llm-algo/deepseek/DeepSeek-V3.md:13-13]().

## Scheduling and Batching

### Continuous Batching and SplitFuse
Standard batching waits for all requests in a batch to finish. Continuous batching allows new requests to join the batch as soon as others finish. **SplitFuse** is an advanced scheduling strategy that decomposes long prompts into smaller chunks to better fit into the generation batch.

**SplitFuse Scheduling Policies:**
The following policies are often implemented in inference services (e.g., MindIE) to balance throughput and latency [llm-optimizer/SplitFuse.md:10-17]():

| Policy ID | Strategy | Recommended Use Case |
| :--- | :--- | :--- |
| `0` | **FCFS** (First-Come, First-Served) | General purpose default. |
| `4` | **SJF** (Shortest Job First) | Extreme throughput scenarios; may starve long tasks. |
| `6` | **Skip-Join MLFQ** | Balance between throughput and long-input wait times. |

### NanoFlow
NanoFlow is an optimization framework designed to exploit intra-node parallelism and overlapping. It focuses on pipelining and overlapping compute with communication to saturate hardware utilization [llm-inference/NanoFlow.md:4-4]().

## Performance Profiling and Analysis

Optimizing inference requires identifying whether the bottleneck is compute-bound (GEMM) or memory-bound (KV cache loading).

### Profiling Tools
The repository utilizes several tools to analyze Transformer performance:
*   **llm-analysis**: Analyzes latency and memory for Transformer training and inference [llm-tools/README.md:6-6]().
*   **LLM-Viewer**: Visualizes LLMs and analyzes performance across different hardware platforms [llm-tools/README.md:5-5]().
*   **PyTorch Profiler**: Integrated into frameworks like vLLM and SGLang to capture execution traces [llm-tools/README.md:10-16]().

### System-Level vs. Kernel-Level Profiling
```mermaid
graph TD
    subgraph "Profiling Tools Space"
        Nsys["NVIDIA Nsight Systems (nsys)"]
        Ncu["NVIDIA Nsight Compute (ncu)"]
        NVTX["NVTX Library"]
        PTP["PyTorch Profiler"]
    end

    subgraph "Code Entities"
        SGL["sglang.bench_serving"]
        Annotate["@nvtx.annotate()"]
        ProfStep["prof.step()"]
        TorchProf["torch.profiler.profile"]
    end

    Nsys -- "System-wide view (CPU/GPU/IO)" --> SGL
    NVTX -- "Custom code markers" --> Annotate
    PTP -- "Operator & Kernel tracking" --> TorchProf
    TorchProf -- "Iteration boundaries" --> ProfStep
```
Sources: [llm-tools/README.md:45-78](), [llm-tools/Pytorch-Profiler.md:14-48](), [llm-tools/nvtx.md:8-14]()

### Profiling Workflow with NVTX
Developers can instrument code using `nvtx` to see custom labels in Nsight Systems timelines:
1.  **Decorators**: Use `@nvtx.annotate(message="name", color="blue")` on functions [llm-tools/nvtx.md:11-12]().
2.  **Context Managers**: Use `with nvtx.annotate("label"):` for specific blocks [llm-tools/nvtx.md:20-21]().
3.  **Range Control**: Use `nvtx.push_range()` and `nvtx.pop_range()` for nested manual tracking [llm-tools/nvtx.md:37-39]().

## Hardware Adaptation: Compute-Communication Overlap

In distributed inference (Tensor Parallelism), the communication of partial results (All-Reduce) can be a major bottleneck.

*   **FLUX**: A fast software-based communication overlap technique that uses kernel fusion to hide communication latency behind computation [llm-optimizer/README.md:19-19]().
*   **FlashInfer Tensor Cores**: By moving decoding attention to Tensor Cores, it frees up CUDA cores and improves the overall compute-to-communication ratio [llm-inference/FlashInfer.md:19-19]().

### Summary of Optimization Techniques

| Category | Technique | Primary Benefit |
| :--- | :--- | :--- |
| **Memory** | PagedAttention | Eliminates fragmentation, increases batch size. |
| **Memory** | KV Cache Quantization | Reduces memory footprint of long contexts. |
| **Compute** | Flash Decoding | Accelerates attention during generation. |
| **Compute** | Multi-Token Prediction | Generates >1 token per forward pass. |
| **Scheduling** | SplitFuse | Improves GPU utilization by chunking prompts. |
| **Architecture** | MLA (DeepSeek) | Significantly reduces KV cache size. |

Sources:
- [llm-optimizer/README.md]()
- [llm-inference/FlashInfer.md]()
- [llm-optimizer/SplitFuse.md]()
- [llm-tools/README.md]()
- [llm-algo/deepseek/DeepSeek-V3.md]()

---

# Page: Model Compression

# Model Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [README.md](README.md)
- [llm-localization/ascend/firefly-ascend.md](llm-localization/ascend/firefly-ascend.md)
- [llmops/FAQ.md](llmops/FAQ.md)
- [pic/damodel.jpeg](pic/damodel.jpeg)
- [pic/llm-action-v4.jpg](pic/llm-action-v4.jpg)

</details>



## Purpose and Scope

Model compression is a critical component in the LLM deployment lifecycle, focused on reducing model size and improving inference efficiency without significant degradation in model quality. This page provides an overview of model compression techniques applicable to large language models (LLMs), their implementations, and integration with inference systems.

For specific quantization implementation details, see [Quantization Techniques](#4.1).
For details on sparsity and teacher-student frameworks, see [Pruning and Distillation](#4.2).

Sources: [README.md:31-35]()

## Overview of Model Compression Techniques

Model compression primarily aims to make large language models more deployable in resource-constrained environments by reducing their memory footprint and computational requirements. The repository categorizes these into several core methodologies:

1.  **Quantization**: Reducing the precision of model weights and/or activations (e.g., to INT8, INT4, or FP8).
2.  **Pruning**: Removing unnecessary connections or neurons from the model to create sparsity.
3.  **Knowledge Distillation**: Training a smaller "student" model to mimic the behavior of a larger "teacher" model.
4.  **Low-Rank Decomposition**: Approximating weight matrices with lower-rank representations to save space.

### Compression Landscape

```mermaid
graph TB
    subgraph "Model Compression Techniques"
        Compression["Model Compression"]
        Quantization["LLM Quantization"]
        Pruning["LLM Pruning"]
        KD["Knowledge Distillation"]
        LRD["Low-Rank Decomposition"]
        
        Compression --> Quantization
        Compression --> Pruning
        Compression --> KD
        Compression --> LRD
    end
    
    subgraph "Quantization Categories"
        Quantization --> PTQ["Post-Training Quantization (PTQ)"]
        Quantization --> QAT["Quantization-Aware Training (QAT)"]
        PTQ --> GPTQ["GPTQ"]
        PTQ --> AWQ["AWQ"]
    end
    
    subgraph "Pruning & Sparsity"
        Pruning --> Structured["Structured Pruning"]
        Pruning --> Unstructured["Unstructured Pruning"]
        Structured --> LLMPruner["LLM-Pruner"]
        Unstructured --> SparseGPT["SparseGPT"]
    end
    
    subgraph "Knowledge Distillation"
        KD --> GKD["GKD"]
        KD --> MINILLM["MINILLM"]
        KD --> SCOTT["SCOTT"]
    end
```

Sources: [README.md:31-35](), [README.md:273-326]()

## Compression in the LLM Lifecycle

Model compression bridges the gap between training and production inference. It is often performed after a model has been fine-tuned but before it is loaded into an inference engine like `vLLM` or `MindIE`.

```mermaid
flowchart LR
    subgraph "Training Space"
        SFT["Supervised Fine-Tuning"]
        PEFT["PEFT (LoRA/QLoRA)"]
    end

    subgraph "Compression Space"
        direction TB
        Quant["MsModelSlim / bitsandbytes"]
        Prune["Wanda / SparseGPT"]
        Distill["MINILLM"]
    end

    subgraph "Inference Space"
        vLLM["vLLM Engine"]
        MindIE["MindIE-LLM"]
        TRT["TensorRT-LLM"]
    end

    SFT --> Quant
    PEFT --> Quant
    Quant --> vLLM
    Quant --> MindIE
    Prune --> TRT
    Distill --> vLLM
```

Sources: [README.md:19-35](), [llm-localization/ascend/firefly-ascend.md:21-28]()

## Quantization

Quantization reduces the bit-width of model parameters. The repository provides extensive support for both NVIDIA and Huawei Ascend platforms.

### Quantization Formats and Tools
- **PTQ (Post-Training Quantization)**: Methods like GPTQ and AWQ are used to quantize weights after training.
- **QAT (Quantization-Aware Training)**: Techniques like QLoRA integrate quantization into the fine-tuning process.
- **Tools**: Includes `bitsandbytes` for 4-bit/8-bit loading and `MsModelSlim` for Ascend-based quantization.

### Ascend Implementation Examples
On Huawei Ascend hardware, quantization is often handled via `MsModelSlim`. For example, the repository includes configurations for different bit-widths:

**Qwen1.5-72B W8A16 Configuration:**
```python
quant_config = QuantConfig(
    w_bit=8,                        # Weight bits
    a_bit=16,                       # Activation bits
    disable_names=disable_names,    
    dev_type='cpu',
    pr=1.0,                         
    w_sym=True,                     # Symmetric weight quantization
    mm_tensor=False                 
)
```
[llm-localization/ascend/msmodelslim/llm_quant/qwen1.5-72b-w8a16.py:29-37]()

**Baichuan2 W8A8 (Weight and Activation) Configuration:**
```python
anti_config = AntiOutlierConfig(
    w_bit=8, 
    a_bit=8, 
    anti_method="m2",
    dev_type="npu", 
    dev_id=0
)
```
[llm-localization/ascend/msmodelslim/llm_quant/baichuan2-w8a8.py:84-91]()

Sources: [README.md:221-235](), [llm-localization/ascend/msmodelslim/llm_quant/baichuan2-w8a8.py:84-115]()

## Pruning and Sparsity

Pruning identifies and removes redundant parameters. This is categorized into:
- **Structured Pruning**: Removes entire components like attention heads or layers (e.g., `LLM-Pruner`, `LLM-Shearing`).
- **Unstructured Pruning**: Removes individual weights based on magnitude or importance (e.g., `SparseGPT`, `Wanda`).

For details, see [Pruning and Distillation](#4.2).

Sources: [README.md:273-288]()

## Knowledge Distillation

Knowledge distillation transfers the "dark knowledge" of a large teacher model to a student model. This repository covers:
- **Standard KD**: General knowledge transfer (e.g., `MINILLM`, `GKD`).
- **Reasoning Distillation**: Transferring Chain-of-Thought (CoT) abilities (e.g., `SCOTT`, `Fine-tune-CoT`).

For details, see [Pruning and Distillation](#4.2).

Sources: [README.md:292-318]()

## Hardware-Specific Adaptation

Compression strategies vary significantly by hardware target:

| Platform | Key Tools | Preferred Techniques |
| :--- | :--- | :--- |
| **NVIDIA GPU** | `bitsandbytes`, `AutoFP8` | FP8, INT4 (GPTQ/AWQ) |
| **Huawei Ascend** | `MsModelSlim`, `MindIE` | W8A8, W8A16 |

Sources: [README.md:44-47](), [llm-localization/ascend/firefly-ascend.md:7-18]()

---

# Page: Quantization Techniques

# Quantization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm-algo/deepseek/DeepSeek-R1.md](llm-algo/deepseek/DeepSeek-R1.md)
- [llm-algo/deepseek/README.md](llm-algo/deepseek/README.md)
- [llm-compression/.DS_Store](llm-compression/.DS_Store)
- [llm-compression/llm-compressor/README.md](llm-compression/llm-compressor/README.md)
- [llm-compression/quantization/.DS_Store](llm-compression/quantization/.DS_Store)
- [llm-compression/quantization/GPTQ.md](llm-compression/quantization/GPTQ.md)
- [llm-compression/quantization/QQQ-W4A8.md](llm-compression/quantization/QQQ-W4A8.md)
- [llm-compression/quantization/README.md](llm-compression/quantization/README.md)
- [llm-compression/quantization/SmoothQuant.md](llm-compression/quantization/SmoothQuant.md)
- [llm-compression/quantization/SpinQuant.md](llm-compression/quantization/SpinQuant.md)
- [llm-compression/quantization/fp4.md](llm-compression/quantization/fp4.md)
- [llm-compression/sparsity/README.md](llm-compression/sparsity/README.md)
- [llm-inference/Flash-Decoding.md](llm-inference/Flash-Decoding.md)
- [llm-inference/FlashInfer.md](llm-inference/FlashInfer.md)
- [llm-inference/NanoFlow.md](llm-inference/NanoFlow.md)
- [llm-inference/sglang/source-code.md](llm-inference/sglang/source-code.md)
- [llm-inference/vllm/FP8.md](llm-inference/vllm/FP8.md)
- [llm-interview/README.md](llm-interview/README.md)
- [llm-interview/base.md](llm-interview/base.md)
- [llm-interview/comprehensive.md](llm-interview/comprehensive.md)
- [llm-interview/llm-app.md](llm-interview/llm-app.md)
- [llm-interview/llm-compress.md](llm-interview/llm-compress.md)
- [llm-tools/Pytorch-Profiler.md](llm-tools/Pytorch-Profiler.md)
- [llm-tools/profiler-recipe.py](llm-tools/profiler-recipe.py)
- [llm-tools/tensorboard-profiler.py](llm-tools/tensorboard-profiler.py)

</details>



## Purpose and Scope

This document details the quantization techniques used for large language model (LLM) compression within the `llm-action` repository. Quantization is a key strategy for reducing model size and accelerating inference while maintaining acceptable performance levels. It forms a critical component of the model compression pipeline, enabling LLMs to run efficiently on resource-constrained environments.

This page covers Post-Training Quantization (PTQ) methods such as GPTQ, AWQ, and SmoothQuant, as well as Quantization-Aware Training (QAT). It also discusses modern floating-point formats (FP8/FP4) and tools like `llm-compressor` and `AutoFP8`.

Sources: [llm-compression/quantization/README.md:2-17](), [llm-interview/llm-compress.md:13-13]()

## Quantization Fundamentals

Quantization reduces the numerical precision of model weights and/or activations. This process converts high-precision floating-point values (typically FP32 or FP16) to lower-precision representations (such as INT8, INT4, or specialized formats like FP8, FP4), resulting in smaller model footprints and faster computation.

```mermaid
flowchart LR
    subgraph "Precision Formats"
        FP32["FP32 (32-bit)"]
        FP16["FP16 (16-bit)"]
        BF16["BF16 (16-bit)"]
        INT8["INT8 (8-bit)"]
        INT4["INT4 (4-bit)"]
        FP8["FP8 (8-bit float)"]
        FP4["FP4 (4-bit float)"]
    end

    OriginalModel["Original Model"] --> |"Quantization"| QuantizedModel["Quantized Model"]

    subgraph "Memory Reduction" 
        MemReduction["Memory Footprint Reduction"]
    end

    subgraph "Speed Improvement"
        InferSpeed["Inference Speed"]
    end

    subgraph "Accuracy Impact"
        PerfDrop["Performance Change"]
    end

    QuantizedModel --> MemReduction
    QuantizedModel --> InferSpeed
    QuantizedModel --> PerfDrop

    FP32 -.- OriginalModel
    FP16 & BF16 & INT8 & INT4 & FP8 & FP4 -.- QuantizedModel
```

Sources: [llm-compression/quantization/README.md:16-26](), [llm-compression/quantization/fp4.md:8-11]()

## Quantization Approaches

There are two main approaches to quantizing LLMs:

```mermaid
graph TD
    subgraph "Quantization Approaches"
        PTQ["Post-Training Quantization (PTQ)"]
        QAT["Quantization-Aware Training (QAT)"]
    end

    subgraph "PTQ Characteristics"
        PTQ --> PTQ1["Applied after training"]
        PTQ --> PTQ2["No additional training"]
        PTQ --> PTQ3["Calibration data required"]
        PTQ --> PTQ4["Lower computational cost"]
    end

    subgraph "QAT Characteristics"
        QAT --> QAT1["Applied during training/fine-tuning"]
        QAT --> QAT2["Simulates quantization effects"]
        QAT --> QAT3["Requires representative training data"]
        QAT --> QAT4["Better performance, higher cost"]
    end
```

### Post-Training Quantization (PTQ)

PTQ applies quantization after a model has been fully trained. This approach requires minimal computational resources and can be performed with a small calibration dataset [llm-compression/quantization/README.md:51-51]().

Key PTQ methods discussed in the codebase:

*   **GPTQ**: Treats quantization as an optimization problem, searching for optimal weights layer-by-layer using Hessian-based methods [llm-compression/quantization/GPTQ.md:4-9]().
*   **AWQ (Activation-aware Weight Quantization)**: Protects "salient" weights based on activation distributions to maintain accuracy [llm-compression/quantization/README.md:70-71](). Used for models like DeepSeek-R1 [llm-algo/deepseek/DeepSeek-R1.md:13-14]().
*   **SmoothQuant**: A training-free W8A8 solution that migrates quantization difficulty from activations to weights by smoothing outliers [llm-compression/quantization/SmoothQuant.md:37-40]().
*   **ZeroQuant**: Efficient PTQ integrated into the DeepSpeed framework [llm-compression/quantization/README.md:63-65]().
*   **SpinQuant**: Advanced rotation-based quantization technique.

Sources: [llm-compression/quantization/README.md:61-85](), [llm-compression/quantization/GPTQ.md:4-12](), [llm-compression/quantization/SmoothQuant.md:37-44]()

### Quantization-Aware Training (QAT)

QAT incorporates quantization effects during training or fine-tuning, allowing the model to adapt to precision loss [llm-compression/quantization/README.md:52-52]().

*   **LLM-QAT**: A data-free QAT method specifically for Large Language Models [llm-compression/quantization/README.md:92-93]().

Sources: [llm-compression/quantization/README.md:90-93]()

## Specific Quantization Schemes

### W8A8 (8-bit Weight, 8-bit Activation)

W8A8 aims for high hardware efficiency by using INT8 for both weights and activations.

*   **SmoothQuant**: Enables W8A8 by mathematically equivalent transformations to smooth activation outliers [llm-compression/quantization/SmoothQuant.md:37-40](). It supports OPT, BLOOM, and LLaMA families [llm-compression/quantization/SmoothQuant.md:42-43]().
*   **ZeroQuant-FP**: Explores W4A8 using floating-point formats [llm-compression/quantization/fp4.md:11-11]().

Sources: [llm-compression/quantization/SmoothQuant.md:34-44](), [llm-compression/quantization/fp4.md:11-11]()

### FP8 and FP4 Formats

Modern inference engines like `vLLM` support FP8 for dynamic and static quantization.

*   **Online Dynamic FP8**: Quantization occurs during inference [llm-inference/vllm/FP8.md:4-13]().
*   **Offline Static FP8**: Uses calibration datasets (e.g., `ultrachat_2k`) to calculate static scaling factors before deployment [llm-inference/vllm/FP8.md:44-69]().
*   **FP4**: 4-bit floating-point format explored for near-lossless compression [llm-compression/quantization/fp4.md:8-11]().

```mermaid
graph TD
    subgraph "AutoFP8 Workflow"
        direction TB
        Config["BaseQuantizeConfig(quant_method='fp8')"]
        Model["AutoFP8ForCausalLM.from_pretrained()"]
        Quant["model.quantize(examples)"]
        Save["model.save_quantized()"]
        
        Config --> Model
        Model --> Quant
        Quant --> Save
    end
```

Sources: [llm-inference/vllm/FP8.md:27-41](), [llm-compression/quantization/fp4.md:5-11]()

## Tools and Implementation

### llm-compressor

The `llm-compressor` tool (forked from `vllm-project`) supports various quantization schemes including:
*   **INT8 (W8A8)** [llm-compression/llm-compressor/README.md:33-34]().
*   **FP8 Dynamic** [llm-compression/llm-compressor/README.md:36-37]().

Sources: [llm-compression/llm-compressor/README.md:26-39]()

### AutoFP8

`AutoFP8` is used for offline quantization to produce FP8 checkpoints compatible with `vLLM`. It supports both `dynamic` and `static` activation schemes [llm-inference/vllm/FP8.md:20-69]().

### bitsandbytes

Integrates with Hugging Face `transformers` to provide 8-bit matrix multiplication and LLM.int8() support [llm-compression/quantization/README.md:20-21]().

### MoE Model Quantization

Special considerations for Mixture-of-Experts (MoE) models like DeepSeek-V3 and R1. These models often utilize:
*   **AWQ** for 4-bit weight compression [llm-algo/deepseek/DeepSeek-R1.md:13-14]().
*   **GPTQ-INT4** for deployment in engines like `vLLM` and `sglang` [llm-algo/deepseek/DeepSeek-R1.md:22-34]().

Sources: [llm-algo/deepseek/DeepSeek-R1.md:11-34]()

## Summary of Techniques

| Method | Type | Precision | Target | Key Tool/Framework |
| :--- | :--- | :--- | :--- | :--- |
| **GPTQ** | PTQ | INT4 | Weights | `transformers`, `vLLM` |
| **AWQ** | PTQ | INT4 | Weights | `llm-awq`, `AutoAWQ` |
| **SmoothQuant** | PTQ | INT8 | W & A | `FasterTransformer`, `torch-int` |
| **LLM.int8()** | PTQ | INT8 | W & A | `bitsandbytes` |
| **AutoFP8** | PTQ | FP8 | W & A | `llm-compressor`, `vLLM` |
| **ZeroQuant** | PTQ | INT8 | W & A | `DeepSpeed` |

Sources: [llm-compression/quantization/README.md:63-85](), [llm-compression/quantization/GPTQ.md:4-12](), [llm-inference/vllm/FP8.md:20-30]()

---

# Page: Pruning and Distillation

# Pruning and Distillation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm-compression/.DS_Store](llm-compression/.DS_Store)
- [llm-compression/quantization/.DS_Store](llm-compression/quantization/.DS_Store)
- [llm-compression/quantization/GPTQ.md](llm-compression/quantization/GPTQ.md)
- [llm-compression/quantization/SmoothQuant.md](llm-compression/quantization/SmoothQuant.md)
- [llm-compression/quantization/fp4.md](llm-compression/quantization/fp4.md)
- [llm-compression/sparsity/README.md](llm-compression/sparsity/README.md)
- [llm-inference/vllm/FP8.md](llm-inference/vllm/FP8.md)
- [llm-interview/README.md](llm-interview/README.md)
- [llm-interview/base.md](llm-interview/base.md)
- [llm-interview/comprehensive.md](llm-interview/comprehensive.md)
- [llm-interview/llm-app.md](llm-interview/llm-app.md)
- [llm-interview/llm-compress.md](llm-interview/llm-compress.md)

</details>



Pruning and distillation are critical model compression techniques used to reduce the computational footprint and memory requirements of Large Language Models (LLMs). While pruning focuses on removing redundant parameters or structures from a model, knowledge distillation transfers capabilities from a large "teacher" model to a smaller "student" model. This page details the technical implementations of structured and unstructured pruning (e.g., Wanda, SparseGPT) and various distillation frameworks.

## 1. Pruning Techniques

Pruning reduces model complexity by eliminating weights (unstructured) or entire components like heads and layers (structured). The repository covers several state-of-the-art algorithms for LLM pruning.

### 1.1 Unstructured Pruning (Sparsity)
Unstructured pruning removes individual weights based on importance metrics, often leading to irregular sparsity patterns that require specialized hardware or software kernels for acceleration.

*   **SparseGPT**: A post-training pruning method that treats pruning as a massive sparse regression problem. It can prune models like OPT and BLOOM to 50%-60% sparsity with minimal accuracy loss [llm-compression/sparsity/README.md:12-13]().
*   **Wanda (Weights and Activations)**: Prunes weights based on the product of weight magnitude and input activation norm. Unlike SparseGPT, Wanda does not require weight updates, making it computationally efficient [llm-compression/sparsity/README.md:5-8]().
*   **OWL (Outlier Weighed Layerwise Sparsity)**: A layer-wise pruning strategy that assigns different sparsity ratios to layers based on their sensitivity to outliers [llm-compression/sparsity/README.md:17-19]().

### 1.2 Structured Pruning
Structured pruning removes coherent groups of weights (e.g., entire attention heads or MLP intermediate dimensions), which results in models that are directly compatible with standard hardware.

*   **LLM-Shearing**: A method that utilizes "target-model" guided structured pruning. It prunes a larger model (e.g., Llama-7B) into a specific target architecture (e.g., Llama-1.3B) while maintaining high performance through dynamic data loading and distillation-based recovery [llm-compression/sparsity/README.md:26-30]().

### Pruning Workflow and Data Flow
The following diagram illustrates the data flow for pruning algorithms like Wanda and SparseGPT, which rely on calibration data to determine weight importance.

**Pruning Logic and Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CalibrationData["Calibration Dataset (e.g., C4, Wiki)"]
    end

    subgraph "Code Entity Space (llm-compression/sparsity/)"
        ModelLoader["HuggingFace AutoModel"]
        WandaAlg["Wanda Importance Calculation"]
        SparseGPTAlg["SparseGPT Solver"]
        MaskGen["Mask Generation (0/1)"]
        PrunedModel["Compressed Weights"]
    end

    CalibrationData -->|Forward Pass| WandaAlg
    ModelLoader --> WandaAlg
    ModelLoader --> SparseGPTAlg
    WandaAlg --> MaskGen
    SparseGPTAlg --> MaskGen
    MaskGen -->|Element-wise Multi| PrunedModel
```
Sources: [llm-compression/sparsity/README.md:5-30]()

---

## 2. Knowledge Distillation

Knowledge Distillation (KD) involves training a student model to mimic the behavior of a teacher model. In the context of LLMs, this typically involves matching output probabilities (logits) or intermediate hidden states.

### 2.1 Distillation Frameworks
The repository references several specialized distillation techniques for LLMs:

*   **MINILLM**: Focuses on distilling the knowledge of large-scale language models into smaller ones by optimizing the reverse Kullback-Leibler divergence to prevent the student from being over-penalized for low-probability regions of the teacher's distribution.
*   **GKD (Generalized Knowledge Distillation)**: A framework that explores different divergence measures and student-teacher feedback loops.
*   **SCOTT**: A method focused on distilling reasoning capabilities, often used in Chain-of-Thought (CoT) distillation scenarios.

### 2.2 Teacher-Student Architecture
In LLM distillation, the teacher is typically a frozen high-parameter model, while the student is a smaller architecture initialized from the teacher's layers or a smaller base model.

**Distillation Data Flow**
```mermaid
graph LR
    subgraph "Teacher Model (Frozen)"
        T_Logits["Teacher Logits"]
        T_Hidden["Teacher Hidden States"]
    end

    subgraph "Student Model (Trainable)"
        S_Logits["Student Logits"]
        S_Hidden["Student Hidden States"]
    end

    Input["Input Tokens"] --> T_Logits
    Input --> S_Logits

    T_Logits --> LossFunc["Distillation Loss (KL Divergence)"]
    S_Logits --> LossFunc
    
    T_Hidden -.->|Feature Matching| S_Hidden
    
    LossFunc --> Optimizer["Backpropagation"]
    Optimizer --> S_Logits
```
Sources: [llm-interview/llm-compress.md:14-16](), [llm-interview/base.md:27-30]()

---

## 3. Comparison of Compression Methods

| Method | Type | Hardware Requirement | Complexity | Key Advantage |
| :--- | :--- | :--- | :--- | :--- |
| **SparseGPT** | Unstructured | Specialized (Sparse Kernels) | High | High sparsity ratios |
| **Wanda** | Unstructured | Specialized (Sparse Kernels) | Low | No retraining required |
| **LLM-Shearing** | Structured | Standard (GPU/NPU) | High | Direct speedup on any hardware |
| **Distillation** | Functional | Standard (GPU/NPU) | Very High | Retains reasoning capabilities |

Sources: [llm-compression/sparsity/README.md:5-30](), [llm-interview/llm-compress.md:10-16]()

## 4. Implementation Notes

### Sparsity Patterns
The repository distinguishes between different sparsity granularities [llm-compression/sparsity/README.md:23-26]():
1.  **N:M Sparsity**: A semi-structured pattern (e.g., 2:4) where out of every 4 consecutive weights, 2 must be zero. This is hardware-accelerated on NVIDIA Ampere and later architectures.
2.  **Layer-wise Sparsity**: Used in **OWL**, where layers with higher activation variance (outliers) are pruned less aggressively to preserve accuracy [llm-compression/sparsity/README.md:17-19]().

### Distillation Loss
The primary objective in LLM distillation is often the KL Divergence between the teacher's output distribution $P$ and the student's distribution $Q$:
$$L_{KD} = \sum P(x) \log \frac{P(x)}{Q(x)}$$
This ensures the student learns the "dark knowledge" or the relative probabilities of non-target tokens [llm-interview/base.md:16-17]().

Sources: [llm-compression/sparsity/README.md:5-30](), [llm-interview/base.md:13-17](), [llm-interview/llm-compress.md:1-16]()

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-framework/llama-cpp/README.md](ai-framework/llama-cpp/README.md)
- [llm-eval/.DS_Store](llm-eval/.DS_Store)
- [llm-eval/EvalScope.md](llm-eval/EvalScope.md)
- [llm-eval/README.md](llm-eval/README.md)
- [llm-eval/eval-data/longtext_L115433-question.txt](llm-eval/eval-data/longtext_L115433-question.txt)
- [llm-eval/eval-data/longtext_L115433.txt](llm-eval/eval-data/longtext_L115433.txt)
- [llm-eval/eval-data/longtext_L32503_answer.txt](llm-eval/eval-data/longtext_L32503_answer.txt)
- [llm-eval/eval-data/longtext_L32503_question.txt](llm-eval/eval-data/longtext_L32503_question.txt)
- [llm-eval/eval-data/longtext_L64031.txt](llm-eval/eval-data/longtext_L64031.txt)
- [llm-eval/eval-data/longtext_L64031_question.txt](llm-eval/eval-data/longtext_L64031_question.txt)
- [llm-eval/evalscope_framework.png](llm-eval/evalscope_framework.png)
- [llm-eval/llm-precision/README.md](llm-eval/llm-precision/README.md)
- [llm-eval/opencompass.md](llm-eval/opencompass.md)
- [llm-inference/openai.md](llm-inference/openai.md)

</details>



## Purpose and Scope

This page documents the model evaluation frameworks and methods supported by the `llm-action` repository. Evaluation is a critical phase in the LLM lifecycle, ensuring that models meet both quality (accuracy, reasoning, safety) and efficiency (latency, throughput) requirements. The repository provides a unified approach to benchmarking using industry-standard suites and specialized performance testing tools.

For detailed technical guides, see the following child pages:
*   **[Accuracy Benchmarks](#5.1)**: Detailed coverage of evaluation suites like C-Eval, CMMLU, and OpenCompass.
*   **[Performance Benchmarking](#5.2)**: Technical details on stress testing and inference metrics using tools like GenAI-Perf and EvalScope.

## Evaluation Architecture

The evaluation ecosystem in `llm-action` bridges the gap between raw model weights and production-ready performance data. It integrates multiple backends to support diverse tasks ranging from code generation to long-context retrieval.

### Logic to Code Entity Mapping
The following diagram illustrates how high-level evaluation concepts map to specific frameworks and tools used in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space (Concepts)"
        Acc["Accuracy Evaluation"]
        Perf["Performance Stress Testing"]
        LongCtx["Long Context Evaluation"]
    end

    subgraph "Code Entity Space (Frameworks & Tools)"
        ES["EvalScope Framework"]
        OC["OpenCompass Backend"]
        GP["GenAI-Perf Tool"]
        LE["LVEval / LongBench"]
    end

    Acc --> ES
    Acc --> OC
    Perf --> ES
    Perf --> GP
    LongCtx --> LE

    ES -.-> |"implements"| NativeBackend["Native Backend"]
    ES -.-> |"wraps"| OC
    ES -.-> |"includes"| PerformanceEvaluator["Performance Evaluator"]
```
Sources: [llm-eval/EvalScope.md:21-48](), [llm-eval/opencompass.md:5-265]()

## Evaluation Frameworks

The repository primarily leverages two major frameworks to handle the complexity of modern LLM assessment.

### EvalScope
`EvalScope` serves as a versatile evaluation platform. It utilizes a modular architecture including a `Model Adapter` to handle various model formats and a `Data Adapter` for input processing [llm-eval/EvalScope.md:31-33](). It supports multiple backends:
*   **Native**: The default internal framework [llm-eval/EvalScope.md:36]().
*   **OpenCompass**: High-level encapsulation for simplified task submission [llm-eval/EvalScope.md:37]().
*   **VLMEvalKit**: Dedicated to multi-modal model evaluation [llm-eval/EvalScope.md:38]().
*   **RAGEval**: Specifically for Retrieval-Augmented Generation (RAG) and embedding models [llm-eval/EvalScope.md:39]().

### OpenCompass (司南)
`OpenCompass` is a comprehensive evaluation system (Compass 2.0) focusing on multi-dimensional benchmarks including language, knowledge, reasoning, and exams [llm-eval/opencompass.md:5-24](). It categorizes datasets into specific domains such as:
*   **Reasoning**: GSM8K, MATH, and BBH [llm-eval/opencompass.md:121-142]().
*   **Code**: HumanEval, MBPP, and APPs [llm-eval/opencompass.md:251-260]().
*   **Exams**: C-Eval, CMMLU, and MMLU [llm-eval/opencompass.md:146-156]().

For details, see [Accuracy Benchmarks](#5.1).

## Metrics and Benchmarks

Evaluation is performed across several key dimensions using specialized metrics and datasets.

### Core Metrics
*   **Perplexity (PPL)**: A standard metric for language model quality; lower PPL indicates better modeling of the test set [llm-eval/llm-precision/README.md:8-15]().
*   **Accuracy Metrics**: Includes Exact Match, F1 score, and Pass@1 (for code) [llm-eval/llm-precision/README.md:48-63]().
*   **ROUGE**: Commonly used for summarization tasks [llm-eval/llm-precision/README.md:31-34]().

### Accuracy Benchmarks vs. Performance Metrics
The following diagram bridges the relationship between evaluation data entities and the performance measurement tools.

```mermaid
flowchart LR
    subgraph "Data Entities"
        Dataset["Dataset (e.g., gsm8k, cmmlu)"]
        Prompt["Input Prompts"]
    end

    subgraph "Evaluation Processes"
        Precision["Precision/Accuracy Check"]
        Stress["Stress Testing"]
    end

    subgraph "Output Entities"
        PPL["Perplexity Score"]
        TPS["Tokens Per Second (TPS)"]
        TTFT["Time to First Token (TTFT)"]
    end

    Dataset --> Precision --> PPL
    Prompt --> Stress --> TPS
    Prompt --> Stress --> TTFT

    Precision -.-> |"managed by"| EvalScope["EvalScope"]
    Stress -.-> |"measured by"| GenAIPerf["GenAI-Perf"]
```
Sources: [llm-eval/llm-precision/README.md:8-166](), [llm-eval/EvalScope.md:9-11](), [llm-eval/EvalScope.md:52-57]()

## Performance and Stress Testing

Beyond accuracy, models must be evaluated for production readiness. This involves measuring:
*   **Throughput**: Request throughput and token throughput (TPS) [llm-eval/EvalScope.md:42]().
*   **Latency**: Specifically Time to First Token (TTFT) and Inter-token latency.
*   **Concurrency**: How performance degrades under heavy user load [llm-eval/EvalScope.md:11]().

For details, see [Performance Benchmarking](#5.2).

## Long-Context Evaluation
As models move towards 128k+ context windows, benchmarks like `LVEval` and `LongBench` are used to verify retrieval accuracy and coherence over long distances [llm-eval/opencompass.md:221-229](). The repository includes sample long-text data for testing these capabilities [llm-eval/eval-data/longtext_L64031.txt:1-20]().

Sources:
*   [llm-eval/README.md:6-17]()
*   [llm-eval/EvalScope.md:21-48]()
*   [llm-eval/opencompass.md:5-265]()
*   [llm-eval/llm-precision/README.md:8-166]()

---

# Page: Accuracy Benchmarks

# Accuracy Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-framework/llama-cpp/README.md](ai-framework/llama-cpp/README.md)
- [ai-infra/ai-hardware/NIXL.md](ai-infra/ai-hardware/NIXL.md)
- [llm-eval/EvalScope.md](llm-eval/EvalScope.md)
- [llm-eval/README.md](llm-eval/README.md)
- [llm-eval/llm-precision/C-Eval.md](llm-eval/llm-precision/C-Eval.md)
- [llm-eval/llm-precision/README.md](llm-eval/llm-precision/README.md)
- [llm-eval/opencompass.md](llm-eval/opencompass.md)
- [llm-inference/openai.md](llm-inference/openai.md)
- [llm-inference/sglang/README.md](llm-inference/sglang/README.md)
- [llm-inference/vllm/README.md](llm-inference/vllm/README.md)
- [llm-inference/vllm/cmd.md](llm-inference/vllm/cmd.md)
- [llm-localization/ascend/openmind/README.md](llm-localization/ascend/openmind/README.md)

</details>



The accuracy of Large Language Models (LLMs) is evaluated through standardized suites that measure performance across diverse domains such as linguistic proficiency, logical reasoning, mathematical problem-solving, and code generation. This page details the evaluation frameworks and benchmark categories supported within the LLM Action ecosystem, with a focus on the **EvalScope** framework and the **OpenCompass** evaluation system.

## Evaluation Frameworks

The repository leverages several major evaluation frameworks to ensure comprehensive model assessment.

### EvalScope
EvalScope is a comprehensive evaluation platform that integrates multiple backends to provide a unified interface for model assessment [llm-eval/EvalScope.md:35-40]().

**Key Components:**
*   **Model Adapter**: Converts specific model outputs (from API calls or local inference) into formats required by the framework [llm-eval/EvalScope.md:31-31]().
*   **Data Adapter**: Processes input data to match different evaluation requirements [llm-eval/EvalScope.md:33-33]().
*   **Evaluation Backends**:
    *   **Native**: The default framework supporting single-model evaluation, arena mode, and baseline comparisons [llm-eval/EvalScope.md:36-36]().
    *   **OpenCompass**: Advanced encapsulation for the OpenCompass backend [llm-eval/EvalScope.md:37-37]().
    *   **VLMEvalKit**: Dedicated backend for Multi-modal model evaluation [llm-eval/EvalScope.md:38-38]().
    *   **RAGEval**: Specifically for RAG (Retrieval-Augmented Generation) pipelines, including embedding and reranker evaluation via MTEB/CMTEB [llm-eval/EvalScope.md:39-39]().

### OpenCompass
OpenCompass (司南 2.0) is a large-scale evaluation system providing a massive collection of datasets across eight primary dimensions: Language, Knowledge, Reasoning, Examination, Understanding, Long Context, Safety, and Code [llm-eval/opencompass.md:5-265]().

### Evaluation Architecture and Data Flow
The following diagram illustrates the relationship between the EvalScope system components and the data flow from models to reports.

**EvalScope System Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputData["Raw Evaluation Datasets (C-Eval, MMLU, etc.)"]
        OutputReport["Evaluation Report (Metrics/Visualization)"]
    end

    subgraph "Code Entity Space (EvalScope Framework)"
        DA["DataAdapter Class"]
        MA["ModelAdapter Class"]
        EB["EvaluationBackend"]
        PE["PerformanceEvaluator"]
        
        subgraph "Backends"
            Native["Native Backend"]
            OC["OpenCompass Backend"]
            VLM["VLMEvalKit Backend"]
            RAG["RAGEval Backend"]
        end
    end

    InputData --> DA
    DA --> EB
    MA --> EB
    EB --> Native
    EB --> OC
    EB --> VLM
    EB --> RAG
    Native --> PE
    OC --> PE
    PE --> OutputReport
```
Sources: [llm-eval/EvalScope.md:24-48](), [llm-eval/opencompass.md:5-10]()

## Accuracy Metrics

Accuracy is measured using several quantitative metrics depending on the task type:

| Metric Category | Key Metrics | Description |
| :--- | :--- | :--- |
| **Language Modeling** | Perplexity (PPL) | Measures how well the model predicts a sample. Lower is better [llm-eval/llm-precision/README.md:8-15](). |
| **Generation** | ROUGE, BLEU | Measures overlap between generated text and reference text [llm-eval/llm-precision/README.md:31-34](). |
| **Code/Logic** | pass@k, Exact Match | Measures functional correctness (HumanEval) or literal string matching [llm-eval/llm-precision/README.md:52-62](). |
| **Summarization** | BERTScore, SummaC | Evaluates semantic similarity and factual consistency [llm-eval/llm-precision/README.md:133-135](). |

Sources: [llm-eval/llm-precision/README.md:8-166]()

## Benchmark Categories

The benchmarks are categorized by the capabilities they test.

### 1. Examination and General Knowledge
These benchmarks test the model's breadth of knowledge across academic subjects.
*   **C-Eval**: A comprehensive Chinese evaluation suite covering STEM, Social Sciences, Humanities, and other subjects [llm-eval/llm-precision/C-Eval.md:3-8]().
*   **MMLU**: Massive Multitask Language Understanding (English) [llm-eval/opencompass.md:150-150]().
*   **CMMLU**: Comprehensive multi-level Chinese language understanding [llm-eval/opencompass.md:152-152]().
*   **AGIEval**: Benchmarks based on human-centric examinations like Gaokao and GRE [llm-eval/opencompass.md:149-149]().

### 2. Reasoning and Mathematics
*   **GSM8K**: Grade school math word problems requiring multi-step reasoning [llm-eval/opencompass.md:124-124]().
*   **MATH**: Harder mathematical problems [llm-eval/opencompass.md:123-123]().
*   **CommonSenseQA**: General knowledge reasoning [llm-eval/opencompass.md:87-87]().
*   **BBH (Big-Bench Hard)**: Tasks where LLMs previously struggled, focusing on complex logic [llm-eval/opencompass.md:140-140]().

### 3. Code Generation
*   **HumanEval**: Measures the ability to solve Python coding tasks using the `pass@1` metric [llm-eval/README.md:14-14](), [llm-eval/opencompass.md:253-253]().
*   **MBPP**: Mostly Basic Python Problems [llm-eval/README.md:16-16]().
*   **DS1000**: Data science specific coding tasks [llm-eval/opencompass.md:257-257]().

### 4. Long Context and Understanding
*   **LEval/LVEval**: Evaluates understanding of long-form documents [llm-eval/opencompass.md:223-223]().
*   **LongBench**: Comprehensive benchmark for long-context capabilities [llm-eval/opencompass.md:224-224]().

### Benchmark Implementation Mapping
The following diagram maps benchmark datasets to their specific evaluation classes and backend drivers.

**Benchmark Implementation Mapping**
```mermaid
graph LR
    subgraph "Benchmark Datasets"
        CEVAL["C-Eval Dataset"]
        HE["HumanEval Dataset"]
        G8K["GSM8K Dataset"]
    end

    subgraph "EvalScope Entity Mapping"
        OCB["OpenCompass Backend Driver"]
        NB["Native Backend Driver"]
        
        subgraph "Task Execution"
            MA_Qwen["ModelAdapter: Qwen3"]
            MA_DS["ModelAdapter: DeepSeek"]
        end
    end

    CEVAL --> OCB
    G8K --> NB
    HE --> OCB
    
    OCB --> MA_Qwen
    NB --> MA_DS
    MA_Qwen --> Report["Final Accuracy Score"]
    MA_DS --> Report
```
Sources: [llm-eval/EvalScope.md:5-17](), [llm-eval/opencompass.md:148-253]()

## Execution and Tools

Evaluation tasks can be initiated using command-line tools provided by the framework.

**Dataset Preparation:**
Datasets can be downloaded locally using the ModelScope CLI:
```bash
modelscope download --dataset modelscope/cmmlu --local_dir ./cmmlu
modelscope download --dataset modelscope/ceval-exam --local_dir ./ceval
modelscope download --dataset modelscope/gsm8k --local_dir gsm8k
```
Sources: [llm-eval/EvalScope.md:54-56]()

**Quantization Impact:**
When evaluating quantized models (e.g., GGUF via `llama.cpp`), accuracy is often tracked via Perplexity (PPL) changes relative to the FP16 baseline. For example, `Q4_0` quantization may add `+0.4685 ppl` to a Llama-3-8B model [ai-framework/llama-cpp/README.md:49-50]().

Sources: [ai-framework/llama-cpp/README.md:46-86]()

---

# Page: Performance Benchmarking

# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-framework/llama-cpp/README.md](ai-framework/llama-cpp/README.md)
- [llm-algo/deepseek/DeepSeek-V3.md](llm-algo/deepseek/DeepSeek-V3.md)
- [llm-compression/README.md](llm-compression/README.md)
- [llm-eval/.DS_Store](llm-eval/.DS_Store)
- [llm-eval/EvalScope.md](llm-eval/EvalScope.md)
- [llm-eval/README.md](llm-eval/README.md)
- [llm-eval/eval-data/longtext_L115433-question.txt](llm-eval/eval-data/longtext_L115433-question.txt)
- [llm-eval/eval-data/longtext_L115433.txt](llm-eval/eval-data/longtext_L115433.txt)
- [llm-eval/eval-data/longtext_L32503_answer.txt](llm-eval/eval-data/longtext_L32503_answer.txt)
- [llm-eval/eval-data/longtext_L32503_question.txt](llm-eval/eval-data/longtext_L32503_question.txt)
- [llm-eval/eval-data/longtext_L64031.txt](llm-eval/eval-data/longtext_L64031.txt)
- [llm-eval/eval-data/longtext_L64031_question.txt](llm-eval/eval-data/longtext_L64031_question.txt)
- [llm-eval/evalscope_framework.png](llm-eval/evalscope_framework.png)
- [llm-eval/opencompass.md](llm-eval/opencompass.md)
- [llm-optimizer/README.md](llm-optimizer/README.md)
- [llm-optimizer/SplitFuse.md](llm-optimizer/SplitFuse.md)
- [llm-tools/README.md](llm-tools/README.md)
- [llm-tools/nsight.md](llm-tools/nsight.md)
- [llm-tools/nvtx.md](llm-tools/nvtx.md)

</details>



Performance benchmarking is a critical phase in the LLM lifecycle, focusing on quantifying the efficiency of inference engines and hardware platforms. This page details the tools, metrics, and methodologies used to measure throughput, latency, and resource utilization across various serving frameworks.

## 1. Overview of Performance Metrics

In the context of LLM inference, performance is typically measured using the following key metrics:
*   **Time to First Token (TTFT):** The latency from the initial request to the generation of the first token, critical for user-perceived responsiveness.
*   **Inter-Token Latency (ITL):** The average time between subsequent tokens.
*   **Tokens Per Second (TPS):** The overall throughput of the system, often split into per-user throughput and total system throughput.
*   **KV Cache Utilization:** Memory efficiency during the decoding phase.

## 2. EvalScope Performance Evaluator

The `EvalScope` framework includes a dedicated `Performance Evaluator` component designed for stress testing and performance reporting [llm-eval/EvalScope.md:42-42]().

### Data Flow and Architecture
The `Performance Evaluator` interacts with the `Model Adapter` to send requests to either local models or API-based services.

**EvalScope Performance Benchmarking Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputData["Benchmark Prompts"]
    end

    subgraph "Code Entity Space: EvalScope"
        DataAdapter["DataAdapter Class"]
        PerfEval["Performance Evaluator"]
        ModelAdapter["Model Adapter"]
        ReportGen["Evaluation Report Generator"]
    end

    subgraph "Inference Backends"
        vLLM["vLLM / TGI / SGLang"]
    end

    InputData --> DataAdapter
    DataAdapter --> PerfEval
    PerfEval --> ModelAdapter
    ModelAdapter --> vLLM
    vLLM --> PerfEval
    PerfEval --> ReportGen
    ReportGen --> Visual["Visualization Output"]
```
Sources: [llm-eval/EvalScope.md:21-48]()

## 3. Profiling Tools and Frameworks

### 3.1 System-Level Profiling
*   **NVIDIA Nsight Systems:** A system-wide performance analysis tool used to monitor CPU, GPU, memory, and IO interactions [llm-tools/README.md:54-54](). It allows developers to view the Python call stack for CUDA kernels using `--python-backtrace=cuda` [llm-tools/README.md:57-57]().
*   **NVIDIA Nsight Compute:** Focuses on GPU kernel-level analysis, providing deep insights into CUDA kernel execution [llm-tools/README.md:68-70]().
*   **PyTorch Profiler:** Used for analyzing latency and memory within PyTorch-based models [llm-tools/README.md:6-6]().

### 3.2 Code Instrumentation with NVTX
The NVIDIA Tools Extension Library (NVTX) allows developers to annotate code for better visibility in Nsight timelines.

**NVTX Implementation Example**
```python
import nvtx
import time

@nvtx.annotate(message="inference_step", color="blue")
def model_forward():
    # Model logic here
    pass

with nvtx.annotate("batch_processing", color="green"):
    model_forward()
```
Sources: [llm-tools/README.md:80-108](), [llm-tools/nvtx.md:8-40]()

## 4. Framework-Specific Benchmarking

### 4.1 vLLM and SGLang
Frameworks like vLLM and SGLang provide built-in benchmarking scripts. SGLang specifically includes `bench_serving` to simulate production workloads [llm-tools/README.md:64-64]().

### 4.2 MindIE (Ascend NPU)
For Huawei Ascend hardware, the MindIE-LLM stack is used for performance testing. It supports specific scheduling policies like `SplitFuse` to balance throughput and latency [llm-optimizer/SplitFuse.md:6-17]().

**Scheduling Strategies in MindIE**
| Strategy | Description | Recommendation |
| :--- | :--- | :--- |
| **FCFS (0)** | First-Come-First-Served | General usage [llm-optimizer/SplitFuse.md:12-17]() |
| **SJF (4)** | Shortest Job First | Maximum throughput; may increase wait for long tasks [llm-optimizer/SplitFuse.md:13-17]() |
| **MLFQ (6/7)** | Multi-Level Feedback Queue | Balance between throughput and wait time [llm-optimizer/SplitFuse.md:15-17]() |

Sources: [llm-optimizer/SplitFuse.md:10-17]()

## 5. Latency and Memory Analysis Tools

Several specialized tools exist for theoretical and empirical analysis of Transformer models:
*   **LLM-Viewer:** Visualizes LLMs and analyzes performance across different hardware platforms [llm-tools/README.md:5-5]().
*   **llm-analysis:** Provides latency and memory analysis specifically for Transformer training and inference [llm-tools/README.md:6-6]().
*   **llm_profiler:** A tool for theoretical performance analysis of large models [llm-tools/README.md:7-7]().

**Analysis Tool Integration**
```mermaid
graph LR
    subgraph "Analysis Layer"
        Viewer["LLM-Viewer"]
        Analysis["llm-analysis"]
        Profiler["llm_profiler"]
    end

    subgraph "Code Entities"
        Transformer["Transformer Architecture [7.1]"]
        Hardware["Hardware Platform [6.1/6.2]"]
    end

    Transformer --> Viewer
    Hardware --> Viewer
    Transformer --> Analysis
    Transformer --> Profiler
```
Sources: [llm-tools/README.md:5-7]()

## 6. Impact of Model Optimizations
Benchmarking is often used to validate the performance gains from techniques such as:
*   **Multi-Token Prediction (MTP):** DeepSeek-V3 uses MTP to generate multiple tokens per inference step, significantly accelerating decoding speed [llm-algo/deepseek/DeepSeek-V3.md:13-13]().
*   **Quantization:** Tools like `llama.cpp` provide benchmarks for various quantization levels (e.g., Q4_K_M, Q8_0), showing the trade-off between model size (G) and perplexity (ppl) [ai-framework/llama-cpp/README.md:42-86]().

Sources: [llm-algo/deepseek/DeepSeek-V3.md:5-13](), [ai-framework/llama-cpp/README.md:31-86]()

---

# Page: Hardware Platforms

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

# Page: NVIDIA GPU Setup

# NVIDIA GPU Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-compiler/treelit/xgb.md](ai-compiler/treelit/xgb.md)
- [docs/llm-base/a800-env-install.md](docs/llm-base/a800-env-install.md)
- [docs/llm-base/dcgmi.md](docs/llm-base/dcgmi.md)
- [docs/llm-base/h800-env-install.md](docs/llm-base/h800-env-install.md)
- [docs/llm-base/monitor.md](docs/llm-base/monitor.md)
- [docs/llm-base/nvidia-smi-dmon.md](docs/llm-base/nvidia-smi-dmon.md)
- [docs/llm-base/nvidia-smi.md](docs/llm-base/nvidia-smi.md)

</details>



This document provides a comprehensive guide for setting up, configuring, and monitoring NVIDIA GPUs (specifically A800 and H800) for large language model (LLM) training and inference. It covers CUDA toolkit installation, driver compatibility, communication libraries (NCCL, OpenMPI), and monitoring tools like `nvidia-smi` and DCGM.

## 1. Hardware and Driver Compatibility

LLM workloads on high-end hardware like the H800 require specific software versions to support the `sm_90` architecture.

### 1.1 Architecture Mapping
The following table maps NVIDIA architectures to their Compute Capability (SM versions):

| Architecture | SM Version | Examples |
| :--- | :--- | :--- |
| **Hopper** | `sm_90` | H100, H800 |
| **Ada (Lovelace)** | `sm_89` | RTX 4090, L40 |
| **Ampere** | `sm_80`, `sm_86`, `sm_87` | A100, A800, A10, A30, Orin |
| **Turing** | `sm_75` | T4, RTX 2080 |
| **Volta** | `sm_70`, `sm_72` | V100, Xavier |

Sources: [docs/llm-base/h800-env-install.md:2-6]()

### 1.2 H800 Specific Requirements
Using the H800 requires CUDA 11.8+ and PyTorch 2.0.0+. Older versions will fail with a compatibility error regarding `sm_90`.

```text
NVIDIA H800 with CUDA capability sm_90 is not compatible with the current PyTorch installation.
The current PyTorch install supports CUDA capabilities sm_37 sm_50 sm_60 sm_70 sm_75 sm_80 sm_86.
```

Sources: [docs/llm-base/h800-env-install.md:15-20]()

## 2. Environment Installation

### 2.1 Core Toolkits (CUDA, cuDNN, NCCL)
Installation involves deploying the CUDA toolkit and manually copying headers and libraries for cuDNN and NCCL into the CUDA directory.

```mermaid
graph TD
    subgraph "NVIDIA Software Stack"
        DRV["NVIDIA Driver (525.105.17)"] --> CUDA["CUDA Toolkit (11.7/11.8)"]
        CUDA --> CUDNN["cuDNN (8.9.2)"]
        CUDA --> NCCL["NCCL (2.16.5)"]
        NCCL --> FM["Fabric Manager"]
    end

    subgraph "Installation Logic"
        RUN["cuda_11.8.0_linux.run"] -- "Installs to" --> PATH["/usr/local/cuda-11.8"]
        TXZ["nccl_*.txz"] -- "cp include/*" --> PATH
        TAR["cudnn-*.tar.xz"] -- "cp lib/libcudnn*" --> PATH
    end
```

Sources: [docs/llm-base/h800-env-install.md:22-57](), [docs/llm-base/a800-env-install.md:16-24]()

### 2.2 Communication and Parallelism Tools
For distributed training, OpenMPI and NVIDIA Apex are essential.

*   **OpenMPI**: Installed from source to enable high-performance CPU-GPU communication.
*   **Apex**: NVIDIA's library for mixed-precision and distributed training.

```bash
# Apex Installation for performance
git clone https://github.com/NVIDIA/apex.git
cd apex
pip install -v --disable-pip-version-check --no-cache-dir --no-build-isolation \
    --config-settings "--build-option=--cpp_ext" \
    --config-settings "--build-option=--cuda_ext" ./
```

Sources: [docs/llm-base/h800-env-install.md:61-74](), [docs/llm-base/h800-env-install.md:117-124]()

## 3. GPU Configuration and Optimization

### 3.1 Persistence Mode and Fabric Manager
On A800/H800 systems, enabling Persistence Mode reduces `nvidia-smi` query latency. For multi-GPU interconnect via NVSwitch, the **NVIDIA Fabric Manager** must be active.

```bash
# Enable Persistence Mode
nvidia-smi -pm ENABLED

# Start Fabric Manager for NVSwitch interconnect
sudo systemctl restart nvidia-fabricmanager
sudo systemctl enable nvidia-fabricmanager
```

Sources: [docs/llm-base/a800-env-install.md:62-71](), [docs/llm-base/a800-env-install.md:94-124]()

### 3.2 Interconnect Topology
The `nvidia-smi topo --matrix` command reveals the communication path between GPUs. `NV8` indicates a connection via 8 bonded NVLinks, while `SYS` or `NODE` indicates slower PCIe/CPU-level traversals.

Sources: [docs/llm-base/a800-env-install.md:26-59]()

## 4. Monitoring with nvidia-smi and DCGM

### 4.1 Device Monitoring (dmon)
`nvidia-smi dmon` provides real-time scrolling statistics for GPU metrics.

| Flag | Metric Category | Description |
| :--- | :--- | :--- |
| `-p` | Power & Temp | Power draw (W) and Temperatures (C) |
| `-u` | Utilization | SM, Memory, Encoder, and Decoder usage (%) |
| `-c` | Clocks | Memory (mclk) and Processor (pclk) frequencies |
| `-t` | PCIe | Read/Write bandwidth (MB/s) |

Sources: [docs/llm-base/nvidia-smi-dmon.md:62-73]()

### 4.2 Data Center GPU Manager (DCGM)
DCGM provides advanced health checks, diagnostics, and profiling metrics via `dcgmi`.

```mermaid
graph LR
    subgraph "DCGM Components"
        HE["nv-hostengine"] -- "Exposes" --> DCGMI["dcgmi CLI"]
        HE -- "Telemetry" --> EX["dcgm-exporter"]
        EX -- "Scrape" --> PROM["Prometheus"]
    end

    subgraph "DCGMI Subsystems"
        DCGMI -- "topo" --> T["GPU Topology"]
        DCGMI -- "diag" --> D["System Diagnostics"]
        DCGMI -- "health" --> H["Health Monitoring"]
        DCGMI -- "dmon" --> M["Stats Monitoring"]
    end
```

Sources: [docs/llm-base/dcgmi.md:18-45](), [docs/llm-base/monitor.md:10-17](), [docs/llm-base/monitor.md:78-83]()

## 5. Troubleshooting

### 5.1 Driver Communication Failure
If `nvidia-smi` fails with "couldn't communicate with the NVIDIA driver" after a reboot, use DKMS to repair the module.

```bash
sudo yum install dkms
dkms install -m nvidia -v 525.105.17
```

Sources: [docs/llm-base/a800-env-install.md:76-91]()

### 5.2 Environment Variables
Ensure the following variables are set to prioritize the correct CUDA and communication libraries:

```bash
export PATH="/usr/local/cuda-11.8/bin:/usr/local/openmpi/bin:$PATH"
export LD_LIBRARY_PATH="/usr/local/cuda-11.8/lib64:/usr/local/openmpi/lib:$LD_LIBRARY_PATH"
```

Sources: [docs/llm-base/h800-env-install.md:72-73](), [docs/llm-base/a800-env-install.md:138-139]()

---

# Page: Huawei Ascend Environment

# Huawei Ascend Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-framework/pytorch/README.md](ai-framework/pytorch/README.md)
- [ai-infra/ai-hardware/CUDA.md](ai-infra/ai-hardware/CUDA.md)
- [llm-localization/.DS_Store](llm-localization/.DS_Store)
- [llm-localization/ascend/.DS_Store](llm-localization/ascend/.DS_Store)
- [llm-localization/ascend/README.md](llm-localization/ascend/README.md)
- [llm-localization/ascend/ascend-infra/HCCL.md](llm-localization/ascend/ascend-infra/HCCL.md)
- [llm-localization/ascend/ascend-infra/ascend-dmi.md](llm-localization/ascend/ascend-infra/ascend-dmi.md)
- [llm-localization/ascend/ascend-infra/ascend-docker-runtime.md](llm-localization/ascend/ascend-infra/ascend-docker-runtime.md)
- [llm-localization/ascend/ascend-infra/ascend-docker.md](llm-localization/ascend/ascend-infra/ascend-docker.md)
- [llm-localization/ascend/ascend910-env-install.md](llm-localization/ascend/ascend910-env-install.md)
- [llm-localization/ascend/mindie/.DS_Store](llm-localization/ascend/mindie/.DS_Store)
- [llm-localization/ascend/modellink/dataset.md](llm-localization/ascend/modellink/dataset.md)
- [llm-localization/ascend/standford-alpaca/README.md](llm-localization/ascend/standford-alpaca/README.md)
- [llm-tools/nsight/README.md](llm-tools/nsight/README.md)

</details>



This document provides a comprehensive guide to setting up and utilizing Huawei Ascend Neural Processing Units (NPUs) for large language model inference and training. While [NVIDIA GPU Setup](#6.1) covers NVIDIA GPU environments, this page focuses specifically on Huawei's Ascend hardware platform and its associated software stack for AI workloads.

## Overview of Huawei Ascend

Huawei Ascend is a neural processing architecture designed specifically for AI computations. The platform includes NPU hardware accelerators (such as the Ascend 910 series) and a comprehensive software stack called CANN (Compute Architecture for Neural Networks).

### Ascend Architecture and Software Stack

The Ascend ecosystem bridges hardware and applications through several layers, primarily centered around the CANN toolkit and framework-specific integrations (PyTorch/MindSpore).

```mermaid
graph TD
    subgraph "Hardware Layer"
        NPU["Ascend NPU Hardware (e.g., A800 9000 A2)"]
    end
    
    subgraph "Driver & Firmware"
        Driver["Ascend-hdk-910-npu-driver"]
        Firmware["Ascend-hdk-910-npu-firmware"]
    end

    subgraph "CANN (Compute Architecture for Neural Networks)"
        Toolkit["CANN Toolkit (ascend-cann-toolkit)"]
        Kernels["CANN Kernels (ascend-cann-kernels)"]
        HCCL["HCCL (Huawei Collective Communication Library)"]
    end
    
    subgraph "AI Frameworks"
        MS["MindSpore / MindFormers"]
        PT["PyTorch (ascend-pytorch)"]
    end

    subgraph "Inference & Tools"
        MindIE["MindIE (Inference Engine)"]
        DMI["Ascend-DMI (Testing/Diagnostic Tool)"]
        SMI["npu-smi (Monitoring)"]
    end
    
    NPU --> Driver & Firmware
    Driver & Firmware --> Toolkit & Kernels
    Toolkit --> MS & PT
    MS & PT --> MindIE
    Toolkit --> HCCL
    Toolkit --> DMI & SMI
```

Sources: [llm-localization/ascend/ascend910-env-install.md:41-42](), [llm-localization/ascend/ascend910-env-install.md:65-103](), [llm-localization/ascend/ascend-infra/ascend-dmi.md:1-4]()

## Environment Setup

### Host System Verification
Before installation, verify the operating system and hardware model. Ascend 910 series often run on Ubuntu or EulerOS [llm-localization/ascend/ascend910-env-install.md:9-23](). Use `dmidecode -t system` to confirm server models like the **A800 9000 A2** [llm-localization/ascend/ascend910-env-install.md:34-42]().

### Driver and Firmware Installation
Drivers must be installed before firmware [llm-localization/ascend/ascend910-env-install.md:67]().

1.  **Driver**: Install using the `--full` flag and specify the path (default `/usr/local/Ascend`) [llm-localization/ascend/ascend910-env-install.md:71]().
2.  **Firmware**: Check integrity and perform a full installation [llm-localization/ascend/ascend910-env-install.md:101-102]().
3.  **Reboot**: A system reboot is typically required after these steps for the changes to take effect [llm-localization/ascend/ascend910-env-install.md:127-130]().

### CANN Software Stack Installation
CANN (Compute Architecture for Neural Networks) provides the necessary libraries for NPU acceleration.

*   **Components**: Includes `ascend-cann-toolkit` and `ascend-cann-kernels` [llm-localization/ascend/ascend910-env-install.md:173-174]().
*   **Environment Activation**: After installation, environment variables must be sourced:
    ```bash
    source /usr/local/Ascend/ascend-toolkit/set_env.sh
    ```
    Sources: [llm-localization/ascend/standford-alpaca/README.md:12]()

## Docker Containerization

The recommended deployment method uses Docker with NPU device mapping.

### Image Sources
Official images are available via `ascendhub.huawei.com` or `quay.io/repository/ascend/cann` [llm-localization/ascend/README.md:4](), [llm-localization/ascend/ascend-infra/ascend-docker.md:9]().

### NPU Device Mapping
To expose NPUs to a container, specific devices must be mapped:
*   `/dev/davinci_manager`: Management interface.
*   `/dev/hisi_hdc`: Communication interface.
*   `/dev/devmm_svm`: Memory management.
*   `/dev/davinciX`: Individual NPU chips (where X is the device ID) [llm-localization/ascend/ascend-infra/ascend-docker-runtime.md]().

## Framework Integration

### PyTorch on Ascend
Huawei provides a specialized version of PyTorch (`ascend-pytorch`) optimized for NPUs [llm-localization/ascend/README.md:12]().
*   **Distributed Training**: Supports `torchrun` with NPU backends [llm-localization/ascend/standford-alpaca/README.md:23]().
*   **DeepSpeed**: Compatible with DeepSpeed for ZeRO-2 and ZeRO-3 strategies on NPUs [llm-localization/ascend/standford-alpaca/README.md:75-103]().

### MindSpore and MindFormers
MindSpore is Huawei's native AI framework.
*   **MindFormers**: A library for Transformer-based models (Qwen, Baichuan2, ChatGLM) [llm-localization/ascend/README.md:29]().
*   **Environment**: Typically requires specific Python versions (e.g., 3.7.5 or 3.9) and GCC 7+ [llm-localization/ascend/README.md:48-63]().

## Monitoring and Diagnostics

### System Monitoring (npu-smi)
The `npu-smi` tool is the Ascend equivalent of `nvidia-smi`. It provides real-time status of NPU utilization and memory [llm-localization/ascend/ascend-infra/ascend-docker-runtime.md]().

### Performance Testing (Ascend-DMI)
The **Ascend-DMI** tool provides specialized testing capabilities:
*   **Bandwidth Test**: Measures interconnect speeds [llm-localization/ascend/ascend-infra/ascend-dmi.md:8-9]().
*   **Computing Power Test**: Validates TFLOPS performance [llm-localization/ascend/ascend-infra/ascend-dmi.md:11-12]().
*   **Power Consumption**: Monitors energy usage [llm-localization/ascend/ascend-infra/ascend-dmi.md:14-15]().
*   **Topology Detection**: Maps the physical connection between NPUs [llm-localization/ascend/ascend-infra/ascend-dmi.md:26-27]().

## Performance Optimization Checklist

To ensure maximum performance on Ascend hardware, follow these optimization strategies:

| Category | Optimization Strategy |
| :--- | :--- |
| **Data Loading** | Enable multi-process parallel reading and use `pin_memory` [llm-tools/nsight/README.md:19-25](). |
| **I/O** | Optimize network operations to match GPU/NPU consumption rates [llm-tools/nsight/README.md:27](). |
| **Operator Fusion** | Use fused operators to reduce kernel launch overhead [llm-tools/nsight/README.md:37](). |
| **Mixed Precision** | Enable AMP (Automatic Mixed Precision) to leverage NPU specialized cores [llm-tools/nsight/README.md:41](). |
| **Synchronization** | Minimize explicit synchronization calls like `cudaDeviceSynchronize` (or NPU equivalents) [llm-tools/nsight/README.md:53](). |

Sources: [llm-tools/nsight/README.md:11-65]()

## Distributed Training on Ascend

Distributed training utilizes **HCCL** (Huawei Collective Communication Library) for NPU-to-NPU communication.

### Model-Specific Implementations
The repository provides scripts for fine-tuning popular models on Ascend:
*   **Qwen 1.5 (7B/14B)**: Supports FSDP (Fully Sharded Data Parallel) and DeepSpeed ZeRO [llm-localization/ascend/standford-alpaca/README.md:23-103]().
*   **Baichuan2 (7B/13B)**: Configured for FSDP with `BaichuanLayer` wrapping [llm-localization/ascend/standford-alpaca/README.md:161-213]().

### Association of System Components to Code Entities

```mermaid
graph LR
    subgraph "Training Logic"
        TrainScript["train.py"]
        LoraCfg["LoraConfig"]
    end

    subgraph "Ascend Environment"
        SetEnv["set_env.sh"]
        HCCL_Lib["libhccl.so"]
    end

    subgraph "NPU Execution"
        ACL["Ascend Computing Language (ACL)"]
        NPU_Dev["/dev/davinci0"]
    end

    TrainScript --> LoraCfg
    TrainScript -- "source" --> SetEnv
    SetEnv -- "sets" --> HCCL_Lib
    HCCL_Lib --> ACL
    ACL --> NPU_Dev
```

Sources: [llm-localization/ascend/standford-alpaca/README.md:12-23](), [llm-localization/ascend/pytorch/llm-lora.py:18-149](), [llm-localization/ascend/ascend-infra/ascend-dmi.md:4]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blog/llm-algo/moe.md](blog/llm-algo/moe.md)
- [docs/llm-base/ai-algo.md](docs/llm-base/ai-algo.md)
- [llm-algo/gpt/README.md](llm-algo/gpt/README.md)
- [llm-algo/gpt2/README.md](llm-algo/gpt2/README.md)
- [llm-algo/gpt3/README.md](llm-algo/gpt3/README.md)
- [llm-algo/moe/README.md](llm-algo/moe/README.md)
- [llm-algo/transformer/README.md ](llm-algo/transformer/README.md )
- [pic/llm/model/llm-famliy.jpg](pic/llm/model/llm-famliy.jpg)

</details>



## Purpose and Scope

This document provides an overview of different Large Language Model (LLM) architecture types and designs, ranging from foundational Transformer blocks to specific model families. It serves as a high-level guide to how these models are structured and how they relate to the underlying code entities.

For in-depth technical details on the mechanisms of self-attention, normalization, and MoE layers, see [Transformer Architecture](#7.1). For details on specific implementations like LLaMA, DeepSeek, or Qwen, see [Model Families](#7.2).

## Architecture Types Overview

Modern LLMs are primarily based on the Transformer architecture. These models are categorized into three main taxonomies based on their attention masking and structural flow:

```mermaid
graph TB
    root["LLM Architectures"] --> encoder["Encoder-Only"]
    root --> decoder["Decoder-Only"]
    root --> encdec["Encoder-Decoder"]
    
    encoder --> enc_purpose["Understanding<br/>BERT, RoBERTa"]
    decoder --> dec_purpose["Generation<br/>GPT, LLaMA, Qwen"]
    encdec --> ed_purpose["Transformation<br/>T5, BART, ChatGLM"]
```

**Diagram: High-level categorization of LLM architectures**

Sources: [docs/llm-base/ai-algo.md:16-41](), [docs/llm-base/autoregressive-lm-decoding-methods.md:1-7]()

## Decoder-Only Architecture (The Generative Standard)

The majority of modern LLMs (LLaMA, GPT, Bloom) utilize a decoder-only architecture. These models are autoregressive, meaning they predict the next token based on the sequence of previous tokens.

### Key Components
- **Masked Self-Attention**: Ensures tokens can only attend to past positions.
- **Feed-Forward Networks (FFN)**: These layers contain the bulk of the model parameters. In large models, FFNs often account for approximately two-thirds of the total parameter count [llm-algo/transformer/README.md:6-6]().
- **Architectural Variations**: Recent models have introduced Mixture of Experts (MoE) to improve efficiency by routing inputs to specific "expert" sub-networks [llm-algo/moe/README.md:5-5](), [blog/llm-algo/moe.md:5-5]().

### Notable Model Families
- **GPT Series**: The foundational generative models [llm-algo/gpt/README.md:4-5](), [llm-algo/gpt2/README.md:3-5](), [llm-algo/gpt3/README.md:5-5]().
- **LLaMA / LLaMA2**: Highly influential open-weights models [docs/llm-base/ai-algo.md:35-35]().
- **Bloom**: A large-scale multilingual model [docs/llm-base/ai-algo.md:30-30]().

## Code Entity Mapping: Natural Language to Implementation

The following diagram bridges the conceptual "Natural Language Space" of architecture design to the "Code Entity Space" found in model implementations like `modeling_gpt2.py`.

```mermaid
graph TB
    subgraph "Natural Language Space (Concepts)"
        Concept_Attn["Self-Attention"]
        Concept_FFN["Feed-Forward Layer"]
        Concept_Block["Transformer Block"]
    end
    
    subgraph "Code Entity Space (GPT-2 Implementation)"
        GPT2Block["GPT2Block Class"]
        GPT2Attention["GPT2Attention Class"]
        GPT2MLP["GPT2MLP Class"]
        
        GPT2Block -->|contains| GPT2Attention
        GPT2Block -->|contains| GPT2MLP
    end
    
    Concept_Attn -.-> GPT2Attention
    Concept_FFN -.-> GPT2MLP
    Concept_Block -.-> GPT2Block
```

**Diagram: Mapping Architecture Concepts to GPT-2 Code Entities**

Sources: [llm-algo/gpt2/README.md:3-4](), [llm-algo/gpt2/README.md:12-12]()

## Architecture Comparison and Specialized Models

| Feature | Encoder-Only | Decoder-Only | Encoder-Decoder |
| :--- | :--- | :--- | :--- |
| **Primary Use** | Classification, NER | Text Generation, Coding | Translation, Summarization |
| **Attention** | Bidirectional | Causal (Unidirectional) | Cross-Attention + Causal |
| **Examples** | BERT | LLaMA, GPT-2, CodeX | T5, ChatGLM |
| **Code Specific** | - | CodeGeeX, CodeX | - |

### Specialized Architectures
- **Code-Specific Models**: Models like **CodeX** and **CodeGeeX** are optimized specifically for multilingual code generation and evaluation on benchmarks like HumanEval-X [docs/llm-base/ai-algo.md:5-13]().
- **Mixture of Experts (MoE)**: Models like **Mixtral** utilize MoE layers where the gating mechanism routes inputs to at least two experts to learn effective routing [blog/llm-algo/moe.md:5-5]().

## System Flow: From Input to Code Generation

```mermaid
graph LR
    subgraph "Input Processing"
        Prompt["User Prompt"] --> Tokenizer["Tokenizer"]
    end

    subgraph "Model Architecture (Code Entities)"
        Tokenizer --> Model["GPT2LMHeadModel"]
        Model --> Transformer["GPT2Model (Base)"]
        Transformer --> Blocks["GPT2Block Stack"]
    end

    subgraph "Output Generation"
        Blocks --> LMHead["LM Head (Linear)"]
        LMHead --> Logits["Logits"]
        Logits --> Decoding["generate() method"]
    end
```

**Diagram: Data flow through Decoder-Only Code Entities**

Sources: [llm-algo/gpt2/README.md:3-5](), [docs/llm-base/autoregressive-lm-decoding-methods.md:14-20]()

## Summary of Child Pages

- **[Transformer Architecture](#7.1)**: Detailed breakdown of the internal components (Attention, Norm, MoE) and mathematical analysis (FLOPs).
- **[Model Families](#7.2)**: Specific deep-dives into LLaMA, DeepSeek, Qwen, and other industry-standard model configurations.

Sources: [docs/llm-base/ai-algo.md:1-45](), [llm-algo/gpt2/README.md:1-15](), [llm-algo/transformer/README.md:1-8]()

---

# Page: Transformer Architecture

# Transformer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-framework/huggingface-transformers/README.md](ai-framework/huggingface-transformers/README.md)
- [ai-framework/mxnet/README.md](ai-framework/mxnet/README.md)
- [ai-framework/mxnet/mnist.py](ai-framework/mxnet/mnist.py)
- [ai-framework/oneflow/README.md](ai-framework/oneflow/README.md)
- [ai-framework/oneflow/oneflow_mlp_mnist.py](ai-framework/oneflow/oneflow_mlp_mnist.py)
- [ai-framework/paddlepaddle/README.md](ai-framework/paddlepaddle/README.md)
- [ai-framework/paddlepaddle/reference.md](ai-framework/paddlepaddle/reference.md)
- [blog/llm-algo/moe.md](blog/llm-algo/moe.md)
- [docs/llm-base/ai-algo.md](docs/llm-base/ai-algo.md)
- [docs/llm-base/scenes/cv/paddle/README.md](docs/llm-base/scenes/cv/paddle/README.md)
- [docs/llm-base/scenes/cv/pytorch/README.md](docs/llm-base/scenes/cv/pytorch/README.md)
- [docs/llm-base/scenes/multi-modal/README.md](docs/llm-base/scenes/multi-modal/README.md)
- [llm-algo/FLOPs.md](llm-algo/FLOPs.md)
- [llm-algo/gpt/README.md](llm-algo/gpt/README.md)
- [llm-algo/gpt2/README.md](llm-algo/gpt2/README.md)
- [llm-algo/gpt3/README.md](llm-algo/gpt3/README.md)
- [llm-algo/moe/README.md](llm-algo/moe/README.md)
- [llm-algo/transformer/README.md ](llm-algo/transformer/README.md )
- [llm-application/Higress.md](llm-application/Higress.md)
- [llm-application/one-api.md](llm-application/one-api.md)
- [llm-compression/quantization/fp4.md](llm-compression/quantization/fp4.md)
- [llm-compression/quantization/fp6.md](llm-compression/quantization/fp6.md)
- [llm-inference/deepspeed-mii/README.md](llm-inference/deepspeed-mii/README.md)
- [llm-inference/huggingface-tgi/README.md](llm-inference/huggingface-tgi/README.md)
- [llm-inference/huggingface-transformer/README.md](llm-inference/huggingface-transformer/README.md)
- [llm-inference/vllm/FP8.md](llm-inference/vllm/FP8.md)
- [llm-interview/README.md](llm-interview/README.md)
- [llm-interview/base.md](llm-interview/base.md)
- [llm-interview/comprehensive.md](llm-interview/comprehensive.md)
- [llm-interview/llm-app.md](llm-interview/llm-app.md)
- [llm-interview/llm-compress.md](llm-interview/llm-compress.md)

</details>



This page provides a technical overview of the Transformer architecture, the fundamental neural network architecture that powers modern Large Language Models (LLMs). It covers core components, the taxonomy of Transformer variants, Mixture-of-Experts (MoE) layers, and methodologies for calculating model parameters and FLOPs.

## Introduction to Transformer Architecture

The Transformer architecture, introduced in "Attention is All You Need" (2017), revolutionized natural language processing by eliminating recurrence and convolutions in favor of self-attention mechanisms. This architecture has become the foundation for most modern LLMs due to its ability to process sequences in parallel and capture long-range dependencies effectively [llm-interview/base.md:3-3]().

Transformers have supplanted previous architectures like RNNs, LSTMs, and GRUs to become the primary paradigm for large-scale language modeling.

```mermaid
graph LR
    subgraph "Evolution of NLP Architectures"
        MLP["MLPs (1980s-90s)"] --> CNN["CNNs (2010s)"]
        CNN --> RNN["RNNs/LSTMs (2013-17)"]
        RNN --> Transformer["Transformer (2017-present)"]
    end
```

Sources: `llm-interview/base.md`, `llm-interview/llm-algo.md`

## Core Components and Data Flow

The Transformer architecture consists of several key components that work together to process sequential data. Modern implementations often vary in their placement of Layer Normalization (Pre-LN vs Post-LN) and the specific activation functions used in Feed-Forward Networks (FFN).

### Implementation Logic and Data Flow

```mermaid
graph TD
    subgraph "Transformer Block (Decoder-Only Style)"
        Input["Input Tokens"] --> Emb["Embedding Layer"]
        Emb --> PE["Positional Encoding"]
        PE --> LN1["LayerNorm (Pre-LN)"]
        LN1 --> MHA["Multi-Head Attention (MHA/GQA/MLA)"]
        MHA --> Add1["Residual Connection (Add)"]
        PE --> Add1
        Add1 --> LN2["LayerNorm"]
        LN2 --> FFN["Feed-Forward Network (MLP/MoE)"]
        FFN --> Add2["Residual Connection (Add)"]
        Add1 --> Add2
        Add2 --> Output["Next Layer / Head"]
    end

    subgraph "Code Entity Mapping"
        MHA --- MHA_Code["modeling_gpt2.py: GPT2Attention"]
        FFN --- FFN_Code["modeling_gpt2.py: GPT2MLP"]
        PE --- PE_Code["modeling_gpt2.py: wpe"]
    end
```

Sources: `llm-algo/gpt2/README.md`, `llm-interview/llm-algo.md`

### Key Architectural Features

1.  **Self-Attention Mechanism**: Allows the model to weigh the importance of different words in a sequence. Modern variants like LLaMA use Grouped-Query Attention (GQA) or Multi-Head Latent Attention (MLA) to optimize KV cache usage [llm-interview/llm-algo.md:5-5]().
2.  **Multi-Head Attention (MHA)**: Instead of one attention function, the model runs multiple "heads" in parallel to attend to information from different representation subspaces.
3.  **Positional Encoding**: Since Transformers lack recurrence, they inject information about the relative or absolute position of tokens. Common methods include Sinusoidal encodings, Learned Positional Embeddings (GPT-2), and Rotary Positional Embeddings (RoPE) [llm-algo/gpt2/README.md:3-5]().
4.  **Feed-Forward Networks (FFN)**: Each block contains a point-wise FFN. In models like GPT-2, this is a standard MLP [llm-algo/gpt2/README.md:12-12](). In MoE models, this is replaced by a sparse gating mechanism.
5.  **Mixture-of-Experts (MoE)**: Replaces the dense FFN with a set of "experts." A router selects a subset of experts (e.g., Top-K) to process each token, significantly increasing parameter count while keeping computation constant [llm-algo/moe/README.md:5-5]().

## Transformer Taxonomy

Modern LLMs are categorized based on their structural configuration:

| Architecture Type | Attention Pattern | Example Models | Primary Use Case |
| :--- | :--- | :--- | :--- |
| **Encoder-Only** | Bidirectional | BERT, RoBERTa | Understanding, Classification |
| **Decoder-Only** | Causal (Masked) | GPT series, LLaMA, Qwen, Baichuan, DeepSeek | Generative AI, Chat |
| **Encoder-Decoder** | Cross-Attention | T5, BART, GLM | Translation, Summarization |

Sources: `llm-interview/llm-algo.md`, `docs/llm-base/ai-algo.md`

## Parameter and FLOPs Analysis

Understanding the computational requirements is critical for training and inference optimization.

### Parameter Calculation
For a standard Transformer layer, the parameter count is dominated by the Multi-Head Attention and FFN weights. In GPT-2, the parameter distribution is heavily weighted toward the token embeddings and the MLP layers [llm-algo/gpt2/README.md:12-12]().

### FLOPs Calculation
FLOPs (Floating Point Operations) can be estimated using two primary methods:
1.  **Manual Derivation**: Based on model structure (Matrix Multiplications).
    *   Forward Pass: $2 \times \text{Parameters} \times \text{Tokens}$ (approx).
    *   Backward Pass: Typically $2 \times$ Forward Pass.
    *   Total Training: $3 \times$ Forward Pass (or $4 \times$ if using Activation Checkpointing/Recomputation) [llm-algo/FLOPs.md:18-19]().
2.  **Tooling**: Using libraries such as `calflops`, `ptflops`, or `thop` [llm-algo/FLOPs.md:16-16]().

```mermaid
graph TD
    subgraph "FLOPs Estimation (Training)"
        FW["Forward Pass (1x)"] --> BW["Backward Pass (2x)"]
        BW --> AC["Activation Recomputation (Optional 1x)"]
        FW & BW & AC --> Total["Total FLOPs (3x - 4x)"]
    end
```

Sources: `llm-algo/FLOPs.md`

## Advanced Architectures: MoE and Multi-Modal

### Mixture-of-Experts (MoE)
MoE models (e.g., Mixtral, DeepSeek-V3) use a gating network to route tokens to specific experts. This allows for massive scale (trillions of parameters) without the linear increase in compute cost associated with dense models [llm-algo/moe/README.md:5-5]().

### Multi-Modal Transformers
Transformers have extended beyond text to handle images and video (Vision Transformers). Models like **BLIP-2** and **LLaVA** use a Transformer backbone (often a CLIP ViT) paired with a projection layer to align visual features into the LLM's word embedding space [docs/llm-base/scenes/multi-modal/README.md:6-13]().

```mermaid
graph LR
    subgraph "Multi-Modal Integration (e.g., LLaVA)"
        Image["Image"] --> ViT["Vision Encoder (CLIP/ViT)"]
        ViT --> Proj["Projection Layer (Linear/MLP)"]
        Text["Text Prompt"] --> Emb["Token Embedding"]
        Proj & Emb --> LLM["Transformer Decoder"]
    end
```

Sources: `docs/llm-base/scenes/multi-modal/README.md`, `llm-algo/moe/README.md`

## Precision and Quantization
Modern Transformer implementations support various numerical formats to optimize for hardware (NVIDIA GPUs or Huawei Ascend NPUs).
*   **FP8/FP4**: Low-precision formats for weights and activations to reduce memory bandwidth bottlenecks [llm-compression/quantization/fp4.md:8-11](), [llm-inference/vllm/FP8.md:8-10]().
*   **W8A8/W4A16**: Mixed-precision schemes often used in post-training quantization (PTQ) [llm-compression/quantization/fp4.md:11-11]().

Sources: `llm-compression/quantization/fp4.md`, `llm-inference/vllm/FP8.md`

---

# Page: Model Families

# Model Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-compiler/triton-lang/README.md](ai-compiler/triton-lang/README.md)
- [ai-infra/communication.md](ai-infra/communication.md)
- [llm-algo/.DS_Store](llm-algo/.DS_Store)
- [llm-algo/baichuan2/baichuan.md](llm-algo/baichuan2/baichuan.md)
- [llm-algo/deepseek/DeepSeek-R1.md](llm-algo/deepseek/DeepSeek-R1.md)
- [llm-algo/deepseek/DeepSeek-V2.md](llm-algo/deepseek/DeepSeek-V2.md)
- [llm-algo/deepseek/README.md](llm-algo/deepseek/README.md)
- [llm-algo/llama/README.md](llm-algo/llama/README.md)
- [llm-algo/mixtral/README.md](llm-algo/mixtral/README.md)
- [llm-algo/qwen/README.md](llm-algo/qwen/README.md)
- [llm-compression/quantization/README.md](llm-compression/quantization/README.md)
- [llm-inference/sglang/source-code.md](llm-inference/sglang/source-code.md)
- [llm-localization/ascend/pytorch/README.md](llm-localization/ascend/pytorch/README.md)
- [llm-localization/ascend/pytorch/llm-lora.py](llm-localization/ascend/pytorch/llm-lora.py)
- [llm-localization/modelscope/README.md](llm-localization/modelscope/README.md)

</details>



This page provides a comprehensive overview of large language model (LLM) families supported or referenced in the repository. It covers the different types of model architectures, details specific model families like LLaMA, ChatGLM, DeepSeek, Bloom, Baichuan, and Qwen, and includes information about their characteristics and implementations.

## Model Architecture Types

LLMs can be categorized into three main architectural types based on how they process and generate text.

```mermaid
graph TD
    subgraph "Model Architecture Types"
        EncoderOnly["Encoder-Only Models"]
        DecoderOnly["Decoder-Only Models"]
        EncoderDecoder["Encoder-Decoder Models"]
        
        EncoderOnly --> |"Examples"| BERT["BERT & RoBERTa"]
        DecoderOnly --> |"Examples"| GPT["GPT, LLaMA, Qwen,\nBaichuan, Bloom, DeepSeek"]
        EncoderDecoder --> |"Examples"| T5["T5, BART, GLM"]
    end

    subgraph "Primary Use Cases"
        Understanding["Text Understanding"]
        Generation["Text Generation"]
        Translation["Translation & Summarization"]
    end

    EncoderOnly --> Understanding
    DecoderOnly --> Generation
    EncoderDecoder --> Translation
```

### Encoder-Only Models
These models focus on understanding input text by processing it bidirectionally.
- **Use cases**: Text classification, named entity recognition, sentiment analysis.
- **Examples**: BERT, RoBERTa.

### Decoder-Only Models
These models are designed primarily for text generation by predicting the next token. Most modern LLMs (LLaMA, DeepSeek, Qwen) follow this architecture.
- **Use cases**: Text generation, chatbots, creative writing.
- **Examples**: GPT series, LLaMA, Qwen, Baichuan, Bloom, DeepSeek.

### Encoder-Decoder Models
These models combine both architectures, using an encoder to understand input and a decoder to generate output.
- **Use cases**: Translation, summarization, question-answering.
- **Examples**: T5, BART, GLM.

Sources: [llm-algo/deepseek/README.md:5-24](), [llm-algo/qwen/README.md:33-40]()

## Major Model Families

### DeepSeek Family
DeepSeek represents a series of high-performance models known for architectural innovations like Multi-head Latent Attention (MLA) and Multi-Token Prediction (MTP).

| Model | Key Features | Sources |
| :--- | :--- | :--- |
| **DeepSeek-V2** | Multi-head Latent Attention (MLA), MoE architecture | [llm-algo/deepseek/DeepSeek-V2.md:5-10]() |
| **DeepSeek-V3** | Advanced MoE, Multi-Token Prediction (MTP) | [llm-algo/deepseek/README.md:5-6]() |
| **DeepSeek-R1** | Reasoning focus, trained via GRPO RL | [llm-algo/deepseek/README.md:11-19]() |
| **DeepSeekMath** | Specialized for mathematical reasoning (GRPO) | [llm-algo/deepseek/README.md:9]() |

**DeepSeek-R1** is specifically optimized for reasoning and supports various quantization formats including AWQ and FP4 [llm-algo/deepseek/DeepSeek-R1.md:11-16]().

### LLaMA Family
LLaMA (Large Language Model Meta AI) is the foundational family for many open-source developments.
- **LLaMA 3**: Includes architectural components like Rotary Positional Embeddings (RoPE), Grouped Query Attention (GQA), and specialized Feed Forward Networks (FFN) [llm-algo/llama/README.md:14-22]().

### Qwen Family
Developed by Alibaba Cloud, Qwen models (especially Qwen1.5 and Qwen2) are integrated into the Hugging Face `transformers` library [llm-algo/qwen/README.md:12-14]().
- **Qwen1.5**: Supports unified 32K context length across sizes (0.5B to 72B) [llm-algo/qwen/README.md:12-18]().
- **Fine-tuning**: Supports LoRA fine-tuning using `target_modules` such as `q_proj` and `v_proj` [llm-localization/ascend/pytorch/llm-lora.py:31-32]().

### Baichuan Family
Baichuan2 models utilize a specific `W_pack` layer in their attention implementation alongside standard projections like `o_proj`, `gate_proj`, and `up_proj` [llm-localization/ascend/pytorch/README.md:21-24]().

## Architectural Components and Implementation

The following diagram maps high-level architectural concepts to specific code entities and modules used during model adaptation and fine-tuning.

```mermaid
graph TD
    subgraph "Logical Architecture"
        Attn["Attention Mechanism"]
        MLP["Feed Forward Network"]
        Norm["Normalization"]
    end

    subgraph "Code Entities (transformers/peft)"
        QKV["W_pack / q_proj, k_proj, v_proj"]
        O["o_proj"]
        Gate["gate_proj / up_proj / down_proj"]
        RMS["RMSNorm"]
    end

    subgraph "Fine-Tuning (PEFT)"
        LoraCfg["LoraConfig"]
        TargetMods["target_modules"]
    end

    Attn --- QKV
    Attn --- O
    MLP --- Gate
    
    TargetMods --> |"References"| QKV
    TargetMods --> |"References"| Gate
    LoraCfg --> TargetMods
```

Sources: [llm-localization/ascend/pytorch/llm-lora.py:31-33](), [llm-localization/ascend/pytorch/README.md:24](), [llm-algo/llama/README.md:18-22]()

## Model Quantization and Deployment

Model families are often deployed in compressed formats to save VRAM and improve throughput.

### Quantization Methods
- **Post Training Quantization (PTQ)**: Includes methods like GPTQ, AWQ, and SmoothQuant [llm-compression/quantization/README.md:61-72]().
- **Quantization Aware Training (QAT)**: Applied during training or fine-tuning for better performance [llm-compression/quantization/README.md:52]().

### Hardware-Specific Deployment
The repository details the flow from model weights to hardware-accelerated inference.

```mermaid
sequenceDiagram
    participant Model as "Model Family (LLaMA/Qwen/DeepSeek)"
    participant Quant as "Quantization Tool (llm-compressor/AWQ)"
    participant Engine as "Inference Engine (vLLM/SGLang/MindIE)"
    participant HW as "Hardware (NVIDIA/Ascend NPU)"

    Model->>Quant: "FP16 Weights"
    Quant->>Engine: "INT4/INT8/FP8 Weights"
    Note over Engine: "PagedAttention / FlashAttention"
    Engine->>HW: "Kernel Execution"
```

Sources: [llm-compression/quantization/README.md:33-35](), [llm-algo/deepseek/DeepSeek-R1.md:25-33](), [llm-localization/ascend/pytorch/llm-lora.py:18-25]()

## Model Configuration Summary

| Family | Notable Config / Modules | Framework Integration |
| :--- | :--- | :--- |
| **Baichuan2** | `W_pack`, `modeling_baichuan.py` | [llm-algo/baichuan2/baichuan.md:3]() |
| **Qwen2** | `modeling_qwen2.py` | [llm-algo/qwen/README.md:33]() |
| **DeepSeek** | `MLA`, `MTP`, `GRPO` | [llm-algo/deepseek/README.md:9-24]() |
| **LLaMA3** | `GQA`, `RoPE`, `FFN` | [llm-algo/llama/README.md:19-22]() |

Sources: [llm-algo/baichuan2/baichuan.md:3](), [llm-algo/qwen/README.md:33](), [llm-algo/llama/README.md:19-22](), [llm-algo/deepseek/README.md:9-24]()

---

# Page: Alignment Techniques

# Alignment Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/llm-base/rlhf/README.md](docs/llm-base/rlhf/README.md)
- [llm-algo/deepseek/DeepSeek-R1.md](llm-algo/deepseek/DeepSeek-R1.md)
- [llm-algo/deepseek/README.md](llm-algo/deepseek/README.md)
- [llm-alignment/DPO.md](llm-alignment/DPO.md)
- [llm-alignment/README.md](llm-alignment/README.md)
- [llm-alignment/RLHF.md](llm-alignment/RLHF.md)
- [llm-compression/quantization/README.md](llm-compression/quantization/README.md)
- [llm-inference/GuidedGeneration.md](llm-inference/GuidedGeneration.md)
- [llm-inference/sglang/source-code.md](llm-inference/sglang/source-code.md)

</details>



This page covers the techniques and methodologies used for aligning Large Language Models (LLMs) with human preferences and values. Model alignment is a critical process that transforms raw, pre-trained LLMs into safe, helpful, and honest systems that better serve human needs and adhere to ethical guidelines.

For information about training systems in general, see [Training Systems](#2), and for parameter-efficient fine-tuning techniques, see [Parameter-Efficient Fine-Tuning](#2.2).

## What is Alignment?

Alignment refers to the process of making LLMs better align with human values, intentions, and preferences. Pre-trained LLMs can generate factually incorrect, harmful, biased, or irrelevant content. Alignment techniques help address these issues by fine-tuning models based on human feedback to produce outputs that are more helpful, harmless, and honest (the "HHH" alignment goals).

```mermaid
flowchart LR
    A["Pre-trained LLM"] --> B["Supervised Fine-Tuning (SFT)"]
    B --> C["Alignment Process"]
    C --> D["Aligned LLM"]
    
    subgraph "Goals"
        E["Helpful"]
        F["Harmless"]
        G["Honest"]
    end
    
    D --> E
    D --> F
    D --> G
```

Sources: [llm-alignment/README.md:4-18]()

## Alignment Pipeline

Alignment typically follows a multi-stage process that begins after initial pre-training of an LLM. The standard pipeline includes:

1. **Supervised Fine-Tuning (SFT)**: Training the model on human-written demonstrations.
2. **Human Preference Data Collection**: Gathering comparisons between different responses (Chosen vs Rejected).
3. **Alignment Optimization**: Using techniques such as RLHF, DPO, or ORPO to align the model.

```mermaid
flowchart TB
    A["Pre-trained LLM"] --> B["Supervised Fine-Tuning (SFT)"]
    B --> C["Human Preference Data Collection"]
    C --> D["Preference Dataset<br>(Chosen vs Rejected Responses)"]
    D --> E["Alignment Optimization<br>(RLHF, DPO, ORPO, GRPO)"]
    E --> F["Aligned LLM"]
```

Sources: [llm-alignment/RLHF.md:15-18](), [llm-alignment/DPO.md:1-28]()

## Reinforcement Learning from Human Feedback (RLHF)

RLHF is a powerful alignment technique that uses reinforcement learning to optimize language models based on human feedback. It was popularized by systems like InstructGPT and ChatGPT.

### RLHF Process

```mermaid
flowchart TB
    A["SFT Model"] --> B["Policy Model (πθ)<br>To Be Optimized"]
    A --> C["Reference Model (πref)<br>Frozen SFT Model"]
    D["Human Preferences<br>(Chosen vs Rejected Responses)"] --> E["Train Reward Model (RM)"]
    
    subgraph "PPO Training Loop"
        B --> F["Generate Responses"]
        F --> G["Calculate Rewards<br>Using Reward Model"]
        G --> H["Calculate PPO Objective<br>R(x,y) - β·KL(πθ||πref)"]
        H --> I["Update Policy Model"]
        I --> B
    end
    
    C --> H
    E --> G
    I --> J["Final Aligned Model"]
```

### Key Components of RLHF

1. **Reward Model (RM) Training**: 
   - Train a reward model on human preference data [llm-alignment/RLHF.md:17-18]().
   - Requires approximately 50k reward labels for the RM to be effective [llm-alignment/RLHF.md:17-17]().
   - Baichuan2 uses a three-layer classification system (6 primary, 30 secondary, 200+ tertiary categories) to ensure prompt and response diversity [docs/llm-base/rlhf/README.md:13-24]().

2. **Proximal Policy Optimization (PPO)**:
   - Uses the RM to provide feedback to the policy model [llm-alignment/DPO.md:15-16]().
   - A frozen **Reference Model** is used to ensure output diversity and prevent the model from deviating too far from the original distribution (KL penalty) [llm-alignment/DPO.md:17-18]().

### Challenges with RLHF
- **Data Quality**: High-quality answers usually require professional annotators rather than crowdsourced users [llm-alignment/RLHF.md:16-16]().
- **Complexity**: Managing dynamic components like the RM, reference model, and policy model simultaneously is difficult [llm-alignment/DPO.md:4-4]().

Sources: [llm-alignment/RLHF.md:10-18](), [llm-alignment/DPO.md:4-18](), [docs/llm-base/rlhf/README.md:10-29]()

## Direct Preference Optimization (DPO)

DPO simplifies alignment by converting the RLHF objective into a binary cross-entropy loss that can be optimized directly on preference data without a reward model [llm-alignment/DPO.md:8-8]().

### DPO Logic
DPO leverages an analytical mapping from the reward function to the optimal RL policy [llm-alignment/DPO.md:21-22](). This allows the model to optimize the objective using only the **Reference Model** and the **Policy Model** [llm-alignment/DPO.md:23-24]().

```mermaid
graph TD
    subgraph "DPO Space"
        P["Policy Model πθ"]
        R["Reference Model πref"]
        D["Preference Dataset (yw, yl)"]
    end
    
    D --> L["Binary Cross-Entropy Loss"]
    P --> L
    R --> L
    L --> U["Update πθ"]
```

Sources: [llm-alignment/DPO.md:1-28](), [llm-alignment/README.md:8-9]()

## Group Relative Policy Optimization (GRPO)

GRPO is an alignment technique introduced by DeepSeek (specifically in DeepSeekMath and DeepSeek-R1) to incentivize reasoning capabilities without the need for a separate value function model, which is typically required in PPO [llm-algo/deepseek/README.md:9-11]().

- **Context**: Used in DeepSeek-R1 to enhance reasoning via reinforcement learning [llm-algo/deepseek/README.md:11-11]().
- **Efficiency**: It reduces the computational overhead of RLHF by calculating rewards relative to a group of generated outputs rather than an absolute reward model score.

Sources: [llm-algo/deepseek/README.md:9-11]()

## Monolithic Preference Optimization (ORPO)

ORPO (Monolithic Preference Optimization without Reference Model) eliminates the need for a reference model during the preference optimization phase [llm-alignment/README.md:14-17]().

- **Monolithic Design**: Combines SFT and preference alignment into a single objective [llm-alignment/README.md:15-15]().
- **Resource Efficiency**: By removing the reference model, it significantly reduces the VRAM requirements during training.

Sources: [llm-alignment/README.md:14-17]()

## Comparison of Alignment Techniques

| Technique | Requires Reward Model | Requires Reference Model | Optimization Method | Key Advantage |
| :--- | :--- | :--- | :--- | :--- |
| **RLHF (PPO)** | Yes | Yes | Reinforcement Learning | High control over rewards |
| **DPO** | No | Yes | Binary Cross-Entropy | Simplified pipeline, no RL |
| **GRPO** | No (Group-based) | Yes | Group Relative RL | Efficient for reasoning |
| **ORPO** | No | No | Monolithic Loss | Lowest memory footprint |

## Guided Generation

Guided Generation is a technique used during inference to ensure aligned models follow specific structural constraints (e.g., JSON, Regex) [llm-inference/GuidedGeneration.md:11-21](). This is often implemented in frameworks like **vLLM** and **Outlines** to maintain the "Honest" and "Helpful" pillars of alignment by preventing formatting errors [llm-inference/GuidedGeneration.md:3-15]().

Sources: [llm-inference/GuidedGeneration.md:3-27]()

## Implementation: DeepSeek-R1 Case Study

DeepSeek-R1 demonstrates a hybrid alignment strategy involving GRPO and distillation [llm-algo/deepseek/DeepSeek-R1.md:11-22]().

1. **Training**: Uses GRPO to incentivize reasoning [llm-algo/deepseek/README.md:11-11]().
2. **Distillation**: High-performance reasoning capabilities are distilled into smaller models like Qwen-32B [llm-algo/deepseek/DeepSeek-R1.md:22-22]().
3. **Quantization**: Aligned models are often deployed using **AWQ** or **FP4** to maintain performance while reducing size [llm-algo/deepseek/DeepSeek-R1.md:13-15]().

Sources: [llm-algo/deepseek/README.md:11-19](), [llm-algo/deepseek/DeepSeek-R1.md:11-22]()

---

# Page: Applications

# Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-framework/jax/README.md](ai-framework/jax/README.md)
- [llm-application/.DS_Store](llm-application/.DS_Store)
- [llm-application/agent/OpenClaw.md](llm-application/agent/OpenClaw.md)
- [llm-application/agent/OpenCode/README.md](llm-application/agent/OpenCode/README.md)
- [llm-application/langchain/.DS_Store](llm-application/langchain/.DS_Store)
- [llm-application/langchain/README.md](llm-application/langchain/README.md)
- [llm-application/langchain/serve.py](llm-application/langchain/serve.py)
- [llm-application/langchain/tutorials/client.py](llm-application/langchain/tutorials/client.py)
- [llm-application/langchain/tutorials/serve.py](llm-application/langchain/tutorials/serve.py)
- [llm-application/rag/embedding.md](llm-application/rag/embedding.md)
- [llm-compression/quantization/kv-cache-quant.md](llm-compression/quantization/kv-cache-quant.md)
- [llm-inference/xinference/README.md](llm-inference/xinference/README.md)
- [llm-localization/tianshuzhixin/README.md](llm-localization/tianshuzhixin/README.md)
- [llm-localization/tianshuzhixin/ixsmi.md](llm-localization/tianshuzhixin/ixsmi.md)
- [llm-maas/OpenAI-ChatGPT.md](llm-maas/OpenAI-ChatGPT.md)
- [llm-optimizer/kv-cache.md](llm-optimizer/kv-cache.md)

</details>



## Purpose and Scope

This document provides a high-level overview of Large Language Model (LLM) application patterns and integration strategies implemented in the `llm-action` repository. It showcases how foundational models are transformed into functional products through Retrieval-Augmented Generation (RAG), agentic workflows, and API orchestration.

For detailed technical implementations, refer to the following child pages:
- **[RAG and Embeddings](#9.1)**: Covers vector databases, embedding models, and retrieval strategies.
- **[Agent Frameworks and API Integration](#9.2)**: Covers autonomous agents (OpenClaw, OpenCode), LangChain serving, and production API gateways.

## LLM Application Ecosystem

The repository bridges the gap between raw model inference and end-user applications. The following diagram maps the high-level application patterns to specific code entities and external services.

### Application Integration Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Input"]
        SystemPrompt["System Instructions"]
    end

    subgraph "Application Logic (Code Entity Space)"
        direction TB
        FastAPI["FastAPI App [llm-application/langchain/serve.py]"]
        Chain["LangChain Chain [llm-application/langchain/serve.py:22]"]
        Remote["RemoteRunnable [llm-application/langchain/tutorials/client.py:4]"]
    end

    subgraph "Integration Patterns"
        RAG["RAG Pipeline [llm-application/rag/embedding.md]"]
        Agent["Agents [llm-application/agent/OpenClaw.md]"]
        MaaS["Model-as-a-Service [llm-maas/OpenAI-ChatGPT.md]"]
    end

    UserQuery --> FastAPI
    SystemPrompt --> FastAPI
    FastAPI --> Chain
    Chain --> RAG
    Chain --> Agent
    Chain --> MaaS
    Remote --> FastAPI
```
Sources: [llm-application/langchain/serve.py](), [llm-application/langchain/tutorials/client.py](), [llm-application/agent/OpenClaw.md](), [llm-maas/OpenAI-ChatGPT.md]()

## Retrieval-Augmented Generation (RAG)

RAG is a primary application pattern used to provide LLMs with proprietary or real-time data. The core of this pattern is the **Text Embedding**, which converts text into fixed-dimensional vectors to preserve semantic information [llm-application/rag/embedding.md:2-4]().

### Embedding Generation Patterns
The repository explores several methods for extracting embeddings from Transformer-Encoder architectures:
*   **CLS Token**: Using the `[CLS]` vector directly [llm-application/rag/embedding.md:13]().
*   **Pooling**: Applying `mean pooling` or `max pooling` across all token representations [llm-application/rag/embedding.md:15]().
*   **MLP Transformation**: Processing pooled vectors through an MLP layer for task-specific refinement [llm-application/rag/embedding.md:16]().

For details on vector database integration (FAISS, Chroma) and hybrid retrieval, see **[RAG and Embeddings](#9.1)**.

Sources: [llm-application/rag/embedding.md]()

## Agent Frameworks and Orchestration

Beyond simple request-response cycles, the repository includes frameworks for building autonomous agents that can execute code and use tools.

*   **OpenClaw**: A framework for building LLM agents [llm-application/agent/OpenClaw.md:8]().
*   **OpenCode**: Specialized agents for code generation and execution tasks [llm-application/agent/OpenCode/README.md]().
*   **LangChain / LangServe**: The repository demonstrates serving LangChain chains using `FastAPI` [llm-application/langchain/serve.py:25-29]() and exposing them via `add_routes` [llm-application/langchain/serve.py:32-36]().

### LangChain Service Implementation
The implementation in `llm-application/langchain/serve.py` follows a standard pipeline:
1.  **Prompt Construction**: `ChatPromptTemplate` defines the persona [llm-application/langchain/serve.py:10-13]().
2.  **Chain Definition**: Using the pipe operator `|` to link the model and output parser [llm-application/langchain/serve.py:22]().
3.  **Deployment**: Exposing the chain at the `/chain` endpoint [llm-application/langchain/serve.py:35]().

For details on agentic loops and production-grade API gateways like Higress, see **[Agent Frameworks and API Integration](#9.2)**.

Sources: [llm-application/langchain/serve.py](), [llm-application/agent/OpenClaw.md]()

## Model-as-a-Service (MaaS) Integration

For applications relying on commercial providers, the repository provides reference implementations for OpenAI-compatible APIs.

### API Request Patterns
The repository demonstrates two primary interaction styles:
*   **Completions**: Legacy instruction-based generation [llm-maas/OpenAI-ChatGPT.md:21-29]().
*   **Chat Completions**: Modern role-based (system, user, assistant) interactions [llm-maas/OpenAI-ChatGPT.md:37-52]().

```mermaid
sequenceDiagram
    participant App as "Client Application"
    participant API as "OpenAI API [/v1/chat/completions]"
    participant Model as "GPT-3.5-Turbo"

    App->>API: POST { model, messages: [{role: "system", content: "..."}] }
    API->>Model: Token Generation
    Model-->>API: Completion Tokens
    API-->>App: JSON Response [llm-maas/OpenAI-ChatGPT.md:37]
```

Sources: [llm-maas/OpenAI-ChatGPT.md]()

## Summary Table of Application Components

| Category | Key Code Entities / Tools | File Reference |
| :--- | :--- | :--- |
| **Orchestration** | `ChatPromptTemplate`, `add_routes`, `RemoteRunnable` | [llm-application/langchain/serve.py](), [llm-application/langchain/tutorials/client.py]() |
| **Agents** | `OpenClaw`, `OpenCode` | [llm-application/agent/OpenClaw.md](), [llm-application/agent/OpenCode/README.md]() |
| **Retrieval** | `mean pooling`, `CLS token`, `Text embedding` | [llm-application/rag/embedding.md]() |
| **External APIs** | `/v1/chat/completions`, `gpt-3.5-turbo` | [llm-maas/OpenAI-ChatGPT.md]() |

For further exploration of how these applications are optimized for performance, see [Inference Systems](#3).

---

# Page: RAG and Embeddings

# RAG and Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-framework/jax/README.md](ai-framework/jax/README.md)
- [llm-application/.DS_Store](llm-application/.DS_Store)
- [llm-application/langchain/.DS_Store](llm-application/langchain/.DS_Store)
- [llm-application/langchain/README.md](llm-application/langchain/README.md)
- [llm-application/langchain/serve.py](llm-application/langchain/serve.py)
- [llm-application/langchain/tutorials/client.py](llm-application/langchain/tutorials/client.py)
- [llm-application/langchain/tutorials/serve.py](llm-application/langchain/tutorials/serve.py)
- [llm-application/rag/embedding.md](llm-application/rag/embedding.md)
- [llm-compression/quantization/kv-cache-quant.md](llm-compression/quantization/kv-cache-quant.md)
- [llm-inference/xinference/README.md](llm-inference/xinference/README.md)
- [llm-localization/tianshuzhixin/README.md](llm-localization/tianshuzhixin/README.md)
- [llm-localization/tianshuzhixin/ixsmi.md](llm-localization/tianshuzhixin/ixsmi.md)
- [llm-maas/OpenAI-ChatGPT.md](llm-maas/OpenAI-ChatGPT.md)
- [llm-optimizer/kv-cache.md](llm-optimizer/kv-cache.md)

</details>



Retrieval-Augmented Generation (RAG) is a technique that enhances Large Language Model (LLM) outputs by integrating external, authoritative knowledge bases before generating a response. This section details the implementation of RAG pipelines, the selection of embedding models, and the integration of vector databases within the LLM Action ecosystem.

## RAG Architecture and Data Flow

The RAG process bridges the gap between the LLM's static training data and dynamic or private external data. In this repository, LangChain and LangServe are utilized to construct and deploy these pipelines [llm-application/langchain/serve.py:1-36]().

### Technical Data Flow

1.  **Ingestion Phase**: Documents are partitioned, converted into vectors via an embedding model, and stored in a vector database.
2.  **Retrieval Phase**: A user query is embedded using the same model. The system performs a similarity search in the vector database (e.g., FAISS, Chroma).
3.  **Generation Phase**: The retrieved context is combined with the user query into a `ChatPromptTemplate` [llm-application/langchain/serve.py:10-13]() and passed to the LLM (e.g., `ChatOpenAI`) [llm-application/langchain/serve.py:16]().

### System-to-Code Entity Mapping

The following diagram illustrates how natural language requests transition into code-level execution within a LangChain-based RAG server.

**RAG Service Execution Flow**
```mermaid
graph TD
    User["User Query (Natural Language)"] --> Client["RemoteRunnable (client.py)"]
    Client --> API["FastAPI /chain endpoint (serve.py)"]
    
    subgraph "Code Entity Space"
        API --> Chain["RunnableChain (pipe operator '|')"]
        Chain --> Prompt["ChatPromptTemplate (system_template)"]
        Prompt --> Model["ChatOpenAI (model)"]
        Model --> Parser["StrOutputParser (parser)"]
    end
    
    Parser --> Output["Natural Language Response"]
```
Sources: [llm-application/langchain/serve.py:1-36](), [llm-application/langchain/tutorials/client.py:1-7]()

## Text Embeddings

Text embedding transforms text into fixed-dimensional vector representations. Unlike word embeddings (token-based), text embeddings represent entire sentences or documents as single units [llm-application/rag/embedding.md:2]().

### Embedding Extraction Techniques
The repository covers multiple methods for extracting embeddings from Transformer-Encoder architectures [llm-application/rag/embedding.md:10-16]():

| Method | Description |
| :--- | :--- |
| **CLS Token** | Using the vector at the `[CLS]` position of the final layer. |
| **CLS + MLP** | Passing the `[CLS]` vector through an additional Multi-Layer Perceptron. |
| **Pooling** | Applying `mean pooling` or `max pooling` across all final layer position vectors. |
| **Pooling + MLP** | Combining global pooling with an MLP transformation for refined semantics. |

### Evaluation Tasks
The quality of an embedding model is determined by its performance across various downstream tasks [llm-application/rag/embedding.md:7]():
*   **Retrieval**: Finding relevant documents for a query.
*   **Reranking**: Refining the order of retrieved results.
*   **STS**: Semantic Textual Similarity.
*   **Clustering & Classification**: Grouping or labeling text based on vector proximity.

Sources: [llm-application/rag/embedding.md:2-17]()

## Implementation with LangChain and LangServe

The codebase demonstrates the deployment of RAG components using `FastAPI` and `langserve` [llm-application/langchain/serve.py:2-6]().

### Server Configuration
A standard inference chain is constructed using the pipe operator (`|`) to link the prompt, model, and output parser [llm-application/langchain/serve.py:22](). This chain is then exposed via `add_routes` [llm-application/langchain/serve.py:32-36]().

**Entity Association Diagram**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["'Translate hi to Italian'"]
    end

    subgraph "Code Entity Space"
        Input --> RT["RemoteRunnable.invoke()"]
        RT -.-> AR["add_routes(path='/chain')"]
        AR --> C["chain = prompt_template | model | parser"]
        C --> SM["system_template = 'Translate the following into {language}:'"]
    end
```
Sources: [llm-application/langchain/serve.py:8-36](), [llm-application/langchain/tutorials/client.py:4-6]()

## Advanced RAG Patterns

While basic RAG relies on simple vector similarity, advanced patterns improve accuracy in complex scenarios:

1.  **Dense Retrieval**: Utilizing high-dimensional vectors to capture semantic nuances that keyword-based (sparse) retrieval might miss.
2.  **Hybrid Retrieval**: Combining dense vector search with traditional sparse search (like BM25) to balance semantic understanding and exact keyword matching.
3.  **Self-RAG**: An architecture where the model critiques its own retrieved context and generation for relevance and supported facts.
4.  **HyDE (Hypothetical Document Embeddings)**: The LLM generates a hypothetical answer to a query, which is then used as the embedding source for retrieval, often improving hits in the vector space.

## Integration with Vector Databases

Vector databases serve as the storage and indexing layer for embeddings.
*   **FAISS**: Optimized for efficient similarity search and clustering of dense vectors.
*   **Chroma**: An open-source embedding database designed for AI application development.

The integration typically involves using a `VectorStoreRetriever` within the LangChain pipeline to dynamically inject context into the `ChatPromptTemplate` before the call to the LLM [llm-application/langchain/serve.py:10-22]().

Sources: [llm-application/langchain/serve.py:1-36](), [llm-application/rag/embedding.md:2-7]()

---

# Page: Agent Frameworks and API Integration

# Agent Frameworks and API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-framework/jax/README.md](ai-framework/jax/README.md)
- [llm-application/.DS_Store](llm-application/.DS_Store)
- [llm-application/agent/OpenClaw.md](llm-application/agent/OpenClaw.md)
- [llm-application/agent/OpenCode/README.md](llm-application/agent/OpenCode/README.md)
- [llm-application/langchain/.DS_Store](llm-application/langchain/.DS_Store)
- [llm-application/langchain/README.md](llm-application/langchain/README.md)
- [llm-application/langchain/serve.py](llm-application/langchain/serve.py)
- [llm-application/langchain/tutorials/client.py](llm-application/langchain/tutorials/client.py)
- [llm-application/langchain/tutorials/serve.py](llm-application/langchain/tutorials/serve.py)
- [llm-application/rag/embedding.md](llm-application/rag/embedding.md)
- [llm-compression/quantization/kv-cache-quant.md](llm-compression/quantization/kv-cache-quant.md)
- [llm-inference/xinference/README.md](llm-inference/xinference/README.md)
- [llm-localization/tianshuzhixin/README.md](llm-localization/tianshuzhixin/README.md)
- [llm-localization/tianshuzhixin/ixsmi.md](llm-localization/tianshuzhixin/ixsmi.md)
- [llm-maas/OpenAI-ChatGPT.md](llm-maas/OpenAI-ChatGPT.md)
- [llm-optimizer/kv-cache.md](llm-optimizer/kv-cache.md)

</details>



This page covers the architectural patterns and implementation details for deploying LLM-powered agents and integrating them into production environments. It focuses on agentic frameworks, the standardization of API gateways, and the serving pipelines required for complex LLM applications.

## 1. Agent Frameworks

Agent frameworks provide the high-level orchestration logic required for LLMs to use tools, reason through multi-step tasks, and maintain state across interactions.

### 1.1 OpenClaw and OpenCode
The repository tracks emerging agentic frameworks designed for autonomous task execution:
*   **OpenClaw**: An open-source framework focused on building resilient agents with tool-calling capabilities [llm-application/agent/OpenClaw.md:8-8]().
*   **OpenCode**: A specialized framework or initiative targeting code generation and execution agents [llm-application/agent/OpenCode/README.md:1-8]().

### 1.2 LangChain Serving Patterns
LangChain is utilized for defining `Runnable` chains that combine prompt templates, model interfaces, and output parsers. Production deployment of these chains is achieved via **LangServe**, which wraps the logic into a FastAPI application.

**Implementation Flow:**
1.  **Prompt Construction**: Defining `ChatPromptTemplate` with system and user roles [llm-application/langchain/serve.py:9-13]().
2.  **Model Initialization**: Using `ChatOpenAI` as the primary interface [llm-application/langchain/serve.py:16-16]().
3.  **Output Parsing**: Implementing `StrOutputParser` to handle model responses [llm-application/langchain/serve.py:19-19]().
4.  **Chain Orchestration**: Using the pipe operator (`|`) to create a `Runnable` sequence [llm-application/langchain/serve.py:22-22]().
5.  **API Exposure**: Using `add_routes` to mount the chain onto a FastAPI instance [llm-application/langchain/serve.py:32-36]().

### LangChain Execution Pipeline
This diagram bridges the natural language intent to the code entities that process it.

| Component | Code Entity | File Path |
| :--- | :--- | :--- |
| **Input Template** | `ChatPromptTemplate` | [llm-application/langchain/serve.py:10]() |
| **Inference Engine** | `ChatOpenAI` | [llm-application/langchain/serve.py:16]() |
| **Post-Processor** | `StrOutputParser` | [llm-application/langchain/serve.py:19]() |
| **API Router** | `add_routes` | [llm-application/langchain/serve.py:32]() |

**Sources:** [llm-application/langchain/serve.py:1-41](), [llm-application/langchain/tutorials/serve.py:1-41]()

## 2. API Integration and Gateways

Production LLM deployments often require a unified entry point to manage multiple model providers (MaaS) and internal inference services.

### 2.1 OpenAI-Compatible API Gateway
The repository demonstrates standard integration with the OpenAI API specification, which serves as the de-facto standard for agent-to-model communication.

*   **Chat Completions**: Agents interact with the `/v1/chat/completions` endpoint using structured messages (system, user, assistant) [llm-maas/OpenAI-ChatGPT.md:37-54]().
*   **Legacy Completions**: Support for the `/v1/completions` endpoint for instruct-based models [llm-maas/OpenAI-ChatGPT.md:21-31]().

### 2.2 Client-Server Interaction (LangServe)
Remote agents or clients can consume deployed chains using the `RemoteRunnable` class, which abstracts the HTTP communication layer.

**Data Flow Diagram: Agent Client to LangChain Server**

```mermaid
graph TD
    subgraph "Client Space"
        A["RemoteRunnable.invoke()"] -->|"POST /chain/invoke"| B["JSON Payload"]
    end

    subgraph "Server Space (FastAPI)"
        B --> C["add_routes() Handler"]
        C --> D["ChatPromptTemplate"]
        D --> E["ChatOpenAI Model"]
        E --> F["StrOutputParser"]
        F --> G["HTTP Response"]
    end
    
    G -->|"Return Result"| A
```
**Sources:** [llm-application/langchain/tutorials/client.py:1-7](), [llm-application/langchain/serve.py:25-36]()

## 3. Pre/Post-Processing Pipelines

Production deployments require sophisticated pipelines to transform raw data into agent-consumable formats and vice-versa.

### 3.1 Embedding Pipelines
Text embeddings are used by agents for retrieval tasks. The repository identifies four primary methods for extracting these from Transformer-Encoder models:
*   **Direct CLS**: Using the `[CLS]` token's final layer vector [llm-application/rag/embedding.md:13-13]().
*   **CLS + MLP**: Passing the `[CLS]` vector through an additional MLP layer [llm-application/rag/embedding.md:14-14]().
*   **Pooling**: Applying `mean pooling` or `max pooling` across all position vectors [llm-application/rag/embedding.md:15-15]().
*   **Pooling + MLP**: Combining pooling results with an MLP transformation [llm-application/rag/embedding.md:16-16]().

### 3.2 Gateway Integration (Higress/One-API)
While the code snippets focus on direct FastAPI implementation, the framework is designed to integrate with gateways like **Higress** or **one-api** to provide:
1.  **Load Balancing**: Distributing requests across multiple vLLM or Xinference backends.
2.  **Protocol Translation**: Converting between various model provider formats and the OpenAI standard.
3.  **Observability**: Monitoring token usage and latency.

**Sources:** [llm-application/rag/embedding.md:2-16](), [llm-application/langchain/serve.py:25-29]()

## 4. Hardware Monitoring for Agents
In production environments, agents must be aware of the underlying hardware health to prevent failures during long-running reasoning tasks.

*   **NVIDIA Monitoring**: Utilizing `nvidia-smi` for GPU metrics.
*   **Tianshuzhixin Monitoring**: Utilizing the `ixsmi` tool to query used memory and topology [llm-localization/tianshuzhixin/ixsmi.md:5-15]().

**Sources:** [llm-localization/tianshuzhixin/ixsmi.md:1-22]()

---

# Page: DevOps and Infrastructure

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

# Page: LLMOps and Kubernetes

# LLMOps and Kubernetes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-framework/dlrover.md](ai-framework/dlrover.md)
- [ai-framework/huggingface-transformers/API.md](ai-framework/huggingface-transformers/API.md)
- [docs/flash-attention/FlashAttention.md](docs/flash-attention/FlashAttention.md)
- [faq/FAQ.md](faq/FAQ.md)
- [llmops/kubernetes.md](llmops/kubernetes.md)
- [llmops/tq-llm/train/README.md](llmops/tq-llm/train/README.md)
- [llmops/tq-llm/train/bootstrap-llm.sh](llmops/tq-llm/train/bootstrap-llm.sh)
- [paper/training/GaLore.md](paper/training/GaLore.md)

</details>



This page details the infrastructure and operational patterns for deploying and training Large Language Models (LLMs) within Kubernetes environments. It covers storage connectivity via S3, multi-architecture cluster considerations, and the automated training bootstrap pipeline provided by `tq-llm`.

## 1. Kubernetes-Based LLM Infrastructure

Deploying LLMs on Kubernetes requires specialized configurations to handle high-performance computing requirements, particularly regarding shared memory and GPU memory management.

### Shared Memory and Resource Management
Standard Kubernetes pods often have limited `/dev/shm` (shared memory), which can lead to `RuntimeError: DataLoader worker is killed by signal: Killed` during heavy data loading [faq/FAQ.md:93-99](). This is typically resolved by mounting an `emptyDir` volume with a `Medium: Memory` type to increase the shared memory size [llmops/kubernetes.md:5-7]().

### GPU Memory Fragmentation
To manage memory fragmentation in distributed training, the `PYTORCH_CUDA_ALLOC_CONF` environment variable is used. Setting `max_split_size_mb:512` prevents the native allocator from splitting blocks larger than the specified size, which helps in scenarios where training fails due to "out of memory" despite having inactive split blocks [llmops/kubernetes.md:14-23]().

### Sources:
- [faq/FAQ.md:93-120]()
- [llmops/kubernetes.md:5-25]()

---

## 2. The tq-llm Training Bootstrap Pipeline

The `tq-llm` pipeline provides an automated entry point for LLM fine-tuning within containerized environments. It abstracts the complexities of data fetching, environment setup, and multi-node execution.

### Data Flow and Storage Connectivity
The pipeline relies on S3-compatible storage for models, datasets, and checkpoints. The `bootstrap-llm.sh` script acts as the primary orchestrator [llmops/tq-llm/train/bootstrap-llm.sh:1-3]().

**Data Flow Architecture:**
1.  **Input:** S3 URIs for pre-trained models (`--pre_model_path`) and training data (`--train_dataset_path`) [llmops/tq-llm/train/bootstrap-llm.sh:15-20]().
2.  **Preprocessing:** The script invokes `data_prehandle.sh` to download assets from S3 to the local `/workspace/temp` directory [llmops/tq-llm/train/bootstrap-llm.sh:150-153]().
3.  **Execution:** Based on the `--sft_type` (e.g., `full` or `lora`), it triggers specific sub-scripts like `bootstrap-llm-full.sh` [llmops/tq-llm/train/bootstrap-llm.sh:163-184]().
4.  **Output:** Final model weights and metrics are uploaded back to S3 [llmops/tq-llm/train/bootstrap-llm.sh:24-29]().

### Natural Language to Code Entity Mapping: Training Bootstrap

| Natural Language Concept | Code Entity / Parameter | File Reference |
| :--- | :--- | :--- |
| **SFT Type Selector** | `sft_type` | [llmops/tq-llm/train/bootstrap-llm.sh:12-14]() |
| **Conda Environment** | `conda_env` | [llmops/tq-llm/train/bootstrap-llm.sh:9-11]() |
| **Dataset Path** | `train_dataset_path` | [llmops/tq-llm/train/bootstrap-llm.sh:15-17]() |
| **Model Checkpoint** | `checkpoint_path` | [llmops/tq-llm/train/bootstrap-llm.sh:21-23]() |
| **Metric Logging** | `model_metrics_path` | [llmops/tq-llm/train/bootstrap-llm.sh:27-29]() |
| **Env Initialization** | `init_env.sh` | [llmops/tq-llm/train/bootstrap-llm.sh:138-138]() |

### Sources:
- [llmops/tq-llm/train/bootstrap-llm.sh:1-201]()
- [llmops/tq-llm/train/README.md:3-12]()

---

## 3. Multi-Architecture and Hardware Adaptation

Kubernetes clusters in LLMOps often span different hardware architectures (x86_64 vs. aarch64) and GPU generations (Ampere, Hopper).

### Architecture-Specific Binaries
The repository tracks specific wheel versions for different CUDA and PyTorch combinations to ensure compatibility across nodes. For example, specific PyTorch 2.0.1+cu118 wheels are used for x86_64 nodes [llmops/tq-llm/train/README.md:16-18]().

### GPU Generation Constraints
Hardware differences impact the choice of quantization and optimization kernels:
*   **H100/H800 (Hopper):** Currently lacks support for certain 8-bit implementations in `bitsandbytes` (specifically `cuBLASLt` formats used in `LLM.int8()`) [faq/FAQ.md:127-141]().
*   **RTX 4090:** Requires CUDA 11.8+ to support the `compute_89` architecture [faq/FAQ.md:58-85]().

### Deployment Patterns Diagram
The following diagram illustrates how the `bootstrap-llm.sh` script interacts with infrastructure components.

**Training Pipeline Execution Flow**
```mermaid
graph TD
    subgraph "Kubernetes Pod"
        START["bootstrap-llm.sh Entry"] --> ENV["init_env.sh (Conda/NVCC)"]
        ENV --> DATA["data_prehandle.sh (S3 Sync)"]
        DATA --> SELECTOR{sft_type?}
        
        SELECTOR -- "full" --> FULL["bootstrap-llm-full.sh"]
        SELECTOR -- "lora" --> LORA["bootstrap-llm-lora.sh"]
        
        FULL --> TRAIN["Distributed Training (GPU)"]
        LORA --> TRAIN
        
        TRAIN --> PROGRESS["progress.py (Metrics)"]
        PROGRESS --> SYNC["Upload to model_output_path"]
    end
    
    subgraph "External Storage"
        S3[("S3 Bucket")] -- "Download" --> DATA
        SYNC -- "Upload" --> S3
    end
```

### Sources:
- [llmops/tq-llm/train/bootstrap-llm.sh:130-184]()
- [faq/FAQ.md:125-155]()
- [llmops/tq-llm/train/README.md:16-19]()

---

## 4. Model Serving and Optimization

While training is handled by the bootstrap pipeline, serving requires integration with high-performance kernels like FlashAttention and specific model configurations.

### FlashAttention Integration
In Kubernetes-based serving, `FlashAttention` and `Flash-Decoding` are utilized to reduce memory footprint and increase throughput. Flash-Decoding can speed up long-sequence generation by up to 8x by parallelizing the loading of Key and Value tensors [docs/flash-attention/FlashAttention.md:35-41]().

### Configuration for Long Context
Serving platforms must handle `rope_scaling` configurations within the `TrainingArguments` or model config to support extended sequence lengths. Supported types include `linear`, `dynamic`, `yarn`, and `longrope` [ai-framework/huggingface-transformers/API.md:24-37]().

### Sources:
- [docs/flash-attention/FlashAttention.md:6-41]()
- [ai-framework/huggingface-transformers/API.md:6-37]()

---

## 5. Operational Troubleshooting (FAQ)

| Issue | Cause | Resolution |
| :--- | :--- | :--- |
| `NotImplementedError: Cannot copy out of meta tensor` | DeepSpeed weight initialization | Set `empty_init=False` in `AutoModel.from_pretrained` [faq/FAQ.md:37-45]() |
| `Unsupported gpu architecture 'compute_89'` | Incompatible CUDA compiler | Upgrade CUDA to 11.8+ for 4090/H800 [faq/FAQ.md:58-85]() |
| `element 0 of tensors does not require grad` | LoRA frozen weights | Call `model.enable_input_require_grads()` [faq/FAQ.md:158-168]() |
| `cublasLt ran into an error!` | H100 8-bit support | Hopper GPUs require specific kernels not yet in all `bitsandbytes` versions [faq/FAQ.md:127-141]() |

### Sources:
- [faq/FAQ.md:37-168]()

---

# Page: Profiling and Observability

# Profiling and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/llm-base/monitor.md](docs/llm-base/monitor.md)
- [llm-algo/deepseek/DeepSeek-V3.md](llm-algo/deepseek/DeepSeek-V3.md)
- [llm-compression/README.md](llm-compression/README.md)
- [llm-compression/llm-compressor/README.md](llm-compression/llm-compressor/README.md)
- [llm-optimizer/README.md](llm-optimizer/README.md)
- [llm-optimizer/SplitFuse.md](llm-optimizer/SplitFuse.md)
- [llm-tools/README.md](llm-tools/README.md)
- [llm-tools/base-profiler.py](llm-tools/base-profiler.py)
- [llm-tools/nsight.md](llm-tools/nsight.md)
- [llm-tools/nvtx.md](llm-tools/nvtx.md)
- [llm-tools/profiler-recipe.py](llm-tools/profiler-recipe.py)
- [llm-tools/tensorboard-profiler.py](llm-tools/tensorboard-profiler.py)

</details>



Profiling and observability are critical for identifying performance bottlenecks, memory leaks, and hardware underutilization in Large Language Model (LLM) training and inference workloads. This page covers the integration of system-level tools like NVIDIA Nsight, framework-specific profilers like PyTorch Profiler, and specialized LLM analysis tools.

## NVIDIA Hardware Monitoring and DCGM

NVIDIA Data Center GPU Manager (DCGM) is the foundation for monitoring GPU health and performance metrics in production environments. It provides telemetry that can be consumed by tools like Prometheus via the `dcgm-exporter` [docs/llm-base/monitor.md:78-83]().

### DCGM Deployment and Telemetry
DCGM can be deployed via Docker to isolate the monitoring environment. To collect profiling metrics, the container requires the `SYS_ADMIN` capability [docs/llm-base/monitor.md:94-101]().

| Component | Function | Port |
| :--- | :--- | :--- |
| `nv-hostengine` | The core service managing GPU telemetry [docs/llm-base/monitor.md:13-17](). | 5555 |
| `dcgmi` | Command-line interface for querying GPU status [docs/llm-base/monitor.md:103-103](). | N/A |
| `dcgm-exporter` | Exports metrics to Prometheus for dashboarding [docs/llm-base/monitor.md:80-82](). | 9400 |

**Sources:** [docs/llm-base/monitor.md:3-117]()

---

## System-Level Profiling Tools

### NVIDIA Nsight Systems
Nsight Systems provides a global view of system performance, including CPU-GPU interaction, memory copies, and I/O bottlenecks [llm-tools/README.md:54-56]().

*   **Python Backtrace:** Use `--python-backtrace=cuda` to correlate CUDA kernels with Python source code [llm-tools/README.md:57-58]().
*   **Usage:** It is commonly used to profile inference engines like vLLM and SGLang [llm-tools/README.md:10-16]().
*   **Command Example:** `nsys profile python demo.py` [llm-tools/README.md:107-107]().

### NVIDIA Nsight Compute
Nsight Compute is used for kernel-level optimization. It analyzes specific CUDA kernels to provide detailed hardware throughput and instruction-level bottleneck analysis [llm-tools/README.md:68-71]().

### NVIDIA Tools Extension (NVTX)
NVTX allows developers to instrument code with custom labels that appear in Nsight timelines. This is essential for identifying which LLM layer (e.g., Attention vs. MLP) is executing at a given time [llm-tools/README.md:76-78]().

**NVTX Instrumentation Methods:**
1.  **Decorators:** `@nvtx.annotate(message="my_func", color="blue")` [llm-tools/nvtx.md:11-14]().
2.  **Context Managers:** `with nvtx.annotate("for_loop", color="green"):` [llm-tools/README.md:99-104]().
3.  **Manual Ranges:** `nvtx.start_range()` and `nvtx.end_range()` for fine-grained control [llm-tools/nvtx.md:28-32]().

**Sources:** [llm-tools/README.md:45-108](), [llm-tools/nvtx.md:1-40](), [llm-tools/nsight.md:1-15]()

---

## PyTorch Profiling Ecosystem

PyTorch provides built-in profiling capabilities through the `torch.profiler` module, which can be visualized in TensorBoard.

### PyTorch Profiler Implementation
The profiler captures execution time and memory usage across CPU and GPU [llm-tools/profiler-recipe.py:5-17]().

**Data Flow in PyTorch Profiling:**
1.  **Initialization:** Define `activities` (CPU, CUDA) and `schedule` [llm-tools/profiler-recipe.py:69-75]().
2.  **Instrumentation:** Use `record_function` to label specific code blocks like `model_inference` [llm-tools/profiler-recipe.py:13-14]().
3.  **Step Notification:** Call `prof.step()` in training loops to mark batch boundaries [llm-tools/tensorboard-profiler.py:56-57]().

### TensorBoard Integration
The `torch_tb_profiler` plugin allows for visual analysis of the execution trace, memory consumption over time, and a "GPU Decoding" view [llm-tools/tensorboard-profiler.py:4-7]().

**Sources:** [llm-tools/profiler-recipe.py:1-142](), [llm-tools/tensorboard-profiler.py:1-61](), [llm-tools/base-profiler.py:3-41]()

---

## LLM-Specific Analysis Tools

Standard profilers often lack context regarding Transformer-specific metrics (e.g., KV cache memory, FLOPs per token). Specialized tools fill this gap.

| Tool | Purpose |
| :--- | :--- |
| **LLM-Viewer** | Visualizes LLM architectures and analyzes performance across different hardware [llm-tools/README.md:5-5](). |
| **llm-analysis** | Performs latency and memory analysis specifically for Transformer models [llm-tools/README.md:6-6](). |
| **llm_profiler** | Provides theoretical performance analysis and operator counts [llm-tools/README.md:7-7](). |

### Identifying Bottlenecks
1.  **Compute Bound:** High GPU utilization but low throughput; often requires kernel fusion (e.g., FlashAttention) [llm-optimizer/README.md:19-19]().
2.  **Memory Bound:** Frequent `aten::copy_` operations between CPU and GPU, often caused by improper data types or NumPy conversions [llm-tools/base-profiler.py:23-28]().
3.  **Communication Bound:** Significant time spent in `ncclAllReduce` during distributed training.

**Sources:** [llm-tools/README.md:5-16](), [llm-tools/base-profiler.py:23-28](), [llm-optimizer/README.md:18-21]()

---

## Architectural Mapping

The following diagrams illustrate how high-level profiling concepts map to specific code entities and data structures within the profiling stack.

### Profiling Instrumentation Mapping
This diagram shows how the user-facing `torch.profiler` and `nvtx` APIs interact with the underlying execution layers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Profile Model Inference"]
        B["Monitor Memory Usage"]
        C["Trace Custom Code Block"]
    end

    subgraph "Code Entity Space"
        D["torch.profiler.profile"]
        E["record_function('model_inference')"]
        F["nvtx.annotate(message='layer_1')"]
        G["prof.key_averages().table()"]
    end

    A --> D
    C --> E
    C --> F
    B --> G

    D -- "calls" --> E
    E -- "triggers" --> H["aten::* operators"]
    F -- "labels" --> I["Nsight Systems Timeline"]
```
**Sources:** [llm-tools/profiler-recipe.py:5-17](), [llm-tools/nvtx.md:8-14](), [llm-tools/base-profiler.py:15-17]()

### Inference Performance Observability
This diagram maps performance optimization strategies to the profiling tools used to validate them.

```mermaid
graph LR
    subgraph "System Entities"
        K["KV Cache"]
        S["Scheduler"]
        M["Model Weights"]
    end

    subgraph "Profiling & Analysis"
        T1["LLM-Viewer"]
        T2["llm-analysis"]
        T3["nsys profile"]
    end

    subgraph "Bottleneck Identification"
        B1["Memory Capacity"]
        B2["Scheduling Latency"]
        B3["Kernel Execution"]
    end

    K -- "Analyzed by" --> T1
    M -- "Analyzed by" --> T2
    S -- "Traced by" --> T3

    T1 -- "Detects" --> B1
    T2 -- "Detects" --> B1
    T3 -- "Detects" --> B2
    T3 -- "Detects" --> B3
```
**Sources:** [llm-tools/README.md:5-7](), [llm-tools/README.md:64-64](), [llm-optimizer/SplitFuse.md:10-17]()

---

# Page: AI Compiler and Frameworks

# 10.3 AI Compiler and Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-compiler/README.md](ai-compiler/README.md)
- [ai-compiler/Treebeard/10-TableI-1.png](ai-compiler/Treebeard/10-TableI-1.png)
- [ai-compiler/Treebeard/10-TableII-1.png](ai-compiler/Treebeard/10-TableII-1.png)
- [ai-compiler/Treebeard/9-Figure6-1.png](ai-compiler/Treebeard/9-Figure6-1.png)
- [ai-compiler/Treebeard/README.md](ai-compiler/Treebeard/README.md)
- [ai-compiler/treelit/README.md](ai-compiler/treelit/README.md)
- [ai-framework/huggingface-transformers/README.md](ai-framework/huggingface-transformers/README.md)
- [ai-framework/mxnet/README.md](ai-framework/mxnet/README.md)
- [ai-framework/mxnet/mnist.py](ai-framework/mxnet/mnist.py)
- [ai-framework/oneflow/README.md](ai-framework/oneflow/README.md)
- [ai-framework/oneflow/oneflow_mlp_mnist.py](ai-framework/oneflow/oneflow_mlp_mnist.py)
- [ai-framework/paddlepaddle/README.md](ai-framework/paddlepaddle/README.md)
- [ai-framework/paddlepaddle/reference.md](ai-framework/paddlepaddle/reference.md)
- [docs/llm-base/scenes/cv/paddle/README.md](docs/llm-base/scenes/cv/paddle/README.md)
- [docs/llm-base/scenes/cv/pytorch/README.md](docs/llm-base/scenes/cv/pytorch/README.md)
- [docs/llm-base/scenes/multi-modal/README.md](docs/llm-base/scenes/multi-modal/README.md)

</details>



This page provides a technical overview of the AI compiler stack and the deep learning frameworks that form the foundation of Large Language Model (LLM) development. It covers the transition from high-level computational graphs to hardware-specific machine code, detailing optimization strategies such as operator fusion and kernel generation, alongside the tools and frameworks used in modern AI systems.

## AI Compiler Concepts and Architecture

AI compilers bridge the gap between high-level deep learning frameworks and diverse hardware backends. The compilation process is generally divided into a Frontend (Graph-level) and a Backend (Operator/Kernel-level).

### Compiler Pipeline and Optimization Layers

The compilation process transforms a model through several levels of Intermediate Representation (IR) to optimize performance and memory footprint.

| Layer | Optimization Type | Key Techniques |
| :--- | :--- | :--- |
| **Frontend (Graph IR)** | Graph-level Optimization | Operator Fusion, Constant Folding, CSE, DCE, Layout Transform |
| **Backend (Operator IR)** | Kernel-level Optimization | Loop Tiling, Vectorization, Instruction Scheduling, Memory Alignment |
| **Memory Optimization** | Resource Management | Topology-based allocation, Tensor Swapping, Recomputation |

**Key Optimization Definitions:**
*   **Operator Fusion (Op Fusion):** Combines multiple vectorized operations into a single kernel to reduce kernel launch overhead and memory access [ai-compiler/README.md:129-135]().
*   **Constant Folding:** Pre-calculates expressions with constant inputs during compilation [ai-compiler/README.md:105-110]().
*   **Common Subexpression Elimination (CSE):** Identifies and removes redundant calculations by reusing results from identical input expressions [ai-compiler/README.md:98-100]().
*   **Dead Code Elimination (DCE):** Removes operations whose outputs are never used [ai-compiler/README.md:34-34]().

### Graph and Memory Data Flow

The following diagram illustrates how an AI compiler processes a computational graph into optimized hardware execution.

**Title: AI Compiler Optimization Flow**
```mermaid
graph TD
    subgraph "Frontend_Optimization"
        A["Framework_Graph (PyTorch/Paddle)"] --> B["Graph_IR"]
        B --> C["Algebraic_Simplification (ARM)"]
        C --> D["Operator_Fusion"]
        D --> E["Constant_Folding"]
    end

    subgraph "Memory_Management"
        E --> F["Topology_Sort (BFS/DFS)"]
        F --> G["Memory_Pool_Allocation"]
        G --> H["Tensor_Recomputation/Swap"]
    end

    subgraph "Backend_Codegen"
        H --> I["Scheduling_Tree_IR"]
        I --> J["Loop_Optimization"]
        J --> K["Hardware_Kernel (CUDA/HCCL)"]
    end
```
Sources: [ai-compiler/README.md:24-46](), [ai-compiler/README.md:171-186]()

## Deep Learning Frameworks

Frameworks provide the API for model definition and the runtime for execution. In the LLM ecosystem, they handle the abstraction of tensors and automatic differentiation.

### Primary Frameworks
*   **PyTorch:** The dominant framework for LLM research, supporting dynamic computation graphs. It integrates with tools like `bitsandbytes` for 8-bit quantization [ai-framework/huggingface-transformers/README.md:33-42]().
*   **PaddlePaddle:** Baidu's framework, featuring `PaddleNLP` for LLM tasks and `VisualDL` for training visualization [ai-framework/paddlepaddle/README.md:4-32]().
*   **OneFlow:** Focuses on distributed training performance and consistent SBP (Split, Broadcast, Partial-sum) abstractions [ai-framework/oneflow/README.md:3-12]().
*   **MXNet/Gluon:** Utilizes the Gluon API for flexible model definition and efficient deployment [ai-framework/mxnet/README.md:7-10]().

### Framework-to-Code Entity Mapping

This diagram bridges the framework abstractions to specific code entities used in the repository.

**Title: Framework API and Implementation Mapping**
```mermaid
graph LR
    subgraph "HuggingFace_Transformers"
        HF_M["AutoModelForCausalLM"] --- HF_C["GPTQConfig"]
        HF_M --- HF_B["BitsAndBytesConfig"]
    end

    subgraph "PaddlePaddle_Stack"
        PD_L["paddlenlp"] --- PD_V["visualdl"]
        PD_L --- PD_D["paddle.vision.datasets.mnist"]
    end

    subgraph "OneFlow_Stack"
        OF_I["oneflow.nn.Module"] --- OF_V["flowvision"]
    end

    HF_B -- "load_in_8bit=True" --> Q["Quantization_Logic"]
    PD_V -- "--logdir" --> M["Monitoring"]
```
Sources: [ai-framework/huggingface-transformers/README.md:17-54](), [ai-framework/paddlepaddle/README.md:12-31](), [ai-framework/oneflow/README.md:23-23](), [ai-framework/paddlepaddle/reference.md:5-7]()

## Specialized AI Compilers and Tools

### General Deep Learning Compilers
*   **TVM:** Uses a tensor expression language to separate computation logic from hardware-specific scheduling [ai-compiler/README.md:245-259](). It employs `AutoTVM` for automated kernel tuning [ai-compiler/README.md:73-73]().
*   **XLA (Accelerated Linear Algebra):** A domain-specific compiler for linear algebra that optimizes TensorFlow and JAX models through graph fusion [ai-compiler/README.md:54-54]().
*   **MLIR (Multi-Level Intermediate Representation):** A modular compiler infrastructure used to build reusable and extensible compiler stacks [ai-compiler/Treebeard/README.md:7-8]().

### Tree Model Compilers
LLMs often coexist with traditional machine learning models (e.g., for reranking in RAG).
*   **Treelite:** A model compiler designed for efficient deployment of decision tree ensembles [ai-compiler/README.md:12-15]().
*   **Treebeard:** An optimizing compiler for decision tree inference based on MLIR. It transforms tree structures into CPU-friendly IR levels (High-level tree IR, Mid-level loop IR, and Low-level vectorized IR) [ai-compiler/Treebeard/README.md:7-17]().

**Treebeard Optimization Workflow:**
1.  **Input:** Decision tree data structure.
2.  **IR Lowering:** Converts tree nodes to tiled representations (e.g., Sparse representation with tile size $n_t$) [ai-compiler/Treebeard/README.md:23-23]().
3.  **Optimization:** Performs loop unrolling and tiling based on domain knowledge.
4.  **Codegen:** Generates optimized machine code using OpenMP for parallelism [ai-compiler/Treebeard/README.md:7-8]().

## Summary Table of Optimization Techniques

| Category | Technique | Purpose |
| :--- | :--- | :--- |
| **Graph** | Algebraic Simplification | $a * 1 \rightarrow a$; $\log(\exp(x)/y) \rightarrow x - \log(y)$ [ai-compiler/README.md:87-95]() |
| **Graph** | GEMM Fusion | Batching same-type operators to leverage GPU parallelism [ai-compiler/README.md:118-125]() |
| **Memory** | ILP Solving | Using Integer Linear Programming to find optimal tensor placement (DRAM vs. GPU) [ai-compiler/README.md:191-200]() |
| **Kernel** | Logic/Schedule Separation | Decoupling *what* to compute from *how* to compute it (TVM/Halide approach) [ai-compiler/README.md:245-252]() |
| **Kernel** | Task-level Scheduling | Using `APPEND` and `GROUP_SYNC` primitives for fine-grained hardware mapping [ai-compiler/README.md:321-325]() |

Sources:
* [ai-compiler/README.md:1-370]()
* [ai-compiler/Treebeard/README.md:1-36]()
* [ai-framework/huggingface-transformers/README.md:1-61]()
* [ai-framework/paddlepaddle/README.md:1-33]()
* [ai-framework/oneflow/README.md:1-54]()

---

# Page: Huawei Ascend LLM Stack

# Huawei Ascend LLM Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-framework/pytorch/README.md](ai-framework/pytorch/README.md)
- [ai-framework/pytorch/install.md](ai-framework/pytorch/install.md)
- [ai-infra/ai-hardware/README.md](ai-infra/ai-hardware/README.md)
- [llm-algo/glm4.md](llm-algo/glm4.md)
- [llm-algo/qwen2.md](llm-algo/qwen2.md)
- [llm-localization/.DS_Store](llm-localization/.DS_Store)
- [llm-localization/ascend/.DS_Store](llm-localization/ascend/.DS_Store)
- [llm-localization/ascend/README.md](llm-localization/ascend/README.md)
- [llm-localization/ascend/ascend-infra/HCCL.md](llm-localization/ascend/ascend-infra/HCCL.md)
- [llm-localization/ascend/ascend-infra/ascend-dmi.md](llm-localization/ascend/ascend-infra/ascend-dmi.md)
- [llm-localization/ascend/ascend-infra/ascend-docker-runtime.md](llm-localization/ascend/ascend-infra/ascend-docker-runtime.md)
- [llm-localization/ascend/ascend-infra/ascend-docker.md](llm-localization/ascend/ascend-infra/ascend-docker.md)
- [llm-localization/ascend/mindformers/trick.md](llm-localization/ascend/mindformers/trick.md)
- [llm-localization/ascend/mindie/.DS_Store](llm-localization/ascend/mindie/.DS_Store)
- [llm-localization/ascend/mindie/config/run.sh](llm-localization/ascend/mindie/config/run.sh)
- [llm-localization/ascend/mindie/docker/README.md](llm-localization/ascend/mindie/docker/README.md)
- [llm-localization/ascend/mindie/docker/qwen-72b.json](llm-localization/ascend/mindie/docker/qwen-72b.json)
- [llm-localization/ascend/mindie/mindid-1.0-offical.md](llm-localization/ascend/mindie/mindid-1.0-offical.md)
- [llm-localization/ascend/mindie/mindie-1.0.md](llm-localization/ascend/mindie/mindie-1.0.md)
- [llm-localization/ascend/mindie/mindie-api.md](llm-localization/ascend/mindie/mindie-api.md)
- [llm-train/README.md](llm-train/README.md)
- [llm-train/peft/Prefix-Tuning.md](llm-train/peft/Prefix-Tuning.md)
- [paper/README.md](paper/README.md)

</details>



The Huawei Ascend LLM Stack provides a comprehensive ecosystem for the end-to-end lifecycle of Large Language Models on Ascend NPUs (such as Atlas 800I A2). This stack integrates the **MindSpore** and **PyTorch** frameworks with specialized libraries for high-performance training and inference, ensuring efficient utilization of Ascend hardware.

## Stack Overview

The Ascend LLM ecosystem is divided into two primary workflows: inference (powered by **MindIE**) and training (powered by **MindFormers** and **ModelLink**). Both rely on the **CANN (Compute Architecture for Neural Networks)** toolkit for hardware abstraction and operator optimization [llm-localization/ascend/mindie/mindie-1.0.md:73-84]().

### Core Components
*   **MindIE (Mind Inference Engine)**: The standard inference acceleration framework for Ascend, featuring MindIE-Service for high-concurrency serving [llm-localization/ascend/mindie/mindie-1.0.md:155-156]().
*   **MindFormers**: A full-stack development suite based on MindSpore for LLM training, fine-tuning, and evaluation [llm-localization/ascend/README.md:29-29]().
*   **ModelLink**: A specialized toolset for pre-training and fine-tuning models like Llama, Qwen, and ChatGLM on Ascend [llm-localization/ascend/mindformers/trick.md:5-19]().
*   **MsModelSlim**: A compression toolkit for quantization (W8A8/W8A16) and sparsification [llm-localization/ascend/mindie/mindid-1.0-offical.md:71-80]().

### System Architecture and Code Entities

The following diagram illustrates the relationship between the high-level system components and their corresponding entities in the codebase.

**Ascend LLM Stack Entity Mapping**
```mermaid
graph TD
    subgraph "Inference Space (MindIE)"
        A["mindieservice_daemon"] -->|Loads| B["config.json"]
        B -->|Configures| C["ModelDeployParam"]
        C -->|Refers| D["modelWeightPath"]
        A -->|Executes| E["run_pa.py / run_fa.py"]
    end

    subgraph "Training Space (MindFormers)"
        F["MindFormers"] -->|Config| G["YAML Configs"]
        G -->|Defines| H["global_batch_size"]
        H -->|Calculates| I["micro_batch_num * data_parallel"]
    end

    subgraph "Hardware Layer (CANN)"
        J["npu-smi"] -->|Monitors| K["davinci_manager"]
        L["set_env.sh"] -->|Enables| M["ASCEND_HOME_PATH"]
    end

    E -.->|Uses| M
    F -.->|Uses| M
```
Sources: [llm-localization/ascend/mindie/docker/qwen-72b.json:1-71](), [llm-localization/ascend/mindie/mindie-1.0.md:155-156](), [llm-localization/ascend/mindformers/trick.md:5-15](), [llm-localization/ascend/mindie/config/run.sh:34-43]()

## MindIE Inference Service

MindIE provides an industrial-grade inference solution. It supports advanced features like **PagedAttention** (PA) for efficient KV cache management and **FlashAttention** (FA) for sequence speedup [llm-localization/ascend/mindie/mindid-1.0-offical.md:89-90]().

Key features include:
*   **Deployment**: Standardized Docker environments with NPU device mapping (e.g., `/dev/davinci_manager`, `/dev/hisi_hdc`) [llm-localization/ascend/mindie/docker/README.md:14-25]().
*   **API Compatibility**: Provides OpenAI-compatible RESTful APIs for chat completions [llm-localization/ascend/mindie/mindie-api.md:9-21]().
*   **Model Support**: Native support for Qwen, Baichuan2, ChatGLM2, and Llama series [llm-localization/ascend/mindie/mindie-api.md:26-53]().

For details, see [MindIE Inference Service](#11.1).

## MindFormers and ModelLink Training

For training and fine-tuning, the stack utilizes **MindFormers** (built on MindSpore) and **ModelLink**. These frameworks handle complex distributed training strategies including data parallelism, pipeline parallelism, and tensor parallelism [llm-localization/ascend/mindformers/trick.md:5-15]().

Key features include:
*   **Fine-tuning**: Support for Parameter-Efficient Fine-Tuning (PEFT) methods like LoRA on Ascend NPUs.
*   **Distributed Strategy**: Configuration of `global_batch_size` through `micro_batch_num` and `data_parallel` settings [llm-localization/ascend/mindformers/trick.md:5-15]().
*   **Model Adaptation**: Ready-to-use configurations for popular Chinese and global LLMs [llm-localization/ascend/README.md:29-32]().

For details, see [MindFormers and ModelLink Training](#11.2).

## Model Compression (MsModelSlim)

The stack includes `MsModelSlim` for reducing the memory footprint of LLMs on NPU hardware. It facilitates weight conversion from standard formats to **safetensors** and supports various quantization schemes [llm-localization/ascend/mindie/mindid-1.0-offical.md:25-33]().

**Quantization Schemes Supported:**
| Type | torch_dtype | quantize | Description |
| :--- | :--- | :--- | :--- |
| FP16 | "float16" | N/A | Full precision |
| W8A8 | "float16" | "w8a8" | 8-bit Weight & Activation |
| W8A8S | "float16" | "w8a8s" | Sparse Quantization |
| W8A16 | "float16" | "w8a16" | 8-bit Weight, 16-bit Activation |

Sources: [llm-localization/ascend/mindie/mindid-1.0-offical.md:25-33](), [llm-localization/ascend/mindie/mindid-1.0-offical.md:71-80]()

## Performance and Monitoring

The stack provides tools for benchmarking and monitoring NPU resources:
*   **npu-smi**: Command-line utility for checking NPU utilization, memory, and temperature [llm-localization/ascend/mindie/docker/README.md:28-28]().
*   **Performance Scripts**: Dedicated scripts like `performance.py` for measuring tokens per second and latency [llm-localization/ascend/mindie/docker/README.md:230-234]().
*   **Profiling**: Support for generating profiling files via `ATB_PROFILING_ENABLE` to identify execution bottlenecks [llm-localization/ascend/mindie/mindid-1.0-offical.md:112-117]().

**Hardware Interaction Flow**
```mermaid
graph LR
    subgraph "User Space"
        User["User Script"] -->|exec| TR["torchrun / python"]
    end
    subgraph "Framework Layer"
        TR -->|calls| ATB["ATB (Ascend Transformer Boost)"]
        ATB -->|loads| ACL["Ascend C / ACL"]
    end
    subgraph "Kernel Space"
        ACL -->|driver| NPU["Ascend 910 NPU"]
        SMI["npu-smi"] -.->|monitors| NPU
    end
```
Sources: [llm-localization/ascend/mindie/config/run.sh:102-115](), [llm-localization/ascend/mindie/mindid-1.0-offical.md:100-106](), [llm-localization/ascend/mindie/mindie-1.0.md:73-84]()

---

# Page: MindIE Inference Service

# MindIE Inference Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-infra/ai-hardware/GPU-network.md](ai-infra/ai-hardware/GPU-network.md)
- [ai-infra/ai-hardware/README.md](ai-infra/ai-hardware/README.md)
- [blog/TODO.md](blog/TODO.md)
- [llm-inference/DeepSpeed-Inference.md](llm-inference/DeepSpeed-Inference.md)
- [llm-localization/ascend/mindie/README.md](llm-localization/ascend/mindie/README.md)
- [llm-localization/ascend/mindie/config/qwen-72b.json](llm-localization/ascend/mindie/config/qwen-72b.json)
- [llm-localization/ascend/mindie/config/run.sh](llm-localization/ascend/mindie/config/run.sh)
- [llm-localization/ascend/mindie/docker/README.md](llm-localization/ascend/mindie/docker/README.md)
- [llm-localization/ascend/mindie/docker/TEST.md](llm-localization/ascend/mindie/docker/TEST.md)
- [llm-localization/ascend/mindie/docker/baichuan2-7b.json](llm-localization/ascend/mindie/docker/baichuan2-7b.json)
- [llm-localization/ascend/mindie/docker/deploy.sh](llm-localization/ascend/mindie/docker/deploy.sh)
- [llm-localization/ascend/mindie/docker/install_and_enable_cann.sh](llm-localization/ascend/mindie/docker/install_and_enable_cann.sh)
- [llm-localization/ascend/mindie/docker/llm-server.sh](llm-localization/ascend/mindie/docker/llm-server.sh)
- [llm-localization/ascend/mindie/docker/mindie-1.0.Dockerfile](llm-localization/ascend/mindie/docker/mindie-1.0.Dockerfile)
- [llm-localization/ascend/mindie/docker/mindie-env-1.0.Dockerfile](llm-localization/ascend/mindie/docker/mindie-env-1.0.Dockerfile)
- [llm-localization/ascend/mindie/docker/qwen-72b.json](llm-localization/ascend/mindie/docker/qwen-72b.json)
- [llm-localization/ascend/mindie/mindid-1.0-offical.md](llm-localization/ascend/mindie/mindid-1.0-offical.md)
- [llm-localization/ascend/mindie/mindie-1.0.RC2.md](llm-localization/ascend/mindie/mindie-1.0.RC2.md)
- [llm-localization/ascend/mindie/mindie-1.0.md](llm-localization/ascend/mindie/mindie-1.0.md)
- [llm-localization/ascend/mindie/mindie-20240411.md](llm-localization/ascend/mindie/mindie-20240411.md)
- [llm-localization/ascend/mindie/mindie-api.md](llm-localization/ascend/mindie/mindie-api.md)
- [llm-localization/ascend/mindie/model-test.md](llm-localization/ascend/mindie/model-test.md)
- [llm-localization/ascend/mindie/script/model-test.py](llm-localization/ascend/mindie/script/model-test.py)
- [llm-localization/ascend/mindie/script/run.sh](llm-localization/ascend/mindie/script/run.sh)
- [llm-localization/ascend/msmodelslim/README.md](llm-localization/ascend/msmodelslim/README.md)
- [llm-localization/ascend/msmodelslim/llm_quant/baichuan2-w8a8.py](llm-localization/ascend/msmodelslim/llm_quant/baichuan2-w8a8.py)
- [llm-localization/ascend/msmodelslim/llm_quant/calib_set.json](llm-localization/ascend/msmodelslim/llm_quant/calib_set.json)
- [llm-localization/ascend/msmodelslim/llm_quant/qwen1.5-72b-w8a16.py](llm-localization/ascend/msmodelslim/llm_quant/qwen1.5-72b-w8a16.py)

</details>



The MindIE (Mind Inference Engine) Inference Service is a high-performance LLM inference stack specifically optimized for Huawei Ascend NPUs. It provides a service-oriented architecture for deploying large language models with features like continuous batching, PagedAttention, and multi-NPU tensor parallelism.

## System Architecture

MindIE Inference Service operates as a daemon process (`mindieservice_daemon`) that manages the lifecycle of LLM requests. It bridges the gap between high-level API requests (OpenAI-compatible) and the low-level Ascend Transformer Boost (ATB) acceleration library.

### Inference Stack Data Flow

The following diagram illustrates the flow from a user request to the NPU execution via the MindIE service components.

**MindIE Request Execution Flow**
```mermaid
graph TD
    subgraph "Client Space"
        User["User/Client"]
    end

    subgraph "MindIE Service Daemon [mindieservice_daemon]"
        API["HTTP/gRPC Server [ServeParam]"]
        Scheduler["Request Scheduler [ScheduleParam]"]
        Engine["LLM Engine [backendType: atb]"]
    end

    subgraph "Ascend Acceleration Layer"
        ATB["ATB Models [atb-models]"]
        CANN["CANN Toolkit [ascend-toolkit]"]
        NPU["Ascend NPU [davinci]"]
    end

    User -- "HTTP POST /v1/chat/completions" --> API
    API -- "Enqueue Request" --> Scheduler
    Scheduler -- "Continuous Batching" --> Engine
    Engine -- "Operator Execution" --> ATB
    ATB -- "Task Scheduling" --> CANN
    CANN -- "Memory/Compute" --> NPU
```
Sources: `[llm-localization/ascend/mindie/mindie-1.0.md:154-156]()`, `[llm-localization/ascend/mindie/docker/deploy.sh:89-129]()`, `[llm-localization/ascend/mindie/mindie-20240411.md:90-98]()`

## Configuration and Deployment

The core of the MindIE service is the `config.json` file, which defines resource allocation, model deployment parameters, and scheduling policies.

### Key Configuration Parameters
*   **ModelDeployParam**: Defines the `modelWeightPath`, `worldSize` (number of NPUs for TP), and `npuMemSize` `[llm-localization/ascend/mindie/docker/deploy.sh:99-114]()`.
*   **npuMemSize**: The maximum size (GB) in NPU memory for KV cache. It is calculated as: `(TotalFree - Weight/TP) * 0.8` `[llm-localization/ascend/mindie/mindie-20240411.md:68-77]()`.
*   **ScheduleParam**: Controls `maxPrefillBatchSize`, `maxBatchSize`, and `maxIterTimes` for continuous batching `[llm-localization/ascend/mindie/docker/deploy.sh:115-128]()`.

### Docker Deployment with NPU Mapping
Deployment on Ascend hardware requires mapping specific DaVinci devices and CANN driver paths into the container.

```bash
docker run -it -u root --name=mindie_server --net=host --ipc=host \
--device=/dev/davinci0 \
--device=/dev/davinci_manager \
--device=/dev/devmm_svm \
--device=/dev/hisi_hdc \
-v /usr/local/Ascend/driver:/usr/local/Ascend/driver \
-v /usr/local/Ascend/add-ons/:/usr/local/Ascend/add-ons/ \
-v /etc/hccn.conf:/etc/hccn.conf \
mindie_server:1.0.RC1 /bin/bash
```
Sources: `[llm-localization/ascend/mindie/README.md:17-40]()`, `[llm-localization/ascend/mindie/docker/README.md:14-33]()`

## Weight Conversion

MindIE requires weights in `safetensors` format for optimal loading performance on Ascend NPUs. The `convert_weights.py` utility is used to transform standard HuggingFace PyTorch `.bin` files.

**Weight Conversion Process**
```mermaid
graph LR
    HF["HuggingFace Weights [.bin]"]
    Conv["convert_weights.py"]
    Safe["Safetensors Weights [.safetensors]"]
    Config["config.json"]

    HF --> Conv
    Conv --> Safe
    Safe --> Config
    Config -- "modelWeightPath" --> Daemon["mindieservice_daemon"]
```
Sources: `[llm-localization/ascend/mindie/README.md:63-74]()`, `[llm-localization/ascend/mindie/mindie-1.0.md:92-93]()`

## Inference Optimization Modes

MindIE supports two primary attention optimization modes, selectable via execution scripts:

1.  **FlashAttention (FA)**: Optimized for long sequences and memory bandwidth efficiency. Entry point: `run_fa.py` `[llm-localization/ascend/mindie/README.md:97-98]()`.
2.  **PageAttention (PA)**: Efficient KV cache management for high-concurrency serving, similar to vLLM's implementation. Entry point: `run_pa.py` `[llm-localization/ascend/mindie/README.md:99-100]()`.

## Quantization via MsModelSlim

To reduce memory footprint and increase throughput, MindIE supports W8A8 (Weight 8-bit, Activation 8-bit) quantization using the `MsModelSlim` toolset. This is typically applied to models like Baichuan2 or Qwen.

| Quantization Type | Configuration Script | Target Hardware |
| :--- | :--- | :--- |
| W8A8 | `baichuan2-w8a8.py` | Ascend 800I A2 |
| W8A16 | `qwen1.5-72b-w8a16.py` | Ascend 910B |

Sources: `[llm-localization/ascend/msmodelslim/llm_quant/baichuan2-w8a8.py:1-5]()`, `[llm-localization/ascend/msmodelslim/llm_quant/qwen1.5-72b-w8a16.py:1-5]()`

## Performance Benchmarking

Performance is evaluated using `llm_engine_test` or model-specific performance scripts. Key metrics include Prefill Latency, Decode Token Latency, and E2E Throughput.

### Benchmarking Execution
Users can run performance tests by specifying the sequence length pairs (input, output) and the number of cards (TP).

```bash
# Example: Qwen-72B with TP=8, Input=2048, Output=2048
bash run.sh pa_fp16 performance [[2048,2048]] 1 qwen /path/to/weights 8
```
Sources: `[llm-localization/ascend/mindie/mindie-20240411.md:210-216]()`, `[llm-localization/ascend/mindie/mindie-20240411.md:230-235]()`

### Performance Metrics Table
| Metric | Description | Source |
| :--- | :--- | :--- |
| `Prefill time` | Time to process the initial prompt | `[mindie-20240411.md:230]()` |
| `Decode token time` | Average time per generated token | `[mindie-20240411.md:230]()` |
| `non_first_token_throughput` | Tokens per second during decoding | `[mindie-20240411.md:233]()` |
| `e2e_throughput` | End-to-end system throughput | `[mindie-20240411.md:233]()` |

Sources: `[llm-localization/ascend/mindie/mindie-20240411.md:230-246]()`

---

# Page: MindFormers and ModelLink Training

# 11.2 MindFormers and ModelLink Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-framework/huggingface-peft/README.md](ai-framework/huggingface-peft/README.md)
- [ai-framework/huggingface-trl/README.md](ai-framework/huggingface-trl/README.md)
- [ai-framework/pai-torchacc.md](ai-framework/pai-torchacc.md)
- [ai-framework/pytorch/install.md](ai-framework/pytorch/install.md)
- [llm-algo/glm4.md](llm-algo/glm4.md)
- [llm-algo/qwen2.md](llm-algo/qwen2.md)
- [llm-localization/ascend/mindformers/README.md](llm-localization/ascend/mindformers/README.md)
- [llm-localization/ascend/mindformers/baichuan2/run_baichuan2_7b.yaml](llm-localization/ascend/mindformers/baichuan2/run_baichuan2_7b.yaml)
- [llm-localization/ascend/mindformers/baichuan2/run_baichuan2_7b_910b.yaml](llm-localization/ascend/mindformers/baichuan2/run_baichuan2_7b_910b.yaml)
- [llm-localization/ascend/mindformers/baichuan2/run_baichuan2_7b_lora_910b.yaml](llm-localization/ascend/mindformers/baichuan2/run_baichuan2_7b_lora_910b.yaml)
- [llm-localization/ascend/mindformers/env.md](llm-localization/ascend/mindformers/env.md)
- [llm-localization/ascend/mindformers/qwen/run_qwen_7b.yaml](llm-localization/ascend/mindformers/qwen/run_qwen_7b.yaml)
- [llm-localization/ascend/mindformers/qwen/run_qwen_7b_910b.yaml](llm-localization/ascend/mindformers/qwen/run_qwen_7b_910b.yaml)
- [llm-localization/ascend/mindformers/qwen1.5/run_qwen1_5_7b_finetune.yaml](llm-localization/ascend/mindformers/qwen1.5/run_qwen1_5_7b_finetune.yaml)
- [llm-localization/ascend/mindformers/qwen1.5/run_qwen1_5_7b_infer.yaml](llm-localization/ascend/mindformers/qwen1.5/run_qwen1_5_7b_infer.yaml)
- [llm-localization/ascend/mindformers/trick.md](llm-localization/ascend/mindformers/trick.md)
- [llm-localization/ascend/mindspore/README.md](llm-localization/ascend/mindspore/README.md)
- [llm-localization/ascend/peft/README.md](llm-localization/ascend/peft/README.md)
- [llm-localization/ascend/standford-alpaca/ds_config_zero2.json](llm-localization/ascend/standford-alpaca/ds_config_zero2.json)
- [llm-localization/ascend/standford-alpaca/ds_config_zero3.json](llm-localization/ascend/standford-alpaca/ds_config_zero3.json)
- [llm-localization/ascend/standford-alpaca/requirements.txt](llm-localization/ascend/standford-alpaca/requirements.txt)
- [llm-localization/ascend/standford-alpaca/train.py](llm-localization/ascend/standford-alpaca/train.py)
- [llm-localization/ascend/standford-alpaca/utils.py](llm-localization/ascend/standford-alpaca/utils.py)
- [llm-train/README.md](llm-train/README.md)
- [llm-train/peft/Prefix-Tuning.md](llm-train/peft/Prefix-Tuning.md)
- [paper/README.md](paper/README.md)

</details>



This page details the methodologies and configurations for training Large Language Models (LLMs) on Huawei Ascend NPUs using the **MindFormers** and **ModelLink** frameworks. These tools leverage the **MindSpore** framework to provide optimized training performance for models such as Qwen, Baichuan2, and ChatGLM.

## Overview of MindFormers Training

MindFormers is a suite of tools built on MindSpore for full-lifecycle LLM development on Ascend hardware. It provides standard YAML-based configurations to manage datasets, parallel strategies, and model architectures.

### Training Configuration (YAML)
A typical MindFormers training task is defined in a YAML file. Key sections include:
*   **Trainer**: Specifies the task type, such as `CausalLanguageModelingTrainer` [llm-localization/ascend/mindformers/qwen/run_qwen_7b.yaml:12-14]().
*   **Dataset**: Configures the `MindDataset` loader, input columns (`input_ids`, `labels`), and batch size [llm-localization/ascend/mindformers/qwen/run_qwen_7b.yaml:17-26]().
*   **Runner Config**: Defines training epochs and "sink mode" for efficient data transfer to the NPU [llm-localization/ascend/mindformers/qwen/run_qwen_7b.yaml:35-39]().
*   **Parallel Config**: Sets distributed strategies including `data_parallel`, `model_parallel`, and `pipeline_stage` [llm-localization/ascend/mindformers/qwen/run_qwen_7b.yaml:76-80]().

### Throughput Calculation
In MindFormers, the global batch size and throughput are calculated based on the parallel strategy:
`global_batch_size = batch_size * data_parallel * micro_batch_num * micro_batch_interleave_num` [llm-localization/ascend/mindformers/trick.md:5]().

The throughput (samples/s/p) is derived as:
`throughput = global_batch_size / device_num / (per_step_seconds / 1000)` [llm-localization/ascend/mindformers/trick.md:18]().

## Parallelism and Optimization Strategies

MindFormers supports complex parallelism to handle large-scale models on Atlas 800T A2 and 910B hardware.

### Distributed Parallelism
The framework uses `semi-auto parallel` (mode 1) to distribute weights and computations [llm-localization/ascend/mindformers/qwen/run_qwen_7b.yaml:161]().

| Strategy | Description | Config Key |
| :--- | :--- | :--- |
| **Data Parallel** | Replicates model weights across NPU groups. | `data_parallel` |
| **Model Parallel** | Splits tensors within a layer across NPUs. | `model_parallel` |
| **Pipeline Parallel** | Distributes layers across different stages. | `pipeline_stage` |
| **Sequence Parallel** | Splits sequences for long-context training. | `use_seq_parallel` |
| **Micro Batch Interleave** | Optimizes communication by splitting batch sizes. | `micro_batch_interleave_num` |

Sources: [llm-localization/ascend/mindformers/qwen/run_qwen_7b.yaml:76-84](), [llm-localization/ascend/mindformers/qwen1.5/run_qwen1_5_7b_finetune.yaml:151-160]()

### Recompute Config
To save memory, MindFormers allows selective recomputation of activations during the backward pass:
*   `recompute`: Enables basic recomputation [llm-localization/ascend/mindformers/qwen1.5/run_qwen1_5_7b_finetune.yaml:62]().
*   `recompute_slice_activation`: Further reduces memory by slicing activation tensors [llm-localization/ascend/mindformers/qwen1.5/run_qwen1_5_7b_finetune.yaml:66]().

## Model Specific Implementations

### Qwen and Qwen1.5/2
Qwen models utilize the `QwenForCausalLM` architecture [llm-localization/ascend/mindformers/qwen/run_qwen_7b.yaml:134](). For Qwen1.5/2, the framework often maps the configuration to `LlamaConfig` and `LlamaForCausalLM` for compatibility [llm-localization/ascend/mindformers/qwen1.5/run_qwen1_5_7b_finetune.yaml:70-106]().

### Baichuan2 LoRA Fine-tuning
For Parameter-Efficient Fine-Tuning (PEFT) on Baichuan2, MindFormers uses a `pet_config` (Parameter-Efficient Tuning) section within the model configuration [llm-localization/ascend/mindformers/baichuan2/run_baichuan2_7b_lora_910b.yaml:170-176]().

**LoRA Configuration:**
*   `pet_type`: Set to `lora`.
*   `lora_rank`: Rank of the adaptation.
*   `target_modules`: Regex to identify layers for LoRA (e.g., `.*wq|.*wk|.*wv`).

## Data Flow and Code Entity Mapping

The following diagrams illustrate the transition from configuration space to the MindSpore execution environment.

### MindFormers Training Lifecycle
This diagram shows how the YAML configuration entities interact with the training runner classes.

```mermaid
graph TD
    subgraph "Configuration (YAML)"
        A["trainer: CausalLanguageModelingTrainer"] --> B["runner_config: epochs/batch_size"]
        C["train_dataset: MindDataset"] --> D["parallel_config: data_parallel/model_parallel"]
    end

    subgraph "Code Entity Space (MindFormers/MindSpore)"
        E["MFTrainOneStepCell"] -- "Wraps" --> F["CausalLanguageModelDataset"]
        G["DynamicLossScaleUpdateCell"] -- "Manages" --> E
        H["FP32StateAdamWeightDecay"] -- "Updates" --> I["QwenForCausalLM / LlamaForCausalLM"]
    end

    B --> E
    C --> F
    D --> I
```
Sources: [llm-localization/ascend/mindformers/qwen/run_qwen_7b.yaml:12-51](), [llm-localization/ascend/mindformers/qwen/run_qwen_7b.yaml:133-134]()

### Dataset Preparation and Flow
This diagram maps the natural language dataset concepts to the code classes responsible for processing them on Ascend.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Data["Raw Text Corpus"]
        Labels["Instruction Labels"]
    end

    subgraph "Code Entity Space"
        Token["QwenTokenizer / Baichuan2Tokenizer"]
        Loader["MindDataset"]
        Task["CausalLanguageModelDataset"]
        Columns["input_columns: [input_ids, labels]"]
    end

    Data --> Token
    Token --> Loader
    Labels --> Columns
    Loader --> Task
    Columns --> Task
```
Sources: [llm-localization/ascend/mindformers/qwen/run_qwen_7b.yaml:17-32](), [llm-localization/ascend/mindformers/baichuan2/run_baichuan2_7b_lora_910b.yaml:180-188]()

## Stanford Alpaca Adaptation
For users coming from the PyTorch ecosystem, the repository includes an adaptation of Stanford Alpaca for Ascend NPUs. This involves:
1.  **Environment Setup**: Requirements include specific versions of `torch` and `torch_npu` [llm-localization/ascend/standford-alpaca/requirements.txt]().
2.  **Distributed Config**: DeepSpeed integration using `ds_config_zero2.json` or `ds_config_zero3.json` to manage memory on NPUs.
3.  **Training Script**: `train.py` serves as the entry point, utilizing NPU-specific optimizations via `ASCEND_RT_VISIBLE_DEVICES` [llm-localization/ascend/peft/README.md:8]().

Sources: [llm-localization/ascend/standford-alpaca/train.py](), [llm-localization/ascend/standford-alpaca/ds_config_zero2.json](), [llm-localization/ascend/peft/README.md:8]()

## Summary Table: Hardware and Framework Context
| Component | Configuration/Tool | File Reference |
| :--- | :--- | :--- |
| **Optimizer** | `FP32StateAdamWeightDecay` | [qwen/run_qwen_7b.yaml:51]() |
| **LR Schedule** | `CosineWithWarmUpLR` | [qwen/run_qwen_7b.yaml:59]() |
| **Loss Scaling** | `DynamicLossScaleUpdateCell` | [qwen/run_qwen_7b.yaml:43]() |
| **Device Target** | `Ascend` | [qwen/run_qwen_7b.yaml:148]() |
| **Precision Mode** | `must_keep_origin_dtype` | [qwen/run_qwen_7b.yaml:152]() |

Sources: [llm-localization/ascend/mindformers/qwen/run_qwen_7b.yaml:43-152]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [README.md](README.md)
- [ai-framework/llama-cpp/README.md](ai-framework/llama-cpp/README.md)
- [ai-infra/ai-hardware/README.md](ai-infra/ai-hardware/README.md)
- [docs/llm-base/dcgmi.md](docs/llm-base/dcgmi.md)
- [llm-algo/deepseek/DeepSeek-R1.md](llm-algo/deepseek/DeepSeek-R1.md)
- [llm-algo/deepseek/README.md](llm-algo/deepseek/README.md)
- [llm-compression/quantization/README.md](llm-compression/quantization/README.md)
- [llm-compression/quantization/fp4.md](llm-compression/quantization/fp4.md)
- [llm-eval/EvalScope.md](llm-eval/EvalScope.md)
- [llm-eval/README.md](llm-eval/README.md)
- [llm-eval/opencompass.md](llm-eval/opencompass.md)
- [llm-inference/README.md](llm-inference/README.md)
- [llm-inference/RTP-LLM.md](llm-inference/RTP-LLM.md)
- [llm-inference/lmdeploy/README.md](llm-inference/lmdeploy/README.md)
- [llm-inference/sglang/source-code.md](llm-inference/sglang/source-code.md)
- [llm-inference/tensorrt-llm/Memory Usage of TensorRT-LLM.md](llm-inference/tensorrt-llm/Memory Usage of TensorRT-LLM.md)
- [llm-inference/tensorrt-llm/README.md](llm-inference/tensorrt-llm/README.md)
- [llm-inference/triton/REAEME.md](llm-inference/triton/REAEME.md)
- [llm-inference/vllm/FP8.md](llm-inference/vllm/FP8.md)
- [llm-inference/vllm/REF.md](llm-inference/vllm/REF.md)
- [llm-interview/README.md](llm-interview/README.md)
- [llm-interview/base.md](llm-interview/base.md)
- [llm-interview/comprehensive.md](llm-interview/comprehensive.md)
- [llm-interview/llm-app.md](llm-interview/llm-app.md)
- [llm-interview/llm-compress.md](llm-interview/llm-compress.md)
- [llm-localization/ascend/firefly-ascend.md](llm-localization/ascend/firefly-ascend.md)
- [llm-localization/ascend/mindie/config/run.sh](llm-localization/ascend/mindie/config/run.sh)
- [llm-localization/ascend/mindie/docker/README.md](llm-localization/ascend/mindie/docker/README.md)
- [llm-localization/ascend/mindie/docker/qwen-72b.json](llm-localization/ascend/mindie/docker/qwen-72b.json)
- [llm-localization/ascend/mindie/mindid-1.0-offical.md](llm-localization/ascend/mindie/mindid-1.0-offical.md)
- [llm-localization/ascend/mindie/mindie-1.0.md](llm-localization/ascend/mindie/mindie-1.0.md)
- [llm-localization/ascend/mindie/mindie-api.md](llm-localization/ascend/mindie/mindie-api.md)
- [llmops/FAQ.md](llmops/FAQ.md)
- [pic/damodel.jpeg](pic/damodel.jpeg)
- [pic/llm-action-v4.jpg](pic/llm-action-v4.jpg)

</details>



This glossary provides definitions and technical context for terms, abbreviations, and domain concepts used throughout the `llm-action` repository. It serves as a reference for onboarding engineers to understand the implementation details and data flow of Large Language Model (LLM) training, inference, and hardware adaptation.

## 1. Core Training & Fine-Tuning

### 1.1 Training Methodologies
*   **SFT (Supervised Fine-Tuning):** The process of fine-tuning a pre-trained model on a labeled dataset of instruction-output pairs [README.md:106-108]().
*   **RLHF (Reinforcement Learning from Human Feedback):** A multi-stage alignment process involving Reward Modeling and PPO (Proximal Policy Optimization) to align model behavior with human preferences [README.md:104]().
*   **PEFT (Parameter-Efficient Fine-Tuning):** Techniques that reduce the number of trainable parameters, such as LoRA and P-Tuning v2 [README.md:21-22]().

### 1.2 PEFT Mechanisms
*   **LoRA (Low-Rank Adaptation):** Injects trainable low-rank matrices into Transformer layers (typically Attention weights) while freezing the original weights [README.md:109]().
*   **QLoRA:** A quantized version of LoRA that uses 4-bit NormalFloat (NF4) to further reduce memory requirements during fine-tuning [README.md:104]().
*   **P-Tuning v2:** Optimizes continuous "prefix" prompts across all layers of the model, rather than just the input layer [README.md:104]().

**Training Data Flow & Entity Mapping**

The following diagram maps high-level training concepts to specific implementation scripts and model families in the codebase.

| Natural Language Concept | Code Entity / Script | Model Family |
| :--- | :--- | :--- |
| Full Fine-Tuning | `llm-train/alpaca` | Alpaca 7B |
| LoRA Fine-Tuning | `llm-train/alpaca-lora` | LLaMA (7B-65B) |
| Multi-GPU Parallelism | `llm-train/deepspeed` | ChatGLM/Baichuan |

**Sources:** [README.md:19-27](), [README.md:100-115]()

## 2. Inference & Optimization

### 2.1 Inference Engines
*   **vLLM:** A high-throughput inference engine utilizing **PagedAttention** to manage KV cache memory efficiently [llm-inference/mindie/mindie-api.md:278-285]().
*   **TensorRT-LLM:** NVIDIA's specialized library for optimizing LLM inference, providing Python/C++ runtimes and integration with Triton Inference Server [llm-inference/tensorrt-llm/README.md:20-22]().
*   **MindIE (Mind Inference Engine):** Huawei's inference acceleration framework for Ascend NPUs, featuring the `mindieservice_daemon` [llm-localization/ascend/mindie/mindie-1.0.md:155-157]().

### 2.2 Performance Concepts
*   **KV Cache:** A memory buffer that stores Key and Value vectors for previous tokens to avoid redundant computations during autoregressive generation.
*   **Continuous Batching:** A technique (used in vLLM and TensorRT-LLM) that allows new requests to enter the batch as soon as others finish, rather than waiting for the entire batch to complete.
*   **PagedAttention:** An algorithm inspired by virtual memory paging in OS to reduce KV cache fragmentation [llm-inference/tensorrt-llm/README.md:96]().

**Inference System Architecture**

```mermaid
graph TD
    subgraph "Request Layer"
        OpenAI_API["OpenAI Compatible API"]
        Generate_API["/generate Endpoint"]
    end

    subgraph "Inference Engine (vLLM/TensorRT-LLM)"
        BatchManager["Batch Manager"]
        Scheduler["Scheduler (Continuous Batching)"]
        PagedAttn["PagedAttention / KV Cache Manager"]
    end

    subgraph "Hardware Backend"
        CUDA_Kernels["CUDA/Triton Kernels (NVIDIA)"]
        CANN_Kernels["CANN/Ascend Kernels (Huawei)"]
    end

    OpenAI_API --> BatchManager
    Generate_API --> BatchManager
    BatchManager --> Scheduler
    Scheduler --> PagedAttn
    PagedAttn --> CUDA_Kernels
    PagedAttn --> CANN_Kernels
```

**Sources:** [llm-inference/tensorrt-llm/README.md:12-25](), [llm-inference/mindie/mindie-api.md:278-296](), [llm-localization/ascend/mindie/mindie-1.0.md:154-158]()

## 3. Model Compression & Quantization

### 3.1 Quantization Types
*   **PTQ (Post-Training Quantization):** Quantizing a model after it has been trained. Techniques include **SmoothQuant**, **GPTQ**, and **AWQ** [llm-compression/quantization/README.md:51-71]().
*   **QAT (Quantization Aware Training):** Integrating quantization into the training process to help the model adapt to precision loss [llm-compression/quantization/README.md:52-92]().

### 3.2 Formats & Precision
*   **FP8 / INT8 / INT4:** Lower-bit precision formats used to reduce model size and speed up matmul operations. For example, NVIDIA Hopper (SM90) supports FP8 [llm-inference/tensorrt-llm/README.md:36-42]().
*   **GGUF:** A binary format for LLMs optimized for fast loading and inference on CPUs and GPUs, primarily used by `llama.cpp` [ai-framework/llama-cpp/README.md:11-24]().

**Quantization Strategy Comparison**

| Strategy | Speed | Accuracy | Resources Required | Tools |
| :--- | :--- | :--- | :--- | :--- |
| **PTQ** | Fast | Moderate | Low | AutoGPTQ, AWQ, SmoothQuant |
| **QAT** | Slow | High | High | TensorRT Model Optimizer |
| **GGUF** | Moderate | Moderate | Low | llama.cpp |

**Sources:** [llm-compression/quantization/README.md:49-93](), [ai-framework/llama-cpp/README.md:31-86](), [llm-inference/tensorrt-llm/README.md:36-64]()

## 4. Hardware & Infrastructure

### 4.1 NVIDIA Ecosystem
*   **DCGM (Datacenter GPU Manager):** A suite of tools for managing and monitoring NVIDIA GPUs in cluster environments. The command `dcgmi` is used for health checks and topology discovery [docs/llm-base/dcgmi.md:18-42]().
*   **NVLink:** A high-speed interconnect for GPU-to-GPU communication [docs/llm-base/dcgmi.md:41]().

### 4.2 Huawei Ascend Ecosystem
*   **CANN (Compute Architecture for Neural Networks):** Huawei's AI computing framework. The environment is typically enabled via `set_env.sh` scripts [llm-localization/ascend/mindie/mindie-1.0.md:73-82]().
*   **NPU (Neural Processing Unit):** Specifically the Ascend 910 series (e.g., 910B) used for high-performance training and inference [llm-localization/ascend/mindie/mindie-1.0.md:4-7]().
*   **Davinci:** The underlying architecture of Ascend NPUs. Device nodes are often mapped in Docker as `/dev/davinciX` [llm-localization/ascend/mindie/docker/README.md:18-22]().

**Hardware Entity Mapping**

```mermaid
graph LR
    subgraph "NVIDIA Stack"
        DCGMI["dcgmi (CLI Tool)"]
        NVLink["NVLink (Interconnect)"]
        CUDA["CUDA (Platform)"]
    end

    subgraph "Huawei Ascend Stack"
        NPUSMI["npu-smi (CLI Tool)"]
        HCCL["HCCL (Communication)"]
        CANN["CANN (Framework)"]
    end

    subgraph "Container Mapping"
        DevNodes["/dev/davinci_manager"]
        HisiHdc["/dev/hisi_hdc"]
    end

    NPUSMI --> CANN
    DCGMI --> CUDA
    CANN --> DevNodes
    CANN --> HisiHdc
```

**Sources:** [docs/llm-base/dcgmi.md:18-44](), [llm-localization/ascend/mindie/mindie-1.0.md:73-82](), [llm-localization/ascend/mindie/docker/README.md:14-33]()

## 5. Evaluation Metrics
*   **Perplexity (PPL):** A measure of how well a probability distribution or probability model predicts a sample. Lower is better. Used to evaluate quantization impact [ai-framework/llama-cpp/README.md:49-80]().
*   **Tokens Per Second (TPS):** A primary metric for inference throughput.
*   **First Token Latency:** The time taken to generate the first token of a response (TTFT - Time To First Token).

**Sources:** [README.md:36-38](), [ai-framework/llama-cpp/README.md:49-80]()