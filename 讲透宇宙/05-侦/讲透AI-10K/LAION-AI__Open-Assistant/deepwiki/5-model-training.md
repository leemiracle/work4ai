<!-- source: DeepWiki mcp.deepwiki.com · repo LAION-AI/Open-Assistant · page 5 Model Training · fetched 2026-11-19 -->

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/model_training/README.md](model/model_training/README.md)
- [model/model_training/check_dataset_counts.py](model/model_training/check_dataset_counts.py)
- [model/model_training/configs/config.yaml](model/model_training/configs/config.yaml)
- [model/model_training/configs/config_rl.yaml](model/model_training/configs/config_rl.yaml)
- [model/model_training/configs/ppo_config.yaml](model/model_training/configs/ppo_config.yaml)
- [model/model_training/configs/zero3_config_falcon.json](model/model_training/configs/zero3_config_falcon.json)
- [model/model_training/configs/zero_config_sft_65b.json](model/model_training/configs/zero_config_sft_65b.json)
- [model/model_training/custom_datasets/__init__.py](model/model_training/custom_datasets/__init__.py)
- [model/model_training/custom_datasets/dialogue_collator.py](model/model_training/custom_datasets/dialogue_collator.py)
- [model/model_training/custom_datasets/formatting.py](model/model_training/custom_datasets/formatting.py)
- [model/model_training/custom_datasets/instruction.py](model/model_training/custom_datasets/instruction.py)
- [model/model_training/custom_datasets/pretrain_datasets.py](model/model_training/custom_datasets/pretrain_datasets.py)
- [model/model_training/custom_datasets/prompt_dialogue.py](model/model_training/custom_datasets/prompt_dialogue.py)
- [model/model_training/custom_datasets/qa_datasets.py](model/model_training/custom_datasets/qa_datasets.py)
- [model/model_training/custom_datasets/utils.py](model/model_training/custom_datasets/utils.py)
- [model/model_training/models/__init__.py](model/model_training/models/__init__.py)
- [model/model_training/models/patching.py](model/model_training/models/patching.py)
- [model/model_training/models/patching_falcon.py](model/model_training/models/patching_falcon.py)
- [model/model_training/models/patching_utils.py](model/model_training/models/patching_utils.py)
- [model/model_training/models/peft_modeling.py](model/model_training/models/peft_modeling.py)
- [model/model_training/models/prefix_llama.py](model/model_training/models/prefix_llama.py)
- [model/model_training/models/rope.py](model/model_training/models/rope.py)
- [model/model_training/tests/test_formatting.py](model/model_training/tests/test_formatting.py)
- [model/model_training/tests/test_patched_falcon.py](model/model_training/tests/test_patched_falcon.py)
- [model/model_training/tools/model_chat.py](model/model_training/tools/model_chat.py)
- [model/model_training/tools/model_cli.py](model/model_training/tools/model_cli.py)
- [model/model_training/trainer_rl.py](model/model_training/trainer_rl.py)
- [model/model_training/trainer_sft.py](model/model_training/trainer_sft.py)
- [model/model_training/utils/ppo_utils.py](model/model_training/utils/ppo_utils.py)
- [model/model_training/utils/utils.py](model/model_training/utils/utils.py)
- [model/pyproject.toml](model/pyproject.toml)

</details>



This page documents the model training system of Open Assistant, which is responsible for training the large language models (LLMs) that power the assistant. The training system encompasses supervised fine-tuning (SFT), reward modeling (RM), and reinforcement learning from human feedback (RLHF) pipelines that transform pre-trained language models into conversational assistants.

For information about the inference system that serves these models, see [Inference System](#4), and for backend API details, see [Backend API](#3).

## Overview

The model training system takes pre-trained language models (like LLaMA, Pythia, or Falcon) and fine-tunes them on carefully curated datasets through multiple stages:

1. **Supervised Fine-Tuning (SFT)**: Training models to follow instructions and generate helpful responses
2. **Reward Modeling (RM)**: Training models to evaluate response quality
3. **Reinforcement Learning (RLHF)**: Optimizing models based on human preferences using PPO (Proximal Policy Optimization)

```mermaid
flowchart TD
    subgraph "Model Training Pipeline"
        Config["Configuration Files\nYAML Configuration"] --> DataLoading["Data Loading\nget_dataset()"]
        Config --> ModelLoading["Model Loading\nget_model()"]
        
        DataLoading --> |Multiple datasets| DataCollator["Dialog Data Collator"]
        ModelLoading --> ModelPatching["Model Patching\nflash attention, RoPE scaling"]
        
        DataCollator --> SFTTrainer["SFT Trainer"]
        ModelPatching --> SFTTrainer
        
        SFTTrainer --> |"Supervised\nFine-Tuning"| SFTModel["SFT Model"]
        SFTModel --> |"Input for"| RMTrainer["Reward Model Trainer"]
        
        RMTrainer --> |"Reward\nModeling"| RMModel["Reward Model"]
        
        SFTModel --> RLTrainer["RL Trainer\n(PPO)"]
        RMModel --> RLTrainer
        RLTrainer --> |"Reinforcement\nLearning"| FinalModel["Final Trained Model"]
    end
```

Sources: 
- [model/model_training/configs/config.yaml:1-921]()
- [model/model_training/trainer_sft.py:1-482]()
- [model/model_training/trainer_rl.py:1-201]()

## Training Configuration

Training configurations are defined in YAML files that specify hyperparameters, model settings, dataset choices, and optimization options. These configurations can be mixed and combined through command-line arguments.

### Configuration Structure

The configuration system allows for modular definitions that can be combined:

```
python trainer_sft.py --configs galactica-125m webgpt_dataset_only per_digit_tokens
```

This combines the base settings with model-specific and dataset-specific configurations.

Key configuration components include:

| Component Type | Purpose | Examples |
|----------------|---------|----------|
| Base Models | Pre-trained model selection | LLaMA, Pythia, Falcon |
| Training Params | Learning rates, batch sizes | learning_rate, batch_size |
| Dataset Selection | Which datasets to use | oasst_export, alpaca, webgpt |
| Optimization | Training optimizations | flash_attention, residual_dropout |
| Special Tokens | Token handling configuration | use_system_tag, system_prefix |

Sources:
- [model/model_training/configs/config.yaml:1-921]()
- [model/model_training/trainer_sft.py:169-238]()

## Supervised Fine-Tuning

The SFT stage trains a language model to follow instructions and generate helpful responses by learning from human-generated examples.

### SFT Trainer

The core of supervised fine-tuning is implemented in the `SFTTrainer` class, which extends Hugging Face's `Trainer` with custom loss computation and data handling.

```mermaid
classDiagram
    class SFTTrainer {
        +train_collate_fn
        +loss_fct
        +sampler
        +compute_loss()
        +_compute_loss()
        +prediction_step()
        +get_train_dataloader()
    }
    
    SFTTrainer --|> Trainer
    
    class DialogueDataCollator {
        +tokenizer
        +max_length
        +random_offset_probability
        +label_masking
        +samples_mixing
        +process_one()
        +__call__()
    }
    
    SFTTrainer --> DialogueDataCollator : uses
    
    class PerDatasetSampler {
        +dataset_sizes
        +dataset_size_per_epoch
        +seed
        +__iter__()
        +set_epoch()
    }
    
    SFTTrainer --> PerDatasetSampler : optional
```

The SFT training process:
1. Loads and initializes the model and tokenizer
2. Creates dataset loaders and collators
3. Sets up optimizers and learning rate schedulers
4. Runs the training loop with gradient accumulation and checkpointing
5. Evaluates on validation sets and logs metrics
6. Saves the trained model

Sources:
- [model/model_training/trainer_sft.py:51-166]()
- [model/model_training/custom_datasets/dialogue_collator.py:1-209]()
- [model/model_training/utils/utils.py:38-127]()

## Dataset Management

The training pipeline supports numerous datasets that are loaded, processed, and mixed according to the training configuration.

### Dataset Types

```mermaid
graph TD
    subgraph "Dataset Categories"
        QA["QA Datasets\n(squad_v2, trivia_qa, etc.)"]
        Instruction["Instruction Datasets\n(alpaca, humaneval)"]
        Summary["Summarization Datasets\n(xsum, cnn_dailymail)"]
        Dialogue["Dialogue Datasets\n(oasst_export, soda)"]
        Translation["Translation Datasets\n(wmt2019, dive_mt)"]
        Pretrain["Pretrain Datasets\n(red_pajama)"]
    end
    
    QA --> DatasetEntry
    Instruction --> DatasetEntry
    Summary --> DatasetEntry
    Dialogue --> DatasetEntry
    Translation --> DatasetEntry
    Pretrain --> DatasetEntry
    
    subgraph "Format Processing"
        DatasetEntry["DatasetEntry\n(Common Format)"] --> DialogueCollator["DialogueDataCollator"]
        DialogueCollator --> TokenizedBatches["Tokenized Batches"]
    end
```

### Dataset Loading and Mixing

Datasets are loaded via the `get_dataset` function that:

1. Loads individual datasets based on configuration
2. Applies filtering and preprocessing
3. Creates train/validation splits
4. Combines multiple datasets into a single training set

A custom `PerDatasetSampler` enables sophisticated sampling strategies:
- Drawing fixed numbers of samples from each dataset
- Controlling the mixture proportions
- Supporting length-based ordering for optimal batching

Sources:
- [model/model_training/custom_datasets/__init__.py:1-205]()
- [model/model_training/custom_datasets/qa_datasets.py:1-601]()
- [model/model_training/custom_datasets/instruction.py:1-182]()
- [model/model_training/custom_datasets/prompt_dialogue.py:1-255]()

## Data Formatting and Tokenization

Training data must be consistently formatted to teach the model proper dialogue conventions. This is handled through specialized formatting classes.

### Dialogue Formatting System

```mermaid
flowchart LR
    subgraph "Data Formatting Pipeline"
        DatasetEntry["DatasetEntry Classes"] --> Formatting["Formatting Layer"]
        Formatting --> TokenizedInput["Tokenized Input"]
        
        subgraph "Entry Types"
            SFT["DatasetEntrySft\n(Conversation Format)"]
            RM["DatasetEntryRm\n(Ranked Responses)"]
            LM["DatasetEntryLm\n(Language Modeling)"]
        end
        
        subgraph "Special Tokens"
            QA_TOKENS["QA_SPECIAL_TOKENS\n(Question/Answer/System)"]
        end
        
        SFT --> DatasetEntry
        RM --> DatasetEntry
        LM --> DatasetEntry
        QA_TOKENS --> Formatting
    end
```

The formatting system:
1. Defines special tokens for different roles (prompter, assistant, system)
2. Applies consistent formatting to all dataset types
3. Handles conversation history and multi-turn dialogues
4. Supports system messages and metadata

Example conversation format:
```
<|system|>You are a helpful assistant.<|endoftext|>
<|prompter|>What is the capital of France?<|endoftext|>
<|assistant|>The capital of France is Paris.<|endoftext|>
```

Sources:
- [model/model_training/custom_datasets/formatting.py:1-268]()
- [model/model_training/custom_datasets/dialogue_collator.py:1-209]()

## Model Patching and Optimization

Various techniques are applied to enhance model training efficiency and capabilities.

### Model Patching

```mermaid
flowchart TD
    subgraph "Model Patching System"
        Model["Base Model\n(LLaMA, Pythia, Falcon)"] --> FlashAttention["Flash Attention Patching"]
        Model --> RoPEScaling["RoPE Scaling Patching"]
        Model --> ResidualDropout["Residual Dropout Patching"]
        Model --> PEFT["Parameter-Efficient Fine-Tuning\n(LoRA, Prefix Tuning)"]
        
        FlashAttention --> OptimizedModel["Optimized Model"]
        RoPEScaling --> OptimizedModel
        ResidualDropout --> OptimizedModel
        PEFT --> OptimizedModel
    end
```

Key optimization techniques:
1. **Flash Attention**: Faster and more memory-efficient attention computation
2. **RoPE Scaling**: Enhanced position encoding for longer contexts
3. **Residual Dropout**: Improved regularization for better generalization
4. **Parameter-Efficient Fine-Tuning (PEFT)**: LoRA and prefix tuning for efficient adaptation

Sources:
- [model/model_training/models/patching.py:1-255]()
- [model/model_training/models/rope.py:1-65]()
- [model/model_training/models/peft_modeling.py:1-119]()

## Reinforcement Learning from Human Feedback (RLHF)

RLHF uses reinforcement learning to further improve model outputs based on human preference data.

### RL Training Pipeline

```mermaid
flowchart TD
    subgraph "RLHF Training Pipeline"
        SFTModel["SFT Model"] --> PPOTrainer["PPO Trainer"]
        RMModel["Reward Model"] --> PPOTrainer
        
        PPOTrainer --> |"Generate Responses"| Responses["Model Responses"]
        Responses --> |"Score with RM"| ScoredResponses["Scored Responses"]
        ScoredResponses --> |"Compute Advantage"| PPOUpdate["PPO Update"]
        PPOUpdate --> |"Update Policy"| ImprovedModel["Improved Model"]
        
        TritonServer["Triton Inference Server"] --> |"Reward Computation"| PPOTrainer
    end
```

The RLHF process:
1. Starts with a supervised fine-tuned model (policy)
2. Uses a reward model to score generated responses
3. Applies PPO to update the policy based on rewards
4. Balances improvements against divergence from the original model
5. Uses Triton Inference Server for efficient reward computation

Sources:
- [model/model_training/trainer_rl.py:1-201]()
- [model/model_training/configs/config_rl.yaml:1-86]()
- [model/model_training/configs/ppo_config.yaml:1-62]()

## Supported Models and Datasets

The framework supports various models and datasets for training.

### Supported Models

| Model Family | Sizes | Notes |
|--------------|-------|-------|
| LLaMA | 7B, 13B, 30B, 65B | Support for flash attention and RoPE scaling |
| Pythia | 70M, 1B, 6.9B, 12B | Deduped versions recommended |
| Falcon | 7B | With flash attention support |
| GPT-NeoX | Various | With reward modeling support |
| Cerebras | 6.7B, 13B | Default tokenizer from 13B |

### Key Datasets

| Dataset Type | Examples | Purpose |
|--------------|----------|---------|
| Open Assistant | oasst_export | High-quality conversational data |
| Instruction | alpaca, dolly15k | Following general instructions |
| Question-Answering | webgpt, squad_v2 | Factual knowledge |
| Summarization | xsum, cnn_dailymail | Text summarization |
| Code | code_alpaca, humaneval | Programming and code generation |
| Domain-Specific | gsm8k, math_qa | Specialized knowledge |

Sources:
- [model/model_training/configs/config.yaml:1-921]()
- [model/model_training/custom_datasets/__init__.py:39-78]()
- [model/model_training/custom_datasets/qa_datasets.py:104-155]()

## Training Pipeline Execution

The model training system is executed through command-line scripts with modular configuration options.

### SFT Training

```bash
python trainer_sft.py --configs llama-13b oasst_export_eu
```

### RL Training

```bash
python trainer_rl.py --configs defaults defaults_rlhf llama_rlhf oasst_export_latin_cyrillic_rlhf
```

The training pipeline automatically handles:
- Device placement and distributed training
- Gradient accumulation and mixed precision
- Checkpointing and resuming training
- Metrics logging to Weights & Biases

Sources:
- [model/model_training/README.md:24-31]()
- [model/model_training/trainer_sft.py:284-478]()
- [model/model_training/trainer_rl.py:111-197]()

## Testing and Evaluation

Once a model is trained, it can be tested and evaluated using the provided tools.

### Interactive Testing

The repository includes tools for interactively testing models:

```bash
python tools/model_cli.py --model_path saved_model
python tools/model_chat.py --model_path saved_model
```

These tools allow for conversational interaction with the model to assess quality and behaviors.

Sources:
- [model/model_training/README.md:156-174]()
- [model/model_training/tools/model_cli.py:1-122]()
- [model/model_training/tools/model_chat.py:1-151]()

## DeepSpeed Integration

The training system integrates with DeepSpeed for efficient training on multiple GPUs.

```bash
deepspeed trainer_sft.py --configs defaults your-model-name --deepspeed
```

DeepSpeed configuration options in `configs/zero_config.json` support:
- ZeRO-3 optimization for memory efficiency
- Mixed precision training
- Gradient checkpointing
- CPU offloading

Sources:
- [model/model_training/README.md:201-213]()
- [model/model_training/configs/zero3_config_falcon.json:1-51]()
- [model/model_training/configs/zero_config_sft_65b.json:1-59]()

## Dependencies and Requirements

The model training system requires several dependencies, defined in `pyproject.toml`:

- PyTorch and Transformers
- Accelerate and DeepSpeed
- PEFT for parameter-efficient fine-tuning
- Flash-Attention for optimization
- Datasets and Evaluate for data handling
- Wandb for experiment tracking

Custom patches may require additional dependencies like FlashAttention.

Sources:
- [model/pyproject.toml:1-49]()
- [model/model_training/README.md:3-21]()

---

