# Page: MiniMax-M3 Overview

# MiniMax-M3 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/benchmark.jpeg](figures/benchmark.jpeg)
- [figures/logo.svg](figures/logo.svg)

</details>



MiniMax-M3 is a frontier-level **native multimodal** model designed to handle exceptionally long contexts of up to **1 million tokens** [README.md:20-20](). It utilizes a Mixture-of-Experts (MoE) architecture with approximately **428B total parameters**, of which **23B are activated** per token [README.md:20-20]().

The model is engineered for deep semantic fusion across text, image, and video by undergoing mixed-modality training from its inception [README.md:23-23]().

## Key Capabilities

*   **Native Multimodality:** Unlike models that bolt on vision components, M3 is trained on multimodal data from step one [README.md:23-23]().
*   **Context Scaling:** Supports 1M-token context windows through the use of MiniMax Sparse Attention (MSA) [README.md:24-24]().
*   **Efficiency:** Delivers significant performance gains over previous generations, specifically 9× faster prefill and 15× faster decoding compared to M2 at 1M context [README.md:24-24]().
*   **Agentic Reasoning:** Excels in long-horizon tasks, coding, and complex "cowork" scenarios [README.md:25-25]().

## Repository Structure & Systems

The following diagram maps the high-level conceptual spaces of MiniMax-M3 to the specific entities and frameworks found within this repository.

### System Mapping: Conceptual to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space (User Concepts)"
        A["1M Context Window"]
        B["Reasoning Modes"]
        C["Local Deployment"]
    end

    subgraph "Code Entity Space (Implementation)"
        A --> MSA["MiniMax Sparse Attention (MSA)"]
        B --> TP["'thinking' parameter"]
        C --> IF["Inference Frameworks"]
        
        subgraph "Inference Frameworks"
            SGL["SGLang"]
            VLLM["vLLM"]
            TRANS["Transformers (minimax_m3_vl)"]
            KTRANS["KTransformers (kt-kernel)"]
        end
    end

    MSA -- "High-performance operator" --> MSA_REPO["MiniMax-AI/MSA"]
    TP -- "Values: enabled, adaptive, disabled" --> API_DOCS["platform.minimax.io"]
    IF --> SGL & VLLM & TRANS & KTRANS
```
Sources: [README.md:32-34](), [README.md:47-50](), [README.md:60-70]()

## Core Innovations

### MiniMax Sparse Attention (MSA)
M3 replaces standard Grouped Query Attention (GQA) with **MiniMax Sparse Attention (MSA)**. This high-performance operator is the primary driver behind the model's ability to process million-token contexts with a memory and compute footprint significantly smaller than traditional methods [README.md:32-34](). For a deep dive into the math and implementation of MSA, see [Model Architecture & Key Innovations](#1.1).

### Reasoning Modes
The model exposes a `thinking` parameter that allows users to toggle its internal reasoning process [README.md:47-47]():
*   `enabled`: Continuous reasoning for complex tasks [README.md:48-48]().
*   `adaptive`: Model-determined reasoning based on prompt complexity [README.md:49-49]().
*   `disabled`: Optimized for low latency and high throughput [README.md:50-50]().

## Performance and Benchmarking
M3 demonstrates frontier performance across various benchmarks, particularly in long-horizon agentic tasks. Detailed figures, including the `benchmark.jpeg` and `efficiency_gqa_vs_msa.png` visualizations, compare M3's efficiency and accuracy against its predecessor and industry standards [README.md:28-38](). For more information, see [Performance & Benchmarks](#1.2).

## Getting Started
Users can interact with MiniMax-M3 through hosted services or local deployment:

| Method | Source / Framework |
| :--- | :--- |
| **Hosted Agent** | [agent.minimax.io](https://agent.minimax.io/) |
| **Hosted API** | [platform.minimax.io](https://platform.minimax.io/) |
| **Local Serving** | `vLLM`, `SGLang`, `KTransformers`, `Unsloth` |
| **Weights** | [Hugging Face (MiniMaxAI/MiniMax-M3)](https://huggingface.co/MiniMaxAI/MiniMax-M3) |

Sources: [README.md:7-14](), [README.md:42-45](), [README.md:60-70]()

### Recommended Inference Parameters
For optimal output quality, the following sampling parameters are recommended [README.md:72-74]():
*   `temperature`: 1.0
*   `top_p`: 0.95
*   `top_k`: 40

## Child Pages
*   [Model Architecture & Key Innovations](#1.1): Detailed breakdown of the ~428B MoE structure and MSA.
*   [Performance & Benchmarks](#1.2): Comprehensive evaluation results and efficiency metrics.

---

# Page: Model Architecture & Key Innovations

# Model Architecture & Key Innovations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/efficiency_gqa_vs_msa.png](figures/efficiency_gqa_vs_msa.png)

</details>



MiniMax-M3 is a frontier-level native multimodal model designed for long-horizon tasks, featuring a massive Mixture-of-Experts (MoE) structure and a specialized attention mechanism to support million-token contexts.

## Architecture Overview

MiniMax-M3 is built on a high-capacity Mixture-of-Experts (MoE) architecture. The model balances extreme knowledge capacity with computational efficiency by activating only a fraction of its total parameters during any given inference step.

| Feature | Specification |
| :--- | :--- |
| **Total Parameters** | ~428B [README.md:20-20]() |
| **Activated Parameters** | ~23B [README.md:20-20]() |
| **Context Window** | 1M Tokens [README.md:20-20]() |
| **Modality** | Native Multimodal (Text, Image, Video) [README.md:23-23]() |

### Native Multimodality
Unlike models that use late-stage adapter-based fusion, M3 undergoes **mixed-modality training** from the initial pre-training phase [README.md:23-23](). This enables deeper semantic alignment across text, image, and video data, which is critical for complex reasoning tasks that span different input types.

**Sources:**
- [README.md:20-25]()

---

## MiniMax Sparse Attention (MSA)

The core innovation enabling M3's 1M-token context window is **MiniMax Sparse Attention (MSA)**. MSA is a high-performance sparse attention operator specifically designed to overcome the quadratic scaling limitations of standard attention mechanisms in long-context scenarios [README.md:34-34]().

### Efficiency Gains
Compared to Grouped Query Attention (GQA), MSA significantly reduces the compute and memory footprint of the attention mechanism while maintaining model quality [README.md:34-34](). At a 1M-token context, MSA provides:
*   **9× speedup** in prefill operations [README.md:24-24]().
*   **15× speedup** in decoding [README.md:24-24]().
*   **1/20th** of the per-token compute cost compared to the previous M2 generation [README.md:24-24]().

### Data Flow: Context Processing
The following diagram illustrates how the MSA operator integrates into the inference pipeline within supported frameworks like `SGLang` or `vLLM`.

**Inference Pipeline with MSA**
```mermaid
graph TD
    subgraph Input_Processing ["Input Layer"]
        A["Input Tokens (up to 1M)"] --> B["Multimodal Embeddings"]
    end

    subgraph Attention_Mechanism ["MiniMax Sparse Attention (MSA)"]
        B --> C{"Context Length > Threshold?"}
        C -- "Yes" --> D["MSA Sparse Kernel (kt-kernel)"]
        C -- "No" --> E["Standard Attention Path"]
        D --> F["KV Cache Management"]
        E --> F
    end

    subgraph MoE_Layer ["Mixture-of-Experts (~428B)"]
        F --> G["Router Logic"]
        G --> H["Expert 1"]
        G --> I["Expert 2"]
        G --> J["Expert N"]
        H & I & J --> K["Activated Params (~23B)"]
    end

    K --> L["Output Projection"]
    L --> M["Next Token / Multimodal Output"]

    style D stroke-width:4px
```

**Sources:**
- [README.md:20-25]()
- [README.md:32-34]()
- [figures/efficiency_gqa_vs_msa.png:1-35]()

---

## Reasoning & Adaptive Computation

MiniMax-M3 introduces a flexible reasoning framework controlled via the `thinking` parameter [README.md:47-47](). This allows the model to allocate additional compute to "reasoning" steps when the task complexity demands it.

### Reasoning Modes
The implementation supports three distinct modes that affect the internal data flow and logic depth:

| Mode | Behavior | Use Case |
| :--- | :--- | :--- |
| `enabled` | Reasoning is always active. | Complex coding, math, and agentic tasks [README.md:48-48](). |
| `adaptive` | M3 determines if reasoning is needed. | General purpose chat where latency varies by task [README.md:49-49](). |
| `disabled` | Bypasses reasoning steps. | Low-latency, high-throughput simple generations [README.md:50-50](). |

### Logical Flow of Reasoning Modes
This diagram maps the `thinking` parameter logic to the model's internal processing flow.

**Thinking Parameter Logic Flow**
```mermaid
flowchart LR
    Start["API/Agent Request"] --> Param{"thinking parameter"}
    
    Param -- "enabled" --> Always["Force Chain-of-Thought"]
    Param -- "adaptive" --> Decide{"Heuristic/Model Check"}
    Param -- "disabled" --> Fast["Direct Generation"]
    
    Decide -- "Complex" --> Always
    Decide -- "Simple" --> Fast
    
    Always --> Out["Reasoning Tokens + Final Answer"]
    Fast --> Out2["Final Answer Only"]

    style Param stroke-dasharray: 5 5
```

**Sources:**
- [README.md:47-51]()

---

## Deployment Framework Integration

The model is designed to be compatible with several high-performance inference frameworks. The repository provides specific implementation paths for the `minimax_m3_vl` architecture across these platforms.

### Supported Frameworks & Entities
*   **SGLang:** Optimized for high-throughput serving [README.md:62-62]().
*   **vLLM:** Utilizes PagedAttention and can be extended with MSA [README.md:64-64]().
*   **Hugging Face Transformers:** Implementation found under the `minimax_m3_vl` model type [README.md:66-66]().
*   **KTransformers:** Leverages the `kt-kernel` for specialized MSA acceleration [README.md:68-68]().

**Sources:**
- [README.md:60-71]()

---

# Page: Performance & Benchmarks

# Performance & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/benchmark.jpeg](figures/benchmark.jpeg)
- [figures/efficiency_gqa_vs_msa.png](figures/efficiency_gqa_vs_msa.png)

</details>



This page provides a technical overview of MiniMax-M3's performance metrics, efficiency benchmarks, and comparative analysis against previous generations. MiniMax-M3 is a large-scale Mixture-of-Experts (MoE) model with approximately 428B total parameters and 23B activated parameters [README.md:20-20](). It is specifically optimized for million-token context windows using native multimodality and sparse attention mechanisms.

## Benchmark Overview

MiniMax-M3 achieves frontier-level performance across a diverse set of benchmarks, particularly excelling in long-horizon agentic tasks, complex coding, and collaborative work ("cowork") scenarios [README.md:25-26](). 

The model's performance is characterized by:
*   **Native Multimodality:** Deep semantic fusion achieved through mixed-modality training from the initial stage [README.md:23-23]().
*   **Long Context Reasoning:** Stable performance up to 1M tokens [README.md:20-20]().
*   **Reasoning Flexibility:** Support for three distinct reasoning modes (`enabled`, `adaptive`, `disabled`) to balance between logic depth and inference latency [README.md:47-51]().

### Visualized Results
The following figures, included in the repository, detail the model's competitive standing:
*   `figures/benchmark.jpeg`: Comprehensive evaluation across standard LLM and VL benchmarks [README.md:29-29]().
*   `figures/efficiency_gqa_vs_msa.png`: Comparative efficiency data between standard Grouped-Query Attention (GQA) and MiniMax Sparse Attention (MSA) [README.md:37-37]().

## Efficiency Gains: M3 vs. M2

A core innovation in MiniMax-M3 is the **MiniMax Sparse Attention (MSA)** operator. MSA is designed to overcome the quadratic scaling limitations of traditional attention mechanisms in million-token contexts [README.md:32-34]().

Compared to the previous generation (MiniMax-M2), M3 demonstrates significant throughput improvements at the 1M token context limit:

| Metric | Improvement (vs. M2) |
| :--- | :--- |
| **Prefill Speedup** | 9× faster |
| **Decode Speedup** | 15× faster |
| **Compute per Token** | Reduced to 1/20 |

*Source: [README.md:24-24]()*

### Implementation Logic: MSA Efficiency
The efficiency gains are primarily driven by the reduction in attention compute and memory footprint. While standard GQA scales poorly with context length, MSA maintains model quality while drastically lowering the hardware requirements for long-context inference [README.md:34-34]().

#### Data Flow: Context Processing
The following diagram illustrates how the `MSA` operator integrates into the inference pipeline to achieve these speedups.

**Diagram: Inference Efficiency Data Flow**
```mermaid
graph TD
    subgraph "Input Processing"
        A["User Prompt (up to 1M tokens)"] --> B["Tokenization"]
    end

    subgraph "MiniMax-M3 Core (minimax_m3_vl)"
        B --> C["Prefill Phase (9x faster vs M2)"]
        C --> D["MiniMax Sparse Attention (MSA)"]
        D --> E["MoE Layers (~23B Activated Params)"]
        E --> F["Decode Phase (15x faster vs M2)"]
    end

    subgraph "Inference Optimization"
        F --> G["KV Cache (Reduced Footprint via MSA)"]
        G --> D
    end

    F --> H["Generated Response"]
```
*Sources: [README.md:20-24](), [README.md:32-34](), [README.md:66-66]()*

## Inference Framework Performance

MiniMax-M3 is supported by several high-performance inference frameworks. Each leverages different optimization strategies (such as PagedAttention or custom kernels) to serve the model's 428B parameters efficiently.

### Supported Frameworks and Integration
*   **SGLang:** Utilizes specialized cookbooks for autoregressive generation [README.md:62-62]().
*   **vLLM:** Employs optimized recipes for MoE serving [README.md:64-64]().
*   **KTransformers:** Uses the `kt-kernel` for accelerated local deployment [README.md:68-68]().
*   **Transformers:** Native integration via the `minimax_m3_vl` model class [README.md:66-66]().

### Recommended Hyperparameters
For optimal benchmark reproduction and generation quality, the following parameters are recommended [README.md:72-74]():
*   `temperature`: 1.0
*   `top_p`: 0.95
*   `top_k`: 40

**Diagram: Framework to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Inference Frameworks"
        SGL["SGLang"]
        VLLM["vLLM"]
        KT["KTransformers"]
        HF["Hugging Face Transformers"]
    end

    subgraph "Code Entities & Implementation"
        M3_VL["minimax_m3_vl (Model Class)"]
        MSA_OP["MSA (Sparse Attention Operator)"]
        KT_KRNL["kt-kernel (Custom Acceleration)"]
        THINK_PARAM["thinking (Reasoning Mode Parameter)"]
    end

    HF --- M3_VL
    KT --- KT_KRNL
    SGL --- THINK_PARAM
    VLLM --- MSA_OP
```
*Sources: [README.md:47-51](), [README.md:60-70]()*

## Performance Trade-offs: Reasoning Modes

The `thinking` parameter directly impacts the model's performance profile by adjusting the computational overhead dedicated to internal reasoning [README.md:47-47]().

1.  **`enabled`**: Maximum reasoning capability; higher latency, best for complex logic and coding [README.md:48-48]().
2.  **`adaptive`**: Balanced mode; the model decides when to allocate extra compute for reasoning [README.md:49-49]().
3.  **`disabled`**: Minimum latency; maximizes throughput for straightforward tasks [README.md:50-50]().

*Sources: [README.md:47-51]()*

---

# Page: Using MiniMax-M3

# Using MiniMax-M3

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



MiniMax-M3 is designed for versatile deployment, ranging from high-performance managed cloud environments to specialized local self-hosted setups. This page provides a high-level overview of the available access methods and the core parameters required to optimize the model's performance.

MiniMax-M3 is a native multimodal Mixture-of-Experts (MoE) model featuring ~428B total parameters and ~23B activated parameters [README.md:20-20](). It supports a 1M-token context window powered by MiniMax Sparse Attention (MSA) [README.md:24-24]().

### Access Method Overview

The following diagram illustrates the two primary pathways for interacting with MiniMax-M3: the managed **Cloud Path** via MiniMax platforms and the **Self-Hosted Path** using open-source inference frameworks.

**MiniMax-M3 Access Ecosystem**
```mermaid
graph TD
    subgraph "Cloud Path (Managed)"
        A["MiniMax Agent (agent.minimax.io)"] --> C["MiniMax-M3 Model"]
        B["MiniMax API (platform.minimax.io)"] --> C
    end

    subgraph "Self-Hosted Path (Local)"
        D["Hugging Face / ModelScope"] -- "hf download" --> E["Local Model Weights"]
        E --> F["Inference Frameworks"]
        F --> G["SGLang"]
        F --> H["vLLM"]
        F --> I["KTransformers"]
        F --> J["Transformers (minimax_m3_vl)"]
        F --> K["unsloth"]
    end

    C --- L["Natural Language Space"]
    G --- L
    H --- L
    I --- L
    J --- L
    K --- L
```
Sources: [README.md:7-15](), [README.md:44-45](), [README.md:54-70]()

---

## Hosted Access: API & Agent

For users seeking immediate access without infrastructure overhead, MiniMax provides hosted interfaces. These platforms support the model's advanced reasoning capabilities and native multimodality.

### Reasoning Modes
A key feature of the hosted MiniMax-M3 is the `thinking` parameter, which controls the model's internal reasoning process [README.md:47-47]():
*   **`enabled`**: Reasoning is always active for complex problem-solving [README.md:48-48]().
*   **`adaptive`**: The model autonomously decides when reasoning steps are necessary [README.md:49-49]().
*   **`disabled`**: Minimizes latency for straightforward tasks [README.md:50-50]().

For detailed implementation guides and platform-specific features, see **[Hosted Access: API & Agent](#2.1)**.

Sources: [README.md:44-50]()

---

## Local Deployment & Inference Frameworks

MiniMax-M3 supports local execution across several leading inference engines. This is the recommended path for developers requiring data sovereignty or custom integration into local pipelines.

### Deployment Workflow
The deployment process typically involves downloading weights from Hugging Face or ModelScope and configuring a supported backend [README.md:54-58]().

**Local Inference Architecture**
```mermaid
graph LR
    subgraph "Model Assets"
        Weights["MiniMaxAI/MiniMax-M3"]
    end

    subgraph "Inference Framework Space"
        SGL["SGLang"]
        VLM["vLLM"]
        KT["KTransformers (kt-kernel)"]
        HF["Transformers (minimax_m3_vl)"]
    end

    Weights --> SGL
    Weights --> VLM
    Weights --> KT
    Weights --> HF

    SGL --> Out["Output Tokens"]
    VLM --> Out
    KT --> Out
    HF --> Out
```
Sources: [README.md:57-57](), [README.md:62-70]()

### Recommended Hyperparameters
Regardless of the framework chosen, the following inference parameters are recommended for optimal output quality [README.md:74-74]():
*   **Temperature**: `1.0`
*   **Top_p**: `0.95`
*   **Top_k**: `40`

For step-by-step setup instructions and framework-specific recipes, see **[Local Deployment & Inference Frameworks](#2.2)**.

Sources: [README.md:60-74]()

---

# Page: Hosted Access: API & Agent

# Hosted Access: API & Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides technical guidance on accessing MiniMax-M3 through MiniMax's managed infrastructure. Users can interact with the model via the **MiniMax Agent** (a web-based interface for end-users) or the **MiniMax API** (for programmatic integration). This section details the available reasoning modes and recommended inference configurations for optimal model performance.

## Access Channels

MiniMax-M3 is accessible through two primary hosted environments:

1.  **MiniMax Agent**: A consumer-facing platform located at [agent.minimax.io](https://agent.minimax.io/) designed for direct interaction, agentic workflows, and testing model capabilities without code [README.md:7-7]().
2.  **MiniMax API**: A developer platform located at [platform.minimax.io](https://platform.minimax.io/) that provides RESTful endpoints for integrating MiniMax-M3 into third-party applications [README.md:8-8]().

### Integration Workflow

The following diagram illustrates the data flow from a client application to the MiniMax-M3 model via the hosted API infrastructure.

**Hosted Request Lifecycle**
```mermaid
graph TD
    subgraph "Client Space"
        A["User Application"] -- "HTTP POST /text-generation" --> B["MiniMax API Gateway"]
    end

    subgraph "MiniMax Platform Space"
        B -- "Validate API Key" --> C{"Routing Logic"}
        C -- "thinking: enabled/adaptive" --> D["Reasoning Engine"]
        C -- "thinking: disabled" --> E["Direct Inference"]
        
        D -- "Chain of Thought" --> F["MiniMax-M3 Core"]
        E -- "Prompt" --> F
        
        F -- "1M Context MSA" --> G["Output Generation"]
    end

    G -- "JSON Response" --> A
```
**Sources:** [README.md:20-25](), [README.md:44-50]()

---

## Reasoning Modes (`thinking` parameter)

A key feature of MiniMax-M3 in hosted environments is the ability to control the model's internal reasoning process. This is managed via the `thinking` parameter, which influences how the model processes complex queries before generating a final response [README.md:47-47]().

| Mode | Description | Ideal Use Case |
| :--- | :--- | :--- |
| `enabled` | Reasoning is always active. The model will perform internal "Chain of Thought" for every request. | Complex math, logic puzzles, and deep architectural coding tasks [README.md:48-48](). |
| `adaptive` | The model automatically decides whether the query requires additional reasoning steps. | General-purpose chatbots and assistant applications where query complexity varies [README.md:49-49](). |
| `disabled` | Reasoning is bypassed to provide the fastest possible response. | Simple data extraction, summarization, and low-latency chat requirements [README.md:50-50](). |

**Sources:** [README.md:47-50]()

---

## Recommended Inference Hyperparameters

To achieve frontier-level performance in coding and coworking tasks, the MiniMax team recommends specific sampling parameters for the hosted API [README.md:25-25](). These parameters balance creativity with factual consistency.

### Parameter Configuration Table

| Parameter | Recommended Value | Role |
| :--- | :--- | :--- |
| `temperature` | `1.0` | Controls randomness. Higher values increase diversity; `1.0` is the tuned baseline for M3 [README.md:74-74](). |
| `top_p` | `0.95` | Nucleus sampling threshold. Limits the cumulative probability of the next-token candidates [README.md:74-74](). |
| `top_k` | `40` | Limits the vocabulary to the top K most likely tokens, reducing the "long tail" of low-probability tokens [README.md:74-74](). |

**Sources:** [README.md:72-74]()

---

## Architecture and Entity Mapping

The hosted service abstracts the underlying complexity of the MiniMax Sparse Attention (MSA) and the Mixture-of-Experts (MoE) architecture. The following diagram maps the high-level API concepts to the model's structural components.

**API-to-Model Entity Mapping**
```mermaid
graph LR
    subgraph "API Parameter Space"
        P1["'thinking' parameter"]
        P2["'temperature=1.0'"]
        P3["'top_p=0.95'"]
    end

    subgraph "Model Entity Space"
        M1["MoE Router (~23B activated)"]
        M2["MSA (MiniMax Sparse Attention)"]
        M3["1M Context Window"]
    end

    P1 -.-> M1
    P2 -.-> M2
    P3 -.-> M2
    M2 === M3
```
**Sources:** [README.md:20-24](), [README.md:32-34](), [README.md:72-74]()

---

## Technical Support & Feedback

For issues specifically related to the hosted API or Agent (e.g., authentication errors, rate limiting, or platform-specific regressions), users should utilize the following channels:

*   **Developer Documentation**: [platform.minimax.io/docs](https://platform.minimax.io/docs/guides/text-generation) [README.md:8-8]()
*   **Direct Support**: Contact [model@minimax.io](mailto:model@minimax.io) for enterprise-level inquiries [README.md:78-78]()
*   **Community**: The WeChat and Discord channels provide real-time updates on platform status and API changes [README.md:12-13]().

**Sources:** [README.md:8-13](), [README.md:78-78]()

---

# Page: Local Deployment & Inference Frameworks

# Local Deployment & Inference Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/04-deployment.yml](.github/ISSUE_TEMPLATE/04-deployment.yml)
- [README.md](README.md)

</details>



This page provides a technical guide for downloading MiniMax-M3 weights and deploying the model locally. MiniMax-M3 is a Mixture-of-Experts (MoE) model with approximately 428B total parameters and 23B activated parameters [README.md:20-20](). It utilizes MiniMax Sparse Attention (MSA) to handle context windows up to 1M tokens efficiently [README.md:24-24]().

## Model Acquisition

The model weights are hosted on Hugging Face. To begin local deployment, download the repository to a local directory.

```bash
hf download MiniMaxAI/MiniMax-M3 --local-dir MiniMax-M3
```
[README.md:54-58]()

### Weights and Metadata Distribution
The following diagram illustrates the relationship between the downloaded assets and the inference engines.

**Data Flow: From Model Hub to Local Inference**
```mermaid
graph TD
    subgraph "Hugging_Face_Hub"
        HF_M3["MiniMaxAI/MiniMax-M3"]
    end

    subgraph "Local_Storage"
        DIR["./MiniMax-M3/"]
        W["Weights (SafeTensors)"]
        C["config.json"]
        T["tokenizer.json"]
    end

    subgraph "Inference_Frameworks"
        SGL["SGLang"]
        VLLM["vLLM"]
        TR["Transformers (minimax_m3_vl)"]
        KT["KTransformers (kt-kernel)"]
        UN["Unsloth"]
    end

    HF_M3 -- "hf download" --> DIR
    DIR --> W
    DIR --> C
    DIR --> T
    W & C & T --> SGL
    W & C & T --> VLLM
    W & C & T --> TR
    W & C & T --> KT
    W & C & T --> UN
```
**Sources:** [README.md:54-71]()

## Supported Inference Frameworks

MiniMax-M3 is supported by several high-performance inference backends. Each framework targets specific use cases, such as high-throughput serving, low-latency research, or memory-efficient CPU/GPU hybrid execution.

| Framework | Primary Use Case | Reference |
| :--- | :--- | :--- |
| **SGLang** | High-throughput autoregressive serving | [SGLang Cookbook](https://docs.sglang.io/cookbook/autoregressive/MiniMax/MiniMax-M3) |
| **vLLM** | Production-grade LLM serving with PagedAttention | [vLLM Recipes](https://recipes.vllm.ai/MiniMaxAI/MiniMax-M3) |
| **Transformers** | Research and standard Hugging Face integration | [minimax_m3_vl Docs](https://huggingface.co/docs/transformers/model_doc/minimax_m3_vl) |
| **KTransformers** | Optimized kernels (kt-kernel) for MoE efficiency | [KTransformers Tutorial](https://github.com/kvcache-ai/ktransformers/blob/main/doc/en/kt-kernel/MiniMax-M3-Tutorial.md) |
| **Unsloth** | Fast, memory-efficient fine-tuning and inference | [Unsloth Tutorial](https://unsloth.ai/docs/models/minimax-m3) |

**Sources:** [README.md:60-71]()

## Recommended Inference Configuration

To achieve optimal output quality, the following hyperparameters are recommended for all local deployment frameworks:

*   **Temperature**: `1.0`
*   **Top-P**: `0.95`
*   **Top-K**: `40`

[README.md:72-74]()

## Implementation Mapping: Framework to Code Space

When deploying MiniMax-M3, the frameworks interface with the model's MoE architecture and Sparse Attention mechanism. The diagram below maps the conceptual deployment components to the system identifiers used in bug reporting and configuration.

**System Mapping: Deployment Frameworks and Feedback Channels**
```mermaid
graph LR
    subgraph "Deployment_Logic"
        SGL["SGLang"]
        VLLM["vLLM"]
        HF_TR["Transformers"]
        NIM["NVIDIA NIM"]
        MS["ModelScope"]
    end

    subgraph "Issue_Tracking_Entity"
        DT[".github/ISSUE_TEMPLATE/04-deployment.yml"]
        L1["label: deployment"]
        L2["label: m2.7-feedback"]
    end

    SGL -- "framework option" --> DT
    VLLM -- "framework option" --> DT
    HF_TR -- "framework option" --> DT
    NIM -- "framework option" --> DT
    MS -- "framework option" --> DT

    DT -- "triggers" --> L1
    DT -- "triggers" --> L2
```
**Sources:** [.github/ISSUE_TEMPLATE/04-deployment.yml:1-17]()

## Deployment Troubleshooting

When encountering issues during local setup, users are encouraged to provide detailed environmental context. The deployment feedback loop requires the following technical details:

1.  **Framework Version**: Specific version (e.g., `vllm 0.6.3` or `sglang 0.4.1`) [.github/ISSUE_TEMPLATE/04-deployment.yml:21-26]().
2.  **Hardware Configuration**: GPU topology (e.g., `8x H100 80GB` or `single A100`) [.github/ISSUE_TEMPLATE/04-deployment.yml:28-33]().
3.  **Launch Command**: The full shell command or configuration file used to initialize the model [.github/ISSUE_TEMPLATE/04-deployment.yml:35-40]().
4.  **Error Logs**: Stack traces, Out-of-Memory (OOM) details, or unexpected latency numbers [.github/ISSUE_TEMPLATE/04-deployment.yml:42-48]().

**Sources:** [.github/ISSUE_TEMPLATE/04-deployment.yml:1-55]()

---

# Page: Community & Feedback

# Community & Feedback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)

</details>



The MiniMax-M3 project prioritizes structured feedback to iterate on its large-scale MoE architecture and native multimodal capabilities. This page serves as a high-level guide for engaging with the MiniMax team, reporting technical issues, and contributing to the model's roadmap. 

Engagement is categorized into formal GitHub issue tracking for technical regressions and community-led discussions for general support. To maintain high-quality signal for the engineering team, blank issues are disabled in the repository [.github/ISSUE_TEMPLATE/config.yml:1-1](), requiring all reports to follow predefined schemas.

### Feedback Ecosystem Overview

The following diagram illustrates how user feedback flows from the "Natural Language Space" (Community Channels) into the "Code Entity Space" (GitHub Workflows and Labels).

**Feedback Flow Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space (Community)"
        WC["WeChat Community"]
        DC["Discord Community"]
        EM["model@minimax.io"]
    end

    subgraph "Code Entity Space (GitHub Infrastructure)"
        direction TB
        CFG[".github/ISSUE_TEMPLATE/config.yml"]
        T1["01-bug-report.yml"]
        T2["02-capability-request.yml"]
        T3["03-benchmark-gap.yml"]
        T4["04-deployment.yml"]
        
        L1["label: m2.7-feedback"]
        L2["label: m3-wishlist"]
        L3["label: deployment-issue"]
    end

    WC -.-> CFG
    DC -.-> CFG
    EM -.-> CFG
    
    CFG --> T1
    CFG --> T2
    CFG --> T3
    CFG --> T4

    T1 --> L1
    T2 --> L2
    T3 --> L2
    T4 --> L3
```
**Sources:** [.github/ISSUE_TEMPLATE/config.yml:1-12]()

---

### Bug Reporting & Deployment Issues
Technical issues are split between model regressions and environment-specific deployment failures. If you encounter a performance drop compared to previous versions (M2.7) or unexpected model behavior, use the `01-bug-report.yml` template. For issues specifically related to running the model on local hardware or within specific inference frameworks (SGLang, vLLM, etc.), use the `04-deployment.yml` workflow.

These reports are triaged using specific labels like `m2.7-feedback` to ensure the core model team can distinguish between software bugs and architectural regressions.

For details, see [Bug Reporting & Deployment Issues](#3.1).

**Sources:** [.github/ISSUE_TEMPLATE/config.yml:1-1]()

---

### Capability Requests & Benchmark Gaps
MiniMax-M3 is continuously evolving. Users can influence the development roadmap by submitting:
*   **Capability Requests**: Suggestions for new model features or domain-specific improvements using `02-capability-request.yml`.
*   **Benchmark Gaps**: Reports identifying areas where M3 performance does not align with expected benchmarks or where evaluation datasets are missing, using `03-benchmark-gap.yml`.

These submissions are categorized under the `m3-wishlist` label to help the engineering team prioritize future training runs and fine-tuning stages.

For details, see [Capability Requests & Benchmark Gaps](#3.2).

**Sources:** [.github/ISSUE_TEMPLATE/config.yml:1-1]()

---

### Community Channels & Contact
For discussions that do not fit into a structured bug report or feature request, MiniMax maintains several community-facing channels. These are the primary venues for general questions, troubleshooting, and networking with other developers.

**Community Channel Mapping**
| Channel | Purpose | Primary Language |
| :--- | :--- | :--- |
| **WeChat Community** | General discussion and FAQ | Chinese |
| **Discord Community** | Technical support and community projects | English |
| **Model Team Email** | Private feedback, partnerships, and evaluation requests | Any |

The repository configuration explicitly points users to these resources via `contact_links` to prevent the issue tracker from becoming a general discussion forum.

**Community-to-Code Interaction**
```mermaid
graph LR
    subgraph "External Channels"
        "WeChat"
        "Discord"
        "Email"
    end

    subgraph "Repository Policy"
        P1["blank_issues_enabled: false"]
        P2["contact_links"]
    end

    "WeChat" --> P2
    "Discord" --> P2
    "Email" --> P2
    P2 -- "Redirects Users" --> P1
```

For details, see [Community Channels & Contact](#3.3).

**Sources:** [.github/ISSUE_TEMPLATE/config.yml:1-12]()

---

# Page: Bug Reporting & Deployment Issues

# Bug Reporting & Deployment Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/01-bug-report.yml](.github/ISSUE_TEMPLATE/01-bug-report.yml)
- [.github/ISSUE_TEMPLATE/04-deployment.yml](.github/ISSUE_TEMPLATE/04-deployment.yml)

</details>



This page outlines the technical procedures for reporting regressions, unexpected model behaviors, and infrastructure deployment problems encountered when using MiniMax-M2.7 or preparing for MiniMax-M3. The repository utilizes a structured GitHub Issue template system to ensure that engineering teams receive the necessary telemetry, environment details, and reproduction steps to resolve issues across diverse inference frameworks.

## 1. M2.7 Bug Reporting Workflow

The primary mechanism for improving MiniMax-M3 is the identification of regressions or logical failures in the M2.7 series. The `01-bug-report.yml` template is designed to capture high-fidelity reproduction data for the model's reasoning and output quality.

### Data Flow for Bug Reports
When a user submits a bug report, the data is categorized to assist in the `m2.7-feedback` triage workflow. The system differentiates between the "Inference Path" (the software stack) and the "Prompt Trajectory" (the logical input).

**Model Bug Submission Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User observes 'Unexpected Behavior'"]
        Expected["'Expected Behavior' description"]
    end

    subgraph "Code Entity Space (.github/ISSUE_TEMPLATE/01-bug-report.yml)"
        Template["01-bug-report.yml"]
        Surface["id: surface (Dropdown)"]
        Params["id: params (Input)"]
        Prompt["id: prompt (Textarea)"]
        Labels["labels: ['bug', 'm2.7-feedback']"]
    end

    User --> Template
    Template --> Surface
    Template --> Params
    Template --> Prompt
    Template --> Expected
    Template --> Labels
```
**Sources:** [ .github/ISSUE_TEMPLATE/01-bug-report.yml:1-53 ]()

### Required Technical Fields
To ensure a bug is actionable, the following fields must be populated in the `01-bug-report.yml` form:
*   **Inference Path (`surface`):** Users must select the specific entry point, such as `MiniMax API`, `SGLang`, `vLLM`, or `Transformers` [ .github/ISSUE_TEMPLATE/01-bug-report.yml:11-22 ]().
*   **Inference Parameters (`params`):** Critical for reproducing stochastic issues. Includes `temperature`, `top_p`, and `top_k` [ .github/ISSUE_TEMPLATE/01-bug-report.yml:26-30 ]().
*   **Prompt / Input (`prompt`):** The minimal prompt or conversation trajectory that triggers the issue [ .github/ISSUE_TEMPLATE/01-bug-report.yml:34-38 ]().

## 2. Deployment & Infrastructure Issues

Deployment issues focus on the execution environment rather than the model's linguistic output. This includes Out-of-Memory (OOM) errors, latency spikes, and framework-specific compatibility issues.

### Framework Triage
The `04-deployment.yml` template tracks issues across the supported inference ecosystem. The workflow is tagged with the `deployment` label to separate infrastructure tickets from model logic tickets.

**Deployment Problem Mapping**
```mermaid
graph LR
    subgraph "Hardware & Environment"
        HW["Hardware (e.g. 8x H100)"]
        Ver["Framework Version"]
    end

    subgraph "Execution Entity (.github/ISSUE_TEMPLATE/04-deployment.yml)"
        Cmd["id: command (Shell Script)"]
        Err["id: error (Logs/Traces)"]
        Work["id: workaround (Text)"]
    end

    HW --> Cmd
    Ver --> Cmd
    Cmd --> Err
    Err --> Work
```
**Sources:** [ .github/ISSUE_TEMPLATE/04-deployment.yml:21-53 ]()

### Deployment Metadata Requirements
Reports filed under `04-deployment.yml` require specific technical context to debug hardware-software interactions:
*   **Inference Framework:** Selection of the backend (e.g., `NVIDIA NIM`, `ModelScope`, `vLLM`) [ .github/ISSUE_TEMPLATE/04-deployment.yml:7-17 ]().
*   **Launch Command (`command`):** The exact shell command or configuration file used to initialize the model server [ .github/ISSUE_TEMPLATE/04-deployment.yml:35-38 ]().
*   **Error Logs (`error`):** Raw stack traces, OOM details, or latency numbers [ .github/ISSUE_TEMPLATE/04-deployment.yml:42-46 ]().

## 3. Triage & Labeling System

The repository uses a standardized labeling system to route issues to the appropriate engineering sub-teams.

| Label | Purpose | Associated Template |
| :--- | :--- | :--- |
| `bug` | Confirmed regression or logic error in M2.7. | `01-bug-report.yml` |
| `deployment` | Issues related to running the model on specific hardware/frameworks. | `04-deployment.yml` |
| `m2.7-feedback` | General tag for all feedback intended to inform M3 development. | All feedback templates |

**Sources:** [ .github/ISSUE_TEMPLATE/01-bug-report.yml:4 ](), [ .github/ISSUE_TEMPLATE/04-deployment.yml:4 ]()

## 4. Submission Guidelines

To expedite the resolution of issues:
1.  **Isolate the Issue:** For bug reports, provide the most minimal prompt possible [ .github/ISSUE_TEMPLATE/01-bug-report.yml:37 ]().
2.  **Provide Environment Context:** For deployment issues, specify hardware (e.g., `8x H100 80GB`) and framework versions (e.g., `vllm 0.6.3`) [ .github/ISSUE_TEMPLATE/04-deployment.yml:21-31 ]().
3.  **Document Workarounds:** If a temporary fix was found (e.g., reducing `max_model_len`), include it in the `workaround` field [ .github/ISSUE_TEMPLATE/04-deployment.yml:50-53 ]().

**Sources:** [ .github/ISSUE_TEMPLATE/01-bug-report.yml:1-60 ](), [ .github/ISSUE_TEMPLATE/04-deployment.yml:1-55 ]()

---

# Page: Capability Requests & Benchmark Gaps

# Capability Requests & Benchmark Gaps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/02-capability-request.yml](.github/ISSUE_TEMPLATE/02-capability-request.yml)
- [.github/ISSUE_TEMPLATE/03-benchmark-gap.yml](.github/ISSUE_TEMPLATE/03-benchmark-gap.yml)

</details>



This page outlines the structured process for the community to influence the development of MiniMax-M3 by reporting functional limitations in the current generation (M2.7) and identifying evaluation discrepancies. The engineering team utilizes these reports to prioritize the M3 roadmap and refine model alignment.

## Capability Request Framework

Capability requests are handled via a dedicated GitHub Issue template designed to capture concrete workloads rather than abstract feature requests. This process ensures that the development team has actionable data to improve M3's performance in specific domains.

### Taxonomy of Capability Areas
When submitting a request, users must categorize the issue into one of the following areas defined in the template `id: area` [[.github/ISSUE_TEMPLATE/02-capability-request.yml:11-28]]():

| Area | Description |
| :--- | :--- |
| **Agentic Frameworks** | Agent harness, Agent Teams, and multi-agent coordination. |
| **Skills & Tools** | Dynamic tool search and complex Tool calling. |
| **Engineering** | Software engineering tasks (SWE-bench, VIBE, NL2Repo). |
| **Professional Productivity** | Work with Word, Excel, PPT, and GDPval benchmarks. |
| **Core Reasoning** | Long context handling, Mathematics, and Multilingual support. |
| **Safety & Persona** | Character/entertainment nuances and safety alignment. |

### Submission Workflow
Requests are automatically tagged with the `m3-wishlist` label [[.github/ISSUE_TEMPLATE/02-capability-request.yml:4-4]](). The template requires users to contrast current M2.7 failures against desired M3 outcomes [[.github/ISSUE_TEMPLATE/02-capability-request.yml:30-42]]().

**Capability Request Data Flow**

```mermaid
graph TD
    User["Community User"] -- "Submits 02-capability-request.yml" --> Issue["GitHub Issue [M3 Request]"]
    Issue -- "Auto-Label" --> Label["label: m3-wishlist"]
    
    subgraph "Issue Template Fields"
        Field1["id: area (Dropdown)"]
        Field2["id: problem (Textarea)"]
        Field3["id: desired (Textarea)"]
    end
    
    Issue --> Field1
    Issue --> Field2
    Issue --> Field3
    
    Field1 --> Priority["M3 Roadmap Prioritization"]
    Field2 --> Bench["Benchmark Creation"]
    Field3 --> Eval["Evaluation Criteria"]
```
**Sources:** [[.github/ISSUE_TEMPLATE/02-capability-request.yml:1-50]]()

---

## Benchmark & Evaluation Gaps

Benchmark gap reports are used to track instances where M2.7 underperforms compared to state-of-the-art (SOTA) models or internal expectations. These reports provide the quantitative basis for M3's performance targets.

### Evaluation Data Structure
The `03-benchmark-gap.yml` template enforces a strict schema to ensure reproducibility [[.github/ISSUE_TEMPLATE/03-benchmark-gap.yml:5-41]]():

1.  **Benchmark Identification**: Users provide the name (e.g., SWE-Pro, Toolathon) and the current M2.7 score vs. a reference model (e.g., Opus) [[.github/ISSUE_TEMPLATE/03-benchmark-gap.yml:7-17]]().
2.  **Environment Setup**: A detailed description of the inference path, parameters, and prompt templates used during the evaluation [[.github/ISSUE_TEMPLATE/03-benchmark-gap.yml:21-26]]().
3.  **Failure Mode Analysis**: Identification of specific items or error categories where the model fails [[.github/ISSUE_TEMPLATE/03-benchmark-gap.yml:28-33]]().

### Labeling and Triage
Benchmark gaps are labeled with `m2.7-feedback` and `evaluation` [[.github/ISSUE_TEMPLATE/03-benchmark-gap.yml:4-4]](). This distinguishes them from general bug reports and directs them to the evaluation and alignment teams.

**Benchmark Gap Analysis Logic**

```mermaid
graph LR
    subgraph "Input Space (03-benchmark-gap.yml)"
        B_Name["id: benchmark"]
        B_Score["id: score"]
        B_Setup["id: setup"]
        B_Fail["id: failure"]
    end

    subgraph "Engineering Action"
        Analyze["Analyze Failure Modes"]
        Repro["Reproduction in Scaffold"]
        Target["Set M3 Performance Target"]
    end

    B_Name --> Target
    B_Score --> Target
    B_Setup --> Repro
    B_Fail --> Analyze
    Repro --> Analyze
```
**Sources:** [[.github/ISSUE_TEMPLATE/03-benchmark-gap.yml:1-41]]()

---

## Technical Summary of Issue Templates

The repository utilizes YAML-based issue forms to maintain high data quality for the engineering team.

| Template File | Purpose | Primary Labels | Key Code Entities |
| :--- | :--- | :--- | :--- |
| `02-capability-request.yml` | Feature/Skill requests for M3 | `m3-wishlist`, `enhancement` | `id: area`, `id: problem` |
| `03-benchmark-gap.yml` | Comparative eval performance | `m2.7-feedback`, `evaluation` | `id: benchmark`, `id: setup` |

**Sources:** [[.github/ISSUE_TEMPLATE/02-capability-request.yml:1-4]](), [[.github/ISSUE_TEMPLATE/03-benchmark-gap.yml:1-4]]()

---

# Page: Community Channels & Contact

# Community Channels & Contact

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)

</details>



This page provides a technical overview of the support ecosystem for the MiniMax-M3 repository. It details the official communication channels, the repository's issue management policy, and the routing logic for technical feedback and community engagement.

## Issue Management Policy

The MiniMax-M3 repository enforces a structured feedback loop by disabling unstructured communication within the GitHub interface. This ensures that all technical reports are categorized and contain the necessary metadata for the engineering team to reproduce issues or evaluate requests.

### Configuration of GitHub Issues
The repository configuration explicitly prevents the creation of "blank" or unstructured issues [`.github/ISSUE_TEMPLATE/config.yml`:1](). This policy forces users to utilize the predefined templates (Bug Reports, Capability Requests, Benchmark Gaps, or Deployment Issues) or transition to external community channels for general discussion.

### Communication Flow Diagram
The following diagram illustrates how user inquiries are routed between the GitHub "Code Entity Space" and the "Natural Language Space" of community platforms.

**Diagram: Feedback Routing & Entity Mapping**
```mermaid
graph TD
    User["User/Developer"] -- "Structured Feedback" --> GitHub["GitHub Issue Templates"]
    User -- "Unstructured Discussion" --> Community["Community Channels"]

    subgraph "Code Entity Space (GitHub)"
        GitHub --> T1["01-bug-report.yml"]
        GitHub --> T2["02-capability-request.yml"]
        GitHub --> T3["03-benchmark-gap.yml"]
        GitHub --> T4["04-deployment.yml"]
        Config["config.yml"] -- "blank_issues_enabled: false" --> GitHub
    end

    subgraph "Natural Language Space (External)"
        Community --> WeChat["WeChat (Chinese-speaking)"]
        Community --> Discord["Discord (English-speaking)"]
        Community --> Email["Direct Email (Model Team)"]
    end

    style Config stroke-dasharray: 5 5
```
Sources: [`.github/ISSUE_TEMPLATE/config.yml`:1-11]()

---

## Community Support Channels

For inquiries that do not fit the structured technical templates, MiniMax provides three primary external channels. These are defined in the repository's contact configuration [`.github/ISSUE_TEMPLATE/config.yml`:2-11]().

### 1. WeChat Community
*   **Target Audience:** Chinese-speaking developers and users.
*   **Purpose:** Real-time discussion, FAQ support, and local ecosystem integration.
*   **Implementation:** Linked via the MiniMax Platform documentation contact page [`.github/ISSUE_TEMPLATE/config.yml`:3-5]().

### 2. Discord Community
*   **Target Audience:** English-speaking developers and the global AI research community.
*   **Purpose:** Technical support for inference frameworks (vLLM, SGLang, etc.), community-led troubleshooting, and global announcements.
*   **Implementation:** Accessible via the official invite link [`.github/ISSUE_TEMPLATE/config.yml`:6-8]().

### 3. Direct Email Contact
*   **Target Audience:** Partners, enterprise users, and researchers.
*   **Purpose:** Private feedback, partnership inquiries, or sensitive evaluation requests that cannot be shared publicly.
*   **Address:** `model@minimax.io` [`.github/ISSUE_TEMPLATE/config.yml`:9-11]().

---

## Channel Selection Logic

The following table serves as a guide for selecting the appropriate channel based on the nature of the inquiry.

| Inquiry Type | Preferred Channel | Implementation Entity |
| :--- | :--- | :--- |
| **Code Regressions** | GitHub Issues | `01-bug-report.yml` |
| **Inference Errors** | GitHub Issues | `04-deployment.yml` |
| **General Q&A** | Discord / WeChat | `contact_links` in `config.yml` |
| **Partnerships** | Email | `mailto:model@minimax.io` |
| **Feature Requests** | GitHub Issues | `02-capability-request.yml` |

**Diagram: Technical Support Data Flow**
```mermaid
flowchart LR
    subgraph "Input Source"
        Dev["Developer"]
    end

    subgraph "Processing Logic (config.yml)"
        direction TB
        Check{Is it a Bug?}
        Check -- "Yes" --> GitHubFlow["GitHub Issue Template"]
        Check -- "No" --> ExternalFlow["External Link"]
    end

    subgraph "Resolution Targets"
        GitHubFlow --> Repo["minimax-m3-repo"]
        ExternalFlow --> Discord["Discord Server"]
        ExternalFlow --> WeChat["WeChat Platform"]
        ExternalFlow --> SMTP["model@minimax.io"]
    end
```
Sources: [`.github/ISSUE_TEMPLATE/config.yml`:1-11]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/01-bug-report.yml](.github/ISSUE_TEMPLATE/01-bug-report.yml)
- [.github/ISSUE_TEMPLATE/02-capability-request.yml](.github/ISSUE_TEMPLATE/02-capability-request.yml)
- [.github/ISSUE_TEMPLATE/03-benchmark-gap.yml](.github/ISSUE_TEMPLATE/03-benchmark-gap.yml)
- [.github/ISSUE_TEMPLATE/04-deployment.yml](.github/ISSUE_TEMPLATE/04-deployment.yml)
- [README.md](README.md)
- [figures/efficiency_gqa_vs_msa.png](figures/efficiency_gqa_vs_msa.png)

</details>



This glossary provides technical definitions for model architecture components, inference parameters, benchmarking terms, and GitHub project management labels specific to the MiniMax-M3 ecosystem. It serves as a central reference for engineers and contributors to ensure consistent terminology across the codebase and community discussions.

## Model Architecture & Core Technology

The MiniMax-M3 architecture is a Mixture-of-Experts (MoE) model designed for native multimodality and extreme context lengths.

| Term | Definition | Implementation Detail |
| :--- | :--- | :--- |
| **MiniMax Sparse Attention (MSA)** | A high-performance sparse attention operator designed for million-token contexts. | Replaces standard Attention/GQA to reduce compute/memory footprint. [README.md:32-34]() |
| **Native Multimodality** | A training approach where the model undergoes mixed-modality training from the first step. | Enables semantic fusion across text, image, and video. [README.md:23-23]() |
| **MoE (Mixture-of-Experts)** | A sparse model architecture where only a subset of parameters is activated per token. | M3 has ~428B total parameters with ~23B activated parameters. [README.md:20-20]() |
| **Context Scaling** | The ability of the model to maintain performance and efficiency as input length increases. | M3 supports up to 1M tokens. [README.md:20-20]() |

### Technology Mapping: Attention Mechanisms
The following diagram illustrates the relationship between the conceptual "Natural Language Space" of user requirements and the "Code Entity Space" of the MSA implementation.

**Title: MSA Implementation Logic**
```mermaid
graph TD
    subgraph "Natural Language Space (Requirements)"
        REQ1["1M Token Context"]
        REQ2["High Decoding Speed"]
        REQ3["Low Memory Footprint"]
    end

    subgraph "Code Entity Space (Implementation)"
        MSA_OP["MiniMax Sparse Attention (MSA)"]
        GQA_COMP["GQA (Baseline Comparison)"]
        EFF_FIG["figures/efficiency_gqa_vs_msa.png"]
    end

    REQ1 --> MSA_OP
    REQ2 --> MSA_OP
    REQ3 --> MSA_OP
    MSA_OP -.->|Performance Benchmark| GQA_COMP
    GQA_COMP -.->|Visualized in| EFF_FIG
```
**Sources:** [README.md:24-38](), [figures/efficiency_gqa_vs_msa.png:1-1]()

## Inference & Deployment Terms

### Reasoning Modes
MiniMax-M3 introduces a `thinking` parameter to control internal reasoning processes during inference [README.md:47-47]().

*   **`enabled`**: Reasoning is always active for every request. [README.md:48-48]()
*   **`adaptive`**: The model autonomously decides if a query requires additional reasoning steps. [README.md:49-49]()
*   **`disabled`**: Reasoning is bypassed to prioritize low latency and high throughput. [README.md:50-50]()

### Inference Frameworks
The following identifiers are used to categorize deployment paths in issue reports and documentation:

*   **SGLang**: Optimized serving framework with a specific MiniMax-M3 cookbook. [README.md:62-62](), [.github/ISSUE_TEMPLATE/04-deployment.yml:11-11]()
*   **vLLM**: High-throughput serving engine using specific M3 recipes. [README.md:64-64](), [.github/ISSUE_TEMPLATE/04-deployment.yml:12-12]()
*   **minimax_m3_vl**: The Hugging Face Transformers implementation identifier for M3. [README.md:66-66]()
*   **kt-kernel**: The KTransformers kernel used for local M3 acceleration. [README.md:68-68]()
*   **NVIDIA NIM**: A deployment path supported for enterprise inference. [.github/ISSUE_TEMPLATE/04-deployment.yml:14-14]()

### Recommended Hyperparameters
Standard values for optimal model performance:
*   `temperature`: 1.0 [README.md:74-74]()
*   `top_p`: 0.95 [README.md:74-74]()
*   `top_k`: 40 [README.md:74-74]()

**Sources:** [README.md:47-74](), [.github/ISSUE_TEMPLATE/04-deployment.yml:7-17]()

## GitHub Workflow & Project Labels

The repository uses specific labels and templates to triage feedback between the current stable version (M2.7) and the next-generation M3.

### Workflow Labels
| Label | Description | Associated Template |
| :--- | :--- | :--- |
| `m2.7-feedback` | Used for bugs, regressions, or performance gaps identified in the M2.7 model. | `01-bug-report.yml`, `03-benchmark-gap.yml`, `04-deployment.yml` |
| `m3-wishlist` | Used for feature requests or capabilities that should be prioritized for M3 development. | `02-capability-request.yml` |
| `bug` | Confirmed technical errors or regressions. | `01-bug-report.yml` |
| `enhancement` | Requests for new features or improved capabilities. | `02-capability-request.yml` |
| `evaluation` | Reports concerning model scores on specific datasets. | `03-benchmark-gap.yml` |

### System Feedback Mapping
This diagram maps the user-facing feedback categories to the internal GitHub issue entities.

**Title: Feedback Triage Mapping**
```mermaid
graph LR
    subgraph "User Feedback Space"
        B_REP["Bug Report"]
        C_REQ["Capability Request"]
        E_GAP["Evaluation Gap"]
        D_ISS["Deployment Issue"]
    end

    subgraph "GitHub Entity Space"
        T01["01-bug-report.yml"]
        T02["02-capability-request.yml"]
        T03["03-benchmark-gap.yml"]
        T04["04-deployment.yml"]
        L_FB["m2.7-feedback"]
        L_WL["m3-wishlist"]
    end

    B_REP --> T01
    C_REQ --> T02
    E_GAP --> T03
    D_ISS --> T04

    T01 --> L_FB
    T03 --> L_FB
    T04 --> L_FB
    T02 --> L_WL
```
**Sources:** [.github/ISSUE_TEMPLATE/01-bug-report.yml:1-4](), [.github/ISSUE_TEMPLATE/02-capability-request.yml:1-4](), [.github/ISSUE_TEMPLATE/03-benchmark-gap.yml:1-4](), [.github/ISSUE_TEMPLATE/04-deployment.yml:1-4]()

## Benchmarking & Capability Areas

The repository tracks performance across several high-horizon agentic and professional domains.

*   **SWE / VIBE / NL2Repo**: Software engineering benchmarks focusing on code generation and repository-level understanding. [.github/ISSUE_TEMPLATE/02-capability-request.yml:17-17]()
*   **GDPval / Word / Excel**: Professional workload benchmarks for evaluating document and data processing. [.github/ISSUE_TEMPLATE/02-capability-request.yml:18-18]()
*   **Agent Harness / Agent Teams**: Benchmarks for multi-step reasoning and multi-agent coordination. [.github/ISSUE_TEMPLATE/02-capability-request.yml:15-15]()
*   **Toolathon / SWE-Pro**: Specific evaluation sets mentioned for tracking performance gaps. [.github/ISSUE_TEMPLATE/03-benchmark-gap.yml:10-10]()

**Sources:** [README.md:25-25](), [.github/ISSUE_TEMPLATE/02-capability-request.yml:11-26](), [.github/ISSUE_TEMPLATE/03-benchmark-gap.yml:6-12]()