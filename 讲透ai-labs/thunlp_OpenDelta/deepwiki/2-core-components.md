<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenDelta · page 2 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/notes/deltacenter.md](docs/source/notes/deltacenter.md)
- [docs/source/notes/update.md](docs/source/notes/update.md)
- [opendelta/basemodel.py](opendelta/basemodel.py)
- [opendelta/delta_models/lora.py](opendelta/delta_models/lora.py)

</details>



This page describes the fundamental components of the OpenDelta system that enable parameter-efficient tuning (delta tuning) of pre-trained models. These core components provide the foundation for modifying, adding, and managing delta parameters while keeping most of the backbone model parameters frozen.

For information about specific delta tuning methods, see [Delta Tuning Methods](#3). For details on saving and loading models, see [Saving, Loading & Sharing Models](#4).

## Component Overview

The OpenDelta framework is built around several core components that work together to enable efficient modification of pre-trained models:

```mermaid
classDiagram
    class DeltaBase {
        +backbone_model
        +modified_modules
        +exclude_modules
        +unfrozen_modules
        +add_all_delta_to_backbone()
        +freeze_module()
        +update_module()
        +find_module()
    }
    
    class BaseDeltaConfig {
        +delta_type
        +modified_modules
        +exclude_modules
        +unfrozen_modules
        +to_dict()
        +from_dict()
    }
    
    class AutoDeltaModel {
        +from_config()
        +from_finetuned()
    }
    
    class AutoDeltaConfig {
        +from_dict()
        +from_finetuned()
    }
    
    DeltaBase <|-- "Specific Delta Models"
    BaseDeltaConfig <|-- "Specific Delta Configs"
    AutoDeltaModel --> DeltaBase : creates
    AutoDeltaConfig --> BaseDeltaConfig : creates
    DeltaBase --> BaseDeltaConfig : uses
```

Sources: [opendelta/basemodel.py:52-706](). [README.md:27-27]().

## DeltaBase Class

The `DeltaBase` class is the foundation for all delta models in OpenDelta. It provides the core functionality for building and managing delta models.

```mermaid
flowchart TD
    subgraph "DeltaBase Key Functionalities"
        A["Initialization"] --> B["Module Addressing"]
        B --> C["Module Modification"]
        C --> D["Parameter Freezing"]
        D --> E["Delta Management"]
        
        B1["find_key()"] --> B
        B2["find_module()"] --> B
        
        C1["update_module()"] --> C
        C2["replace_module()"] --> C
        C3["insert_module()"] --> C
        
        D1["freeze_module()"] --> D
        
        E1["mark_as_delta()"] --> E
        E2["trainable_parameters()"] --> E
        E3["log()"] --> E
    end
```

### Core Functionalities

1. **Module Addressing**: DeltaBase provides methods to address specific modules within the backbone model using minimal description keys.
   - `find_key()`: Checks if a module key matches any target in the modified_modules list.
   - `find_module()`: Locates a module in the backbone model using its key.

2. **Module Modification**: Methods for modifying or inserting new modules into the backbone model:
   - `update_module()`: Abstract method implemented by subclasses to update a module.
   - `replace_module()`: Replaces a module with a delta module.
   - `insert_module()`: Inserts a delta module in parallel or sequential with an existing module.

3. **Parameter Freezing**: DeltaBase can freeze parameters of the backbone model while keeping delta parameters trainable.
   - `freeze_module()`: Freezes parameters of the backbone model except for those in specified unfrozen modules.

4. **Delta Management**: Methods for managing delta parameters:
   - `mark_as_delta()`: Marks parameters as delta parameters.
   - `trainable_parameters()`: Returns trainable parameters.
   - `log()`: Logs and visualizes delta model statistics.

Sources: [opendelta/basemodel.py:52-164](). [opendelta/basemodel.py:220-703]().

### Instantiating Delta Models

The DeltaBase class provides methods for instantiating delta models:

1. **From Config**: Creating a delta model from a configuration object.
   ```python
   @classmethod
   def from_config(cls, config: Union[BaseDeltaConfig, dict], backbone_model: nn.Module, check_hash=True, **kwargs):
       # Creates delta model based on configuration
   ```

2. **Adding Delta to Backbone**: This is the main function that adds delta models to the backbone based on the modified_modules specification.
   ```python
   def add_all_delta_to_backbone(self, backbone: nn.Module, modified_modules: List[str]) -> nn.Module:
       # Adds delta models to backbone based on modified_modules
   ```

Sources: [opendelta/basemodel.py:164-186](). [opendelta/basemodel.py:188-218]().

## Delta Configuration Classes

The configuration classes store the parameters for delta models. `BaseDeltaConfig` serves as the base class, with each specific delta method having its own config class.

```mermaid
classDiagram
    class BaseDeltaConfig {
        +delta_type: str
        +modified_modules: List[str]
        +exclude_modules: List[str]
        +unfrozen_modules: List[str]
        +to_dict()
        +from_dict()
    }
    
    BaseDeltaConfig <|-- LoraConfig
    BaseDeltaConfig <|-- AdapterConfig
    BaseDeltaConfig <|-- PrefixConfig
    BaseDeltaConfig <|-- BitFitConfig
    BaseDeltaConfig <|-- SoftPromptConfig
    BaseDeltaConfig <|-- CompacterConfig
    
    class LoraConfig {
        +lora_r: int
        +lora_alpha: int
        +lora_dropout: float
    }
```

Each configuration class stores:
- Common parameters from `BaseDeltaConfig` (delta_type, modified_modules, etc.)
- Method-specific parameters (e.g., `lora_r` for LoRA)

Sources: [opendelta/delta_models/lora.py:49-66]().

## AutoDeltaModel & AutoDeltaConfig

The `AutoDeltaModel` and `AutoDeltaConfig` classes provide a convenient way to create delta models and configurations based on a delta type or to load pre-trained delta models.

```mermaid
sequenceDiagram
    participant User
    participant AutoDeltaModel
    participant AutoDeltaConfig
    participant DeltaBase
    participant DeltaCenter
    
    Note over User,DeltaCenter: Creating a new delta model
    User->>AutoDeltaConfig: from_dict({"delta_type": "lora", ...})
    AutoDeltaConfig-->>User: config
    User->>AutoDeltaModel: from_config(config, backbone_model)
    AutoDeltaModel->>DeltaBase: Find appropriate DeltaModel class
    DeltaBase-->>AutoDeltaModel: DeltaModel class
    AutoDeltaModel->>DeltaBase: Instantiate with config
    DeltaBase-->>AutoDeltaModel: delta_model
    AutoDeltaModel-->>User: delta_model
    
    Note over User,DeltaCenter: Loading a pre-trained delta model
    User->>AutoDeltaModel: from_finetuned("thunlp/model_name", backbone_model)
    AutoDeltaModel->>DeltaCenter: Download delta model
    DeltaCenter-->>AutoDeltaModel: delta model files
    AutoDeltaModel->>AutoDeltaConfig: Load config
    AutoDeltaConfig-->>AutoDeltaModel: config
    AutoDeltaModel->>DeltaBase: Create appropriate DeltaModel
    DeltaBase-->>AutoDeltaModel: delta_model
    AutoDeltaModel-->>User: delta_model
```

### Key Features

1. **Automatic Instantiation**:
   - `AutoDeltaModel.from_config()`: Creates a delta model from a configuration object.
   - `AutoDeltaConfig.from_dict()`: Creates a configuration from a dictionary.

2. **Loading Pre-trained Delta Models**:
   - `AutoDeltaModel.from_finetuned()`: Loads a pre-trained delta model from a local path or Delta Center.
   - `AutoDeltaConfig.from_finetuned()`: Loads a configuration from a pre-trained delta model.

Sources: [README.md:82-112](). [docs/source/notes/deltacenter.md:1-33]().

## Name-based Module Addressing

One of the key features of OpenDelta is its ability to address modules within the backbone model using a flexible name-based addressing system. This allows users to specify which modules should be modified without needing to know the exact structure of the model.

```mermaid
flowchart TD
    A["find_key(key, target_list)"] --> B{"Is key in exclude_modules?"}
    B -->|Yes| C["Return False"]
    B -->|No| D{"Is structure_mapping used?"}
    D -->|Yes| E["Transform key through structure_mapping"]
    D -->|No| F["Use original key"]
    E --> G{"Does key match any target?"}
    F --> G
    G -->|Yes| H["Return True"]
    G -->|No| I["Return False"]
```

### Addressing Methods

1. **Direct Addressing**: Specify the exact path to a module (e.g., "encoder.layer.0.attention").
2. **Pattern Matching**: Use patterns to match multiple modules (e.g., "attention" to match all attention modules).
3. **Regular Expressions**: Use regular expressions for more complex matching patterns.
4. **Common Structure Mapping**: Map common module names across different architectures.

Sources: [opendelta/basemodel.py:324-347]().

## CommonStructureMap

The `CommonStructureMap` helps adapt delta models to different backbone architectures by providing a common naming scheme for similar modules across different models.

```mermaid
flowchart LR
    subgraph "CommonStructureMap Flow"
        A["Original Module Name"] --> B["CommonStructureMap.transform()"]
        B --> C["Mapped Module Name"]
        
        D["Model-specific Names"] --> B
        E["Common Structure Names"] --> B
    end
    
    subgraph "Examples"
        F["bert.encoder.layer.0.attention"] --> G["attn"]
        H["t5.encoder.block.0.layer.0.SelfAttention"] --> G
        I["gpt2.h.0.attn"] --> G
    end
```

### Key Features

1. **Transformation**: Maps model-specific module names to common structure names.
2. **Default Configurations**: Enables the use of default modified_modules across different model architectures.
3. **Cross-Model Compatibility**: Allows delta models to be more easily adapted across different model types.

Sources: [opendelta/basemodel.py:136-145](). [opendelta/basemodel.py:338-347]().

## Delta Module Interaction with Backbone

OpenDelta provides several methods for integrating delta modules with the backbone model:

```mermaid
flowchart TD
    subgraph "Delta Module Integration Methods"
        A["Original Module"] --> B{"Integration Method"}
        
        B -->|"replace_module()"| C["Replace Original Module"]
        B -->|"insert_sequential_module()"| D["Sequential Integration"]
        B -->|"insert_parallel_module()"| E["Parallel Integration"]
        
        C --> F["Delta Module"]
        
        D --> G["Original Module"]
        G --> H["Delta Module"]
        
        E --> I["Original Module Output"]
        E --> J["Delta Module Output"]
        I --> K["Combined Output"]
        J --> K
    end
```

### Integration Methods

1. **Module Replacement**: Replace the original module with a delta module.
   ```python
   delta.replace_module(parent_module, child_name, child_module, new_module)
   ```

2. **Sequential Integration**: Insert a delta module after the original module.
   ```python
   delta.insert_sequential_module(module, delta_module, delta_name)
   ```

3. **Parallel Integration**: Run the original module and delta module in parallel and combine their outputs.
   ```python
   delta.insert_parallel_module(module, delta_module, delta_name)
   ```

Sources: [opendelta/basemodel.py:507-535](). [opendelta/basemodel.py:546-635](). [opendelta/delta_models/lora.py:141-144]().

## Parameter Management

OpenDelta provides utilities for managing parameters of both the delta model and the backbone model:

### Freezing Parameters

The `freeze_module()` method freezes all parameters of the backbone model except for those in the delta modules or specified unfrozen modules:

```python
def freeze_module(self, module=None, exclude=None, set_state_dict=True):
    # Freezes parameters of the backbone model except for those in exclude
```

### Parameter Tracking

OpenDelta tracks delta parameters by marking them with an `_is_delta` attribute:

```python
def mark_as_delta(self, module=None):
    # Marks parameters as delta parameters
```

This allows for easy identification and management of delta parameters vs. backbone parameters.

Sources: [opendelta/basemodel.py:231-243](). [opendelta/basemodel.py:250-319]().

## Example: LoRA Implementation

The Low-Rank Adaptation (LoRA) method is a good example of how these core components work together:

```mermaid
flowchart TD
    subgraph "LoRA Implementation"
        A["LoraModel"] -->|"Inherits from"| B["DeltaBase"]
        A -->|"Uses"| C["LoraConfig"]
        C -->|"Inherits from"| D["BaseDeltaConfig"]
        
        A -->|"Creates"| E["LowRankLinear Modules"]
        E -->|"Added to"| F["Linear Layers in Backbone"]
        
        G["AutoDeltaModel.from_config()"] -->|"Creates"| A
        H["Modified Backbone Model"] -->|"Contains"| E
    end
```

### Key Components:

1. **LoraConfig**: Stores LoRA-specific parameters like `lora_r`, `lora_alpha`, and `lora_dropout`.
2. **LoraModel**: Implements the LoRA method by adding low-rank matrices to linear layers in the backbone model.
3. **LowRankLinear**: The actual delta module that contains the low-rank matrices (A and B).

### Implementation Flow:

1. Create a `LoraConfig` with the desired parameters.
2. Instantiate a `LoraModel` with the config and backbone model.
3. The `LoraModel` adds `LowRankLinear` modules to specified linear layers in the backbone model.
4. Freeze the backbone model parameters while keeping the low-rank matrices trainable.

Sources: [opendelta/delta_models/lora.py:11-163]().

## Component Relationships Summary

The core components of OpenDelta work together to provide a flexible and powerful framework for parameter-efficient tuning:

| Component | Responsibilities | Relationships |
|-----------|------------------|---------------|
| **DeltaBase** | Base functionality for all delta models | Parent class for all specific delta models |
| **BaseDeltaConfig** | Configuration storage | Parent class for all specific delta configs |
| **AutoDeltaModel** | Automatic delta model creation | Creates appropriate delta models based on configs |
| **AutoDeltaConfig** | Automatic config creation | Creates appropriate configs based on delta types |
| **Name-based Addressing** | Module location | Used by DeltaBase to find modules to modify |
| **CommonStructureMap** | Cross-model adaptation | Used by name-based addressing for common structures |

These components form the foundation of OpenDelta, enabling the implementation of various delta tuning methods and providing tools for managing delta parameters effectively.

Sources: [opendelta/basemodel.py:1-706](). [README.md:25-30]().

---

