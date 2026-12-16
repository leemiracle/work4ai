<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3.8-Flash-Next · page 2 Architecture · fetched 2026-11-18 -->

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

