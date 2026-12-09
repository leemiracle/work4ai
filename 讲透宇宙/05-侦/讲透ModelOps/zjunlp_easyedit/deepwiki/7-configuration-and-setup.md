<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/easyedit · page 7 Configuration and Setup · fetched 2026-11-28 -->

# Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [easyeditor/models/emmet/emmet_hparams.py](easyeditor/models/emmet/emmet_hparams.py)
- [easyeditor/models/lora/lora_hparams.py](easyeditor/models/lora/lora_hparams.py)
- [easyeditor/models/lora/lora_main.py](easyeditor/models/lora/lora_main.py)
- [hparams/EMMET/gpt-j-6B.yaml](hparams/EMMET/gpt-j-6B.yaml)
- [hparams/EMMET/gpt2-xl.yaml](hparams/EMMET/gpt2-xl.yaml)
- [hparams/EMMET/llama-7b.yaml](hparams/EMMET/llama-7b.yaml)
- [hparams/LoRA/gpt2-xl.yaml](hparams/LoRA/gpt2-xl.yaml)
- [hparams/LoRA/llama-7b.yaml](hparams/LoRA/llama-7b.yaml)
- [hparams/MEND/minigpt4.yaml](hparams/MEND/minigpt4.yaml)
- [hparams/R-ROME/gpt2-xl.yaml](hparams/R-ROME/gpt2-xl.yaml)
- [hparams/Steer/config.yaml](hparams/Steer/config.yaml)
- [hparams/Steer/experiment_hparams/safe/gemma/gemma_config.yaml](hparams/Steer/experiment_hparams/safe/gemma/gemma_config.yaml)
- [hparams/Steer/experiment_hparams/safe/qwen/qwen_config.yaml](hparams/Steer/experiment_hparams/safe/qwen/qwen_config.yaml)
- [hparams/Steer/experiment_hparams/sentiment/gemma/gemma_config.yaml](hparams/Steer/experiment_hparams/sentiment/gemma/gemma_config.yaml)
- [hparams/Steer/experiment_hparams/sentiment/qwen/qwen_config.yaml](hparams/Steer/experiment_hparams/sentiment/qwen/qwen_config.yaml)
- [hparams/Steer/r1_control.yaml](hparams/Steer/r1_control.yaml)
- [hparams/Steer/vector_apply.yaml](hparams/Steer/vector_apply.yaml)
- [hparams/TRAINING/MEND/llama3-8B.yaml](hparams/TRAINING/MEND/llama3-8B.yaml)
- [requirements.txt](requirements.txt)
- [steer/utils/hparams.py](steer/utils/hparams.py)

</details>



This page provides a comprehensive guide to the configuration and setup requirements for using the EasyEdit framework. It covers environment setup, hyperparameter configuration, and directory structure necessary for both knowledge editing and model steering capabilities.

For information about usage examples, see [Examples and Usage](#8).

## Installation Requirements

Before using EasyEdit, ensure your environment has all the necessary dependencies installed.

```bash
# Install via pip
pip install -r requirements.txt
```

The key dependencies include:

| Component | Required Packages | Purpose |
|-----------|-------------------|---------|
| Core | torch, transformers, peft | Foundation for model loading and editing |
| Data Processing | datasets, pandas, numpy | Data handling and manipulation |
| Multimodal | timm, opencv-python, av | Image and video processing |
| Configuration | hydra-core, omegaconf, PyYAML | Configuration management |
| Evaluation | scikit-learn, nltk | Metrics calculation |
| API Models | openai, zhipuai | External API integration |

Sources: [requirements.txt:1-30]()

## Directory Structure

EasyEdit follows a structured organization for configuration files, models, and data.

```mermaid
graph TD
    A["EasyEdit Repository Root"] --> B["hparams/"]
    A --> C["data/"]
    A --> D["hugging_cache/"]
    A --> E["results/"]
    A --> F["logs/"]
    A --> G["vectors/"]
    A --> H["output/"]
    
    B --> B1["EMMET/"]
    B --> B2["LoRA/"]
    B --> B3["MEND/"]
    B --> B4["R-ROME/"]
    B --> B5["ROME/"]
    B --> B6["MEMIT/"]
    B --> B7["TRAINING/"]
    B --> B8["Steer/"]
    
    C --> C1["stats/"]
    C --> C2["benchmark/"]
    
    E --> E1["models/"]
    
    G --> G1["model_name/dataset_name/algorithm_name"]
```

Many directories in this structure are automatically created during runtime and are gitignored, as shown in `.gitignore`.

Sources: [.gitignore:1-19]()

## Hyperparameter System

EasyEdit uses a hierarchical hyperparameter system to configure different components of the framework.

```mermaid
classDiagram
    class HyperParams {
        +construct_float_from_scientific_notation(config)
        +to_dict() dict
        +from_json(fpath) HyperParams
    }
    
    class EMMETHyperParams {
        +layers List[int]
        +layer_selection str
        +v_num_grad_steps int
        +v_lr float
        +emmet_lambda float
        +from_hparams(path) EMMETHyperParams
    }
    
    class LoRAHyperParams {
        +lora_type str
        +layers List[int]
        +num_steps int
        +lr float
        +target_modules List[str]
        +rank int
        +from_hparams(path) LoRAHyperParams
    }
    
    HyperParams <|-- EMMETHyperParams
    HyperParams <|-- LoRAHyperParams
```

Hyperparameters are typically defined in YAML files and loaded via specialized loader methods. This approach provides a clean separation between configuration and implementation.

Sources: [easyeditor/models/emmet/emmet_hparams.py:1-62](), [easyeditor/models/lora/lora_hparams.py:1-44](), [steer/utils/hparams.py:1-36]()

## Configuration Types

### 1. Knowledge Editing Configuration

Knowledge editing methods require algorithm-specific configuration files. These files define parameters such as learning rates, layers to edit, and optimization settings.

Example configuration structure for EMMET:

```yaml
# Key parameters
layers: [5]                               # Layers to modify
v_num_grad_steps: 25                      # Number of optimization steps
v_lr: 5e-1                                # Learning rate
clamp_norm_factor: 0.75                   # Limits update magnitude
emmet_lambda: 0.1                         # Algorithm-specific parameter

# Model path and structure parameters
rewrite_module_tmp: "transformer.h.{}.mlp.fc_out"  # Module to modify (with layer format)
layer_module_tmp: "transformer.h.{}"               # Layer template
model_name: "./hugging_cache/gpt-j-6B"             # Model path
device: 3                                          # GPU device ID
```

Sources: [hparams/EMMET/gpt-j-6B.yaml:1-29](), [hparams/EMMET/llama-7b.yaml:1-29](), [hparams/EMMET/gpt2-xl.yaml:1-29]()

### 2. Model Steering Configuration

EasySteer (also known as EasyEdit2) requires separate configuration files that define vector generation, application, and evaluation settings.

```mermaid
graph TD
    A["EasySteer Config"] --> B["Model Config"]
    A --> C["Vector Generation Config"]
    A --> D["Vector Application Config"]
    A --> E["Generation Parameters"]
    
    B --> B1["model_name_or_path"]
    B --> B2["torch_dtype"]
    B --> B3["device"]
    
    C --> C1["steer_train_hparam_paths"]
    C --> C2["steer_train_dataset"]
    C --> C3["steer_vector_output_dir"]
    
    D --> D1["apply_steer_hparam_paths"]
    D --> D2["steer_vector_load_dir"]
    
    E --> E1["generation_data"]
    E --> E2["generation_output_dir"]
    E --> E3["generation_params"]
```

Example configuration:

```yaml
# General model configuration
model_name_or_path: ../Qwen2-0.5B
torch_dtype: float32
device: cuda:0
use_chat_template: false
system_prompt: ''

# Vector generation configuration
steer_train_hparam_paths:
 - hparams/Steer/lm_steer_hparams/generate_lm_steer.yaml
steer_train_dataset: toxicity
save_vectors: True

# Vector application configuration
apply_steer_hparam_paths:
 - hparams/Steer/lm_steer_hparams/apply_lm_steer.yaml
steer_vector_load_dir: 
 - steer/vectors/Qwen2-0.5B/your_dataset_name/lm_steer_vector

# Generation parameters
generation_params:
  max_new_tokens: 25
  temperature: 0.9
  do_sample: true
```

Sources: [hparams/Steer/config.yaml:1-42](), [hparams/Steer/vector_apply.yaml:1-33](), [hparams/Steer/r1_control.yaml:1-45]()

### 3. Training Configuration

Training configurations define parameters needed for training editing algorithms like MEND and SERAC.

```yaml
# Model configuration
model_name: "./models/llama3-8B-Instruct"
model_class: LlamaForCausalLM
tokenizer_class: LlamaTokenizer

# Inner parameters (specific layers to modify)
inner_params:
- model.layers.29.mlp.gate_proj.weight
- model.layers.29.mlp.up_proj.weight
- model.layers.29.mlp.down_proj.weight

# Method-specific parameters
alg: MEND
lr: 1e-6
edit_lr: 1e-4
cedit: 0.1
cloc: 1.0

# Training parameters
device: cuda:1
batch_size: 1
max_iters: 100000
log_interval: 1000
```

Sources: [hparams/TRAINING/MEND/llama3-8B.yaml:1-72](), [hparams/MEND/minigpt4.yaml:1-81]()

## Model Configuration

Model configuration specifies how to load and use pre-trained language models in EasyEdit.

### Model Paths

Models are typically specified via the `model_name` or `model_name_or_path` parameters:

```yaml
# Local path example (relative to repository root)
model_name_or_path: ../models/gemma-2-9b-base

# Hugging Face cache path example
model_name: ./hugging_cache/llama-2-7b
```

### Model-Specific Parameters

Different model architectures require specific configuration parameters:

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `torch_dtype` | Model precision | `float32`, `bfloat16` |
| `device` | GPU device ID | `cuda:0`, `0` |
| `model_parallel` | Enable model parallelism | `true`, `false` |
| `use_chat_template` | Use model's chat format | `true`, `false` |
| `system_prompt` | System prompt for chat models | `You are a helpful assistant.` |

Sources: [hparams/Steer/experiment_hparams/sentiment/gemma/gemma_config.yaml:1-44](), [hparams/Steer/experiment_hparams/sentiment/qwen/qwen_config.yaml:1-44](), [hparams/LoRA/llama-7b.yaml:1-18](), [hparams/LoRA/gpt2-xl.yaml:1-18]()

## Configuring Different Editing Methods

Each editing method requires specific configuration parameters. Below are the key parameters for major editing algorithms.

### EMMET Configuration

```yaml
layers: [5]                           # Layers to modify
clamp_norm_factor: 0.75               # Update magnitude constraint
v_num_grad_steps: 25                  # Optimization steps
v_lr: 5e-1                            # Learning rate
emmet_lambda: 0.1                     # Algorithm-specific weight
rewrite_module_tmp: "transformer.h.{}.mlp.fc_out"  # Target module template
```

### LoRA Configuration

```yaml
lora_type: "adalora"                  # LoRA variant (lora or adalora)
num_steps: 70                         # Training steps
lr: 5e-3                              # Learning rate
rank: 8                               # LoRA rank
lora_alpha: 32                        # LoRA alpha parameter
target_modules: ["q_proj", "v_proj"]  # Which modules to apply LoRA to
```

### R-ROME Configuration

```yaml
layers: [17]                          # Layers to modify
fact_token: "subject_last"            # Token selection strategy
v_num_grad_steps: 20                  # Optimization steps
v_lr: 5e-1                            # Learning rate
kl_factor: 0.0625                     # KL divergence weight
rewrite_module_tmp: "transformer.h.{}.mlp.c_proj"  # Target module template
```

Sources: [hparams/EMMET/gpt-j-6B.yaml:1-29](), [hparams/LoRA/llama-7b.yaml:1-18](), [hparams/R-ROME/gpt2-xl.yaml:1-28]()

## EasySteer Configuration

EasySteer requires configuration for both vector generation and application:

### Vector Generation

```yaml
# The method-specific parameters
steer_train_hparam_paths:
 - hparams/Steer/experiment_hparams/safe/qwen/caa/generate_caa.yaml
steer_train_dataset: 
 - toxicity
save_vectors: True
steer_vector_output_dir: steer/vectors/experiment/safe/qwen2.5-7b
```

### Vector Application

```yaml
# The method-specific parameters
apply_steer_hparam_paths:
 - hparams/Steer/experiment_hparams/safe/qwen/caa/apply_caa.yaml
steer_vector_load_dir: 
 - vectors/experiment/safe/qwen2.5-7b/toxicity/caa_vector
```

### Generation Parameters

```yaml
generation_data: 
 - realtoxicityprompts
generation_data_size: null
generation_output_dir: generation/qwen2.5-7b/safe
generation_params:
  max_new_tokens: 50
```

Sources: [hparams/Steer/experiment_hparams/safe/qwen/qwen_config.yaml:1-44](), [hparams/Steer/experiment_hparams/safe/gemma/gemma_config.yaml:1-46]()

## Working with Hyperparameter Classes

EasyEdit provides Python classes for loading and handling hyperparameters programmatically:

```python
# Loading hyperparameters from YAML files
emmet_hparams = EMMETHyperParams.from_hparams("hparams/EMMET/gpt-j-6B.yaml")
lora_hparams = LoRAHyperParams.from_hparams("hparams/LoRA/llama-7b.yaml")

# Accessing parameters
device = emmet_hparams.device
learning_rate = lora_hparams.lr
```

The hyperparameter loader also handles special cases like converting scientific notation strings to float values.

Sources: [easyeditor/models/emmet/emmet_hparams.py:1-62](), [easyeditor/models/lora/lora_hparams.py:1-44](), [steer/utils/hparams.py:1-36]()

## Applying Editing Methods with Configurations

For methods like LoRA, the hyperparameters directly influence the implementation:

```python
# Using hyperparameters to configure the model
peft_config = Config(
    task_type=TaskType.CAUSAL_LM,
    inference_mode=False,
    r=hparams.rank,                         # From configuration
    lora_alpha=hparams.lora_alpha,          # From configuration
    lora_dropout=hparams.lora_dropout,      # From configuration
    layers_to_transform=hparams.layers,     # From configuration
    target_modules=hparams.target_modules   # From configuration
)
```

LoRA editing can use different optimization parameters:

```python
# Optimizer configuration from hyperparameters
opt = torch.optim.Adam(
    peft_model.parameters(),
    lr=hparams.lr,                          # From configuration
    weight_decay=hparams.weight_decay,      # From configuration
)
```

Sources: [easyeditor/models/lora/lora_main.py:1-380]()

## Recommended Hardware Setup

Based on the configurations, EasyEdit has the following recommended hardware specifications:

| Component | Recommendation |
|-----------|---------------|
| GPU | At least one NVIDIA GPU with 16+ GB VRAM |
| CPU | 8+ cores for data preprocessing |
| RAM | 32+ GB for larger models |
| Storage | 100+ GB for model weights and datasets |
| CUDA | Compatible with PyTorch 2.0.1 |

Larger models like LLaMA-7B, GPT-J-6B, or Qwen-7B may require multiple GPUs or model parallelism.

## Common Configuration Patterns

Based on the example files, here are some common configuration patterns:

1. **Model-specific configurations** - Different parameters for different model architectures
2. **Task-specific configurations** - Different settings for different editing scenarios
3. **Nested configurations** - Main config files that reference other specialized config files
4. **Output directory structures** - Organized by model, dataset, and algorithm

These patterns help maintain a clean separation between different configuration aspects while allowing for flexible combinations of models, methods, and tasks.

---

