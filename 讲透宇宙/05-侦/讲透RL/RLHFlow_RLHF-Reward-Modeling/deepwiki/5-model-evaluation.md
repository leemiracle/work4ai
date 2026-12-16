<!-- source: DeepWiki mcp.deepwiki.com · repo RLHFlow/RLHF-Reward-Modeling · page 5 Model Evaluation · fetched 2026-12-07 -->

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

