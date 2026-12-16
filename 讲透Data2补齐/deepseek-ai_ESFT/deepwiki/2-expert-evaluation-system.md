<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/ESFT · page 2 Expert Evaluation System · fetched 2026-11-22 -->

# Expert Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval_multigpu.py](eval_multigpu.py)
- [scripts/eval_expert.sh](scripts/eval_expert.sh)

</details>



## Purpose and Scope

The Expert Evaluation System is a core component of the ESFT (Expert-Specialized Fine-Tuning) framework that enables efficient customization of MoE (Mixture-of-Experts) language models. This system is responsible for evaluating expert performance, calculating expert relevance scores for specific tasks, and generating optimal expert configurations for fine-tuning.

This document covers the architecture, workflow, and implementation details of the Expert Evaluation System. For information about the training process that uses these expert configurations, see [Training System](#3).

## System Overview

The Expert Evaluation System consists of three main components that work together to determine which experts in a MoE model are most relevant for specific tasks:

```mermaid
flowchart TD
    A["Model Evaluation"] --> B["Expert Scoring"]
    B --> C["Expert Configuration Generation"]
    
    subgraph "Inputs"
        D1["Base MoE Model"]
        D2["Evaluation Datasets"]
    end
    
    subgraph "Outputs"
        E1["Expert Scores"]
        E2["Expert Configuration JSON"]
    end
    
    D1 --> A
    D2 --> A
    B --> E1
    C --> E2
```

Sources: [eval_multigpu.py](), [scripts/eval_expert.sh]()

## Key Components

### 1. Model Evaluation

The model evaluation component assesses the base MoE model's performance on specific datasets. It uses multi-GPU parallel processing to efficiently evaluate models on various benchmark tasks.

```mermaid
flowchart LR
    A["eval_multigpu.py"] --> B["Load Base Model"]
    B --> C["Add Adapter (if specified)"]
    C --> D["Multi-GPU Evaluation"]
    D --> E["Benchmark Tasks"]
    E --> F["Evaluation Results"]
    
    subgraph "Benchmark Tasks"
        G1["Intent Classification"]
        G2["Summarization"]
        G3["Legal Analysis"]
        G4["Translation"]
    end
    
    E --- G1
    E --- G2
    E --- G3
    E --- G4
```

The evaluation process leverages a device mapping strategy to distribute model layers across multiple GPUs efficiently. The framework supports various benchmark tasks through specialized evaluator classes.

Sources: [eval_multigpu.py:30-64]()

### 2. Expert Scoring

The expert scoring component analyzes how each expert in the MoE model contributes to performance on specific tasks. It calculates relevance scores that indicate which experts are most important for each task.

```mermaid
flowchart TD
    A["get_expert_scores.py"] --> B["Process Model"]
    B --> C["Sample Tokens"]
    C --> D["Calculate Router Scores"]
    D --> E["Compute Expert Relevance"]
    E --> F["Save Expert Scores"]
    
    C --"n_sample_tokens"--> D
    
    subgraph "Input Parameters"
        G1["Base Model Path"]
        G2["Evaluation Dataset"]
        G3["Number of Sample Tokens"]
    end
    
    G1 --> A
    G2 --> A
    G3 --> A
```

The expert scoring system processes a specific number of tokens (configurable via the `n_sample_tokens` parameter) to gather statistically significant data on expert utilization patterns.

Sources: [scripts/eval_expert.sh:1-8]()

### 3. Expert Configuration Generation

The expert configuration component takes the expert scores as input and generates a configuration file that specifies which experts should be trained and which should be frozen during the fine-tuning process.

```mermaid
flowchart TD
    A["generate_expert_config.py"] --> B["Load Expert Scores"]
    B --> C["Apply Scoring Function"]
    C --> D["Select Top Experts"]
    D --> E["Generate Configuration"]
    E --> F["Save Expert Config JSON"]
    
    subgraph "Configuration Options"
        G1["Score Function (token)"]
        G2["Top Percentage (top_p)"]
        G3["Train Shared Experts (optional)"]
        G4["Train Non-Expert Modules (optional)"]
    end
    
    G1 --> C
    G2 --> D
    G3 --> E
    G4 --> E
```

The configuration generation process offers several customization options:
- `score_function`: Method for scoring experts (default: token)
- `top_p`: Percentage of top-scoring experts to select
- Optional flags to include shared experts or non-expert modules in training

Sources: [scripts/eval_expert.sh:9-16]()

## Workflow

The complete workflow of the Expert Evaluation System demonstrates how these components interact in sequence:

```mermaid
sequenceDiagram
    participant Model as Base MoE Model
    participant Eval as Model Evaluation
    participant Scorer as Expert Scoring
    participant Config as Configuration Generation
    
    Model->>Eval: Load model for evaluation
    Eval->>Eval: Evaluate on benchmark tasks
    Eval->>Scorer: Provide model and evaluation data
    Scorer->>Scorer: Calculate expert scores
    Scorer->>Config: Provide expert scores
    Config->>Config: Generate expert configuration
    Config-->>Model: Expert configuration JSON
    
    Note over Model,Config: The expert configuration is later used by the Training System
```

The workflow begins with model evaluation, proceeds to expert scoring, and culminates in the generation of an expert configuration that can be used by the Training System to fine-tune the model efficiently.

Sources: [scripts/eval_expert.sh]()

## Implementation Details

### Model Evaluation Implementation

The model evaluation is implemented in `eval_multigpu.py`, which:
1. Loads the base model from a specified path
2. Distributes the model across multiple GPUs
3. Evaluates the model on specific datasets using task-specific evaluators
4. Saves the evaluation results

```python
# Evaluation process overview
evaluator = evaluator_cls(cur_dataset, config)
with torch.no_grad():
    results, metrics = evaluator.evaluate(model, tokenizer)
```

The script supports several task-specific evaluators:
- `IntentEvaluator`: For intent classification tasks
- `SummaryEvaluator`: For summarization tasks
- `LawEvaluator`: For legal analysis tasks
- `TranslationEvaluator`: For translation tasks

Sources: [eval_multigpu.py:30-64]()

### Expert Scoring and Configuration

The expert scoring and configuration process is implemented in two main scripts:

1. `get_expert_scores.py`: Calculates expert relevance scores
   - Processes a configurable number of tokens from the dataset
   - Analyzes router decisions and expert activations
   - Outputs scores for each expert

2. `generate_expert_config.py`: Creates expert configurations
   - Takes expert scores as input
   - Applies a scoring function to rank experts
   - Selects top-performing experts based on the `top_p` parameter
   - Generates a JSON configuration file specifying which experts to train

This configuration file is structured to identify which experts should be trained and which should be frozen during the fine-tuning process.

Sources: [scripts/eval_expert.sh]()

## Usage Example

The Expert Evaluation System can be used through the `eval_expert.sh` script, which orchestrates the entire process:

1. Calculate expert scores:

```bash
python scripts/expert/get_expert_scores.py \
    --eval_dataset=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --output_dir=results/expert_scores/translation \
    --n_sample_tokens=131072 \
    --world_size=4 \
    --gpus_per_rank=2
```

2. Generate expert configuration:

```bash
python scripts/expert/generate_expert_config.py \
    --eval_datasets=intent,summary,law,translation \
    --expert_scores_dir=results/expert_scores \
    --output_dir=results/expert_configs \
    --score_function=token \
    --top_p=0.2
```

The resulting expert configuration is then used as input to the training process (covered in [Training System](#3)).

Sources: [scripts/eval_expert.sh](), [README.md:54-77]()

## Technical Configuration Parameters

| Parameter | Description | Default | Example |
|-----------|-------------|---------|---------|
| `eval_dataset` | Dataset to evaluate expert performance on | - | translation, intent, summary, law |
| `base_model_path` | Path to the MoE model | - | deepseek-ai/ESFT-vanilla-lite |
| `n_sample_tokens` | Number of tokens to sample for scoring | - | 131072 |
| `world_size` | Number of processes for parallel evaluation | 4 | 4 |
| `gpus_per_rank` | Number of GPUs per process | 2 | 2 |
| `score_function` | Method to score experts | token | token |
| `top_p` | Percentage of top experts to select | - | 0.2 |
| `train_shared_experts` | Whether to train shared experts | False | - |
| `train_non_expert_modules` | Whether to train non-expert modules | False | - |

Sources: [scripts/eval_expert.sh](), [eval_multigpu.py:67-78]()

---

