<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LLaMA-Factory · page 4 Configuration System · fetched 2026-11-26 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/hparams/model_args.py](src/llamafactory/hparams/model_args.py)
- [src/llamafactory/hparams/parser.py](src/llamafactory/hparams/parser.py)
- [src/llamafactory/model/loader.py](src/llamafactory/model/loader.py)
- [src/llamafactory/model/patcher.py](src/llamafactory/model/patcher.py)

</details>



The configuration system in LLaMA Factory provides a unified interface for specifying all training, inference, and evaluation parameters. It supports multiple input formats (YAML files, JSON files, CLI arguments, Python dictionaries) and performs comprehensive validation and post-processing to ensure consistent behavior across different execution modes.

For detailed information about individual argument fields, see [Argument Classes](#4.1). For YAML configuration structure and examples, see [YAML Configuration Files](#4.2).

## Configuration Sources

LLaMA Factory accepts configuration from multiple sources, which are processed in priority order:

| Source | Format | Use Case | Example |
|--------|--------|----------|---------|
| YAML file | `.yaml` or `.yml` | Primary configuration method, supports comments | `llamafactory-cli train config.yaml` |
| JSON file | `.json` | Alternative structured format | `llamafactory-cli train config.json` |
| CLI arguments | Command-line flags | Override specific parameters | `llamafactory-cli train config.yaml --learning_rate 1e-4` |
| Python dict | Dictionary object | Programmatic API usage | `get_train_args(args={"model_name_or_path": "..."})` |

When a file path is provided as the first argument, the system automatically detects the format by file extension. CLI arguments provided after the file path override values from the file using `OmegaConf` merging [src/llamafactory/hparams/parser.py:108-117]().

**Sources:** [src/llamafactory/hparams/parser.py:103-118]()

## Parsing Flow

The configuration parsing process transforms user-provided parameters into validated dataclass instances:

```mermaid
graph TB
    Input["User Input<br/>(YAML/JSON/CLI/dict)"]
    
    ReadArgs["read_args()<br/>parser.py:103-118"]
    DetectFormat{"File Format?"}
    
    LoadYAML["OmegaConf.load()<br/>Parse YAML/JSON"]
    MergeCLI["OmegaConf.merge()<br/>Override with CLI args"]
    UseCLI["Parse CLI args directly"]
    UseDict["Use dict directly"]
    
    HfParser["HfArgumentParser<br/>transformers library"]
    ParseDict["parse_dict()<br/>from dict"]
    ParseCLI["parse_args_into_dataclasses()<br/>from CLI"]
    
    Dataclasses["Argument Dataclasses<br/>ModelArguments<br/>DataArguments<br/>TrainingArguments<br/>FinetuningArguments<br/>GeneratingArguments"]
    
    Validation["Validation & Post-Processing<br/>get_train_args(): 254-469<br/>get_infer_args(): 472-504<br/>get_eval_args(): 507-525"]
    
    Verified["Verified Configuration<br/>Ready for use"]
    
    Input --> ReadArgs
    ReadArgs --> DetectFormat
    
    DetectFormat -->|".yaml/.yml"| LoadYAML
    DetectFormat -->|".json"| LoadYAML
    DetectFormat -->|CLI args| UseCLI
    DetectFormat -->|dict| UseDict
    
    LoadYAML --> MergeCLI
    MergeCLI --> ParseDict
    UseCLI --> ParseCLI
    UseDict --> ParseDict
    
    ParseDict --> HfParser
    ParseCLI --> HfParser
    
    HfParser --> Dataclasses
    Dataclasses --> Validation
    Validation --> Verified
```

**Diagram: Configuration Parsing Flow**

The parsing process begins with `read_args()`, which detects the input format and normalizes it [src/llamafactory/hparams/parser.py:103-118](). For file-based configurations, `OmegaConf` loads the file and merges any CLI overrides [src/llamafactory/hparams/parser.py:111](). The normalized configuration is then passed to HuggingFace's `HfArgumentParser`, which deserializes values into strongly-typed dataclass fields [src/llamafactory/hparams/parser.py:120-134](). Finally, stage-specific validation functions check argument compatibility and apply post-processing.

**Sources:** [src/llamafactory/hparams/parser.py:103-134](), [src/llamafactory/hparams/parser.py:230-246]()

## Argument Class Architecture

LLaMA Factory organizes configuration into specialized dataclasses, each responsible for a distinct aspect of the system:

```mermaid
graph TB
    subgraph "Training Pipeline (_TRAIN_ARGS)"
        ModelArgs["ModelArguments<br/>model_args.py<br/>• model_name_or_path<br/>• quantization_bit<br/>• adapter_name_or_path<br/>• flash_attn"]
        DataArgs["DataArguments<br/>data_args.py<br/>• dataset<br/>• template<br/>• cutoff_len<br/>• packing"]
        TrainArgs["TrainingArguments<br/>training_args.py<br/>• learning_rate<br/>• num_train_epochs<br/>• output_dir"]
        FinetuneArgs["FinetuningArguments<br/>finetuning_args.py<br/>• stage (pt/sft/rm/ppo/dpo)<br/>• finetuning_type (lora/full)<br/>• lora_rank"]
        GenArgs["GeneratingArguments<br/>generating_args.py<br/>• temperature<br/>• top_p<br/>• max_new_tokens"]
    end
    
    subgraph "Inference Pipeline (_INFER_ARGS)"
        ModelArgs2["ModelArguments"]
        DataArgs2["DataArguments"]
        FinetuneArgs2["FinetuningArguments"]
        GenArgs2["GeneratingArguments"]
    end
    
    subgraph "Evaluation Pipeline (_EVAL_ARGS)"
        ModelArgs3["ModelArguments"]
        DataArgs3["DataArguments"]
        EvalArgs["EvaluationArguments<br/>evaluation_args.py<br/>• task<br/>• batch_size<br/>• n_shot"]
        FinetuneArgs3["FinetuningArguments"]
    end
    
    ParseTrain["_parse_train_args()<br/>parser.py:230-233"]
    ParseInfer["_parse_infer_args()<br/>parser.py:236-239"]
    ParseEval["_parse_eval_args()<br/>parser.py:242-245"]
    
    ParseTrain --> ModelArgs
    ParseTrain --> DataArgs
    ParseTrain --> TrainArgs
    ParseTrain --> FinetuneArgs
    ParseTrain --> GenArgs
    
    ParseInfer --> ModelArgs2
    ParseInfer --> DataArgs2
    ParseInfer --> FinetuneArgs2
    ParseInfer --> GenArgs2
    
    ParseEval --> ModelArgs3
    ParseEval --> DataArgs3
    ParseEval --> EvalArgs
    ParseEval --> FinetuneArgs3
```

**Diagram: Argument Class Organization by Pipeline**

The system defines three argument combinations for different use cases, specified at the module level:

| Constant | Classes | Purpose | Function |
|----------|---------|---------|----------|
| `_TRAIN_ARGS` | ModelArguments, DataArguments, TrainingArguments, FinetuningArguments, GeneratingArguments | Complete training configuration | `get_train_args()` |
| `_INFER_ARGS` | ModelArguments, DataArguments, FinetuningArguments, GeneratingArguments | Inference and API serving | `get_infer_args()` |
| `_EVAL_ARGS` | ModelArguments, DataArguments, EvaluationArguments, FinetuningArguments | Benchmark evaluation | `get_eval_args()` |

**Sources:** [src/llamafactory/hparams/parser.py:51-62](), [src/llamafactory/hparams/parser.py:254-469](), [src/llamafactory/hparams/parser.py:472-504](), [src/llamafactory/hparams/parser.py:507-525]()

### Core Argument Classes

Each dataclass is implemented as a Python `@dataclass` with `field()` descriptors providing metadata and defaults:

**ModelArguments** - Model loading and hardware configuration
- Model identifiers: `model_name_or_path`, `adapter_name_or_path` [src/llamafactory/hparams/model_args.py:38-52]()
- Quantization: `quantization_bit`, `quantization_type` [src/llamafactory/hparams/model_args.py:202-212]()
- Optimizations: `use_unsloth`, `enable_liger_kernel`, `flash_attn` [src/llamafactory/hparams/model_args.py:117-140]()
- Hardware: `compute_dtype`, `infer_backend` [src/llamafactory/hparams/model_args.py:165-181]()

**DataArguments** - Dataset selection and preprocessing
- Dataset specification: `dataset`, `eval_dataset`, `dataset_dir`
- Template: `template`, `tool_format`, `default_system`
- Tokenization: `cutoff_len`, `preprocessing_num_workers`
- Streaming: `streaming`, `buffer_size`, `packing`

**TrainingArguments** - Extends `Seq2SeqTrainingArguments` from transformers
- Optimizer: `learning_rate`, `lr_scheduler_type`, `warmup_ratio`
- Training loop: `num_train_epochs`, `max_steps`, `per_device_train_batch_size`
- Adds Ray support through `RayArguments` [src/llamafactory/hparams/training_args.py:26-78]() and Megatron Bridge support [src/llamafactory/hparams/megatron_bridge_args.py:20-80]().

**FinetuningArguments** - Training method configuration
- Stage selection: `stage` (pt, sft, rm, ppo, dpo, kto, orpo, simpo)
- Method: `finetuning_type` (lora, qlora, full, freeze, oft)
- LoRA: `lora_rank`, `lora_alpha`, `lora_target`, `lora_dropout`

**GeneratingArguments** - Inference sampling parameters
- Sampling: `temperature`, `top_p`, `top_k`, `do_sample`
- Generation: `max_new_tokens`, `num_beams`, `repetition_penalty`

**EvaluationArguments** - Benchmark evaluation settings
- Task specification: `task`, `task_dir`
- Execution: `batch_size`, `n_shot`, `save_dir`

## Validation and Post-Processing

After parsing, the configuration undergoes extensive validation and normalization through stage-specific entry points:

```mermaid
graph TB
    Parsed["Parsed Dataclasses"]
    
    GetArgs{"Entry Point?"}
    
    TrainValidation["get_train_args()<br/>parser.py:254-469"]
    InferValidation["get_infer_args()<br/>parser.py:472-504"]
    EvalValidation["get_eval_args()<br/>parser.py:507-525"]
    
    CommonChecks["Common Validation<br/>_verify_model_args(): 142-177<br/>_check_extra_dependencies(): 179-228"]
    
    VerifyModel["Model Argument Checks<br/>• Adapter compatibility<br/>• Quantization constraints<br/>• Fast tokenizer warnings"]
    
    CheckDeps["Dependency Checks<br/>• unsloth<br/>• liger-kernel<br/>• vllm/sglang<br/>• galore/apollo/badam"]
    
    StageChecks{"Stage-Specific<br/>Checks"}
    
    TrainChecks["Training Checks<br/>• predict_with_generate compatibility<br/>• RM/PPO restrictions<br/>• DeepSpeed validation<br/>• Dataset specification"]
    
    InferChecks["Inference Checks<br/>• Backend constraints<br/>• Adapter count limits"]
    
    EvalChecks["Evaluation Checks<br/>• Backend validation"]
    
    PostProcess["Post-Processing<br/>• Compute dtype assignment<br/>• Device map configuration<br/>• Resume from checkpoint"]
    
    Verified["Verified Configuration"]
    
    Parsed --> GetArgs
    
    GetArgs -->|"get_train_args()"| TrainValidation
    GetArgs -->|"get_infer_args()"| InferValidation
    GetArgs -->|"get_eval_args()"| EvalValidation
    
    TrainValidation --> CommonChecks
    InferValidation --> CommonChecks
    EvalValidation --> CommonChecks
    
    CommonChecks --> VerifyModel
    CommonChecks --> CheckDeps
    
    VerifyModel --> StageChecks
    CheckDeps --> StageChecks
    
    StageChecks -->|"Training"| TrainChecks
    StageChecks -->|"Inference"| InferChecks
    StageChecks -->|"Evaluation"| EvalChecks
    
    TrainChecks --> PostProcess
    InferChecks --> PostProcess
    EvalChecks --> PostProcess
    
    PostProcess --> Verified
```

**Diagram: Validation and Post-Processing Pipeline**

### Key Validation Rules

The validation system enforces numerous constraints to prevent incompatible configurations:

**Adapter and Quantization Constraints:**
```python
# From _verify_model_args() [src/llamafactory/hparams/parser.py:142-177]
if model_args.adapter_name_or_path is not None and finetuning_args.finetuning_type != "lora":
    raise ValueError("Adapter is only valid for the LoRA method.")

if model_args.quantization_bit is not None:
    if finetuning_args.finetuning_type not in ["lora", "oft"]:
        raise ValueError("Quantization is only compatible with the LoRA or OFT method.")
```

**Stage-Specific Restrictions:**
```python
# From get_train_args() [src/llamafactory/hparams/parser.py:254-469]
if finetuning_args.stage != "sft":
    if training_args.predict_with_generate:
        raise ValueError("`predict_with_generate` cannot be set as True except SFT.")

if finetuning_args.stage in ["rm", "ppo"] and training_args.load_best_model_at_end:
    raise ValueError("RM and PPO stages do not support `load_best_model_at_end`.")
```

**Sources:** [src/llamafactory/hparams/parser.py:142-177](), [src/llamafactory/hparams/parser.py:179-228](), [src/llamafactory/hparams/parser.py:262-448]()

### Post-Processing Operations

After validation, the system applies several automatic adjustments:

**Compute Dtype Assignment:**
```python
# Lines 450-453
if training_args.bf16 or finetuning_args.pure_bf16:
    model_args.compute_dtype = torch.bfloat16
elif training_args.fp16:
    model_args.compute_dtype = torch.float16
```

**Automatic Checkpoint Resumption:**
```python
# Lines 422-438
if (training_args.resume_from_checkpoint is None and training_args.do_train 
    and os.path.isdir(training_args.output_dir) and not training_args.overwrite_output_dir):
    last_checkpoint = get_last_checkpoint(training_args.output_dir)
    if last_checkpoint is not None:
        training_args.resume_from_checkpoint = last_checkpoint
        logger.info_rank0(f"Resuming training from {training_args.resume_from_checkpoint}.")
```

**Sources:** [src/llamafactory/hparams/parser.py:422-458]()

## Environment Variables

The configuration system respects several environment variables for behavioral control:

| Variable | Default | Purpose | Reference |
|----------|---------|---------|-----------|
| `LLAMAFACTORY_VERBOSITY` | `INFO` | Logging level (DEBUG, INFO, etc.) | [parser.py:184]() |
| `NPU_JIT_COMPILE` | `False` | Enable JIT compilation on NPU | [parser.py:193]() |
| `USE_MCA` | `False` | Enable Multi-head Control Adapter | [parser.py:64]() |
| `FORCE_TORCHRUN` | `False` | Enforce torchrun distributed launch | [parser.py:296]() |

**Sources:** [src/llamafactory/hparams/parser.py:64-104](), [src/llamafactory/hparams/parser.py:184-200]()

## Configuration Examples

### YAML File Configuration

The primary configuration method for LLaMA Factory:

```yaml
model_name_or_path: meta-llama/Meta-Llama-3-8B-Instruct
stage: sft
do_train: true
finetuning_type: lora
dataset: alpaca_en_demo
template: llama3
cutoff_len: 2048
output_dir: saves/llama3-8b/lora/sft
per_device_train_batch_size: 2
learning_rate: 5.0e-5
num_train_epochs: 3.0
bf16: true
```

### Python Dictionary Configuration

For programmatic usage:

```python
from llamafactory.hparams import get_train_args

args_dict = {
    "model_name_or_path": "meta-llama/Meta-Llama-3-8B",
    "stage": "sft",
    "do_train": True,
    "finetuning_type": "lora",
    "dataset": "alpaca_en_demo",
    "template": "llama3",
    "output_dir": "output",
    "learning_rate": 5e-5,
}

model_args, data_args, training_args, finetuning_args, generating_args = get_train_args(args_dict)
```

**Sources:** [src/llamafactory/hparams/parser.py:124-125](), [src/llamafactory/hparams/parser.py:254-256]()

---

