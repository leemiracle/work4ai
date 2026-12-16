<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3.8-Flash-Next · page 3 Getting Started · fetched 2026-11-18 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a practical guide for technical users and developers to access, run, and deploy **Qwen3.8-Flash-Next**. As a multimodal Mixture-of-Experts (MoE) model featuring a hybrid architecture of Gated DeltaNet (GDN) and Qwen Sparse Attention (QSA), it offers significant efficiency gains, reducing training costs by approximately 88% compared to Qwen3.7-Plus [README.md:19-34]().

Access to the model is organized into three primary paths: official hosted services for immediate use, local inference for development and privacy, and high-performance deployment frameworks for production environments.

### System Access Overview

The following diagram maps the high-level access methods to the corresponding service endpoints and model distribution channels.

**Access Path to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Developer/User"]
    end

    subgraph "Official Services"
        QW["QwenWork (Standard Mode)"]
        QC["QwenCloud (API)"]
        QCode["Qwen Code (Terminal Agent)"]
    end

    subgraph "Model Distribution"
        HF["Hugging Face Hub"]
        MS["ModelScope"]
    end

    subgraph "Code & Execution Space"
        SGL["sglang serve"]
        VLLM["vllm serve"]
        TS["TokenSpeed"]
        HF_T["transformers serve"]
    end

    User --> QW
    User --> QC
    User --> QCode
    User --> HF
    User --> MS
    HF --> HF_T
    MS --> SGL
    MS --> VLLM
    HF --> SGL
    HF --> VLLM
```
**Sources:** [README.md:5-9](), [README.md:42-49](), [README.md:57-72]()

---

### Official Hosted Services
For users who require immediate access without managing infrastructure, Alibaba provides several official entry points. These services utilize the native model capabilities with optimized performance.

*   **QwenWork**: Powers the "Standard" mode on `qwenwork.ai`, serving as a one-stop AI productivity platform [README.md:61-63]().
*   **Qwen API**: Hosted on `QwenCloud`, offering compatibility with OpenAI and Anthropic API specifications for easy integration into existing applications [README.md:65-67]().
*   **Qwen Code**: A specialized open-source terminal AI agent designed to assist with large codebase navigation and task automation [README.md:69-71]().

For details, see [Official Hosted Services](#3.1).

---

### Local Inference
Local execution is supported through standard community tools, allowing for experimentation on local hardware.

*   **Hugging Face Transformers**: Supports the model through the `transformers serve` CLI, which provides an OpenAI-compatible endpoint [README.md:75-85]().
*   **llama.cpp**: Enables high-performance inference across various hardware backends using GGUF weights for both text and vision modalities [README.md:87-92]().
*   **Unsloth**: Provides a local UI and specialized support for running quantized versions of the model efficiently [README.md:93-97]().

For details, see [Local Inference](#3.2).

---

### Deployment Frameworks
For production-grade serving, Qwen3.8-Flash-Next is integrated into leading high-throughput frameworks. These frameworks are essential for handling the 262,144-token context length and MoE architecture efficiently [README.md:28-33]().

**Framework Configuration Mapping**
```mermaid
graph LR
    subgraph "Deployment Logic"
        direction TB
        SGL["sglang serve"]
        VLLM["vllm serve"]
    end

    subgraph "Model Components (Code Entities)"
        GDN["Gated DeltaNet"]
        QSA["Qwen Sparse Attention"]
        Ngram["N-gram Embeddings"]
    end

    subgraph "Parsers & Tools"
        RP["reasoning-parser: qwen3"]
        TCP["tool-call-parser: qwen3_coder"]
    end

    SGL --> RP
    SGL --> TCP
    VLLM --> RP
    VLLM --> TCP
    VLLM -- "auto-tool-choice" --> TCP
```
**Sources:** [README.md:103-123]()

*   **SGLang**: A fast serving framework supporting OpenAI-compatible APIs with specific parsers for Qwen3 reasoning and coding tasks [README.md:103-114]().
*   **vLLM**: A memory-efficient engine that supports tensor parallelism (`--tensor-parallel-size`) and automatic tool choice [README.md:116-123]().
*   **TokenSpeed**: An alternative high-performance serving framework supported for this release [README.md:101]().

For details, see [Deployment Frameworks](#3.3).

---

### Fine-tuning
Adapting Qwen3.8-Flash-Next for specific domains or tasks is supported by several popular fine-tuning libraries. These tools handle the complexities of the hybrid GDN+QSA architecture and the 125B parameter scale [README.md:33]().

*   **Unsloth**: Optimized for local fine-tuning of quantized models [README.md:93-97]().
*   **Swift & Llama-Factory**: Comprehensive training frameworks supporting standard paradigms including Supervised Fine-Tuning (SFT), Direct Preference Optimization (DPO), and Generative Reward Policy Optimization (GRPO).

For details, see [Fine-tuning](#3.4).

**Sources:**
- [README.md:19-34]()
- [README.md:42-49]()
- [README.md:57-123]()

---

