<!-- source: DeepWiki mcp.deepwiki.com · repo liguodongiot/llm-action · page 8 Alignment Techniques · fetched 2026-11-19 -->

# Alignment Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/llm-base/rlhf/README.md](docs/llm-base/rlhf/README.md)
- [llm-algo/deepseek/DeepSeek-R1.md](llm-algo/deepseek/DeepSeek-R1.md)
- [llm-algo/deepseek/README.md](llm-algo/deepseek/README.md)
- [llm-alignment/DPO.md](llm-alignment/DPO.md)
- [llm-alignment/README.md](llm-alignment/README.md)
- [llm-alignment/RLHF.md](llm-alignment/RLHF.md)
- [llm-compression/quantization/README.md](llm-compression/quantization/README.md)
- [llm-inference/GuidedGeneration.md](llm-inference/GuidedGeneration.md)
- [llm-inference/sglang/source-code.md](llm-inference/sglang/source-code.md)

</details>



This page covers the techniques and methodologies used for aligning Large Language Models (LLMs) with human preferences and values. Model alignment is a critical process that transforms raw, pre-trained LLMs into safe, helpful, and honest systems that better serve human needs and adhere to ethical guidelines.

For information about training systems in general, see [Training Systems](#2), and for parameter-efficient fine-tuning techniques, see [Parameter-Efficient Fine-Tuning](#2.2).

## What is Alignment?

Alignment refers to the process of making LLMs better align with human values, intentions, and preferences. Pre-trained LLMs can generate factually incorrect, harmful, biased, or irrelevant content. Alignment techniques help address these issues by fine-tuning models based on human feedback to produce outputs that are more helpful, harmless, and honest (the "HHH" alignment goals).

```mermaid
flowchart LR
    A["Pre-trained LLM"] --> B["Supervised Fine-Tuning (SFT)"]
    B --> C["Alignment Process"]
    C --> D["Aligned LLM"]
    
    subgraph "Goals"
        E["Helpful"]
        F["Harmless"]
        G["Honest"]
    end
    
    D --> E
    D --> F
    D --> G
```

Sources: [llm-alignment/README.md:4-18]()

## Alignment Pipeline

Alignment typically follows a multi-stage process that begins after initial pre-training of an LLM. The standard pipeline includes:

1. **Supervised Fine-Tuning (SFT)**: Training the model on human-written demonstrations.
2. **Human Preference Data Collection**: Gathering comparisons between different responses (Chosen vs Rejected).
3. **Alignment Optimization**: Using techniques such as RLHF, DPO, or ORPO to align the model.

```mermaid
flowchart TB
    A["Pre-trained LLM"] --> B["Supervised Fine-Tuning (SFT)"]
    B --> C["Human Preference Data Collection"]
    C --> D["Preference Dataset<br>(Chosen vs Rejected Responses)"]
    D --> E["Alignment Optimization<br>(RLHF, DPO, ORPO, GRPO)"]
    E --> F["Aligned LLM"]
```

Sources: [llm-alignment/RLHF.md:15-18](), [llm-alignment/DPO.md:1-28]()

## Reinforcement Learning from Human Feedback (RLHF)

RLHF is a powerful alignment technique that uses reinforcement learning to optimize language models based on human feedback. It was popularized by systems like InstructGPT and ChatGPT.

### RLHF Process

```mermaid
flowchart TB
    A["SFT Model"] --> B["Policy Model (πθ)<br>To Be Optimized"]
    A --> C["Reference Model (πref)<br>Frozen SFT Model"]
    D["Human Preferences<br>(Chosen vs Rejected Responses)"] --> E["Train Reward Model (RM)"]
    
    subgraph "PPO Training Loop"
        B --> F["Generate Responses"]
        F --> G["Calculate Rewards<br>Using Reward Model"]
        G --> H["Calculate PPO Objective<br>R(x,y) - β·KL(πθ||πref)"]
        H --> I["Update Policy Model"]
        I --> B
    end
    
    C --> H
    E --> G
    I --> J["Final Aligned Model"]
```

### Key Components of RLHF

1. **Reward Model (RM) Training**: 
   - Train a reward model on human preference data [llm-alignment/RLHF.md:17-18]().
   - Requires approximately 50k reward labels for the RM to be effective [llm-alignment/RLHF.md:17-17]().
   - Baichuan2 uses a three-layer classification system (6 primary, 30 secondary, 200+ tertiary categories) to ensure prompt and response diversity [docs/llm-base/rlhf/README.md:13-24]().

2. **Proximal Policy Optimization (PPO)**:
   - Uses the RM to provide feedback to the policy model [llm-alignment/DPO.md:15-16]().
   - A frozen **Reference Model** is used to ensure output diversity and prevent the model from deviating too far from the original distribution (KL penalty) [llm-alignment/DPO.md:17-18]().

### Challenges with RLHF
- **Data Quality**: High-quality answers usually require professional annotators rather than crowdsourced users [llm-alignment/RLHF.md:16-16]().
- **Complexity**: Managing dynamic components like the RM, reference model, and policy model simultaneously is difficult [llm-alignment/DPO.md:4-4]().

Sources: [llm-alignment/RLHF.md:10-18](), [llm-alignment/DPO.md:4-18](), [docs/llm-base/rlhf/README.md:10-29]()

## Direct Preference Optimization (DPO)

DPO simplifies alignment by converting the RLHF objective into a binary cross-entropy loss that can be optimized directly on preference data without a reward model [llm-alignment/DPO.md:8-8]().

### DPO Logic
DPO leverages an analytical mapping from the reward function to the optimal RL policy [llm-alignment/DPO.md:21-22](). This allows the model to optimize the objective using only the **Reference Model** and the **Policy Model** [llm-alignment/DPO.md:23-24]().

```mermaid
graph TD
    subgraph "DPO Space"
        P["Policy Model πθ"]
        R["Reference Model πref"]
        D["Preference Dataset (yw, yl)"]
    end
    
    D --> L["Binary Cross-Entropy Loss"]
    P --> L
    R --> L
    L --> U["Update πθ"]
```

Sources: [llm-alignment/DPO.md:1-28](), [llm-alignment/README.md:8-9]()

## Group Relative Policy Optimization (GRPO)

GRPO is an alignment technique introduced by DeepSeek (specifically in DeepSeekMath and DeepSeek-R1) to incentivize reasoning capabilities without the need for a separate value function model, which is typically required in PPO [llm-algo/deepseek/README.md:9-11]().

- **Context**: Used in DeepSeek-R1 to enhance reasoning via reinforcement learning [llm-algo/deepseek/README.md:11-11]().
- **Efficiency**: It reduces the computational overhead of RLHF by calculating rewards relative to a group of generated outputs rather than an absolute reward model score.

Sources: [llm-algo/deepseek/README.md:9-11]()

## Monolithic Preference Optimization (ORPO)

ORPO (Monolithic Preference Optimization without Reference Model) eliminates the need for a reference model during the preference optimization phase [llm-alignment/README.md:14-17]().

- **Monolithic Design**: Combines SFT and preference alignment into a single objective [llm-alignment/README.md:15-15]().
- **Resource Efficiency**: By removing the reference model, it significantly reduces the VRAM requirements during training.

Sources: [llm-alignment/README.md:14-17]()

## Comparison of Alignment Techniques

| Technique | Requires Reward Model | Requires Reference Model | Optimization Method | Key Advantage |
| :--- | :--- | :--- | :--- | :--- |
| **RLHF (PPO)** | Yes | Yes | Reinforcement Learning | High control over rewards |
| **DPO** | No | Yes | Binary Cross-Entropy | Simplified pipeline, no RL |
| **GRPO** | No (Group-based) | Yes | Group Relative RL | Efficient for reasoning |
| **ORPO** | No | No | Monolithic Loss | Lowest memory footprint |

## Guided Generation

Guided Generation is a technique used during inference to ensure aligned models follow specific structural constraints (e.g., JSON, Regex) [llm-inference/GuidedGeneration.md:11-21](). This is often implemented in frameworks like **vLLM** and **Outlines** to maintain the "Honest" and "Helpful" pillars of alignment by preventing formatting errors [llm-inference/GuidedGeneration.md:3-15]().

Sources: [llm-inference/GuidedGeneration.md:3-27]()

## Implementation: DeepSeek-R1 Case Study

DeepSeek-R1 demonstrates a hybrid alignment strategy involving GRPO and distillation [llm-algo/deepseek/DeepSeek-R1.md:11-22]().

1. **Training**: Uses GRPO to incentivize reasoning [llm-algo/deepseek/README.md:11-11]().
2. **Distillation**: High-performance reasoning capabilities are distilled into smaller models like Qwen-32B [llm-algo/deepseek/DeepSeek-R1.md:22-22]().
3. **Quantization**: Aligned models are often deployed using **AWQ** or **FP4** to maintain performance while reducing size [llm-algo/deepseek/DeepSeek-R1.md:13-15]().

Sources: [llm-algo/deepseek/README.md:11-19](), [llm-algo/deepseek/DeepSeek-R1.md:11-22]()

---

