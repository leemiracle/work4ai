<!-- source: DeepWiki mcp.deepwiki.com · repo RLHFlow/RLHF-Reward-Modeling · page 3 Semi-Supervised Reward Modeling · fetched 2026-12-07 -->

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

