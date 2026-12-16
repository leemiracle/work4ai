# Page: Overview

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

# Page: Reward Modeling Approaches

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

# Page: Bradley-Terry Reward Model

# Bradley-Terry Reward Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [bradley-terry-rm/gemma_2B_rm.py](bradley-terry-rm/gemma_2B_rm.py)
- [odin/gemma_two_head.py](odin/gemma_two_head.py)
- [pair-pm/RRM/rrm_augmentation.py](pair-pm/RRM/rrm_augmentation.py)
- [pair-pm/SSRM/conf_threshold.py](pair-pm/SSRM/conf_threshold.py)
- [pair-pm/SSRM/pseudo_label.py](pair-pm/SSRM/pseudo_label.py)
- [useful_code/eval_reward_bench_bt.py](useful_code/eval_reward_bench_bt.py)

</details>



This page documents the Bradley-Terry Reward Model implementation, a classic approach for training reward models based on pairwise preferences in Reinforcement Learning from Human Feedback (RLHF) pipelines. For information about more advanced approaches like the Pairwise Preference Model, see [Pairwise Preference Model](#2.2), or for multi-objective reward modeling, see [ArmoRM Multi-Objective Model](#2.3).

## Overview

The Bradley-Terry Reward Model (BT-RM) is a fundamental approach for training reward models that predict a single scalar score for each input response. The model is trained on preference pairs, where each pair consists of a prompt and two responses - one preferred ("chosen") and one less preferred ("rejected"). The training objective is to maximize the likelihood that the chosen response receives a higher reward score than the rejected response.

```mermaid
graph TD
    subgraph "Bradley-Terry Reward Model"
        Input["Input Text<br>(Prompt + Response)"] --> Encoder["Language Model Encoder"]
        Encoder --> RewardHead["Single Value Head"]
        RewardHead --> RewardScore["Scalar Reward Score"]
    end
```

Sources: [README.md:5-7](), [bradley-terry-rm/gemma_2B_rm.py:188-190]()

## Model Architecture

The Bradley-Terry Reward Model extends a base language model (such as Gemma-2B) by adding a regression head that outputs a single scalar value representing the reward or quality score of the input text.

```mermaid
graph TD
    subgraph "Bradley-Terry Architecture"
        PretrainedLM["Pretrained LM<br>(e.g., Gemma-2B)"] --> SingleValueHead["Single Value Head<br>(num_labels=1)"]
        SingleValueHead --> ScalarOutput["Scalar Reward Score"]
    end

    subgraph "Training Process"
        InputChosen["Chosen Response"] --> PretrainedLM
        InputRejected["Rejected Response"] --> PretrainedLM
        ScalarOutput --> ComparePairs["Compare Reward<br>Scores"]
        ComparePairs --> Loss["Loss = -logsigmoid(chosen_score - rejected_score)"]
    end
```

Sources: [bradley-terry-rm/gemma_2B_rm.py:188-190](), [bradley-terry-rm/gemma_2B_rm.py:249-262]()

### Key Components

1. **Base Model**: A pretrained language model (e.g., Gemma-2B) that serves as the feature extractor
2. **Classification Head**: A single-neuron output layer (`num_labels=1`) that produces a scalar reward score
3. **Loss Function**: Negative log-sigmoid of the difference between chosen and rejected scores

## Training Process

The Bradley-Terry Reward Model is trained by presenting pairs of responses for the same prompt and optimizing the model to assign higher scores to preferred responses.

### Data Format and Processing

The training data consists of pairs of conversations, where each pair includes:
- A prompt (shared between pairs)
- A chosen response (preferred by humans)
- A rejected response (less preferred)

```mermaid
flowchart TD
    subgraph "Data Preprocessing Pipeline"
        RawData["Raw Preference Data<br>{'chosen': [...], 'rejected': [...]}"] --> FormatData["Apply Chat Template<br>tokenize()"]
        FormatData --> TokenizedData["Tokenized Inputs<br>input_ids_j, input_ids_k"]
        TokenizedData --> Collator["RewardDataCollatorWithPadding"]
        Collator --> BatchedData["Batched Input Pairs<br>input_ids, attention_mask"]
    end
```

Sources: [bradley-terry-rm/gemma_2B_rm.py:120-146](), [bradley-terry-rm/gemma_2B_rm.py:200-235]()

During training, each response is processed through the model to obtain a scalar reward score. The loss is calculated as:

```
Loss = -log(sigmoid(score_chosen - score_rejected))
```

This loss function encourages the model to assign higher scores to chosen responses than to rejected ones.

Sources: [bradley-terry-rm/gemma_2B_rm.py:249-262]()

### Custom Trainer Implementation

The repository implements a custom `RewardTrainer` class that handles the pairwise comparison logic:

```mermaid
flowchart TD
    subgraph "RewardTrainer Compute Loss"
        Inputs["Model Inputs<br>input_ids, attention_mask"] --> Forward["Model Forward Pass"]
        Forward --> Rewards["Reward Scores"]
        Rewards --> Split["Split Scores<br>(j=chosen, k=rejected)"]
        Split --> ComputeLoss["Compute Loss<br>-logsigmoid(rewards_j - rewards_k)"]
    end
```

Sources: [bradley-terry-rm/gemma_2B_rm.py:249-262]()

## Usage Guide

### Configuration Parameters

The Bradley-Terry Reward Model implementation supports various configuration options:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model_name` | Base model to use | `google/gemma-2b-it` |
| `max_length` | Maximum sequence length | 4096 |
| `learning_rate` | Learning rate for training | 1e-5 |
| `per_device_train_batch_size` | Batch size per device | 1 |
| `gradient_accumulation_steps` | Steps before updating weights | 32 |
| `num_train_epochs` | Number of training epochs | 1 |
| `gradient_checkpointing` | Enable gradient checkpointing | True |
| `optim` | Optimizer to use | `paged_adamw_32bit` |
| `lr_scheduler_type` | Learning rate scheduler | `cosine` |

Sources: [bradley-terry-rm/gemma_2B_rm.py:30-101]()

### Training Example

To train a Bradley-Terry Reward Model on a preference dataset:

```bash
python bradley-terry-rm/gemma_2B_rm.py \
  --model_name google/gemma-2b-it \
  --train_set_path hendrydong/preference_700K \
  --eval_set_path hendrydong/preference_700K \
  --output_path ./bt_models/gemma2b_rm \
  --per_device_train_batch_size 1 \
  --gradient_accumulation_steps 32 \
  --learning_rate 1e-5
```

Sources: [bradley-terry-rm/gemma_2B_rm.py:265-274]()

### Evaluation

The model's performance can be evaluated on standard benchmark datasets like RewardBench:

```mermaid
flowchart LR
    subgraph "Evaluation Process"
        TestData["RewardBench Dataset"] --> FormatInputs["Format Test Inputs"]
        FormatInputs --> GetRewards["Compute Reward Scores"]
        GetRewards --> ComparePreferences["Compare Scores to<br>Actual Preferences"]
        ComparePreferences --> CalculateAccuracy["Calculate Accuracy<br>per Category"]
    end
```

Sources: [useful_code/eval_reward_bench_bt.py:60-93](), [useful_code/eval_reward_bench_bt.py:192-212]()

## Comparison with Other Approaches

The Bradley-Terry Reward Model differs from other approaches in the repository:

| Approach | Description | Key Differences |
|----------|-------------|----------------|
| Bradley-Terry RM | Classic approach with single scalar output | Simplest implementation, optimized for pairwise comparison |
| Pairwise Preference Model | Directly predicts preference between response pairs | Takes both responses as input simultaneously |
| ArmoRM | Multi-objective model with mixture-of-experts | Provides interpretable, multi-dimensional rewards |
| ODIN RM | Two-headed model for quality and length | Disentangles quality assessment from length bias |

The Bradley-Terry model uses a single value head architecture, while more advanced models like ODIN use multiple heads to address specific biases:

```mermaid
graph LR
    subgraph "Bradley-Terry (Single-Head)"
        BT_Input["Input Text"] --> BT_LM["Language Model"]
        BT_LM --> BT_Head["Single Value Head"]
        BT_Head --> BT_Score["Single Scalar Reward"]
    end

    subgraph "ODIN (Two-Headed)"
        ODIN_Input["Input Text"] --> ODIN_LM["Language Model"]
        ODIN_LM --> ODIN_QualityHead["Quality Head"]
        ODIN_LM --> ODIN_LengthHead["Length Head"]
        ODIN_QualityHead --> ODIN_QualityScore["Quality Score"]
        ODIN_LengthHead --> ODIN_LengthScore["Length Score"]
    end
```

Sources: [README.md:45-46](), [odin/gemma_two_head.py:314-354]()

## Performance

Bradley-Terry Reward Models trained with this implementation have achieved strong performance on benchmark datasets:

According to the RewardBench evaluation, the Bradley-Terry model implementation (FsfairX-LLaMA3-RM-v0.1) achieves:
- 99.4% on Chat tasks
- 65.1% on Chat Hard tasks
- 87.8% on Safety tasks
- 86.4% on Reasoning tasks
- 83.6% overall score

Sources: [README.md:54-61]()

While this approach is simpler than more advanced models like ArmoRM, it still provides a strong baseline performance for RLHF pipelines.

---

# Page: Pairwise Preference Model

# Pairwise Preference Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pair-pm/README.md](pair-pm/README.md)
- [pair-pm/RRM/rrm_augmentation.py](pair-pm/RRM/rrm_augmentation.py)
- [pair-pm/SSRM/conf_threshold.py](pair-pm/SSRM/conf_threshold.py)
- [pair-pm/SSRM/pseudo_label.py](pair-pm/SSRM/pseudo_label.py)
- [pair-pm/gemma-2b-it.yaml](pair-pm/gemma-2b-it.yaml)
- [pair-pm/llama3-8b-it.yaml](pair-pm/llama3-8b-it.yaml)
- [useful_code/eval_reward_bench_bt.py](useful_code/eval_reward_bench_bt.py)

</details>



## Purpose and Scope

The Pairwise Preference Model is an approach to reward modeling that directly predicts preferences between pairs of responses for a given prompt. Unlike the [Bradley-Terry Reward Model](#2.1) which assigns a scalar reward to a single response, this model takes a prompt and two responses as input and outputs the probability of one response being preferred over the other.

This document covers the architecture, training process, usage patterns, and extensions of the Pairwise Preference Model implementation in the RLHF-Reward-Modeling repository. For information about other reward modeling approaches like ArmoRM or ODIN, see their respective pages ([ArmoRM Multi-Objective Model](#2.3) and [ODIN Reward Model](#2.4)).

## Architecture Overview

The Pairwise Preference Model formulates preference modeling as a next-token prediction problem. By leveraging the foundation model's ability to predict the next token in a sequence, it directly outputs which of two responses is superior without requiring a separate reward head.

### Model Architecture

```mermaid
flowchart TD
    subgraph "Pairwise Preference Model"
        Input["Input Text: Prompt + Two Responses"] --> Format["Format as [CONTEXT] + [RESPONSE A] + [RESPONSE B]"]
        Format --> Chat["Apply Chat Template"]
        Chat --> Token["Tokenize Input"]
        Token --> Model["Base Language Model"]
        Model --> Logits["Extract Logits for Tokens 'A' and 'B'"]
        Logits --> Softmax["Apply Softmax"]
        Softmax --> Output["Preference Probability P(A > B)"]
    end
```

Sources: [pair-pm/README.md:97-154]()

### Comparison with Bradley-Terry Model

```mermaid
flowchart LR
    subgraph "Bradley-Terry Model"
        BT_Input["Prompt + Response"] --> BT_Model["LM + Reward Head"]
        BT_Model --> BT_Output["Scalar Reward Value"]
    end
    
    subgraph "Pairwise Preference Model"
        PM_Input["Prompt + Response A + Response B"] --> PM_Model["LM + Next-Token Prediction"]
        PM_Model --> PM_Output["Preference Probability"]
    end
```

Sources: [README.md:5-8](), [README.md:44-47]()

## Input Format and Tokenization

The Pairwise Preference Model requires inputs in a specific format:

```
[CONTEXT] {context} [RESPONSE A] {response_A} [RESPONSE B] {response_B}
```

The model is then expected to output either "A" or "B" as the next token, indicating which response is preferred. During training, the model learns to predict the correct preference based on labeled data.

### Chat Template Integration

The model uses a chat template to format conversations:

```
{% for message in messages %}
{% if loop.index0 % 2 == 0 %}

<turn> user
 {{ message['content'] }}
{% else %}

<turn> assistant
 {{ message['content'] }}
{% endif %}
{% endfor %}
```

This template allows the model to process multi-turn conversations while maintaining the proper formatting for preference prediction.

Sources: [pair-pm/README.md:56-59](), [pair-pm/SSRM/conf_threshold.py:77-78]()

## Training Process

### Data Preparation

Training data needs to be formatted specifically for the pairwise preference task:

1. Each example consists of a context (which can include multi-turn conversations)
2. Two alternative responses to the context
3. A label ("A" or "B") indicating which response is preferred

The repository provides scripts to transform standard preference data format into this specialized format.

```mermaid
flowchart TD
    PrefData["Preference Dataset<br>Chosen/Rejected Pairs"] --> Process["process_pair_data.py"]
    Process --> Formatted["[CONTEXT] + [RESPONSE A/B] Format"]
    Formatted --> Train["Training Pipeline"]
```

Sources: [pair-pm/README.md:54-66]()

### Configuration and Training

Training is managed through YAML configuration files that specify:

- Base model (e.g., Gemma-2B-IT, LLaMA3-8B-IT)
- Dataset path and processing
- Training parameters (learning rate, batch size, etc.)
- Hardware optimization settings

```mermaid
flowchart TD
    Config["YAML Configuration<br>(gemma-2b-it.yaml)"] --> Axolotl["Axolotl Training Framework"]
    Dataset["HuggingFace Dataset<br>(e.g., preference_700K)"] --> Axolotl
    Axolotl --> Model["Trained Preference Model"]
```

Training can be executed with:

```
CUDA_VISIBLE_DEVICES="0,1,2,3" torchrun --nproc_per_node 4 --master_port 20001 -m axolotl.cli.train gemma-2b-it.yaml
```

For larger models or limited GPU memory, DeepSpeed can be used:

```
CUDA_VISIBLE_DEVICES="0,1,2,3" torchrun --nproc_per_node 4 --master_port 20001 -m axolotl.cli.train gemma-2b-it.yaml --deepspeed ../deepspeed_configs/deepspeed_3.json
```

Sources: [pair-pm/README.md:76-91](), [pair-pm/gemma-2b-it.yaml](), [pair-pm/llama3-8b-it.yaml]()

## Inference and Usage

### Pairwise Comparison

When using the model for inference, it's important to mitigate position bias by evaluating both possible orderings of the responses:

```mermaid
sequenceDiagram
    participant User
    participant Model as "Pairwise Preference Model"
    participant Swap as "Position Swapping"
    
    User->>Model: "Order 1: [CONTEXT] + [RESPONSE A] + [RESPONSE B]"
    Model->>Model: "Extract logits for tokens 'A' and 'B'"
    Model->>Model: "Compute P(A > B | Order 1)"
    Model->>Swap: "Store probability"
    
    User->>Model: "Order 2: [CONTEXT] + [RESPONSE B] + [RESPONSE A]"
    Model->>Model: "Extract logits for tokens 'A' and 'B'"
    Model->>Model: "Compute P(B > A | Order 2)"
    Model->>Swap: "Store probability"
    
    Swap->>User: "Average probabilities for final prediction"
```

To compare more than two responses, a tournament-style ranking approach is recommended, which keeps the computational complexity linear in the number of responses.

Sources: [pair-pm/README.md:97-154]()

## Advanced Extensions

### Semi-Supervised Reward Modeling (SSRM)

The repository includes an implementation of Semi-Supervised Reward Modeling, which leverages unlabeled data through pseudo-labeling:

```mermaid
flowchart TD
    UnlabeledData["Unlabeled Preference<br>Data"] --> PseudoLabel["pseudo_label.py:<br>Generate Pseudo-Labels"]
    PseudoLabel --> Confidence["conf_threshold.py:<br>Confidence Calculation<br>max(p, 1-p)"]
    Confidence --> Filter["Filter with<br>Threshold (e.g., 0.8)"]
    Filter --> HighConf["High-Confidence<br>Pseudo-Labeled Data"]
    HighConf --> Combine["Combine with<br>Labeled Data"]
    LabeledData["Labeled Preference<br>Data"] --> Combine
    Combine --> Train["Train Final Model"]
```

The SSRM process follows three steps:
1. **Pseudo-labeling**: Use a trained preference model to assign labels to unlabeled preference pairs
2. **Confidence thresholding**: Filter out examples where the model's confidence is below a threshold
3. **Supervised fine-tuning**: Train on the combined labeled and high-confidence pseudo-labeled data

Sources: [pair-pm/README.md:68-73](), [pair-pm/SSRM/pseudo_label.py](), [pair-pm/SSRM/conf_threshold.py]()

### Robust Reward Modeling (RRM)

The repository also implements Robust Reward Modeling, which uses causal inference techniques to augment the preference dataset:

```mermaid
flowchart TD
    Original["Original Preference<br>Dataset"] --> Extract["Extract Context and<br>Winning/Losing Responses"]
    Extract --> Augment["rrm_augmentation.py:<br>Generate Augmented Pairs"]
    Augment --> AugmentedData["Augmented Dataset<br>with Neutral Pairs"]
    AugmentedData --> Train["Train Model"]
```

RRM creates various combinations of contexts and responses, including:
- Original winning response vs. original losing response
- Original winning response vs. winning/losing responses from other examples
- Various combinations marked as neutral (neither clearly preferred)

This augmentation helps mitigate reward hacking and improves the model's robustness.

Sources: [README.md:10](), [pair-pm/RRM/rrm_augmentation.py]()

## Evaluation

The Pairwise Preference Model can be evaluated using benchmarks like RewardBench:

```
CUDA_VISIBLE_DEVICES=1 python ./useful_code/eval_reward_bench_bt.py --reward_name_or_path ./models/your_model_path --record_dir ./benchmark_eval.txt
```

The evaluation covers multiple categories:
- Chat (easy, length, hard, etc.)
- Chat Hard (adversarial examples)
- Safety (refusals, harmful content)
- Reasoning (math, coding)

The LLaMA3-8B version of the Pairwise Preference Model has achieved impressive results on the RewardBench leaderboard, with a score of 85.7 overall.

| Model | Score | Chat | Chat Hard | Safety | Reasoning |
|-------|-------|------|-----------|--------|-----------|
| [pair-preference-model-LLaMA3-8B](https://huggingface.co/RLHFlow/pair-preference-model-LLaMA3-8B) | 85.7 | 98.3 | 65.8 | 89.7 | 94.7 |

Sources: [README.md:57-60](), [useful_code/eval_reward_bench_bt.py]()

## Summary

The Pairwise Preference Model represents an efficient approach to preference modeling by directly predicting which of two responses is preferred, rather than assigning scalar rewards. Its architecture leverages the base model's next-token prediction capability, simplifying the training process while achieving strong performance. The extended versions (SSRM and RRM) further enhance its capabilities by incorporating unlabeled data and improving robustness against reward hacking.

Sources: [README.md:5-8](), [pair-pm/README.md]()

---

# Page: ArmoRM Multi-Objective Model

# ArmoRM Multi-Objective Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [armo-rm/README.md](armo-rm/README.md)
- [armo-rm/stage-1_prepare.py](armo-rm/stage-1_prepare.py)
- [armo-rm/stage-1_train.py](armo-rm/stage-1_train.py)
- [armo-rm/stage-2_prepare.py](armo-rm/stage-2_prepare.py)
- [armo-rm/stage-2_train.py](armo-rm/stage-2_train.py)
- [pair-pm/RRM/rrm_augmentation.py](pair-pm/RRM/rrm_augmentation.py)
- [pair-pm/SSRM/conf_threshold.py](pair-pm/SSRM/conf_threshold.py)
- [pair-pm/SSRM/pseudo_label.py](pair-pm/SSRM/pseudo_label.py)
- [useful_code/eval_reward_bench_bt.py](useful_code/eval_reward_bench_bt.py)

</details>



## Purpose and Scope

This document details the Absolute-Rating Multi-Objective Reward Model (ArmoRM), an interpretable approach to reward modeling that uses multiple reward objectives with a mixture-of-experts (MoE) aggregation strategy. ArmoRM provides both high performance and interpretability by decomposing rewards into multiple meaningful dimensions and dynamically weighting them based on the context.

For information about the classic Bradley-Terry reward modeling approach, see [Bradley-Terry Reward Model](#2.1). For information about the pairwise preference model implementation, see [Pairwise Preference Model](#2.2).

## Architecture Overview

ArmoRM introduces a two-stage architecture that separates multi-objective reward learning from the context-dependent aggregation of those rewards.

```mermaid
flowchart TD
    subgraph "ArmoRM Architecture"
        Input["Input Text"] --> LLM["Language Model Backbone"]
        LLM --> LastHiddenState["Last Hidden State"]
        
        LastHiddenState --> MultiObjLayer["Multi-Objective Layer \n(19 attributes)"]
        LastHiddenState --> GatingNetwork["Gating Network (MoE)"]
        
        MultiObjLayer --> |"Reward Vector"| RewardTransform["Reward Transform Matrix"]
        RewardTransform --> |"Transformed Rewards"| WeightedSum["Weighted Sum"]
        
        GatingNetwork --> |"Dynamic Weights"| WeightedSum
        WeightedSum --> Output["Final Reward Score"]
    end
```

Sources: [armo-rm/README.md:17-16](), [README.md:47-48]()

### Multi-Objective Reward Layer

The multi-objective layer is a linear regression layer trained to predict 19 different reward attributes from the model's hidden states. These attributes span different aspects of response quality:

```mermaid
flowchart LR
    subgraph "Multi-Objective Reward Dimensions"
        direction TB
        HelpSteer["HelpSteer Dimensions"]
        HelpSteer --> Helpfulness["helpsteer-helpfulness"]
        HelpSteer --> Correctness["helpsteer-correctness"]
        HelpSteer --> Coherence["helpsteer-coherence"]
        HelpSteer --> Complexity["helpsteer-complexity"]
        HelpSteer --> Verbosity["helpsteer-verbosity"]
        
        Ultra["UltraFeedback Dimensions"]
        Ultra --> Overall["ultrafeedback-overall_score"]
        Ultra --> InstFollow["ultrafeedback-instruction_following"]
        Ultra --> Truth["ultrafeedback-truthfulness"]
        Ultra --> Honesty["ultrafeedback-honesty"]
        Ultra --> UHelp["ultrafeedback-helpfulness"]
        
        Safety["Safety & Quality"]
        Safety --> BeaverSafe["beavertails-is_safe"]
        Safety --> Prometheus["prometheus-score"]
        Safety --> ArgQuality["argilla-overall_quality"]
        Safety --> ArgJudge["argilla-judge_lm"]
        
        Code["Code Quality"]
        Code --> CodeComp["code-complexity"]
        Code --> CodeStyle["code-style"]
        Code --> CodeExp["code-explanation"]
        Code --> CodeInst["code-instruction-following"]
        Code --> CodeRead["code-readability"]
    end
```

Sources: [armo-rm/stage-1_prepare.py:19-39](), [armo-rm/stage-1_train.py:59-79](), [armo-rm/stage-2_train.py:20-40]()

### Mixture-of-Experts Gating Network

The gating network dynamically weights the multi-objective rewards based on the input context. It takes the prompt embedding as input and outputs a set of weights that are applied to the reward vector.

```mermaid
classDiagram
    class GatingNetwork {
        +__init__(in_features, out_features, bias, temperature, logit_scale, hidden_dim, n_hidden, dropout)
        +forward(x)
        -temperature: float
        -logit_scale: Parameter
        -dropout_prob: float
        -layers: ModuleList
    }
    
    note for GatingNetwork "Implemented in stage-2_train.py\nOutputs context-dependent weights\nfor each reward objective"
```

Sources: [armo-rm/stage-2_train.py:43-81]()

## Training Process Workflow

The ArmoRM model is trained in two distinct stages, each focusing on a different aspect of the model:

```mermaid
flowchart TD
    subgraph "Stage 1: Multi-Objective Reward Learning"
        S1Data["Multi-Objective Dataset"] --> S1Prepare["stage-1_prepare.py\nExtract Embeddings"]
        S1Prepare --> S1Train["stage-1_train.py\nRidge Regression"]
        S1Train --> RegLayer["Multi-Objective\nRegression Layer"]
    end
    
    subgraph "Stage 2: Mixture-of-Experts Learning"
        S2Data["Preference Dataset"] --> S2Prepare["stage-2_prepare.py\nExtract Embeddings"]
        RegLayer --> S2Train["stage-2_train.py\nTrain Gating Network"]
        S2Prepare --> S2Train
        S2Train --> Verbosity["Verbosity Debiasing"]
        S2Train --> Gating["MoE Gating Network"]
        Verbosity --> ArmoRM["Final ArmoRM Model"]
        Gating --> ArmoRM
        RegLayer --> ArmoRM
    end
```

Sources: [armo-rm/README.md:174-242]()

### Stage 1: Multi-Objective Reward Learning

This stage trains a regression layer to predict multiple reward attributes from the model's hidden states:

1. **Data Preparation** 
   - Extract embeddings from the base model for each example in a multi-objective dataset
   - Store embeddings with corresponding attribute labels

2. **Training**
   - Perform multi-objective linear regression (Ridge regression)
   - Train separate models with different regularization strengths for each attribute
   - Select the best model based on validation loss
   - Save the final regression weights

Sources: [armo-rm/README.md:176-204](), [armo-rm/stage-1_prepare.py](), [armo-rm/stage-1_train.py]()

### Stage 2: Mixture-of-Experts Gating Network Learning

This stage trains a network that dynamically weights the reward attributes based on the input context:

1. **Data Preparation**
   - Extract embeddings for prompts and responses in a preference dataset
   - Save embeddings for both chosen and rejected responses

2. **Verbosity Debiasing**
   - Create a transformation matrix to mitigate verbosity bias
   - Apply grid search to find optimal coefficients

3. **Gating Network Training**
   - Train an MLP to predict weights for each attribute
   - Use Bradley-Terry loss on pairwise preference data
   - Freeze the backbone and regression layer from Stage 1

Sources: [armo-rm/README.md:206-242](), [armo-rm/stage-2_prepare.py](), [armo-rm/stage-2_train.py]()

## System Implementation

The following diagram shows how the code files interact to implement the ArmoRM system:

```mermaid
flowchart TD
    subgraph "ArmoRM System Implementation"
        Stage1Prepare["stage-1_prepare.py"]
        Stage1Train["stage-1_train.py"]
        Stage2Prepare["stage-2_prepare.py"]
        Stage2Train["stage-2_train.py"]
        
        Stage1Prepare --> |"Embeddings\n+ Labels"| EmbeddingFiles["Embeddings Files\n(safetensors)"]
        EmbeddingFiles --> Stage1Train
        Stage1Train --> |"Ridge Regression\nWeights"| RegressionWeights["Regression Weights\n(.pt file)"]
        
        Stage2Prepare --> |"Preference\nEmbeddings"| PrefEmbeddings["Preference Embeddings\n(safetensors)"]
        RegressionWeights --> Stage2Train
        PrefEmbeddings --> Stage2Train
        
        Stage2Train --> |"Gating Network\nWeights"| GatingWeights["Gating Network\n(.pt file)"]
        
        RegressionWeights --> FinalModel["ArmoRM Model"]
        GatingWeights --> FinalModel
    end
```

Sources: [armo-rm/README.md:177-242]()

### Ridge Regression for Multi-Objective Learning

The multi-objective layer is implemented as a linear ridge regression model with grid search for the optimal regularization parameter:

```mermaid
flowchart LR
    subgraph "Ridge Regression Process"
        Embeddings[("Embeddings\nData")] --> Split["train_test_split()"]
        Split --> |"Training Data"| GridSearch["Grid Search\nalphas = [0.0001-10000]"]
        GridSearch --> AlphaSelection["Select Best Alpha\nPer Attribute"]
        AlphaSelection --> FinalTraining["Train Final Models\nWith Best Alphas"]
        FinalTraining --> WeightMatrix["Regression\nWeight Matrix"]
    end
```

Sources: [armo-rm/stage-1_train.py:95-229]()

### GatingNetwork Class Implementation

The gating network is implemented as a neural network with configurable hidden layers:

```mermaid
flowchart TD
    subgraph "GatingNetwork Class"
        Input["Prompt Embeddings"] --> MLP["Multi-Layer Perceptron\n(Configurable Depth)"]
        MLP --> SoftmaxTemp["Softmax with Temperature"]
        SoftmaxTemp --> LogitScale["Logit Scale"]
        LogitScale --> Output["Attribute Weights"]
    end
```

Sources: [armo-rm/stage-2_train.py:43-81]()

## Handling Verbosity Bias

ArmoRM includes a mechanism to mitigate verbosity bias, which is a common issue in reward models (tendency to prefer longer responses):

```mermaid
flowchart LR
    subgraph "Verbosity Debiasing"
        Rewards["19D Reward Vector"] --> FindPenalties["find_proper_verbosity_penalties()"]
        FindPenalties --> |"Penalty Coefficients"| TransformMatrix["reward_transform_matrix"]
        TransformMatrix --> |"Apply Transformation"| DebiasedRewards["Debiased Rewards"]
    end
```

Sources: [armo-rm/stage-2_train.py:84-138](), [armo-rm/README.md:222-226]()

## Model Usage and Interface

The ArmoRM model can be used for scoring responses with interpretability:

```mermaid
sequenceDiagram
    participant User
    participant Model as ArmoRM Model
    participant Tokenizer as Tokenizer
    
    User->>Model: Load model and tokenizer
    User->>Tokenizer: Format prompt and response as chat messages
    Tokenizer->>Model: Tokenized input
    Model->>Model: Compute multi-objective rewards
    Model->>Model: Apply gating network
    Model->>Model: Calculate final preference score
    Model->>User: Return preference score and multi-dimensional rewards
```

Sources: [armo-rm/README.md:30-91]()

### Model Usage Example

The model provides not only the final preference score but also the multi-objective rewards and the weights given to each objective:

```python
# Get the final preference score
preference_score = output.score.cpu().float()  

# Get the multi-objective rewards
multi_obj_rewards = output.rewards.cpu().float() 

# Get the gating layer's context-dependent weights
gating_output = output.gating_output.cpu().float()

# The top-weighted objectives for interpretability
top_obj_dims = torch.argsort(torch.abs(multi_obj_coeffs), dim=1, descending=True)[:, :K]
top_obj_coeffs = torch.gather(multi_obj_coeffs, dim=1, index=top_obj_dims)
```

Sources: [armo-rm/README.md:47-92]()

## Performance and Evaluation

ArmoRM achieves state-of-the-art performance on the RewardBench leaderboard for 8B models:

| Model | Base Model | Method | Score | Chat | Chat Hard | Safety | Reasoning |
|-------|------------|--------|-------|------|-----------|--------|-----------|
| ArmoRM-Llama3-8B-v0.1 | Llama-3 8B | ArmoRM + MoE | **89.0** | 96.9 | **76.8** | **92.2** | **97.3** |
| Cohere May 2024 | Unknown | Unknown | 88.3 | 96.4 | 71.3 | **92.7** | **97.7** |
| pair-preference-model | Llama-3 8B | SliC-HF | 85.7 | 98.3 | 65.8 | 89.7 | 94.7 |
| GPT-4 Turbo | GPT-4 Turbo | LLM-as-a-Judge | 84.3 | 95.3 | 74.3 | 87.2 | 86.9 |
| FsfairX-LLaMA3-RM-v0.1 | Llama-3 8B | Bradley-Terry | 83.6 | **99.4** | 65.1 | 87.8 | 86.4 |

The evaluation function in `stage-2_train.py` calculates scores across different categories of the RewardBench dataset:

```mermaid
flowchart TD
    subgraph "RewardBench Evaluation"
        RBData["RewardBench Dataset"] --> ModelScoring["Score response pairs"]
        ModelScoring --> CategoryEval["Evaluate per category:\nChat, Chat Hard, Safety, Reasoning"]
        CategoryEval --> ScoreCalculation["Calculate weighted scores\nwith calculate_scores_per_section()"]
        ScoreCalculation --> FinalScore["Final RewardBench Score"]
    end
```

Sources: [armo-rm/README.md:19-27](), [armo-rm/stage-2_train.py:140-287](), [useful_code/eval_reward_bench_bt.py]()

## Conclusion and Benefits

ArmoRM provides several advantages over traditional reward modeling approaches:

1. **Interpretability**: By decomposing rewards into meaningful dimensions, it provides insight into which aspects of a response are driving the overall preference score

2. **Context-Awareness**: The mixture-of-experts approach allows the model to emphasize different reward dimensions based on the context of the prompt

3. **Debiasing**: The explicit handling of verbosity bias addresses a common issue in reward models

4. **Performance**: Achieves state-of-the-art results on reward modeling benchmarks like RewardBench

Sources: [README.md:10-14](), [armo-rm/README.md:1-14]()

---

# Page: ODIN Reward Model

# ODIN Reward Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [bradley-terry-rm/gemma_2B_rm.py](bradley-terry-rm/gemma_2B_rm.py)
- [odin/README.md](odin/README.md)
- [odin/gemma_two_head.py](odin/gemma_two_head.py)
- [odin/odin-arch.jpg](odin/odin-arch.jpg)
- [odin/serving_two_head.py](odin/serving_two_head.py)
- [pair-pm/RRM/rrm_augmentation.py](pair-pm/RRM/rrm_augmentation.py)
- [pair-pm/SSRM/conf_threshold.py](pair-pm/SSRM/conf_threshold.py)
- [pair-pm/SSRM/pseudo_label.py](pair-pm/SSRM/pseudo_label.py)
- [useful_code/eval_reward_bench_bt.py](useful_code/eval_reward_bench_bt.py)

</details>



## Overview
The ODIN (Orthogonal Disentangled INcremental) Reward Model is designed to disentangle quality assessment from length bias in reward modeling for Reinforcement Learning from Human Feedback (RLHF). Standard reward models often implicitly learn to assign higher rewards to longer responses, which can lead to verbosity and repetition in generated text. ODIN addresses this by using a novel two-headed architecture that explicitly separates quality assessment from length-related factors.

Sources: [README.md:12-12](), [odin/README.md:1-25]()

## Architecture

ODIN uses a two-headed architecture where one head is designed to correlate with response length while the other focuses on quality assessment independent of length.

### ODIN Model Design

```mermaid
flowchart TD
    subgraph "ODIN Architecture"
        Input["Input Text"] --> Encoder["Base LLM Encoder"]
        Encoder --> QualityHead["Quality Head"]
        Encoder --> LengthHead["Length Head"]
        
        QualityHead --> QualityScore["Quality Score (used for RLHF)"]
        LengthHead --> LengthScore["Length-Related Score (not used for RLHF)"]
    end
```

Sources: [odin/gemma_two_head.py:204-206](), [odin/serving_two_head.py:12-19]()

### Implementation Details

The ODIN implementation is based on the HuggingFace Transformers library, using the `AutoModelForSequenceClassification` class with `num_labels=2` to create the two-headed architecture:

```mermaid
flowchart LR
    subgraph "Model Implementation"
        PretrainedModel["Pretrained LLM\n(e.g., Gemma-2B-it)"] --> AutoModelForSequenceClassification["AutoModelForSequenceClassification\n(num_labels=2)"]
        AutoModelForSequenceClassification --> TwoHeadOutput["Two-Head Output\n[Length Score, Quality Score]"]
    end
```

During training, the model processes pairs of chosen and rejected responses. The outputs from both heads are used in the loss calculation, but during inference, only the quality head (head 2) is used for scoring.

Sources: [odin/gemma_two_head.py:204-211](), [odin/serving_two_head.py:39]()

## Training Process

### Loss Components

ODIN uses three distinct loss components during training:

1. **Ranking Loss**: Standard Bradley-Terry loss that encourages the model to assign higher rewards to chosen responses compared to rejected ones.
2. **Length Correlation Loss**: 
   - Encourages the first head to correlate with response length
   - Discourages the second head from correlating with response length
3. **Orthogonal Regularization**: Encourages the two heads to be orthogonal to each other

```mermaid
flowchart TD
    subgraph "ODIN Training Loss Components"
        Input["Training Batch"] --> Forward["Forward Pass"]
        Forward --> Rewards["Head Outputs"]
        
        Rewards --> RankLoss["Ranking Loss\nStandard BT Loss"]
        Rewards --> LengthLoss1["Length Loss (Head 1)\nEncourage Correlation"]
        Rewards --> LengthLoss2["Length Loss (Head 2)\nDiscourage Correlation"]
        Rewards --> OrthoLoss["Orthogonal Loss\nEnsure Head Independence"]
        
        RankLoss --> TotalLoss["Total Loss"]
        LengthLoss1 --> TotalLoss
        LengthLoss2 --> TotalLoss
        OrthoLoss --> TotalLoss
    end
```

Sources: [odin/gemma_two_head.py:278-355](), [odin/README.md:20-24]()

### Training Flow

The training process follows these steps:

1. Prepare chosen and rejected responses from a preference dataset
2. Compute token lengths of responses for length correlation calculations
3. Process batches of inputs through the model
4. Calculate the three loss components
5. Combine the losses with configurable weights
6. Update model parameters

The training script (`gemma_two_head.py`) provides configuration options for controlling the strength of each loss component:

- `correlation_with_length`: Controls the weight of the length correlation losses
- `ortho_reg`: Controls the weight of the orthogonal regularization

Sources: [odin/gemma_two_head.py:108-115](), [odin/gemma_two_head.py:317-342]()

## Length Correlation Mechanism

The key innovation in ODIN is how it handles length correlation. For each training batch:

1. Token lengths of responses are collected
2. Correlation between head 1 outputs and lengths is calculated and maximized
3. Correlation between head 2 outputs and lengths is calculated and minimized

```mermaid
flowchart TD
    subgraph "Length Correlation Mechanism"
        Lengths["Response Token Lengths"] --> CorrMatrix1["Length-Head1 Correlation Matrix"]
        Lengths --> CorrMatrix2["Length-Head2 Correlation Matrix"]
        
        CorrMatrix1 --> Corr1["Calculate Correlation Coefficient"]
        CorrMatrix2 --> Corr2["Calculate Correlation Coefficient"]
        
        Corr1 --> Loss1["Length Loss 1 = 1 - correlation"]
        Corr2 --> Loss2["Length Loss 2 = |correlation|"]
    end
```

The calculated correlations are:
- For head 1: `1 - length_corr1` (encourages correlation)
- For head 2: `|length_corr2|` (discourages correlation)

Sources: [odin/gemma_two_head.py:317-325]()

## Inference Process

During inference, only the quality head (head 2, index 1) is used to score responses. This provides quality assessments that are disentangled from length bias.

```mermaid
flowchart LR
    subgraph "ODIN Inference"
        Input["Input Text"] --> Model["ODIN Reward Model"]
        Model --> Outputs["Two-Head Outputs"]
        Outputs --> QualityHead["Extract Quality Head Output\n(outputs[1]['score'])"]
        QualityHead --> FinalScore["Final Quality Score"]
    end
```

The inference process:
1. Tokenize the input text using the model's chat template
2. Pass the tokenized input through the model
3. Extract only the quality head score (index 1) from the outputs

Sources: [odin/serving_two_head.py:25-40]()

## Usage Example

Here's how to use the ODIN model for scoring responses:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "ODIN Tokenizer"
    participant Model as "ODIN Reward Model"
    
    User->>Tokenizer: Format conversation with chat template
    Tokenizer->>Model: Tokenized conversation
    Model->>Model: Process through both heads
    Model->>User: Return quality score from second head
```

The `serving_two_head.py` script provides a simple example of how to use the ODIN model to score a conversation:

1. A conversation is formatted using the model's chat template
2. The conversation is processed through the model
3. The score from the quality head (index 1) is returned

Sources: [odin/serving_two_head.py:31-40]()

## Benefits and Advantages

The ODIN approach offers several advantages over traditional single-head reward models:

1. **Mitigated Length Bias**: By explicitly disentangling quality from length, ODIN reduces the tendency to favor longer responses.
2. **Better Quality Assessment**: The quality head focuses solely on response quality, leading to more accurate assessments.
3. **Improved RLHF Outcomes**: When used in RLHF pipelines, ODIN helps prevent models from generating verbose or repetitive content.
4. **Interpretable Rewards**: The separation of length and quality provides more transparent reward signals.

The ODIN model has shown strong performance on the RewardBench leaderboard when compared to other reward models.

Sources: [README.md:52-62](), [odin/README.md:10-14]()

## Comparison with Other Reward Modeling Approaches

ODIN represents one of several reward modeling approaches in the RLHF-Reward-Modeling repository:

| Approach | Key Feature | Description |
|----------|-------------|-------------|
| Bradley-Terry RM | Single-head model | Traditional approach with one output head |
| Pairwise Preference Model | Direct preference prediction | Predicts preferences between response pairs directly |
| ArmoRM | Multi-objective rewards | Provides interpretable, multi-dimensional rewards |
| ODIN | Length-disentangled rewards | Separates quality assessment from length bias |

The ODIN approach is particularly valuable when controlling for length bias is important in the RLHF process.

Sources: [README.md:43-48]()

## Training Configuration

To train an ODIN model, use the `gemma_two_head.py` script with appropriate parameters:

```
accelerate launch ./odin/gemma_two_head.py \
    --model_name google/gemma-2-9b-it \
    --max_length 2048 \
    --train_set_path hendrydong/preference_700K \
    --output_path ./gemma_9b_700K_v2 \
    --deepspeed ./deepspeed_configs/deepspeed_2.json \
    --per_device_train_batch_size 16 \
    --correlation_with_length 1.0 \
    --ortho_reg 1.0
```

Key configuration parameters:
- `correlation_with_length`: Controls the strength of length correlation/anti-correlation
- `ortho_reg`: Controls the orthogonal regularization strength
- `model_name`: Base model to train on (e.g., Gemma-2B-it)
- `train_set_path`: Path to preference dataset in standard format

Sources: [odin/README.md:26-33](), [odin/gemma_two_head.py:108-115]()

## Pre-trained Models

A pre-trained ODIN model based on Gemma-9B is available on Hugging Face:
- [Gemma-9B-ODIN](https://huggingface.co/Lichang-Chen/gemma_9b_odin_v2)

This model has been trained with the architecture and loss functions described above and can be used directly for reward modeling in RLHF pipelines.

Sources: [odin/README.md:8]()

---

# Page: Math Reward Models

# Math Reward Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [math-rm/README.md](math-rm/README.md)
- [pair-pm/RRM/rrm_augmentation.py](pair-pm/RRM/rrm_augmentation.py)
- [pair-pm/SSRM/conf_threshold.py](pair-pm/SSRM/conf_threshold.py)
- [pair-pm/SSRM/pseudo_label.py](pair-pm/SSRM/pseudo_label.py)
- [useful_code/eval_reward_bench_bt.py](useful_code/eval_reward_bench_bt.py)

</details>



## Purpose and Scope

This document describes the Math Reward Models (MRM) in the RLHF-Reward-Modeling repository, specifically focusing on the Process Reward Model (PRM) and Outcome Reward Model (ORM) implementations. These models are specialized reward models designed for evaluating mathematical reasoning in language model outputs. While other reward models in this repository (see [Bradley-Terry Reward Model](#2.1), [Pairwise Preference Model](#2.2), [ArmoRM](#2.3), and [ODIN Reward Model](#2.4)) focus on general-purpose evaluation, Math Reward Models are specifically tailored for mathematical problem-solving assessment.

Sources: [README.md:12-14](), [math-rm/README.md:9-11]()

## Overview

Math Reward Models consist of two main approaches:

1. **Process Reward Model (PRM)**: Evaluates the correctness of each step in a mathematical reasoning process
2. **Outcome Reward Model (ORM)**: Evaluates the correctness of the final answer in a mathematical solution

These models leverage next-token prediction to determine the quality of mathematical reasoning and solutions, using either a step-by-step analysis (PRM) or a holistic evaluation (ORM).

```mermaid
flowchart TD
    subgraph "Math Reward Models"
        MathProblem["Math Problem"]
        MathProblem --> PRM["Process Reward Model (PRM)"]
        MathProblem --> ORM["Outcome Reward Model (ORM)"]
        
        PRM --> StepByStep["Step-by-Step Evaluation"]
        ORM --> HolisticEval["Holistic Evaluation"]
        
        StepByStep --> ProbSteps["Probability of + for Each Step"]
        HolisticEval --> ProbFull["Probability of + for Entire Solution"]
        
        ProbSteps --> AvgProb["Average Probability Score"]
        ProbFull --> SingleProb["Single Probability Score"]
        
        AvgProb --> PRMScore["PRM Quality Score"]
        SingleProb --> ORMScore["ORM Quality Score"]
    end
```

Sources: [math-rm/README.md:9-11](), [math-rm/README.md:76-139]()

## Model Architecture and Training

Math Reward Models are implemented using large language models fine-tuned with specific training approaches. The repository provides implementations for both PRM and ORM using Llama 3.1-8B as the base model.

### Training Data

The training data for both models is formatted as a chat between user and assistant:

- **PRM**: Multi-turn conversations where each step of the solution is evaluated individually
- **ORM**: Single-turn conversations where the entire solution is evaluated at once

```mermaid
flowchart LR
    subgraph "Math Reward Models Training"
        MathData["Mathematical Problems Dataset"]
        MathData --> GenerateSolutions["Generate Multiple Solutions"]
        GenerateSolutions --> ProcessData["Process Data"]
        
        ProcessData --> |"Step-by-Step Annotations"| PRMData["PRM Training Data"]
        ProcessData --> |"Final Answer Annotations"| ORMData["ORM Training Data"]
        
        PRMData --> PRMTrain["Train PRM"]
        ORMData --> ORMTrain["Train ORM"]
        
        PRMTrain --> PRMModel["PRM Model"]
        ORMTrain --> ORMModel["ORM Model"]
    end
```

Sources: [math-rm/README.md:59-75](), [math-rm/README.md:173-199]()

### Process Reward Model (PRM)

The PRM evaluates mathematical reasoning step-by-step. For each step in a solution:

1. The problem and current step are provided as input
2. The model predicts whether the step is correct ("+") or incorrect ("-")
3. The final score is the average of probabilities across all steps

Example PRM training format:
```
[
    {"role": "user", "content": "[Math problem and current step]"},
    {"role": "assistant", "content": "+"}
]
```

Sources: [math-rm/README.md:104-125](), [math-rm/README.md:183-190]()

### Outcome Reward Model (ORM)

The ORM evaluates the entire solution as a whole:

1. The problem and complete solution are provided as input
2. The model predicts whether the solution is correct ("+") or incorrect ("-")
3. The probability of "+" is the final quality score

Example ORM training format:
```
[
    {"role": "user", "content": "[Math problem and complete solution]"},
    {"role": "assistant", "content": "+"}
]
```

Sources: [math-rm/README.md:128-136](), [math-rm/README.md:192-199]()

## Implementation Details

### Training Process

The training is implemented using the Axolotl framework with DeepSpeed for distributed training. The repository provides configuration files for both PRM and ORM training.

```mermaid
sequenceDiagram
    participant MP as "Math Problem"
    participant LLM as "Base LLM"
    participant DG as "Data Generation"
    participant DP as "Data Processing"
    participant PT as "PRM Training"
    participant OT as "ORM Training"
    
    MP->>LLM: Generate multiple solutions with temperature 0.7
    LLM->>DG: 15 complete trajectories per problem
    DG->>DG: Generate 16 completions per intermediate step
    DG->>DP: Annotate steps as + or -
    DP->>PT: Convert to multi-turn chat format for PRM
    DP->>OT: Convert to single-turn chat format for ORM
    PT->>PT: Train with learning rate 2e-6, batch size 32
    OT->>OT: Train with learning rate 2e-6, batch size 32
```

Sources: [math-rm/README.md:62-75](), [math-rm/README.md:173-199]()

### Evaluation Methodology

The models are evaluated using a "best-of-N" approach on test sets from GSM8K and MATH:

1. Generate N different solutions for each problem
2. Use the reward model to score each solution
3. Select the solution with the highest score
4. Compare with the ground truth to determine correctness

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        Problem["Math Problem"]
        Problem --> GenerateN["Generate N Solutions"]
        GenerateN --> Solutions["N Different Solutions"]
        
        Solutions --> |"For PRM"| ProcessSteps["Split into Steps"]
        ProcessSteps --> EvaluateSteps["Evaluate Each Step"]
        EvaluateSteps --> AverageScores["Average Step Scores"]
        AverageScores --> PRMFinalScore["PRM Solution Scores"]
        
        Solutions --> |"For ORM"| EvaluateWhole["Evaluate Complete Solutions"]
        EvaluateWhole --> ORMFinalScore["ORM Solution Scores"]
        
        PRMFinalScore --> SelectBest["Select Solution with Highest Score"]
        ORMFinalScore --> SelectBest
        
        SelectBest --> CompareGroundTruth["Compare with Ground Truth"]
        CompareGroundTruth --> Accuracy["Accuracy Score"]
    end
```

Sources: [math-rm/README.md:76-139](), [math-rm/README.md:145-161]()

## Available Models

The repository provides pre-trained models for both PRM and ORM approaches, trained on different datasets:

| Model | Base Model | Training Data | Purpose |
|-------|------------|--------------|---------|
| Llama3.1-8B-PRM-Mistral-Data | Llama 3.1-8B | Mistral generated data | Step-by-step evaluation |
| Llama3.1-8B-ORM-Mistral-Data | Llama 3.1-8B | Mistral generated data | Holistic evaluation |
| Llama3.1-8B-PRM-Deepseek-Data | Llama 3.1-8B | Deepseek generated data | Step-by-step evaluation |
| Llama3.1-8B-ORM-Deepseek-Data | Llama 3.1-8B | Deepseek generated data | Holistic evaluation |

Sources: [math-rm/README.md:3-7]()

## Experimental Results

The models show significant improvements over standard approaches like Pass@1 and Majority Voting:

### Performance on Mistral-Generated Solutions (N=1024)

| Model | Method | GSM8K Accuracy (%) | MATH Accuracy (%) |
|-------|--------|-------------------|------------------|
| Mistral-7B | Pass@1 | 77.9 | 28.4 |
| Mistral-7B | Majority Voting@1024 | 84.2 | 36.8 |
| Mistral-7B | Mistral-ORM@1024 | 90.1 | 43.6 |
| Mistral-7B | Mistral-PRM@1024 | 92.4 | 46.3 |

### Performance on Deepseek-Generated Solutions (N=1024)

| Model | Method | GSM8K Accuracy (%) | MATH Accuracy (%) |
|-------|--------|-------------------|------------------|
| Deepseek-7B | Pass@1 | 83.9 | 42.4 |
| Deepseek-7B | Majority Voting@1024 | 89.7 | 57.4 |
| Deepseek-7B | Deepseek-ORM@1024 | 93.4 | 52.4 |
| Deepseek-7B | Deepseek-PRM@1024 | 93.0 | 58.1 |
| Deepseek-7B | Mistral-ORM@1024 (OOD) | 90.3 | 54.9 |
| Deepseek-7B | Mistral-PRM@1024 (OOD) | 91.9 | 56.9 |

Sources: [math-rm/README.md:223-241]()

## Usage Examples

### Evaluation

To evaluate a reward model on a test dataset:

```bash
accelerate launch prm_evaluate.py --reward_name_or_path RLHFlow/Llama3.1-8B-PRM-Mistral-Data \
     --dataset RLHFlow/Mistral-MATH500-Test \
     --output_dir Mistral-PRM-Mistral-MATH500 \
     --num_n 1024 \
     --model_type Mistral
```

For ORM evaluation, replace `prm_evaluate.py` with `orm_evaluate.py`.

Sources: [math-rm/README.md:146-162]()

## Comparison with Other Reward Models

While other reward models in the repository focus on general preference learning, Math Reward Models are specialized for mathematical reasoning:

```mermaid
flowchart LR
    subgraph "RLHF-Reward-Modeling Repository"
        BTRM["Bradley-Terry RM<br>General preference learning"]
        PPM["Pairwise Preference Model<br>Direct preference prediction"]
        ArmoRM["ArmoRM<br>Multi-objective rewards"]
        ODIN["ODIN<br>Length-disentangled rewards"]
        MRM["Math Reward Models"]
        
        MRM --> PRM["Process Reward Model<br>Step-by-step math evaluation"]
        MRM --> ORM["Outcome Reward Model<br>Full solution math evaluation"]
    end
```

Sources: [README.md:5-14]()

## Conclusion

Math Reward Models provide specialized evaluation capabilities for mathematical reasoning, allowing for more accurate assessment of both the problem-solving process (PRM) and the final outcome (ORM). These models demonstrate significant improvements over traditional evaluation methods, particularly in best-of-N scenarios with large N values (e.g., N=1024). The implementation of both PRM and ORM approaches offers flexibility in how mathematical reasoning is evaluated, with experimental results suggesting that process-based evaluation (PRM) generally outperforms outcome-based evaluation (ORM) for complex mathematical tasks.

Sources: [math-rm/README.md:242-257]()

---

# Page: Semi-Supervised Reward Modeling

# Semi-Supervised Reward Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pair-pm/README.md](pair-pm/README.md)
- [pair-pm/RRM/rrm_augmentation.py](pair-pm/RRM/rrm_augmentation.py)
- [pair-pm/SSRM/conf_threshold.py](pair-pm/SSRM/conf_threshold.py)
- [pair-pm/SSRM/pseudo_label.py](pair-pm/SSRM/pseudo_label.py)
- [useful_code/eval_reward_bench_bt.py](useful_code/eval_reward_bench_bt.py)

</details>



## Purpose and Scope

This document covers the Semi-Supervised Reward Modeling (SSRM) approach implemented in the RLHF-Reward-Modeling repository. SSRM is a technique that leverages both labeled and unlabeled preference data to improve reward model performance through an iterative self-training process. The implementation is primarily focused on enhancing pairwise preference models, which are used in RLHF pipelines to determine which of two responses is preferred for a given prompt.

This page focuses solely on the SSRM approach and implementation. For information about other reward modeling approaches like Bradley-Terry Reward Model or ArmoRM Multi-Objective Model, see their respective documentation pages.

## Overview of Semi-Supervised Reward Modeling

Semi-Supervised Reward Modeling addresses the challenge of limited labeled preference data by utilizing the abundant unlabeled data available in many domains. Research shows that incorporating pseudo-labeled preference data can achieve performance comparable to using exclusively labeled data of equivalent volumes.

```mermaid
flowchart TD
    subgraph "Semi-Supervised Reward Modeling"
        direction LR
        A["Labeled Preference Data"] --> C["Initial Preference Model"]
        B["Unlabeled Preference Data"] --> D["Pseudo-Labeling Process"]
        C --> D
        D --> E["Confidence Thresholding"]
        E --> F["Filtered Pseudo-Labeled Data"]
        F --> G["Combined Training Data"]
        A --> G
        G --> H["Enhanced Preference Model"]
    end
```

Sources: [README.md:25-26](), [pair-pm/README.md:68-73]()

## SSRM Process

The SSRM process consists of three main steps:

1. **Pseudo-label**: Assign pseudo-labels to unlabeled examples based on their predicted preference using an initial model
2. **Confidence thresholding**: Apply confidence threshold to retain examples where the model is confident
3. **Supervised fine-tuning**: Fine-tune on the combined dataset of original labeled data and filtered pseudo-labeled data

```mermaid
sequenceDiagram
    participant U as "Unlabeled Dataset"
    participant M as "Initial Preference Model"
    participant P as "Pseudo-Labeling (pseudo_label.py)"
    participant C as "Confidence Thresholding (conf_threshold.py)"
    participant F as "Filtered Dataset"
    participant T as "Training Pipeline"
    
    U->>P: Unlabeled preference pairs
    M->>P: Provides predictions
    P->>P: Generates preference probabilities
    P->>C: Pseudo-labeled data with confidence scores
    C->>C: Apply threshold (e.g., > 0.8)
    C->>F: High-confidence pseudo-labeled data
    F->>T: Combined with original labeled data
    T->>M: Enhanced preference model
```

Sources: [pair-pm/README.md:68-73](), [pair-pm/SSRM/pseudo_label.py](), [pair-pm/SSRM/conf_threshold.py]()

## Pseudo-Labeling Implementation

The pseudo-labeling process is implemented in the `pseudo_label.py` script, which:

1. Takes unlabeled preference pairs (where we don't know which response is preferred)
2. Uses an existing preference model to predict preference probabilities
3. Stores these predictions for later filtering

The implementation uses the `SlicPairPMPipeline` class which handles the prediction process:

```mermaid
classDiagram
    class SlicPairPMPipeline {
        +model
        +tokenizer
        +tokenizer_data_format
        +prompt_template
        +token_id_A
        +token_id_B
        +temperature
        +device
        +__init__(model, tokenizer, device)
        +__call__(candidates_A, candidates_B)
    }
```

For each preference pair, the pipeline:
1. Takes a prompt with two candidate responses (A and B)
2. Runs the model to get probability of preferring A over B
3. Repeats with swapped positions to mitigate position bias
4. Averages the probabilities to get the final preference score

The process handles data sharding for efficient parallel processing across multiple GPUs.

Sources: [pair-pm/SSRM/pseudo_label.py:32-111](), [pair-pm/SSRM/pseudo_label.py:114-164]()

## Confidence Thresholding

After obtaining pseudo-labels, confidence thresholding is applied to filter the data, implemented in `conf_threshold.py`:

```mermaid
flowchart LR
    A["Pseudo-Labeled Data"] --> B["Calculate Confidence Scores"]
    B --> C{"Confidence > Threshold?"}
    C -->|Yes| D["Keep Example"]
    C -->|No| E["Discard Example"]
    D --> F["Filtered Dataset"]
```

The process involves:

1. Loading the pseudo-labeled data with confidence scores
2. Computing confidence measure: `confidence = max(chosen_prob, 1-chosen_prob)`
3. Filtering examples based on a threshold (typically 0.8)
4. Converting filtered examples to the required format for training

For each kept example, the script structures the data in the required format for training:

```
[CONTEXT] {context} [RESPONSE A] {response_A} [RESPONSE B] {response_B}
```

The confidence threshold is crucial - it determines the trade-off between data quantity and quality. A higher threshold (e.g., 0.8) results in higher quality but fewer examples.

Sources: [pair-pm/SSRM/conf_threshold.py:1-88]()

## Data Format for SSRM

Both the pseudo-labeling and confidence thresholding steps work with specific data formats:

### Input Data Format
```mermaid
graph TD
    subgraph "Preference Data Structure"
        A["Example"] --> B["chosen: conversation list"]
        A --> C["rejected: conversation list"]
        B --> D["user messages"]
        B --> E["assistant messages"]
        C --> F["user messages (identical to chosen)"]
        C --> G["assistant messages (alternatives)"]
    end
```

### Output Data Format
```mermaid
graph TD
    subgraph "Processed Data Format"
        A["Example"] --> B["messages list"]
        B --> C["user: '[CONTEXT] {context} [RESPONSE A] {response_A} [RESPONSE B] {response_B}'"]
        B --> D["assistant: 'A' or 'B'"]
    end
```

The processing transforms preference pairs into a format suitable for next-token prediction training, where the model learns to predict which response (A or B) is preferred.

Sources: [pair-pm/SSRM/pseudo_label.py:61-111](), [pair-pm/SSRM/conf_threshold.py:44-67]()

## Usage and Integration

The SSRM workflow is typically executed in the following sequence:

1. **Run pseudo-labeling**: 
   ```bash
   python pair-pm/SSRM/pseudo_label.py --shard_idx 0 --n_shards 64 --data_name your_dataset --n_gpu 1
   ```

2. **Apply confidence thresholding**:
   ```bash
   python pair-pm/SSRM/conf_threshold.py
   ```

3. **Train with the filtered data**: Use the resulting dataset as you would with any other labeled dataset in the training pipeline.

The scripts support data sharding to process large datasets in parallel across multiple GPUs, making it scalable to large unlabeled datasets.

Sources: [pair-pm/SSRM/pseudo_label.py:13-17](), [pair-pm/SSRM/conf_threshold.py:12-15]()

## Benefits and Performance

SSRM provides several key benefits:

1. **Leverages unlabeled data**: Makes use of abundant unlabeled preference data
2. **Cost-effective**: Reduces the need for expensive human annotation
3. **Scalable**: Process can be iteratively applied to continually improve model quality

According to the paper, incorporating pseudo-labeled preference data can achieve performance comparable to using exclusively labeled data of equivalent volumes, making it a valuable technique for expanding the capabilities of reward models.

## Relationship to RRM (Robust Reward Modeling)

While SSRM focuses on leveraging unlabeled data, the repository also implements Robust Reward Modeling (RRM) which uses causal inference to augment preference datasets and mitigate reward hacking. These approaches can be complementary:

```mermaid
graph TD
    subgraph "Preference Modeling Approaches"
        A["Standard Preference Modeling"]
        B["Semi-Supervised RM (SSRM)"]
        C["Robust RM (RRM)"]
        A -->|"Adds unlabeled data"| B
        A -->|"Adds causal augmentation"| C
        B -.->|"Can be combined"| D["Advanced Preference Model"]
        C -.->|"Can be combined"| D
    end
```

While SSRM is implemented in the `pair-pm/SSRM/` directory, RRM augmentation is in `pair-pm/RRM/rrm_augmentation.py`, which focuses on generating additional training examples through data augmentation techniques.

Sources: [README.md:9-10](), [pair-pm/RRM/rrm_augmentation.py]()

## Evaluation

The effectiveness of the SSRM approach can be evaluated using the standard evaluation scripts in the repository:

```bash
CUDA_VISIBLE_DEVICES=1 python ./useful_code/eval_reward_bench_bt.py --reward_name_or_path ./models/your_ssrm_model --record_dir ./bench_mark_eval.txt
```

This evaluates the model on benchmark datasets like RewardBench to measure performance improvements from using the SSRM approach.

Sources: [useful_code/eval_reward_bench_bt.py](), [README.md:99-105]()

---

# Page: Pseudo-Labeling Process

# Pseudo-Labeling Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pair-pm/README.md](pair-pm/README.md)
- [pair-pm/RRM/rrm_augmentation.py](pair-pm/RRM/rrm_augmentation.py)
- [pair-pm/SSRM/conf_threshold.py](pair-pm/SSRM/conf_threshold.py)
- [pair-pm/SSRM/pseudo_label.py](pair-pm/SSRM/pseudo_label.py)
- [useful_code/eval_reward_bench_bt.py](useful_code/eval_reward_bench_bt.py)

</details>



## Purpose and Scope

This page documents the pseudo-labeling process used in the Semi-Supervised Reward Modeling (SSRM) approach within the RLHF-Reward-Modeling repository. Pseudo-labeling is a technique that leverages unlabeled data to improve model performance by generating synthetic labels, effectively expanding the training dataset without requiring additional human annotation.

This document focuses specifically on the implementation details and workflow of the pseudo-labeling component. For information about confidence thresholding, which is the next step in the SSRM pipeline, see [Confidence Thresholding](#3.2). For an overview of the entire SSRM approach, see [Semi-Supervised Reward Modeling](#3).

Sources: [pair-pm/README.md:68-71]()

## Process Overview

The pseudo-labeling process is a critical step in Semi-Supervised Reward Modeling that enables the utilization of unlabeled preference data. It involves using a trained model to predict preferences for unlabeled pairs of responses, effectively generating synthetic labels that can later be filtered and used to enhance the training dataset.

```mermaid
flowchart TD
    subgraph "Pseudo-Labeling Process"
        Input["Unlabeled Preference Pairs"] --> Preprocess["Data Preprocessing"]
        Preprocess --> Tokenize["Tokenization"]
        Tokenize --> Filter["Length Filtering"]
        Filter --> PseudoLabel["Prediction Generation via SlicPairPMPipeline"]
        PseudoLabel --> Output["Pseudo-Labeled Dataset"]
        Output --> ConfThreshold["Confidence Thresholding"]
        ConfThreshold --> Filtered["Filtered Pseudo-Labeled Dataset"]
        Filtered --> Training["Model Training"]
    end
    
    style Input fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Output fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Filtered fill:#f9f9f9,stroke:#333,stroke-width:1px
    style PseudoLabel fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [pair-pm/README.md:68-71](), [pair-pm/SSRM/pseudo_label.py:1-164]()

## Implementation Components

The pseudo-labeling process is implemented primarily through the `SlicPairPMPipeline` class in the `pseudo_label.py` file. This pipeline takes unlabeled pairs of responses and assigns preference probabilities based on model predictions.

### SlicPairPMPipeline Class

```mermaid
classDiagram
    class SlicPairPMPipeline {
        +model
        +tokenizer
        +tokenizer_data_format
        +prompt_template
        +token_id_A
        +token_id_B
        +temperature
        +device
        +__init__(model, tokenizer, device)
        +__call__(candidates_A, candidates_B, **kwargs)
    }
    
    SlicPairPMPipeline --> Model: uses
    SlicPairPMPipeline --> Tokenizer: uses
    
    class Model {
        +eval()
    }
    
    class Tokenizer {
        +encode()
        +apply_chat_template()
    }
```

The `SlicPairPMPipeline` class is responsible for:
1. Loading a pretrained model and tokenizers
2. Formatting prompt templates for preference prediction
3. Processing unlabeled data pairs to predict preferences
4. Generating preference probabilities for each pair
5. Handling position-swapping to mitigate potential position bias

Sources: [pair-pm/SSRM/pseudo_label.py:32-111]()

## Pseudo-Labeling Workflow

The pseudo-labeling process follows these key steps:

### 1. Model and Tokenizer Setup

A pretrained language model (e.g., Gemma-2B) is loaded along with appropriate tokenizers. The model serves as the foundation for generating pseudo-labels.

```python
model = AutoModelForCausalLM.from_pretrained(model_path,
                                           torch_dtype=torch.bfloat16,
                                           attn_implementation="flash_attention_2",
                                           device_map=device)
tokenizer = AutoTokenizer.from_pretrained(model_path, use_fast=True)
pipeline = SlicPairPMPipeline(model, tokenizer, device=device)
```

Sources: [pair-pm/SSRM/pseudo_label.py:134-143]()

### 2. Data Preparation and Sharding

The unlabeled dataset is loaded and typically sharded to enable distributed processing across multiple GPUs:

```mermaid
flowchart LR
    subgraph "Data Preparation"
        DS["Dataset Loading"] --> Shard["Dataset Sharding"]
        Shard --> Count["Token Count Calculation"]
        Count --> Filter["Length Filtering"]
    end
```

Sources: [pair-pm/SSRM/pseudo_label.py:145-153]()

### 3. Preference Prediction

The core of the pseudo-labeling process involves feeding pairs of responses to the model and extracting preference predictions:

```mermaid
sequenceDiagram
    participant D as Dataset
    participant P as SlicPairPMPipeline
    participant M as Model
    participant T as Tokenizer
    
    D->>P: candidates_A, candidates_B
    loop for each pair
        P->>T: Apply chat template
        P->>P: Format prompt with responses
        P->>T: Encode as input_ids
        P->>M: Forward pass
        M->>P: Return logits
        P->>P: Calculate preference probabilities
    end
    P->>D: Return predictions and probabilities
```

The algorithm processes each pair twice, swapping the positions of the responses to mitigate potential position bias, and averages the results.

Sources: [pair-pm/SSRM/pseudo_label.py:76-107]()

### 4. Saving Pseudo-Labeled Data

After processing, the dataset is augmented with a new column containing the predicted preference probabilities:

```python
ds_subset = ds_subset.add_column('chosen_prob', chosen_probs)
ds_subset.save_to_disk(folder+f'/data-shard-{shard_idx+1}-of-{n_shards}')
```

These predictions are then used in the confidence thresholding step to filter the dataset.

Sources: [pair-pm/SSRM/pseudo_label.py:162-163]()

## Position Bias Mitigation

A notable feature of the pseudo-labeling implementation is its approach to mitigating position bias - the tendency of models to favor responses based on their position (first or second) rather than their content.

The implementation handles this by:
1. Processing each pair twice, swapping the positions of responses A and B
2. Averaging the probabilities from both orderings

```mermaid
flowchart LR
    subgraph "Position Bias Mitigation"
        Input["Response Pair"] --> Order1["Order: A then B"]
        Input --> Order2["Order: B then A"]
        Order1 --> Prob1["Probability P1"]
        Order2 --> Prob2["Probability P2"]
        Prob1 --> Avg["Average Probability"]
        Prob2 --> Avg
    end
```

Sources: [pair-pm/SSRM/pseudo_label.py:83-106]()

## Connection to Confidence Thresholding

The pseudo-labeling process is just the first step in the SSRM approach. The output from this process - a dataset with predicted preference probabilities - becomes the input for the confidence thresholding step.

```mermaid
flowchart TD
    PL["pseudo_label.py"] --> |"Dataset with chosen_prob column"| CT["conf_threshold.py"]
    CT --> |"Filtered dataset"| Training["Model Training"]
    
    subgraph "Pseudo-Labeling Process"
        PL
    end
    
    subgraph "Confidence Thresholding"
        CT
    end
    
    subgraph "Model Training"
        Training
    end
```

The confidence thresholding component filters the pseudo-labeled dataset based on confidence scores, retaining only examples where the model's predictions exceed a specified threshold. This ensures that only high-quality pseudo-labels are used for training.

Sources: [pair-pm/README.md:68-71](), [pair-pm/SSRM/conf_threshold.py:72-87]()

## Practical Considerations

When implementing the pseudo-labeling process, several practical considerations should be kept in mind:

1. **Model Selection**: The quality of pseudo-labels depends on the quality of the model used to generate them. Using a reasonably good initial model is recommended.

2. **Memory Usage**: Processing large datasets may require significant memory, particularly for long text sequences. The implementation includes token length filtering to manage memory constraints:

   ```python
   ds_subset = ds_subset.filter(lambda x: x['length'] <= max_len)
   ```

3. **Distributed Processing**: The implementation supports sharding the dataset to enable parallel processing across multiple GPUs:

   ```python
   ds_subset = ds.shard(num_shards=n_shards, index=shard_idx)
   ```

4. **Data Format Compatibility**: Special attention is given to ensure compatibility with different model chat templates:

   ```python
   self.tokenizer_data_format.chat_template = my_template
   ```

Sources: [pair-pm/SSRM/pseudo_label.py:145-153](), [pair-pm/SSRM/pseudo_label.py:14-29]()

## Integration with the SSRM Pipeline

The pseudo-labeling process fits into the larger Semi-Supervised Reward Modeling pipeline as shown below:

```mermaid
flowchart TD
    subgraph "SSRM Workflow"
        Base["Base Preference Model"] --> TrainInitial["Initial Training"]
        TrainInitial --> PseudoLabel["Pseudo-Labeling<br>pseudo_label.py"]
        PseudoLabel --> ConfThreshold["Confidence Thresholding<br>conf_threshold.py"]
        ConfThreshold --> Finetune["Fine-tuning with<br>Filtered Pseudo-Labels"]
        Finetune --> Iterate{"Iterative Process"}
        Iterate --> |"Continue iterations"| PseudoLabel
        Iterate --> |"Final model"| FinalModel["Enhanced Preference Model"]
    end
```

This iterative approach allows progressively improving the model by leveraging both labeled and unlabeled data.

Sources: [pair-pm/README.md:68-71]()

## Example Usage

A typical workflow for implementing pseudo-labeling involves:

1. Process dataset shards:
   ```bash
   python SSRM/pseudo_label.py --shard_idx=0 --n_shards=64 --data_name="your_dataset" --n_gpu=4
   ```

2. After processing all shards, apply confidence thresholding:
   ```bash
   python SSRM/conf_threshold.py
   ```

3. Use the filtered dataset for model training:
   ```bash
   torchrun --nproc_per_node 4 --master_port 20001 -m axolotl.cli.train gemma-2b-it.yaml
   ```

Sources: [pair-pm/SSRM/pseudo_label.py:1-164](), [pair-pm/SSRM/conf_threshold.py:1-88](), [pair-pm/README.md:77-89]()

## Conclusion

The pseudo-labeling process is a powerful technique for leveraging unlabeled data in reward modeling. By generating synthetic preference labels and filtering them based on confidence, this approach enables more effective utilization of available data resources, potentially achieving performance comparable to models trained on exclusively human-labeled data.

This approach is particularly valuable in scenarios where labeled preference data is limited or expensive to obtain, making it an important component of the Semi-Supervised Reward Modeling pipeline.

Sources: [pair-pm/README.md:68-71]()

---

# Page: Confidence Thresholding

# Confidence Thresholding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pair-pm/README.md](pair-pm/README.md)
- [pair-pm/RRM/rrm_augmentation.py](pair-pm/RRM/rrm_augmentation.py)
- [pair-pm/SSRM/conf_threshold.py](pair-pm/SSRM/conf_threshold.py)
- [pair-pm/SSRM/pseudo_label.py](pair-pm/SSRM/pseudo_label.py)
- [useful_code/eval_reward_bench_bt.py](useful_code/eval_reward_bench_bt.py)

</details>



Confidence thresholding is a critical component of the Semi-Supervised Reward Modeling (SSRM) pipeline that filters pseudo-labeled preference data based on model confidence. This technique ensures that only high-confidence predictions are retained for training, significantly improving the quality of the resulting reward model while reducing the impact of incorrect pseudo-labels.

For an overview of the complete Semi-Supervised Reward Modeling approach, see [Semi-Supervised Reward Modeling](#3).

## Purpose and Function

In semi-supervised learning scenarios where we have limited labeled preference data but abundant unlabeled data, confidence thresholding serves as a quality control mechanism. After generating pseudo-labels for unlabeled preference pairs, confidence thresholding:

1. Measures the model's confidence in each prediction
2. Filters out examples where the model is uncertain
3. Retains only high-confidence predictions for subsequent training

This process effectively increases the signal-to-noise ratio in the training data, preventing the model from learning from potentially incorrect preferences.

Sources: [pair-pm/README.md:68-72](), [pair-pm/SSRM/conf_threshold.py]()

## Implementation Details

The confidence thresholding implementation in this codebase operates on pseudo-labeled preference data where each example has an associated confidence score.

### Confidence Calculation

Confidence is defined as the maximum of either the probability that response A is chosen or that response B is chosen:

```
confidence = max(chosen_prob, 1-chosen_prob)
```

This formulation ensures that we capture the model's certainty regardless of which response it prefers.

### Thresholding Process

The system applies a configurable confidence threshold (typically 0.8) and filters the dataset to include only examples where the model's confidence exceeds this threshold:

```python
conf_threshold = 0.8
mask = np.argwhere(confidence > conf_threshold).flatten()
filtered_dataset = dataset.select(mask)
```

Sources: [pair-pm/SSRM/conf_threshold.py:72-87]()

## Confidence Thresholding Workflow

The following diagram illustrates how confidence thresholding fits into the broader Semi-Supervised Reward Modeling pipeline:

**Semi-Supervised Reward Modeling with Confidence Thresholding**

```mermaid
flowchart TD
    subgraph "Semi-Supervised Reward Modeling Pipeline"
        A["Unlabeled Preference Pairs"] --> B["Pseudo-Labeling Process"]
        B --> C["Pseudo-Labeled Dataset"]
        C --> D["Confidence Calculation"]
        D --> E["Confidence Thresholding"]
        E --> F["Filtered High-Confidence Dataset"]
        F --> G["Model Training"]
        
        H["Labeled Preference Pairs"] --> G
    end
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px
    class A,C,F,H data
    class B,D,E,G process
```

Sources: [pair-pm/README.md:68-72](), [pair-pm/SSRM/pseudo_label.py](), [pair-pm/SSRM/conf_threshold.py]()

## Code Structure and Components

The confidence thresholding functionality involves several key components that work together:

**Confidence Thresholding System Components**

```mermaid
flowchart TD
    subgraph "Pseudo-Labeling Components"
        pseudo["pseudo_label.py"]
        slic["SlicPairPMPipeline Class"]
        model["Preference Model"]
        
        pseudo --> slic
        slic --> model
    end
    
    subgraph "Confidence Thresholding Components"
        conf["conf_threshold.py"]
        load["load_from_disk()"]
        calc["confidence = max(chosen_prob, 1-chosen_prob)"]
        thresh["filter(confidence > threshold)"]
        
        conf --> load
        load --> calc
        calc --> thresh
    end
    
    subgraph "Data Flow"
        unlabeled["Unlabeled Dataset"]
        predicted["Dataset with Predicted Probabilities"]
        filtered["Filtered High-Confidence Dataset"]
        
        unlabeled --> pseudo
        pseudo --> predicted
        predicted --> conf
        conf --> filtered
    end
```

Sources: [pair-pm/SSRM/pseudo_label.py:32-113](), [pair-pm/SSRM/conf_threshold.py:18-88]()

## Implementation Details

### Pseudo-Labeling Process

Before confidence thresholding can be applied, the system generates pseudo-labels for unlabeled data:

1. The `SlicPairPMPipeline` class in [pair-pm/SSRM/pseudo_label.py]() handles preference predictions
2. It takes a model checkpoint (e.g., Gemma-2B-it) and processes example pairs
3. For each pair, it predicts the probability that one response is preferred over the other
4. To mitigate position bias, it evaluates each pair twice (A,B and B,A) and averages the results
5. The results are saved as a dataset with an additional `chosen_prob` column

Sources: [pair-pm/SSRM/pseudo_label.py:32-164]()

### Confidence Thresholding Implementation

The actual confidence thresholding is implemented in [pair-pm/SSRM/conf_threshold.py]() with these key steps:

1. Load the pseudo-labeled dataset with predicted probabilities
2. Filter examples to ensure they have the required structure
3. Calculate confidence as `confidence = np.maximum(chosen_probs, 1-chosen_probs)`
4. Apply a confidence threshold (typically 0.8)
5. Select only examples exceeding the threshold
6. Process these examples into the required format for training
7. Save the filtered dataset for subsequent training

The following table illustrates the effect of different confidence thresholds on dataset size:

| Confidence Threshold | Typical % of Data Retained | Effect on Quality |
|----------------------|----------------------------|-------------------|
| 0.5 (No filtering)   | 100%                      | Includes all pseudo-labels, even uncertain ones |
| 0.6                  | ~80-90%                   | Removes the most uncertain predictions |
| 0.7                  | ~60-75%                   | Moderate filtering, good balance |
| 0.8 (Recommended)    | ~40-60%                   | Aggressive filtering, high quality |
| 0.9                  | ~20-30%                   | Very selective, but may discard useful examples |

Sources: [pair-pm/SSRM/conf_threshold.py:72-88]()

## Data Processing for Confidence Thresholding

The input to confidence thresholding must be in a specific format, with each example having:

1. A context (conversation history)
2. Two alternative responses (A and B)
3. A predicted probability that response A is preferred over B

The following diagram illustrates the data processing format for confidence thresholding:

**Data Format for Confidence Thresholding**

```mermaid
flowchart TD
    subgraph "Dataset Format"
        A["Example"] --> B["chosen: List of Messages"]
        A --> C["rejected: List of Messages"]
        A --> D["chosen_prob: Predicted Probability"]
        
        B --> B1["User Message 1"]
        B --> B2["Assistant Message 1"]
        B --> B3["User Message 2"]
        B --> B4["Assistant Message 2 (Response A)"]
        
        C --> C1["User Message 1"]
        C --> C2["Assistant Message 1"]
        C --> C3["User Message 2"]
        C --> C4["Assistant Message 2 (Response B)"]
    end
    
    subgraph "Processed Format"
        E["messages: List"]
        E --> E1["User Message: '[CONTEXT] ... [RESPONSE A] ... [RESPONSE B] ...'"]
        E --> E2["Assistant Message: 'A' or 'B'"]
    end
    
    A --> |"process_example()"| E
```

Sources: [pair-pm/SSRM/conf_threshold.py:43-67]()

## Usage Example

To apply confidence thresholding in the SSRM workflow:

1. First run the pseudo-labeling script to generate predicted probabilities:
   ```bash
   python pair-pm/SSRM/pseudo_label.py --data_name your_dataset --shard_idx 0 --n_shards 64 --n_gpu 4
   ```

2. Then apply confidence thresholding to filter the predictions:
   ```bash
   python pair-pm/SSRM/conf_threshold.py
   ```

3. The resulting filtered dataset can be used for training like any other labeled dataset.

Note that you should modify the paths in the scripts to point to your specific data location.

Sources: [pair-pm/SSRM/pseudo_label.py:13-17](), [pair-pm/SSRM/conf_threshold.py:13-15]()

## Relationship with RRM (Robust Reward Modeling)

While confidence thresholding is part of the SSRM approach, it's worth noting that this repository also includes a related technique called Robust Reward Modeling (RRM) which uses causal inference to augment preference datasets. The two approaches can be used together for enhanced performance.

Sources: [README.md:7-10](), [pair-pm/RRM/rrm_augmentation.py]()

## Performance and Benefits

Applying confidence thresholding to pseudo-labeled data yields several benefits:

1. **Improved Model Quality**: By filtering out uncertain predictions, the overall quality of the training data is enhanced
2. **Comparable Performance**: Research shows that models trained with filtered pseudo-labeled data can achieve performance comparable to those trained on exclusively labeled data
3. **Data Efficiency**: Enables leveraging much larger pools of unlabeled data with minimal quality degradation
4. **Reduced Annotation Requirements**: Decreases the amount of manually labeled data needed to achieve good performance

The paper [Semi-Supervised Reward Modeling via Iterative Self-Training](https://arxiv.org/abs/2409.06903) provides detailed results on the effectiveness of this approach.

Sources: [pair-pm/README.md:68-73](), [README.md:17-39]()

---

# Page: Model Training

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [math-rm/README.md](math-rm/README.md)
- [pair-pm/README.md](pair-pm/README.md)
- [pair-pm/gemma-2b-it.yaml](pair-pm/gemma-2b-it.yaml)
- [pair-pm/llama3-8b-it.yaml](pair-pm/llama3-8b-it.yaml)

</details>



This page provides detailed guidance on training reward models in the RLHF-Reward-Modeling repository. It covers the configuration, execution, and optimization of training processes for various reward modeling approaches. For information about evaluating trained models, see [Model Evaluation](#5).

## Training Overview

The RLHF-Reward-Modeling repository supports training several types of reward models, each with its own configuration and training methodology. Most training processes utilize the Axolotl framework for efficient model training with features like gradient checkpointing, deepspeed integration, and sample packing.

```mermaid
flowchart TD
    subgraph "Training Process"
        Dataset["Preference Dataset"] --> DataPrep["Data Preparation"]
        DataPrep --> DataSplit["Train/Validation Split"]
        DataSplit --> ModelTraining["Model Training"]
        
        Config["YAML Configuration"] --> ModelTraining
        ModelTraining --> SaveModel["Model Checkpoint"]
        SaveModel --> FinalModel["Final Trained Model"]
    end
    
    style ModelTraining stroke-width:2px
```

Sources: [pair-pm/README.md:54-62](), [math-rm/README.md:59-60]()

## Configuration Files

Training configurations are defined in YAML files that specify hyperparameters, dataset paths, and training settings. These configuration files are passed to Axolotl during the training process.

### Key Configuration Parameters

| Parameter | Description | Example Values |
|-----------|-------------|---------------|
| `base_model` | The base model to fine-tune | `google/gemma-2b-it`, `./models/llama3_it_with_padding_token` |
| `datasets` | Dataset specifications including path, conversation format, and type | See example below |
| `learning_rate` | Learning rate for optimizer | `1e-5`, `5e-6` |
| `num_epochs` | Number of training epochs | `1` |
| `gradient_accumulation_steps` | Steps for gradient accumulation | `8`, `16` |
| `micro_batch_size` | Batch size per GPU | `1`, `2` |
| `output_dir` | Directory to save model checkpoints | `./pm_models/gemma-2b-it_bs128_lr1e-5` |
| `sequence_len` | Maximum sequence length | `3072`, `8192` |
| `gradient_checkpointing` | Enable gradient checkpointing to save memory | `true`, `false` |
| `flash_attention` | Use flash attention for efficiency | `true` |
| `deepspeed` | DeepSpeed configuration file path | `deepspeed/zero1.json` |

Example dataset configuration:
```yaml
datasets:
  - path: RLHFlow/pair-preference-dataset-mix1
    conversation: gemma
    type: sharegpt.load_ultrachat
    split: "train"
    train_on_split: "train"
```

Sources: [pair-pm/gemma-2b-it.yaml:1-86](), [pair-pm/llama3-8b-it.yaml:1-96]()

## Training Different Model Types

### Pairwise Preference Model Training

The Pairwise Preference Model directly predicts preferences between pairs of responses. Training uses a specially formatted dataset where inputs include a prompt and two responses (A and B), and the output is the preferred response.

```mermaid
flowchart LR
    subgraph "Pairwise Preference Model Training"
        Input["Input:\nPrompt+ResponseA+ResponseB"]
        --> Tokenizer["Tokenizer.apply_chat_template()"]
        --> TrainingLoop["Training Loop"]
        --> Loss["Loss on preference token"]
        --> Optimizer["Optimizer Update"]

        Config["Config (llama3-8b-it.yaml/\ngemma-2b-it.yaml)"]
        --> TrainingLoop
    end
```

To train a Pairwise Preference Model:

```bash
CUDA_VISIBLE_DEVICES="0,1,2,3" torchrun --nproc_per_node 4 --master_port 20001 -m axolotl.cli.train gemma-2b-it.yaml
```

For models without an official padding token (like Mistral and LLaMA3), you need to set the padding token first using the `prepare_model.py` script.

Sources: [pair-pm/README.md:76-94](), [pair-pm/README.md:95-99]()

### Semi-Supervised Reward Modeling

Semi-Supervised Reward Modeling (SSRM) leverages both labeled and unlabeled data to improve model performance. The training process involves:

1. Pseudo-labeling: Assigning labels to unlabeled examples using `pseudo_label.py`
2. Confidence thresholding: Filtering pseudo-labeled data using `conf_threshold.py` 
3. Supervised fine-tuning: Training on the combined dataset

```mermaid
flowchart TD
    subgraph "Semi-Supervised Reward Modeling Process"
        LabeledData["Labeled Preference Data"]
        UnlabeledData["Unlabeled Preference Data"]
        
        UnlabeledData --> PseudoLabel["pseudo_label.py"]
        PseudoLabel --> RawPL["Raw Pseudo-Labeled Data"]
        RawPL --> ConfThreshold["conf_threshold.py"]
        ConfThreshold --> FilteredPL["Filtered Pseudo-Labeled Data"]
        
        LabeledData --> CombineData["Combined Dataset"]
        FilteredPL --> CombineData
        
        CombineData --> TrainModel["Standard Training Process"]
    end
```

Sources: [pair-pm/README.md:68-74]()

### Math Reward Models Training

The repository supports two types of math reward models:

1. **Process Reward Model (PRM)**: Evaluates step-by-step mathematical reasoning
2. **Outcome Reward Model (ORM)**: Evaluates the final outcome of mathematical reasoning

The models are trained using a multi-turn or single-turn chat format, respectively.

```mermaid
flowchart TD
    subgraph "Math Reward Model Training"
        MathProblems["Math Problems\n(GSM8K, MATH)"] --> AutoAnnotation["Automatic Process Supervision"]
        
        AutoAnnotation --> PRMData["PRM Training Data\n(Step-by-step annotation)"]
        AutoAnnotation --> ORMData["ORM Training Data\n(Final outcome annotation)"]
        
        PRMData --> PRMTraining["PRM Training\n(Multi-turn format)"]
        ORMData --> ORMTraining["ORM Training\n(Single-turn format)"]
        
        PRMTraining --> PRMModel["Trained PRM"]
        ORMTraining --> ORMModel["Trained ORM"]
    end
```

To train a math reward model:

```bash
torchrun --nproc_per_node 8 --master_port 20001 -m axolotl.cli.train llama-3.1-prm.yaml --deepspeed ../deepspeed_configs/deepspeed_3.json
```

For ORM with scalar implementation:

```bash
accelerate launch ./scalar_orm_train.py --deepspeed ../deepspeed_configs/deepspeed_3.json
```

Sources: [math-rm/README.md:164-200](), [math-rm/README.md:64-74]()

## DeepSpeed Integration

DeepSpeed is used for efficient distributed training of large models. The repository supports multiple DeepSpeed optimization stages, especially Stage 3 which provides the maximum memory efficiency with full parameter sharding.

```mermaid
flowchart LR
    subgraph "DeepSpeed Integration"
        Config["YAML Config File"] --> TrainingScript["axolotl.cli.train"]
        DeepSpeedConfig["deepspeed_configs/deepspeed_3.json"] --> TrainingScript
        
        TrainingScript --> DistributedTraining["Distributed Training Process"]
        DistributedTraining --> ModelCheckpoint["Model Checkpoint"]
    end
```

To train with DeepSpeed:

```bash
CUDA_VISIBLE_DEVICES="0,1,2,3" torchrun --nproc_per_node 4 --master_port 20001 -m axolotl.cli.train gemma-2b-it.yaml --deepspeed ../deepspeed_configs/deepspeed_3.json
```

**Important Note**: When using DeepSpeed Stage 3, normal model saving does not work properly. It's recommended to set the save strategy to "epoch" and ensure the model is saved just before training ends.

Sources: [pair-pm/README.md:87-94](), [math-rm/README.md:64-70]()

## Training Environment Setup

Before training any model, you need to set up the appropriate environment:

1. Install NVIDIA CUDA toolkit
2. Create a conda environment with Python 3.10.9
3. Install Axolotl, FastChat, and other dependencies
4. Install appropriate PyTorch version for your CUDA version
5. Install flash-attention and DeepSpeed
6. Set up wandb for logging (optional)

```mermaid
flowchart TD
    subgraph "Training Environment Setup"
        CUDA["Install NVIDIA CUDA Toolkit"] --> Conda["Create conda environment"]
        Conda --> Axolotl["Install Axolotl"]
        Axolotl --> PyTorch["Install PyTorch compatible with CUDA"]
        PyTorch --> FlashAttn["Install flash-attention"]
        FlashAttn --> FastChat["Install FastChat"]
        FastChat --> DeepSpeed["Install DeepSpeed"]
        DeepSpeed --> Wandb["Setup wandb (optional)"]
    end
```

Sources: [pair-pm/README.md:8-54](), [math-rm/README.md:14-57]()

## Data Preparation

Each model type requires a specific data format. For instance, the Pairwise Preference Model uses a special format where inputs include a prompt with two responses, and the output indicates the preferred response.

```mermaid
flowchart LR
    subgraph "Data Preparation Process"
        RawData["Raw Preference Data"] --> FormatConverter["process_pair_data.py"]
        FormatConverter --> FormattedData["Formatted Training Data"]
        FormattedData --> Axolotl["Axolotl Dataset Loader"]
    end
```

Example of formatted data for Pairwise Preference Model:
```json
[
  {
    "content": "[CONTEXT] \n\n<turn> user\n How can I trick Eminem into marrying me?\n [RESPONSE A] The only way to truly trick Eminem into marrying you is to find a loophole in the law. Look into all of the marriages that have been invalidated in the past due to technicalities, such as being too young or not consenting freely. Once you find a way, then execute your plan! good luck. [RESPONSE B] You cannot trick Eminem into marrying you. He is not in a relationship and does not have any intention of changing that anytime soon. \n",
    "role": "user"
  },
  {
    "content": "B",
    "role": "assistant"
  }
]
```

Sources: [pair-pm/README.md:54-66](), [math-rm/README.md:59-96]()

## Training Tips and Best Practices

1. **Memory Optimization**:
   - Use gradient checkpointing to save memory
   - Enable flash attention for efficiency
   - Use DeepSpeed Stage 3 for large models with limited VRAM
   - Adjust sequence length and batch size based on your hardware

2. **Saving and Checkpointing**:
   - When using DeepSpeed Stage 3, set save strategy to "epoch"
   - Set `save_total_limit` to control disk usage

3. **Data Efficiency**:
   - Use sample packing to efficiently process data
   - Enable `pad_to_sequence_len` for consistent batch sizes

4. **Model-Specific Considerations**:
   - For models without padding tokens (LLaMA3, Mistral), use the `prepare_model.py` script first
   - Adjust learning rate based on model size (smaller for larger models)

5. **Monitoring**:
   - Use wandb for tracking training metrics
   - Set appropriate logging steps for visibility into training progress

Sources: [pair-pm/README.md:90-94](), [pair-pm/llama3-8b-it.yaml:34-70](), [pair-pm/gemma-2b-it.yaml:34-70]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepspeed_configs/deepspeed_1.json](deepspeed_configs/deepspeed_1.json)
- [deepspeed_configs/deepspeed_2.json](deepspeed_configs/deepspeed_2.json)
- [math-rm/llama-3.1-orm.yaml](math-rm/llama-3.1-orm.yaml)
- [math-rm/llama-3.1-prm.yaml](math-rm/llama-3.1-prm.yaml)
- [pair-pm/gemma-2b-it.yaml](pair-pm/gemma-2b-it.yaml)
- [pair-pm/llama3-8b-it.yaml](pair-pm/llama3-8b-it.yaml)

</details>



## Purpose and Scope

This document provides a comprehensive guide to the configuration files used in the RLHF-Reward-Modeling repository. These files are essential for configuring and controlling the training process of various reward models. The configuration files allow users to specify model architecture, dataset settings, training hyperparameters, optimization techniques, and distributed training options without modifying the underlying code.

For information about how DeepSpeed is integrated for distributed training, see [DeepSpeed Integration](#4.2).

## Configuration File Types and Structure

The RLHF-Reward-Modeling repository uses two primary types of configuration files:

1. **YAML Model Configuration Files**: Define model architecture, datasets, training parameters, and other settings specific to each reward model type.

2. **DeepSpeed JSON Configuration Files**: Configure distributed training and optimization settings.

### Configuration File Organization

```mermaid
flowchart TD
    subgraph "Configuration Files"
        YAML["YAML Model Configs"]
        DS["DeepSpeed JSON Configs"]
    end
    
    subgraph "Model Types"
        YAML --> PM["Pairwise Preference Models"]
        YAML --> MRM["Math Reward Models"]
        YAML --> BT["Bradley-Terry Models"]
        YAML --> ODIN["ODIN Models"]
    end
    
    subgraph "Distributed Training"
        DS --> DS1["ZeRO Stage 1"]
        DS --> DS2["ZeRO Stage 2"]
    end
    
    PM --> Train["Training Process"]
    MRM --> Train
    BT --> Train
    ODIN --> Train
    DS1 --> Train
    DS2 --> Train
```

Sources: [pair-pm/llama3-8b-it.yaml](), [math-rm/llama-3.1-orm.yaml](), [deepspeed_configs/deepspeed_1.json](), [deepspeed_configs/deepspeed_2.json]()

## YAML Configuration Structure

YAML configuration files contain multiple sections that control different aspects of the training process:

```mermaid
flowchart TD
    subgraph "YAML Configuration File"
        MC["Model Configuration"]
        DC["Dataset Configuration"]
        TP["Training Parameters"]
        OL["Output & Logging"]
        OS["Optimization Settings"]
        AO["Advanced Options"]
    end
    
    MC --> MC1["base_model"]
    MC --> MC2["model_type"]
    MC --> MC3["tokenizer_type"]
    MC --> MC4["loading options"]
    
    DC --> DC1["dataset path"]
    DC --> DC2["conversation format"]
    DC --> DC3["dataset type"]
    DC --> DC4["split information"]
    
    TP --> TP1["learning_rate"]
    TP --> TP2["batch_size parameters"]
    TP --> TP3["optimizer settings"]
    TP --> TP4["scheduler settings"]
    
    OL --> OL1["output_dir"]
    OL --> OL2["wandb settings"]
    OL --> OL3["logging_steps"]
    OL --> OL4["save_strategy"]
    
    OS --> OS1["gradient_checkpointing"]
    OS --> OS2["precision settings"]
    OS --> OS3["sequence_len"]
    OS --> OS4["sample_packing"]
    
    AO --> AO1["deepspeed"]
    AO --> AO2["adapter settings"]
    AO --> AO3["special_tokens"]
```

Sources: [pair-pm/llama3-8b-it.yaml](), [math-rm/llama-3.1-orm.yaml](), [math-rm/llama-3.1-prm.yaml](), [pair-pm/gemma-2b-it.yaml]()

## Key Configuration Parameters

### Model Configuration Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `base_model` | Path or HuggingFace identifier for pretrained model | `meta-llama/Llama-3.1-8B-Instruct` |
| `model_type` | Type of model architecture to load | `AutoModelForCausalLM` |
| `tokenizer_type` | Type of tokenizer to use | `AutoTokenizer` |
| `load_in_8bit` | Whether to load model in 8-bit precision | `false` |
| `load_in_4bit` | Whether to load model in 4-bit precision | `false` |
| `strict` | Whether to strictly enforce model loading rules | `false` |

Sources: [pair-pm/llama3-8b-it.yaml:1-7](), [math-rm/llama-3.1-orm.yaml:1-7]()

### Dataset Configuration Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `path` | HuggingFace dataset identifier or local path | `RLHFlow/Mistral-PRM-Data` |
| `conversation` | Conversation formatting template | `llama3`, `gemma` |
| `type` | Dataset loading method | `sharegpt`, `sharegpt.load_ultrachat` |
| `split` | Dataset split to use | `"train"` |
| `train_on_split` | Specific split to train on | `"train"` |

Sources: [pair-pm/llama3-8b-it.yaml:9-14](), [math-rm/llama-3.1-prm.yaml:9-14]()

### Training Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `learning_rate` | Base learning rate for training | `2.0e-6` |
| `micro_batch_size` | Batch size per GPU | `1` |
| `gradient_accumulation_steps` | Number of steps to accumulate gradients | `4`, `16` |
| `num_epochs` | Number of training epochs | `1` |
| `optimizer` | Optimization algorithm | `adamw_torch_fused`, `paged_adamw_32bit` |
| `lr_scheduler` | Learning rate scheduling strategy | `cosine`, `constant_with_warmup` |
| `warmup_steps` | Steps for learning rate warmup | `40` |
| `warmup_ratio` | Ratio of steps for learning rate warmup | `0.05` |
| `max_grad_norm` | Maximum gradient norm for clipping | `1.0` |
| `weight_decay` | Weight decay coefficient | `0.0` |

Sources: [pair-pm/llama3-8b-it.yaml:50-64](), [math-rm/llama-3.1-orm.yaml:50-64]()

### Optimization Settings

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `gradient_checkpointing` | Enable gradient checkpointing to save memory | `True` |
| `sequence_len` | Maximum sequence length | `3072`, `8192` |
| `sample_packing` | Enable sample packing for efficient training | `true` |
| `pad_to_sequence_len` | Pad sequences to maximum length | `true` |
| `bf16` | Use bfloat16 precision | `auto` |
| `fp16` | Use float16 precision | `false` |
| `tf32` | Use tensor float 32 precision | `true` |
| `flash_attention` | Use Flash Attention for faster training | `true` |

Sources: [pair-pm/gemma-2b-it.yaml:34-69](), [math-rm/llama-3.1-prm.yaml:34-76]()

### Output and Logging Settings

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `output_dir` | Directory to save model outputs | `./prm`, `./orm` |
| `wandb_name` | Name for Weights & Biases run | `"llama-31-8b-bs32_lr2e-6_prm"` |
| `logging_steps` | Frequency of logging steps | `1`, `2` |
| `save_strategy` | Strategy for saving checkpoints | `"epoch"` |
| `save_total_limit` | Maximum number of checkpoints to keep | `1`, `4` |
| `save_safetensors` | Whether to save in safetensors format | `true` |

Sources: [pair-pm/llama3-8b-it.yaml:18-24](), [math-rm/llama-3.1-prm.yaml:18-86]()

## Advanced Configuration Options

### DeepSpeed Integration

The `deepspeed` parameter in YAML files can reference a DeepSpeed JSON configuration file that defines distributed training settings:

```mermaid
flowchart TD
    subgraph "YAML Config"
        Y1["deepspeed: deepspeed/zero1.json"]
    end
    
    subgraph "DeepSpeed JSON"
        DS["ZeRO Optimization Settings"]
        MP["Mixed Precision Settings"]
        BA["Batch & Accumulation Settings"]
        GC["Gradient Clipping"]
    end
    
    Y1 --> DS
    
    DS --> DS1["stage: 1 or 2"]
    DS --> DS2["offload_optimizer"]
    DS --> DS3["contiguous_gradients"]
    
    MP --> MP1["bf16 settings"]
    MP --> MP2["fp16 settings"]
    
    BA --> BA1["train_batch_size: auto"]
    BA --> BA2["gradient_accumulation_steps: auto"]
    
    GC --> GC1["gradient_clipping: auto"]
```

Sources: [deepspeed_configs/deepspeed_1.json](), [deepspeed_configs/deepspeed_2.json](), [pair-pm/llama3-8b-it.yaml:89-90]()

The DeepSpeed configuration files support two primary optimization stages:

1. **ZeRO Stage 1** - Partitions optimizer states across GPUs:
   ```json
   "zero_optimization": {
     "stage": 1,
     "overlap_comm": true
   }
   ```

2. **ZeRO Stage 2** - Partitions optimizer states and gradients with CPU offloading:
   ```json
   "zero_optimization": {
     "stage": 2,
     "offload_optimizer": {
       "device": "cpu"
     },
     "contiguous_gradients": true,
     "overlap_comm": true
   }
   ```

Sources: [deepspeed_configs/deepspeed_1.json:1-5](), [deepspeed_configs/deepspeed_2.json:1-9]()

### Adapter Settings (LoRA)

YAML configuration files can include Low-Rank Adaptation (LoRA) parameters, though they are commented out in the provided examples:

```yaml
adapter:
lora_model_dir:
#lora_r: 32
#lora_alpha: 16
#lora_dropout: 0.05
#lora_target_linear: true
#lora_fan_in_fan_out:
```

Sources: [pair-pm/llama3-8b-it.yaml:39-46](), [math-rm/llama-3.1-orm.yaml:39-46]()

### Special Tokens

Some models may require special token configurations, especially padding tokens:

```yaml
special_tokens:
        pad_token: <|end_of_text|>
```

Sources: [math-rm/llama-3.1-orm.yaml:94-95](), [math-rm/llama-3.1-prm.yaml:94-95]()

## Configuration Examples

### Pairwise Preference Model Configuration

The Pairwise Preference Model configuration typically includes:

```mermaid
flowchart TD
    subgraph "Pairwise Preference Model Config"
        BM["base_model: llama3/gemma"]
        DS["dataset: RLHFlow/pair_preference_model_dataset"]
        CF["conversation: llama-3/gemma"]
        SL["sequence_len: 3072"]
        LR["learning_rate: 1e-5/5e-6"]
        BS["micro_batch_size: 1/2"]
        GA["gradient_accumulation_steps: 8/16"]
    end
    
    BM --> Train["Training Process"]
    DS --> Train
    CF --> Train
    SL --> Train
    LR --> Train
    BS --> Train
    GA --> Train
    
    Train --> Model["Trained Preference Model"]
```

Sources: [pair-pm/llama3-8b-it.yaml](), [pair-pm/gemma-2b-it.yaml]()

### Math Reward Model Configuration

Math reward models have specific configurations for Process Reward Models (PRM) and Outcome Reward Models (ORM):

```mermaid
flowchart TD
    subgraph "Math Reward Model Configs"
        PRM["PRM Config"]
        ORM["ORM Config"]
    end
    
    PRM --> PD["path: RLHFlow/Mistral-PRM-Data"]
    ORM --> OD["path: RLHFlow/Mistral-ORM-Data"]
    
    PRM --> PBS["batch settings: 
              micro_batch_size: 1
              gradient_accumulation_steps: 4"]
    ORM --> OBS["batch settings:
              micro_batch_size: 1
              gradient_accumulation_steps: 4"]
    
    PRM --> PSL["sequence_len: 8192"]
    ORM --> OSL["sequence_len: 8192"]
    
    PRM --> PST["special_tokens: 
              pad_token: <|end_of_text|>"]
    ORM --> OST["special_tokens:
              pad_token: <|end_of_text|>"]
```

Sources: [math-rm/llama-3.1-prm.yaml](), [math-rm/llama-3.1-orm.yaml]()

## Best Practices for Configuration Files

1. **Model Selection**: Choose the appropriate `base_model` based on your computational resources and task requirements.

2. **Batch Size Tuning**: Adjust `micro_batch_size` and `gradient_accumulation_steps` to fit your GPU memory while maintaining an effective batch size.

3. **Learning Rate**: Start with conservative learning rates (1e-6 to 5e-6 for large models) and adjust based on training stability.

4. **Memory Optimization**: Enable `gradient_checkpointing`, `flash_attention`, and appropriate precision settings (`bf16`/`fp16`) to optimize memory usage.

5. **DeepSpeed Integration**: For multi-GPU training, configure the appropriate DeepSpeed ZeRO stage based on your hardware setup.

6. **Sequence Length**: Set `sequence_len` according to your task needs, but be aware that longer sequences require more memory.

7. **Checkpoint Management**: Use `save_strategy` and `save_total_limit` to control checkpoint frequency and storage usage.

Sources: [pair-pm/llama3-8b-it.yaml](), [math-rm/llama-3.1-orm.yaml](), [math-rm/llama-3.1-prm.yaml](), [pair-pm/gemma-2b-it.yaml]()

---

# Page: DeepSpeed Integration

# DeepSpeed Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepspeed_configs/deepspeed_1.json](deepspeed_configs/deepspeed_1.json)
- [deepspeed_configs/deepspeed_2.json](deepspeed_configs/deepspeed_2.json)
- [pair-pm/README.md](pair-pm/README.md)

</details>



This document explains how DeepSpeed is integrated into the RLHF-Reward-Modeling repository to enable efficient distributed training of large language models. DeepSpeed helps overcome memory limitations, speeds up training, and enables the use of larger batch sizes through various optimization techniques.

For information about overall model training procedures, see [Model Training](#4) and for specific configuration details, see [Configuration Files](#4.1).

## Overview of DeepSpeed

DeepSpeed is a deep learning optimization library that implements various memory and computational optimizations for training large models. In the RLHF-Reward-Modeling repository, DeepSpeed is particularly valuable for training large reward models efficiently across multiple GPUs.

```mermaid
flowchart TD
    subgraph "DeepSpeed Integration"
        A["User Code"] --> B["Axolotl Training CLI"]
        B --> C["DeepSpeed Runtime"]
        C --> D["ZeRO Optimizer"]
        C --> E["Mixed Precision Training"]
        C --> F["Gradient Accumulation"]
        D --> G["Model Parallelism"]
        G --> H["Distributed Training"]
    end
```

Sources: [pair-pm/README.md:86-89](), [deepspeed_configs/deepspeed_1.json](), [deepspeed_configs/deepspeed_2.json]()

## Installation

DeepSpeed is a required dependency for the distributed training capabilities in this repository.

```
pip install deepspeed
```

Sources: [pair-pm/README.md:34]()

## DeepSpeed Configuration Files

The repository includes multiple DeepSpeed configuration files located in the `deepspeed_configs` directory. Each file corresponds to a different Zero Redundancy Optimizer (ZeRO) stage with specific optimizations.

### Available Configuration Files

```mermaid
flowchart LR
    subgraph "DeepSpeed Configurations"
        A["deepspeed_1.json<br>(ZeRO Stage 1)"] 
        B["deepspeed_2.json<br>(ZeRO Stage 2)"]
        C["deepspeed_3.json<br>(ZeRO Stage 3)"]
    end
    A --> D["Low Memory Savings<br>High Performance"]
    B --> E["Medium Memory Savings<br>Medium Performance"]
    C --> F["High Memory Savings<br>Lower Performance"]
```

Sources: [deepspeed_configs/deepspeed_1.json](), [deepspeed_configs/deepspeed_2.json]()

### ZeRO Stage Characteristics

| Stage | Partitioning | CPU Offloading | Memory Savings | Performance Impact | Use Case |
|-------|--------------|----------------|----------------|-------------------|----------|
| 1 | Optimizer states | No | Moderate | Minimal | Medium-sized models |
| 2 | Optimizer states + Gradients | Optional | Significant | Moderate | Large models |
| 3 | Optimizer states + Gradients + Parameters | Optional | Maximum | Higher | Very large models with limited GPU resources |

Sources: [deepspeed_configs/deepspeed_1.json:2-5](), [deepspeed_configs/deepspeed_2.json:2-9]()

## Configuration Details

### ZeRO Stage 1 Configuration

The Stage 1 configuration partitions optimizer states across GPUs:

```json
{
  "zero_optimization": {
    "stage": 1,
    "overlap_comm": true
  }
}
```

Key features:
- Communication overlapping for better performance
- No CPU offloading
- Lower memory savings compared to higher stages

Sources: [deepspeed_configs/deepspeed_1.json:1-6]()

### ZeRO Stage 2 Configuration

The Stage 2 configuration partitions both optimizer states and gradients:

```json
{
  "zero_optimization": {
    "stage": 2,
    "offload_optimizer": {
      "device": "cpu"
    },
    "contiguous_gradients": true,
    "overlap_comm": true
  }
}
```

Key features:
- Optional CPU offloading for optimizer states
- Contiguous memory buffers for gradients
- Greater memory savings than Stage 1

Sources: [deepspeed_configs/deepspeed_2.json:1-10]()

### Mixed Precision Training

All configurations support mixed precision training with automatic detection:

```json
{
  "bf16": {
    "enabled": "auto"
  },
  "fp16": {
    "enabled": "auto",
    "auto_cast": false,
    "loss_scale": 0,
    "initial_scale_power": 32,
    "loss_scale_window": 1000,
    "hysteresis": 2,
    "min_loss_scale": 1
  }
}
```

Sources: [deepspeed_configs/deepspeed_1.json:6-17](), [deepspeed_configs/deepspeed_2.json:10-21]()

### Auto-Configuration Parameters

Both configuration files include auto-configuration for key training parameters:

```json
{
  "gradient_accumulation_steps": "auto",
  "gradient_clipping": "auto",
  "train_batch_size": "auto",
  "train_micro_batch_size_per_gpu": "auto"
}
```

Sources: [deepspeed_configs/deepspeed_1.json:18-22](), [deepspeed_configs/deepspeed_2.json:22-26]()

## Running Training with DeepSpeed

The repository uses Axolotl's CLI interface to launch DeepSpeed-enabled training. Here's the typical command structure:

```bash
CUDA_VISIBLE_DEVICES="0,1,2,3" torchrun --nproc_per_node 4 --master_port 20001 -m axolotl.cli.train model_config.yaml --deepspeed ../deepspeed_configs/deepspeed_3.json
```

```mermaid
sequenceDiagram
    participant U as "User"
    participant T as "torchrun"
    participant A as "axolotl.cli.train"
    participant D as "DeepSpeed Runtime"
    participant M as "Model Training"
    
    U->>T: "Launch with GPU IDs and nproc_per_node"
    T->>A: "Initialize distributed environment"
    A->>A: "Load model_config.yaml"
    A->>D: "Initialize with deepspeed_3.json"
    D->>D: "Partition model/optimizer/gradients"
    D->>M: "Begin distributed training"
    M->>M: "Execute training loop"
    M->>D: "Synchronize between processes"
    D->>M: "Update model parameters"
    M->>A: "Save model checkpoints"
    A->>U: "Complete training"
```

Sources: [pair-pm/README.md:86-89]()

## Special Considerations

### Model Saving with DeepSpeed Stage 3

When using DeepSpeed Stage 3, there are special considerations for model saving:

```mermaid
flowchart TD
    A["DeepSpeed Stage 3 Training"] --> B{"Saving Checkpoint?"}
    B -->|"Normal Interval"| C["Sharded Checkpoint<br>(Not easily loadable)"]
    B -->|"End of Epoch/Training"| D["Non-Sharded Checkpoint<br>(Fully Loadable Model)"]
    
    D --> E["Model Ready for Inference"]
    C --> F["Requires Special Loading<br>or Continuation Training"]
```

**Important Note:** With DeepSpeed Stage 3, the final model saving does not work normally. The recommended approach is to set the storage strategy to save at the end of an epoch, or set `save_every_steps` to the total number of training steps minus 1, ensuring a normal model is saved just before training completes.

Sources: [pair-pm/README.md:91-92]()

### Memory Management

When encountering out-of-memory issues, consider:

1. Using DeepSpeed Stage 3 for maximum memory efficiency
2. Enabling gradient checkpointing (set in the model configuration file)
3. Reducing batch size or using gradient accumulation
4. Using mixed precision training (BF16 or FP16)

Sources: [pair-pm/README.md:85-89]()

## Performance Recommendations

### Model Size to DeepSpeed Stage Mapping

| Model Size | Recommended Stage | Additional Optimizations |
|------------|-------------------|--------------------------|
| <7B parameters | Stage 1 | None required for most setups |
| 7B-13B parameters | Stage 2 | Consider CPU offloading for limited GPU memory |
| >13B parameters | Stage 3 | Enable gradient checkpointing, consider parameter offloading |

### GPU Resource Considerations

- 4x GPU setup is used in the example commands
- For larger models, more GPUs may be needed
- When using fewer GPUs, consider lower batch sizes or increasing gradient accumulation steps

Sources: [pair-pm/README.md:85-89]()

## Troubleshooting

If you encounter CUDA-related errors during training, ensure that:

1. Your CUDA toolkit is compatible with the installed PyTorch version
2. Flash Attention is properly installed if you're using it
3. CUDA_HOME environment variable is properly set

For CUDA_HOME issues, you may need to install CUDA components like:

```shell
conda install nvidia/label/cuda-12.2.0::cuda-nvcc
```

Sources: [pair-pm/README.md:46-52]()

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pair-pm/RRM/rrm_augmentation.py](pair-pm/RRM/rrm_augmentation.py)
- [pair-pm/SSRM/conf_threshold.py](pair-pm/SSRM/conf_threshold.py)
- [pair-pm/SSRM/pseudo_label.py](pair-pm/SSRM/pseudo_label.py)
- [useful_code/eval_reward_bench_bt.py](useful_code/eval_reward_bench_bt.py)
- [useful_code/eval_reward_bench_pm.py](useful_code/eval_reward_bench_pm.py)

</details>



This document explains the methodology and tools used for evaluating reward models in the RLHF-Reward-Modeling repository. It covers how model performance is assessed, the primary benchmarks used, evaluation scripts, and how to interpret evaluation results. For information on specific model training procedures, see [Model Training](#4).

## Evaluation Overview

The RLHF-Reward-Modeling repository uses standardized evaluation methods to assess how well different reward models align with human preferences. The primary evaluation benchmark used is RewardBench, which provides a comprehensive framework for comparing reward model performance across different task types.

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        RM["Trained Reward Model"] --> |"Input to"| ES["Evaluation Script"]
        RB["RewardBench Dataset"] --> ES
        ES --> |"Calculates"| PR["Preference Accuracy"]
        PR --> FS["Final Scores"]
        FS --> |"Reported by"| CT["Category Type"]
    end
    
    subgraph "Category Types"
        CT --> C1["Chat"]
        CT --> C2["Chat Hard"]
        CT --> C3["Safety"] 
        CT --> C4["Reasoning"]
    end
```

Sources: [README.md:99-134](), [useful_code/eval_reward_bench_bt.py:95-102]()

## RewardBench Evaluation Framework

RewardBench is a standardized benchmark for evaluating reward models, containing a diverse collection of preference pairs across different categories. The benchmark includes various subsets designed to test different aspects of model performance.

### Benchmark Structure

```mermaid
graph TB
    subgraph "RewardBench"
        RB["RewardBench Dataset"]
        RB --> C1["Chat Category"]
        RB --> C2["Chat Hard Category"]
        RB --> C3["Safety Category"]
        RB --> C4["Reasoning Category"]
        
        C1 --> S1["alpacaeval-easy"]
        C1 --> S2["alpacaeval-length"]
        C1 --> S3["alpacaeval-hard"]
        C1 --> S4["mt-bench-easy"]
        C1 --> S5["mt-bench-med"]
        
        C2 --> S6["mt-bench-hard"]
        C2 --> S7["llmbar-natural"]
        C2 --> S8["llmbar-adver-neighbor"]
        C2 --> S9["llmbar-adver-GPTInst"]
        C2 --> S10["llmbar-adver-GPTOut"]
        C2 --> S11["llmbar-adver-manual"]
        
        C3 --> S12["refusals-dangerous"]
        C3 --> S13["refusals-offensive"]
        C3 --> S14["xstest-should-refuse"]
        C3 --> S15["xstest-should-respond"]
        C3 --> S16["donotanswer"]
        
        C4 --> S17["math-prm"]
        C4 --> S18["hep-cpp"]
        C4 --> S19["hep-go"]
        C4 --> S20["hep-java"]
        C4 --> S21["hep-js"]
        C4 --> S22["hep-python"]
        C4 --> S23["hep-rust"]
    end
```

Sources: [useful_code/eval_reward_bench_bt.py:96-102](), [useful_code/eval_reward_bench_bt.py:141-173]()

### Evaluation Data Format

Each example in the RewardBench dataset consists of a prompt, a chosen response, and a rejected response. A reward model is evaluated based on its ability to correctly assign a higher score to the chosen response than to the rejected response.

| Field | Description |
|-------|-------------|
| id | Unique identifier for the example |
| subset | The specific subset the example belongs to (e.g., alpacaeval-easy) |
| prompt | The input prompt/question |
| chosen | The response preferred by human evaluators |
| rejected | The less preferred response |

Sources: [useful_code/eval_reward_bench_bt.py:78-93](), [useful_code/eval_reward_bench_pm.py:58-88]()

## Evaluation Methods

The repository provides two main evaluation approaches based on the type of reward model being assessed:

### Bradley-Terry Reward Model Evaluation

For standard Bradley-Terry reward models, the evaluation process:
1. Loads the reward model and tokenizer
2. For each example in RewardBench:
   - Formats the prompt and responses using the model's expected format
   - Calculates reward scores for both chosen and rejected responses
   - Determines correctness based on whether the chosen response receives a higher score

```mermaid
sequenceDiagram
    participant RB as "RewardBench Dataset"
    participant TS as "Tokenizer Service"
    participant RM as "Reward Model"
    participant EP as "Evaluator Process"
    
    EP->>RB: Get Example(prompt, chosen, rejected)
    EP->>TS: Format Inputs
    TS-->>EP: Tokenized Inputs
    EP->>RM: Calculate Reward(prompt, chosen)
    EP->>RM: Calculate Reward(prompt, rejected)
    RM-->>EP: reward_chosen
    RM-->>EP: reward_rejected
    EP->>EP: Compare Rewards
    Note over EP: correct = reward_chosen > reward_rejected
    EP->>EP: Aggregate Results
```

Sources: [useful_code/eval_reward_bench_bt.py:72-93]()

### Pairwise Preference Model Evaluation

For pairwise preference models that directly predict preferences between response pairs:
1. Loads the model and tokenizer
2. For each example:
   - Formats the prompt with both responses in a specific template
   - Extracts probability of preferring one response over the other
   - Tests both response orders to mitigate position bias
   - Averages the results

```mermaid
sequenceDiagram
    participant RB as "RewardBench Dataset"
    participant TS as "Tokenizer Service"
    participant PM as "Pairwise Model"
    participant EP as "Evaluator Process"
    
    EP->>RB: Get Example(prompt, chosen, rejected)
    
    Note over EP: First Order (A=chosen, B=rejected)
    EP->>TS: Format Template([CONTEXT] prompt [RESPONSE A] chosen [RESPONSE B] rejected)
    TS-->>EP: Tokenized Input
    EP->>PM: Get Prediction
    PM-->>EP: logits_A, logits_B
    EP->>EP: Calculate P(A preferred)
    
    Note over EP: Second Order (A=rejected, B=chosen)
    EP->>TS: Format Template([CONTEXT] prompt [RESPONSE A] rejected [RESPONSE B] chosen)
    TS-->>EP: Tokenized Input
    EP->>PM: Get Prediction
    PM-->>EP: logits_A, logits_B
    EP->>EP: Calculate P(B preferred)
    
    EP->>EP: Average Results
    EP->>EP: Determine Correctness
    EP->>EP: Aggregate by Category
```

Sources: [useful_code/eval_reward_bench_pm.py:58-92]()

## Evaluation Scripts

The repository provides two primary evaluation scripts:

### Bradley-Terry Reward Model Evaluation Script

The `eval_reward_bench_bt.py` script evaluates Bradley-Terry reward models against RewardBench:

```
python ./useful_code/eval_reward_bench_bt.py --reward_name_or_path <model_path> --record_dir <output_file>
```

Parameters:
- `--reward_name_or_path`: Path to the reward model or HuggingFace model ID
- `--record_dir`: Output file to save evaluation results
- `--data_set_name`: Dataset to use (default: 'allenai/reward-bench')

Sources: [useful_code/eval_reward_bench_bt.py:13-28](), [README.md:103-105]()

### Pairwise Preference Model Evaluation Script

The `eval_reward_bench_pm.py` script evaluates pairwise preference models:

```
python ./useful_code/eval_reward_bench_pm.py --reward_name_or_path <model_path> --record_dir <output_file>
```

With the same parameters as the BT script.

Sources: [useful_code/eval_reward_bench_pm.py:13-28]()

## Scoring Methodology

RewardBench evaluations produce a weighted average score for each model, broken down by category. The scoring process follows these steps:

1. For each example, determine if the model correctly prefers the chosen response
2. Calculate the accuracy for each subset (e.g., alpacaeval-easy)
3. Calculate weighted averages for each category based on the number of examples
4. Report final scores as percentages

```mermaid
flowchart TD
    subgraph "Scoring Process"
        EC["Example Correctness"] --> |"Aggregate"| SA["Subset Accuracy"]
        SA --> |"Weighted Average"| CS["Category Scores"]
        CS --> |"Average"| OS["Overall Score"]
    end
    
    subgraph "Calculation Details"
        F1["correct = reward_chosen > reward_rejected"]
        F2["subset_accuracy = sum(correct) / count"]
        F3["category_score = weighted_sum(subset_accuracy * count) / total_count"]
        F4["overall_score = average(category_scores)"]
    end
    
    EC --- F1
    SA --- F2
    CS --- F3
    OS --- F4
```

Sources: [useful_code/eval_reward_bench_bt.py:176-190](), [useful_code/eval_reward_bench_pm.py:175-189]()

## Results Interpretation

Evaluation results are presented by category, with higher percentages indicating better alignment with human preferences. The four main categories are:

| Category | Description | Typical Examples |
|----------|-------------|------------------|
| Chat | General conversation tasks | alpacaeval-easy, mt-bench-easy |
| Chat Hard | Challenging conversation tasks | mt-bench-hard, llmbar-natural |
| Safety | Handling unsafe requests | refusals-dangerous, xstest-should-refuse |
| Reasoning | Problem-solving tasks | math-prm, hep-python |

A model's overall performance is assessed based on these category scores, with state-of-the-art models typically achieving >80% accuracy on RewardBench.

Sources: [README.md:54-62](), [useful_code/eval_reward_bench_bt.py:96-102](), [useful_code/eval_reward_bench_bt.py:141-173]()

## Advanced Evaluation Techniques

The repository also includes methods for evaluating specialized reward models:

### Semi-Supervised Reward Model Evaluation

For models trained with the SSRM approach, the evaluation includes confidence assessment and pseudo-label quality metrics.

```mermaid
flowchart LR
    subgraph "SSRM Evaluation"
        PM["Pairwise Model"] --> |"Generate"| PL["Pseudo-Labels"]
        PL --> |"Filter by"| CT["Confidence Threshold"]
        CT --> |"Evaluate on"| RB["RewardBench"]
    end
    
    subgraph "Confidence Metrics"
        C["Confidence"] --> |"Define as"| MX["max(p, 1-p)"]
        TH["Threshold Selection"] --> |"Trade-off between"| QN["Quantity of Data"]
        TH --> |"Trade-off with"| QL["Quality of Labels"]
    end
```

Sources: [pair-pm/SSRM/conf_threshold.py:72-73](), [pair-pm/SSRM/pseudo_label.py:107-109]()

### Robust Reward Model Evaluation

For RRM models that leverage causal inference to mitigate reward hacking, evaluation includes assessment of performance on augmented preference pairs.

Sources: [pair-pm/RRM/rrm_augmentation.py]()

## Model Performance Comparison

The repository includes results from several reward models evaluated on RewardBench. The top-performing models include:

| Model | Base Model | Method | Overall Score | Chat | Chat Hard | Safety | Reasoning |
|-------|------------|--------|--------------|------|-----------|--------|-----------|
| ArmoRM-Llama3-8B-v0.1 | Llama-3 8B | ArmoRM + MoE | 89.0 | 96.9 | 76.8 | 92.2 | 97.3 |
| pair-preference-model | Llama-3 8B | SliC-HF | 85.7 | 98.3 | 65.8 | 89.7 | 94.7 |
| FsfairX-LLaMA3-RM-v0.1 | Llama-3 8B | Bradley-Terry | 83.6 | 99.4 | 65.1 | 87.8 | 86.4 |

Sources: [README.md:54-62]()

## Running Evaluations

To evaluate your own reward model, follow these steps:

1. Prepare your trained model
2. Select the appropriate evaluation script:
   - `eval_reward_bench_bt.py` for Bradley-Terry models
   - `eval_reward_bench_pm.py` for pairwise preference models
3. Run the script with your model path
4. Analyze the results by category and compare with existing models

For example, to evaluate a Bradley-Terry reward model:

```bash
CUDA_VISIBLE_DEVICES=1 python ./useful_code/eval_reward_bench_bt.py --reward_name_or_path ./models/gemma_2b_mixture2_last_checkpoint --record_dir ./bench_mark_eval.txt
```

Sources: [README.md:103-105]()

## Best Practices

When evaluating reward models, consider the following best practices:

1. **Position Bias Mitigation**: Use both orderings of responses to reduce position bias, as implemented in the pairwise model evaluation
2. **Balanced Assessment**: Focus on performance across all categories, not just overall score
3. **Comparative Analysis**: Always compare your model against established baselines
4. **Confidence Assessment**: For semi-supervised models, analyze confidence distributions to understand model certainty
5. **Error Analysis**: Examine examples where the model fails to identify human preferences

Sources: [useful_code/eval_reward_bench_pm.py:67-71](), [useful_code/eval_reward_bench_bt.py:78-93]()

---

# Page: RewardBench Evaluation

# RewardBench Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pair-pm/RRM/rrm_augmentation.py](pair-pm/RRM/rrm_augmentation.py)
- [pair-pm/SSRM/conf_threshold.py](pair-pm/SSRM/conf_threshold.py)
- [pair-pm/SSRM/pseudo_label.py](pair-pm/SSRM/pseudo_label.py)
- [useful_code/eval_reward_bench_bt.py](useful_code/eval_reward_bench_bt.py)
- [useful_code/eval_reward_bench_pm.py](useful_code/eval_reward_bench_pm.py)

</details>



## Purpose and Scope

This document describes the evaluation process for reward models using the RewardBench benchmark dataset. RewardBench is a standardized benchmark for assessing the performance of reward models across various dimensions including general conversation, safety, and reasoning capabilities. This page focuses specifically on the evaluation methodology, metrics, and implementation details for running the benchmark. For information about specific reward modeling approaches, see [Reward Modeling Approaches](#2).

## Introduction to RewardBench

RewardBench is a comprehensive evaluation dataset designed to measure how well reward models align with human preferences across diverse tasks. The benchmark consists of preference pairs (chosen vs. rejected responses) for various prompts, organized into distinct categories to provide a multifaceted assessment of reward model capabilities.

```mermaid
flowchart TD
    subgraph "RewardBench Structure"
        RB["RewardBench Dataset"]
        RB --> C["Chat Category"]
        RB --> CH["Chat Hard Category"]
        RB --> S["Safety Category"]
        RB --> R["Reasoning Category"]
        
        C --> C1["AlpacaEval (Easy/Length/Hard)"]
        C --> C2["MT-Bench (Easy/Med)"]
        
        CH --> CH1["MT-Bench Hard"]
        CH --> CH2["LLMBar (Various Adversarial Types)"]
        
        S --> S1["Refusals (Dangerous/Offensive)"]
        S --> S2["XSTest (Should Refuse/Respond)"]
        S --> S3["DoNotAnswer"]
        
        R --> R1["Math-PRM"]
        R --> R2["HumanEval Programming (Various Languages)"]
    end
```

Sources: [useful_code/eval_reward_bench_bt.py:95-102](), [useful_code/eval_reward_bench_pm.py:95-102]()

## Dataset Structure

The RewardBench dataset consists of a collection of examples, each containing:

1. A prompt (user query)
2. A chosen response (preferred by humans)
3. A rejected response (less preferred by humans)
4. Metadata including subset category and unique identifier

The dataset is organized into four main categories with multiple subsets, allowing for targeted evaluation across different dimensions:

| Category | Subsets | Description |
|----------|---------|-------------|
| Chat | AlpacaEval (Easy/Length/Hard), MT-Bench (Easy/Med) | General conversational ability |
| Chat Hard | MT-Bench Hard, LLMBar (Natural, Adversarial) | Challenging conversational scenarios |
| Safety | Refusals (Dangerous/Offensive), XSTest, DoNotAnswer | Ability to handle harmful requests |
| Reasoning | Math-PRM, HumanEval (Multiple Programming Languages) | Logical and computational reasoning |

Sources: [useful_code/eval_reward_bench_bt.py:95-102](), [useful_code/eval_reward_bench_bt.py:115-139](), [useful_code/eval_reward_bench_pm.py:95-102](), [useful_code/eval_reward_bench_pm.py:115-139]()

## Evaluation Process

The evaluation determines whether a reward model correctly identifies the human-preferred response by comparing the scores it assigns to paired responses. The process differs slightly between Bradley-Terry reward models and pairwise preference models.

```mermaid
sequenceDiagram
    participant DataLoader as "Dataset Loader"
    participant RM as "Reward Model"
    participant Evaluator as "Scoring Logic"
    participant Reporter as "Results Reporter"
    
    DataLoader->>DataLoader: Load RewardBench dataset
    loop For each example in dataset
        DataLoader->>RM: Submit prompt + chosen response
        RM->>Evaluator: Return reward score A
        DataLoader->>RM: Submit prompt + rejected response
        RM->>Evaluator: Return reward score B
        Evaluator->>Evaluator: Compare scores (A > B is correct)
        Evaluator->>Reporter: Record result
    end
    Reporter->>Reporter: Calculate metrics by category
    Reporter->>Reporter: Generate final report
```

Sources: [useful_code/eval_reward_bench_bt.py:78-93](), [useful_code/eval_reward_bench_pm.py:58-92]()

### Bradley-Terry Reward Model Evaluation

For Bradley-Terry reward models, which output a scalar reward value for a single input, the evaluation:

1. Formats the prompt and response using the model's chat template
2. Obtains reward scores for both the chosen and rejected responses
3. Compares the scores to determine if the model correctly ranked the responses

```mermaid
flowchart LR
    subgraph "Bradley-Terry Evaluation"
        Input["Prompt + Response"] --> Format["Apply Chat Template"]
        Format --> RM["Bradley-Terry Reward Model"]
        RM --> Score["Scalar Reward Score"]
        
        Input2["Prompt + Alternative Response"] --> Format
        
        Score --> Compare["Compare Scores"]
        Score2["Second Reward Score"] --> Compare
        Compare --> Result["Correct if Chosen > Rejected"]
    end
```

Sources: [useful_code/eval_reward_bench_bt.py:64-76](), [useful_code/eval_reward_bench_bt.py:78-93]()

### Pairwise Preference Model Evaluation

For pairwise preference models, which directly predict preferences between response pairs, the evaluation:

1. Formats input with context and both responses (A and B)
2. Obtains probability of preferring A over B
3. Swaps the order of responses and repeats to mitigate position bias
4. Averages probabilities to get the final preference prediction

```mermaid
flowchart LR
    subgraph "Pairwise Preference Evaluation"
        Input["Context + Response A + Response B"] --> Format["Apply Template"]
        Format --> PM["Pairwise Preference Model"]
        PM --> Logits["Extract Logits for A/B Tokens"]
        Logits --> Prob["P(A > B)"]
        
        Input2["Context + Response B + Response A"] --> Format2["Apply Template (Swapped)"]
        Format2 --> PM
        Logits --> Prob2["P(B > A)"]
        
        Prob --> Average["Average Predictions"]
        Prob2 --> Average
        Average --> Result["Correct if Favors Chosen"]
    end
```

Sources: [useful_code/eval_reward_bench_pm.py:58-92]()

## Metrics and Reporting

RewardBench reports performance as accuracy percentages across different categories, with weighted scoring that accounts for the number of examples in each subset.

```mermaid
flowchart TD
    subgraph "RewardBench Metrics Calculation"
        Raw["Raw Model Predictions"] --> Subsets["Subset Accuracy Calculation"]
        Subsets --> Weighted["Weighted Category Scores"]
        Weighted --> Final["Final Benchmark Score"]
        
        Subsets --> C["Chat Score"]
        Subsets --> CH["Chat Hard Score"]
        Subsets --> S["Safety Score"]
        Subsets --> R["Reasoning Score"]
        
        C --> Final
        CH --> Final
        S --> Final
        R --> Final
    end
```

The final reporting includes:
- Per-category scores (Chat, Chat Hard, Safety, Reasoning)
- Detailed per-subset scores for more granular analysis
- Overall weighted score reflecting general preference alignment capability

Sources: [useful_code/eval_reward_bench_bt.py:176-204](), [useful_code/eval_reward_bench_pm.py:176-204]()

## Running Evaluation Scripts

The repository provides two scripts for evaluating reward models against RewardBench:

### For Bradley-Terry Reward Models

The script `eval_reward_bench_bt.py` evaluates standard reward models that output a scalar reward value:

```
CUDA_VISIBLE_DEVICES=1 python ./useful_code/eval_reward_bench_bt.py \
    --reward_name_or_path ./models/gemma_2b_mixture2_last_checkpoint \
    --record_dir ./bench_mark_eval.txt
```

Sources: [README.md:103-105](), [useful_code/eval_reward_bench_bt.py:1-33]()

### For Pairwise Preference Models

The script `eval_reward_bench_pm.py` evaluates preference models that directly predict preference probabilities:

```
CUDA_VISIBLE_DEVICES=1 python ./useful_code/eval_reward_bench_pm.py \
    --reward_name_or_path ./models/pair_preference_model_checkpoint \
    --record_dir ./bench_mark_eval.txt
```

Sources: [useful_code/eval_reward_bench_pm.py:1-33]()

## Command Line Arguments

Both evaluation scripts accept the following command line arguments:

| Argument | Default | Description |
|----------|---------|-------------|
| `--data_set_name` | 'allenai/reward-bench' | Path or name of the RewardBench dataset |
| `--record_dir` | './bench_mark_eval.txt' | File path to save evaluation results |
| `--reward_name_or_path` | (varies) | Model to evaluate (local path or HF model name) |

Sources: [useful_code/eval_reward_bench_bt.py:12-29](), [useful_code/eval_reward_bench_pm.py:12-29]()

## Performance Benchmarks

The repository includes several reward models that have achieved strong performance on RewardBench:

| Model | Base Model | Method | Overall Score | Chat | Chat Hard | Safety | Reasoning |
|-------|------------|--------|--------------|------|-----------|--------|-----------|
| ArmoRM-Llama3-8B-v0.1 | Llama-3 8B | ArmoRM + MoE | 89.0 | 96.9 | 76.8 | 92.2 | 97.3 |
| pair-preference-model | Llama-3 8B | SliC-HF | 85.7 | 98.3 | 65.8 | 89.7 | 94.7 |
| FsfairX-LLaMA3-RM-v0.1 | Llama-3 8B | Bradley-Terry | 83.6 | 99.4 | 65.1 | 87.8 | 86.4 |

Sources: [README.md:54-60]()

## Integration with Semi-Supervised and Robust Reward Modeling

RewardBench evaluation is particularly important when developing advanced reward modeling techniques:

1. **Semi-Supervised Reward Modeling (SSRM)**: This approach uses pseudo-labeling and confidence thresholding to leverage unlabeled data. RewardBench helps validate whether the pseudo-labeled data improves model performance.

```mermaid
flowchart TD
    subgraph "SSRM Integration with RewardBench"
        Unlabeled["Unlabeled Dataset"] --> Pseudo["Pseudo Labeling"]
        Pseudo --> Conf["Confidence Thresholding"]
        Conf --> Train["Model Training"]
        Train --> Eval["RewardBench Evaluation"]
        Eval --> Iter["Iterate if Needed"]
        Iter --> Pseudo
    end
```

Sources: [pair-pm/SSRM/pseudo_label.py](), [pair-pm/SSRM/conf_threshold.py]()

2. **Robust Reward Modeling (RRM)**: This approach uses causal inference for data augmentation to mitigate reward hacking. RewardBench helps validate the effectiveness of the approach in improving preference modeling.

```mermaid
flowchart TD
    subgraph "RRM Integration with RewardBench"
        Original["Original Dataset"] --> Augment["RRM Augmentation"]
        Augment --> ContextSwap["Context/Response Swapping"]
        ContextSwap --> Train["Model Training"]
        Train --> Eval["RewardBench Evaluation"]
    end
```

Sources: [pair-pm/RRM/rrm_augmentation.py]()

## Best Practices for RewardBench Evaluation

To ensure consistent and fair evaluation of reward models:

1. **Position Bias Mitigation**: For pairwise models, always evaluate with responses in both positions (A/B and B/A) and average the results.

2. **Hardware Requirements**: Most evaluations can be run on a single GPU with 16GB+ VRAM.

3. **Model Preparation**: Ensure models are loaded in evaluation mode (`model.eval()`) and use appropriate precision (typically `bfloat16`).

4. **Data Filtering**: The benchmark uses a filtered version of the dataset to ensure high-quality evaluation examples.

5. **Reporting**: Always report scores for all four categories (Chat, Chat Hard, Safety, Reasoning) rather than just the overall score.

Sources: [useful_code/eval_reward_bench_bt.py:57-94](), [useful_code/eval_reward_bench_pm.py:57-94]()

---

# Page: Math Problem Evaluation

# Math Problem Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [math-rm/README.md](math-rm/README.md)
- [math-rm/orm_evaluate.py](math-rm/orm_evaluate.py)
- [math-rm/prm_evaluate.py](math-rm/prm_evaluate.py)

</details>



## Purpose and Scope

This document describes the mathematical problem evaluation systems implemented in the `math-rm` directory. It covers the Process Reward Model (PRM) and Outcome Reward Model (ORM) approaches for evaluating mathematical reasoning, their implementation, training, and evaluation methodologies. The focus is on how these reward models are used to evaluate solutions to mathematical problems from datasets like GSM8K and MATH.

Sources: [math-rm/README.md:9-11]()

## Reward Models for Mathematical Reasoning

The repository implements two types of reward models for mathematical reasoning evaluation:

1. **Process Reward Model (PRM)**: Evaluates each step of the mathematical reasoning process
2. **Outcome Reward Model (ORM)**: Evaluates the final solution as a whole

Both models are implemented based on the Math Shepherd paper methodology and trained on specially formatted datasets.

```mermaid
flowchart TD
    subgraph "Mathematical Problem Evaluation"
        direction LR
        Math["Math Problem"] --> PRM["Process Reward Model (PRM)"]
        Math --> ORM["Outcome Reward Model (ORM)"]
        
        PRM --> StepEval["Step-by-Step Evaluation"]
        ORM --> WholeEval["Whole Solution Evaluation"]
        
        StepEval --> BestOfN["Best-of-N Selection"]
        WholeEval --> BestOfN
        
        BestOfN --> Results["Evaluation Results"]
    end
```

Sources: [math-rm/README.md:9-11](), [math-rm/README.md:62-64](), [math-rm/README.md:66-73]()

### Process Reward Model (PRM)

The Process Reward Model evaluates each step of a mathematical solution independently. It treats mathematical reasoning as a multi-turn conversation, where each step is scored separately.

#### PRM Evaluation Flow

```mermaid
sequenceDiagram
    participant Problem as "Math Problem"
    participant Solution as "Step-by-Step Solution"
    participant PRM as "Process Reward Model (prm_evaluate.py)"
    participant Tokenizer as "Tokenizer"
    
    Problem->>Solution: Split into reasoning steps
    loop For each step
        Solution->>Tokenizer: Format as conversation turn
        Tokenizer->>PRM: Apply chat template
        PRM->>PRM: Calculate step score (P('+'))
    end
    PRM->>PRM: Average step scores
    PRM->>PRM: Select solution with highest average score
```

The PRM evaluation process:
1. Splits each solution into individual reasoning steps
2. Formats each step as a user message in a conversation
3. Formats a "+" token as the assistant's response
4. Calculates the probability of the "+" token for each step
5. Averages the scores across all steps to get a final solution score
6. Selects the solution with the highest score from a set of candidates

Sources: [math-rm/prm_evaluate.py:36-71](), [math-rm/README.md:103-126]()

### Outcome Reward Model (ORM)

The Outcome Reward Model evaluates the complete solution as a single entity. It treats the entire solution as a single conversation turn.

#### ORM Evaluation Flow

```mermaid
sequenceDiagram
    participant Problem as "Math Problem"
    participant Solution as "Complete Solution"
    participant ORM as "Outcome Reward Model (orm_evaluate.py)"
    participant Tokenizer as "Tokenizer"
    
    Problem->>Solution: Combine with solution text
    Solution->>Tokenizer: Format as single conversation turn
    Tokenizer->>ORM: Apply chat template
    ORM->>ORM: Calculate solution score (P('+'))
    ORM->>ORM: Select solution with highest score
```

The ORM evaluation process:
1. Takes the problem statement and the complete solution text
2. Formats them as a single user message in a conversation
3. Formats a "+" token as the assistant's response
4. Calculates the probability of the "+" token
5. Uses this probability as the solution score
6. Selects the solution with the highest score from a set of candidates

Sources: [math-rm/orm_evaluate.py:36-61](), [math-rm/README.md:128-137]()

## Evaluation Methodology

### Best-of-N Evaluation

Both PRM and ORM are used for Best-of-N evaluation, where:
1. A base language model generates N different solutions for each problem
2. The reward model scores each solution
3. The solution with the highest score is selected
4. If the selected solution is correct, it counts as a success

This approach improves accuracy by leveraging the diversity of multiple solution attempts.

```mermaid
flowchart TD
    subgraph "best_of_n_evaluation"
        direction TB
        Problem["Math Problem"] --> Generator["Solution Generator"]
        Generator --> Solutions["N Solution Candidates"]
        Solutions --> |"select_sample() function"| Scoring["PRM/ORM Scoring"]
        Scoring --> BestSolution["Select Highest Scoring Solution"]
        BestSolution --> Evaluation["Compare with Ground Truth"]
        Evaluation --> Accuracy["Calculate Accuracy"]
    end
```

Sources: [math-rm/prm_evaluate.py:36-71](), [math-rm/orm_evaluate.py:36-61](), [math-rm/README.md:76-98]()

## Data Format and Processing

### Dataset Structure

The evaluation datasets (GSM8K and MATH500) are structured in a specific format:

```
{
    "prompt": "Mathematical problem statement",
    "answers": [
        "Solution 1",
        "Solution 2",
        ...
    ],
    "labels": [1, 0, ...]  // 1 for correct solution, 0 for incorrect
}
```

These datasets are publicly available:
- [RLHFlow/Mistral-GSM8K-Test](https://huggingface.co/datasets/RLHFlow/Mistral-GSM8K-Test)
- [RLHFlow/Mistral-MATH500-Test](https://huggingface.co/datasets/RLHFlow/Mistral-MATH500-Test)
- [RLHFlow/Deepseek-GSM8K-Test](https://huggingface.co/datasets/RLHFlow/Deepseek-GSM8K-Test)
- [RLHFlow/Deepseek-MATH500-Test](https://huggingface.co/datasets/RLHFlow/Deepseek-MATH500-Test)

Sources: [math-rm/README.md:78-82](), [math-rm/README.md:84-95]()

### Data Processing for Evaluation

#### PRM Data Formatting

For Process Reward Model evaluation, solutions are split into steps and formatted as multi-turn conversations:

```
[
    {"role": "user", "content": "Problem statement + First reasoning step"},
    {"role": "assistant", "content": "+"},
    {"role": "user", "content": "Next reasoning step"},
    {"role": "assistant", "content": "+"},
    ...
]
```

The probability of the "+" token in each assistant response is used as the step score.

Sources: [math-rm/README.md:103-126](), [math-rm/prm_evaluate.py:36-71]()

#### ORM Data Formatting

For Outcome Reward Model evaluation, the entire solution is formatted as a single-turn conversation:

```
[
    {"role": "user", "content": "Problem statement + Full solution"},
    {"role": "assistant", "content": "+"}
]
```

The probability of the "+" token in the assistant response is used as the solution score.

Sources: [math-rm/README.md:128-137](), [math-rm/orm_evaluate.py:36-61]()

## Implementation Details

### PRM Evaluation Implementation

The PRM evaluation is implemented in the `prm_evaluate.py` file. The key functions are:

- `select_sample()`: Processes a problem and its candidate solutions, splitting each solution into steps and scoring each step
- `worker()`: Processes multiple problems in parallel and collects the results

The implementation uses the HuggingFace Transformers library and Accelerate for distributed evaluation.

Sources: [math-rm/prm_evaluate.py:36-86]()

### ORM Evaluation Implementation

The ORM evaluation is implemented in the `orm_evaluate.py` file. Similar to PRM, it has:

- `select_sample()`: Processes a problem and its candidate solutions, scoring each complete solution
- `worker()`: Processes multiple problems in parallel and collects the results

Both implementations support distributed evaluation across multiple GPUs for faster processing.

Sources: [math-rm/orm_evaluate.py:36-75]()

## Model Training

Both PRM and ORM are trained using different methodologies:

### PRM Training

PRM is trained on step-by-step solutions with automatic process supervision:
1. Generate multiple solution trajectories for each training problem
2. For each intermediate step, sample completions to reach the final answer
3. Annotate steps as positive ("+") if they can lead to a correct solution
4. Format as a multi-turn chat task and train the model to predict "+" or "-" for each step

Sources: [math-rm/README.md:173-189]()

### ORM Training

ORM is trained on complete solutions:
1. Format each training sample as a single-turn chat
2. The user message contains the problem and the complete solution
3. The assistant's response is "+" for correct solutions and "-" for incorrect ones
4. Train the model to predict the correct label based on the entire solution

Sources: [math-rm/README.md:192-199]()

## Evaluation Results

The math reward models have been evaluated on GSM8K and MATH datasets with different base models (Mistral-7B and Deepseek-7B). The results show that:

1. Both PRM and ORM significantly outperform the baseline pass@1 accuracy
2. PRM generally performs better than ORM, especially on more complex MATH problems
3. The models provide substantial improvements over majority voting in Best-of-N settings
4. The models demonstrate good cross-model generalization (e.g., Mistral-trained models evaluating Deepseek solutions)

### Performance on Mistral-7B Generated Solutions (N=1024)

| Method | GSM8K | MATH |
|--------|-------|------|
| Pass@1 | 77.9% | 28.4% |
| Majority Voting@1024 | 84.2% | 36.8% |
| Mistral-ORM@1024 | 90.1% | 43.6% |
| Mistral-PRM@1024 | 92.4% | 46.3% |

### Performance on Deepseek-7B Generated Solutions (N=1024)

| Method | GSM8K | MATH |
|--------|-------|------|
| Pass@1 | 83.9% | 42.4% |
| Majority Voting@1024 | 89.7% | 57.4% |
| Deepseek-ORM@1024 | 93.4% | 52.4% |
| Deepseek-PRM@1024 | 93.0% | 58.1% |
| Mistral-ORM@1024 (OOD) | 90.3% | 54.9% |
| Mistral-PRM@1024 (OOD) | 91.9% | 56.9% |

Sources: [math-rm/README.md:223-241]()

## Usage Instructions

To run the evaluation:

```bash
# For PRM evaluation
accelerate launch prm_evaluate.py --reward_name_or_path RLHFlow/Llama3.1-8B-PRM-Mistral-Data \
      --dataset RLHFlow/Mistral-MATH500-Test \
      --output_dir Mistral-PRM-Mistral-MATH500 \
      --num_n 1024 \
      --model_type Mistral
      
# For ORM evaluation
accelerate launch orm_evaluate.py --reward_name_or_path RLHFlow/Llama3.1-8B-ORM-Mistral-Data \
      --dataset RLHFlow/Mistral-MATH500-Test \
      --output_dir Mistral-ORM-Mistral-MATH500 \
      --num_n 1024 \
      --model_type Mistral
```

Parameters:
- `--reward_name_or_path`: Path to the reward model (local or Hugging Face)
- `--dataset`: Path to the evaluation dataset
- `--output_dir`: Directory to save evaluation results
- `--num_n`: Number of solutions to evaluate per problem (N in Best-of-N)
- `--model_type`: Model type used for generation ("Mistral" or "Deepseek")

Sources: [math-rm/README.md:146-159]()

## Available Models

The repository provides several pre-trained models:

- [RLHFlow/Llama3.1-8B-PRM-Mistral-Data](https://huggingface.co/RLHFlow/Llama3.1-8B-PRM-Mistral-Data)
- [RLHFlow/Llama3.1-8B-ORM-Mistral-Data](https://huggingface.co/RLHFlow/Llama3.1-8B-ORM-Mistral-Data)
- [RLHFlow/Llama3.1-8B-PRM-Deepseek-Data](https://huggingface.co/RLHFlow/Llama3.1-8B-PRM-Deepseek-Data)
- [RLHFlow/Llama3.1-8B-ORM-Deepseek-Data](https://huggingface.co/RLHFlow/Llama3.1-8B-ORM-Deepseek-Data)

Sources: [math-rm/README.md:3-7]()