<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LlamaFactory · page 3 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/model_args.py](src/llamafactory/hparams/model_args.py)
- [src/llamafactory/hparams/parser.py](src/llamafactory/hparams/parser.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/model/loader.py](src/llamafactory/model/loader.py)
- [src/llamafactory/model/patcher.py](src/llamafactory/model/patcher.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)

</details>



## Purpose and Scope

The Configuration System is the central nervous system of LlamaFactory, responsible for parsing, validating, and routing all user-specified parameters to the appropriate subsystems. This document covers the argument parsing pipeline, the primary argument types, validation logic, and configuration flow.

For details on specific argument categories and their parameters, see [Argument Types and Validation](#3.1). For practical examples of creating configuration files, see [Configuration Files (YAML/JSON)](#3.2).

---

## System Overview

The configuration system processes user inputs from three entry points (CLI, Web UI, API) and transforms them into typed, validated argument objects that control all aspects of training and inference.

### Configuration Flow Diagram

```mermaid
graph TB
    subgraph "Input_Sources"
        CLI["llamafactory-cli<br/>Command Line Args"]
        YAML["YAML/JSON Files<br/>sys.argv[1]"]
        WebUI["Web UI<br/>Gradio Components"]
        Direct["Direct Dict/List<br/>Python API"]
    end
    
    subgraph "Entry_Functions"
        ReadArgs["read_args()<br/>parser.py:85-99"]
        GetTrain["get_train_args()<br/>parser.py:343-570"]
        GetInfer["get_infer_args()<br/>parser.py:573-620"]
    end
    
    subgraph "Core_Parser"
        HfParser["HfArgumentParser<br/>(transformers)"]
        ParseDict["parse_dict()<br/>for dict inputs"]
        ParseArgs["parse_args_into_dataclasses()<br/>for list inputs"]
    end
    
    subgraph "Argument_Classes"
        ModelArgs["ModelArguments<br/>model_args.py:510"]
        DataArgs["DataArguments<br/>data_args.py"]
        TrainArgs["TrainingArguments<br/>training_args.py:143"]
        FineArgs["FinetuningArguments<br/>finetuning_args.py"]
        GenArgs["GeneratingArguments<br/>generating_args.py"]
    end
    
    subgraph "Validation_Logic"
        VerifyModel["_verify_model_args()<br/>parser.py:180-213"]
        Trackio["_verify_trackio_args()<br/>parser.py:119-164"]
        Constraints["Stage Constraint Validation<br/>parser.py:355-454"]
    end
    
    CLI --> ReadArgs
    YAML --> ReadArgs
    WebUI --> Direct
    Direct --> GetTrain
    ReadArgs --> GetTrain
    ReadArgs --> GetInfer
    
    GetTrain --> HfParser
    GetInfer --> HfParser
    
    HfParser --> ParseDict
    HfParser --> ParseArgs
    
    ParseDict --> ModelArgs
    ParseDict --> DataArgs
    ParseDict --> TrainArgs
    ParseDict --> FineArgs
    ParseDict --> GenArgs
    
    ModelArgs --> VerifyModel
    TrainArgs --> Trackio
    VerifyModel --> Constraints
```

**Sources:** [src/llamafactory/hparams/parser.py:85-164](), [src/llamafactory/hparams/parser.py:343-570]()

---

## Argument Types

LlamaFactory organizes configuration into five primary typed argument classes. These classes use Python's `@dataclass` decorator and often inherit from specialized mixins or HuggingFace base classes.

### Argument Class Hierarchy

```mermaid
graph TB
    subgraph "Compositional_Arguments"
        ModelArgs["ModelArguments<br/>model_args.py:510"]
        BaseModel["BaseModelArguments<br/>model_args.py:35"]
        Quant["QuantizationArguments<br/>model_args.py:228"]
        Proc["ProcessorArguments<br/>model_args.py:317"]
        Export["ExportArguments<br/>model_args.py:431"]
        
        ModelArgs --> BaseModel
        ModelArgs --> Quant
        ModelArgs --> Proc
        ModelArgs --> Export
    end
    
    subgraph "Training_Arguments_Inheritance"
        TrainingArgs["TrainingArguments<br/>training_args.py:143"]
        BaseTrain["BaseTrainingArguments<br/>(Seq2SeqTrainingArguments)"]
        RayArgs["RayArguments<br/>training_args.py:40"]
        Fp8Args["Fp8Arguments<br/>training_args.py:120"]
        ProfilerArgs["ProfilerArguments<br/>training_args.py:68"]
        
        TrainingArgs --> BaseTrain
        TrainingArgs --> RayArgs
        TrainingArgs --> Fp8Args
        TrainingArgs --> ProfilerArgs
    end

    subgraph "Parsing_Groups"
        TRAIN_ARGS["_TRAIN_ARGS<br/>parser.py:50"]
        TRAIN_ARGS --> ModelArgs
        TRAIN_ARGS --> DataArgs["DataArguments"]
        TRAIN_ARGS --> TrainingArgs
        TRAIN_ARGS --> FineArgs["FinetuningArguments"]
        TRAIN_ARGS --> GenArgs["GeneratingArguments"]
    end
```

**Sources:** [src/llamafactory/hparams/parser.py:50-55](), [src/llamafactory/hparams/model_args.py:35-546](), [src/llamafactory/hparams/training_args.py:40-143]()

### Key Argument Responsibilities

| Argument Type | Primary Responsibility | Example Parameters |
|--------------|----------------------|-------------------|
| `ModelArguments` | Model selection, loading, quantization, and engine config | `model_name_or_path`, `adapter_name_or_path`, `quantization_bit` |
| `DataArguments` | Dataset selection, templates, and preprocessing | `dataset`, `template`, `cutoff_len`, `packing` |
| `TrainingArguments` | Optimization, distributed training, and Ray config | `learning_rate`, `deepspeed`, `ray_num_workers`, `fp8` |
| `FinetuningArguments` | Tuning method (LoRA/Full) and training stage | `finetuning_type`, `stage`, `lora_target`, `pissa_init` |
| `GeneratingArguments` | Inference and evaluation generation strategy | `temperature`, `top_p`, `max_new_tokens` |

**Sources:** [src/llamafactory/hparams/parser.py:50-55](), [src/llamafactory/hparams/finetuning_args.py:19-202]()

---

## Configuration Files and Overrides

LlamaFactory supports YAML and JSON configuration files. The system uses `OmegaConf` to handle loading and merging.

### File Loading Logic
The `read_args` function determines how to process inputs based on file extensions [src/llamafactory/hparams/parser.py:85-99]():
1. **YAML/YML**: Loaded via `OmegaConf.load()`.
2. **JSON**: Loaded via `json.load()` and wrapped in `OmegaConf`.
3. **CLI Overrides**: Arguments provided after the config file (e.g., `llamafactory-cli train config.yaml learning_rate=1e-5`) are merged into the configuration using `OmegaConf.merge()`.

### Example YAML Configuration
```yaml
model_name_or_path: meta-llama/Llama-3-8B-Instruct
stage: sft
do_train: true
finetuning_type: lora
lora_target: all
dataset: identity,alpaca_en_demo
template: llama3
cutoff_len: 1024
output_dir: saves/Llama-3-8B/lora/sft
per_device_train_batch_size: 2
learning_rate: 1.0e-4
num_train_epochs: 3.0
fp16: true
```

For more examples, see [Configuration Files (YAML/JSON)](#3.2).

---

## Validation and Post-Processing

Validation is performed to ensure hardware compatibility and logical consistency between arguments.

### Validation Phases
1. **Model & Finetuning Check**: Verifies that adapters are only used with LoRA and that quantization is applied correctly [src/llamafactory/hparams/parser.py:185-196]().
2. **Trackio/Reporting Check**: Ensures required fields like `--project` are present when using specific experiment trackers [src/llamafactory/hparams/parser.py:119-164]().
3. **Stage Constraints**: Enforces stage-specific rules (e.g., `predict_with_generate` is primarily for SFT/PPO) [src/llamafactory/hparams/parser.py:355-366]().
4. **Distributed Training**: Validates optimizer compatibility (like GaLore or BAdam) with distributed modes [src/llamafactory/hparams/parser.py:424-438]().

### Automatic Post-Processing
The parser automatically derives several values to simplify user configuration [src/llamafactory/hparams/parser.py:551-559]():
- **Compute DType**: Sets `compute_dtype` to `torch.bfloat16` if `bf16` is enabled, otherwise `torch.float16` if `fp16` is enabled.
- **Model Max Length**: Automatically syncs `model_max_length` with the provided `cutoff_len`.
- **Device Mapping**: Configures the default `device_map` based on the current available hardware (CUDA, NPU, etc.).

**Sources:** [src/llamafactory/hparams/parser.py:180-454](), [src/llamafactory/hparams/parser.py:551-559]()

---

## Advanced Features

### Ray Integration
LlamaFactory supports distributed training via Ray. `RayArguments` manages worker counts and initialization parameters [src/llamafactory/hparams/training_args.py:40-66](). When `use_ray` is detected, the system shifts to a Ray-specific training function [src/llamafactory/train/tuner.py:151-154]().

### Megatron-Core Adapter (MCA)
For users requiring Megatron-core optimizations, setting the `USE_MCA` environment variable switches the configuration system to use `McaTrainingArguments` [src/llamafactory/hparams/training_args.py:26-36](). This also updates the `_TRAIN_MCA_ARGS` group in the parser [src/llamafactory/hparams/parser.py:63-79]().

**Sources:** [src/llamafactory/hparams/training_args.py:26-66](), [src/llamafactory/hparams/parser.py:63-79](), [src/llamafactory/train/tuner.py:146-157]()

---

