<!-- source: DeepWiki mcp.deepwiki.com · repo liguodongiot/llm-action · page 12 Glossary · fetched 2026-11-19 -->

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