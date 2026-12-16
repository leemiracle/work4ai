<!-- source: DeepWiki mcp.deepwiki.com · repo ContextualAI/HALOs · page 5 Model Configuration · fetched 2026-11-13 -->

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.yaml](config/config.yaml)
- [config/loss/bradley-terry.yaml](config/loss/bradley-terry.yaml)
- [config/model/base_model.yaml](config/model/base_model.yaml)
- [train/models.py](train/models.py)

</details>



This page explains how to configure models for training in HALOs. It covers model architecture selection, hyperparameter settings, and Parameter-Efficient Fine-Tuning (PEFT) options. For information about loss functions and training algorithms, see the [Loss Function Reference](#12).

## Overview

In HALOs, model configuration is primarily managed through YAML configuration files. The main model configuration file is specified in the `defaults` section of the top-level config file. This document covers how to configure language models for various training scenarios including SFT, preference learning, and reinforcement learning.

```mermaid
graph TD
    A["config.yaml"] -->|"imports via defaults"| B["model/base_model.yaml"]
    A -->|"references"| C["loss/*.yaml"]
    B -->|"configures"| D["Model Architecture"]
    B -->|"configures"| E["Training Hyperparameters"]
    B -->|"configures"| F["PEFT Settings"]
    B -->|"configures"| G["Reward Model"]
```

Sources: [config/config.yaml:35-38](), [config/model/base_model.yaml]()

## Base Model Configuration

The base model configuration is defined in `config/model/base_model.yaml`. This file contains settings for the model architecture, tokenizer, data types, sequence lengths, and other training parameters.

### Model and Tokenizer Selection

```yaml
# Path to Hugging Face model or local directory
name_or_path: ???

# Tokenizer path (if different from model)
tokenizer_name_or_path: null

# Override pre-trained weights with local model
load_from: null

# Directory containing checkpoint
from_checkpoint: null
```

The `name_or_path` parameter is required and can reference either a Hugging Face model ID (e.g., `gpt2-xl`, `huggyllama/llama-7b`) or a local path. The tokenizer can be specified separately using `tokenizer_name_or_path`. For resuming training from a checkpoint, use `from_checkpoint` or `load_from`.

Sources: [config/model/base_model.yaml:1-12]()

### Data Types and Precision

```yaml
# Data type for policy model parameters/optimizer state
policy_dtype: bfloat16

# Data type for reference model (inference only)
reference_dtype: bfloat16
```

HALOs supports mixed precision training. The `policy_dtype` configures the data type for the training model, while `reference_dtype` sets the data type for reference models used in preference optimization algorithms.

Sources: [config/model/base_model.yaml:18-22]()

### Sequence Length Configuration

```mermaid
graph LR
    A["Input Sequence"] --> B["max_length (1024)"]
    B --> C["max_prompt_length (512)"]
    B --> D["Completion Length (max_length - max_prompt_length)"]
```

Sources: [config/model/base_model.yaml:30-34]()

The sequence length configuration controls how input sequences are processed:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `max_length` | Maximum combined length (prompt + response) | 1024 |
| `max_prompt_length` | Maximum prompt length | 512 |

The completion length is implicitly defined as `max_length - max_prompt_length`.

### Batch Size and Gradient Accumulation

```yaml
# Per-step batch size (across all machines)
batch_size: 32
microbatch_size: null

# Number of steps to accumulate for each batch
gradient_accumulation_steps: 1

# Batch size during evaluation and sampling
eval_batch_size: 32
eval_microbatch_size: null
```

Batch sizes can be configured for both training and evaluation. If `microbatch_size` is null, it will be calculated as `batch_size / num_devices`. The effective batch size is `batch_size * gradient_accumulation_steps`.

Sources: [config/model/base_model.yaml:39-48]()

### Gradient Clipping

```yaml
# Maximum gradient norm to clip to
max_grad_norm: 5.0

# Gradient norm for clipping value head gradient (for PPO)
v_head_max_grad_norm: 0.10
```

Gradient clipping prevents exploding gradients during training. A separate clipping parameter is provided for the value head in PPO training.

Sources: [config/model/base_model.yaml:24-28]()

## Parameter-Efficient Fine-Tuning (PEFT)

HALOs supports PEFT methods like Low-Rank Adaptation (LoRA) for efficient fine-tuning of large language models.

```mermaid
graph TD
    A["Model Configuration"] --> B["use_peft: true/false"]
    B -->|"when true"| C["PEFT Settings"]
    C --> D["lora_r: 64"]
    C --> E["lora_alpha: 256"]
    C --> F["lora_dropout: 0.05"]
    C --> G["target_modules: all-linear"]
    A --> H["load_lora_from: path"]
```

Sources: [config/model/base_model.yaml:53-64]()

### LoRA Configuration

```yaml
# Whether to use LoRA training
use_peft: false

# Path to load LoRA weights from
load_lora_from: null

# LoRA hyperparameters
peft:
  lora_r: 64
  lora_alpha: 256 
  lora_dropout: 0.05
  target_modules: "all-linear"
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `use_peft` | Enable/disable PEFT | false |
| `load_lora_from` | Path to load existing LoRA weights (optional) | null |
| `lora_r` | Rank of the LoRA update matrices | 64 |
| `lora_alpha` | Scaling factor for the LoRA parameterization | 256 |
| `lora_dropout` | Dropout probability for LoRA layers | 0.05 |
| `target_modules` | Which modules to apply LoRA to | "all-linear" |

The `target_modules` parameter can be set to "all-linear" to apply LoRA to all linear layers, or a list of specific module names.

Sources: [config/model/base_model.yaml:53-64]()

## Reward Model Configuration

For reinforcement learning methods like PPO, a reward model can be configured:

```yaml
# Auxiliary reward model (e.g., for PPO)
reward_model:
  path: null
  model_class: AutoModelForBradleyTerry
  dtype: float32
  attn_implementation: flash_attention_2
```

The reward model is implemented as a Bradley-Terry model for pairwise preference learning by default. The `AutoModelForBradleyTerry` class ensures the reward model outputs binary classification scores.

Sources: [config/model/base_model.yaml:66-71](), [train/models.py:553-617](), [config/loss/bradley-terry.yaml]()

## Advanced Configuration Options

### Activation Checkpointing

```yaml
# Enable activation checkpointing (memory optimization)
activation_checkpointing: true
```

Activation checkpointing trades computation for memory by recomputing activations during the backward pass instead of storing them. This is particularly useful for training large models.

Sources: [config/model/base_model.yaml:36-37]()

### Attention Implementation

```yaml
# Attention implementation method
attn_implementation: eager
```

Options include:
- `eager`: Standard PyTorch attention
- `flash_attention_2`: Optimized flash attention (if available)

Sources: [config/model/base_model.yaml:50-51]()

### FSDP Configuration

```yaml
# Module class to wrap with FSDP
block_name: null
```

For distributed training with Fully Sharded Data Parallelism (FSDP), specify the transformer block name (e.g., `GPT2Block`, `LlamaDecoderLayer`).

Sources: [config/model/base_model.yaml:14-16]()

## Integration with Model Wrappers

HALOs uses several model wrapper classes to extend the functionality of base Hugging Face models:

```mermaid
classDiagram
    class PreTrainedModelWrapper {
        +pretrained_model
        +from_pretrained()
        +push_to_hub()
        +save_pretrained()
    }
    
    class AutoModelForCausalLMWithValueHead {
        +v_head: ValueHead
        +forward()
        +generate()
    }
    
    class ReferenceModelWrapper {
        +_precompute_log_probs()
        +forward()
    }
    
    class AutoModelForBradleyTerry {
        +from_pretrained()
        +save_pretrained()
    }
    
    PreTrainedModelWrapper <|-- AutoModelForCausalLMWithValueHead
    
    class ValueHead {
        +summary: Sequential
        +forward()
    }
    
    AutoModelForCausalLMWithValueHead *-- ValueHead
```

Sources: [train/models.py:25-199](), [train/models.py:201-237](), [train/models.py:239-423](), [train/models.py:425-551](), [train/models.py:553-617]()

### Value Head for PPO

For PPO training, a value head is added to the model to predict the value of states. The `v_head_max_grad_norm` parameter in the model configuration controls gradient clipping for this component.

```python
class ValueHead(nn.Module):
    def __init__(self, config, **kwargs):
        # ...
        self.summary = nn.Sequential(
            nn.Linear(hidden_size, hidden_size),
            nn.Dropout(summary_dropout_prob),
            nn.ReLU(),
            nn.Linear(hidden_size, hidden_size),
            nn.Dropout(summary_dropout_prob),
            nn.ReLU(),
            nn.Linear(hidden_size, 1)    
        )
```

Sources: [train/models.py:201-237]()

## Example Configurations

### Basic Model Configuration

```yaml
name_or_path: huggyllama/llama-7b
tokenizer_name_or_path: null
policy_dtype: bfloat16
reference_dtype: bfloat16
max_length: 1024
max_prompt_length: 512
batch_size: 32
gradient_accumulation_steps: 1
```

### LoRA Fine-Tuning Configuration

```yaml
name_or_path: huggyllama/llama-7b
tokenizer_name_or_path: null
policy_dtype: bfloat16
reference_dtype: bfloat16
max_length: 1024
max_prompt_length: 512
batch_size: 32
gradient_accumulation_steps: 1
use_peft: true
peft:
  lora_r: 64
  lora_alpha: 256 
  lora_dropout: 0.05
  target_modules: "all-linear"
```

### PPO Configuration with Reward Model

```yaml
name_or_path: huggyllama/llama-7b
policy_dtype: bfloat16
reference_dtype: bfloat16
max_length: 1024
max_prompt_length: 512
batch_size: 32
v_head_max_grad_norm: 0.10
reward_model:
  path: path/to/reward/model
  model_class: AutoModelForBradleyTerry
  dtype: float32
```

---

