<!-- source: DeepWiki mcp.deepwiki.com · repo axolotl-ai-cloud/axolotl · page 2 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_quarto.yml](_quarto.yml)
- [docs/support-matrix.qmd](docs/support-matrix.qmd)
- [src/axolotl/cli/config_options.py](src/axolotl/cli/config_options.py)
- [src/axolotl/core/trainers/base.py](src/axolotl/core/trainers/base.py)
- [src/axolotl/loaders/model.py](src/axolotl/loaders/model.py)
- [src/axolotl/loaders/patch_manager.py](src/axolotl/loaders/patch_manager.py)
- [src/axolotl/train.py](src/axolotl/train.py)
- [src/axolotl/utils/config/__init__.py](src/axolotl/utils/config/__init__.py)
- [src/axolotl/utils/dict.py](src/axolotl/utils/dict.py)
- [src/axolotl/utils/schemas/config.py](src/axolotl/utils/schemas/config.py)
- [src/axolotl/utils/schemas/validation.py](src/axolotl/utils/schemas/validation.py)
- [src/axolotl/utils/trainer.py](src/axolotl/utils/trainer.py)
- [tests/patched/test_validation.py](tests/patched/test_validation.py)
- [tests/test_dict.py](tests/test_dict.py)

</details>



## Purpose and Scope

This document describes Axolotl's YAML-based configuration system, which controls all aspects of model training, evaluation, and inference. The configuration system provides schema validation, normalization, and plugin integration capabilities to ensure consistent and correct training setups.

For information about specific configuration fields and their meanings, see [Configuration Schema](#2.1). For details on how configurations are validated and normalized, see [Validation & Normalization](#2.2). For practical examples, see [Example Configurations](#2.3).

Sources: [src/axolotl/utils/schemas/config.py:188-217](), [src/axolotl/utils/config/__init__.py:128-199]()

## Overview

Axolotl uses a centralized configuration system built on Pydantic schemas and Python dictionaries. The configuration flows from YAML files through multiple processing stages before being used to initialize models, datasets, and trainers.

### Configuration Flow: YAML to Runtime

```mermaid
graph LR
    YAML["YAMLConfigfile"]
    CLI["CLIArguments"]
    LoadCfg["load_cfg()"]
    DictDefault["DictDefault"]
    Pydantic["AxolotlInputConfig"]
    Normalize["normalize_config()"]
    Validate["validate_config()"]
    Plugin["PluginManager"]
    Final["NormalizedConfig"]
    
    YAML --> LoadCfg
    CLI --> LoadCfg
    LoadCfg --> DictDefault
    DictDefault --> Plugin
    Plugin --> Pydantic
    Pydantic --> Validate
    Validate --> Normalize
    Normalize --> Final
```

Sources: [src/axolotl/utils/schemas/config.py:188-217](), [src/axolotl/utils/config/__init__.py:128-199]()

## Configuration Loading and Initialization

The configuration loading process begins with parsing YAML files and command-line arguments via `load_cfg`, then proceeds through several transformation stages.

### DictDefault Wrapper

Configurations are stored in a `DictDefault` object [src/axolotl/utils/dict.py:1-50](), which provides nested dictionary access with default value support. This allows safe access to configuration values without explicit existence checks, which is critical for the framework's dynamic patching system.

```mermaid
graph TD
    YAMLFile["YAMLFile"]
    Parser["load_cfg()"]
    DictInstance["DictDefault"]
    Access["cfg.field"]
    
    YAMLFile --> Parser
    Parser --> DictInstance
    DictInstance --> Access
    
    subgraph "KeyFeatures"
        Nested["NestedAccess"]
        Defaults["DefaultValues"]
        ToDict["to_dict()"]
    end
    
    Access --> Nested
    Access --> Defaults
    Access --> ToDict
```

Sources: [src/axolotl/utils/dict.py:1-50](), [src/axolotl/utils/config/__init__.py:1-42]()

### Device and Dtype Resolution

Axolotl determines the appropriate hardware device and data type based on availability and configuration. The system checks for CUDA, MPS (Apple Silicon), and NPU (Huawei Ascend) support via `choose_device` and `resolve_dtype` [src/axolotl/utils/config/__init__.py:128-199]().

### Device & Dtype Resolution Logic

```mermaid
graph TD
    ChooseDevice["choose_device()"]
    CheckCUDA{"CUDAAvailable"}
    CheckMPS{"MPSAvailable"}
    CheckNPU{"NPUAvailable"}
    
    SetCUDA["cuda_device"]
    SetMPS["mps_device"]
    SetNPU["npu_device"]
    SetCPU["cpu_device"]
    
    DeviceMap["SetDeviceMap"]
    
    ChooseDevice --> CheckCUDA
    CheckCUDA -->|Yes| SetCUDA
    CheckCUDA -->|No| CheckMPS
    CheckMPS -->|Yes| SetMPS
    CheckMPS -->|No| CheckNPU
    CheckNPU -->|Yes| SetNPU
    CheckNPU -->|No| SetCPU
    
    SetCUDA --> DeviceMap
    SetMPS --> DeviceMap
    SetNPU --> DeviceMap
    SetCPU --> DeviceMap
```

Sources: [src/axolotl/utils/config/__init__.py:128-199]()

## Pydantic Schema Architecture

Axolotl uses Pydantic v2 for schema definition and validation. The main configuration schema is `AxolotlInputConfig`, which inherits from multiple mixin classes to organize configuration fields by domain [src/axolotl/utils/schemas/config.py:188-217]().

### AxolotlInputConfig Inheritance Hierarchy

```mermaid
graph TD
    BaseModel["BaseModel"]
    
    ModelInputConfig["ModelInputConfig"]
    ModelOutputConfig["ModelOutputConfig"]
    LoraConfig["LoraConfig"]
    ReLoRAConfig["ReLoRAConfig"]
    HyperparametersConfig["HyperparametersConfig"]
    WandbConfig["WandbConfig"]
    MultiModalConfig["MultiModalConfig"]
    ValidationMixin["ValidationMixin"]
    
    AxInputConfig["AxolotlInputConfig"]
    
    BaseModel --> ModelInputConfig
    BaseModel --> ModelOutputConfig
    BaseModel --> LoraConfig
    BaseModel --> ReLoRAConfig
    BaseModel --> HyperparametersConfig
    BaseModel --> WandbConfig
    BaseModel --> MultiModalConfig
    BaseModel --> ValidationMixin
    
    ModelInputConfig --> AxInputConfig
    ModelOutputConfig --> AxInputConfig
    LoraConfig --> AxInputConfig
    ReLoRAConfig --> AxInputConfig
    HyperparametersConfig --> AxInputConfig
    WandbConfig --> AxInputConfig
    MultiModalConfig --> AxInputConfig
    ValidationMixin --> AxInputConfig
```

Sources: [src/axolotl/utils/schemas/config.py:188-217]()

## Validation System

Axolotl implements extensive validation through Pydantic validators and custom validation mixins (`ValidationMixin`) to catch hardware and configuration mismatches early [src/axolotl/utils/schemas/validation.py:1-100](). 

For details on validation rules, device checks, and normalization routines, see [Validation & Normalization](#2.2).

Sources: [src/axolotl/utils/schemas/validation.py:1-100]()

## Plugin Integration

The configuration system supports plugins that can extend or modify the configuration schema. The `PluginManager` handles the registration and lifecycle of these extensions, merging configuration via `merge_input_args` [src/axolotl/utils/config/__init__.py:17-17]().

Sources: [src/axolotl/utils/config/__init__.py:17-17](), [src/axolotl/loaders/model.py:46-56]()

## Configuration Usage Patterns

### In Model Loading & Patching

The `ModelLoader` class receives the configuration and orchestrates model initialization. It uses a `PatchManager` to apply runtime fixes (monkey patches) based on the config [src/axolotl/loaders/patch_manager.py:46-145]().

Sources: [src/axolotl/loaders/model.py:31-75](), [src/axolotl/loaders/patch_manager.py:46-145]()

---

For details on specific schema fields, see [Configuration Schema](#2.1).
For the validation and normalization process, see [Validation & Normalization](#2.2).
For practical YAML examples, see [Example Configurations](#2.3).

---

