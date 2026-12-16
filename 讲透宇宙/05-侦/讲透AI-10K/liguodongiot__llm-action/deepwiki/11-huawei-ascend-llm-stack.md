<!-- source: DeepWiki mcp.deepwiki.com · repo liguodongiot/llm-action · page 11 Huawei Ascend LLM Stack · fetched 2026-11-19 -->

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

