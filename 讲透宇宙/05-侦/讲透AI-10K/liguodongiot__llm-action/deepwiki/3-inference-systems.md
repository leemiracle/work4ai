<!-- source: DeepWiki mcp.deepwiki.com · repo liguodongiot/llm-action · page 3 Inference Systems · fetched 2026-11-19 -->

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

