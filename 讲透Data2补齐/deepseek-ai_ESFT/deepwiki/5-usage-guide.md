<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/ESFT · page 5 Usage Guide · fetched 2026-11-22 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/eval.sh](scripts/eval.sh)
- [scripts/eval_expert.sh](scripts/eval_expert.sh)
- [scripts/train.sh](scripts/train.sh)
- [scripts/train_ep.sh](scripts/train_ep.sh)

</details>



This guide provides comprehensive instructions for using the DeepSeek ESFT (Expert-Specialized Fine-Tuning) system. ESFT allows you to efficiently fine-tune Large Language Models (LLMs) with Mixture-of-Experts (MoE) architecture by selectively training only task-relevant experts, reducing computational requirements while maintaining or improving performance.

For an overview of the system architecture, see [System Architecture](#1.1). For details on the ESFT workflow, see [Workflow](#1.2).

## Installation and Setup

Before using ESFT, you need to install the required dependencies and set up the repository.

### Prerequisites

- Python 3.8+
- CUDA-compatible GPU(s)
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/deepseek-ai/ESFT.git
cd ESFT
```

### Step 2: Install Dependencies

```bash
pip install transformers torch safetensors accelerate
```

### Step 3: Download Necessary Adapters (if using pre-trained adapters)

```bash
bash scripts/download_adapters.sh
```

Sources: [README.md:22-35]()

## ESFT Workflow

The ESFT workflow consists of four main stages:

```mermaid
flowchart LR
    A["1. Model Evaluation"] --> B["2. Expert Scoring"]
    B --> C["3. Expert Config Generation"]
    C --> D["4. Specialized Training"]
    
    subgraph "Files"
        E1["eval_multigpu.py\neval.sh"]
        E2["get_expert_scores.py\neval_expert.sh"]
        E3["generate_expert_config.py"]
        E4["train.py/train_ep.py\ntrain.sh/train_ep.sh"]
    end
    
    A --- E1
    B --- E2
    C --- E3
    D --- E4
```

Sources: [README.md:40-97](), [scripts/eval.sh:1-25](), [scripts/eval_expert.sh:1-17](), [scripts/train.sh:1-12](), [scripts/train_ep.sh:1-11]()

The following sections detail each step of this workflow.

## 1. Model Evaluation

The first step is to evaluate the base model's performance on your target dataset(s). This provides baseline metrics and helps identify which experts are important for each task.

### Using eval_multigpu.py

```bash
python eval_multigpu.py \
    --eval_datasets=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --adapter_dir=all_models/adapters/token \
    --output_dir=results/completions/token \
    --max_new_tokens=512 \
    --openai_api_key=YOUR_OPENAI_API_KEY \
    --eval_batch_size=2 \
    --world_size=4 \
    --gpus_per_rank=2
```

#### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `--eval_datasets` | Comma-separated list of datasets to evaluate (e.g., translation,intent,summary) |
| `--base_model_path` | Path to the base model or model ID from Hugging Face Hub |
| `--adapter_dir` | Directory containing adapter models (if using) |
| `--output_dir` | Directory to save evaluation results |
| `--max_new_tokens` | Maximum number of tokens to generate for evaluation |
| `--openai_api_key` | API key for OpenAI (if using for evaluation metrics) |
| `--eval_batch_size` | Batch size for evaluation |
| `--world_size` | Number of processes for distributed evaluation |
| `--gpus_per_rank` | Number of GPUs per process |

Sources: [README.md:40-51](), [scripts/eval.sh:1-25]()

## 2. Expert Scoring

After evaluation, the next step is to calculate scores for each expert to determine which ones are relevant for your task.

### Using get_expert_scores.py

```bash
python scripts/expert/get_expert_scores.py \
    --eval_dataset=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --output_dir=results/expert_scores/translation \
    --n_sample_tokens=131072 \
    --world_size=4 \
    --gpus_per_rank=2
```

#### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `--eval_dataset` | Dataset to evaluate experts on |
| `--base_model_path` | Path to the base model or model ID from Hugging Face Hub |
| `--output_dir` | Directory to save expert scores |
| `--n_sample_tokens` | Number of tokens to sample for expert scoring |
| `--world_size` | Number of processes for distributed scoring |
| `--gpus_per_rank` | Number of GPUs per process |

Sources: [README.md:54-65](), [scripts/eval_expert.sh:1-7]()

## 3. Expert Configuration Generation

Using the expert scores, generate a configuration that specifies which experts to train and which to freeze.

### Using generate_expert_config.py

```bash
python scripts/expert/generate_expert_config.py \
    --eval_datasets=intent,summary,law,translation \
    --expert_scores_dir=results/expert_scores \
    --output_dir=results/expert_configs \
    --score_function=token \
    --top_p=0.2
```

#### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `--eval_datasets` | Comma-separated list of datasets to generate configs for |
| `--expert_scores_dir` | Directory containing expert scores |
| `--output_dir` | Directory to save generated expert configurations |
| `--score_function` | Scoring function to use (e.g., token) |
| `--top_p` | Proportion of top experts to select for training |
| `--train_shared_experts` | Flag to train shared experts (optional) |
| `--train_non_expert_modules` | Flag to train non-expert modules (optional) |

Sources: [README.md:67-77](), [scripts/eval_expert.sh:9-17]()

## 4. Training with Selected Experts

The final step is to train the model with the selected experts based on the generated configuration.

```mermaid
flowchart TD
    subgraph "Training Options"
        A["Standard Training\n(train.py)"] 
        B["Expert Parallel Training\n(train_ep.py)"]
    end
    
    C["Expert Config\nJSON"] --> A
    C --> B
    
    D["Base Model"] --> A
    D --> B
    
    E["Training Dataset"] --> A
    E --> B
    
    F["Training Config\n(configs/base.yaml)"] --> A
    F --> B
    
    A --> G["Fine-tuned Model"]
    B --> G
```

Sources: [README.md:79-97](), [scripts/train.sh:1-12](), [scripts/train_ep.sh:1-11]()

### Standard Training (Single GPU or Data Parallel)

Use `train.py` for training on a single GPU or with traditional data parallelism:

```bash
python train.py \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --expert_config=results/expert_configs/translation.json \
    --train_dataset=translation \
    --train_config=configs/base.yaml \
    --output_dir=results/checkpoints/translation
```

Sources: [README.md:79-89](), [scripts/train.sh:1-12]()

### Expert Parallel Training (Multi-GPU)

For distributed training optimized for MoE models, use `train_ep.py` with `torchrun`:

```bash
torchrun --nproc-per-node=8 train_ep.py \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --expert_config=results/expert_configs/translation.json \
    --train_dataset=translation \
    --train_config=configs/base.yaml \
    --output_dir=results/checkpoints/translation
```

Sources: [README.md:90-97](), [scripts/train_ep.sh:1-11]()

#### Key Training Parameters

| Parameter | Description |
|-----------|-------------|
| `--base_model_path` | Path to the base model or model ID from Hugging Face Hub |
| `--expert_config` | Path to the generated expert configuration JSON |
| `--train_dataset` | Dataset to train on |
| `--train_config` | Path to training configuration file |
| `--output_dir` | Directory to save model checkpoints |
| `--nproc-per-node` | Number of GPUs to use (for torchrun) |

## Example End-to-End Workflow

Here's a complete example workflow for fine-tuning a model on translation tasks:

```bash
# 1. Evaluate the base model on translation dataset
python eval_multigpu.py \
    --eval_datasets=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --output_dir=results/completions/baseline \
    --max_new_tokens=512 \
    --world_size=4 \
    --gpus_per_rank=2

# 2. Calculate expert scores
python scripts/expert/get_expert_scores.py \
    --eval_dataset=translation \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --output_dir=results/expert_scores/translation \
    --n_sample_tokens=131072 \
    --world_size=4 \
    --gpus_per_rank=2

# 3. Generate expert configuration
python scripts/expert/generate_expert_config.py \
    --eval_datasets=translation \
    --expert_scores_dir=results/expert_scores \
    --output_dir=results/expert_configs \
    --score_function=token \
    --top_p=0.2

# 4. Train the model with expert parallelism
torchrun --nproc-per-node=8 train_ep.py \
    --base_model_path=deepseek-ai/ESFT-vanilla-lite \
    --expert_config=results/expert_configs/translation.json \
    --train_dataset=translation \
    --train_config=configs/base.yaml \
    --output_dir=results/checkpoints/translation

# 5. Evaluate the fine-tuned model
python eval_multigpu.py \
    --eval_datasets=translation \
    --base_model_path=results/checkpoints/translation \
    --output_dir=results/completions/fine_tuned \
    --max_new_tokens=512 \
    --world_size=4 \
    --gpus_per_rank=2
```

## Data Preparation

The ESFT system expects data to be in specific formats for different tasks. For custom datasets, you'll need to prepare your data according to these formats.

Common data formats include:

1. **Translation**: Source text and target translation pairs
2. **Summarization**: Documents and their summaries
3. **Intent Classification**: Utterances and their corresponding intents
4. **Legal Analysis**: Legal documents and their interpretations

For detailed information on data preparation, see [Data Preparation](#5.2).

## Advanced Configuration

### Expert Configuration Options

The expert configuration JSON generated by `generate_expert_config.py` controls which experts are trained. You can modify this file to manually adjust which experts are enabled:

```json
{
  "train_non_expert_modules": false,
  "train_shared_experts": false,
  "experts": {
    "decoder_layers.0.mlp.experts": [0, 1, 4, 7],
    "decoder_layers.1.mlp.experts": [2, 3, 5],
    ...
  }
}
```

### Training Configuration

The training configuration YAML file (e.g., `configs/base.yaml`) controls training hyperparameters. Key parameters include:

- Learning rate and schedule
- Batch size
- Number of training steps
- Weight decay
- Gradient clipping
- Mixed precision settings

For detailed information on training configuration options, see [Training Configuration](#3.3).

## Troubleshooting

### Common Issues

1. **Out of Memory Errors**: Reduce batch size, use expert parallelism, or distribute across more GPUs
2. **Slow Training**: Verify GPU utilization, optimize data loading, or adjust precision settings
3. **Poor Performance**: Check expert selection parameters, adjust training hyperparameters

### Logging and Debugging

The system logs information to the console and outputs files in the specified directories. Check these logs for errors and warnings.

## Command Reference Summary

| Script | Purpose | Key Parameters |
|--------|---------|----------------|
| `eval_multigpu.py` | Evaluate model performance | `--eval_datasets`, `--base_model_path`, `--output_dir` |
| `get_expert_scores.py` | Calculate expert scores | `--eval_dataset`, `--base_model_path`, `--output_dir` |
| `generate_expert_config.py` | Generate expert configuration | `--eval_datasets`, `--expert_scores_dir`, `--score_function`, `--top_p` |
| `train.py` | Standard training | `--base_model_path`, `--expert_config`, `--train_dataset`, `--train_config` |
| `train_ep.py` | Expert parallel training | Same as `train.py`, used with `torchrun` |

Sources: [README.md:40-97]()

---

