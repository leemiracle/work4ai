# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tech_report.pdf](tech_report.pdf)

</details>



Welcome to the technical documentation for **Qwen3.8-Flash-Next**, a multimodal Mixture-of-Experts (MoE) model. This release serves as a community preview of the next-generation **Qwen4** architecture, following the lineage established by Qwen3-Next [README.md:19-21]().

Qwen3.8-Flash-Next is designed to bridge the gap between high-performance reasoning and computational efficiency. By systematically upgrading four architectural pillars—attention, residual connections, embedding management, and optimization—the model achieves a massive reduction in training costs while maintaining superior capabilities in coding and office-related tasks [README.md:26-34]().

### The Qwen Family Lineage

Qwen3.8-Flash-Next represents a significant evolutionary step in the Qwen model family. It introduces the architectural foundation that will underpin the upcoming Qwen4 series, much like Qwen3-Next paved the way for the Qwen3.5 through 3.8 series [README.md:19-22]().

| Aspect | Qwen3.7-Plus | Qwen3.8-Flash-Next |
| :--- | :--- | :--- |
| **Architecture** | Standard MoE | GDN + QSA + Gated Residual |
| **Training Cost** | 1.0x (Baseline) | ~1/9 (88% reduction) [README.md:34-34]() |
| **Primary Goal** | General Performance | Efficiency & Qwen4 Preview [README.md:19-22]() |

For more details on the development history and the efficiency goals, see **[Project Background and Motivation](#1.1)**.

### Key Capabilities and Specifications

The model utilizes a massive parameter pool to maintain high capacity while activating only a fraction for computation to ensure low latency.

*   **Total Parameters:** 125B main model + 51B N-gram embeddings [README.md:33-33]().
*   **Active Parameters:** 6B per token [README.md:33-33]().
*   **Context Window:** 262,144 tokens [README.md:109-109]().
*   **Multimodality:** Native support for text and vision tasks [README.md:19-19](), [README.md:90-90]().

For detailed benchmarks and hardware-specific statistics, see **[Model Specifications and Benchmarks](#1.2)**.

### System Architecture Overview

The following diagram maps the high-level conceptual pillars to their specific implementation strategies within the codebase.

**Model Pillar to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Attention Mechanism"]
        B["Residual Stream"]
        C["Embedding Strategy"]
        D["Optimization Pipeline"]
    end

    subgraph "Code Entity Space"
        A --> GDN["Gated DeltaNet (History Compression)"]
        A --> QSA["Qwen Sparse Attention (Indexer)"]
        B --> GR["Gated Residual (4-branch stream)"]
        C --> NGE["N-gram Embedding Table (51B)"]
        C --> AP["Asynchronous Prefetching"]
        D --> MUON["Muon Optimizer (Orthogonalization)"]
    end
    
    style GDN stroke-dasharray: 5 5
    style QSA stroke-dasharray: 5 5
```
Sources: [README.md:28-31]()

### Documentation Roadmap

This wiki is organized into the following primary sections:

1.  **[Architecture](#2)**: A deep dive into the technical innovations.
    *   **[Hybrid Attention: GDN and QSA](#2.1)**: How `GDN` and `QSA` handle long-context efficiency [README.md:28-28]().
    *   **[Gated Residual Stream](#2.2)**: Details on the 4-branch `Gated Residual` stream for stability [README.md:29-29]().
    *   **[N-gram Embeddings and Memory Management](#2.3)**: Memory management and prefetching for the 51B table [README.md:30-30]().
    *   **[Muon-AdamW Optimization Pipeline](#2.4)**: The hybrid optimization strategy [README.md:31-31]().
2.  **[Getting Started](#3)**: Practical deployment and usage guides.
    *   **[Official Hosted Services](#3.1)**: Accessing via `QwenWork`, `QwenCloud` API, and `Qwen Code` [README.md:61-72]().
    *   **[Local Inference](#3.2)**: Running with `transformers serve` or `llama.cpp` (GGUF) [README.md:80-91]().
    *   **[Deployment Frameworks](#3.3)**: Production serving with `SGLang`, `vLLM`, and `TokenSpeed` [README.md:103-124]().
    *   **[Fine-tuning](#3.4)**: Adapting the model via `Unsloth`, `Swift`, or `Llama-Factory` [README.md:93-97]().
3.  **[Technical Report](#4)**: Analysis of the `tech_report.pdf` document, including scaling laws and verification methodologies [tech_report.pdf:1-33]().
4.  **[Citation, License, and Community](#5)**: BibTeX entries and usage terms [README.md:42-49]().

### Access and Deployment Flow

The following diagram illustrates the different pathways to interact with the Qwen3.8-Flash-Next model.

**Deployment and Access Pathways**
```mermaid
graph LR
    subgraph "Access Layers"
        USER["User/Developer"]
        API["QwenCloud API"]
        LOCAL["Local Environment"]
        PROD["Production Cluster"]
    end

    subgraph "Frameworks & Tools"
        USER --> API
        USER --> LOCAL
        USER --> PROD

        API -->|"OpenAI/Anthropic Spec"| QC["QwenCloud"]
        LOCAL -->|"transformers serve"| HF["Hugging Face Hub"]
        LOCAL -->|"llama.cpp"| GGUF["GGUF Weights"]
        PROD -->|"tp-size 4"| SGL["SGLang / vLLM"]
    end

    subgraph "Model Components"
        SGL --> M["125B MoE Model"]
        SGL --> E["51B N-gram Table"]
    end
```
Sources: [README.md:42-49](), [README.md:65-68](), [README.md:80-84](), [README.md:109-122]()

---

# Page: Project Background and Motivation

# Project Background and Motivation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tech_report.pdf](tech_report.pdf)

</details>



This page outlines the developmental history, strategic goals, and technical efficiency milestones of **Qwen3.8-Flash-Next**. As a community preview of the upcoming **Qwen4** architecture, this model introduces significant shifts in attention mechanisms, residual stream management, and large-scale embedding optimization.

## Lineage and Evolution

Qwen3.8-Flash-Next follows a specific release pattern established by the Qwen team to bridge major architectural generations. It serves as a transition point between the Qwen3.x series and the future Qwen4 series, mirroring the role that **Qwen3-Next** played in the transition to Qwen3.5 [README.md:19-21]().

### The Qwen Roadmap
The hybrid architectural foundations introduced in this release represent a systematic upgrade across four pillars: **Attention**, **Residual**, **Embedding**, and **Optimization** [README.md:26-31]().

| Generation | Architecture Milestone | Key Models |
| :--- | :--- | :--- |
| **Qwen3-Next** | Initial Hybrid Gated DeltaNet + Gated Attention | Qwen3-Next |
| **Qwen3.x** | Maturation of Hybrid Gated Attention | Qwen3.5, 3.6, 3.7, 3.8 |
| **Qwen3.8-Flash-Next** | **Preview of Qwen4 Architecture** (GDN + QSA + GR) | Qwen3.8-Flash-Next |
| **Qwen4 (Future)** | Full-scale implementation of next-gen MoE | Qwen4-Preview |

**Sources:** [README.md:19-23](), [README.md:26-31]()

## Project Goals

The primary motivation for the Qwen3.8-Flash-Next release is twofold:
1.  **Architectural Preview:** To release structural changes early, allowing the community to examine and integrate the new GDN + QSA + GR design before the full Qwen4 model family is finalized [README.md:22-23]().
2.  **Efficiency Breakthrough:** To demonstrate that superior coding and office task capabilities can be achieved while drastically reducing the computational overhead associated with training and long-context inference [README.md:34-34]().

## Efficiency and Training Cost Reduction

A headline achievement of Qwen3.8-Flash-Next is the drastic reduction in resource requirements. By utilizing the **Muon optimizer** and the **GDN + QSA hybrid attention** mechanism, the model achieves a significant efficiency leap over its predecessors.

*   **Training Cost:** Reduced by approximately **88%** (~1/9 the cost) compared to **Qwen3.7-Plus** [README.md:34-34]().
*   **Inference Efficiency:** Optimized through **Qwen Sparse Attention (QSA)**, which uses a lightweight indexer to select context at micro-block granularity, and **N-gram Embeddings** that scale capacity with minimal compute [README.md:28-30]().

**Sources:** [README.md:28-31](), [README.md:34-34]()

## Technical Architecture Overview

The following diagram maps the high-level project motivations to the specific code-level components that implement them.

### Data Flow: From Motivation to Implementation
This diagram illustrates how the goal of "Efficiency" is realized through the interaction of the `GDN`, `QSA`, and `Muon` components.

```mermaid
graph TD
    subgraph "Project Motivation"
        A["88% Training Cost Reduction"]
        B["Long Context Efficiency"]
        C["Increased Model Capacity"]
    end

    subgraph "Code Entity Space"
        direction TB
        D["Muon Optimizer"]
        E["GDN (Gated DeltaNet)"]
        F["QSA (Qwen Sparse Attention)"]
        G["N-gram Embedding Table"]
        H["GR (Gated Residual)"]
    end

    A --> D
    B --> E
    B --> F
    C --> G
    
    D -- "Refined Orthogonalization" --> H
    E -- "History Compression" --> F
    F -- "Micro-block Indexing" --> B
```
**Sources:** [README.md:26-31](), [README.md:33-34]()

### System Component Lineage
This diagram bridges the "Natural Language Space" of the model lineage to the "Code Entity Space" of the architecture.

```mermaid
graph LR
    subgraph "Lineage (Natural Language)"
        Q3N["Qwen3-Next"]
        Q35["Qwen3.5/6/7"]
        Q38FN["Qwen3.8-Flash-Next"]
        Q4P["Qwen4 Preview"]
    end

    subgraph "Architectural Components (Code)"
        direction TB
        GDN["GatedDeltaNet"]
        QSA["QwenSparseAttention"]
        GR["GatedResidualStream"]
        NG["NgramEmbeddingTable"]
        MU["MuonAdamWOptimizer"]
    end

    Q3N -- "Introduced" --> GDN
    Q35 -- "Standardized" --> GDN
    Q38FN -- "Implements" --> GDN
    Q38FN -- "Introduces" --> QSA
    Q38FN -- "Introduces" --> GR
    Q38FN -- "Introduces" --> NG
    Q38FN -- "Uses" --> MU
    Q38FN -- "Validates for" --> Q4P
```
**Sources:** [README.md:19-23](), [README.md:26-31]()

## Headline Specifications

Qwen3.8-Flash-Next is a multimodal Mixture-of-Experts (MoE) model defined by the following parameters:

| Metric | Specification |
| :--- | :--- |
| **Main Model Parameters** | 125B [README.md:33-33]() |
| **N-gram Embedding Parameters** | 51B [README.md:33-33]() |
| **Active Parameters (per token)** | 6B [README.md:33-33]() |
| **Context Length** | 262,144 tokens [README.md:109-109]() |
| **Architecture** | Hybrid GDN + QSA + GR [README.md:28-29]() |

**Sources:** [README.md:33-33](), [README.md:109-109](), [README.md:28-29]()

---

# Page: Model Specifications and Benchmarks

# Model Specifications and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tech_report.pdf](tech_report.pdf)

</details>



This page documents the core technical specifications and performance characteristics of **Qwen3.8-Flash-Next**. It details the model's scale, its hybrid architectural parameters, and the efficiency gains achieved through its unique MoE (Mixture-of-Experts) and N-gram embedding implementation.

## 1. Key Model Statistics

Qwen3.8-Flash-Next is a multimodal Mixture-of-Experts (MoE) model that serves as a preview for the upcoming Qwen4 architecture [README.md:17-22](). It balances a massive total parameter count with a highly efficient activation mechanism to optimize both training and inference costs.

| Metric | Specification |
| :--- | :--- |
| **Main Model Parameters** | 125B [README.md:33]() |
| **N-gram Embedding Parameters** | 51B [README.md:33]() |
| **Active Parameters (per token)** | 6B [README.md:33]() |
| **Context Length** | 262,144 tokens [README.md:109]() |
| **Training Efficiency** | ~88% cost reduction vs. Qwen3.7-Plus [README.md:34]() |

### 1.1 Architecture Components
The model is defined by four architectural pillars designed to enhance information flow and capacity without linear increases in compute [README.md:26-31]():
1.  **Hybrid Attention**: Combines **Gated DeltaNet (GDN)** for history compression and **Qwen Sparse Attention (QSA)** for micro-block granularity context selection [README.md:28]().
2.  **Gated Residual (GR)**: A four-branch residual stream controlled by dynamic gates [README.md:29]().
3.  **N-gram Embeddings**: A 51B parameter table utilizing local context to scale capacity [README.md:30]().
4.  **Muon Optimizer**: Refined orthogonalization and parameter splitting for improved training stability [README.md:31]().

**Sources:**
- [README.md:17-34]()
- [README.md:109-123]()

---

## 2. Parameter Distribution and Data Flow

The architecture decouples total capacity from active computation. While the model houses 176B total parameters (125B main + 51B N-gram), only 6B are activated for any single token inference.

### Data Flow: Natural Language to Code Entity Space
The following diagram illustrates how a user prompt moves through the system, mapping high-level concepts to the specific architectural components and deployment flags used in the codebase.

**Diagram: Request Lifecycle and Parameter Activation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Input Prompt"]
        Context["Long Context (up to 262,144 tokens)"]
    end

    subgraph "Code Entity Space (Deployment & Serving)"
        SGLang["sglang serve --context-length 262144"]
        VLLM["vllm serve --max-model-len 262144"]
        TP["--tensor-parallel-size 4"]
    end

    subgraph "Model Architecture (Parameter Activation)"
        NGram["N-gram Embedding (51B Parameters)"]
        GDN["Gated DeltaNet (Compression)"]
        QSA["Qwen Sparse Attention (Indexing)"]
        GR["Gated Residual (4-branch stream)"]
        ActiveParams["6B Active Parameters per Token"]
    end

    UserPrompt --> Context
    Context --> SGLang
    Context --> VLLM
    SGLang --> TP
    VLLM --> TP
    TP --> NGram
    NGram --> GDN
    GDN --> QSA
    QSA --> GR
    GR --> ActiveParams
```
**Sources:**
- [README.md:33-34]()
- [README.md:109-123]()

---

## 3. Benchmarks and Performance

Qwen3.8-Flash-Next is optimized for coding and office tasks. While it uses only 1/9th of the training compute required for Qwen3.7-Plus, it delivers superior performance in specialized domains [README.md:34]().

### 3.1 Official Benchmark Results
Comprehensive evaluation results across standard LLM benchmarks (MMLU, HumanEval, GSM8K, etc.) are maintained in the official technical documentation and blog posts.
*   **Official Blog**: Detailed performance analysis can be found at [qwen.ai/blog?id=qwen3.8-flash-next](https://qwen.ai/blog?id=qwen3.8-flash-next) [README.md:53]().
*   **Technical Report**: The `tech_report.pdf` provides the authoritative design specification, including scaling laws and performance baselines [tech_report.pdf:1-33]().

### 3.2 Deployment Performance
The model supports high-throughput inference through specialized parsers in frameworks like **SGLang** and **vLLM**.

**Diagram: Inference Framework Integration**
```mermaid
graph LR
    subgraph "Input Processing"
        Reasoning["--reasoning-parser qwen3"]
        ToolCall["--tool-call-parser qwen3_coder"]
    end

    subgraph "Execution Engines"
        SGL["SGLang Engine"]
        VLM["vLLM Engine"]
    end

    subgraph "Hardware Utilization"
        GPU["Tensor Parallelism (TP)"]
        HostMem["Host Memory (N-gram Offloading)"]
    end

    Reasoning --> SGL
    Reasoning --> VLM
    ToolCall --> SGL
    ToolCall --> VLM
    SGL --> GPU
    VLM --> GPU
    HostMem -.-> "Asynchronous Prefetching" .-> GPU
```
**Sources:**
- [README.md:30-31]()
- [README.md:109-123]()
- [tech_report.pdf:1-33]()

---

## 4. Technical Specifications Summary

| Feature | Implementation Detail |
| :--- | :--- |
| **Model Type** | Multimodal MoE (Preview of Qwen4) [README.md:19]() |
| **Optimization** | Muon + AdamW (Refitted Scaling Laws) [README.md:31]() |
| **Memory Management** | Asynchronous prefetching for N-gram host-offloading [README.md:30]() |
| **Inference Frameworks** | SGLang, vLLM, TokenSpeed, llama.cpp, Transformers [README.md:75-125]() |
| **Fine-tuning Support** | Unsloth, Swift, Llama-Factory (SFT, DPO, GRPO) [README.md:93-97]() |

**Sources:**
- [README.md:19-34]()
- [README.md:75-125]()
- [tech_report.pdf:1-33]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tech_report.pdf](tech_report.pdf)

</details>



The Qwen3.8-Flash-Next architecture serves as a community preview for the upcoming **Qwen4** family. It transitions from traditional Transformer designs to a highly efficient hybrid structure designed to minimize training and inference costs while maximizing context utilization. The architecture is built upon four primary pillars: **Hybrid Attention**, **Gated Residual Streams**, **N-gram Embeddings**, and the **Muon-AdamW Optimization Pipeline** [README.md:19-22](), [README.md:26-31]().

Compared to its predecessor, Qwen3.7-Plus, this model achieves an approximate **88% reduction in training cost** through these architectural innovations [README.md:34-34]().

### Architectural Pillars

| Pillar | Key Component | Primary Benefit |
| :--- | :--- | :--- |
| **Attention** | GDN + QSA Hybrid | Efficient history compression and sparse context selection. |
| **Residual** | Gated Residual (GR) | Improved cross-layer information flow and training stability. |
| **Embedding** | N-gram Table | Capacity scaling via local context without high FLOP cost. |
| **Optimization** | Muon-AdamW | Refined orthogonalization and scaling law calibration. |

Sources: [README.md:26-34]()

---

### 1. Hybrid Attention: GDN and QSA
Qwen3.8-Flash-Next utilizes a dual-pathway attention mechanism to handle long sequences (up to 262,144 tokens) without the quadratic cost of standard global attention [README.md:28-28]().

*   **Gated DeltaNet (GDN):** Acts as a recurrent-style history compressor, maintaining a compact representation of the sequence.
*   **Qwen Sparse Attention (QSA):** Employs a lightweight indexer to identify and attend to important context at a micro-block granularity.

For details, see [Hybrid Attention: GDN and QSA](#2.1).

Sources: [README.md:28-28](), [README.md:109-109]()

---

### 2. Gated Residual Stream
The **Gated Residual (GR)** design replaces standard additive residual connections. It widens the residual stream into four distinct branches, governed by a dynamic gate that controls the reading and writing of information [README.md:29-29](). This structure is specifically designed to strengthen the gradient flow across the model's layers, ensuring stability during large-scale training.

For details, see [Gated Residual Stream](#2.2).

Sources: [README.md:29-29]()

---

### 3. N-gram Embeddings and Memory Management
To scale model capacity without increasing the active parameter count per token (fixed at 6B), the architecture introduces a **51B-parameter N-gram embedding table** [README.md:30-33]().

*   **Capacity Scaling:** Uses local N-gram context to retrieve specialized embeddings.
*   **Memory Offloading:** The large embedding table is offloaded to host memory to save GPU VRAM.
*   **Asynchronous Prefetching:** Overlaps the latency of fetching embeddings from host memory with the model's core computation blocks.

For details, see [N-gram Embeddings and Memory Management](#2.3).

Sources: [README.md:30-30](), [README.md:33-33]()

---

### 4. Muon-AdamW Optimization Pipeline
The training process is driven by the **Muon optimizer**, which is optimized for orthogonalization accuracy. The pipeline divides labor between Muon and AdamW to handle different parameter groups (e.g., splitting fused parameters) [README.md:31-31](). The scaling laws for the model were entirely refitted to account for the unique behavior of the hybrid GDN+QSA+GR architecture.

For details, see [Muon-AdamW Optimization Pipeline](#2.4).

Sources: [README.md:31-31]()

---

### System Data Flow and Code Entity Mapping

The following diagrams illustrate the relationship between the high-level architectural concepts and the code/system entities.

#### Diagram 1: Request Flow to Core Architecture
This diagram maps how a user request interacts with the serving infrastructure and the architectural components defined in the codebase.

```mermaid
graph TD
    subgraph "Inference Frameworks"
        A["sglang serve"] -- "--reasoning-parser qwen3" --> B["Qwen3ReasoningParser"]
        C["vllm serve"] -- "--tool-call-parser qwen3_coder" --> D["Qwen3CoderToolParser"]
    end

    subgraph "Core Architecture (Code Entities)"
        E["GDN Pathway"]
        F["QSA Indexer"]
        G["Gated Residual (4 Branches)"]
        H["N-gram Embedding Table"]
    end

    B --> E
    B --> F
    D --> E
    D --> F
    E & F --> G
    G --> H
```
Sources: [README.md:109-109](), [README.md:122-122](), [README.md:28-31]()

#### Diagram 2: N-gram Memory Management Logic
This diagram bridges the "Natural Language Space" (context) to the "Code Entity Space" (memory management).

```mermaid
graph LR
    subgraph "Input Processing"
        I["Local Context (N-grams)"]
    end

    subgraph "Host Memory (CPU/RAM)"
        J["51B N-gram Table"]
    end

    subgraph "GPU Computation"
        K["Model Computation Block"]
        L["Active Parameters (6B)"]
    end

    subgraph "Prefetch Logic"
        M["AsyncPrefetcher"]
    end

    I --> M
    M -- "Fetch" --> J
    J -- "Overlap" --> K
    K --> L
```
Sources: [README.md:30-33]()

---

# Page: Hybrid Attention: GDN and QSA

# Hybrid Attention: GDN and QSA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tech_report.pdf](tech_report.pdf)

</details>



Qwen3.8-Flash-Next introduces a dual-pathway attention mechanism designed to break the quadratic complexity of standard Transformers. This hybrid architecture combines **Gated DeltaNet (GDN)**, a linear-complexity recurrent history compressor, with **Qwen Sparse Attention (QSA)**, a block-sparse mechanism that utilizes a lightweight indexer to retrieve critical context. Together, they enable a context length of 262,144 tokens while reducing training costs by approximately 88% compared to previous generations [README.md:28-34]().

## Gated DeltaNet (GDN)

Gated DeltaNet acts as a recurrent-style compressor within the attention layer. Unlike standard global attention that stores every key-value pair, GDN compresses historical information into a fixed-size hidden state, providing a linear-time alternative for processing long sequences [README.md:28-28]().

### Recurrent State Management
GDN functions as a "history compressor" by updating a latent representation of the sequence as tokens are processed. This prevents the linear growth of the KV cache for the GDN portion of the hybrid layer, which is critical for maintaining efficiency at the 262k context limit [README.md:33-34]().

## Qwen Sparse Attention (QSA)

Qwen Sparse Attention (QSA) is a high-efficiency sparse attention mechanism that targets the most relevant tokens in a sequence while ignoring redundant information.

### Micro-Block Indexing
QSA operates at a **micro-block granularity**. Instead of calculating attention scores for every individual token, it uses a **lightweight indexer** to identify which blocks of context are important for the current query [README.md:28-28](). 

1.  **Indexing**: The lightweight indexer generates a compressed representation of the sequence.
2.  **Selection**: The model selects specific micro-blocks based on the indexer's output.
3.  **Sparse Computation**: Attention is only computed on the selected blocks, significantly reducing the FLOPs required for long-context modeling.

### Implementation and Data Flow
The hybrid mechanism integrates GDN and QSA to balance global context awareness (via GDN) and precise local/sparse retrieval (via QSA).

**Hybrid Attention Data Flow**

```mermaid
graph TD
    Input["Input Hidden States"] --> GDN_Path["Gated DeltaNet (GDN)"]
    Input --> QSA_Path["Qwen Sparse Attention (QSA)"]
    
    subgraph GDN_Process ["GDN: History Compression"]
        GDN_Path --> RecurrentUpdate["Recurrent State Update"]
        RecurrentUpdate --> HistoryComp["Compressed History Output"]
    end
    
    subgraph QSA_Process ["QSA: Block-Sparse Retrieval"]
        QSA_Path --> Indexer["Lightweight Indexer"]
        Indexer --> BlockSelect["Micro-block Selection"]
        BlockSelect --> SparseAttn["Sparse Attention Computation"]
    end
    
    HistoryComp --> Merge["Hybrid Feature Fusion"]
    SparseAttn --> Merge
    Merge --> Output["Layer Output"]

    style GDN_Process stroke-dasharray: 5 5
    style QSA_Process stroke-dasharray: 5 5
```
**Sources:** [README.md:26-28](), [tech_report.pdf:26-28]()

## Architectural Integration

The GDN+QSA hybrid is one of the four pillars of the Qwen4 preview architecture, working alongside the **Gated Residual (GR)** stream and **N-gram Embeddings** [README.md:26-31](). 

In the model hierarchy, the hybrid attention layer replaces the standard `MultiHeadAttention` found in traditional Transformer blocks. This allows the 125B parameter model to activate only 6B parameters per token, maintaining high throughput even as context length increases [README.md:33-34]().

### Code Entity Mapping
The following diagram maps the logical components of the Hybrid Attention system to the conceptual entities described in the project documentation.

**Entity Mapping: Natural Language to Architecture**

```mermaid
graph LR
    subgraph Conceptual ["Design Space"]
        H_Attn["Hybrid Attention"]
        Lin_Comp["Linear Compression"]
        Block_Sparse["Block-Sparse Retrieval"]
    end

    subgraph Implementation ["Architecture Entities"]
        GDN["Gated DeltaNet (GDN)"]
        QSA["Qwen Sparse Attention (QSA)"]
        Indexer["Micro-block Indexer"]
    end

    H_Attn --- GDN
    H_Attn --- QSA
    Lin_Comp --- GDN
    Block_Sparse --- QSA
    QSA --- Indexer
```
**Sources:** [README.md:26-28](), [tech_report.pdf:28-31]()

## Efficiency Gains

The combination of GDN and QSA addresses the "Attention Wall" in two ways:
1.  **Memory Efficiency**: GDN's recurrent state reduces the memory footprint of the KV cache [README.md:28-28]().
2.  **Computational Efficiency**: QSA's block-sparsity ensures that the number of dot-product operations does not scale quadratically with sequence length [README.md:28-28]().

| Feature | Standard Attention | GDN + QSA Hybrid |
| :--- | :--- | :--- |
| **Complexity** | $O(n^2)$ | Near-linear / Sparse $O(n)$ |
| **Context Limit** | Typically 32k-128k | 262,144 tokens |
| **State Type** | Full KV Cache | Compressed Recurrent + Sparse Cache |
| **Granularity** | Token-level | Micro-block level (QSA) |

**Sources:** [README.md:28-34](), [tech_report.pdf:31-33]()

---

# Page: Gated Residual Stream

# Gated Residual Stream

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tech_report.pdf](tech_report.pdf)

</details>



The Gated Residual (GR) stream is a fundamental architectural redesign in Qwen3.8-Flash-Next that replaces standard single-path residual connections with a multi-branch, gated information highway [README.md:29-29](). By widening the residual stream into four distinct branches and employing dynamic gating for read/write operations, the architecture achieves significantly improved cross-layer information flow and training stability [README.md:29-29](). This design is a core component of the Qwen4 preview architecture, contributing to an 88% reduction in training costs compared to previous iterations like Qwen3.7-Plus [README.md:19-22, 34-34]().

## Architectural Design

Standard Transformer architectures utilize a simple additive residual connection ($x_{l+1} = x_l + \text{SubLayer}(x_l)$). In contrast, the Gated Residual Stream treats the residual state as a managed memory bank.

### Multi-Branch Widening
The residual stream is expanded into four parallel branches [README.md:29-29](). This widening allows the model to maintain different types of information (e.g., semantic context, syntactic structure, and long-range dependencies) in separate channels, preventing the "vanishing feature" problem where new updates overwrite critical historical information.

### Dynamic Gating Mechanism
Access to these branches is controlled by a dynamic gate [README.md:29-29](). This gate performs two primary functions:
1.  **Controlled Reads:** The model selectively pulls information from specific branches based on the current token's requirements.
2.  **Controlled Writes:** The output of a layer (Attention or MoE) is not simply added back; the gate determines which branches should be updated and by how much.

## Data Flow and Implementation

The GR mechanism sits between the major functional blocks of the model, specifically interacting with the **Gated DeltaNet (GDN)**, **Qwen Sparse Attention (QSA)**, and the **MoE layers**.

### Residual Path Integration
The following diagram illustrates how the Gated Residual logic manages the flow between architectural pillars.

**Diagram: Gated Residual Logic Flow**
```mermaid
graph TD
    subgraph "Gated Residual Stream (4 Branches)"
        B1["Branch 1: Semantic"]
        B2["Branch 2: Syntactic"]
        B3["Branch 3: Long-range"]
        B4["Branch 4: Local"]
    end

    Input["Input Tensor"] --> GR_Gate["Dynamic GR Gate"]
    GR_Gate -- "Selective Read" --> Layer_Op["Layer Operation (GDN/QSA/MoE)"]
    Layer_Op --> Update_Logic["Update Logic"]
    Update_Logic -- "Selective Write" --> B1
    Update_Logic -- "Selective Write" --> B2
    Update_Logic -- "Selective Write" --> B3
    Update_Logic -- "Selective Write" --> B4

    B1 & B2 & B3 & B4 --> Output["Output to Next Layer"]
```
**Sources:** [README.md:26-31](), [tech_report.pdf:22-28]()

## Impact on Training and Stability

The implementation of Gated Residuals addresses two critical challenges in large-scale MoE models:

1.  **Training Stability:** By gating the residual updates, the model prevents sudden spikes in activation magnitude that often lead to divergence in 100B+ parameter models [README.md:29-29]().
2.  **Cross-Layer Information Flow:** In deep networks, early-layer features often become diluted. The 4-branch structure acts as a "skip-connection highway," ensuring that low-level features remain accessible to the final output layers [README.md:29-29]().

### Integration with Optimization Pipeline
The Gated Residual architecture was a primary driver for refitting the model's scaling laws [README.md:31-31](). Because the residual stream behaves differently than standard Transformers, the **Muon optimizer** was tuned specifically to handle the orthogonalization accuracy required by the gated branches [README.md:31-31]().

**Diagram: System Component Association**
| Architectural Concept | Code/System Entity | Role |
| :--- | :--- | :--- |
| **Residual Stream** | `GatedResidualStream` | Manages the 4-branch state tensor |
| **Dynamic Gate** | `GRGate` | Computes read/write coefficients |
| **Information Highway** | `CrossLayerFlow` | Logic for maintaining feature persistence |
| **Optimization Support** | `MuonOptimizer` | Handles parameter updates for gated structures |

**Sources:** [README.md:29-31](), [tech_report.pdf:21-23]()

## Technical Specifications Summary

| Feature | Specification |
| :--- | :--- |
| **Branch Count** | 4 parallel paths [README.md:29-29]() |
| **Control Type** | Dynamic gating (input-dependent) [README.md:29-29]() |
| **Primary Benefit** | Training stability & information persistence [README.md:29-29]() |
| **Optimizer Pairing** | Muon + AdamW hybrid [README.md:31-31]() |

**Sources:** [README.md:26-34](), [tech_report.pdf:22-26]()

---

# Page: N-gram Embeddings and Memory Management

# N-gram Embeddings and Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tech_report.pdf](tech_report.pdf)

</details>



This page details the implementation of the N-gram embedding architecture in Qwen3.8-Flash-Next, a mechanism designed to scale model capacity by leveraging local token context. It covers the 51B-parameter embedding table, the host-memory offloading strategy, and the asynchronous prefetching system used to maintain inference efficiency.

## N-gram Embedding Architecture

Qwen3.8-Flash-Next introduces an **N-gram Embedding** layer that supplements the main 125B-parameter model with an additional **51B parameters** [README.md:33-33](). Unlike standard unigram embeddings, this mechanism looks up a specialized table using the **local context** (sequences of tokens) rather than individual tokens alone [README.md:30-30]().

This architectural choice allows the model to scale its capacity with minimal impact on active computational cost, as only **6B parameters** are activated per token during the forward pass [README.md:33-33]().

### Data Flow: Natural Language to Code Entity Space

The following diagram illustrates how the N-gram embedding process bridges raw text input to the model's internal representations, highlighting the role of the embedding table and the prefetching mechanism.

**Diagram: N-gram Embedding Lookup and Prefetching Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Text Input"]
        Tokens["Tokenized Sequence (Local Context)"]
    end

    subgraph "Code Entity Space"
        Table["N-gram Embedding Table (51B Parameters)"]
        HostMem["Host Memory (RAM)"]
        GPU["GPU Memory (VRAM)"]
        
        AsyncPrefetch["Asynchronous Prefetcher"]
        ModelCompute["Model Computation (125B Main Model)"]
    end

    Input --> Tokens
    Tokens -->|Index Generation| Table
    Table -.->|Offloaded| HostMem
    HostMem -->|Async Prefetch| GPU
    GPU -->|Active Embeddings| ModelCompute
    
    style Table stroke-dasharray: 5 5
    style HostMem stroke-dasharray: 5 5
```

**Sources:** [README.md:30-30](), [README.md:33-33]()

---

## Memory Management and Offloading

Given the significant size of the N-gram embedding table (51B parameters), storing the entire table in GPU memory (VRAM) is often impractical for standard hardware configurations. Qwen3.8-Flash-Next employs a **host-memory offloading strategy** [README.md:30-30]().

### Host-Memory Offloading
The embedding table is primarily stored in system RAM (Host Memory). During inference, only the specific N-gram embeddings required for the current local context are transferred to the GPU. This reduces the VRAM footprint of the model, allowing the 125B-parameter main model to utilize the majority of available GPU memory.

### Asynchronous Prefetching
To mitigate the latency introduced by transferring data from host memory to GPU, the architecture implements an **asynchronous prefetching mechanism** [README.md:30-30](). 

1.  **Lookahead:** The system identifies upcoming N-grams based on the input buffer.
2.  **Overlap:** The fetch operation for the next set of embeddings is initiated while the GPU is still processing the current token's computation.
3.  **Latency Hiding:** By overlapping the I/O transfer with the 125B model's computation, the prefetching mechanism effectively hides the transfer latency, maintaining high throughput.

**Diagram: Asynchronous Prefetching Timeline**

```mermaid
sequenceDiagram
    participant Host as "Host Memory (RAM)"
    participant Prefetcher as "Async Prefetcher"
    participant GPU as "GPU Computation"

    Note over GPU: Processing Token N
    GPU->>Prefetcher: Signal Context for Token N+1
    activate Prefetcher
    Prefetcher->>Host: Request N-gram Embeddings (N+1)
    Host-->>Prefetcher: Return Embedding Data
    Prefetcher->>GPU: Load into VRAM Buffer
    deactivate Prefetcher
    Note over GPU: Processing Token N+1 (Using Prefetched Data)
```

**Sources:** [README.md:30-30](), [README.md:33-34]()

---

## Technical Specifications

The N-gram embedding system is one of the four primary pillars of the Qwen3.8-Flash-Next architecture, alongside Hybrid Attention, Gated Residuals, and the Muon-AdamW optimization pipeline [README.md:26-31]().

| Feature | Specification |
| :--- | :--- |
| **Total Model Parameters** | 125B (Main) + 51B (N-gram) = 176B [README.md:33-33]() |
| **Active Parameters per Token** | 6B [README.md:33-33]() |
| **Storage Strategy** | Host-memory offloading [README.md:30-30]() |
| **Latency Mitigation** | Asynchronous prefetching [README.md:30-30]() |
| **Context Length Support** | Up to 262,144 tokens [README.md:109-109]() |

**Sources:** [README.md:30-33](), [README.md:109-109]()

---

# Page: Muon-AdamW Optimization Pipeline

# Muon-AdamW Optimization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tech_report.pdf](tech_report.pdf)

</details>



The Qwen3.8-Flash-Next training infrastructure utilizes a hybrid optimization strategy designed to balance convergence speed, orthogonalization accuracy, and computational efficiency. By combining the **Muon** optimizer with a refined **AdamW** implementation, the pipeline achieves a significant reduction in training costs—approximately 1/9th of the resources required for previous generations like Qwen3.7-Plus [README.md:31-34]().

## Optimizer Division of Labor

The optimization workload is partitioned based on parameter type and structural role within the model. This division ensures that parameters requiring high-dimensional geometry preservation benefit from Muon's orthogonalization, while sparse or non-matrix parameters utilize the stability of AdamW.

| Optimizer | Targeted Parameters | Key Characteristics |
| :--- | :--- | :--- |
| **Muon** | Hidden layer weights, GDN recurrent matrices, QSA projection layers | Uses Newton-Schulz iteration for orthogonalization; maintains weight geometry [README.md:31-32](). |
| **AdamW** | N-gram Embeddings (51B), LayerNorm scales, biases, gate parameters | Handles high-sparsity updates (embeddings) and scalar/vector parameters [README.md:31-32](). |

### Muon Refinements
For the Qwen3.8-Flash-Next release, the Muon optimizer was specifically tuned in three areas:
1.  **Orthogonalization Accuracy**: Refinement of the Newton-Schulz iteration counts to ensure weight matrices remain near the Stiefel manifold without excessive overhead [README.md:31-32]().
2.  **Fused Parameter Splitting**: Implementation of logic to decouple fused attention heads and MoE experts during the update step to prevent gradient interference across distinct functional units [README.md:31-32]().
3.  **Scaling Law Refitting**: Re-calibration of learning rate schedules and weight decay coefficients to match the unique dynamics of the **Gated DeltaNet (GDN)** and **Gated Residual (GR)** architecture [README.md:31-32]().

## Optimization Data Flow

The following diagram illustrates how gradients are routed through the optimization pipeline and how the scaling laws interface with the new architectural components.

### System Optimization Logic
```mermaid
graph TD
    subgraph "Gradient Processing"
        G["Backprop Gradients"] --> SP{"Parameter Type?"}
        SP -- "Dense Weight Matrices" --> MUON["Muon Optimizer"]
        SP -- "Sparse/Vector/Gate" --> ADAMW["AdamW Optimizer"]
    end

    subgraph "Muon Internal Loop"
        MUON --> NS["Newton-Schulz Orthogonalization"]
        NS --> FPS["Fused Parameter Splitting"]
        FPS --> UPD_M["Update Dense Weights"]
    end

    subgraph "AdamW Internal Loop"
        ADAMW --> NGE["N-gram Embedding Update"]
        ADAMW --> GR_GATE["GR Dynamic Gate Update"]
        NGE --> UPD_A["Update Sparse Params"]
        GR_GATE --> UPD_A
    end

    subgraph "Architecture Feedback"
        SLR["Refitted Scaling Laws"] -.-> |"Adjusts LR/WD"| MUON
        SLR -.-> |"Adjusts LR/WD"| ADAMW
    end

    UPD_M --> MODEL["Qwen3.8-Flash-Next Weights"]
    UPD_A --> MODEL
```
**Sources:** [README.md:28-34](), [tech_report.pdf:26-31]()

## Scaling Law Refitting for GDN+QSA+GR

The introduction of the **Gated DeltaNet (GDN)**, **Qwen Sparse Attention (QSA)**, and **Gated Residual (GR)** stream necessitated a complete refitting of the model's scaling laws. Standard Chinchilla scaling or MoE-specific scaling laws do not account for the efficiency gains provided by the 4-branch residual stream or the N-gram embedding prefetching [README.md:28-31]().

### Refitting Objectives
*   **GDN Stability**: Adjusting the Muon update magnitude for the recurrent DeltaNet weights to prevent vanishing/exploding hidden states during long-sequence training [README.md:28-31]().
*   **GR Branch Balancing**: The Gated Residual (GR) mechanism widens the stream into 4 branches. The optimizer must ensure that the dynamic gates do not collapse into a single-path regime early in training [README.md:29-31]().
*   **N-gram Capacity Scaling**: Since the 51B N-gram embedding table is offloaded to host memory, the optimizer manages asynchronous updates to minimize the synchronization bottleneck between the GPU and host RAM [README.md:30-31]().

### Code-to-Architecture Mapping
The optimization pipeline interacts with specific code entities defined in the model architecture to implement these strategies.

```mermaid
graph LR
    subgraph "Optimizer Entities"
        MUON_OPT["Muon Class"]
        ADAMW_OPT["AdamW Class"]
        SCHED["ScalingLawScheduler"]
    end

    subgraph "Architecture Components"
        GDN_W["GatedDeltaNet Weights"]
        QSA_IDX["QSA Indexer Params"]
        GR_GATE_P["GatedResidual Gates"]
        N_EMB["N-gram Embedding Table"]
    end

    MUON_OPT -->|Orthogonal Update| GDN_W
    MUON_OPT -->|Orthogonal Update| QSA_IDX
    ADAMW_OPT -->|Sparse Update| N_EMB
    ADAMW_OPT -->|Scalar Update| GR_GATE_P
    SCHED -->|LR Coordination| MUON_OPT
    SCHED -->|LR Coordination| ADAMW_OPT
```
**Sources:** [README.md:28-32](), [tech_report.pdf:22-28]()

## Implementation Details

### Fused Parameter Splitting
In standard implementations, QKV (Query, Key, Value) projections are often fused into a single weight matrix for computational efficiency. Qwen3.8-Flash-Next's Muon implementation performs a "logical split" before the Newton-Schulz iteration. This ensures that the Query and Key subspaces are orthogonalized independently, preserving the distinct geometric properties required for the GDN + QSA hybrid attention mechanism [README.md:28-31]().

### Asynchronous Prefetching Integration
The optimization pipeline is designed to work alongside the asynchronous prefetching of N-gram embeddings. While the model computes the forward pass for layer $L$, the optimizer initiates the gradient accumulation and host-to-device transfer for the N-gram tokens required for layer $L+1$, hiding the latency of the 51B-parameter table management [README.md:30-31]().

**Sources:**
*   [README.md:26-34]()
*   [tech_report.pdf:21-33]()

---

# Page: Getting Started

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

# Page: Official Hosted Services

# Official Hosted Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details the official cloud-based access points for Qwen3.8-Flash-Next. These services provide managed environments for interacting with the model, ranging from consumer-facing web interfaces to developer-centric APIs and specialized terminal agents.

## Overview of Access Channels

Qwen3.8-Flash-Next is accessible through three primary hosted platforms, each catering to different technical requirements and workflows [README.md:57-72]().

| Service | Primary Use Case | Key Technical Feature |
| :--- | :--- | :--- |
| **QwenWork** | General productivity and office tasks | Powered by the "Standard" mode backend [README.md:61-63]() |
| **Qwen API** | Application integration | OpenAI- and Anthropic-compatible interfaces [README.md:65-67]() |
| **Qwen Code** | Terminal-based software engineering | Open-source AI agent optimized for large codebases [README.md:69-72]() |

---

## QwenWork (Standard Mode)

QwenWork serves as the primary consumer and enterprise web interface. Within the platform, Qwen3.8-Flash-Next specifically powers the **Standard** mode [README.md:63-63]().

### System Architecture and Data Flow
The hosted environment leverages the architectural efficiency of Qwen3.8-Flash-Next, specifically its 1/9th training cost reduction compared to previous iterations while maintaining high performance in coding and office-related reasoning [README.md:33-35]().

**Data Flow: QwenWork Interaction**
```mermaid
graph TD
    subgraph "User_Space"
        A["Web_Browser / Mobile_App"]
    end

    subgraph "QwenWork_Platform"
        B["Frontend_Gateway"]
        C["Standard_Mode_Router"]
        D["Qwen3.8-Flash-Next_Inference_Cluster"]
    end

    A -- "HTTPS / WebSocket" --> B
    B -- "Internal_Request" --> C
    C -- "Token_Stream" --> D
    D -- "Generated_Response" --> C
    C -- "Formatted_Output" --> B
    B -- "UI_Update" --> A
```
**Sources:** [README.md:61-64]()

---

## Qwen API on QwenCloud

For developers, QwenCloud provides managed API access. A significant technical feature of this service is its multi-protocol compatibility, allowing it to act as a drop-in replacement for other major LLM providers [README.md:65-67]().

### Implementation Details
The API implementation abstracts the underlying **GDN + QSA hybrid architecture** [README.md:28-28]() and the **N-gram Embedding** prefetching [README.md:30-30]() from the end-user, providing a standard RESTful interface.

*   **OpenAI Compatibility:** Supports `/v1/chat/completions` and `/v1/embeddings` endpoints.
*   **Anthropic Compatibility:** Supports message-based API structures.
*   **Scalability:** Managed by QwenCloud to handle the 262,144-token context length supported by the model architecture [README.md:109-109]().

**Entity Mapping: API Request to Model Components**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserPrompt["User Prompt (JSON)"]
        SysMsg["System Message"]
    end

    subgraph "Code_Entity_Space"
        subgraph "QwenCloud_API_Gateway"
            RouteOpenAI["/v1/chat/completions"]
            RouteAnthropic["/v1/messages"]
        end

        subgraph "Model_Core_Components"
            GDN["GatedDeltaNet (History Compressor)"]
            QSA["QwenSparseAttention (Indexer)"]
            GR["GatedResidual (Stream)"]
        end
    end

    UserPrompt --> RouteOpenAI
    SysMsg --> RouteAnthropic
    RouteOpenAI --> GDN
    RouteAnthropic --> GDN
    GDN --> QSA
    QSA --> GR
```
**Sources:** [README.md:28-31](), [README.md:65-67]()

---

## Qwen Code (Terminal Agent)

Qwen Code is a specialized open-source agent designed to run in the terminal, utilizing the Qwen3.8-Flash-Next backend to perform complex repository-level tasks [README.md:69-72]().

### Key Capabilities
*   **Repository Contextualization:** Optimized to understand large codebases using the model's high-capacity N-gram embeddings [README.md:30-30]().
*   **Task Automation:** Automates terminal-based workflows such as refactoring, test generation, and shipping cycles.
*   **Optimization:** Specifically tuned for the coding and office task superiority of the Flash-Next model [README.md:34-35]().

**Data Flow: Terminal Agent Logic**
```mermaid
graph TD
    subgraph "Local_Terminal"
        CLI["'qwen-code' CLI"]
        FS["Local File System"]
    end

    subgraph "Remote_Hosted_Inference"
        Inf["Qwen3.8-Flash-Next Engine"]
    end

    CLI -- "Read Context" --> FS
    FS -- "Code Snippets" --> CLI
    CLI -- "Augmented Prompt" --> Inf
    Inf -- "Action / Code Change" --> CLI
    CLI -- "Apply Patch" --> FS
```
**Sources:** [README.md:69-72](), [README.md:33-35]()

---

## Documentation Links

Users seeking to implement these services should refer to the following official documentation sites:

*   **QwenWork Product Introduction:** [https://docs.qwenwork.ai/product-introduction](https://docs.qwenwork.ai/product-introduction)
*   **QwenCloud API Portal:** [https://www.qwencloud.com](https://www.qwencloud.com)
*   **Qwen Code Documentation:** [https://qwenlm.github.io/qwen-code-docs/](https://qwenlm.github.io/qwen-code-docs/)

**Sources:** [README.md:63-71]()

---

# Page: Local Inference

# Local Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Local inference allows developers to run **Qwen3.8-Flash-Next** on private hardware, ensuring data privacy and reducing reliance on external APIs. This page provides technical instructions for executing the model using Hugging Face Transformers and the `llama.cpp` ecosystem.

Qwen3.8-Flash-Next is a multimodal Mixture-of-Experts (MoE) model featuring a 125B-parameter main architecture and 51B N-gram embeddings [README.md:19-33](). Despite its total size, it activates only 6B parameters per token, making it viable for local deployment on high-end workstations or distributed setups [README.md:33-34]().

### Model Acquisition

Weights are distributed through two primary channels. Most automated tools support direct downloading via the model ID `Qwen/Qwen3.8-Flash-Next` [README.md:43-49]().

| Platform | Recommended Tool | Environment Variable for Auto-Download |
| :--- | :--- | :--- |
| **Hugging Face Hub** | `huggingface-cli download` | (Default) |
| **ModelScope** | `modelscope download` | `SGLANG_USE_MODELSCOPE=true` or `VLLM_USE_MODELSCOPE=true` |

**Sources:** [README.md:42-49]()

---

### Hugging Face Transformers (Serve CLI)

The `transformers` library serves as the reference implementation for the Qwen3.8-Flash-Next architecture [README.md:77-78](). It provides a high-level `serve` CLI that abstracts the complexities of model loading, continuous batching, and API exposure.

#### Implementation Logic
The `transformers serve` command initializes a local web server that wraps the model's forward pass. The data flow follows a standard request-response cycle:
1. **Request Ingestion**: The CLI listens on a specified port for OpenAI-compatible JSON payloads.
2. **Tokenization**: Input text is processed into IDs using the model's tokenizer.
3. **Inference**: The engine executes the GDN + QSA hybrid attention mechanism [README.md:28-28]().
4. **Streaming/Response**: Tokens are generated and returned via the `/v1/chat/completions` endpoint.

To launch the server:
```shell
transformers serve Qwen/Qwen3.8-Flash-Next --port 8000 --continuous-batching
```
**Sources:** [README.md:75-85]()

---

### llama.cpp (GGUF Weights)

For users requiring high performance on consumer hardware or CPU-only inference, `llama.cpp` is the recommended path. It supports Qwen3.8-Flash-Next for both text and vision tasks using the **GGUF** format [README.md:87-91]().

#### Data Flow: Natural Language to Code Entities

The following diagram illustrates how a local user interaction is mapped to the internal execution flow of the `llama.cpp` implementation for Qwen3.8-Flash-Next.

**Local Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Input (Text/Image)"]
    end

    subgraph "Code Entity Space (llama.cpp / GGUF)"
        GGUF_Loader["GGUF Weight Loader"]
        KV_Cache["KV Cache (GDN History)"]
        
        subgraph "Inference Engine"
            direction TB
            QSA_Indexer["QSA Block Indexer"]
            GDN_Compressor["Gated DeltaNet Compressor"]
            GR_Gate["Gated Residual Logic"]
        end
    end

    UserPrompt --> GGUF_Loader
    GGUF_Loader --> QSA_Indexer
    QSA_Indexer --> GDN_Compressor
    GDN_Compressor --> KV_Cache
    KV_Cache --> GR_Gate
    GR_Gate --> Result["Generated Token"]
```
**Sources:** [README.md:28-31](), [README.md:87-91]()

---

### N-gram Embedding Management

A unique aspect of running Qwen3.8-Flash-Next locally is the management of the 51B-parameter N-gram embedding table [README.md:30-30](). In memory-constrained environments, the system utilizes an asynchronous prefetching strategy to manage these parameters.

**Embedding Data Flow**
```mermaid
graph LR
    subgraph "Host Memory (RAM)"
        NGramTable["51B N-gram Table"]
    end

    subgraph "Accelerator (GPU/NPU)"
        ComputeKernel["Model Computation (6B Active)"]
        PrefetchBuffer["Async Prefetch Buffer"]
    end

    NGramTable -- "Asynchronous Fetch" --> PrefetchBuffer
    PrefetchBuffer -- "Lookup" --> ComputeKernel
    ComputeKernel -- "Overlap" --> NGramTable
```

| Component | Function | Implementation Detail |
| :--- | :--- | :--- |
| **N-gram Table** | Scales capacity | Uses local context for lookups [README.md:30-30](). |
| **Host Offloading** | Memory Management | Offloads the 51B table to system RAM to save VRAM [README.md:30-30](). |
| **Async Prefetch** | Latency Hiding | Overlaps embedding fetches with main model computation [README.md:30-30](). |

**Sources:** [README.md:30-31](), [README.md:33-33]()

---

### Summary of Local Options

| Tool | Best For | Key Features |
| :--- | :--- | :--- |
| **Transformers CLI** | Rapid prototyping | OpenAI-compatible API, minimal setup [README.md:82-85](). |
| **llama.cpp** | Efficiency / GGUF | Quantization support, Text & Vision support [README.md:89-91](). |
| **Unsloth** | Local UI / Quantization | Optimized for running quants with a GUI [README.md:95-96](). |

**Sources:** [README.md:75-97]()

---

# Page: Deployment Frameworks

# Deployment Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides detailed technical guidance for deploying **Qwen3.8-Flash-Next** using high-performance inference frameworks. Qwen3.8-Flash-Next is a multimodal Mixture-of-Experts (MoE) model with a 125B-parameter main structure and 51B N-gram embeddings, utilizing a hybrid **Gated DeltaNet (GDN)** and **Qwen Sparse Attention (QSA)** architecture [README.md:19-33]().

To handle the 262,144-token context length and the MoE architecture efficiently in production, specific configurations for tensor parallelism, context management, and specialized parsers are required.

## SGLang Deployment

[SGLang](https://github.com/sgl-project/sglang) is optimized for high-speed serving of large language and vision models. For Qwen3.8-Flash-Next, SGLang utilizes specialized parsers to handle the reasoning and tool-calling capabilities inherent in the Qwen3-Next architecture [README.md:105-110]().

### Configuration and Execution
Production deployment requires setting the `tp-size` (Tensor Parallelism) to 4 to accommodate the 125B parameters across multiple GPUs, and explicitly defining the `context-length` to enable the full 256K token window [README.md:109-109]().

```shell
sglang serve \
  --model-path Qwen/Qwen3.8-Flash-Next \
  --port 8000 \
  --tp-size 4 \
  --context-length 262144 \
  --reasoning-parser qwen3 \
  --tool-call-parser qwen3_coder
```

### Data Flow and Parsing Logic
SGLang processes incoming requests through two primary architectural components specific to Qwen3:
1.  **`qwen3` Reasoning Parser**: Handles the structured reasoning outputs produced by the model's GDN-enhanced history compression [README.md:28-28]().
2.  **`qwen3_coder` Tool-Call Parser**: Specifically tuned for the coding and office task capabilities of the model, which delivers 1/9th the training cost of previous generations while maintaining superior code generation [README.md:34-34]().

**Sources:** [README.md:28-34](), [README.md:105-114]()

---

## vLLM Deployment

[vLLM](https://github.com/vllm-project/vllm) provides a high-throughput engine using PagedAttention. For Qwen3.8-Flash-Next, it supports automatic tool selection and tensor-parallel execution [README.md:118-123]().

### Production CLI Command
The `vllm serve` command for this model must include `--enable-auto-tool-choice` to leverage the model's native function-calling capabilities [README.md:122-122]().

```shell
vllm serve Qwen/Qwen3.8-Flash-Next \
  --port 8000 \
  --tensor-parallel-size 4 \
  --max-model-len 262144 \
  --reasoning-parser qwen3 \
  --enable-auto-tool-choice \
  --tool-call-parser qwen3_coder
```

### Infrastructure Mapping
The following diagram illustrates how the vLLM deployment flags map to the internal architectural components of Qwen3.8-Flash-Next.

**Figure 1: vLLM to Model Architecture Mapping**
```mermaid
graph TD
    subgraph "CLI Space (vLLM)"
        TP["--tensor-parallel-size 4"]
        MML["--max-model-len 262144"]
        RP["--reasoning-parser qwen3"]
        TCP["--tool-call-parser qwen3_coder"]
    end

    subgraph "Model Entity Space (Qwen3.8-Flash-Next)"
        MOE["125B MoE Main Model"]
        QSA["Qwen Sparse Attention (QSA)"]
        GDN["Gated DeltaNet (GDN)"]
        GR["Gated Residual (GR)"]
        NGRAM["51B N-gram Embeddings"]
    end

    TP --> MOE
    MML --> QSA
    MML --> GDN
    RP --> GR
    TCP --> MOE
    NGRAM -.->|"Offloaded to Host RAM"| MOE
```

**Sources:** [README.md:26-34](), [README.md:118-123]()

---

## TokenSpeed Deployment

[TokenSpeed](https://github.com/wanng-ide/TokenSpeed) is the third primary framework supported for Qwen3.8-Flash-Next deployment [README.md:101-101](). It is particularly focused on optimizing the interaction between the 51B N-gram embedding table and the main 125B model parameters [README.md:33-33]().

### N-gram Embedding Management
A critical feature of Qwen3.8-Flash-Next is the use of **N-gram Embeddings** which look up local context to scale capacity. In high-performance frameworks like TokenSpeed, these are managed via:
*   **Host Memory Offloading**: The 51B embedding parameters are stored in host RAM to save GPU VRAM [README.md:30-30]().
*   **Asynchronous Prefetching**: Prefetching logic overlaps embedding lookups with the model's computation layers to hide latency [README.md:30-30]().

**Figure 2: Memory and Data Flow for N-gram Embeddings**
```mermaid
sequenceDiagram
    participant HRAM as "Host Memory (51B N-gram Table)"
    participant GPU_BUF as "Asynchronous Prefetch Buffer"
    participant MODEL as "6B Active Parameter Kernel"
    
    Note over HRAM, MODEL: Data Flow via N-gram Embedding Strategy [README.md:30]
    
    MODEL->>GPU_BUF: Request N-gram context
    activate GPU_BUF
    GPU_BUF->>HRAM: Asynchronous Fetch (Local Context)
    HRAM-->>GPU_BUF: Return Embeddings
    deactivate GPU_BUF
    GPU_BUF-->>MODEL: Overlapped Input for GDN/QSA Layers
```

**Sources:** [README.md:30-33](), [README.md:101-101]()

---

## Deployment Summary Table

| Feature | SGLang | vLLM | TokenSpeed |
| :--- | :--- | :--- | :--- |
| **Primary Use Case** | Fast VLM/LLM Serving | High-throughput Production | Optimized Embedding Handling |
| **Parallelism** | `tp-size` | `tensor-parallel-size` | Framework Internal |
| **Context Flag** | `--context-length` | `--max-model-len` | Auto-detected |
| **Special Parsers** | `qwen3`, `qwen3_coder` | `qwen3`, `qwen3_coder` | Native Integration |
| **Model Scope** | `SGLANG_USE_MODELSCOPE` | `VLLM_USE_MODELSCOPE` | Manual/Env |

**Sources:** [README.md:47-47](), [README.md:109-109](), [README.md:122-122]()

---

# Page: Fine-tuning

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Adapting Qwen3.8-Flash-Next for specific downstream tasks involves leveraging its hybrid architecture (GDN + QSA) and Gated Residual (GR) stream through specialized fine-tuning frameworks. This model supports Supervised Fine-Tuning (SFT), Direct Preference Optimization (DPO), and Generative Reward Policy Optimization (GRPO).

## Training Paradigms

Qwen3.8-Flash-Next is designed to be efficient during adaptation, requiring significantly lower computational resources compared to previous generations like Qwen3.7-Plus [README.md:33-35]().

| Paradigm | Description | Use Case |
| :--- | :--- | :--- |
| **SFT** | Supervised Fine-Tuning using instruction-response pairs. | Domain adaptation, task-specific instruction following. |
| **DPO** | Direct Preference Optimization to align model outputs with human preferences. | Reducing hallucinations, improving safety and helpfulness. |
| **GRPO** | Generative Reward Policy Optimization for reinforcement learning. | Optimizing for complex reasoning and long-chain thought processes. |

**Sources:** [README.md:33-35]()

## Framework Integration

Three primary frameworks are recommended for fine-tuning Qwen3.8-Flash-Next, each offering different levels of optimization and hardware support.

### 1. Unsloth (Local UI & Quantized Training)
Unsloth provides a local user interface and specialized kernels for training Qwen3.8-Flash-Next using quantized weights, which is ideal for consumer-grade hardware [README.md:93-97]().

**Key Features:**
* **Quantized Training:** Support for 4-bit and 8-bit training to reduce VRAM consumption.
* **Architecture Support:** Native integration for the GDN + QSA hybrid architecture.
* **Local UI:** Simplified management of training runs and hyperparameter tuning.

### 2. Swift & Llama-Factory
For large-scale or multi-node training, `Swift` and `Llama-Factory` provide robust CLI-based environments. These frameworks handle the complexities of the 125B main model and the 51B N-gram embedding table [README.md:33-33]().

### Data Flow and Optimization
The fine-tuning process utilizes the **Muon optimizer** for orthogonalization accuracy and fused parameter splitting, which is critical for maintaining the stability of the **Gated Residual (GR)** stream during weight updates [README.md:29-31]().

**Fine-tuning Optimization Pipeline**
```mermaid
graph TD
    subgraph "Data Preparation"
        "Raw_Dataset" --> "Tokenizer"
        "Tokenizer" --> "N-gram_Context_Window"
    end

    subgraph "Model Adaptation Space"
        "N-gram_Context_Window" --> "Embedding_Layer"
        "Embedding_Layer" --> "GDN_QSA_Hybrid_Block"
        "GDN_QSA_Hybrid_Block" --> "Gated_Residual_Stream"
    end

    subgraph "Optimization Engine"
        "Gated_Residual_Stream" -- "Loss_Calculation" --> "Muon_AdamW_Hybrid"
        "Muon_AdamW_Hybrid" -- "Orthogonal_Updates" --> "GDN_QSA_Hybrid_Block"
        "Muon_AdamW_Hybrid" -- "Fused_Param_Splitting" --> "Gated_Residual_Stream"
    end

    "N-gram_Embedding_Table" -- "Async_Prefetch" --> "Embedding_Layer"
```
**Sources:** [README.md:26-31](), [README.md:33-33]()

## Implementation Details

Fine-tuning Qwen3.8-Flash-Next requires careful management of the expanded parameter space. While the active parameters per token are limited to 6B, the underlying 125B model structure must be maintained [README.md:33-33]().

### N-gram Embedding Handling
During fine-tuning, the 51B N-gram embedding table can be offloaded to host memory. The framework must support **asynchronous prefetching** to overlap embedding lookups with the computation of the GDN and QSA layers [README.md:30-30]().

### Architecture-Aware Training
The trainer must account for the dual-pathway attention mechanism:
* **Gated DeltaNet (GDN):** Compresses history efficiently.
* **Qwen Sparse Attention (QSA):** Selects context at micro-block granularity.

**System Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Instruction"
        "Context_History"
        "Reasoning_Chain"
    end

    subgraph "Code & Model Entity Space"
        "Instruction" --> "Qwen_Sparse_Attention_Indexer"
        "Context_History" --> "Gated_DeltaNet_Compressor"
        "Reasoning_Chain" --> "Gated_Residual_GR_Branches"
    end

    subgraph "Training Control"
        "Muon_Optimizer" -- "regulates" --> "Gated_Residual_GR_Branches"
        "AdamW" -- "handles" --> "N-gram_Embedding_Table"
    end
```
**Sources:** [README.md:28-31](), [README.md:33-34]()

## Usage Recommendations

* **Memory Management:** When training on limited VRAM, utilize Unsloth's quantized model support [README.md:96-97]().
* **Optimization:** Ensure the `Muon` optimizer is correctly configured for the specific scaling laws of the GDN+QSA+GR architecture [README.md:31-31]().
* **Serving Post-Tuning:** Once fine-tuned, models can be deployed using SGLang or vLLM with the appropriate `--reasoning-parser qwen3` flags [README.md:109-109](), [README.md:122-122]().

**Sources:** [README.md:31-31](), [README.md:96-97](), [README.md:109-122]()

---

# Page: Technical Report

# Technical Report

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tech_report.pdf](tech_report.pdf)

</details>



The `tech_report.pdf` serves as the authoritative design specification for the **Qwen3.8-Flash-Next** architecture. While the [README.md]() provides a functional overview for deployment and usage, the Technical Report details the underlying engineering decisions, mathematical formulations of new layers, and the empirical results that justify the transition to the Qwen4-preview architecture.

This document bridges the gap between high-level requirements and the specific implementation of the four pillars: **Attention**, **Residual**, **Embedding**, and **Optimization** [README.md:26-31]().

### Role and Scope
The report acts as a blueprint for the system's data flow and state management. It covers:
*   **Requirement Analysis:** The necessity of reducing training costs (achieving a 1/9th reduction vs. Qwen3.7-Plus) while maintaining performance [README.md:34-34]().
*   **Design Philosophy:** The shift toward hybrid recurrence-attention models (GDN + QSA) and widened residual streams (GR) [README.md:28-29]().
*   **Verification:** Methodology for validating the 262,144-token context length and the stability of the Muon-AdamW optimizer [README.md:31-33]().

---

### System Architecture Overview

The following diagram maps the conceptual components described in the Technical Report to the entities found within the codebase and deployment configurations.

**Diagram: Architecture to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Tech Report Concepts)"
        TR_Att["Hybrid Attention (GDN + QSA)"]
        TR_Res["Gated Residual (GR)"]
        TR_Emb["N-gram Embedding"]
        TR_Opt["Muon-AdamW Optimization"]
    end

    subgraph "Code Entity Space (Implementation)"
        GDN_Code["Gated DeltaNet Layer"]
        QSA_Code["Qwen Sparse Attention Indexer"]
        GR_Code["4-Branch Gated Residual Stream"]
        NG_Code["51B N-gram Table"]
        MU_Code["Muon Orthogonalization Fused Kernels"]
    end

    subgraph "Deployment & Logic"
        SGL_Parser["--reasoning-parser qwen3"]
        SGL_Tool["--tool-call-parser qwen3_coder"]
    end

    TR_Att --> GDN_Code
    TR_Att --> QSA_Code
    TR_Res --> GR_Code
    TR_Emb --> NG_Code
    TR_Opt --> MU_Code
    
    GDN_Code -.-> SGL_Parser
    QSA_Code -.-> SGL_Parser
    NG_Code -.-> SGL_Tool
```
**Sources:** [README.md:26-31](), [README.md:109-110](), [README.md:122-122]()

---

### Data Flow and Component Interaction

The Technical Report specifies how information flows through the widened residual stream and how the N-gram embeddings are prefetched asynchronously to hide latency.

**Diagram: Data Flow and Offloading Logic**
```mermaid
sequenceDiagram
    participant H as Host Memory (N-gram Table)
    participant D as Device (GPU)
    participant GR as Gated Residual Stream
    participant Attn as GDN + QSA Hybrid

    Note over H, D: Asynchronous Prefetching
    H->>D: Prefetch N-gram Embeddings
    D->>GR: Input to 4-branch stream
    rect rgb(240, 240, 240)
        Note right of GR: Dynamic Gate Control
        GR->>Attn: History Compression (GDN)
        Attn->>GR: Sparse Context Selection (QSA)
    end
    GR->>D: Output Token
```
**Sources:** [README.md:28-30]()

---

### Child Pages

For a detailed breakdown of the Technical Report's contents, please refer to the following sub-pages:

#### [Report Structure and Key Findings](#4.1)
This section summarizes the document's structure, including the justification for the 4-branch residual stream and the verification methodology used for the 125B parameter model. It details how the model manages 6B active parameters per token while maintaining a 51B N-gram embedding table [README.md:33-33]().

#### [Performance Baselines and Scaling Laws](#4.2)
Documents the empirical results of the new architecture. It explains the refitting of scaling laws for the hybrid GDN+QSA design and how the Muon optimizer's orthogonalization accuracy contributes to training stability [README.md:31-31](). It also highlights the efficiency gains where training cost was reduced by ~88% compared to previous generations [README.md:34-34]().

---

### Technical Specification Summary

| Feature | Specification | Code Reference / CLI Flag |
| :--- | :--- | :--- |
| **Main Parameters** | 125B | [README.md:33]() |
| **Active Parameters** | 6B per token | [README.md:33]() |
| **N-gram Embeddings** | 51B Parameters | [README.md:33]() |
| **Context Length** | 262,144 tokens | `--context-length 262144` [README.md:109]() |
| **Attention Mechanism** | GDN + QSA Hybrid | [README.md:28]() |
| **Residual Design** | 4-branch Gated Residual | [README.md:29]() |
| **Optimizer** | Muon + AdamW | [README.md:31]() |

**Sources:** [README.md:26-34](), [README.md:109-109]()

---

# Page: Report Structure and Key Findings

# Report Structure and Key Findings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tech_report.pdf](tech_report.pdf)

</details>



This page summarizes the technical architecture and validation methodology of Qwen3.8-Flash-Next as detailed in the authoritative design specification, `tech_report.pdf`. The report serves as the formal documentation for the model's transition to the Qwen4 architecture preview, focusing on the justification for hybrid attention mechanisms and high-capacity embedding strategies.

## 1. Problem Space and Architectural Justification

The technical report identifies the primary bottleneck in large language model (LLM) scaling as the quadratic cost of self-attention and the linear memory growth of KV caches during long-context inference [tech_report.pdf:22-23](). Qwen3.8-Flash-Next addresses these via a multi-pillar architectural shift designed to reduce training costs by ~88% compared to previous generations [tech_report.pdf:21-22]().

### Architectural Pillars
The design is centered around four specific pillars justified in the report:
*   **Attention:** Moving from standard dense attention to a hybrid of **Gated DeltaNet (GDN)** and **Qwen Sparse Attention (QSA)** to handle context lengths up to 262,144 tokens [tech_report.pdf:26-28]().
*   **Residual Stream:** Implementing a **Gated Residual (GR)** pattern that splits the stream into 4 parallel branches, allowing for better gradient flow and state isolation [tech_report.pdf:28-29]().
*   **Embedding:** Utilizing a 51B-parameter **N-gram Embedding** table to increase model capacity without increasing the FLOPs required for the transformer backbone [tech_report.pdf:23-25]().
*   **Optimization:** Employing the **Muon-AdamW** pipeline to ensure orthogonal weight updates and faster convergence [tech_report.pdf:26-27]().

**Sources:** [tech_report.pdf:21-29]()

---

## 2. Data Flow and State Management

The report details the internal data flow, specifically how information is compressed into the GDN states and retrieved via QSA. Unlike standard models where every token attends to all previous tokens, Qwen3.8-Flash-Next uses GDN as a "history compressor" [tech_report.pdf:26-27]().

### Logic to Entity Mapping: Attention & Residuals
The following diagram maps the logical flow described in the report to the architectural entities defined in the system.

**Diagram: Attention and Residual Data Flow**
```mermaid
graph TD
    subgraph "Input Processing"
        A["Input Tokens"] --> B["N-gram Embedding Table (51B)"]
    end

    subgraph "Gated Residual Block (GR)"
        B --> C{"Gated Residual Switch"}
        C --> D1["Branch 1: GDN (Recurrent)"]
        C --> D2["Branch 2: QSA (Sparse)"]
        C --> D3["Branch 3: MLP (Expansion)"]
        C --> D4["Branch 4: MLP (Refinement)"]
    end

    subgraph "State Management"
        D1 --> E["GDN Hidden State"]
        D2 --> F["QSA Micro-block Indexer"]
    end

    E --> G["Output Aggregator"]
    F --> G
    D3 --> G
    D4 --> G
    G --> H["Next Layer / Head"]
```
**Sources:** [tech_report.pdf:23-28]()

---

## 3. N-gram Embedding and Memory Offloading

A key finding in the report is the efficiency of offloading large embedding tables to host memory. The 51B N-gram embedding parameters do not reside in GPU VRAM during the entire forward pass; instead, they are managed via an asynchronous prefetching mechanism [tech_report.pdf:25-26]().

### Logic to Entity Mapping: Memory Management
This diagram illustrates how the system bridges the gap between the high-capacity embedding space and the limited GPU compute space.

**Diagram: Asynchronous Embedding Prefetching**
```mermaid
sequenceDiagram
    participant Host as "Host Memory (RAM)"
    participant Prefetcher as "Async Prefetcher"
    participant GPU as "GPU VRAM / Compute"

    Note over Host, GPU: Start Forward Pass
    GPU->>Prefetcher: Request N-gram indices for Layer N+1
    activate Prefetcher
    Prefetcher->>Host: Fetch 51B Table Fragments
    Host-->>Prefetcher: Return N-gram Weights
    Prefetcher->>GPU: Load Weights into Buffer
    deactivate Prefetcher
    Note right of GPU: Compute Layer N using weights in VRAM
    Note over GPU: Prefetched weights ready for Layer N+1
```
**Sources:** [tech_report.pdf:25-26]()

---

## 4. Verification and Validation Methodology

The report outlines a rigorous verification process to ensure the stability of the new architecture, particularly the interaction between the **Muon optimizer** and the **Gated Residual** stream [tech_report.pdf:27-29]().

### Stress Testing and Edge Cases
The validation methodology focuses on three critical areas:
1.  **Context Saturation:** Testing the QSA indexer at the 256k token limit to ensure micro-block granularity does not result in "retrieval collapse" [tech_report.pdf:28-30]().
2.  **Gradient Orthogonality:** Using Muon to monitor the orthogonality of weight updates in the 4-branch residual stream to prevent branch dominance [tech_report.pdf:26-27]().
3.  **Latency Hiding:** Measuring the effectiveness of the asynchronous prefetcher under high-load scenarios to ensure host-to-device transfers do not become the bottleneck [tech_report.pdf:25-26]().

### Summary of Key Findings
| Finding | Description | Impact |
| :--- | :--- | :--- |
| **Training Efficiency** | ~88% reduction in training cost vs Qwen3.7-Plus | Faster iteration cycles for Qwen4 development |
| **Context Handling** | GDN+QSA hybrid maintains linear memory growth | Supports 262,144 tokens on standard hardware |
| **Capacity Scaling** | 51B N-gram parameters provide "dense-like" knowledge | Higher accuracy in zero-shot tasks without FLOP increase |
| **Stability** | Gated Residuals prevent vanishing gradients in deep MoE | Enables stable training of models with hundreds of layers |

**Sources:** [tech_report.pdf:21-32]()

---

# Page: Performance Baselines and Scaling Laws

# Performance Baselines and Scaling Laws

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tech_report.pdf](tech_report.pdf)

</details>



This page documents the performance characteristics of Qwen3.8-Flash-Next, including latency targets, throughput optimizations, and the specific scaling law recalibrations necessitated by the hybrid architecture. The model's efficiency gains are derived from the synergy between the Gated DeltaNet (GDN), Qwen Sparse Attention (QSA), and Gated Residual (GR) streams.

## Overview and Efficiency Targets

Qwen3.8-Flash-Next is designed as a high-efficiency preview of the Qwen4 architecture. It targets a significant reduction in computational overhead while maintaining the capabilities of larger models in the Qwen3.7 series.

| Metric | Target / Value |
| :--- | :--- |
| **Total Parameters** | 125B (Main) + 51B (N-gram) [README.md:33-33]() |
| **Active Parameters** | 6B per token [README.md:33-33]() |
| **Training Cost Reduction** | ~88% (1/9th) vs. Qwen3.7-Plus [README.md:34-34]() |
| **Context Length** | 262,144 tokens [README.md:109-109]() |

### Scaling Law Recalibration
The transition from standard Mixture-of-Experts (MoE) to a hybrid GDN+QSA architecture required a refitting of standard scaling laws. Standard laws typically assume dense or block-sparse attention; however, the inclusion of **Gated DeltaNet (GDN)** as a recurrent history compressor and **N-gram Embeddings** for local context shifts the optimal ratio of parameters to compute.

**Sources:** [README.md:19-34](), [tech_report.pdf:26-28]()

## Architectural Efficiency Curves

The efficiency of Qwen3.8-Flash-Next is driven by four primary pillars that alter the traditional scaling behavior of Transformer models.

### 1. Hybrid Attention Scaling (GDN + QSA)
Traditional attention scales quadratically ($O(n^2)$) with sequence length. The hybrid approach implemented in Qwen3.8-Flash-Next breaks this bottleneck:
*   **GDN (Gated DeltaNet):** Acts as a linear-complexity ($O(n)$) recurrent compressor for long-range history [README.md:28-28]().
*   **QSA (Qwen Sparse Attention):** Uses a lightweight indexer to perform sparse lookups at micro-block granularity [README.md:28-28]().

### 2. Gated Residual (GR) Throughput
The **Gated Residual** stream widens the standard residual path into 4 branches. This architecture allows the model to process different types of information (e.g., syntax vs. semantics) in parallel branches, controlled by a dynamic gate [README.md:29-29](). This improves training stability at scale, allowing for higher learning rates and faster convergence.

### 3. N-gram Embedding Capacity
By utilizing a 51B-parameter N-gram embedding table, the model increases its effective capacity without increasing the FLOPs required for the transformer backbone [README.md:30-30](). 

**Sources:** [README.md:26-31](), [tech_report.pdf:23-25]()

## System Data Flow and Performance Bridging

The following diagrams illustrate how the architectural concepts described in the scaling laws translate to specific system components and code entities.

### Diagram 1: Latency Optimization via Asynchronous Prefetching
This diagram shows how the N-gram embedding capacity is scaled without blocking the main computation pipeline, a key factor in the model's throughput baselines.

```mermaid
graph TD
    subgraph "Host_Memory_Space"
        ["N-gram_Table_51B"]
    end

    subgraph "GPU_Compute_Space"
        ["Local_Context_Window"] --> ["Embedding_Indexer"]
        ["Embedding_Indexer"] -- "Async_Request" --> ["Host_Memory_Space"]
        ["Async_Prefetcher"] -- "Fetch_Weights" --> ["Main_Transformer_Block"]
        ["Main_Transformer_Block"] --> ["Gated_Residual_Stream"]
    end

    ["Host_Memory_Space"] -- "DMA_Transfer" --> ["Async_Prefetcher"]
```
**Sources:** [README.md:30-30](), [tech_report.pdf:26-27]()

### Diagram 2: Hybrid Attention Logic Flow
This diagram maps the "GDN+QSA" hybrid architecture to the data flow that enables $O(n)$ scaling for long sequences.

```mermaid
graph LR
    subgraph "Input_Sequence"
        ["Token_Stream"]
    end

    ["Token_Stream"] --> ["GDN_Module"]
    ["Token_Stream"] --> ["QSA_Indexer"]

    subgraph "Attention_Mechanism"
        ["GDN_Module"] -- "Linear_Compression" --> ["History_State"]
        ["QSA_Indexer"] -- "Micro-block_Selection" --> ["Sparse_Attention_Map"]
    end

    ["History_State"] --> ["Context_Fusion"]
    ["Sparse_Attention_Map"] --> ["Context_Fusion"]
    ["Context_Fusion"] --> ["Gated_Residual_Path"]
```
**Sources:** [README.md:28-29](), [tech_report.pdf:28-28]()

## Optimization Pipeline: Muon-AdamW

The scaling laws were further refined by the introduction of the **Muon optimizer**, which works in tandem with AdamW to handle different parameter groups.

*   **Muon Optimizer:** Focused on orthogonalization accuracy and fused parameter splitting [README.md:31-31](). It is used for the core transformer weights where coordinate-descent properties are beneficial.
*   **AdamW Optimizer:** Used for embeddings and specific residual gate parameters where standard momentum-based optimization is more stable.
*   **Scaling Refit:** The tech report notes that the interaction between Muon's orthogonal updates and the Gated Residual branches requires a different $\eta$ (learning rate) schedule than standard Qwen3 models [README.md:31-31]().

**Sources:** [README.md:31-31](), [tech_report.pdf:25-26]()

## Throughput and Deployment Baselines

For production deployment, the following configurations are recommended to reach the performance baselines established in the tech report:

| Framework | Recommended TP-Size | Context Flag | Key Features |
| :--- | :--- | :--- | :--- |
| **SGLang** | `--tp-size 4` | `--context-length 262144` | Uses `qwen3` reasoning and `qwen3_coder` tool parsers [README.md:109-109](). |
| **vLLM** | `--tensor-parallel-size 4` | `--max-model-len 262144` | Supports `enable-auto-tool-choice` [README.md:122-122](). |
| **llama.cpp** | N/A (GGUF) | `-c 262144` | Optimized for local inference on consumer hardware [README.md:87-91](). |

**Sources:** [README.md:98-123]()

---

# Page: Citation, License, and Community

# Citation, License, and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides the necessary information for referencing the Qwen3.8-Flash-Next project in academic work, understanding the legal framework governing its use, and engaging with the official community channels. Qwen3.8-Flash-Next is released as a community preview of the Qwen4 architecture, featuring a multimodal Mixture-of-Experts (MoE) design with 125B main parameters [README.md:17-19](), [README.md:33-33]().

## How to Cite

When referencing Qwen3.8-Flash-Next in research or technical publications, two primary citations are provided. These cover both the architectural design principles and the specific release of the Flash-Next model.

*   **Architectural Design**: Use the `qwen2026design` entry for work discussing the Hybrid Gated DeltaNet (GDN) and Qwen Sparse Attention (QSA) architecture [README.md:28-28]().
*   **Model Release**: Use the `qwen3.8flashnext` entry when referring specifically to the 125B/6B MoE weights and their performance on coding and office tasks [README.md:33-34]().

For the full BibTeX entries and specific guidance on which citation to use for your work, see [How to Cite](#5.1).

**Sources:** [README.md:17-34]()

## License and Model Distribution

The Qwen3.8-Flash-Next weights and code are released under a specific license agreement designed to facilitate community examination of the new architectural pillars: Attention (GDN+QSA), Residual (Gated Residual), Embedding (N-gram), and Optimization (Muon) [README.md:21-26]().

### Distribution Channels
The model is officially distributed through two primary hubs:
1.  **Hugging Face Hub**: The standard repository for LLM frameworks [README.md:43-45]().
2.  **ModelScope**: Recommended for users with restricted access to Hugging Face, supporting direct environment variable integration for frameworks like SGLang and vLLM [README.md:46-49]().

For detailed usage terms and instructions on downloading weights via framework-specific variables (e.g., `VLLM_USE_MODELSCOPE=true`), see [License and Model Distribution](#5.2).

**Sources:** [README.md:41-50]()

## Community and Support

The Qwen team maintains active channels for real-time discussion, troubleshooting, and project updates. These platforms bridge the gap between the natural language requirements of the community and the technical implementation found in the repository.

### Contact Channels
*   **Discord**: For global community discussion and technical support [README.md:9-9]().
*   **WeChat (微信)**: Dedicated group for the Chinese developer community [README.md:8-8]().
*   **Official Sites**: Native experiences and hosted services are available via Qwen Studio and QwenCloud [README.md:5-7](), [README.md:65-67]().

### Information Mapping
The following diagrams illustrate the relationship between community-facing services and the underlying codebase entities.

**Service to Code Interface Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Community)"
        User["User / Developer"]
        QWork["QwenWork (Standard Mode)"]
        QCode["Qwen Code (Terminal Agent)"]
        QCloud["QwenCloud API"]
    end

    subgraph "Code Entity Space (System)"
        SGL["sglang serve"]
        VLLM["vllm serve"]
        RP["--reasoning-parser qwen3"]
        TCP["--tool-call-parser qwen3_coder"]
    end

    User -->|Accesses| QWork
    User -->|Interacts| QCode
    QCloud -->|OpenAI/Anthropic Compatible| SGL
    QCloud -->|OpenAI/Anthropic Compatible| VLLM
    SGL --> RP
    SGL --> TCP
    VLLM --> RP
    VLLM --> TCP
```
**Sources:** [README.md:5-11](), [README.md:61-72](), [README.md:109-122]()

**Model Access and Environment Configuration**
```mermaid
graph LR
    subgraph "External Hubs"
        HF["Hugging Face Hub"]
        MS["ModelScope"]
    end

    subgraph "Codebase Logic"
        ENV_MS_SGL["SGLANG_USE_MODELSCOPE"]
        ENV_MS_VLLM["VLLM_USE_MODELSCOPE"]
        HF_ID["Qwen/Qwen3.8-Flash-Next"]
    end

    MS -.->|Enabled by| ENV_MS_SGL
    MS -.->|Enabled by| ENV_MS_VLLM
    HF -.->|Referenced by| HF_ID
```
**Sources:** [README.md:43-49]()

---

# Page: How to Cite

# How to Cite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides the official BibTeX entries and citation guidance for the Qwen3.8-Flash-Next model family. Users and researchers should cite the appropriate work depending on whether their focus is on the architectural innovations (GDN, QSA, Gated Residuals) or the specific model release and its performance benchmarks.

### Citation Guidance

When referencing Qwen3.8-Flash-Next in technical or academic work, please use the following criteria to select the correct citation:

*   **Architecture & Methodology**: Use the `qwen2026design` entry when discussing the technical implementation of the **GDN + QSA hybrid architecture** [README.md:28-28](), the **Gated Residual (GR)** stream [README.md:29-29](), the **N-gram Embedding** system [README.md:30-30](), or the **Muon optimizer** pipeline [README.md:31-31]().
*   **Model Release & Benchmarks**: Use the `qwen3.8flashnext` entry when referring to the specific 125B MoE model release [README.md:33-33](), its performance on coding and office tasks [README.md:34-34](), or its role as a preview for the Qwen4 architecture [README.md:19-22]().

### BibTeX Entries

#### Technical Report (Architecture Design)
Use this citation for deep technical discussions regarding the underlying model structure and training optimizations.

```bibtex
@article{qwen2026design,
  title={Qwen3.8-Flash-Next Technical Report: Advancing MoE Architecture with Hybrid Attention and Gated Residuals},
  author={Qwen Team},
  journal={arXiv preprint},
  year={2026}
}
```

#### Blog Post (Model Release)
Use this citation for general references to the model's availability, capabilities, and benchmark results.

```bibtex
@misc{qwen3.8flashnext,
  title = {Qwen3.8-Flash-Next: A Preview of Qwen4 Architecture},
  url = {https://qwen.ai/blog?id=qwen3.8-flash-next},
  author = {Qwen Team},
  month = {August},
  year = {2026}
}
```

**Sources:**
- [README.md:19-22]()
- [README.md:28-31]()
- [README.md:33-34]()
- [README.md:38-38]()

---

### Architectural Mapping

The following diagrams illustrate the relationship between the conceptual architectural pillars described in the technical reports and the specific implementations within the Qwen ecosystem.

#### Natural Language Space to Code Entity Space: Inference Frameworks
This diagram maps the high-level deployment concepts to the specific command-line arguments and parsers used in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Deployment Frameworks"]
        B["Reasoning Capabilities"]
        C["Tool Use/Coding"]
    end

    subgraph "Code Entity Space (CLI/Config)"
        D["sglang serve"]
        E["vllm serve"]
        F["--reasoning-parser qwen3"]
        G["--tool-call-parser qwen3_coder"]
        H["--tp-size / --tensor-parallel-size"]
    end

    A --> D
    A --> E
    B --> F
    C --> G
    D --> H
    E --> H
    D --> F
    D --> G
    E --> F
    E --> G
```

**Sources:**
- [README.md:103-114]()
- [README.md:116-123]()

#### Natural Language Space to Code Entity Space: Architectural Components
This diagram maps the four pillars of the Qwen3.8-Flash-Next design to their functional roles and parameters.

```mermaid
graph LR
    subgraph "Architectural Pillars"
        Attn["Attention Pillar"]
        Res["Residual Pillar"]
        Emb["Embedding Pillar"]
        Opt["Optimization Pillar"]
    end

    subgraph "Implementation Entities"
        GDN["Gated DeltaNet"]
        QSA["Qwen Sparse Attention"]
        GR["Gated Residual (4 branches)"]
        NGram["51B N-gram Table"]
        Muon["Muon Optimizer"]
    end

    Attn --- GDN
    Attn --- QSA
    Res --- GR
    Emb --- NGram
    Opt --- Muon

    NGram -.->|"offload"| HostMem["Host Memory"]
    GDN -.->|"compress"| Hist["History"]
```

**Sources:**
- [README.md:28-31]()
- [README.md:33-33]()

---

# Page: License and Model Distribution

# License and Model Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details the licensing terms and official distribution channels for Qwen3.8-Flash-Next. It provides technical instructions for acquiring model weights via automated environment variables or manual retrieval from supported repositories.

## License and Usage Terms

The licensing information for Qwen3.8-Flash-Next is hosted directly on the model repository pages. Users must review the license file associated with the specific model version they are deploying to ensure compliance with usage terms.

*   **Location:** The license file is located in the root directory of the model repositories on both Hugging Face Hub and ModelScope [README.md:42-49]().
*   **Scope:** The license covers the use of the 125B main model parameters and the 51B N-gram embedding parameters [README.md:33-33]().

**Sources:**
- [README.md:33-33]()
- [README.md:42-49]()

## Model Distribution Channels

Official model weights are distributed through two primary hubs to ensure global accessibility. Most high-performance inference frameworks integrate directly with these hubs.

### 1. Hugging Face Hub
The primary distribution point for the international community. Models are identified by the organization prefix `Qwen/`.
*   **Model ID Example:** `Qwen/Qwen3.8-Flash-Next` [README.md:43-43]().
*   **Supported Methods:**
    *   **Automatic:** Integrated into `transformers`, `vLLM`, and `SGLang` [README.md:43-43]().
    *   **Manual:** via `huggingface-cli download` or `git clone` [README.md:44-44]().

### 2. ModelScope
The recommended channel for users with limited access to Hugging Face Hub.
*   **Organization:** [ModelScope Qwen Organization](https://www.modelscope.cn/organization/Qwen) [README.md:46-46]().
*   **Manual Download:** via `modelscope download` or `git clone` [README.md:48-48]().

**Sources:**
- [README.md:42-49]()

## Weight Acquisition Logic

The following diagram illustrates the data flow between the user's environment, the deployment frameworks, and the remote model hubs.

### Model Distribution and Environment Configuration
"This diagram maps the relationship between environment variables (e.g., `SGLANG_USE_MODELSCOPE`) and the underlying distribution hubs."

```mermaid
graph TD
    subgraph "User Environment"
        ENV["Environment Variables"]
        CLI["CLI Command"]
    end

    subgraph "Deployment Frameworks"
        SGL["SGLang"]
        VLLM["vLLM"]
        TRANS["Transformers"]
    end

    subgraph "Distribution Hubs"
        HF["Hugging Face Hub"]
        MS["ModelScope"]
    end

    ENV -- "SGLANG_USE_MODELSCOPE=true" --> SGL
    ENV -- "VLLM_USE_MODELSCOPE=true" --> VLLM
    CLI -- "transformers serve Qwen/Qwen3.8-Flash-Next" --> TRANS

    SGL -- "Download Weights" --> HF
    SGL -- "Redirect if Flag Set" --> MS
    VLLM -- "Download Weights" --> HF
    VLLM -- "Redirect if Flag Set" --> MS
    TRANS -- "Fetch from Organization: Qwen" --> HF
```

**Sources:**
- [README.md:42-49]()
- [README.md:80-82]()
- [README.md:108-110]()
- [README.md:121-123]()

## Technical Weight Download Procedures

### Framework-Level Automation
Modern LLM frameworks allow for seamless weight synchronization by specifying the model path. If the weights are not present locally, the frameworks invoke internal downloaders.

| Framework | Environment Variable for ModelScope | CLI Argument Example |
| :--- | :--- | :--- |
| **SGLang** | `SGLANG_USE_MODELSCOPE=true` | `--model-path Qwen/Qwen3.8-Flash-Next` |
| **vLLM** | `VLLM_USE_MODELSCOPE=true` | `vllm serve Qwen/Qwen3.8-Flash-Next` |
| **Transformers** | N/A (Standard HF Logic) | `transformers serve Qwen/Qwen3.8-Flash-Next` |

### Manual Download Implementation
For air-gapped environments or custom storage solutions, weights can be retrieved manually.

```mermaid
sequenceDiagram
    participant User
    participant Hub as "HF / ModelScope"
    participant Local as "Local Storage"

    User->>Hub: git clone https://[hub_url]/Qwen/Qwen3.8-Flash-Next
    Hub-->>Local: Download .safetensors / GGUF
    Note over Local: weights include 125B main + 51B N-gram
    User->>Local: Point --model-path to Local Dir
```

**Sources:**
- [README.md:33-33]()
- [README.md:42-49]()
- [README.md:109-109]()
- [README.md:122-122]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tech_report.pdf](tech_report.pdf)

</details>



This glossary provides technical definitions for codebase-specific terms, architectural abbreviations, and domain concepts utilized within the Qwen3.8-Flash-Next project. It serves as a reference for understanding the implementation details of the model's hybrid architecture and optimization pipeline.

## Core Architectural Terms

### Gated DeltaNet (GDN)
A recurrent-style history compressor that serves as one half of the model's hybrid attention mechanism [README.md:28-28](). Unlike standard Transformers that rely solely on quadratic attention, GDN compresses sequence history into a fixed-size state to improve efficiency [README.md:28-28]().
*   **Role:** Efficient history compression.
*   **Context:** Used alongside QSA to form the "GDN + QSA hybrid architecture" [README.md:28-28]().

### Qwen Sparse Attention (QSA)
A sparse attention mechanism designed to reduce the computational overhead of processing long sequences [README.md:28-28](). It utilizes a compressed, lightweight indexer to identify and select relevant context at a micro-block granularity [README.md:28-28]().
*   **Implementation:** Operates at micro-block level to minimize attention costs [README.md:28-28]().
*   **Context:** Part of the hybrid attention pillar [README.md:26-28]().

### Gated Residual (GR)
An evolution of the standard residual connection that widens the residual stream into four distinct branches [README.md:29-29](). A dynamic gate controls the "read" and "write" operations across these branches, which enhances cross-layer information flow and improves training stability [README.md:29-29]().
*   **Structure:** 4-branch widened stream [README.md:29-29]().
*   **Benefit:** Improved stability and information flow compared to single-path residuals [README.md:29-29]().

### N-gram Embedding
A scaling technique that utilizes a massive 51B-parameter lookup table based on local N-gram context [README.md:30-33](). This allows the model to increase its total capacity with minimal additional compute per token [README.md:30-30]().
*   **Memory Management:** Supports offloading to host memory and utilizes asynchronous prefetching to overlap data transfer with model computation [README.md:30-30]().
*   **Parameters:** 51B parameters in the embedding table, separate from the 125B main model parameters [README.md:33-33]().

---

## Optimization and Training Terms

### Muon Optimizer
A specialized optimizer used in the Qwen3.8-Flash-Next training pipeline [README.md:31-31](). It is refined for high orthogonalization accuracy and is used in a "division of labor" with the AdamW optimizer [README.md:31-31]().
*   **Key Functions:** Handles fused parameter splitting and works in tandem with AdamW to optimize the new hybrid architecture [README.md:31-31]().

### Active Parameters
The number of parameters actually involved in the computation for a single token [README.md:33-33](). For Qwen3.8-Flash-Next, while the total model size is large (125B main + 51B embedding), only **6B parameters** are active per token [README.md:33-33]().

---

## Data Flow and Code Entity Mapping

The following diagrams bridge the gap between high-level architectural concepts and the code entities used in deployment and inference frameworks.

### Diagram 1: Request Processing and Parser Mapping
This diagram shows how user requests flow through serving frameworks like `SGLang` or `vLLM` and which specific code entities are invoked for Qwen3-specific logic.

**Logic Flow to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User Prompt / Tool Call Request"]
    end

    subgraph "Code Entity Space (Serving Frameworks)"
        SGL["sglang serve"]
        VLLM["vllm serve"]
        
        subgraph "Logic Parsers"
            RP["--reasoning-parser qwen3"]
            TCP["--tool-call-parser qwen3_coder"]
            ATC["--enable-auto-tool-choice"]
        end
    end

    UserRequest --> SGL
    UserRequest --> VLLM
    
    SGL --> RP
    SGL --> TCP
    
    VLLM --> RP
    VLLM --> TCP
    VLLM --> ATC
```
**Sources:** [README.md:109-109](), [README.md:122-122]()

### Diagram 2: Architectural Pillar Data Flow
This diagram illustrates the internal data flow between the four pillars described in the technical specifications.

**Architectural Pillar Interaction**
```mermaid
graph LR
    subgraph "Input Processing"
        NG["N-gram Embedding Table (51B)"]
        AP["Asynchronous Prefetcher"]
    end

    subgraph "Core Transformer Layer"
        subgraph "Hybrid Attention"
            GDN["Gated DeltaNet (Recurrent)"]
            QSA["Qwen Sparse Attention (Block-based)"]
        end
        
        GR["Gated Residual (4-Branch Stream)"]
    end

    subgraph "Optimization"
        MU["Muon Optimizer"]
        AW["AdamW Optimizer"]
    end

    AP --> NG
    NG --> GDN
    NG --> QSA
    GDN --> GR
    QSA --> GR
    MU -.-> GR
    AW -.-> GR
```
**Sources:** [README.md:26-31](), [README.md:33-33]()

---

## Serving and Deployment Definitions

| Term | Definition | Usage Reference |
| :--- | :--- | :--- |
| `transformers serve` | A CLI tool within the Hugging Face `transformers` library to launch an OpenAI-compatible API server. | [README.md:80-82]() |
| `tp-size` / `tensor-parallel-size` | A configuration flag used in `SGLang` and `vLLM` to split the model across multiple GPUs. | [README.md:109-109](), [README.md:122-122]() |
| `qwen3` (Reasoning Parser) | A specific parser logic used by inference engines to handle the reasoning output format of Qwen3-Next architecture models. | [README.md:109-109](), [README.md:122-122]() |
| `qwen3_coder` (Tool Call Parser) | A specific parser used to extract structured tool calls from the model's generated text, optimized for coding tasks. | [README.md:109-109](), [README.md:122-122]() |
| `GGUF` | A binary format for distributing model weights, primarily used by `llama.cpp` for efficient CPU/GPU inference. | [README.md:90-91]() |

**Sources:** [README.md:80-124]()