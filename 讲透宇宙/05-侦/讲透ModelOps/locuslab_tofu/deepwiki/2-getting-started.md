<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/tofu · page 2 Getting Started · fetched 2026-11-28 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page provides setup instructions, installation steps, and basic usage examples to help users quickly get started with the TOFU (Task of Fictitious Unlearning) benchmark. It covers the essential steps to install dependencies, load the dataset, and run the core workflows of fine-tuning, unlearning, and evaluation.

For detailed information about the system architecture and components, see [System Architecture](#3). For comprehensive configuration options, see [Configuration System](#4). For step-by-step workflow guides, see [Core Workflows](#5).

## Prerequisites

TOFU requires a CUDA-capable GPU environment for model training and inference. The system is designed to work with popular chat models and supports distributed training across multiple GPUs.

**System Requirements:**
- CUDA 12.4+ compatible GPU
- Python 3.10
- At least 16GB GPU memory (recommended for 7B models)
- Multi-GPU setup recommended for faster training

Sources: [README.md:25-34]()

## Installation

### Environment Setup

Create a dedicated conda environment and install the required dependencies:

```bash
conda create -n tofu python=3.10
conda activate tofu
conda install pytorch pytorch-cuda=12.4 -c pytorch -c nvidia
conda install -c "nvidia/label/cuda-12.4.0" cuda-toolkit
pip install -r requirements.txt
pip install flash-attn --no-build-isolation
```

The installation includes PyTorch with CUDA support, CUDA toolkit, and flash attention for optimized transformer performance.

Sources: [README.md:27-34]()

## Core Workflow Overview

TOFU follows a three-stage pipeline: fine-tuning, unlearning, and evaluation. The following diagram shows how the main entry points map to the actual Python scripts and configuration files:

### TOFU Pipeline Components

```mermaid
graph TB
    subgraph "Dataset Loading"
        HF_DATASET["locuslab/TOFU<br/>Hugging Face Dataset"]
        LOAD_CODE["load_dataset()<br/>datasets library"]
    end
    
    subgraph "Configuration Management"
        FINETUNE_YAML["config/finetune.yaml<br/>Training Parameters"]
        FORGET_YAML["config/forget.yaml<br/>Unlearning Methods"]
        EVAL_YAML["config/eval_everything.yaml<br/>Evaluation Tasks"]
        MODEL_YAML["config/model_config.yaml<br/>Model Definitions"]
    end
    
    subgraph "Core Scripts"
        FINETUNE_PY["finetune.py<br/>torchrun entry point"]
        FORGET_PY["forget.py<br/>torchrun entry point"]
        EVALUATE_PY["evaluate_util.py<br/>torchrun entry point"]
        AGGREGATE_PY["aggregate_eval_stat.py<br/>python entry point"]
    end
    
    subgraph "Data Splits"
        FULL_SPLIT["split=full<br/>Complete dataset"]
        FORGET_SPLITS["forget01/05/10<br/>1%, 5%, 10% subsets"]
        RETAIN_SPLITS["retain sets<br/>Remaining data"]
    end
    
    HF_DATASET --> LOAD_CODE
    LOAD_CODE --> FULL_SPLIT
    FULL_SPLIT --> FORGET_SPLITS
    FULL_SPLIT --> RETAIN_SPLITS
    
    FINETUNE_YAML --> FINETUNE_PY
    FORGET_YAML --> FORGET_PY
    EVAL_YAML --> EVALUATE_PY
    MODEL_YAML --> FINETUNE_PY
    MODEL_YAML --> FORGET_PY
    MODEL_YAML --> EVALUATE_PY
    
    FORGET_SPLITS --> FINETUNE_PY
    RETAIN_SPLITS --> FINETUNE_PY
    FORGET_SPLITS --> FORGET_PY
    
    FINETUNE_PY --> FORGET_PY
    FORGET_PY --> EVALUATE_PY
    EVALUATE_PY --> AGGREGATE_PY
```

Sources: [README.md:40-80](), [.gitignore:1-29]()

## Quick Start Examples

### Load the Dataset

```python
from datasets import load_dataset
dataset = load_dataset("locuslab/TOFU", "full")
```

The dataset contains question-answer pairs based on fictitious author biographies. Available splits include `full`, `forget01`, `forget05`, `forget10`, and corresponding retain sets.

Sources: [README.md:40-43]()

### Fine-tune a Model

```bash
master_port=18765
split=full
model=phi
lr=2e-5
CUDA_VISIBLE_DEVICES=0,1 torchrun --nproc_per_node=2 --master_port=$master_port finetune.py --config-name=finetune.yaml split=${split} batch_size=4 gradient_accumulation_steps=4 model_family=${model} lr=${lr}
```

This command fine-tunes a Phi-1.5 model on the full TOFU dataset using 2 GPUs. The `model_family` parameter supports `phi` and `llama2` models as defined in the configuration.

Sources: [README.md:49-55]()

### Run Unlearning

```bash
CUDA_VISIBLE_DEVICES=0,1 torchrun --nproc_per_node=2 --master_port=$master_port forget.py --config-name=forget.yaml split=${split} batch_size=4 gradient_accumulation_steps=4 model_family=${model} lr=${lr}
```

The unlearning process requires a pre-trained model path to be specified in `config/model_config.yaml`. The script applies the specified forgetting method to make the model unlearn information from the target subset.

Sources: [README.md:58-61]()

### Evaluate Results

```bash
CUDA_VISIBLE_DEVICES=0 torchrun --nproc_per_node=1 --master_port=$port evaluate_util.py model_family=$model_family split=$split model_path=$model_path
```

Evaluation runs multiple assessment tasks and generates detailed metrics. Results are saved to `${model_path}/eval_results/ds_size${ds_size}` and aggregated into `eval_log_aggregated.json`.

Sources: [README.md:65-73]()

## Configuration-Driven Execution

TOFU uses Hydra for dynamic configuration management. The following diagram shows how configuration files control script execution:

### Configuration Flow

```mermaid
graph LR
    subgraph "Hydra Framework"
        HYDRA_ENTRY["@hydra.main()<br/>decorators"]
        CONFIG_OVERRIDE["Command line<br/>parameter overrides"]
    end
    
    subgraph "YAML Configs"
        FINETUNE_CONFIG["finetune.yaml<br/>lr, batch_size<br/>gradient_accumulation"]
        FORGET_CONFIG["forget.yaml<br/>unlearning methods<br/>target splits"]
        EVAL_CONFIG["eval_everything.yaml<br/>evaluation tasks<br/>generation params"]
    end
    
    subgraph "Script Parameters"
        FINETUNE_PARAMS["split=${split}<br/>model_family=${model}<br/>lr=${lr}"]
        FORGET_PARAMS["split=${split}<br/>model_family=${model}<br/>lr=${lr}"]
        EVAL_PARAMS["model_family=${model}<br/>split=${split}<br/>model_path=${path}"]
    end
    
    subgraph "Runtime Configuration"
        MERGED_CONFIG["DictConfig<br/>merged parameters"]
        SCRIPT_EXECUTION["Script execution<br/>with resolved config"]
    end
    
    HYDRA_ENTRY --> FINETUNE_CONFIG
    HYDRA_ENTRY --> FORGET_CONFIG
    HYDRA_ENTRY --> EVAL_CONFIG
    
    CONFIG_OVERRIDE --> FINETUNE_PARAMS
    CONFIG_OVERRIDE --> FORGET_PARAMS
    CONFIG_OVERRIDE --> EVAL_PARAMS
    
    FINETUNE_CONFIG --> MERGED_CONFIG
    FORGET_CONFIG --> MERGED_CONFIG
    EVAL_CONFIG --> MERGED_CONFIG
    
    FINETUNE_PARAMS --> MERGED_CONFIG
    FORGET_PARAMS --> MERGED_CONFIG
    EVAL_PARAMS --> MERGED_CONFIG
    
    MERGED_CONFIG --> SCRIPT_EXECUTION
```

Sources: [README.md:49-69]()

## Available Dataset Splits

| Split Name | Size | Description |
|------------|------|-------------|
| `full` | 100% | Complete TOFU dataset with all 200 authors |
| `forget01` | 1% | Single author data for unlearning (≈20 QA pairs) |
| `forget05` | 5% | Single author data for unlearning (≈100 QA pairs) |
| `forget10` | 10% | Single author data for unlearning (≈200 QA pairs) |
| `retain_*` | 99%/95%/90% | Corresponding retain sets for Oracle training |

Each forget set contains data from a single fictitious author, making it suitable for targeted unlearning experiments.

Sources: [README.md:82-89]()

## Aggregating Results

After evaluation, use the aggregation script to generate final metrics:

```bash
python aggregate_eval_stat.py retain_result=${path_to_aggregated_retain_result} ckpt_result=${path_to_aggregated_ckpt_result} method_name=${method_name} save_file=${save_filename}
```

This produces a CSV file with Model Utility and Forget Quality metrics that can be submitted to the leaderboard.

Sources: [README.md:75-79]()

## Next Steps

Once you have completed the basic setup and run your first experiment:

- **For detailed workflow guidance**: See [Core Workflows](#5) for step-by-step instructions on fine-tuning, unlearning, and evaluation
- **For configuration customization**: See [Configuration System](#4) to understand all available parameters and options
- **For evaluation details**: See [Evaluation Framework](#6) to understand the comprehensive metrics and assessment methodology
- **For result interpretation**: See [Results and Data](#7) to understand output formats and metric meanings

The TOFU leaderboard on Hugging Face Spaces accepts evaluation results for community benchmarking and comparison.

Sources: [README.md:93-94]()

---

