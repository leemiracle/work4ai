<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M3 · page 1 MiniMax-M3 Overview · fetched 2026-12-14 -->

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

