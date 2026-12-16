<!-- source: DeepWiki mcp.deepwiki.com · repo HandsOnLLM/Hands-On-Large-Language-Models · page 8 Supplementary Resources · fetched 2026-11-19 -->

# Supplementary Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bonus/README.md](bonus/README.md)
- [images/bonus_overview.png](images/bonus_overview.png)

</details>



## Purpose and Scope

This document provides a high-level overview of the supplementary materials available for the "Hands-On Large Language Models" book. These resources extend the core content by exploring advanced architectures and specialized topics through a visual and illustrative style. 

This page serves as a parent directory for the following detailed guides:
- [Bonus Content Overview](#8.1) — An index of visual guides, short courses, and external articles.
- [Advanced Architecture Guides](#8.2) — Technical deep-dives into Mamba, Mixture of Experts (MoE), and reasoning models.

Sources: [bonus/README.md:1-12]()

## Overview of Supplementary Resources

The book establishes the fundamentals of LLMs, while the bonus materials explore complex topics that require in-depth visualization. These materials bridge the gap between foundational transformer concepts and cutting-edge developments in the field.

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        Concept["Advanced LLM Concepts"]
    end

    subgraph "Code Entity Space"
        direction LR
        BNB["bitsandbytes (Quantization)"]
        TR["transformers.Trainer"]
        LORA["peft.LoraConfig"]
    end

    Concept --> Bonus1["Visual Guide to Quantization"]
    Concept --> Bonus2["Mamba & State Space Models"]
    Concept --> Bonus3["Mixture of Experts (MoE)"]
    Concept --> Bonus4["Reasoning LLMs (DeepSeek-R1)"]
    Concept --> Bonus5["LLM Agents"]

    Bonus1 -.-> BNB
    Bonus4 -.-> TR
    Bonus1 -.-> LORA
```

Sources: [bonus/README.md:3-12](), [bonus/README.md:18-28]()

## Bonus Content Index

The following materials complement the main chapters of the book, providing additional context on specialized architectures and training paradigms. For a full breakdown of these resources, see [Bonus Content Overview](#8.1).

| Resource | Description | Primary Focus |
| :--- | :--- | :--- |
| **Transformer LLMs Course** | DeepLearning.ai short course. | Internal mechanics of Transformers. |
| **Quantization Guide** | Visual breakdown of INT8 and BitNet. | Efficiency and model compression. |
| **Mamba & SSMs** | Alternative to Attention-based models. | State Space Models and linear scaling. |
| **Mixture of Experts** | Gating and expert routing. | Scaling model capacity efficiently. |
| **Stable Diffusion** | Multimodal generation. | CLIP and Latent Diffusion Models. |
| **Reasoning LLMs** | Test-time compute and Chain-of-Thought. | DeepSeek-R1 and logic-heavy tasks. |
| **LLM Agents** | Tool use and autonomous workflows. | Function calling and iterative loops. |

Sources: [bonus/README.md:20-28]()

## Advanced Architecture Reference

Beyond basic Transformers, several advanced architectures have emerged to solve specific scaling and efficiency challenges. These are explored in detail in [Advanced Architecture Guides](#8.2).

### Architectural Evolution
The diagram below maps how the codebase concepts relate to advanced architectural implementations discussed in the supplementary materials.

```mermaid
flowchart LR
    subgraph "Standard Transformers"
        AT["Attention Mechanism"]
        FFN["Feed-Forward Network"]
    end

    subgraph "Advanced Architectures"
        SSM["State Space Models (Mamba)"]
        MOE["Mixture of Experts (MoE)"]
        RL["Reasoning (DeepSeek-R1)"]
    end

    AT -- "Replaced by" --> SSM
    FFN -- "Sparse Version" --> MOE
    RL -- "Uses" --> MOE
```

- **Mamba/SSM**: Focuses on replacing the quadratic complexity of standard attention with linear-time state updates.
- **Mixture of Experts (MoE)**: Utilizes a `Router` to activate only a subset of parameters (experts) per token.
- **DeepSeek-R1**: Combines MoE with rule-based verifiers and specialized reinforcement learning to enhance reasoning.

Sources: [bonus/README.md:23-27](), [bonus/README.md:63-115](), [bonus/README.md:179-207]()

## How to Navigate
- To see a full list of all available visual guides and external links, visit **[Bonus Content Overview](#8.1)**.
- For technical deep-dives into how Mamba, MoE, and Quantization work at an architectural level, visit **[Advanced Architecture Guides](#8.2)**.

---

