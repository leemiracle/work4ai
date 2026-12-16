<!-- source: DeepWiki mcp.deepwiki.com · repo RLHFlow/RLHF-Reward-Modeling · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pair-pm/RRM/rrm_augmentation.py](pair-pm/RRM/rrm_augmentation.py)
- [pair-pm/SSRM/conf_threshold.py](pair-pm/SSRM/conf_threshold.py)
- [pair-pm/SSRM/pseudo_label.py](pair-pm/SSRM/pseudo_label.py)
- [useful_code/eval_reward_bench_bt.py](useful_code/eval_reward_bench_bt.py)

</details>



This document provides an introduction to the RLHF-Reward-Modeling repository, a comprehensive collection of implementations for training reward models used in Reinforcement Learning from Human Feedback (RLHF) pipelines. These reward models are designed to capture human preferences and can be integrated into various alignment techniques including Direct Preference Optimization (DPO), PPO-based RLHF, and Iterative SFT.

For detailed information about specific reward modeling approaches, see the dedicated pages under [Reward Modeling Approaches](#2).

## Repository Structure

The repository is organized around different reward modeling techniques, each implemented in separate directories:

```mermaid
graph TD
    RM["RLHF-Reward-Modeling"] --> BT["bradley-terry-rm"]
    RM --> PM["pair-pm"]
    RM --> ARM["armo-rm"]
    RM --> ODN["odin-rm"]
    RM --> MRM["math-rm"]
    RM --> DT["decision_tree"]
    RM --> UC["useful_code"]
    
    PM --> SSRM["SSRM (Semi-Supervised RM)"]
    PM --> RRM["RRM (Robust RM)"]
    
    UC --> EVAL["eval_reward_bench_bt.py"]
```

Sources: [README.md:3-15]()

## Reward Modeling Approaches

The repository implements several different reward modeling approaches, each with unique capabilities:

### Bradley-Terry Reward Model

The classic approach for reward modeling that assigns scalar rewards to individual responses based on pairwise preferences.

```mermaid
flowchart LR
    Data["Preference Dataset"] --> Train["bradley-terry-rm/train.py"]
    Train --> Model["Single-Head RM"]
    Model --> Score["Scalar Reward"]
```

Sources: [README.md:7](), [README.md:45-46]()

### Pairwise Preference Model

A model that directly predicts preferences between pairs of responses for a given prompt, leveraging the next-token prediction capability of language models.

```mermaid
flowchart LR
    Data["Preference Dataset"] --> Train["pair-pm/train.py"]
    Train --> Model["Pairwise Preference Model"]
    Model --> Predict["P(Response A > Response B | Prompt)"]
```

Sources: [README.md:8-10](), [README.md:45-46]()

### ArmoRM Multi-Objective Model

Provides interpretable, multi-dimensional rewards using a mixture-of-experts approach that aggregates rewards in a context-dependent way.

```mermaid
flowchart TD
    Stage1["Stage 1 Training"] --> Reg["Regression Layer<br>Multi-Objective Rewards"]
    Stage2["Stage 2 Training"] --> Gate["Gating Network"]
    Stage2 --> Trans["Reward Transform Matrix"]
    
    Reg --> ArmoRM["ArmoRM Model"]
    Gate --> ArmoRM
    Trans --> ArmoRM
    
    ArmoRM --> Rewards["Context-Dependent<br>Multi-Dimensional Rewards"]
```

Sources: [README.md:11](), [README.md:47-48]()

### ODIN Reward Model

Disentangles quality assessment from length bias using a two-headed architecture.

```mermaid
flowchart LR
    Data["Preference Dataset"] --> Train["odin-rm/train.py"]
    Train --> Model["Two-Headed Model"]
    Model --> QHead["Quality Head"]
    Model --> LHead["Length Head"]
    QHead --> QScore["Quality Score"]
    LHead --> LScore["Length-Related Score"]
```

Sources: [README.md:12]()

### Math Reward Models

Specialized models for evaluating mathematical reasoning, with variants focused on either the step-by-step process (PRM) or just the final outcome (ORM).

```mermaid
flowchart LR
    Data["Math Problems Dataset"] --> Train["math-rm/train.py"]
    Train --> PRM["Process Reward Model (PRM)"]
    Train --> ORM["Outcome Reward Model (ORM)"]
    PRM --> PScore["Step-by-Step Reasoning Score"]
    ORM --> OScore["Final Answer Score"]
```

Sources: [README.md:13]()

## Advanced Techniques

### Semi-Supervised Reward Modeling (SSRM)

The SSRM technique leverages both labeled and unlabeled data to improve performance through pseudo-labeling and confidence thresholding.

```mermaid
flowchart LR
    Labeled["Labeled Preference Data"] --> PreModel["Initial Preference Model"]
    PreModel --> Pseudo["pseudo_label.py:<br>Generate Pseudo-Labels"]
    Unlabeled["Unlabeled Data"] --> Pseudo
    Pseudo --> Conf["conf_threshold.py:<br>Apply Confidence Threshold"]
    Conf --> Filtered["Filtered Pseudo-Labeled Data"]
    Labeled --> FinalTrain["Training"]
    Filtered --> FinalTrain
    FinalTrain --> FinalModel["Enhanced Preference Model"]
```

Sources: [README.md:9](), [pair-pm/SSRM/pseudo_label.py](), [pair-pm/SSRM/conf_threshold.py]()

### Robust Reward Modeling (RRM)

RRM uses causal inference to augment preference datasets and mitigate reward hacking by creating diverse preference comparisons.

```mermaid
flowchart LR
    Original["Original Preference Pairs"] --> Aug["rrm_augmentation.py:<br>Augmentation Process"]
    Aug --> Transitive["Transitive Preference Pairs"]
    Aug --> Neutral["Neutral Preference Pairs"]
    Transitive --> Enhanced["Enhanced Training Data"]
    Neutral --> Enhanced
    Enhanced --> Model["Robust Reward Model"]
```

Sources: [README.md:10](), [pair-pm/RRM/rrm_augmentation.py]()

## Training and Evaluation Flow

The following diagram illustrates the general training and evaluation flow for reward models in the repository:

```mermaid
flowchart TD
    subgraph "Training Process"
        Data["Preference Dataset"] --> Prep["Data Preparation"]
        Prep --> Split["Train/Validation Split"]
        Split --> Train["Model Training"]
        Train --> Save["Save Checkpoint"]
    end
    
    subgraph "Evaluation Process"
        Save --> Eval["eval_reward_bench_bt.py"]
        Bench["RewardBench Dataset"] --> Eval
        Eval --> Metrics["Performance Metrics"]
        Metrics --> Report["Result Report"]
    end
```

Sources: [useful_code/eval_reward_bench_bt.py]()

## Dataset Format

The repository uses a standard format for preference data, where each sample contains "chosen" and "rejected" conversations sharing the same prompt:

```
{
  "chosen": [
    {"content": "Please identify the top 5 rarest animals in the world.", "role": "user"},
    {"content": "Alright, here's what I found:", "role": "assistant"}
  ],
  "rejected": [
    {"content": "Please identify the top 5 rarest animals in the world.", "role": "user"},
    {"content": "Do you mean animals that are really rare, or rare relative to the size of the human population?", "role": "assistant"}
  ]
}
```

Sources: [README.md:82-91]()

## Performance

The reward models in this repository achieve state-of-the-art performance on benchmarks like RewardBench. The table below shows the performance of some key models:

| Model | Base LLM | Method | Overall Score | Chat | Chat Hard | Safety | Reasoning |
|-------|----------|--------|--------------|------|-----------|--------|-----------|
| ArmoRM | Llama-3 8B | ArmoRM + MoE | 89.0% | 96.9% | 76.8% | 92.2% | 97.3% |
| Pair Preference | Llama-3 8B | SliC-HF | 85.7% | 98.3% | 65.8% | 89.7% | 94.7% |
| BT Reward Model | Llama-3 8B | Bradley-Terry | 83.6% | 99.4% | 65.1% | 87.8% | 86.4% |

Sources: [README.md:54-61]()

## Key Innovations

1. **ArmoRM**: Combines multi-objective reward modeling with a mixture-of-experts approach for interpretable, context-dependent rewards
2. **Semi-Supervised RM**: Uses iterative self-training and confidence thresholding to leverage unlabeled data
3. **Robust RM**: Applies causal inference for data augmentation to mitigate reward hacking
4. **ODIN**: Addresses length bias by disentangling quality assessment from length-related factors
5. **Decision Tree RM**: Provides interpretable reward models using decision trees

Sources: [README.md:11-14]()

## System Requirements

The repository supports training on various hardware configurations:
- 4 x A40 48G: Can train Gemma-7B-it with max_length 4096 using DeepSpeed Zero-3 + gradient checkpoint
- 4 x A100 80G: Can train Gemma-7B-it with max_length 4096 using gradient checkpoint

Sources: [README.md:70-71]()

---

