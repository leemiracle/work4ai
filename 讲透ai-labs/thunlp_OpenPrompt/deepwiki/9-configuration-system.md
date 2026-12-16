<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenPrompt · page 9 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/notes/configuration.rst](docs/source/notes/configuration.rst)
- [experiments/classification_avs.yaml](experiments/classification_avs.yaml)
- [experiments/classification_manual_prompt.yaml](experiments/classification_manual_prompt.yaml)
- [experiments/classification_ptuning.yaml](experiments/classification_ptuning.yaml)
- [experiments/typing_ptyping.yaml](experiments/typing_ptyping.yaml)
- [openprompt/data_utils/data_processor.py](openprompt/data_utils/data_processor.py)
- [openprompt/default_config.py](openprompt/default_config.py)
- [openprompt/utils/cuda.py](openprompt/utils/cuda.py)

</details>



This document details OpenPrompt's configuration system, which enables users to customize their prompt-learning experiments without modifying source code. The configuration system provides a flexible way to configure all aspects of prompt-learning pipelines, from hardware settings to template and verbalizer specifications.

For information about running experiments with configurations, see [CLI Interface](#9.2).

## Overview

OpenPrompt's configuration system is built on YACS (Yet Another Configuration System) and implements a hierarchical structure of configuration parameters with sensible defaults. This allows users to specify only the parameters they want to change while relying on defaults for the rest.

```mermaid
flowchart TD
    subgraph "Configuration Flow"
        DefaultConfig["Default Configuration\n(CfgNode)"] --> |"override with"| UserYAML["User YAML Config"]
        UserYAML --> |"loaded by"| CLI["Command Line Interface"]
        CLI --> ExpRunner["Experiment Runner"]
    end
    
    subgraph "Runtime Application"
        ExpRunner --> |"configures"| Environment["Hardware Settings"]
        ExpRunner --> |"configures"| Dataset["Dataset Selection"]
        ExpRunner --> |"configures"| PLM["Pre-trained Model"]
        ExpRunner --> |"configures"| PromptComponents["Template & Verbalizer"]
        ExpRunner --> |"configures"| Training["Training Settings"]
    end
```

Sources: [openprompt/default_config.py:1-291](), [docs/source/notes/configuration.rst:1-269]()

## Configuration Structure

The configuration system is organized into logical sections that correspond to different aspects of prompt-learning experiments:

```mermaid
graph TD
    RootConfig["Configuration\n(CfgNode)"] --> Env["Environment\nSettings"]
    RootConfig --> Reproduce["Reproduction\nSettings"]
    RootConfig --> PLM["PLM\nParameters"]
    RootConfig --> Pipeline["Pipeline\nSettings"]
    RootConfig --> Task["Task\nSpecifications"]
    RootConfig --> Dataset["Dataset\nConfiguration"]
    RootConfig --> Dataloader["Dataloader\nSettings"]
    RootConfig --> LearnSetting["Learning\nSettings"]
    RootConfig --> PromptSpec["Prompt-specific\nConfigurations"]
    RootConfig --> Calibrate["Calibration\nSettings"]
    
    Pipeline --> Train["Training\nParameters"] 
    Pipeline --> Dev["Development\nParameters"]
    Pipeline --> Test["Testing\nParameters"]
    Pipeline --> Logging["Logging\nSettings"]
    Pipeline --> Checkpoint["Checkpoint\nSettings"]
    
    PromptSpec --> Template["Template\nConfigurations"]
    PromptSpec --> Verbalizer["Verbalizer\nConfigurations"]
    
    LearnSetting --> FullShot["Full-shot\nSettings"]
    LearnSetting --> ZeroShot["Zero-shot\nSettings"]
    LearnSetting --> FewShot["Few-shot\nSettings"]
```

Sources: [openprompt/default_config.py:3-290](), [docs/source/notes/configuration.rst:30-204]()

## Default Configuration

The default configuration is defined in `get_default_config()` within `default_config.py`. This function creates a CfgNode object with default values for all configuration parameters. Users only need to specify the parameters they want to change in their YAML files.

Key sections in the default configuration include:

### Environment Settings

Controls hardware usage, including GPU configuration:

```
environment:
  num_gpus: 1
  cuda_visible_devices: [0]
  local_rank: 0
  model_parallel: False
  device_map: None
```

Sources: [openprompt/default_config.py:7-15](), [openprompt/utils/cuda.py:4-33]()

### Pre-trained Language Model (PLM) Settings

Configures the pre-trained model and its optimization:

```
plm:
  model_name: None
  model_path: None
  specials_to_add: ['<pad>']
  optimize:
    freeze_para: False
    no_decay: ['bias', 'LayerNorm.weight']
    lr: 0.0005
    weight_decay: 0.01
    # More optimization settings...
```

Sources: [openprompt/default_config.py:20-37]()

### Training and Evaluation Settings

Controls training, development, and testing pipelines:

```
train:
  num_epochs: 5
  batch_size: 2
  shuffle_data: True
  teacher_forcing: False
  gradient_accumulation_steps: 1
  max_grad_norm: -1.0
  clean: False

dev:
  batch_size: 2
  shuffle_data: False

test:
  batch_size: 2
  shuffle_data: False
```

Sources: [openprompt/default_config.py:80-100]()

### Task-specific Settings

For classification, generation, or other specific tasks:

```
task: classification

classification:
  parent_config: task
  metric: ['micro-f1']
  loss_function: cross_entropy
  # Other classification settings...

generation:
  parent_config: task
  metric: ['sentence_bleu']
  max_length: 512
  # Other generation settings...
```

Sources: [openprompt/default_config.py:102-156]()

### Learning Settings

Controls learning paradigms such as full-shot, few-shot, or zero-shot learning:

```
learning_setting: None  # selecting from "full", "zero-shot", "few-shot"

zero_shot:
  parent_config: learning_setting

few_shot:
  parent_config: learning_setting
  few_shot_sampling: None

sampling_from_train:
  parent_config: few_shot_sampling
  num_examples_per_label: 10
  also_sample_dev: True
  num_examples_per_label_dev: 10
  seed: [123]
```

Sources: [openprompt/default_config.py:176-191]()

### Prompt-specific Settings

Configurations for templates and verbalizers:

```
template: None
verbalizer: None

manual_template:
  parent_config: template
  text: None
  mask_token: '<mask>'
  placeholder_mapping:
    '<text_a>': 'text_a'
    '<text_b>': 'text_b'
  file_path: None
  choice: 0
  
manual_verbalizer:
  parent_config: verbalizer
  label_words: None
  prefix: " "
  multi_token_handler: first
  file_path: None
  choice: None
  num_classes: None
  optimize: None
```

Sources: [openprompt/default_config.py:204-250]()

## Configuration File Format

OpenPrompt uses YAML files for user-defined configurations. Users only need to specify the parameters they want to change. Here's an example of a typical configuration file:

```yaml
dataset:
  name: agnews
  path: datasets/TextClassification/agnews

plm:
  model_name: bert
  model_path: bert-large-cased
  optimize:
    freeze_para: False
    lr: 0.00003

template: manual_template
verbalizer: manual_verbalizer

manual_template:
  choice: 0
  file_path: scripts/TextClassification/agnews/manual_template.txt

manual_verbalizer:
  choice: 0
  file_path: scripts/TextClassification/agnews/manual_verbalizer.txt
  
environment:
  num_gpus: 1
  cuda_visible_devices: [0]
  local_rank: 0

learning_setting: few_shot
few_shot:
  parent_config: learning_setting
  few_shot_sampling: sampling_from_train
  
sampling_from_train:
  parent_config: few_shot_sampling
  num_examples_per_label: 10
  seed: [123, 456, 789, 321, 654]
```

Sources: [experiments/classification_manual_prompt.yaml:1-62](), [experiments/typing_ptyping.yaml:1-62](), [experiments/classification_ptuning.yaml:1-62]()

## Configuration to Code Mapping

The following diagram shows how configuration parameters map to specific code entities in OpenPrompt:

```mermaid
graph LR
    subgraph "Configuration Space"
        EnvConfig["environment"] --> |"controls"| ModelToDevice["model_to_device()"]
        PLMConfig["plm"] --> |"configures"| PLMClass["PromptModelForX"]
        TemplateConfig["template"] --> |"initializes"| TemplateClass["ManualTemplate\nMixedTemplate\nPrefixTuningTemplate"]
        VerbalizerConfig["verbalizer"] --> |"initializes"| VerbalizerClass["ManualVerbalizer\nAutoVerbalizer\nProtoVerbalizer"]
        DatasetConfig["dataset"] --> |"loads"| DataProcessor["DataProcessor"]
        DataloaderConfig["dataloader"] --> |"initializes"| PromptDataLoader["PromptDataLoader"]
        TrainConfig["train"] --> |"configures"| RunnerObj["Runner"]
    end

    subgraph "Code Entities"
        ModelToDevice
        PLMClass
        TemplateClass
        VerbalizerClass
        DataProcessor
        PromptDataLoader
        RunnerObj
    end
```

Sources: [openprompt/default_config.py:7-290](), [openprompt/utils/cuda.py:4-33]()

## Parent-Child Relationship in Configuration

OpenPrompt's configuration system uses a parent-child hierarchy to organize related settings. This is implemented through the `parent_config` parameter:

```mermaid
graph TD
    subgraph "Task Configuration"
        TaskConfig["task"] --> ClassificationConfig["classification"]
        TaskConfig --> GenerationConfig["generation"]
        TaskConfig --> RelationConfig["relation_classification"]
        
        ClassificationConfig --> |"parent_config: task"| ClassParams["metric\nloss_function\nauto_t\nauto_v"]
        GenerationConfig --> |"parent_config: task"| GenParams["metric\nmax_length\ndo_sample\nnum_beams"]
    end
    
    subgraph "Template Configuration"
        TemplateConfig["template"] --> ManualTemplate["manual_template"]
        TemplateConfig --> MixedTemplate["mixed_template"]
        TemplateConfig --> PrefixTemplate["prefix_tuning_template"]
        
        ManualTemplate --> |"parent_config: template"| ManualParams["text\nfile_path\nchoice"]
        MixedTemplate --> |"parent_config: template"| MixedParams["text\nplaceholder_mapping\noptimize"]
    end
    
    subgraph "Learning Setting"
        LearnSetting["learning_setting"] --> ZeroShot["zero_shot"]
        LearnSetting --> FewShot["few_shot"]
        
        FewShot --> |"parent_config: learning_setting"| FewShotSampling["few_shot_sampling"]
        FewShotSampling --> SamplingFromTrain["sampling_from_train"]
        SamplingFromTrain --> |"parent_config: few_shot_sampling"| SamplingParams["num_examples_per_label\nseed"]
    end
```

Sources: [openprompt/default_config.py:102-205](), [docs/source/notes/configuration.rst:139-204]()

## Configuration Loading and Usage

When an experiment is run, the configuration is loaded and processed as follows:

1. Default configuration is created using `get_default_config()`
2. User's YAML configuration file overrides specific parameters
3. The combined configuration is used to instantiate various components:
   - Environment setup (GPU usage)
   - Data processing components
   - PLM loading
   - Template and verbalizer creation
   - Training and evaluation pipelines

The following table summarizes the main configuration sections and their purposes:

| Section | Purpose | Example Parameters |
|---------|---------|-------------------|
| environment | Hardware settings | num_gpus, cuda_visible_devices, model_parallel |
| reproduce | Reproducibility | seed |
| plm | Pre-trained model | model_name, model_path, optimize.lr |
| train/dev/test | Pipeline settings | batch_size, num_epochs, shuffle_data |
| task | Task-specific settings | classification.metric, generation.max_length |
| dataset | Dataset configuration | name, path, label_path_sep |
| dataloader | Data loading | max_seq_length, truncate_method |
| learning_setting | Learning paradigm | zero_shot, few_shot |
| template/verbalizer | Prompt components | Various template/verbalizer specific settings |

Sources: [openprompt/default_config.py:3-290](), [docs/source/notes/configuration.rst:25-269]()

## Configuration Examples

Here are some example configurations for different prompt-learning scenarios:

### Example 1: Manual Prompt Classification with Few-shot Learning

```yaml
dataset:
  name: agnews
  path: datasets/TextClassification/agnews

plm:
  model_name: bert
  model_path: bert-large-cased

template: manual_template
verbalizer: manual_verbalizer

manual_template:
  file_path: scripts/TextClassification/agnews/manual_template.txt

manual_verbalizer:
  file_path: scripts/TextClassification/agnews/manual_verbalizer.txt

learning_setting: few_shot
few_shot:
  few_shot_sampling: sampling_from_train
  
sampling_from_train:
  num_examples_per_label: 10
  seed: [123, 456, 789]
```

### Example 2: P-tuning with Automatic Verbalizer

```yaml
dataset:
  name: agnews

plm:
  model_name: roberta
  model_path: roberta-large

template: mixed_template
verbalizer: automatic_verbalizer

mixed_template:
  file_path: scripts/TextClassification/agnews/ptuning_template.txt

automatic_verbalizer:
  num_cadidates: 1000
  label_word_num_per_class: 1
  score_fct: llr
  balance: true
  num_classes: 4
```

Sources: [experiments/classification_manual_prompt.yaml:1-62](), [experiments/classification_avs.yaml:1-60](), [experiments/classification_ptuning.yaml:1-62]()

## Best Practices

1. **Start with existing examples**: Use the YAML files in the `experiments/` directory as templates
2. **Only specify what you need**: The default configuration covers most parameters
3. **Organize by experiment type**: Create separate configuration files for different types of experiments
4. **Keep track of seeds**: For reproducibility, explicitly set and log the seeds used
5. **Use file paths for templates/verbalizers**: Storing templates and verbalizers in separate files improves readability

Sources: [experiments/classification_manual_prompt.yaml:1-62](), [docs/source/notes/configuration.rst:11-24]()

---

