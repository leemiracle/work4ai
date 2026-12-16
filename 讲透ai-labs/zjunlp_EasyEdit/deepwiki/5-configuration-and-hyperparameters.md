<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · page 5 Configuration and Hyperparameters · fetched 2026-11-19 -->

# Hyperparameter Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyeditor/dataset/counterfact.py](easyeditor/dataset/counterfact.py)
- [easyeditor/editors/editor.py](easyeditor/editors/editor.py)
- [easyeditor/evaluate/__init__.py](easyeditor/evaluate/__init__.py)
- [easyeditor/evaluate/evaluate.py](easyeditor/evaluate/evaluate.py)
- [easyeditor/evaluate/evaluate_utils.py](easyeditor/evaluate/evaluate_utils.py)
- [edit.py](edit.py)
- [examples/run_knowedit_llama2.py](examples/run_knowedit_llama2.py)
- [hparams/MEND/llama-7b.yaml](hparams/MEND/llama-7b.yaml)
- [hparams/Steer/config.yaml](hparams/Steer/config.yaml)
- [hparams/Steer/experiment_hparams/safe/gemma/gemma_config.yaml](hparams/Steer/experiment_hparams/safe/gemma/gemma_config.yaml)
- [hparams/Steer/experiment_hparams/safe/qwen/qwen_config.yaml](hparams/Steer/experiment_hparams/safe/qwen/qwen_config.yaml)
- [hparams/Steer/experiment_hparams/sentiment/gemma/gemma_config.yaml](hparams/Steer/experiment_hparams/sentiment/gemma/gemma_config.yaml)
- [hparams/Steer/experiment_hparams/sentiment/qwen/qwen_config.yaml](hparams/Steer/experiment_hparams/sentiment/qwen/qwen_config.yaml)
- [hparams/Steer/vector_apply.yaml](hparams/Steer/vector_apply.yaml)
- [hparams/Steer/vector_generate.yaml](hparams/Steer/vector_generate.yaml)
- [steer/vector_generators/vector_generators.py](steer/vector_generators/vector_generators.py)

</details>



This page documents the hyperparameter configuration system in EasyEdit, which controls how different knowledge editing and model steering methods behave. For information about implementing custom editing methods, see [Custom Editing Methods](#6.1). For details on which models are supported by different methods, see [Model Compatibility](#6.3).

## Overview

EasyEdit uses a structured hyperparameter configuration system based on YAML files to define method-specific parameters. Each editing method requires different hyperparameters that control aspects like learning rates, layer selection, optimization steps, and model-specific settings.

```mermaid
flowchart TD
    subgraph "Hyperparameter System"
        YAML["YAML Config Files\n(/hparams directory)"] --> |loaded by| HPC["HyperParams Classes"]
        HPC --> |used by| EM["Editing Methods"]
        EM --> |modify| LLM["Large Language Models"]
    end
    
    subgraph "Method-Specific Configs"
        YAML --> MEND["MEND Configs"]
        YAML --> ROME["ROME/R-ROME Configs"]
        YAML --> EMMET["EMMET Configs"]
        YAML --> LORA["LoRA Configs"]
        YAML --> OTHER["Other Methods"]
    end
    
    HPC --> MENDP["MENDHyperParams"]
    HPC --> ROMEP["ROMEHyperParams"]
    HPC --> EMMETP["EMMETHyperParams"]
    HPC --> LORAP["LoRAHyperParams"]
    HPC --> OTHERP["Other HyperParams"]
```

Sources: [easyeditor/models/emmet/emmet_hparams.py:1-62](), [easyeditor/models/lora/lora_hparams.py:1-44]()

## Hyperparameter Loading Process

EasyEdit uses dataclasses derived from the base `HyperParams` class to represent hyperparameters for each method. These classes provide a `from_hparams` method that loads parameters from YAML configuration files.

```mermaid
sequenceDiagram
    participant Editor as BaseEditor
    participant HParams as HyperParams Class
    participant YAML as YAML Config File
    
    Editor->>HParams: from_hparams(path)
    HParams->>YAML: Open and read YAML file
    YAML-->>HParams: Raw configuration dictionary
    HParams->>HParams: Validate configuration
    HParams->>HParams: Convert scientific notation
    HParams-->>Editor: Instantiated HyperParams object
    Editor->>Editor: Configure editing method
```

Sources: [easyeditor/models/emmet/emmet_hparams.py:49-61](), [easyeditor/models/lora/lora_hparams.py:31-43]()

## Core Hyperparameter Types

EasyEdit organizes hyperparameters into several categories based on the editing method type:

| Category | Description | Example Methods | Key Hyperparameters |
|----------|-------------|-----------------|---------------------|
| Memory-based | Store and retrieve knowledge | SERAC, IKE, GRACE, MELO, WISE | Memory size, retrieval settings |
| Meta-learning | Learn to edit models | MEND, InstructEdit, MALMEN | Inner params, learning rates, MLP settings |
| Locate-then-edit | Locate and modify parameters | ROME, R-ROME, EMMET, MEMIT | Layer selection, module templates, optimization settings |
| Fine-tuning | Adapt model weights | LoRA, AdaLoRA | Rank, target modules, optimization steps |
| Steering | Guide model behavior | CAA, LM-Steer | Steering vector configuration |

Sources: [hparams/EMMET/gpt-j-6B.yaml:1-29](), [hparams/LoRA/llama-7b.yaml:1-18](), [hparams/MEND/minigpt4.yaml:1-81]()

## Common Hyperparameters

Certain hyperparameters are common across most editing methods:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `device` | GPU device ID | `0` |
| `model_name` | Path or HF identifier of model | `"./hugging_cache/llama-2-7b"` |
| `alg_name` | Editing algorithm name | `"EMMET"`, `"LoRA"`, `"MEND"` |
| `batch_size` | Batch size for training | `1` or `128` |
| `max_length` | Maximum sequence length | `30` or `40` |
| `model_parallel` | Whether to use model parallelism | `false` |

Sources: [hparams/EMMET/gpt-j-6B.yaml:25-28](), [hparams/LoRA/llama-7b.yaml:1-4](), [hparams/MEND/minigpt4.yaml:1-5]()

## Method-Specific Hyperparameters

### Locate-then-edit Methods (ROME, EMMET)

These methods locate specific parameters in the model and directly modify them:

```mermaid
flowchart LR
    subgraph "EMMET/ROME Hyperparameters"
        direction TB
        L["layers"] --> |specify| TL["Target Layers"]
        FT["fact_token"] --> |determines| TS["Token Selection"]
        V["v_*"] --> |control| OPT["Optimization\n(steps, lr, loss_layer)"]
        M["mom2_*"] --> |configure| MA["Model Statistics"]
        R["rewrite_module_tmp"] --> |define| MT["Module Templates"]
    end
    
    subgraph "Layer Structure"
        direction TB
        TL --> LM["layer_module_tmp"]
        LM --> MM["mlp_module_tmp"]
        LM --> AM["attn_module_tmp"]
    end
    
    TL --> |modify| RW["rewrite_module_tmp"]
```

Key hyperparameters include:
- `layers`: List of layer indices to edit
- `fact_token`: Token selection strategy (`"subject_last"`, `"subject_first"`, etc.)
- `v_num_grad_steps`: Number of gradient steps for optimization
- `v_lr`: Learning rate for vector optimization
- `rewrite_module_tmp`: Template for the module to rewrite
- `mom2_dataset`: Dataset for second moment statistics (e.g., `"wikipedia"`)

Sources: [hparams/EMMET/gpt-j-6B.yaml:1-29](), [hparams/EMMET/llama-7b.yaml:1-29](), [hparams/R-ROME/gpt2-xl.yaml:1-28]()

### Fine-tuning Methods (LoRA)

LoRA and AdaLoRA use low-rank adaptation to efficiently fine-tune models:

```mermaid
flowchart TD
    subgraph "LoRA Hyperparameters"
        direction TB
        LT["lora_type"] --> |selects| TYPE["LoRA or AdaLoRA"]
        R["rank"] --> |defines| DIM["Rank Dimension"]
        TM["target_modules"] --> |target| MODS["Model Modules"]
        LA["lora_alpha"] --> |scales| ADAPT["Adaptation Strength"]
        NS["num_steps"] --> |controls| TRAIN["Training Duration"]
    end
    
    subgraph "Training Process"
        direction LR
        LR["lr"] --> OPT["Optimizer"]
        WD["weight_decay"] --> OPT
        OPT --> UP["Parameter Updates"]
    end
    
    TYPE --> |configures| Config["LoraConfig/AdaLoraConfig"]
    Config --> PEFT["PEFT Model Wrapper"]
```

Key hyperparameters include:
- `lora_type`: Type of LoRA adaptation (`"lora"` or `"adalora"`)
- `target_modules`: List of module names to apply LoRA to (e.g., `["q_proj", "v_proj"]`)
- `rank`: Dimensionality of low-rank update
- `lora_alpha`: Scaling factor for LoRA updates
- `num_steps`: Number of optimization steps
- `lr`: Learning rate

Sources: [hparams/LoRA/llama-7b.yaml:1-18](), [hparams/LoRA/gpt2-xl.yaml:1-18](), [easyeditor/models/lora/lora_main.py:11-43]()

### Meta-learning Methods (MEND)

MEND uses learned update directions to efficiently edit knowledge:

```mermaid
flowchart TD
    subgraph "MEND Hyperparameters"
        direction TB
        IP["inner_params"] --> |specify| TP["Target Parameters"]
        R["rank"] --> |defines| RD["Rank Dimension"]
        MLC["mlp_class"] --> |selects| MLPType["MLP Architecture"]
    end
    
    subgraph "Learning Rates"
        direction LR
        LR["lr"] --> OPT["Base Learning Rate"]
        ELR["edit_lr"] --> OPT1["Edit Learning Rate"]
        LRLR["lr_lr"] --> OPT2["Meta Learning Rate"]
    end
    
    subgraph "Loss Weights"
        CE["cedit"] --> Loss["Loss Function"]
        CL["cloc"] --> Loss
        CB["cbase"] --> Loss
    end
    
    TP --> Edit["Edit Process"]
    OPT --> Edit
    OPT1 --> Edit
    OPT2 --> Edit
    Loss --> Edit
```

Key hyperparameters include:
- `inner_params`: List of model parameters to edit
- `lr`, `edit_lr`, `lr_lr`: Different learning rates for the optimization process
- `cedit`, `cloc`, `cbase`: Coefficients for different loss components
- `rank`: Dimensionality of edit
- `mlp_class`: MLP architecture to use
- `max_iters`: Maximum number of training iterations

Sources: [hparams/MEND/minigpt4.yaml:1-81](), [hparams/TRAINING/MEND/llama3-8B.yaml:1-72]()

## Hyperparameter Optimization

When working with EasyEdit, it's important to select appropriate hyperparameters for your specific model and editing scenario. The framework provides default configurations for common models, but you may need to adjust these for your use case.

Key considerations for hyperparameter selection:

1. **Model Architecture**: Different models (GPT-2, LLaMA, etc.) require different hyperparameter settings
2. **Editing Method**: Each method has unique hyperparameters that control its behavior
3. **Editing Task**: The nature of the knowledge edits may affect optimal hyperparameter values
4. **Computational Resources**: Parameters like batch size and device allocation depend on available hardware

## Example: Configuring LoRA for Different Models

The framework includes example configurations for LoRA across different models:

| Model | Target Modules | Rank | Learning Rate | Steps |
|-------|----------------|------|--------------|-------|
| LLaMA-7B | `["q_proj", "v_proj"]` | 8 | 5e-3 | 70 |
| GPT2-XL | `["c_attn"]` | 8 | 5e-3 | 30 |

Sources: [hparams/LoRA/llama-7b.yaml:1-18](), [hparams/LoRA/gpt2-xl.yaml:1-18]()

## Implementation Details

EasyEdit implements hyperparameter loading through the `from_hparams` class method in each `HyperParams` subclass. This method:

1. Loads the YAML configuration file
2. Validates the configuration against the expected parameters
3. Converts values in scientific notation to floating point
4. Initializes the hyperparameter object

For example, in the `EMMETHyperParams` class:

```python
@classmethod
def from_hparams(cls, hparams_name_or_path: str):
    if '.yaml' not in hparams_name_or_path:
        hparams_name_or_path = hparams_name_or_path + '.yaml'

    with open(hparams_name_or_path, "r") as stream:
        config = yaml.safe_load(stream)
        config = super().construct_float_from_scientific_notation(config)

    assert (config and config['alg_name'] == 'EMMET') or print(f'EMMETHyperParams cannot load from {hparams_name_or_path}, '
                                             f'alg_name is {config["alg_name"]} ')
    return cls(**config)
```

Sources: [easyeditor/models/emmet/emmet_hparams.py:49-61](), [easyeditor/models/lora/lora_hparams.py:31-43]()

## Practical Application

When using EasyEdit, you typically specify the hyperparameter file path when initializing an editor:

```python
editor = BaseEditor(
    model_name="llama-7b",
    hparams_name="./hparams/LoRA/llama-7b.yaml",
    device="cuda:0"
)
```

The editor then loads the appropriate hyperparameters using the corresponding `HyperParams` subclass based on the `alg_name` specified in the YAML file.

For LoRA specifically, hyperparameters control how the PEFT model wrapper is initialized:

```python
peft_config = Config(
    task_type=TaskType.CAUSAL_LM,
    inference_mode=False,
    r=hparams.rank,
    lora_alpha=hparams.lora_alpha, 
    lora_dropout=hparams.lora_dropout,
    layers_to_transform=hparams.layers if len(hparams.layers) > 0 else None,
    target_modules=hparams.target_modules
)
```

Sources: [easyeditor/models/lora/lora_main.py:61-69]()

---

