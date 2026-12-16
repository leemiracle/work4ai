<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/Agents-A1 · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/a1_benchmarks_altair_grid.svg](assets/a1_benchmarks_altair_grid.svg)

</details>



**Agents-A1** is a 35B Mixture-of-Experts (MoE) agentic model designed to achieve performance comparable to trillion-parameter systems by scaling the **agent horizon**. Rather than simply increasing parameter counts, the project focuses on scaling long-horizon trajectories and heterogeneous agent abilities.

The repository provides the model weights, technical reports, and a comprehensive evaluation framework covering six distinct domains: long-horizon search, engineering, scientific research, instruction following, general agentic tasks, and scientific agentic tasks.

## Key Capabilities

*   **Agentic Reasoning**: Decomposes complex tasks into sub-steps, plans ahead, and adapts strategies based on intermediate observations [README.md:38-38]().
*   **Native Tool Use**: Supports function calling for seamless interaction with search engines, Python interpreters, and specialized scientific APIs [README.md:39-39]().
*   **Long-Horizon Context**: Trained on agentic trajectories with an average length of **45K tokens**, enabling high coherence in extended workflows [README.md:31-31]().
*   **Heterogeneous Expertise**: Unifies specialized knowledge across six domains through a multi-teacher distillation process [README.md:31-31]().

## System Architecture Highlights

Agents-A1 utilizes a **35B-A3B MoE architecture** [README.md:31-31](). The development process follows a three-stage training recipe to bridge the gap between base model capabilities and specialized agentic performance.

### Training Pipeline
1.  **Full-Domain SFT**: Aligns the base model with general agentic behaviors.
2.  **Domain Teacher Training**: Develops specialized expertise in specific vertical domains.
3.  **Multi-Teacher Distillation**: Uses **Salient Vocabulary Alignment** to transfer knowledge from multiple domain teachers into a single deployable student model.

For a deep dive into the MoE structure and the distillation process, see [Model Architecture & Training](#1.1).

### Natural Language to Code Entity Mapping
The following diagram illustrates how high-level agent concepts map to specific code entities and data structures within the repository.

**Diagram: Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agentic Trajectory"]
        B["Tool Execution"]
        C["Model Evaluation"]
    end

    subgraph "Code Entity Space"
        A1["Long-horizon Knowledge-Action Infrastructure"]
        B1["evaluation/search/tools/"]
        C1["evaluation/run_inference.py"]
    end

    A -- "Implemented via" --> A1
    B -- "Defined in" --> B1
    C -- "Orchestrated by" --> C1
```
Sources: [README.md:31-31](), [evaluation/search/run_inference.py:1-20]()

## Benchmark Performance

Agents-A1 delivers competitive performance against frontier models like GPT-5.5 and DeepSeek-V4-pro. It achieves State-of-the-Art (SOTA) results on several benchmarks, particularly in scientific reasoning and instruction following.

| Category | Benchmark | Agents-A1 Score | Comparison |
| :--- | :--- | :--- | :--- |
| **Search** | Seal0 | **56.36** | 🥇 Overall SOTA |
| **Science** | HiPhO | **46.4** | 🥇 Overall SOTA |
| **Science** | FrontierScience-Olympiad | **79.0** | 🥇 Overall SOTA |
| **Instruction** | IFEval | **94.8** | 🥇 Overall SOTA |
| **General Agent** | GAIA | **96.04** | 🟢 Best in 35B Class |

For a full breakdown of metrics and comparison tables, see [Benchmark Performance](#1.2).

## Repository Organization

The repository is structured to separate the model's core logic from the extensive evaluation suites used to validate its performance.

**Diagram: Repository Structure & Entity Flow**
```mermaid
graph TD
    subgraph "Root"
        R["README.md"]
        L["LICENSE"]
    end

    subgraph "Evaluation Framework"
        E["evaluation/"]
        S["evaluation/search/"]
        T["evaluation/tools/"]
    end

    subgraph "Assets & Docs"
        D["docs/"]
        AS["assets/"]
    end

    R -- "References" --> AS
    E -- "Contains" --> S
    E -- "Contains" --> T
```
Sources: [README.md:1-50](), [assets/a1_benchmarks_altair_grid.svg:1-10]()

## Deployment & Usage

The model is compatible with high-throughput inference engines like **SGLang** and **vLLM**. It supports multi-GPU tensor parallelism and specific reasoning/tool-call parsers to handle its agentic outputs.

For setup instructions and recommended sampling parameters, see [Deployment & Inference](#1.3).

---
**Sources:**
* [README.md:1-151]()
* [LICENSE:1-131]()
* [assets/a1_benchmarks_altair_grid.svg:1-5]()

---

