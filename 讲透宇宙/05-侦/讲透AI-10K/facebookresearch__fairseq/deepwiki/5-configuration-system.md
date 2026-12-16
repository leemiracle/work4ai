<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/fairseq · page 5 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fairseq/criterions/__init__.py](fairseq/criterions/__init__.py)
- [fairseq/criterions/composite_loss.py](fairseq/criterions/composite_loss.py)
- [fairseq/criterions/ctc.py](fairseq/criterions/ctc.py)
- [fairseq/criterions/label_smoothed_cross_entropy_with_rdrop.py](fairseq/criterions/label_smoothed_cross_entropy_with_rdrop.py)
- [fairseq/criterions/model_criterion.py](fairseq/criterions/model_criterion.py)
- [fairseq/criterions/speech_to_speech_criterion.py](fairseq/criterions/speech_to_speech_criterion.py)
- [fairseq/dataclass/__init__.py](fairseq/dataclass/__init__.py)
- [fairseq/dataclass/configs.py](fairseq/dataclass/configs.py)
- [fairseq/dataclass/constants.py](fairseq/dataclass/constants.py)
- [fairseq/dataclass/utils.py](fairseq/dataclass/utils.py)
- [fairseq/logging/progress_bar.py](fairseq/logging/progress_bar.py)
- [fairseq/models/__init__.py](fairseq/models/__init__.py)
- [fairseq/models/distributed_fairseq_model.py](fairseq/models/distributed_fairseq_model.py)
- [fairseq/optim/__init__.py](fairseq/optim/__init__.py)
- [fairseq/optim/lr_scheduler/__init__.py](fairseq/optim/lr_scheduler/__init__.py)
- [fairseq/registry.py](fairseq/registry.py)
- [fairseq/tasks/__init__.py](fairseq/tasks/__init__.py)
- [fairseq_cli/train.py](fairseq_cli/train.py)

</details>



Fairseq's configuration system is a comprehensive framework for managing the numerous settings required for training and using sequence models. This page documents how configuration is defined, processed, and used throughout the codebase. The system supports both command-line arguments and configuration files, with a seamless conversion between different formats.

## Core Concepts

Fairseq's configuration system is built on three main pillars:

1. **Dataclass-based configuration** - Structured configuration classes using Python dataclasses
2. **Registry pattern** - Component registration and discovery
3. **Hydra/OmegaConf integration** - Powerful configuration composition and validation

```mermaid
graph TD
    CLI["Command Line Arguments"] --> ArgParser["Argument Parser"]
    ArgParser --> Namespace["Argparse Namespace"]
    Namespace --> Converter["convert_namespace_to_omegaconf()"]
    Converter --> OmegaConfig["OmegaConf DictConfig"]
    
    OmegaConfig --> TaskSetup["tasks.setup_task()"]
    OmegaConfig --> ModelBuild["models.build_model()"]
    OmegaConfig --> CritBuild["criterions.build_criterion()"]
    OmegaConfig --> OptBuild["optimizers.build_optimizer()"]
    
    TaskSetup --> Task["FairseqTask Instance"]
    ModelBuild --> Model["Model Instance"]
    CritBuild --> Criterion["Criterion Instance"]
    OptBuild --> Optimizer["Optimizer Instance"]
```

Sources: [fairseq_cli/train.py:45-100](fairseq_cli/train.py:45-100), [fairseq/dataclass/utils.py:386-450](fairseq/dataclass/utils.py:386-450)

## Configuration Classes Hierarchy

The core of Fairseq's configuration system is the `FairseqDataclass` base class, which extends Python's dataclasses with additional functionality for accessing attributes and metadata.

```mermaid
classDiagram
    class FairseqDataclass {
        +_name: Optional[str]
        +_get_all_attributes() List[str]
        +_get_meta(attribute_name, meta, default) Any
        +_get_default(attribute_name) Any
        +_get_type(attribute_name) Any
        +_get_help(attribute_name) Any
    }
    
    FairseqDataclass <|-- CommonConfig
    FairseqDataclass <|-- DistributedTrainingConfig
    FairseqDataclass <|-- DatasetConfig
    FairseqDataclass <|-- OptimizationConfig
    FairseqDataclass <|-- CheckpointConfig
    FairseqDataclass <|-- GenerationConfig
    
    class CommonConfig {
        +no_progress_bar: bool
        +log_interval: int
        +seed: int
        +fp16: bool
    }
    
    class DatasetConfig {
        +max_tokens: Optional[int]
        +batch_size: Optional[int]
        +required_batch_size_multiple: int
    }
    
    class OptimizationConfig {
        +max_epoch: int
        +max_update: int
        +lr: List[float]
        +clip_norm: float
    }
    
    class CheckpointConfig {
        +save_dir: str
        +restore_file: str
        +save_interval: int
    }
```

Sources: [fairseq/dataclass/configs.py:27-47](fairseq/dataclass/configs.py:27-47), [fairseq/dataclass/configs.py:98-252](fairseq/dataclass/configs.py:98-252), [fairseq/dataclass/configs.py:255-461](fairseq/dataclass/configs.py:255-461), [fairseq/dataclass/configs.py:464-584](fairseq/dataclass/configs.py:464-584), [fairseq/dataclass/configs.py:588-640](fairseq/dataclass/configs.py:588-640), [fairseq/dataclass/configs.py:643-780](fairseq/dataclass/configs.py:643-780)

## Registry System

The registry system is a key part of Fairseq's architecture that links configuration with instantiable components. Each type of component (models, tasks, criterions, optimizers, etc.) has its own registry.

```mermaid
graph TD
    subgraph "Registry Setup"
        Setup["setup_registry()"] --> |Creates| RegFuncs["Registration Functions"]
        RegFuncs --> |Creates| RegDict["REGISTRY Dictionary"]
        RegFuncs --> |Creates| DCRegDict["DATACLASS_REGISTRY Dictionary"]
        RegFuncs --> |Creates| BuildFunc["build_X Function"]
    end
    
    subgraph "Component Registration"
        Decorator["@register_X(name, dataclass)"] --> |Decorates| Component["Component Class"]
        Component --> |Added to| RegDict
        Decorator --> |Registers| DataClass["Component Dataclass"]
        DataClass --> |Added to| DCRegDict
        DataClass --> |Added to| ConfigStore["Hydra ConfigStore"]
    end
    
    subgraph "Component Building"
        Config["Configuration Object"] --> BuildFunc
        BuildFunc --> |Looks up| RegDict
        BuildFunc --> |Looks up| DCRegDict
        BuildFunc --> |Creates| Instance["Component Instance"]
    end
```

The system uses several registries to track component implementations and their configurations:

| Registry Type | Component Registry | Dataclass Registry | Build Function |
|---------------|-------------------|-------------------|---------------|
| Models | `MODEL_REGISTRY` | `MODEL_DATACLASS_REGISTRY` | `build_model()` |
| Tasks | `TASK_REGISTRY` | `TASK_DATACLASS_REGISTRY` | `setup_task()` |
| Criterions | `CRITERION_REGISTRY` | `CRITERION_DATACLASS_REGISTRY` | `build_criterion()` |
| Optimizers | `OPTIMIZER_REGISTRY` | `OPTIMIZER_DATACLASS_REGISTRY` | `build_optimizer()` |
| LR Schedulers | `LR_SCHEDULER_REGISTRY` | `LR_SCHEDULER_DATACLASS_REGISTRY` | `build_lr_scheduler()` |

Sources: [fairseq/registry.py:17-104](fairseq/registry.py:17-104), [fairseq/models/__init__.py:33-38](fairseq/models/__init__.py:33-38), [fairseq/models/__init__.py:109-158](fairseq/models/__init__.py:109-158), [fairseq/tasks/__init__.py:19-22](fairseq/tasks/__init__.py:19-22), [fairseq/tasks/__init__.py:50-103](fairseq/tasks/__init__.py:50-103), [fairseq/criterions/__init__.py:18-25](fairseq/criterions/__init__.py:18-25), [fairseq/optim/__init__.py:29-34](fairseq/optim/__init__.py:29-34), [fairseq/optim/lr_scheduler/__init__.py:18-25](fairseq/optim/lr_scheduler/__init__.py:18-25)

## Configuration Processing

The flow of configuration from the command line to component initialization involves several key steps:

### 1. Command Line Parsing

Command line arguments are parsed using a specialized argument parser that understands Fairseq's component structure.

```mermaid
graph LR
    CLI["Command Line Arguments"] --> Parser["options.get_training_parser()"]
    Parser --> ParseArgs["options.parse_args_and_arch()"]
    ParseArgs --> Namespace["Argparse Namespace"]
```

### 2. Converting to OmegaConf

The argparse Namespace is converted to an OmegaConf DictConfig for structured access and validation.

```mermaid
graph TD
    Namespace["Argparse Namespace"] --> Convert["convert_namespace_to_omegaconf()"]
    Convert --> GetOverrides["override_module_args()"]
    GetOverrides --> Overrides["Overrides List"]
    Overrides --> Compose["Hydra compose()"]
    Compose --> OmegaConfig["OmegaConf DictConfig"]
    
    subgraph "Legacy Compatibility"
        Namespace --> LegacyModules["Module-specific args"]
        LegacyModules --> LegacyNamespace["Legacy Namespace Objects"]
        LegacyNamespace --> OmegaConfig
    end
```

A key function in this process is `convert_namespace_to_omegaconf()`, which:
1. Extracts overrides from the namespace
2. Uses Hydra's `compose()` function to create a structured config
3. Handles legacy argparse namespaces for backward compatibility

Sources: [fairseq/dataclass/utils.py:386-450](fairseq/dataclass/utils.py:386-450), [fairseq/dataclass/utils.py:305-364](fairseq/dataclass/utils.py:305-364)

### 3. Configuration Usage

The OmegaConf configuration is then used to set up various components of the system.

```mermaid
graph TD
    Config["OmegaConf Config"] --> Setup["Component Setup"]
    
    subgraph "Component Setup"
        TaskSetup["tasks.setup_task(cfg.task)"]
        ModelBuild["models.build_model(cfg.model)"]
        CritBuild["criterions.build_criterion(cfg.criterion)"]
        OptBuild["optimizers.build_optimizer(cfg.optimizer)"]
    end
    
    Setup --> Components["Component Instances"]
    Components --> Training["Training Loop"]
```

Sources: [fairseq_cli/train.py:86-101](fairseq_cli/train.py:86-101), [fairseq/models/__init__.py:56-106](fairseq/models/__init__.py:56-106), [fairseq/tasks/__init__.py:24-47](fairseq/tasks/__init__.py:24-47)

## Component Registration

Components in Fairseq register themselves with specific decorators that connect them to the configuration system.

### Model Registration

```python
@register_model("lstm")
class LSTMModel(FairseqEncoderDecoderModel):
    @classmethod
    def build_model(cls, cfg, task):
        # Implementation...
        return model

@register_model_architecture("lstm", "lstm_luong_wmt_en_de")
def lstm_luong_wmt_en_de(cfg):
    # Set architecture-specific defaults
    cfg.encoder_embed_dim = getattr(cfg.model, "encoder_embed_dim", 1000)
    # ...
```

### Task Registration

```python
@register_task("translation", dataclass=TranslationConfig)
class TranslationTask(FairseqTask):
    @classmethod
    def setup_task(cls, cfg, **kwargs):
        # Implementation...
        return task
```

### Criterion Registration

```python
@register_criterion("ctc", dataclass=CtcCriterionConfig)
class CtcCriterion(FairseqCriterion):
    def __init__(self, cfg, task):
        # Implementation...
```

Sources: [fairseq/criterions/ctc.py:71-73](fairseq/criterions/ctc.py:71-73), [fairseq/models/__init__.py:109-158](fairseq/models/__init__.py:109-158), [fairseq/models/__init__.py:161-206](fairseq/models/__init__.py:161-206)

## Using the Configuration System

### From Configuration to Component Instantiation

This diagram shows the complete flow from configuration specification to component instantiation:

```mermaid
graph TD
    CLI["Command Line Arguments"] --> ArgParser["Parser"]
    ArgParser --> Namespace["Namespace"]
    Namespace --> OmegaConf["OmegaConf Config"]
    
    OmegaConf --> |cfg.task| TaskName["Task Name"]
    TaskName --> TaskReg["TASK_REGISTRY Lookup"]
    TaskReg --> TaskClass["Task Class"]
    OmegaConf --> |cfg.task| TaskDC["TASK_DATACLASS_REGISTRY Lookup"]
    TaskDC --> TaskConfig["Task Configuration"]
    TaskClass --> |setup_task| TaskInstance["Task Instance"]
    TaskConfig --> TaskInstance
    
    OmegaConf --> |cfg.model| ModelName["Model Name"]
    ModelName --> ModelReg["MODEL_REGISTRY Lookup"]
    ModelReg --> ModelClass["Model Class"]
    OmegaConf --> |cfg.model| ModelDC["MODEL_DATACLASS_REGISTRY Lookup"]
    ModelDC --> ModelConfig["Model Configuration"]
    ModelClass --> |build_model| ModelInstance["Model Instance"]
    ModelConfig --> ModelInstance
    TaskInstance --> ModelInstance
    
    OmegaConf --> |cfg.criterion| CritName["Criterion Name"]
    CritName --> CritReg["CRITERION_REGISTRY Lookup"]
    CritReg --> CritClass["Criterion Class"]
    OmegaConf --> |cfg.criterion| CritDC["CRITERION_DATACLASS_REGISTRY Lookup"]
    CritDC --> CritConfig["Criterion Configuration"]
    CritClass --> |__init__| CritInstance["Criterion Instance"]
    CritConfig --> CritInstance
    TaskInstance --> CritInstance
```

Sources: [fairseq_cli/train.py:555-574](fairseq_cli/train.py:555-574), [fairseq/registry.py:34-66](fairseq/registry.py:34-66)

### Configuration Example

Here's an example showing how different parts of the configuration relate to each other:

```
# Command line:
fairseq-train data-bin/wmt14_en_de \
  --arch transformer_wmt_en_de \
  --optimizer adam --lr 0.0005 \
  --criterion label_smoothed_cross_entropy --label-smoothing 0.1 \
  --max-tokens 4096 --fp16

# Resulting configuration structure:
config
  task:
    _name: translation
    data: data-bin/wmt14_en_de
    source_lang: en
    target_lang: de
  
  model:
    _name: transformer
    encoder_embed_dim: 512
    encoder_ffn_embed_dim: 2048
    encoder_layers: 6
    decoder_embed_dim: 512
    decoder_ffn_embed_dim: 2048
    decoder_layers: 6
    
  criterion:
    _name: label_smoothed_cross_entropy
    label_smoothing: 0.1
    
  optimizer:
    _name: adam
    lr: [0.0005]
    
  dataset:
    max_tokens: 4096
    
  common:
    fp16: true
```

## Constants and Configuration Choices

Fairseq provides enumerations for common configuration choices, which provide validation and auto-completion in IDEs.

```python
# From fairseq/dataclass/constants.py
LOG_FORMAT_CHOICES = ChoiceEnum(["json", "none", "simple", "tqdm"])
DDP_BACKEND_CHOICES = ChoiceEnum([
    "c10d", "fully_sharded", "legacy_ddp", "no_c10d", "pytorch_ddp", "slowmo"
])
DATASET_IMPL_CHOICES = ChoiceEnum(["raw", "lazy", "cached", "mmap", "fasta", "huffman"])
# And more...
```

Sources: [fairseq/dataclass/constants.py:37-56](fairseq/dataclass/constants.py:37-56)

## Extending the Configuration System

To add a new component with its own configuration, you need to:

1. Create a dataclass extending `FairseqDataclass`
2. Register your component with the appropriate registry
3. Implement the required build/setup methods

For example, to add a new criterion:

```python
@dataclass
class MyCriterionConfig(FairseqDataclass):
    weight: float = field(default=1.0, metadata={"help": "loss weight"})
    # Other configuration options...

@register_criterion("my_criterion", dataclass=MyCriterionConfig)
class MyCriterion(FairseqCriterion):
    def __init__(self, cfg: MyCriterionConfig, task):
        super().__init__(task)
        self.weight = cfg.weight
        # Initialize other components...

    # Implement required methods...
```

Sources: [fairseq/criterions/model_criterion.py:22-33](fairseq/criterions/model_criterion.py:22-33), [fairseq/criterions/model_criterion.py:35-47](fairseq/criterions/model_criterion.py:35-47)

## Distributed Training Configuration

The configuration system has special handling for distributed training options, which are encapsulated in the `DistributedTrainingConfig` class.

```mermaid
graph TD
    CLI["fairseq-train ... --distributed-world-size 8"] --> Parse["Parse Args"]
    Parse --> Config["Configuration"]
    Config --> |cfg.distributed_training| DistConfig["DistributedTrainingConfig"]
    
    DistConfig --> DDPBackend["ddp_backend Selection"]
    DDPBackend --> |ddp_backend='pytorch_ddp'| PyTorchDDP["PyTorch DistributedDataParallel"]
    DDPBackend --> |ddp_backend='fully_sharded'| FSDP["FullyShardedDataParallel"]
    DDPBackend --> |ddp_backend='slowmo'| SlowMo["SlowMo Distributed"]
    
    DistConfig --> |distributed_world_size| WorldSize["Number of GPUs/Processes"]
    DistConfig --> |distributed_rank| Rank["Process Rank"]
    DistConfig --> |distributed_init_method| InitMethod["Initialization Method"]
    
    WorldSize --> DistModel["Distributed Model Wrapper"]
    Rank --> DistModel
    InitMethod --> DistModel
    PyTorchDDP --> DistModel
    FSDP --> DistModel
    SlowMo --> DistModel
    
    DistModel --> Trainer["Fairseq Trainer"]
```

The distributed configuration options control:
- Number of GPUs/processes (`distributed_world_size`)
- Process rank (`distributed_rank`) 
- Communication backend (`ddp_backend`)
- Initialization method (`distributed_init_method`)
- Various optimization options for distributed training

Sources: [fairseq/dataclass/configs.py:255-461](fairseq/dataclass/configs.py:255-461), [fairseq/models/distributed_fairseq_model.py:35-147](fairseq/models/distributed_fairseq_model.py:35-147)

## Progress and Logging Configuration

Fairseq provides extensive configuration for logging training progress, with support for multiple backends:

```mermaid
graph TD
    Config["Configuration"] --> |cfg.common| LoggingConfig["Logging Config"]
    LoggingConfig --> |log_format| Format["Log Format Selection"]
    
    Format --> |log_format='tqdm'| Tqdm["TqdmProgressBar"]
    Format --> |log_format='json'| Json["JsonProgressBar"]
    Format --> |log_format='simple'| Simple["SimpleProgressBar"]
    Format --> |log_format='none'| Noop["NoopProgressBar"]
    
    LoggingConfig --> |tensorboard_logdir| TB["TensorboardProgressBarWrapper"]
    LoggingConfig --> |wandb_project| WandB["WandBProgressBarWrapper"]
    LoggingConfig --> |aim_repo| Aim["AimProgressBarWrapper"]
    LoggingConfig --> |azureml_logging=true| AML["AzureMLProgressBarWrapper"]
    
    TB --> |wraps| SelectedBar["Selected Progress Bar"]
    WandB --> |wraps| SelectedBar
    Aim --> |wraps| SelectedBar
    AML --> |wraps| SelectedBar
    
    Tqdm --> SelectedBar
    Json --> SelectedBar
    Simple --> SelectedBar
    Noop --> SelectedBar
```

The progress reporting and logging configuration controls:
- Output format (tqdm, json, simple, none)
- Integration with TensorBoard, Weights & Biases, Aim, and AzureML
- Log file location and content format
- Log interval and verbosity

Sources: [fairseq/logging/progress_bar.py:27-42](fairseq/logging/progress_bar.py:27-42), [fairseq/logging/progress_bar.py:42-88](fairseq/logging/progress_bar.py:42-88)

## Summary

Fairseq's configuration system provides a flexible and powerful way to configure all aspects of model training and inference. The system is built on Python dataclasses with Hydra/OmegaConf integration, providing strong typing, validation, and structured access. The registry pattern connects configuration with component instantiation, allowing for easy extension with custom components.

Understanding this configuration system is essential for effectively using and extending Fairseq for your own research and applications.

---

