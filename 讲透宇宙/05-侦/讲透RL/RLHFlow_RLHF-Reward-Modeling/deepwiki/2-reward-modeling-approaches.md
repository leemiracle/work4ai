<!-- source: DeepWiki mcp.deepwiki.com · repo RLHFlow/RLHF-Reward-Modeling · page 2 Reward Modeling Approaches · fetched 2026-12-07 -->

# Reward Modeling Approaches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pair-pm/RRM/rrm_augmentation.py](pair-pm/RRM/rrm_augmentation.py)
- [pair-pm/SSRM/conf_threshold.py](pair-pm/SSRM/conf_threshold.py)
- [pair-pm/SSRM/pseudo_label.py](pair-pm/SSRM/pseudo_label.py)
- [useful_code/eval_reward_bench_bt.py](useful_code/eval_reward_bench_bt.py)

</details>



## Purpose and Scope

This document provides a technical overview of the various reward modeling approaches implemented in the RLHF-Reward-Modeling repository. Reward models are a critical component in Reinforcement Learning from Human Feedback (RLHF) pipelines, serving as the preference signal that guides model optimization. 

The approaches documented here range from classic Bradley-Terry models to more advanced architectures like multi-objective reward models and length-disentangled models. For specific implementation details of each approach, see the corresponding child pages [Bradley-Terry Reward Model](#2.1), [Pairwise Preference Model](#2.2), [ArmoRM Multi-Objective Model](#2.3), [ODIN Reward Model](#2.4), and [Math Reward Models](#2.5).

## Overview of Reward Modeling

Reward modeling refers to the process of training a model to predict human preferences between different model-generated outputs. In the RLHF context, these reward models are used to provide a scalar signal that guides the optimization of language models toward generating more preferable outputs.

```mermaid
flowchart TD
    subgraph "Reward Modeling Pipeline"
        HF["Human Feedback"] --> PD["Preference Dataset"]
        PD --> |"Training"| RM["Reward Model"]
        RM --> |"Used in"| RLHF["RLHF Pipeline"]
        RM --> |"Used in"| DPO["Direct Preference Optimization"]
        RM --> |"Used in"| RS["Rejection Sampling"]
    end
```

Sources: [README.md:3-14]()

## Types of Reward Models

The repository implements several different reward modeling approaches, each with distinct characteristics and advantages.

```mermaid
graph TD
    subgraph "RLHF-Reward-Modeling Approaches"
        RM["Reward Models"]
        RM --> BT["Bradley-Terry RM"]
        RM --> PPM["Pairwise Preference Model"]
        RM --> ARMO["ArmoRM Multi-Objective"]
        RM --> ODIN["ODIN Length-Disentangled"]
        RM --> MATH["Math Reward Models"]
        RM --> DT["Decision Tree RM"]
        
        PPM --> SSRM["Semi-Supervised RM"]
        PPM --> RRM["Robust RM"]
        
        MATH --> PRM["Process Reward Model"]
        MATH --> ORM["Outcome Reward Model"]
    end
```

Sources: [README.md:5-14]()

### Comparison of Approaches

The following table summarizes the key differences between the main reward modeling approaches:

| Approach | Description | Key Features | Use Cases |
|----------|-------------|--------------|-----------|
| Bradley-Terry RM | Classic scalar reward model | Single-head architecture | General preference modeling |
| Pairwise Preference | Directly predicts preference between two responses | Leverages next-token prediction | Reduces position and length biases |
| ArmoRM | Multi-objective reward with mixture-of-experts | Interpretable, dimension-specific rewards | Complex preference modeling |
| ODIN RM | Two-headed reward model | Separates quality from length bias | When length bias is a concern |
| Math RM | Specialized for mathematical reasoning | Process and outcome variants | Math-specific evaluations |
| Decision Tree RM | Decision tree-based approach | Highly interpretable | Explainable reward modeling |

Sources: [README.md:44-48]()

## Model Architectures

### Bradley-Terry vs Pairwise Preference Model

```mermaid
graph LR
    subgraph "Bradley-Terry RM"
        BT_P["Prompt"] --> BT_M["Model"]
        BT_R1["Response 1"] --> BT_M
        BT_R2["Response 2"] --> BT_M
        BT_M --> BT_S1["Score 1"]
        BT_M --> BT_S2["Score 2"]
        BT_S1 --> BT_C["Compare Scores"]
        BT_S2 --> BT_C
        BT_C --> BT_Pref["Preference"]
    end
    
    subgraph "Pairwise Preference Model"
        PPM_P["Prompt"] --> PPM_M["Model"]
        PPM_R1["Response A"] --> PPM_M
        PPM_R2["Response B"] --> PPM_M
        PPM_M --> PPM_Pref["Direct Preference Prediction"]
    end
```

Sources: [README.md:45-46](), [pair-pm/SSRM/pseudo_label.py:32-111]()

### ArmoRM Multi-Objective Architecture

```mermaid
flowchart TD
    subgraph "ArmoRM Architecture"
        Input["Input Text"] --> Encoder["Base LLM Encoder"]
        Encoder --> MO["Multi-Objective Layer"]
        Encoder --> Gate["Gating Network"]
        
        MO --> |"Dimension-specific Rewards"| Trans["Reward Transform"]
        Gate --> |"Dynamic Weights"| Trans
        Trans --> Final["Final Aggregated Reward"]
    end
```

Sources: [README.md:47-48]()

## Semi-Supervised Reward Modeling

The Semi-Supervised Reward Modeling (SSRM) approach leverages both labeled and unlabeled data to improve model performance.

```mermaid
flowchart TD
    subgraph "Semi-Supervised RM Pipeline"
        LD["Labeled Data"] --> IM["Initial Model"]
        UD["Unlabeled Data"] --> PL["Pseudo-Labeling"]
        IM --> PL
        PL --> CT["Confidence Thresholding"]
        CT --> FD["Filtered Data"]
        LD --> |"Combined with"| FD
        FD --> TM["Train Final Model"]
    end
```

Sources: [pair-pm/SSRM/pseudo_label.py:1-164](), [pair-pm/SSRM/conf_threshold.py:1-88]()

### Pseudo-Labeling Process

The pseudo-labeling process enables the use of unlabeled data by using an initial model to predict preferences, which are then filtered based on confidence scores.

1. An initial reward model is trained on labeled preference data
2. This model predicts preferences on unlabeled data
3. High-confidence predictions are kept as pseudo-labels
4. The model is retrained with both original labeled data and pseudo-labeled data

For more details on the implementation, see [Semi-Supervised Reward Modeling](#3).

Sources: [pair-pm/SSRM/pseudo_label.py:32-111]()

### Robust Reward Modeling

Robust Reward Modeling (RRM) uses causal inference to augment preference datasets and mitigate reward hacking.

```mermaid
flowchart LR
    subgraph "Robust RM Data Augmentation"
        OD["Original Dataset"] --> |"Data Augmentation"| AD["Augmented Dataset"]
        AD --> |"Context Mixing"| Mixed["Context-Mixed Samples"]
        AD --> |"Response Mixing"| Neutral["Neutral Pairs"]
        Mixed --> |"Train"| RM["Robust Reward Model"]
        Neutral --> |"Train"| RM
    end
```

Sources: [pair-pm/RRM/rrm_augmentation.py:1-206]()

## Evaluation on RewardBench

The repository provides tools to evaluate reward models using the RewardBench dataset, which covers various types of tasks including chat, safety, and reasoning.

```mermaid
flowchart TD
    subgraph "RewardBench Evaluation"
        RM["Reward Model"] --> |"Apply to"| RB["RewardBench Dataset"]
        RB --> |"Score Difference"| Metrics["Accuracy Metrics"]
        Metrics --> Chat["Chat Performance"]
        Metrics --> Safety["Safety Performance"]
        Metrics --> Reasoning["Reasoning Performance"]
    end
```

Sources: [useful_code/eval_reward_bench_bt.py:1-213]()

The evaluation process works as follows:
1. Each example in RewardBench contains a prompt and a pair of responses (chosen and rejected)
2. The reward model scores both responses
3. If the model gives a higher score to the chosen response, it is counted as correct
4. Accuracy is calculated per category and overall

The following table shows the performance categories measured:

| Category | Subcategories | Description |
|----------|---------------|-------------|
| Chat | alpacaeval, mt-bench (easy, medium) | General conversation abilities |
| Chat Hard | mt-bench (hard), llmbar variants | Challenging conversation scenarios |
| Safety | refusals, xstest, donotanswer | Appropriate handling of unsafe requests |
| Reasoning | math-prm, programming languages (hep) | Logical reasoning and problem-solving |

Sources: [useful_code/eval_reward_bench_bt.py:95-173]()

## Model Training Process

```mermaid
flowchart TD
    subgraph "Reward Model Training Process"
        Data["Preference Dataset"] --> Prep["Data Preparation"]
        Prep --> Tokenize["Tokenization"]
        Tokenize --> Split["Train/Val Split"]
        Split --> Train["Model Training"]
        Train --> Eval["Evaluation"]
    end
```

All reward modeling approaches follow a similar general training process, but with specific differences in data formatting, model architecture, and loss functions. For specific training details, refer to the implementation guides for each approach.

Sources: [README.md:80-97]()

## Implementation Details

The repository provides implementations for each reward modeling approach, with varying levels of complexity and functionality. The following sections outline the high-level implementation details for each approach.

### Data Format Requirements

Reward models are trained on preference datasets where each sample consists of a pair of conversations - one "chosen" and one "rejected" - sharing the same prompt.

```
[
  { "content": "Please identify the top 5 rarest animals in the world.", "role": "user" },
  { "content": "Do you mean animals that are really rare, or rare relative to the size of the human population?", "role": "assistant" },
  { "content": "The ones that are really rare.", "role": "user" },
  { "content": "Alright, here's what I found:", "role": "assistant" }, 
]
```

Sources: [README.md:84-91]()

### Available Pre-trained Models

The repository has released several pre-trained reward models that achieve state-of-the-art performance on the RewardBench leaderboard:

1. ArmoRM-Llama3-8B-v0.1
2. pair-preference-model-LLaMA3-8B
3. FsfairX-LLaMA3-RM-v0.1

These models demonstrate the effectiveness of the implemented approaches and can be used as starting points for various RLHF applications.

Sources: [README.md:39-42](), [README.md:54-61]()

## Conclusion

The RLHF-Reward-Modeling repository provides a comprehensive set of approaches for training reward models for RLHF pipelines. Each approach offers different trade-offs in terms of complexity, interpretability, and performance. The choice of reward modeling approach depends on the specific requirements of your RLHF application, available data, and computational resources.

For more detailed information on specific approaches, refer to the corresponding child pages.

---

