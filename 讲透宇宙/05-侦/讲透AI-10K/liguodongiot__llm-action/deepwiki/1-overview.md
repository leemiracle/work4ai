<!-- source: DeepWiki mcp.deepwiki.com · repo liguodongiot/llm-action · page 1 Overview · fetched 2026-11-19 -->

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

