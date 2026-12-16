<!-- source: DeepWiki mcp.deepwiki.com · repo Open-Reasoner-Zero/Open-Reasoner-Zero · page 2 Models · fetched 2026-11-13 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ORZ_paper.pdf](ORZ_paper.pdf)
- [README.md](README.md)

</details>



This page provides a comprehensive overview of the model variants in Open-Reasoner-Zero, including their architectures, capabilities, and relationships. The focus is on the model-specific aspects rather than the training process itself. For detailed information about the training pipeline, see [Training Pipeline](#3).

## Model Overview

Open-Reasoner-Zero comprises a family of mathematical reasoning models developed through reinforcement learning from human feedback (RLHF) using Proximal Policy Optimization (PPO). The models are built upon the Qwen2.5 base models and are available in four size variants: 0.5B, 1.5B, 7B, and 32B parameters. Each size has two functional variants:

1. **Policy Models**: Generate responses to mathematical problems
2. **Critic Models**: Evaluate the quality of generated responses

```mermaid
graph TD
    subgraph "Model Architecture"
        A["Base Models<br>(Qwen2.5 Series)"] --> B["Policy Models<br>Generate Solutions"]
        A --> C["Critic Models<br>Evaluate Solutions"]
        
        subgraph "Size Variants"
            D["0.5B Parameters"]
            E["1.5B Parameters"]
            F["7B Parameters"]
            G["32B Parameters"]
        end
        
        B --- D & E & F & G
        C --- D & E & F & G
    end
```

Sources: [README.md:32-71]()

## Model Architecture Hierarchy

The models in Open-Reasoner-Zero follow a clear hierarchical structure, starting with the Qwen2.5 base models and branching into specialized policy and critic variants across different parameter sizes.

```mermaid
graph TD
    A["Qwen2.5 Base Models"] --> B["Qwen2.5-0.5B"]
    A --> C["Qwen2.5-1.5B"]
    A --> D["Qwen2.5-7B"]
    A --> E["Qwen2.5-32B"]
    
    B --> F["ORZ-0.5B-Policy"]
    B --> G["ORZ-0.5B-Critic"]
    C --> H["ORZ-1.5B-Policy"]
    C --> I["ORZ-1.5B-Critic"]
    D --> J["ORZ-7B-Policy"]
    D --> K["ORZ-7B-Critic"]
    E --> L["ORZ-32B-Policy"]
    E --> M["ORZ-32B-Critic"]
```

Sources: [README.md:198-200]()

## Model Variants and Capabilities

### Parameter Size Comparison

The different model sizes offer various trade-offs between performance, resource requirements, and inference speed:

| Model Size | Parameters | Training Requirements | Key Advantages | Ideal Use Cases |
|------------|------------|----------------------|----------------|-----------------|
| 0.5B       | 500 million| Single GPU (A800/H800)| Fast inference, minimal resources | Quick prototyping, resource-constrained environments |
| 1.5B       | 1.5 billion| 2 nodes              | Good balance of performance and speed | Production environments with moderate complexity |
| 7B         | 7 billion  | 4 nodes              | Strong reasoning capabilities | Complex reasoning tasks with reasonable resource budget |
| 32B        | 32 billion | 16 nodes             | State-of-the-art reasoning performance | Critical applications requiring maximum reasoning power |

Sources: [README.md:99-171]()

### Policy vs. Critic Models

Each model size has specialized variants for different functions within the training and inference pipeline:

| Model Type | Function | Input/Output | Usage in System |
|------------|----------|--------------|-----------------|
| Policy Models | Generate mathematical solutions | Input: Mathematical problems<br>Output: Step-by-step solutions | Used for inference and during training to generate candidate solutions |
| Critic Models | Evaluate solution quality | Input: Problem + solution<br>Output: Quality score | Used during training to compute rewards and advantages |

Sources: [README.md:187-193]()

## Performance Characteristics

The models exhibit scaling benefits across different sizes, with larger models generally achieving better performance on mathematical reasoning benchmarks.

```mermaid
flowchart LR
    subgraph "Benchmarks"
        B1["AIME2024"]
        B2["MATH500"]
        B3["GPQA Diamond"]
    end
    
    subgraph "Models"
        M1["ORZ-0.5B"]
        M2["ORZ-1.5B"]
        M3["ORZ-7B"]
        M4["ORZ-32B"]
    end
    
    B1 --- M1 & M2 & M3 & M4
    B2 --- M1 & M2 & M3 & M4
    B3 --- M1 & M2 & M3 & M4

    subgraph "Performance Scale"
        P1["Lower"]
        P2["Higher"]
    end
```

Key performance observations:
- The 32B model achieves the highest performance across all benchmarks
- All models show specialized capabilities in mathematical reasoning compared to general LLMs of similar size
- Performance scales fairly consistently with model size
- The 32B model particularly excels on the AIME2024 benchmark (~48% accuracy)

Sources: [README.md:43-50]()

## Training Characteristics

The training characteristics vary across model sizes, with larger models exhibiting different convergence patterns:

```mermaid
flowchart TD
    subgraph "Training Dynamics"
        T1["Training Time"]
        T2["Training Steps"]
        T3["Convergence Pattern"]
    end
    
    subgraph "Models"
        M1["ORZ-0.5B"]
        M2["ORZ-1.5B"]
        M3["ORZ-7B"]
        M4["ORZ-32B"]
    end
    
    T1 --- M1 & M2 & M3 & M4
    T2 --- M1 & M2 & M3 & M4
    T3 --- M1 & M2 & M3 & M4
```

Notable training characteristics:
- All models show steady increases in reward and response length during training
- The 32B model exhibits some fluctuations in response length without affecting training stability
- The 32B model can benefit from an "annealing" stage with harder training data to push AIME2024 performance from ~41% to ~48%

Sources: [README.md:50-51](), [README.md:64-67]()

## Model Availability and Access

All model variants are available through Hugging Face:

| Model Size | Policy Model Link | Critic Model Link |
|------------|------------------|-------------------|
| 0.5B       | [Open-Reasoner-Zero-0.5B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-0.5B) | [Open-Reasoner-Zero-Critic-0.5B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-Critic-0.5B) |
| 1.5B       | [Open-Reasoner-Zero-1.5B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-1.5B) | [Open-Reasoner-Zero-Critic-1.5B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-Critic-1.5B) |
| 7B         | [Open-Reasoner-Zero-7B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-7B) | [Open-Reasoner-Zero-Critic-7B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-Critic-7B) |
| 32B        | [Open-Reasoner-Zero-32B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-32B) | [Open-Reasoner-Zero-Critic-32B](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-Critic-32B) |

Sources: [README.md:67-70]()

## Using the Models

### Policy Model Usage

Policy models follow standard usage patterns for chat models in transformers and vLLM:

```mermaid
flowchart LR
    subgraph "Policy Model Usage Flow"
        A["Load Model<br>transformers/vLLM"] --> B["Format Query<br>with Chat Template"]
        B --> C["Generate Response"]
        C --> D["Process Output"]
    end
```

The policy models include chat template configurations in their tokenizers for seamless integration with popular inference frameworks.

Sources: [README.md:187-190]()

### Critic Model Usage

Critic models can be loaded and used to evaluate the quality of generated responses:

```mermaid
flowchart LR
    subgraph "Critic Model Usage Flow"
        A["Load Critic Model"] --> B["Provide Problem and Solution"]
        B --> C["Compute Quality Score"]
        C --> D["Use Score for Ranking/Filtering"]
    end
```

The critic model loading follows the same pattern as in the training code, referencing the actor implementation in the codebase.

Sources: [README.md:192-193]()

## Model Development Timeline

The Open-Reasoner-Zero models were released in multiple phases:

1. **Initial Release (2025/02/18)**:
   - Open-Reasoner-Zero-7B and Open-Reasoner-Zero-32B policy models
   - Training scripts and 57k training data

2. **Major Update (2025/03/31)**:
   - Added Open-Reasoner-Zero-0.5B and Open-Reasoner-Zero-1.5B policy models
   - Released all critic model variants (0.5B, 1.5B, 7B, 32B)
   - Expanded training data to 129k examples plus 13k hard examples
   - Improved performance on benchmarks

Sources: [README.md:52-79]()

## Related Pages

For more detailed information about specific model sizes, see:
- [0.5B Model](#2.1)
- [1.5B Model](#2.2)
- [7B Model](#2.3)
- [32B Model](#2.4)

For information about how these models are trained, see [Training Pipeline](#3).
For details on evaluating model performance, see [Evaluation](#4).

---

