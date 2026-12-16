<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 2 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions_built_in/sd_trainer/SDTrainer.py](extensions_built_in/sd_trainer/SDTrainer.py)
- [jobs/process/BaseSDTrainProcess.py](jobs/process/BaseSDTrainProcess.py)
- [toolkit/config_modules.py](toolkit/config_modules.py)
- [toolkit/data_loader.py](toolkit/data_loader.py)
- [toolkit/data_transfer_object/data_loader.py](toolkit/data_transfer_object/data_loader.py)
- [toolkit/dataloader_mixins.py](toolkit/dataloader_mixins.py)
- [toolkit/models/base_model.py](toolkit/models/base_model.py)
- [toolkit/stable_diffusion_model.py](toolkit/stable_diffusion_model.py)

</details>



The Configuration System is responsible for loading, parsing, validating, and distributing configuration parameters throughout the AI Toolkit. This system handles YAML/JSON configuration files, performs preprocessing (environment variable substitution, name templating), instantiates typed Python configuration objects, and validates parameter compatibility before training begins.

For information about how jobs execute processes using these configurations, see [Job Execution Framework](#3). For details on specific configuration parameters for training, datasets, and models, see the child pages listed below.

---

## Configuration File Structure

Configuration files define a job and its associated processes. The top-level structure follows this schema:

```yaml
job: "train"                  # Job type: train, extension, extract, mod, generate
config:
  name: "my_first_lora_v1"    # Job name, used for output files and templating
  process:                    # List of processes to execute sequentially
    - type: "sd_trainer"
      training_folder: "output"
      device: "cuda:0"
      trigger_word: "t0k"
      model: {...}
      train: {...}
      datasets: [...]
      sample: {...}
      network: {...}
      save: {...}
meta:                         # Optional metadata for tracking
  name: "[name]"
  version: "1.0"
```

Each process within `config.process[]` defines a complete training or generation configuration. The `type` field determines which process class handles execution (e.g., `sd_trainer` is handled by `SDTrainer`). For full details on YAML structure and examples, see [YAML Configuration Files](#2.2).

**Sources:** [jobs/process/BaseSDTrainProcess.py:107-129](), [toolkit/config_modules.py:1192-1275]()

---

## Configuration Loading Pipeline

The configuration loading pipeline transforms raw YAML/JSON files into validated, typed configuration objects. The entry point is typically `run.py`, which initializes the job framework and instantiates process classes like `BaseSDTrainProcess` [jobs/process/BaseSDTrainProcess.py:83-130]().

### Pipeline Diagram: Natural Language to Code Entity Space

This diagram maps the high-level configuration loading stages to the specific functions and files in the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCmd[""Run this YAML config""]
        EnvVarRef[""Use my API Key from ENV""]
        NameTag[""Replace [name] everywhere""]
    end

    subgraph "Code Entity Space"
        CLI["run.py"]
        BaseSDTrain["BaseSDTrainProcess:__init__"]
        ConfigModules["toolkit/config_modules.py"]
        SDTrainer["SDTrainer:__init__"]
    end

    UserCmd --> CLI
    CLI --> BaseSDTrain
    BaseSDTrain --> ConfigModules
    ConfigModules --> SDTrainer
```

**Sources:** [jobs/process/BaseSDTrainProcess.py:83-130](), [extensions_built_in/sd_trainer/SDTrainer.py:52-55]()

---

## Configuration Module Classes

The `toolkit/config_modules.py` file defines typed configuration classes that structure and validate parameters using a `kwargs.get` pattern for default handling.

### Config Class Mapping: Code Entity Space

This diagram shows how specific sections of a configuration file map to Python dataclasses in `toolkit/config_modules.py`.

```mermaid
graph LR
    subgraph "YAML Section"
        YModel[""model:""]
        YTrain[""train:""]
        YNet[""network:""]
        YDS[""datasets:""]
        YSample[""sample:""]
    end

    subgraph "Python Entity (toolkit/config_modules.py)"
        CModel["ModelConfig"]
        CTrain["TrainConfig"]
        CNet["NetworkConfig"]
        CDS["DatasetConfig"]
        CSample["SampleConfig"]
    end

    YModel --> CModel
    YTrain --> CTrain
    YNet --> CNet
    YDS --> CDS
    YSample --> CSample
```

### Primary Configuration Classes Overview

- **`ModelConfig`**: Handles model loading, quantization, architecture settings, and device/dtype mappings. For details, see [Model Configuration](#2.3).
- **`TrainConfig`**: Controls training hyperparameters, learning rates, optimizers, and loss flags. For details, see [Training Configuration](#2.4).
- **`NetworkConfig` & `AdapterConfig`**: Defines LoRA rank, alpha, dropout, and adapter structures. For details, see [Network and Adapter Configuration](#2.5).
- **`DatasetConfig`**: Configures data sourcing, paths, resolutions, bucketing, and augmentation. For details, see [Dataset Configuration](#2.6).
- **`SampleConfig` & `SaveConfig`**: Manages sample image generation during training and checkpoint saving intervals.

For a complete breakdown of all configuration dataclasses, see [Configuration Classes and Modules](#2.1).

**Sources:** [toolkit/config_modules.py:23-1190]()

---

## Child Pages

- [Configuration Classes and Modules](#2.1) — Document all configuration dataclasses in `config_modules.py`: `NetworkConfig`, `TrainConfig`, `ModelConfig`, `SaveConfig`, `SampleConfig`, `EmbeddingConfig`, `AdapterConfig`, `DatasetConfig`.
- [YAML Configuration Files](#2.2) — Explain the structure of YAML config files, their top-level keys (`job`, `config`, `meta`), and show annotated examples for Flux LoRA training.
- [Model Configuration](#2.3) — Document `ModelConfig` fields: `name_or_path`, `arch`, `quantize`, `low_vram`, `model_kwargs`, and their effect on model loading.
- [Training Configuration](#2.4) — Document `TrainConfig` fields: `batch_size`, `steps`, `optimizer`, `lr`, `noise_scheduler`, `timestep_type`, `gradient_checkpointing`, `dtype`, and related training parameters.
- [Network and Adapter Configuration](#2.5) — Document `NetworkConfig` and `AdapterConfig`, explaining LoRA rank and alpha settings and the various adapter types available.
- [Dataset Configuration](#2.6) — Document `DatasetConfig` fields: `folder_path`, `resolution`, caption settings, bucketing, caching, and augmentation options.

**Sources:** [toolkit/config_modules.py:1-1545]()

---

