# Page: Introduction to OpenDelta

# Introduction to OpenDelta

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/notes/deltacenter.md](docs/source/notes/deltacenter.md)
- [docs/source/notes/examples.md](docs/source/notes/examples.md)
- [docs/source/notes/installation.md](docs/source/notes/installation.md)
- [docs/source/notes/quickstart.md](docs/source/notes/quickstart.md)
- [docs/source/notes/update.md](docs/source/notes/update.md)
- [docs/source/notes/withaccelerate.md](docs/source/notes/withaccelerate.md)
- [docs/source/notes/withbmtrain.md](docs/source/notes/withbmtrain.md)
- [examples/tutorial/README.md](examples/tutorial/README.md)
- [opendelta/__init__.py](opendelta/__init__.py)
- [setup.py](setup.py)

</details>



OpenDelta is a plug-and-play framework for parameter-efficient fine-tuning of pre-trained models. It enables users to implement "delta tuning" methods, which modify only a small subset of a model's parameters while keeping the majority frozen. This approach significantly reduces computational requirements and storage costs compared to full model fine-tuning, while often achieving comparable performance.

For detailed information on key features, see [Key Features](#1.1).
For installation instructions, see [Installation and Setup](#1.2).
For architectural details, see [Architecture Overview](#1.3).

Sources: [README.md:25-27], [docs/source/index.md:3-4]

## Delta Tuning Approaches

Delta tuning encompasses methods that efficiently adapt pre-trained models by modifying only a small portion of parameters. OpenDelta categorizes these methods into two main types:

```mermaid
graph TD
    A["Delta Tuning"] --> B["Parameter Addition"]
    A --> C["Parameter Modification"]
    
    B --> D["Adapter"]
    B --> E["Prefix Tuning"]
    B --> F["Soft Prompt"]
    
    C --> G["LoRA"]
    C --> H["BitFit"]
    C --> I["Compacter"]
```

1. **Parameter Addition**: These methods add new trainable parameters while keeping original parameters frozen
   - **Adapter**: Inserts small bottleneck adapter layers between existing modules
   - **Prefix Tuning**: Adds trainable prefix vectors to the inputs of attention layers
   - **Soft Prompt**: Prepends trainable tokens to the input sequence

2. **Parameter Modification**: These methods selectively modify existing parameters
   - **LoRA (Low-Rank Adaptation)**: Applies low-rank decomposition to weight matrices
   - **BitFit**: Only updates bias terms while freezing all other parameters
   - **Compacter**: Uses hypercomplex multiplication for parameter-efficient adaptation

Sources: System Architecture Diagram 4, [opendelta/__init__.py:11-24]

## Key Benefits

OpenDelta addresses several challenges in fine-tuning large pre-trained models:

1. **Computational Efficiency**: Train models with significantly fewer resources by updating only a small fraction of parameters
2. **Storage Efficiency**: Store only the delta parameters (often <1% of model size) for each task
3. **Simplified Multi-Task Deployment**: Apply different delta models to the same backbone for different tasks without conflicts
4. **Easy Integration**: Implement delta tuning with minimal changes to existing training workflows

Sources: [docs/source/index.md:7-13], [README.md:25-27]

## Basic Workflow

The typical workflow for using OpenDelta follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant BackboneModel
    participant DeltaModel
    
    User->>BackboneModel: 1. Load pre-trained model
    User->>DeltaModel: 2. Initialize delta model
    DeltaModel->>BackboneModel: 3. Modify specified modules
    DeltaModel->>BackboneModel: 4. Freeze non-delta parameters
    User->>BackboneModel: 5. Train model (only delta params updated)
    User->>DeltaModel: 6. Save delta model (not full model)
    
    Note over User,DeltaModel: Later, for inference
    User->>BackboneModel: 7. Load fresh pre-trained model
    User->>DeltaModel: 8. Load & apply delta model
    User->>BackboneModel: 9. Run inference
```

This workflow enables efficient training and deployment of fine-tuned models while maintaining a small storage footprint.

Sources: System Architecture Diagram 3, [README.md:67-113]

## Code Example

Here's a minimal example showing how to apply adapter-based delta tuning to a BERT model:

```python
# Load a pre-trained model
from transformers import AutoModelForSequenceClassification
model = AutoModelForSequenceClassification.from_pretrained("bert-base-uncased")

# Apply adapter-based delta tuning
from opendelta import AdapterModel
delta_model = AdapterModel(model)

# Freeze the backbone model except for the delta components
delta_model.freeze_module(exclude=["deltas", "classifier"])

# Train the model as usual (only delta parameters will be updated)
# ... training code ...

# Save only the delta parameters (much smaller than the full model)
delta_model.save_finetuned("my_adapter_model")
```

For loading a saved delta model:

```python
from transformers import AutoModelForSequenceClassification
from opendelta import AutoDeltaModel

# Load a fresh pre-trained model
model = AutoModelForSequenceClassification.from_pretrained("bert-base-uncased")

# Apply the saved delta model
delta_model = AutoDeltaModel.from_finetuned("my_adapter_model", backbone_model=model)
```

Sources: [README.md:67-113], [docs/source/notes/quickstart.md:1-27]

## System Architecture

The OpenDelta framework is built around core components that work together to enable parameter-efficient tuning:

```mermaid
graph TD
    A["OpenDelta Framework"] --> B["Core Components"]
    A --> C["Integration Interfaces"]
    A --> D["Utilities"]
    
    B --> B1["DeltaBase"]
    B --> B2["AutoDeltaModel"]
    B --> B3["BaseDeltaConfig"]
    B --> B4["AutoDeltaConfig"]
    
    C --> C1["Hugging Face Transformers"]
    C --> C2["BMTrain"]
    C --> C3["OpenPrompt"]
    
    D --> D1["Name-based Addressing"]
    D --> D2["Visualization"]
    D --> D3["Delta Center"]
    D --> D4["Save/Load Mechanism"]
    
    F["Pre-trained Models"] <--> A
```

The `DeltaBase` class serves as the foundation for all delta model implementations, while the `AutoDeltaModel` and `AutoDeltaConfig` classes provide convenient interfaces for model creation and configuration. The framework integrates with various external libraries and provides utilities for module addressing, visualization, and model sharing.

Sources: System Architecture Diagram 1, [opendelta/__init__.py:11-24]

## Supported Models

OpenDelta provides default configurations for commonly used pre-trained models and their derivatives:

| Model | LoRA | Adapter | Prefix | BitFit | Soft Prompt | Compacter |
|-------|------|---------|--------|--------|-------------|-----------|
| BERT | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| RoBERTa | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| T5 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| GPT-2 | ✓ | ✓ | ✓ | ✓ | - | ✓ |
| DeBERTa-v2 | ✓ | ✓ | - | ✓ | - | ✓ |
| OPT | ✓ | ✓ | ✓ | ✓ | - | ✓ |

For models not listed above, custom configurations can be created using the name-based addressing system. For more details, see [Core Components](#2).

Sources: [docs/source/notes/quickstart.md:29-37], [docs/source/notes/examples.md:3-14]

## Integration Capabilities

OpenDelta can be integrated with several frameworks to enhance its capabilities:

1. **BMTrain**: For distributed training of large models
2. **OpenPrompt**: For prompt-based learning approaches
3. **Accelerate**: For simplified distributed training
4. **Delta Center**: For sharing and discovering pre-trained delta models

See [Integration with Other Frameworks](#5) for more details on these integrations.

Sources: [docs/source/notes/withbmtrain.md:1-12], [docs/source/notes/withaccelerate.md:1-3], [docs/source/notes/deltacenter.md:1-33]

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/notes/autodelta.md](docs/source/notes/autodelta.md)
- [docs/source/notes/custom.md](docs/source/notes/custom.md)
- [docs/source/notes/deltacenter.md](docs/source/notes/deltacenter.md)
- [docs/source/notes/inspect.md](docs/source/notes/inspect.md)
- [docs/source/notes/namebasedaddr.md](docs/source/notes/namebasedaddr.md)
- [docs/source/notes/update.md](docs/source/notes/update.md)

</details>



This page provides a comprehensive overview of the key features and capabilities of OpenDelta, a plug-and-play framework for parameter-efficient tuning of pre-trained models. For installation instructions, see [Installation and Setup](#1.2).

## Core Functionality

OpenDelta enables parameter-efficient fine-tuning (delta tuning) by allowing users to modify or add a small number of parameters to pre-trained models while keeping most parameters frozen. This approach significantly reduces computational requirements and storage costs compared to full model fine-tuning.

```mermaid
flowchart TD
    A["Pre-trained Model"] --> B{"OpenDelta Framework"}
    B -->|"1. Add delta parameters"| C["Modified Model"]
    C -->|"2. Freeze backbone parameters"| D["Training-Ready Model"]
    D -->|"3. Train only delta parameters"| E["Fine-tuned Model"]
    E -->|"4. Save delta parameters only"| F["Compact Delta Model"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
```

Sources: [README.md:25-27]()

## Supported Delta Tuning Methods

OpenDelta implements multiple parameter-efficient fine-tuning methods, each with different characteristics and trade-offs:

```mermaid
graph TD
    subgraph "Delta Tuning Methods in OpenDelta"
        A["Delta Tuning Methods"] --> B["Parameter Addition Methods"]
        A --> C["Parameter Modification Methods"]
        
        B --> B1["Adapter"]
        B --> B2["Prefix Tuning"]
        B --> B3["Soft Prompt"]
        
        C --> C1["LoRA<br>(Low-Rank Adaptation)"]
        C --> C2["BitFit"]
        C --> C3["Compacter"]
        C --> C4["LowRankAdapter"]
        C --> C5["ParallelAdapter"]
        
        B1 --> D["Adds bottleneck layers"]
        B2 --> E["Adds prefix vectors<br>to attention layers"]
        B3 --> F["Adds trainable tokens<br>to embedding space"]
        
        C1 --> G["Low-rank decomposition<br>of weight matrices"]
        C2 --> H["Modifies bias terms only"]
        C3 --> I["Uses hypercomplex<br>multiplication"]
        C4 --> J["Combines low-rank<br>and adapter approaches"]
        C5 --> K["Adds parallel adapter<br>modules"]
    end
```

Sources: [README.md:27](), [docs/source/notes/update.md:11-12]()

## Flexible Module Targeting

OpenDelta provides multiple ways to target specific modules within the backbone model for modification:

### Name-Based Addressing

The name-based addressing system allows users to specify which modules to modify using strings that match module names. This approach provides flexibility without requiring knowledge of the model's internal structure.

```mermaid
flowchart TD
    A["Backbone Model"] --> B{"Name-based Addressing"}
    B -->|"End-matching Rules"| C["Match module names<br>ending with pattern"]
    B -->|"Regular Expressions"| D["Match with regex<br>pattern '[r]pattern'"]
    B -->|"Interactive Selection"| E["Visual web interface<br>for module selection"]
    
    C & D & E --> F["Module Selection Result"]
    F --> G["Apply Delta Modifications"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
```

Sources: [docs/source/notes/namebasedaddr.md:4-5](), [docs/source/notes/namebasedaddr.md:85-126]()

### Interactive Module Selection

For users unfamiliar with a model's architecture, OpenDelta provides an interactive web interface to visually select modules for modification. This feature simplifies the module targeting process.

Sources: [docs/source/notes/namebasedaddr.md:128-179]()

## AutoDelta Mechanism

Inspired by Hugging Face's AutoClasses, OpenDelta provides an AutoDelta mechanism for easy experimentation with different delta models:

```mermaid
classDiagram
    class AutoDeltaConfig {
        +from_dict(config_dict)
        +from_json(json_file)
        +to_dict()
    }
    
    class AutoDeltaModel {
        +from_config(config, backbone_model)
        +from_finetuned(path, backbone_model)
        +freeze_module()
        +log()
    }
    
    class BaseDeltaConfig {
        +delta_type
        +modified_modules
        +save_finetuned()
    }
    
    class DeltaBase {
        +backbone_model
        +add_all_delta_to_backbone()
        +freeze_module()
        +log()
    }
    
    AutoDeltaConfig --> BaseDeltaConfig : creates
    AutoDeltaModel --> DeltaBase : creates
    
    class LoraConfig
    class AdapterConfig
    class PrefixConfig
    class BitFitConfig
    
    BaseDeltaConfig <|-- LoraConfig
    BaseDeltaConfig <|-- AdapterConfig
    BaseDeltaConfig <|-- PrefixConfig
    BaseDeltaConfig <|-- BitFitConfig
    
    class LoraModel
    class AdapterModel
    class PrefixModel
    class BitFitModel
    
    DeltaBase <|-- LoraModel
    DeltaBase <|-- AdapterModel
    DeltaBase <|-- PrefixModel
    DeltaBase <|-- BitFitModel
```

Sources: [docs/source/notes/autodelta.md:3-5](), [docs/source/notes/autodelta.md:10-33]()

## Simple API Design

OpenDelta provides a clean, simple API that requires minimal code changes to implement delta tuning:

| Step | Description | Example Code |
|------|-------------|--------------|
| 1. Load backbone model | Load a pre-trained model as usual | `model = AutoModelForSeq2SeqLM.from_pretrained("t5-large")` |
| 2. Add delta modules | Apply a delta model to the backbone | `delta = AutoDeltaModel.from_config(config, backbone_model=model)` |
| 3. Freeze parameters | Freeze all parameters except delta modules | `delta.freeze_module()` |
| 4. Train | Train the model as usual (only delta params updated) | Regular training loop |
| 5. Save | Save only the delta parameters | `delta.save_finetuned("path/to/save")` |

Sources: [README.md:68-114]()

## Model Persistence and Sharing

OpenDelta provides functionality to save only the delta parameters, significantly reducing storage requirements. For example, as noted in the README, a delta model can be as small as 1.443 MB compared to the full backbone model size.

### Delta Center Integration

Delta models can be shared and downloaded through the Delta Center, enabling community collaboration and reuse.

```mermaid
sequenceDiagram
    participant User
    participant BackboneModel
    participant DeltaModel
    participant DeltaCenter
    
    User->>BackboneModel: Load pre-trained model
    User->>DeltaModel: Apply delta model
    User->>DeltaModel: Train delta parameters
    
    alt Save Locally
        User->>DeltaModel: save_finetuned("local_path")
        Note over DeltaModel: Saves delta parameters only
    else Push to Delta Center
        User->>DeltaModel: save_finetuned("model_name", push_to_dc=True)
        DeltaModel->>DeltaCenter: Upload delta model
    end
    
    alt Load from Local
        User->>BackboneModel: Load new pre-trained model
        User->>DeltaModel: from_finetuned("local_path", backbone_model)
    else Load from Delta Center
        User->>BackboneModel: Load new pre-trained model
        User->>DeltaModel: from_finetuned("author/model_name", backbone_model)
        DeltaCenter->>DeltaModel: Download delta model
    end
    
    DeltaModel->>BackboneModel: Apply delta parameters
```

Sources: [README.md:96-108](), [docs/source/notes/deltacenter.md:1-33]()

## Visualization and Inspection Tools

OpenDelta provides tools to visualize and inspect model structures and parameter changes:

```mermaid
flowchart TD
    A["Model Visualization"] --> B["Structure Graph"]
    A --> C["Parameter Status"]
    
    B --> B1["View module hierarchy"]
    B --> B2["Identify delta modules"]
    
    C --> C1["Trainable parameters<br>(shown in blue)"]
    C --> C2["Frozen parameters<br>(shown in grey)"]
    C --> C3["Delta parameters<br>(shown in purple)"]
    
    D["Inspection Utilities"] --> D1["Optimizer inspection"]
    D --> D2["Parameter count"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style B1 fill:#f9f9f9,stroke:#333
    style B2 fill:#f9f9f9,stroke:#333
    style C1 fill:#f9f9f9,stroke:#333
    style C2 fill:#f9f9f9,stroke:#333
    style C3 fill:#f9f9f9,stroke:#333
    style D1 fill:#f9f9f9,stroke:#333
    style D2 fill:#f9f9f9,stroke:#333
```

Sources: [docs/source/notes/inspect.md:2-10](), [docs/source/notes/update.md:6-7]()

## Integration with Other Frameworks

OpenDelta integrates with several popular frameworks and libraries:

| Framework | Description |
|-----------|-------------|
| Hugging Face Transformers | Primary integration for working with transformer-based models |
| BMTrain | Support for accelerated training and model parallelism |
| OpenPrompt | Integration for prompt-based learning |
| Accelerate | Support for distributed training |

Sources: [docs/source/index.md:13-14](), [docs/source/notes/update.md:5]()

## Default Configurations for Popular Models

OpenDelta provides verified default configurations for popular models, making it easy to get started without specifying all parameters manually. This feature was enhanced in version 0.3.0 to support more wrapped models.

Sources: [README.md:145-153](), [docs/source/notes/update.md:15-19]()

## Summary of Key Advantages

OpenDelta's design philosophy emphasizes:

1. **Clean integration**: No need to edit the backbone model's code
2. **Simplicity**: Minimal code changes required to implement delta tuning
3. **Sustainability**: Independence from most changes in external libraries
4. **Extendability**: Various pre-trained models can share the same delta tuning code
5. **Flexibility**: Ability to apply delta tuning to almost any position in pre-trained models

Sources: [docs/source/index.md:8-14]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/notes/examples.md](docs/source/notes/examples.md)
- [docs/source/notes/installation.md](docs/source/notes/installation.md)
- [docs/source/notes/quickstart.md](docs/source/notes/quickstart.md)
- [docs/source/notes/withaccelerate.md](docs/source/notes/withaccelerate.md)
- [docs/source/notes/withbmtrain.md](docs/source/notes/withbmtrain.md)
- [examples/examples_prompt/configs/gen_t5.py](examples/examples_prompt/configs/gen_t5.py)
- [examples/examples_prompt/data_processors/tasks.py](examples/examples_prompt/data_processors/tasks.py)
- [examples/examples_prompt/src/run_npu.py](examples/examples_prompt/src/run_npu.py)
- [examples/tutorial/1_with_openprompt_npu.py](examples/tutorial/1_with_openprompt_npu.py)
- [examples/tutorial/README.md](examples/tutorial/README.md)
- [opendelta/__init__.py](opendelta/__init__.py)
- [opendelta/utils/inspect.py](opendelta/utils/inspect.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides comprehensive guidance on installing OpenDelta and setting it up for parameter-efficient fine-tuning of pre-trained models. For information about the overall architecture and components, see [Architecture Overview](#1.3).

## Prerequisites

Before installing OpenDelta, ensure you have the following prerequisites installed:

- Python 3.8+ (tested on Python 3.8, other versions likely work as well)
- PyTorch 1.8.0+
- Transformers 4.10.0+ (up to 4.27.1)

Sources: [requirements.txt:1-3](), [setup.py:7-9]()

## Installation Methods

OpenDelta can be installed using one of the following methods:

### Method 1: Install from PyPI (Stable Release)

```bash
pip install opendelta
```

This installs the latest stable release from PyPI.

### Method 2: Install Latest Development Version

```bash
pip install git+https://github.com/thunlp/OpenDelta.git
```

This installs the latest development version directly from the GitHub repository.

### Method 3: Build from Source

```bash
git clone git@github.com:thunlp/OpenDelta.git
cd OpenDelta
python setup.py install  # for regular installation
# OR
python setup.py develop  # if you plan to modify the code
```

Sources: [docs/source/notes/installation.md:9-31]()

## Installation Flow Diagram

```mermaid
flowchart TD
    A["Choose Installation Method"] --> B["Install from PyPI"]
    A --> C["Install from GitHub"]
    A --> D["Build from Source"]
    
    B --> E["pip install opendelta"]
    C --> F["pip install git+https://github.com/thunlp/OpenDelta.git"]
    
    D --> G["Clone Repository"]
    G --> H["cd OpenDelta"]
    H --> I1["python setup.py install"]
    H --> I2["python setup.py develop"]
    
    E & F & I1 & I2 --> J["Dependencies Installed:
    - torch>=1.8.0
    - transformers>=4.10.0,<=4.27.1
    - datasets>=1.17.0
    - sentencepiece>=0.1.96
    - etc."]
    
    J --> K["OpenDelta Ready to Use"]
```

Sources: [requirements.txt:1-14](), [setup.py:7-20](), [docs/source/notes/installation.md:9-31]()

## Basic Setup

After installing OpenDelta, here's how to set it up for basic use:

### 1. Import Required Modules

```python
from transformers import AutoModelForSequenceClassification
from opendelta import AdapterModel  # or other delta models
```

### 2. Load Pre-trained Model and Apply Delta Model

```python
# Load pre-trained model
model = AutoModelForSequenceClassification.from_pretrained("bert-large-cased")

# Apply delta model
delta_model = AdapterModel(model)
delta_model.freeze_module(exclude=["deltas", "classifier"])  # Freeze non-delta parameters
```

### 3. Use the Model for Training

The model can now be used with standard PyTorch training loops. After training, save just the delta parameters:

```python
# After training, save the delta model
delta_model.save_finetuned("finetuned_model_path")
```

Sources: [docs/source/notes/quickstart.md:3-27](), [opendelta/__init__.py:11-24]()

## Basic Setup Flow Diagram

```mermaid
flowchart TD
    A["Import OpenDelta Modules"] --> B["Load Pre-trained Model"]
    B --> C["Create Delta Model"]
    C --> D["Freeze Non-Delta Parameters"]
    D --> E["Train Model"]
    E --> F["Save Delta Parameters"]
    
    subgraph "Available Delta Models"
        G1["LoraModel"]
        G2["AdapterModel"]
        G3["PrefixModel"]
        G4["BitFitModel"]
        G5["SoftPromptModel"]
        G6["CompacterModel"]
        G7["LowRankAdapterModel"]
        G8["ParallelAdapterModel"]
    end
    
    C --> "Available Delta Models"
```

Sources: [opendelta/__init__.py:11-24]()

## Supported Pre-trained Models

OpenDelta currently supports the following models and their derivative models in their default configurations:

- BERT
- DeBERTa-v2
- GPT2
- OPT
- RoBERTa
- T5

For models not in this list, refer to the detailed custom usage documentation.

Sources: [docs/source/notes/quickstart.md:29-37]()

## Integration with Other Frameworks

OpenDelta can be integrated with other frameworks to enable additional functionality:

### Integration with BMTrain

BMTrain is an efficient toolkit for training large models in a distributed manner. To use OpenDelta with BMTrain:

```python
# Pass backend='bmt' in delta model initialization
delta_model = AdapterModel(model, backend='bmt')
```

Sources: [docs/source/notes/withbmtrain.md:1-12]()

### Integration with OpenPrompt

OpenPrompt is a framework for prompt-based learning. To use OpenDelta with OpenPrompt:

```python
from openprompt import PromptForClassification
from opendelta import LoraModel

# Load model and tokenizer via OpenPrompt
plm, tokenizer, model_config, WrapperClass = load_plm("t5", "t5-base")

# Apply delta model
delta_model = LoraModel(backbone_model=plm, modified_modules=["SelfAttention.q", "SelfAttention.v"])
delta_model.freeze_module(exclude=["deltas"], set_state_dict=True)

# Create prompt model
prompt_model = PromptForClassification(plm=plm, template=mytemplate, verbalizer=myverbalizer)
```

Sources: [examples/tutorial/1_with_openprompt_npu.py:98-104]()

## Integration Architecture Diagram

```mermaid
flowchart TD
    A["OpenDelta Framework"] --> B["Core Components"]
    
    B --> B1["DeltaBase"]
    B --> B2["AutoDeltaModel"]
    B --> B3["BaseDeltaConfig"]
    
    A --- C["Integration Options"]
    
    C --> C1["BMTrain Integration"]
    C --> C2["OpenPrompt Integration"]
    C --> C3["HuggingFace Accelerate"]
    
    C1 --> D1["Distributed Training"]
    C2 --> D2["Prompt-based Learning"]
    C3 --> D3["Multi-GPU Training"]
    
    subgraph "Supported Delta Methods"
        E1["LoRA"]
        E2["Adapter"]
        E3["Prefix Tuning"]
        E4["BitFit"]
        E5["Soft Prompt"]
        E6["Compacter"]
    end
    
    B1 --> "Supported Delta Methods"
```

Sources: [docs/source/notes/withbmtrain.md:1-12](), [examples/tutorial/1_with_openprompt_npu.py:98-104](), [docs/source/notes/withaccelerate.md:1-3]()

## Compatibility Table

The following table shows the compatibility of various delta methods with different pre-trained models:

| Model      | LoRA | BitFit | Adapter | Prefix Tuning | Soft Prompt | Compacter |
|------------|:----:|:------:|:-------:|:-------------:|:-----------:|:---------:|
| T5         | ✓    | ✓      | ✓       | ✓             | ✓           | ✓         |
| GPT-2      | ✓    | ✓      | ✓       | ✓             | ✓           | ✓         |
| BART       | ✓    | ✓      | ✓       | ✓             | ✓           | ✓         |
| DistilBERT | ✓    | ✓      | ✓       | ✓             | ✓           | ✓         |
| RoBERTa    | ✓    | ✓      | ✓       | ✓             | ✓           | ✓         |
| BERT       | ✓    | ✓      | ✓       | ✓             | ✓           | ✓         |
| DeBERTa-v2 | ✓    | ✓      | ✓       | ✓             | ✓           | ✓         |

Sources: [docs/source/notes/examples.md:1-14]()

## Checking Installation

After installing OpenDelta, you can verify the installation by importing the package and checking the version:

```python
import opendelta
print(opendelta.__version__)
```

You can also use the `inspect_module_statistics` function to check the parameters in a model:

```python
from opendelta.utils.inspect import inspect_module_statistics
inspect_module_statistics(model)
```

This will show statistics about total parameters, trainable parameters, and delta parameters in the model.

Sources: [opendelta/utils/inspect.py:21-62]()

## Troubleshooting

### Common Installation Issues

1. **Dependency Conflicts**: If you encounter dependency conflicts, try creating a new virtual environment before installing OpenDelta.

2. **CUDA Compatibility**: Make sure your PyTorch version is compatible with your CUDA version if you're using GPU acceleration.

3. **NPU Support**: For Huawei NPU support, ensure that you have the `torch_npu` package installed.

Sources: [opendelta/utils/inspect.py:10-17](), [examples/examples_prompt/src/run_npu.py:36-64]()

### Hardware Compatibility

OpenDelta supports both CUDA and NPU (Neural Processing Unit) devices. For NPU support, the code checks for the availability of the `torch_npu` package:

```python
def is_torch_npu_available():
    if importlib.util.find_spec("torch_npu") is None:
        return False
    import torch
    import torch_npu 
    return hasattr(torch, "npu") and torch.npu.is_available()
```

Sources: [opendelta/utils/inspect.py:10-17](), [examples/examples_prompt/src/run_npu.py:36-64](), [examples/tutorial/1_with_openprompt_npu.py:108-111]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/notes/deltacenter.md](docs/source/notes/deltacenter.md)
- [docs/source/notes/update.md](docs/source/notes/update.md)
- [opendelta/auto_delta.py](opendelta/auto_delta.py)
- [opendelta/basemodel.py](opendelta/basemodel.py)
- [opendelta/delta_models/lora.py](opendelta/delta_models/lora.py)
- [opendelta/utils/structure_mapping.py](opendelta/utils/structure_mapping.py)

</details>



This page provides a comprehensive overview of the OpenDelta framework's architecture, explaining how its components interact to enable parameter-efficient tuning of pre-trained models. For installation instructions, see [Installation and Setup](#1.2). For detailed information about specific delta tuning methods, see [Delta Tuning Methods](#3).

## Core Architecture Components

OpenDelta's architecture is designed around a flexible plugin system that allows for modifying pre-trained models (backbone models) by adding small, trainable delta modules while keeping most of the original parameters frozen.

### High-Level Component Overview

```mermaid
graph TD
    subgraph "OpenDelta Framework"
        A["DeltaBase"] --> B["Delta Models"]
        A --> C["Module Addressing"]
        A --> D["Module Modification"]
        
        B --> B1["LoraModel"]
        B --> B2["AdapterModel"]
        B --> B3["PrefixModel"]
        B --> B4["BitFitModel"]
        B --> B5["Other Delta Models"]
        
        C --> C1["Name-based Addressing"]
        C --> C2["CommonStructureMap"]
        
        D --> D1["Replace Module"]
        D --> D2["Insert Module"]
        D --> D3["Modify Module"]
        
        E["AutoDeltaModel"] --> A
        F["AutoDeltaConfig"] --> G["Config Classes"]
        G --> G1["LoraConfig"]
        G --> G2["AdapterConfig"]
        G --> G3["Other Configs"]
        
        H["Utility Functions"] --> H1["Visualization"]
        H --> H2["Parameter Statistics"]
        H --> H3["Save/Load Mechanism"]
    end
    
    I["Pre-trained Models"] <--> A
```

Sources: [basemodel.py:52-706](), [auto_delta.py:12-389]()

The architecture is built around several key components:

1. **DeltaBase**: The foundational class that all delta implementations inherit from
2. **Delta Model Implementations**: Specific parameter-efficient tuning methods (LoRA, Adapter, etc.)
3. **Module Addressing System**: For targeting specific modules within the backbone model
4. **Auto Classes**: For simplified instantiation of delta models and configurations
5. **Utility Functions**: For model inspection, visualization, and persistence

## Core Component Details

### DeltaBase Class

The `DeltaBase` class is the foundation of the entire OpenDelta framework, providing the core functionality for:

1. Modifying a backbone model by replacing, inserting, or modifying specific modules
2. Freezing parameters that shouldn't be trained
3. Saving and loading delta models
4. Tracking delta parameters for visualization and inspection

```mermaid
classDiagram
    class DeltaBase {
        +backbone_model
        +modified_modules: List[str]
        +exclude_modules: List[str]
        +unfrozen_modules: List[str]
        +common_structure: bool
        +structure_mapping
        +backend: str
        +add_all_delta_to_backbone()
        +update_module()
        +freeze_module()
        +find_key()
        +mark_as_delta()
        +replace_module()
        +insert_module()
        +modify_module()
        +save_finetuned()
        +log()
    }
    
    class SaveLoadMixin {
        +save_finetuned()
        +from_finetuned()
    }
    
    DeltaBase --|> SaveLoadMixin: inherits
    
    class nn.Module {
        +parameters()
        +forward()
    }
    
    DeltaBase --|> nn.Module: inherits
```

Sources: [basemodel.py:52-146]()

### Delta Model Implementations

OpenDelta provides various delta tuning method implementations, all inheriting from `DeltaBase`:

```mermaid
classDiagram
    class DeltaBase {
        +delta_type: str
        +default_modified_modules: List[str]
        +update_module(module, key)
    }
    
    class LoraModel {
        +delta_type: "lora"
        +default_modified_modules: ["attn@.q@", "attn@.v@"]
        +update_module(module, key)
        +new_module_like(child_module)
    }
    
    class AdapterModel {
        +delta_type: "adapter"
        +default_modified_modules: [...]
        +update_module(module, key)
    }
    
    class PrefixModel {
        +delta_type: "prefix"
        +default_modified_modules: [...]
        +update_module(module, key)
    }
    
    DeltaBase <|-- LoraModel: inherits
    DeltaBase <|-- AdapterModel: inherits
    DeltaBase <|-- PrefixModel: inherits
```

Sources: [lora.py:68-164](), [basemodel.py:52-146]()

Each delta model provides its own implementation of the `update_module` method, which defines how it modifies the backbone model. For example, `LoraModel` adds low-rank adaptation matrices, while `AdapterModel` inserts adapter layers.

### Automatic Configuration and Model Creation

OpenDelta provides automatic configuration and model creation through the `AutoDeltaConfig` and `AutoDeltaModel` classes. This simplifies the process of creating and loading delta models.

```mermaid
sequenceDiagram
    participant User
    participant AutoDeltaConfig
    participant ConfigClass
    participant AutoDeltaModel
    participant DeltaModelClass
    participant BackboneModel
    
    User->>AutoDeltaConfig: from_dict({"delta_type": "lora", ...})
    AutoDeltaConfig->>ConfigClass: Load LoraConfig
    ConfigClass-->>User: config instance
    
    User->>AutoDeltaModel: from_config(config, backbone_model)
    AutoDeltaModel->>DeltaModelClass: Find appropriate model class
    DeltaModelClass->>DeltaModelClass: Initialize with config
    DeltaModelClass->>BackboneModel: Modify backbone model
    DeltaModelClass-->>User: delta_model instance
    
    alt Load from finetuned
        User->>AutoDeltaModel: from_finetuned(path, backbone_model)
        AutoDeltaModel->>AutoDeltaConfig: Load config from path
        AutoDeltaConfig-->>AutoDeltaModel: config
        AutoDeltaModel->>DeltaModelClass: Initialize with config
        DeltaModelClass->>DeltaModelClass: Load weights
        DeltaModelClass->>BackboneModel: Modify backbone model
        DeltaModelClass-->>User: delta_model instance
    end
```

Sources: [auto_delta.py:83-369]()

## Module Addressing System

OpenDelta uses a sophisticated name-based addressing system to target specific modules within the backbone model. This is a critical part of the architecture as it determines which modules will be modified by the delta model.

### Name-Based Addressing

The module addressing system works by taking a list of module names (strings) that should be modified, and then finding these modules within the backbone model's hierarchy.

```mermaid
flowchart TD
    A["find_key(key, target_list)"] --> B{Is key in exclude_modules?}
    B -->|Yes| C["Return False"]
    B -->|No| D["Check if key matches any target"]
    D --> E{Does structure_mapping exist?}
    E -->|Yes| F["Use CommonStructureMap"]
    E -->|No| G["Direct string matching"]
    F --> H["Return match result"]
    G --> H
```

Sources: [basemodel.py:324-347]()

### Common Structure Mapping

The `CommonStructureMap` provides a way to adapt delta models to different backbone architectures by mapping between common module types across different models. This allows users to use the same delta configuration across different backbone models.

```mermaid
classDiagram
    class CommonStructureMap {
        +matched_pairs: dict
        +transform(org_key, strict, warning)
        +find_sub_common_structure(module, prefix, matched_pairs)
    }
```

Sources: [structure_mapping.py:68-115]()

## Module Modification Methods

OpenDelta provides several methods to modify modules in the backbone model:

1. **Replace Module**: Replaces a module entirely with a delta module
2. **Insert Module**: Inserts a delta module before, after, or in parallel with the original module
3. **Modify Module**: Modifies the parameters or behavior of the original module

```mermaid
flowchart TD
    A["add_all_delta_to_backbone(backbone, modified_modules)"] --> B["For each module key in backbone"]
    B --> C{"find_key(key, modified_modules)"}
    C -->|Match found| D["update_module(backbone, key)"]
    C -->|No match| B
    D --> E{"Delta type?"}
    E -->|"LoRA"| F["insert_parallel_module()"]
    E -->|"Adapter"| G["insert_sequential_module()"]
    E -->|"BitFit"| H["modify_module()"]
    E -->|"Prefix"| I["replace_module()"]
```

Sources: [basemodel.py:188-218](), [basemodel.py:507-537](), [basemodel.py:546-635]()

## Typical Workflow

The typical workflow for using OpenDelta involves:

1. Loading a pre-trained model
2. Creating a delta model configuration
3. Initializing the delta model with the backbone model
4. Freezing non-delta parameters
5. Fine-tuning the model
6. Saving only the delta parameters

```mermaid
sequenceDiagram
    participant User
    participant BackboneModel
    participant DeltaModel
    participant DeltaConfig
    
    User->>BackboneModel: Load pre-trained model
    User->>DeltaConfig: Create configuration
    User->>DeltaModel: Initialize with backbone_model
    DeltaModel->>BackboneModel: Add delta modules
    DeltaModel->>BackboneModel: freeze_module()
    User->>BackboneModel: Fine-tune model
    User->>DeltaModel: save_finetuned()
    
    alt Load existing delta
        User->>BackboneModel: Load pre-trained model
        User->>DeltaModel: from_finetuned(path, backbone_model)
        DeltaModel->>BackboneModel: Apply delta modules
    end
```

Sources: [README.md:71-142]()

## Parameter Management

One of the key features of OpenDelta is its ability to manage which parameters are trainable and which are frozen. This is accomplished through:

1. Marking delta parameters with a special attribute (`_is_delta`)
2. Using a parameter freezing mechanism that excludes delta parameters
3. Tracking trainable parameter statistics for reporting

```mermaid
flowchart TD
    A["freeze_module()"] --> B["_freeze_module_recursive()"]
    B --> C{Is leaf module?}
    C -->|Yes| D["For each parameter"]
    D --> E{Is in exclude list or is delta?}
    E -->|Yes| F["Keep parameter trainable"]
    E -->|No| G["Freeze parameter (requires_grad=False)"]
    C -->|No| H["Process non-module parameters"]
    H --> I["For each child module"]
    I --> J{Is child in exclude list?}
    J -->|Yes| I
    J -->|No| B
```

Sources: [basemodel.py:250-318]()

## Integration with Other Frameworks

OpenDelta is designed to integrate seamlessly with other frameworks and libraries:

| Framework | Integration Method | Purpose |
|-----------|-------------------|---------|
| Hugging Face Transformers | Direct model modification | Apply delta tuning to pre-trained models |
| BMTrain | Backend selection | Enable distributed training for large models |
| OpenPrompt | API integration | Combine delta tuning with prompt-based learning |
| Delta Center | save_finetuned with push_to_dc | Share and discover pre-trained delta models |

Sources: [README.md:35-38](), [docs/source/notes/deltacenter.md:1-34]()

## Key Entities and Relationship Summary

The following diagram summarizes the key entities in OpenDelta and their relationships:

```mermaid
graph TD
    subgraph "Core Classes"
        A["DeltaBase"] --> B["Delta Models (LoRA, Adapter, etc.)"]
        C["BaseDeltaConfig"] --> D["Delta Configs (LoraConfig, etc.)"]
        E["AutoDeltaModel"] --> A
        F["AutoDeltaConfig"] --> C
    end
    
    subgraph "Backbone Model"
        G["Pre-trained Model"] --> H["Modules to Modify"]
        I["Frozen Parameters"] --> G
        J["Delta Parameters"] --> G
    end
    
    subgraph "Utilities"
        K["CommonStructureMap"]
        L["Name-based Addressing"]
        M["Save/Load Mechanism"]
        N["Visualization"]
    end
    
    A --> G
    K --> L
    A --> L
    A --> M
    A --> N
    A --> J
```

Sources: [basemodel.py:1-706](), [auto_delta.py:1-389](), [lora.py:1-164]()

## Conclusion

OpenDelta provides a flexible, modular architecture for parameter-efficient fine-tuning of pre-trained models. Its key components include:

1. A foundational `DeltaBase` class that provides core functionality
2. Various delta model implementations (LoRA, Adapter, etc.)
3. A sophisticated module addressing system
4. Automatic configuration and model creation
5. Integration with other frameworks

This architecture allows users to easily apply delta tuning to a wide range of pre-trained models, significantly reducing the computational and storage requirements for fine-tuning large models.

---

# Page: Core Components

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

# Page: DeltaBase Class

# DeltaBase Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendelta/basemodel.py](opendelta/basemodel.py)
- [opendelta/delta_models/lora.py](opendelta/delta_models/lora.py)

</details>



## Purpose and Overview

The `DeltaBase` class is the foundation for all delta model implementations in OpenDelta. It provides essential functionality for parameter-efficient fine-tuning by enabling module addressing, modification, and parameter management within a pre-trained backbone model. This abstract base class defines the common interface and behaviors shared by all delta tuning methods such as LoRA, Adapter, Prefix, and others.

For specific delta tuning methods that build on this class, see [Delta Tuning Methods](#3).

Sources: [opendelta/basemodel.py:52-785]()

## Class Definition and Attributes

```mermaid
classDiagram
    class DeltaBase {
        +String delta_type
        +List[str] default_modified_modules
        +List[str] default_exclude_modules
        +BaseDeltaConfig config_class
        +List[str] default_unfrozen_modules
        +boolean _need_pseudo_data
        +List[str] _supported_backends
        +backbone_model
        +__init__(backbone_model, modified_modules, etc)
        +update_module(module, key)
        +add_all_delta_to_backbone(backbone, modified_modules)
        +freeze_module(module, exclude, set_state_dict)
        +insert_module(module, method, delta_module, etc)
        +replace_module(parent_module, child_name, etc)
        +attach(module, reset_state_dict)
        +detach(module, reset_state_dict)
    }

    class LoraModel {
        +String delta_type = "lora"
        +List[str] default_modified_modules = ["attn@.q@", "attn@.v@"]
        +update_module(module, key)
        +new_module_like(child_module)
    }

    class OtherDeltaModels {
        +String delta_type = "..."
        +update_module(module, key)
        +...()
    }

    DeltaBase <|-- LoraModel
    DeltaBase <|-- OtherDeltaModels
```

The `DeltaBase` class defines several important class attributes:

| Attribute | Description |
|-----------|-------------|
| `delta_type` | Name of the delta module type, used by `AutoDeltaModel` |
| `default_modified_modules` | Default modules to be modified by the delta method |
| `default_exclude_modules` | Modules to be excluded from modification (default: `["lm_head"]`) |
| `config_class` | Configuration class for the delta model |
| `default_unfrozen_modules` | Modules that should not be frozen (default: `["deltas"]`) |
| `_need_pseudo_data` | Whether the delta model needs pseudo data for initialization |
| `_supported_backends` | Supported backends (e.g., "hf" for Hugging Face) |

Sources: [opendelta/basemodel.py:92-98]()

## Initialization and Core Functionality

```mermaid
sequenceDiagram
    participant User
    participant DeltaModel as "DeltaBase subclass"
    participant BackboneModel as "Backbone Model"
    participant Module as "Target Module"
    
    User->>DeltaModel: __init__(backbone_model, modified_modules, ...)
    DeltaModel->>DeltaModel: Store configuration
    DeltaModel->>BackboneModel: add_all_delta_to_backbone()
    loop For each target module
        DeltaModel->>BackboneModel: find_module(key)
        BackboneModel-->>DeltaModel: parent, name, module
        DeltaModel->>Module: update_module() or insert_module()
    end
    DeltaModel->>DeltaModel: mark_as_delta()
    User->>DeltaModel: freeze_module()
    DeltaModel->>BackboneModel: Freeze non-delta parameters
```

The `DeltaBase` constructor takes several important parameters:

| Parameter | Description |
|-----------|-------------|
| `backbone_model` | The pre-trained model to modify |
| `modified_modules` | List of module keys to modify (if None, uses defaults) |
| `exclude_modules` | List of module keys to exclude from modification |
| `unfrozen_modules` | List of modules not to freeze when freezing the backbone |
| `interactive_modify` | Whether to use interactive modification |
| `common_structure` | Whether to use common structure mapping |
| `backend` | Backend framework ("hf" for Hugging Face, "bmt" for BMTrain) |

Sources: [opendelta/basemodel.py:99-149]()

### Module Addressing and Modification

One of the key features of `DeltaBase` is its ability to locate and modify specific modules within a backbone model using name-based addressing.

```mermaid
flowchart TD
    A["find_key(key, targets)"] --> B{"Is key in exclude_modules?"}
    B -->|Yes| C["Return False"]
    B -->|No| D{"Use structure_mapping?"}
    D -->|Yes| E["Transform key using structure_mapping"]
    D -->|No| F["Use original key"]
    E --> G{"Does key match any target?"}
    F --> G
    G -->|Yes| H["Return True"]
    G -->|No| I["Return False"]
    
    J["add_all_delta_to_backbone()"] --> K["Loop through all modules"]
    K --> L["Call find_key() to check if module should be modified"]
    L -->|Yes| M["Call update_module() on matching module"]
    L -->|No| N["Skip module"]
    M --> O["Apply pseudo data if needed"]
    O --> P["Mark parameters as delta"]
```

The modification process involves these key methods:

- `find_key(key, target_list)`: Determines if a module key matches any target pattern, accounting for exclusions and structure mapping
- `find_module(root_module, key)`: Locates a module within the backbone model, returning parent, child name, and child reference
- `update_module(module, key)`: Abstract method implemented by subclasses to modify a specific module
- `add_all_delta_to_backbone(backbone, modified_modules)`: Main method that iterates through modules and applies modifications

Sources: [opendelta/basemodel.py:187-218](), [opendelta/basemodel.py:324-347](), [opendelta/basemodel.py:469-487](), [opendelta/basemodel.py:244-246]()

## Module Modification Strategies

The `DeltaBase` class supports three main strategies for modifying modules:

### 1. Replacement

```mermaid
flowchart TB
    subgraph "Before Replacement"
        A1["Parent Module"] --> B1["Original Child Module"]
    end
    
    subgraph "After Replacement"
        A2["Parent Module"] --> B2["Delta Module"]
    end
    
    C["replace_module()"] --> |"Replaces"| D["Child module with delta module"]
```

`replace_module(parent_module, child_name, child_module, new_module, delta_name)`: Replaces a child module with a new delta module.

Sources: [opendelta/basemodel.py:507-537]()

### 2. Sequential Insertion

```mermaid
flowchart LR
    subgraph "Sequential Insertion"
        A["Input"] --> B["Delta Module"]
        B --> C["Original Module"]
        C --> D["Output"]
    end
```

`insert_sequential_module(module, delta_module, delta_name, strict, _delta_info)`: Inserts a delta module in sequence with the original module, modifying the forward function.

Sources: [opendelta/basemodel.py:598-614]()

### 3. Parallel Insertion

```mermaid
flowchart LR
    subgraph "Parallel Insertion"
        A["Input"] --> B["Original Module"]
        A --> C["Delta Module"]
        B --> D["Combiner"]
        C --> D
        D --> E["Output"]
    end
```

`insert_parallel_module(module, delta_module, delta_name, strict, _delta_info)`: Inserts a delta module in parallel with the original module.

Sources: [opendelta/basemodel.py:617-634]()

## Parameter Management

A critical functionality of the `DeltaBase` class is managing which parameters are trainable during fine-tuning.

```mermaid
flowchart TD
    A["freeze_module()"] --> B["_freeze_module_recursive()"]
    B --> C{"Is leaf module?"}
    C -->|Yes| D["Loop through parameters"]
    C -->|No| E["Process non-module parameters"]
    E --> F["Recursively process child modules"]
    D --> G{"Parameter in exclude list?"}
    G -->|Yes| H["Keep parameter trainable"]
    G -->|No| I{"Is delta parameter?"}
    I -->|Yes| J["Keep parameter trainable"]
    I -->|No| K["Freeze parameter (requires_grad=False)"]
```

Key methods for parameter management include:

- `freeze_module(module, exclude, set_state_dict)`: Freezes parameters not part of the delta model
- `mark_as_delta(module)`: Marks parameters as delta parameters by setting the `_is_delta` attribute
- `set_active_state_dict(module)`: Modifies the state_dict function to only include trainable parameters
- Various utility methods like `trainable_parameters_names()`, `num_trainable_parameters()`, etc.

Sources: [opendelta/basemodel.py:250-318](), [opendelta/basemodel.py:231-242](), [opendelta/basemodel.py:637-653]()

## Delta Module Lifecycle Management

The `DeltaBase` class provides methods to temporarily attach and detach delta modules from the backbone model.

```mermaid
sequenceDiagram
    participant User
    participant DeltaModel
    participant BackboneModel
    participant Module

    User->>DeltaModel: detach(backbone_model)
    loop For each modified module
        DeltaModel->>Module: Check for _delta_infos
        alt if replacement
            DeltaModel->>Module: Restore original module
        else if insertion
            DeltaModel->>Module: Restore original forward function
        end
        DeltaModel->>Module: Update state to "off"
    end

    User->>DeltaModel: attach(backbone_model)
    loop For each modified module
        DeltaModel->>Module: Check for _delta_infos
        alt if replacement
            DeltaModel->>Module: Re-apply delta module
        else if insertion
            DeltaModel->>Module: Re-wrap forward function
        end
        DeltaModel->>Module: Update state to "on"
    end
```

Key methods:
- `attach(module, reset_state_dict)`: Reattaches delta modules to the backbone
- `detach(module, reset_state_dict)`: Detaches delta modules from the backbone without deleting them

Sources: [opendelta/basemodel.py:708-743](), [opendelta/basemodel.py:746-783]()

## Implementation Example: LoRA Model

The `LoraModel` class provides a concrete implementation of `DeltaBase` for Low-Rank Adaptation:

```mermaid
flowchart TD
    subgraph "LoRA Implementation"
        A["LoraModel.update_module()"] --> B["Find target module"]
        B --> C["Create LowRankLinear module"]
        C --> D["Insert as parallel module"]
    end
```

In the LoRA implementation:
1. The `update_module()` method locates target linear layers
2. For each layer, it creates a `LowRankLinear` module with the specified rank
3. It inserts this module in parallel with the original linear layer
4. When forward pass runs, both the original layer and the low-rank module process the input, and their outputs are combined

Sources: [opendelta/delta_models/lora.py:68-163]()

## Configuration and Utility Methods

The `DeltaBase` class also provides many utility methods for configuration, logging, and statistics:

- `from_config(config, backbone_model, check_hash)`: Initialize a delta model from a configuration object
- `create_config_from_model()`: Create a configuration object from the current delta model
- `log(module, delta_ratio, trainable_ratio, visualization, cuda_memory)`: Log statistics about the delta model
- `_pseudo_data_to_instantiate(backbone)`: Use pseudo data to initialize delta modules that need dimension information

Sources: [opendelta/basemodel.py:163-185](), [opendelta/basemodel.py:662-674](), [opendelta/basemodel.py:683-702](), [opendelta/basemodel.py:220-229]()

## Usage Workflow

```mermaid
flowchart TD
    A["1. Load pre-trained backbone model"] --> B["2. Initialize delta model"]
    B --> C["3. Delta model modifies backbone"]
    C --> D["4. Freeze backbone parameters"]
    D --> E["5. Train model (only delta parameters updated)"]
    E --> F["6. Save delta model"]
    
    G["Alternative: Load existing delta"] --> H["Apply to backbone model"]
    H --> I["Use for inference or further training"]
```

The typical workflow for using the `DeltaBase` class involves:
1. Loading a pre-trained backbone model
2. Creating a delta model instance by passing the backbone model and configuration
3. The delta model automatically adds delta modules to the specified parts of the backbone
4. Freezing the backbone parameters while keeping delta parameters trainable
5. Training the model, updating only the delta parameters
6. Saving the delta model for future use

Sources: [opendelta/basemodel.py:52-63]()

---

# Page: AutoDeltaModel & AutoDeltaConfig

# AutoDeltaModel & AutoDeltaConfig

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendelta/auto_delta.py](opendelta/auto_delta.py)
- [opendelta/utils/structure_mapping.py](opendelta/utils/structure_mapping.py)

</details>



This document provides technical documentation for the `AutoDeltaModel` and `AutoDeltaConfig` classes in the OpenDelta framework. These classes serve as automatic factory interfaces that simplify the creation and loading of delta models and their configurations, providing a unified API for working with various delta tuning approaches.

For information about the base delta model implementation, see [DeltaBase Class](#2.1). For details about the specific delta tuning methods, see [Delta Tuning Methods](#3).

## 1. Purpose and Overview

The `AutoDeltaModel` and `AutoDeltaConfig` classes provide automatic instantiation of the appropriate delta model and configuration objects based on the specified delta type or from a pre-trained checkpoint. These classes eliminate the need for users to directly import specific delta model implementations, creating a unified interface for working with different delta tuning approaches.

```mermaid
flowchart TD
    A["User Code"] --> B["AutoDeltaConfig"]
    A --> C["AutoDeltaModel"]
    
    B --> D["LoraConfig"]
    B --> E["AdapterConfig"]
    B --> F["PrefixConfig"]
    B --> G["...Other Configs"]
    
    C --> H["LoraModel"]
    C --> I["AdapterModel"]
    C --> J["PrefixModel"]
    C --> K["...Other Models"]
    
    L["Backbone Model"] --> C
    
    subgraph "Auto Classes"
        B
        C
    end
    
    subgraph "Specific Implementations"
        D
        E
        F
        G
        H
        I
        J
        K
    end
```

**Diagram: Auto Classes and Their Relationship to Specific Implementations**

Sources: [opendelta/auto_delta.py:83-369]()

## 2. Key Components and Relationships

The automated model and configuration instantiation is handled through mappings between delta types and their corresponding model and configuration classes.

```mermaid
classDiagram
    class AutoDeltaConfig {
        +from_dict(config_dict, **kwargs)
        +from_finetuned(finetuned_delta_path, **kwargs)
    }
    
    class AutoDeltaModel {
        +from_config(config, backbone_model, **kwargs)
        +from_finetuned(finetuned_delta_path, backbone_model, *model_args, **kwargs)
    }
    
    class _LazyConfigMapping {
        -_mapping
        -_extra_content
        -_modules
        +__getitem__(key)
        +register(key, value)
    }
    
    class _LazyAutoMapping {
        -_config_mapping
        -_reverse_config_mapping
        -_model_mapping
        -_extra_content
        -_modules
        +__getitem__(key)
        +register(key, value)
    }
    
    AutoDeltaConfig --> _LazyConfigMapping : uses
    AutoDeltaModel --> _LazyAutoMapping : uses
    _LazyConfigMapping --> "DELTA_CONFIG_MAPPING" : initialized with
    _LazyAutoMapping --> "DELTA_CONFIG_MAPPING" : reads from
    _LazyAutoMapping --> "DELTA_MODEL_MAPPING" : reads from
```

**Diagram: Class Relationships in Auto Delta Implementation**

Sources: [opendelta/auto_delta.py:12-32](), [opendelta/auto_delta.py:34-79](), [opendelta/auto_delta.py:167-258]()

### 2.1 Delta Type Mappings

The core of the auto functionality is based on two mappings:

1. **DELTA_CONFIG_MAPPING**: Maps delta type strings to their corresponding configuration class names
2. **DELTA_MODEL_MAPPING**: Maps delta type strings to their corresponding model class names

These mappings enable the automatic instantiation of the appropriate classes based on the specified delta type.

```
DELTA_CONFIG_MAPPING = {
    "lora": "LoraConfig",
    "low_rank_adapter": "LowRankAdapterConfig",
    "bitfit": "BitFitConfig",
    "adapter": "AdapterConfig",
    "compacter": "CompacterConfig",
    "prefix": "PrefixConfig",
    "soft_prompt": "SoftPromptConfig",
    "parallel_adapter": "ParallelAdapterConfig",
}
```

```
DELTA_MODEL_MAPPING = {
    "lora": "LoraModel",
    "low_rank_adapter": "LowRankAdapterModel",
    "bitfit": "BitFitModel",
    "adapter": "AdapterModel",
    "compacter": "CompacterModel",
    "prefix": "PrefixModel",
    "soft_prompt": "SoftPromptModel",
    "parallel_adapter": "ParallelAdapterModel",
}
```

Sources: [opendelta/auto_delta.py:12-32]()

## 3. AutoDeltaConfig

The `AutoDeltaConfig` class provides a unified interface for creating and loading delta model configurations.

### 3.1 Initialization

The `AutoDeltaConfig` class cannot be instantiated directly using `__init__()`. Instead, it provides class methods for creating configurations.

### 3.2 Class Methods

#### 3.2.1 from_dict

```python
@classmethod
def from_dict(cls, config_dict: Dict[str, Any], **kwargs)
```

Creates a configuration from a dictionary. The `delta_type` key in the dictionary determines which configuration class to instantiate.

**Example:**
```python
config = AutoDeltaConfig.from_dict({"delta_type": "lora"})  # Creates default LoraConfig
config = AutoDeltaConfig.from_dict({"delta_type": "lora", "lora_r": 5})  # Creates LoraConfig with lora_r=5
```

Sources: [opendelta/auto_delta.py:95-117]()

#### 3.2.2 from_finetuned

```python
@classmethod
def from_finetuned(cls, finetuned_delta_path, **kwargs)
```

Loads a configuration from a finetuned delta model. The path can be:
- A model ID on the Delta Center
- A local directory path
- A path to a configuration JSON file

**Example:**
```python
config = AutoDeltaConfig.from_finetuned("thunlp/FactQA_T5-large_Adapter")
```

Sources: [opendelta/auto_delta.py:120-163]()

### 3.3 Lazy Loading Mechanism

The `AutoDeltaConfig` class uses a lazy loading mechanism implemented by the `_LazyConfigMapping` class to load configuration classes only when they are needed. This improves efficiency by not loading all possible configuration classes upfront.

Sources: [opendelta/auto_delta.py:34-79]()

## 4. AutoDeltaModel

The `AutoDeltaModel` class provides a unified interface for creating and loading delta models.

### 4.1 Initialization

Like `AutoDeltaConfig`, the `AutoDeltaModel` class cannot be instantiated directly using `__init__()`. It provides class methods for creating models.

### 4.2 Class Methods

#### 4.2.1 from_config

```python
@classmethod
def from_config(cls, config, backbone_model, **kwargs) -> DeltaBase
```

Creates a delta model from a configuration. The configuration's type determines which model class to instantiate.

**Example:**
```python
config = AutoDeltaConfig.from_dict({"delta_type": "lora"})
model = AutoModel.from_pretrained("roberta-base")
delta_model = AutoDeltaModel.from_config(config, model)
```

Sources: [opendelta/auto_delta.py:302-330]()

#### 4.2.2 from_finetuned

```python
@classmethod
def from_finetuned(cls, finetuned_delta_path, backbone_model, *model_args, **kwargs) -> DeltaBase
```

Loads a delta model from a finetuned checkpoint. The path can be:
- A model ID on the Delta Center
- A local directory path
- A path to a model checkpoint

This method not only creates the appropriate delta model but also loads the finetuned weights.

**Example:**
```python
model = AutoModel.from_pretrained("roberta-base")
delta_model = AutoDeltaModel.from_finetuned("thunlp/FactQA_T5-large_Adapter", model)
```

Sources: [opendelta/auto_delta.py:332-369]()

### 4.3 Lazy Loading Mechanism

The `AutoDeltaModel` class uses a lazy loading mechanism implemented by the `_LazyAutoMapping` class to load model classes only when they are needed.

Sources: [opendelta/auto_delta.py:167-258]()

## 5. Typical Workflow

The following diagram illustrates the typical workflow when using the `AutoDeltaConfig` and `AutoDeltaModel` classes.

```mermaid
sequenceDiagram
    participant User
    participant AutoDeltaConfig
    participant AutoDeltaModel
    participant BackboneModel
    participant DeltaModel
    
    Note over User: Creating a new delta model
    User->>AutoDeltaConfig: from_dict({"delta_type": "lora", ...})
    AutoDeltaConfig->>User: delta_config
    User->>BackboneModel: Load pre-trained model
    User->>AutoDeltaModel: from_config(delta_config, backbone_model)
    AutoDeltaModel->>DeltaModel: Instantiate appropriate delta model
    AutoDeltaModel->>User: delta_model
    
    Note over User: Loading a pre-trained delta model
    User->>BackboneModel: Load pre-trained model
    User->>AutoDeltaModel: from_finetuned("model_path", backbone_model)
    AutoDeltaModel->>AutoDeltaConfig: Load config from path
    AutoDeltaConfig->>AutoDeltaModel: delta_config
    AutoDeltaModel->>DeltaModel: Instantiate appropriate delta model
    DeltaModel->>DeltaModel: Load weights from checkpoint
    AutoDeltaModel->>User: delta_model
```

**Diagram: Typical Workflow with AutoDeltaConfig and AutoDeltaModel**

Sources: [opendelta/auto_delta.py:302-369]()

## 6. Integration with Other Components

The auto classes integrate with other components of the OpenDelta framework, particularly the `CommonStructureMap` for adapting delta models to different backbone architectures.

```mermaid
flowchart TD
    A["AutoDeltaModel"] --> B["DeltaBase Implementation"]
    B --> C["CommonStructureMap"]
    
    B --> D["Modified Modules in Backbone"]
    
    C --> E["Name-based Module Addressing"]
    
    F["AutoDeltaConfig"] --> G["BaseDeltaConfig Implementation"]
    G --> B
    
    subgraph "Automatic Factory Layer"
        A
        F
    end
    
    subgraph "Implementation Layer"
        B
        G
    end
    
    subgraph "Utility Layer"
        C
        E
    end
    
    subgraph "Target Layer"
        D
    end
```

**Diagram: Integration with Other OpenDelta Components**

Sources: [opendelta/auto_delta.py:302-369](), [opendelta/utils/structure_mapping.py:68-114]()

## 7. Code Examples

### 7.1 Creating a Delta Model from a Configuration

```python
# Create a configuration
delta_config = AutoDeltaConfig.from_dict({
    "delta_type": "lora",
    "lora_r": 8,
    "lora_alpha": 16
})

# Load a backbone model
from transformers import AutoModelForSequenceClassification
backbone_model = AutoModelForSequenceClassification.from_pretrained("roberta-base", num_labels=2)

# Create a delta model
delta_model = AutoDeltaModel.from_config(delta_config, backbone_model)

# Freeze the backbone model parameters
delta_model.freeze_module(exclude=['deltas', 'classifier'])

# Now only delta parameters are trainable
# Train the model...
```

### 7.2 Loading a Pre-trained Delta Model

```python
# Load a backbone model
from transformers import AutoModelForSequenceClassification
backbone_model = AutoModelForSequenceClassification.from_pretrained("roberta-base", num_labels=2)

# Load a pre-trained delta model
delta_model = AutoDeltaModel.from_finetuned("thunlp/FactQA_T5-large_Adapter", backbone_model)

# The delta model is now ready for inference
```

Sources: [opendelta/auto_delta.py:375-389]()

## 8. Summary

The `AutoDeltaModel` and `AutoDeltaConfig` classes provide a simplified, unified interface for working with different delta tuning approaches in OpenDelta. They handle the complexity of instantiating the appropriate model and configuration classes based on the specified delta type or from a pre-trained checkpoint.

These auto classes are central to the OpenDelta framework's usability, allowing users to work with different delta tuning methods without needing to directly import specific implementations.

---

# Page: Name-based Module Addressing

# Name-based Module Addressing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/notes/keyfeature.md](docs/source/notes/keyfeature.md)
- [docs/source/notes/unifyname.md](docs/source/notes/unifyname.md)
- [examples/tutorial/0_regex.py](examples/tutorial/0_regex.py)
- [opendelta/utils/name_based_addressing.py](opendelta/utils/name_based_addressing.py)

</details>



## Purpose and Scope

This document explains how OpenDelta uses name-based addressing to target specific modules within backbone models for parameter-efficient tuning. Name-based addressing is a core utility that enables the plug-and-play functionality of OpenDelta, allowing users to precisely identify which components of a pre-trained model should be modified without altering the backbone model's codebase. For related information about mapping model architectures to a unified naming convention, see [CommonStructureMap](#2.4).

## Overview

Name-based module addressing is the mechanism by which OpenDelta identifies and selects specific modules within a pre-trained model's architecture for applying delta tuning methods. This approach allows for precise targeting of submodules using string patterns and regular expressions, enabling flexible and granular control over which parts of the model are modified.

```mermaid
graph TD
    A["Pre-trained Model"]
    B["Name-based Module Addressing"]
    C["Module Selection"]
    D["Delta Application"]
    E["Modified Model"]

    A -->|"Module Names"| B
    B -->|"Selected Modules"| C
    C --> D
    D --> E

    subgraph "Addressing Methods"
        F["Exact Match"]
        G["Regex Pattern"]
        H["Prefix/Suffix Match"]
    end

    B --- F
    B --- G
    B --- H
```

Sources: [opendelta/utils/name_based_addressing.py:1-46]()

## Addressing Mechanisms

OpenDelta implements several string matching functions to identify modules by their fully qualified names. These mechanisms enable flexible targeting of model components through various pattern matching techniques.

### String Matching Functions

The following table summarizes the key string matching functions used for name-based addressing:

| Function | Purpose | Use Case |
|----------|---------|----------|
| `superstring_in` | Checks if a string is contained in any string in a list | Find modules that contain a specific substring |
| `is_child_key` | Checks if a string in a list is a child key in another string | Identify parent-child module relationships |
| `endswith_in` | Combines regex and normal matching for string endings | Match module names with specific endings |
| `endswith_in_normal` | Checks if a string ends with any string in a list | Match exact module name endings |
| `endswith_in_regex` | Checks if a string matches regex patterns in a list | Match module names using regular expressions |

Sources: [opendelta/utils/name_based_addressing.py:3-44]()

## Addressing Syntax

### Basic String Patterns

The simplest form of module addressing uses direct string patterns to match module names:

```
'attention.output.dense'   # Matches modules with this exact name
```

This will select modules whose fully qualified name ends with "attention.output.dense".

### Regular Expression Patterns

For more flexible matching, OpenDelta supports regular expression patterns by prefixing a pattern with `[r]`:

```
'[r](\d)+\.output.dense'   # Matches modules like "0.output.dense", "1.output.dense", etc.
```

The `[r]` prefix indicates that the string should be interpreted as a regular expression pattern rather than a literal string.

Sources: [examples/tutorial/0_regex.py:10-12](), [opendelta/utils/name_based_addressing.py:19-44]()

## Module Selection Flow

```mermaid
flowchart TD
    A["Input: Model & Pattern List"]
    B{"Process Each Module Name"}
    C{"Is Regex Pattern?"}
    D["Apply Regex Matching"]
    E["Apply Normal String Matching"]
    F["Collect Matched Modules"]
    G["Output: Selected Modules"]

    A --> B
    B --> C
    C -->|"Yes [r] prefix"| D
    C -->|"No"| E
    D --> F
    E --> F
    F --> G
    
    B -->|"Next Module"| B
```

When a list of module patterns is provided to a delta model's constructor, the system:

1. Traverses the backbone model's named modules
2. For each module, checks if its name matches any of the provided patterns
3. Determines whether to use regex or normal string matching
4. Collects all modules that match any of the patterns
5. Returns the selected modules for modification

Sources: [opendelta/utils/name_based_addressing.py:19-44](), [examples/tutorial/0_regex.py:11-14]()

## Usage Example

Name-based addressing is used when initializing a delta model to specify which modules should be modified:

```python
from opendelta import LoraModel
from transformers import AutoModelForSequenceClassification

# Load a pre-trained model
model = AutoModelForSequenceClassification.from_pretrained("roberta-base")

# Apply LoRA to specific modules using name-based addressing
delta_model = LoraModel(
    backbone_model=model, 
    modified_modules=[
        '[r](\d)+\.output.dense',  # Regex pattern for layer numbers followed by .output.dense
        'attention.output.dense'    # Direct string pattern
    ]
)
```

In this example, LoRA modifications are applied to:
1. Any module whose name matches the regex pattern `(\d)+\.output.dense` (e.g., "0.output.dense", "1.output.dense")
2. Any module whose name ends with "attention.output.dense"

Sources: [examples/tutorial/0_regex.py:1-14]()

## Integration with Delta Tuning Methods

Name-based module addressing is a fundamental utility that powers all delta tuning methods in OpenDelta. Each delta method uses the addressing system to identify which modules to modify:

```mermaid
graph TD
    A["Name-based Module Addressing"]
    B["Delta Model Constructor"]
    
    C["LoRA"]
    D["Adapter"]
    E["Prefix Tuning"]
    F["BitFit"]
    G["Other Delta Methods"]
    
    H["Low-rank Matrices"]
    I["Adapter Layers"]
    J["Prefix Vectors"]
    K["Bias Parameters"]
    
    A --> B
    
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    
    C --> H
    D --> I
    E --> J
    F --> K
    
    subgraph "Delta Application"
        H
        I
        J
        K
    end
```

The addressing system enables each delta method to:

1. Precisely locate the target modules in the backbone model
2. Apply the appropriate modifications based on the delta type
3. Ensure that only the intended parameters are modified or added

Sources: [docs/source/notes/keyfeature.md:19-20](), [examples/tutorial/0_regex.py:9-11]()

## Relationship with Common Structure Mapping

Name-based module addressing works closely with the [CommonStructureMap](#2.4) system, which provides a unified naming convention across different transformer architectures. While name-based addressing provides the mechanism for selecting modules, the CommonStructureMap helps:

1. Maintain consistency across different model architectures
2. Abstract away model-specific naming differences
3. Allow users to use common naming patterns across different backbone models

For example, a user can write a generic addressing pattern like `block.$.attn.proj` that will correctly identify the corresponding module in different transformer architectures, without needing to know the specific naming conventions of each model family.

Sources: [docs/source/notes/unifyname.md:1-81]()

## Best Practices

When using name-based module addressing:

1. **Visualize First**: Use visualization tools to understand the model structure before defining addressing patterns
   ```python
   from bigmodelvis import Visualization
   Visualization(model).structure_graph()
   ```

2. **Start Specific**: Begin with specific module names and then generalize with patterns as needed

3. **Verify Selection**: After applying a delta model, use the `log()` method to confirm the correct modules were selected
   ```python
   delta_model.log()
   ```

4. **Combine with CommonStructureMap**: For more portable code, use the common structure naming convention when applicable

Sources: [examples/tutorial/0_regex.py:5-14](), [docs/source/notes/unifyname.md:14-16]()

## Conclusion

Name-based module addressing is a core utility in OpenDelta that enables precise targeting of backbone model components for parameter-efficient tuning. By providing flexible pattern matching mechanisms, it supports the plug-and-play design philosophy of OpenDelta, allowing users to implement delta tuning methods without modifying the backbone model's codebase.

---

# Page: CommonStructureMap

# CommonStructureMap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendelta/auto_delta.py](opendelta/auto_delta.py)
- [opendelta/utils/structure_mapping.py](opendelta/utils/structure_mapping.py)

</details>



## Purpose and Scope

The CommonStructureMap is a critical component in OpenDelta that enables delta models to adapt to different backbone architectures by mapping specific model structures to standardized naming conventions. This page documents the functionality, implementation, and usage of the CommonStructureMap system. For information about the related name-based module addressing system that works with CommonStructureMap, see [Name-based Module Addressing](#2.3).

## Overview

The CommonStructureMap serves as a translation layer between specific model architectures and a common structure representation. This allows delta tuning methods to be applied consistently across various pre-trained models, even when they have different internal naming conventions or structural organizations.

```mermaid
graph TD
    subgraph "CommonStructureMap System"
        A["Pre-trained Model"] --> B["CommonStructureMap"]
        B --> C["Standardized Module Addressing"]
        C --> D["Delta Application"]
        
        B -->|"transform()"| E["Mapped Module Paths"]
        F["CoreMappings"] --> B
    end
```

Sources: [opendelta/utils/structure_mapping.py:68-115]()

## Technical Implementation

CommonStructureMap works by recursively traversing the backbone model's architecture and identifying modules that match predefined patterns stored in `CoreMappings`. Once identified, these modules are mapped to standardized naming conventions, creating a consistent interface for delta models.

### Key Components

1. **Initialization**: When instantiated, CommonStructureMap analyzes the backbone model structure
2. **Structure Discovery**: Recursively searches for recognizable module patterns
3. **Transformation**: Provides methods to transform original module paths to standardized ones

```mermaid
classDiagram
    class CommonStructureMap {
        +New_Mappings
        +SpecialModelInverseMaps
        +matched_pairs
        +__init__(backbone_model, strict, warning, visualize)
        +transform(org_key, strict, warning)
        +find_sub_common_structure(module, prefix, matched_pairs)
    }
    
    class "transform()" {
        <<function>>
        +transform original keys to standard format
    }
    
    CommonStructureMap --> "transform()"
    CommonStructureMap --> "CoreMappings"
```

Sources: [opendelta/utils/structure_mapping.py:68-115]()

## How CommonStructureMap Works

The mapping process follows these steps:

1. **Model Analysis**: During initialization, CommonStructureMap recursively traverses the backbone model's modules
2. **Pattern Matching**: Each module is compared against known patterns in `CoreMappings`
3. **Mapping Creation**: When matches are found, they're stored in the `matched_pairs` dictionary
4. **Transformation**: The `transform` method uses these mappings to convert model-specific paths to standardized ones

### Module Discovery Process

```mermaid
flowchart TD
    A["Initialize CommonStructureMap\nwith backbone_model"] --> B["Empty matched_pairs dictionary"]
    B --> C["Call find_sub_common_structure()"]
    C --> D{"Is module class in\nNew_Mappings?"}
    D -->|"Yes"| E["Add mapping to matched_pairs"]
    D -->|"No"| F["Recursively check child modules"]
    F --> D
    E --> G{"Any matches found?"}
    G -->|"No"| H["Raise KeyError"]
    G -->|"Yes"| I["CommonStructureMap ready"]
```

Sources: [opendelta/utils/structure_mapping.py:76-80](), [opendelta/utils/structure_mapping.py:103-114]()

## The Transformation Process

The key functionality of CommonStructureMap is transforming module keys from the backbone model's specific naming convention to the standardized format used by delta models.

### Module Path Transformation

```mermaid
flowchart LR
    A["Original Module Path\ne.g., 'model.encoder.layer.0.attention'"] --> B["CommonStructureMap\ntransform() method"]
    B --> C["Standardized Path\ne.g., 'encoder.blocks.0.self_attention@'"]
    
    D["'matched_pairs' Dictionary"] --> B
```

Sources: [opendelta/utils/structure_mapping.py:86-101]()

## Detailed Transformation Mechanism

The transformation function works by splitting the original key into chain elements and traversing through mapping dictionaries to produce a standardized key format. Special tokens are used to mark transformed elements.

```mermaid
sequenceDiagram
    participant O as "Original Key"
    participant T as "transform() function"
    participant M as "Mapping Dictionary"
    participant N as "New Key"
    
    O->>T: Pass original key
    T->>O: Split into chain elements
    loop For each element in chain
        T->>M: Check if element in mapping
        M-->>T: Return mapped value
        T->>N: Append to new chain with special marker
    end
    T->>N: Join elements into new key
    T->>O: Return transformed key
```

Sources: [opendelta/utils/structure_mapping.py:13-64]()

## Usage in OpenDelta

CommonStructureMap is typically used behind the scenes when initializing delta models. It enables delta models to:

1. Identify which modules to modify in different backbone architectures
2. Apply consistent modifications across different model types
3. Support a wide range of pre-trained models with minimal implementation effort

### Integration with Delta Models

Delta models use CommonStructureMap to locate target modules regardless of the backbone architecture's specific implementation details. This abstraction layer allows the same delta tuning approach to work across models from different frameworks or architectures.

```mermaid
graph TD
    subgraph "Delta Model Initialization"
        A["Backbone Model"] --> B["AutoDeltaModel"]
        B --> C["Specific Delta Model\n(e.g., LoraModel)"]
        C --> D["CommonStructureMap"]
        D --> E["Identify Target Modules"]
        E --> F["Apply Delta Modifications"]
    end
```

Sources: [opendelta/utils/structure_mapping.py:68-115]()

## Error Handling

If CommonStructureMap cannot find any matching structures in the backbone model, it raises a KeyError with a message indicating the available models with default configurations. This helps users understand which models are supported out of the box and provides guidance on how to manually specify target modules.

```
MAPPINGERROR_MSG = f"Available Models with default configurations are {list(CoreMappings.keys())} . Please manually add the delta models by speicifying 'modified_modules' based on the visualization of your model structure. Refer to `https://opendelta.readthedocs.io/en/latest/notes/faq.html` for detail."
```

Sources: [opendelta/utils/structure_mapping.py:10-10]()

## Related Components

CommonStructureMap works closely with other components in the OpenDelta framework:

1. **Name-based Module Addressing**: Uses the standardized paths to locate modules
2. **DeltaBase**: Applies modifications to the identified modules
3. **Visualization**: Helps users understand the model structure for manual configuration

## Summary

The CommonStructureMap is a key abstraction layer in OpenDelta that enables delta tuning methods to work across different backbone architectures. By mapping model-specific module paths to standardized naming conventions, it allows delta models to be applied consistently regardless of the underlying model's implementation details.

This adaptation mechanism is critical for the flexibility and broad applicability of the OpenDelta framework, enabling users to apply parameter-efficient tuning techniques to a wide range of pre-trained models with minimal configuration.

---

# Page: Delta Tuning Methods

# Delta Tuning Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/notes/deltacenter.md](docs/source/notes/deltacenter.md)
- [docs/source/notes/update.md](docs/source/notes/update.md)
- [opendelta/basemodel.py](opendelta/basemodel.py)
- [opendelta/delta_models/adapter.py](opendelta/delta_models/adapter.py)
- [opendelta/delta_models/compacter.py](opendelta/delta_models/compacter.py)
- [opendelta/delta_models/lora.py](opendelta/delta_models/lora.py)
- [opendelta/delta_models/low_rank_adapter.py](opendelta/delta_models/low_rank_adapter.py)
- [opendelta/delta_models/prefix.py](opendelta/delta_models/prefix.py)

</details>



This page provides a comprehensive overview of parameter-efficient fine-tuning techniques (delta tuning methods) implemented in OpenDelta. Delta tuning methods allow for adapting pre-trained language models (PLMs) to downstream tasks using only a small subset of trainable parameters while keeping most of the original model frozen.

For information about specific delta tuning methods like LoRA or Adapter Models, see the subsections below. For implementing these methods in your own code, see [Basic Usage](#6.1).

## What is Delta Tuning?

Delta tuning refers to a family of parameter-efficient fine-tuning techniques that modify or add a small number of parameters to a pre-trained model, rather than updating all parameters as in traditional fine-tuning. This approach significantly reduces memory requirements, computation costs, and storage needs while achieving comparable performance to full fine-tuning.

```mermaid
flowchart TD
    A["Pre-trained Model"] --> B["Traditional Fine-tuning"]
    A --> C["Delta Tuning"]
    
    B --> D["Update All Parameters\n(100% parameters)"]
    C --> E["Update/Add Small Parameter Set\n(<1% parameters)"]
    
    D --> F["Task-specific Model 1"]
    D --> G["Task-specific Model 2"]
    D --> H["Task-specific Model 3"]
    
    E --> I["Pre-trained Model + Delta 1"]
    E --> J["Pre-trained Model + Delta 2"]
    E --> K["Pre-trained Model + Delta 3"]
    
    classDef default font-size:14px;
    class A,B,C,D,E,F,G,H,I,J,K font-size:14px;
```

Sources: [README.md:25-27](), [opendelta/basemodel.py:11-17]()

## Categories of Delta Tuning Methods

OpenDelta implements various delta tuning methods that can be broadly categorized into two types:

```mermaid
flowchart LR
    DT["Delta Tuning Methods"] --> PA["Parameter Addition"]
    DT --> PM["Parameter Modification"]
    
    PA --> AD["Adapter"]
    PA --> PT["Prefix Tuning"]
    PA --> SP["Soft Prompt"]
    PA --> PR["Parallel Adapter"]
    
    PM --> LR["LoRA"]
    PM --> BF["BitFit"]
    PM --> CO["Compacter"]
    PM --> LA["Low-Rank Adapter"]
    
    AD --> AD1["Add bottleneck layers\nbetween existing layers"]
    PT --> PT1["Add prefix vectors\nto attention layers"]
    SP --> SP1["Add trainable tokens\nto input embeddings"]
    
    LR --> LR1["Low-rank decomposition\nof weight matrices"]
    BF --> BF1["Only update bias terms"]
    CO --> CO1["Hypercomplex multiplication\nfor parameter efficiency"]
    LA --> LA1["Low-rank bottleneck\nadapter architecture"]
    
    classDef default font-size:12px;
```

Sources: [opendelta/delta_models/lora.py:67-88](), [opendelta/delta_models/adapter.py:180-203](), [opendelta/delta_models/prefix.py:484-516](), [opendelta/delta_models/compacter.py:173-218](), [opendelta/delta_models/low_rank_adapter.py:119-154]()

### Parameter Addition Methods

These methods introduce new trainable parameters to the model while keeping the original parameters frozen:

1. **Adapter**: Inserts small bottleneck modules with down-projection and up-projection layers after certain transformer layers.
2. **Prefix Tuning**: Adds trainable prefix vectors to the keys and values in attention layers.
3. **Soft Prompt**: Adds trainable tokens to the input embedding layer.

### Parameter Modification Methods

These methods modify a subset of the original model parameters:

1. **LoRA (Low-Rank Adaptation)**: Approximates weight updates using low-rank decomposition matrices.
2. **BitFit**: Only updates the bias terms of the model.
3. **Compacter**: Uses hypercomplex multiplication to create parameter-efficient adapter modules.
4. **Low-Rank Adapter**: Combines adapter architecture with low-rank parameterization.

## Implementation Architecture

All delta tuning methods in OpenDelta are implemented as subclasses of the `DeltaBase` class, with a consistent interface for applying modifications to backbone models.

```mermaid
classDiagram
    DeltaBase <|-- LoraModel
    DeltaBase <|-- AdapterModel
    DeltaBase <|-- PrefixModel
    DeltaBase <|-- CompacterModel
    DeltaBase <|-- LowRankAdapterModel
    DeltaBase <|-- BitFitModel
    
    class DeltaBase {
        +delta_type: str
        +default_modified_modules: List[str]
        +backbone_model: nn.Module
        +modified_modules: List[str]
        +add_all_delta_to_backbone()
        +update_module()
        +freeze_module()
        +mark_as_delta()
    }
    
    class LoraModel {
        +delta_type = "lora"
        +default_modified_modules = ["attn@.q@", "attn@.v@"]
        +update_module()
        +new_module_like()
    }
    
    class AdapterModel {
        +delta_type = "adapter"
        +default_modified_modules = ["attn@.proj@", "ff@.w2@"]
        +update_module()
        +new_module_like()
    }
    
    class PrefixModel {
        +delta_type = "prefix"
        +default_modified_modules = ["attn@"]
        +update_module()
        +new_module_like()
    }
```

Sources: [opendelta/basemodel.py:52-214](), [opendelta/delta_models/lora.py:68-96](), [opendelta/delta_models/adapter.py:180-196](), [opendelta/delta_models/prefix.py:484-520]()

## Detailed Explanation of Major Delta Methods

### LoRA (Low-Rank Adaptation)

LoRA reduces the number of trainable parameters by representing weight updates with low-rank decomposition. Instead of directly modifying a weight matrix W, LoRA parameterizes its update with two low-rank matrices A and B:

```mermaid
flowchart LR
    subgraph "LoRA Structure"
        direction TB
        X["Input (x)"] --> W["Original Weight\n(frozen)"]
        X --> AB["Low-Rank Path"]
        AB --> A["Matrix A\n(r × d)"]
        A --> B["Matrix B\n(d' × r)"]
        W --> WX["W·x"]
        B --> ABX["(BA)·x"]
        WX --> ADD["+ (scaled)"]
        ABX --> ADD
        ADD --> OUT["Output"]
    end
```

In OpenDelta, LoRA is implemented as a parallel module that computes `(A^T·B)·x` and adds it to the output of the original module. By default, LoRA is applied to the query and value projections in attention layers.

Key features:
- Rank `r` controls the parameter efficiency (smaller r = fewer parameters)
- Scaling factor `alpha` adjusts the impact of the low-rank update
- No additional inference latency when merged with original weights
- Default applies to attention query and value projections

Sources: [opendelta/delta_models/lora.py:68-96](), [opendelta/delta_models/lora.py:140-163]()

### Adapter

Adapters insert small bottleneck modules after specific layers in the transformer. Each adapter consists of a down-projection to a lower dimension, a non-linearity (activation function), and an up-projection back to the original dimension, followed by a residual connection.

```mermaid
flowchart TB
    subgraph "Adapter Module"
        direction TB
        H["Hidden States\n(dimension d)"] --> DP["Down Projection\n(d → bottleneck_dim)"]
        DP --> ACT["Non-linearity\n(GELU, ReLU, etc.)"]
        ACT --> UP["Up Projection\n(bottleneck_dim → d)"]
        H --> RES["Residual Connection"]
        UP --> ADD["Add"]
        RES --> ADD
        ADD --> OUT["Output\n(dimension d)"]
    end
```

In OpenDelta, adapters are inserted after the attention projection and feed-forward layers by default. The bottleneck dimension controls the parameter efficiency.

Key features:
- `bottleneck_dim` controls the parameter efficiency (smaller = fewer parameters)
- `non_linearity` determines the activation function
- Default applies after attention projection and second feed-forward layers
- Adds residual connection for stability

Sources: [opendelta/delta_models/adapter.py:180-203](), [opendelta/delta_models/adapter.py:50-158]()

### Prefix Tuning

Prefix Tuning adds trainable vectors (prefixes) to the keys and values in each attention layer. These prefixes act as task-specific prompts that modify the attention computation.

```mermaid
flowchart LR
    subgraph "Prefix Tuning Structure"
        direction TB
        KV["Original Key-Value\nPairs"] --> CONCAT["Concatenate"]
        PKV["Trainable Prefix\nKey-Value Pairs"] --> CONCAT
        CONCAT --> ATT["Attention\nComputation"]
        Q["Query"] --> ATT
        ATT --> OUT["Output"]
    end
```

In OpenDelta, Prefix Tuning supports multiple backbone architectures (T5, GPT2, BART, BERT, RoBERTa) and can use reparameterization for better performance.

Key features:
- `prefix_token_num` determines the number of prefix vectors
- `reparameterize` option for using an MLP to generate prefixes (recommended)
- Requires modification to attention mask
- Model-specific implementations for different architectures

Sources: [opendelta/delta_models/prefix.py:484-516](), [opendelta/delta_models/prefix.py:22-383]()

### Compacter

Compacter is an extension of the adapter approach that uses hypercomplex multiplication to reduce parameters further. It parameterizes the adapter weights using PHM (Parameterized Hypercomplex Multiplication) layers.

```mermaid
flowchart TB
    subgraph "Compacter Module"
        direction TB
        H["Hidden States\n(dimension d)"] --> DP["PHM Down Projection\n(d → bottleneck_dim)"]
        DP --> ACT["Non-linearity"]
        ACT --> UP["PHM Up Projection\n(bottleneck_dim → d)"]
        H --> RES["Residual Connection"]
        UP --> ADD["Add"]
        RES --> ADD
        ADD --> OUT["Output\n(dimension d)"]
    end
```

Key features:
- Hypercomplex division factor controls parameter efficiency
- Significantly fewer parameters than standard adapters
- PHM layer parameterization for efficiency
- Similar placement to adapters within the network

Sources: [opendelta/delta_models/compacter.py:173-218](), [opendelta/delta_models/compacter.py:16-138]()

### Low-Rank Adapter

Low-Rank Adapter combines the adapter architecture with low-rank parameterization of the adapter weights. This provides a middle ground between adapters and more parameter-efficient methods.

```mermaid
flowchart TB
    subgraph "Low-Rank Adapter Module"
        direction TB
        H["Hidden States\n(dimension d)"] --> LRD["Low-Rank Down Projection\n(d → bottleneck_dim)"]
        LRD --> ACT["Non-linearity"]
        ACT --> LRU["Low-Rank Up Projection\n(bottleneck_dim → d)"]
        H --> RES["Residual Connection"]
        LRU --> ADD["Add"]
        RES --> ADD
        ADD --> OUT["Output\n(dimension d)"]
    end
```

Key features:
- Combines adapter architecture with low-rank parameterization
- `reduction_factor` controls the bottleneck dimension
- `low_rank_rank` determines the rank of the factorization
- Fewer parameters than standard adapters

Sources: [opendelta/delta_models/low_rank_adapter.py:119-154](), [opendelta/delta_models/low_rank_adapter.py:42-112]()

## Module Addressing in Delta Tuning

OpenDelta uses a name-based addressing system to target specific modules in the backbone model. This allows for flexible application of delta tuning methods to different architectures.

```mermaid
flowchart TB
    subgraph "Module Addressing System"
        direction TB
        MB["Backbone Model"] --> MA["Name-based Module\nAddressing"]
        MA --> SM["Selected Modules\nfor Modification"]
        SM --> |"Adapter"| M1["attn@.proj@"]
        SM --> |"Adapter"| M2["ff@.w2@"]
        SM --> |"LoRA"| M3["attn@.q@"]
        SM --> |"LoRA"| M4["attn@.v@"]
        SM --> |"Prefix"| M5["attn@"]
    end
```

Each delta tuning method has default module selections that work well based on research findings:

| Delta Method | Default Modified Modules | Description |
|--------------|--------------------------|-------------|
| LoRA | `["attn@.q@", "attn@.v@"]` | Query and value projections in attention |
| Adapter | `["attn@.proj@", "ff@.w2@"]` | Attention output and feed-forward output |
| Prefix Tuning | `["attn@"]` | All attention modules |
| Compacter | `["attn@.proj@", "ff@.w2@"]` | Same as adapter |
| Low-Rank Adapter | `["attn@.proj@", "ff@.w2@"]` | Same as adapter |

The `@` symbol is a wildcard that helps match modules across different model architectures.

Sources: [opendelta/delta_models/lora.py:106](), [opendelta/delta_models/adapter.py:208](), [opendelta/delta_models/prefix.py:519](), [opendelta/delta_models/compacter.py:223](), [opendelta/delta_models/low_rank_adapter.py:159]()

## Comparison of Delta Tuning Methods

Different delta tuning methods offer various trade-offs between parameter efficiency, performance, and implementation complexity:

| Method | Parameter Efficiency | Performance | Implementation Complexity | Inference Overhead |
|--------|---------------------|-------------|---------------------------|-------------------|
| LoRA | High | High | Low | Low (can be merged) |
| Adapter | Medium | High | Low | Medium |
| Prefix Tuning | Very High | High | High | Low |
| BitFit | Very High | Medium | Low | None |
| Compacter | Very High | High | High | Medium |
| Low-Rank Adapter | High | High | Medium | Medium |

Sources: [README.md:25-27](), [opendelta/delta_models/lora.py:68-96](), [opendelta/delta_models/adapter.py:180-203](), [opendelta/delta_models/prefix.py:484-516](), [opendelta/delta_models/compacter.py:173-218](), [opendelta/delta_models/low_rank_adapter.py:119-154]()

## Applying Delta Tuning in OpenDelta

The general workflow for applying delta tuning methods in OpenDelta is as follows:

```mermaid
sequenceDiagram
    participant User
    participant BackboneModel
    participant AutoDeltaModel
    participant DeltaModel
    
    User->>BackboneModel: Load pre-trained model
    User->>AutoDeltaModel: from_config(config, backbone_model)
    AutoDeltaModel->>DeltaModel: Initialize appropriate delta model
    DeltaModel->>BackboneModel: Update specified modules
    DeltaModel->>BackboneModel: Freeze modules except delta parameters
    User->>BackboneModel: Fine-tune (only delta parameters updated)
    User->>DeltaModel: Save delta parameters only
```

Example usage:

1. Load a pre-trained model
2. Create a delta configuration
3. Apply the delta model to the backbone
4. Freeze the backbone except delta parameters
5. Fine-tune
6. Save only the delta parameters

This workflow saves significant storage space and computational resources compared to full fine-tuning.

Sources: [README.md:68-114](), [opendelta/basemodel.py:186-214](), [opendelta/basemodel.py:248-268]()

## Conclusion

Delta tuning methods provide an efficient alternative to full fine-tuning of large pre-trained models. OpenDelta offers a unified framework for implementing and experimenting with these methods, making it easy to adapt state-of-the-art language models to downstream tasks with minimal resources.

The various methods differ in their approach, parameter efficiency, and performance characteristics, allowing users to choose the most appropriate method for their specific use case, hardware constraints, and performance requirements.

For more information on specific implementations of these methods, refer to the subsections on individual methods ([LoRA](#3.1), [Adapter Models](#3.2), [Prefix Tuning](#3.3), etc.).

---

# Page: LoRA (Low-Rank Adaptation)

# LoRA (Low-Rank Adaptation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendelta/basemodel.py](opendelta/basemodel.py)
- [opendelta/delta_models/lora.py](opendelta/delta_models/lora.py)

</details>



LoRA is a parameter-efficient fine-tuning technique that enables adaptation of large pre-trained models with minimal trainable parameters. This page documents OpenDelta's implementation of LoRA, based on the paper "LoRA: Low-Rank Adaptation of Large Language Models."

## Overview

LoRA works by representing weight updates as low-rank decompositions. Instead of fine-tuning all parameters of a pre-trained model, LoRA freezes the original weights and injects trainable rank decomposition matrices into selected layers of the model.

Mathematically, if a model has a weight matrix W, LoRA parameterizes the updated weights as:

```
W' = W + ΔW = W + AB
```

Where A and B are low-rank matrices with dimensions (r × in_features) and (out_features × r) respectively, and r << min(out_features, in_features).

## Implementation Architecture

OpenDelta implements LoRA by creating low-rank matrices for specified linear layers (typically query and value projections in attention blocks) and inserting them in parallel to the original linear layers.

### LoRA Architecture in OpenDelta

```mermaid
classDiagram
    class DeltaBase {
        +add_all_delta_to_backbone()
        +update_module()
        +freeze_module()
    }
    class LoraModel {
        +delta_type: "lora"
        +default_modified_modules: ["attn@.q@", "attn@.v@"]
        +update_module()
        +new_module_like()
    }
    class LowRankLinear {
        +lora_A: Parameter(r × in_features)
        +lora_B: Parameter(out_features × r)
        +scaling: lora_alpha/r
        +lora_dropout
        +forward()
    }
    class BaseDeltaConfig {
        +delta_type
        +from_dict()
    }
    class LoraConfig {
        +lora_r
        +lora_alpha
        +lora_dropout
    }
    
    DeltaBase <|-- LoraModel
    BaseDeltaConfig <|-- LoraConfig
    LoraModel --> LowRankLinear : "creates"
    LoraConfig --> LoraModel : "configures"
```

Sources: [opendelta/delta_models/lora.py:68-139](). [opendelta/delta_models/lora.py:11-41](), [opendelta/delta_models/lora.py:49-66]()

### LoRA Module Insertion Process

```mermaid
graph LR
    A["BackboneModel"] --> B["Linear Layer"]
    A --> C["update_module()"]
    C --> D["new_module_like()"]
    D --> E["LowRankLinear"]
    B --> F["Original Computation (Wx)"]
    E --> G["LoRA Computation"]
    F --> H["Output"]
    G --> H["Output"]
    
    subgraph "LowRankLinear"
        G --> I["lora_dropout(x)"]
        I --> J["@ lora_A.T"]
        J --> K["@ lora_B.T"]
        K --> L["× scaling"]
    end
```

Sources: [opendelta/delta_models/lora.py:141-144](), [opendelta/delta_models/lora.py:150-163]()

## Key Components

### LoraModel

`LoraModel` is the main class that implements the LoRA method in OpenDelta. It inherits from `DeltaBase` and is responsible for:

1. Identifying target modules to modify (default is query and value matrices in attention layers)
2. Creating low-rank adaptation modules for each target
3. Inserting these modules in parallel to the original linear layers

```mermaid
graph TD
    A["LoraModel"] --> B["find_module()"]
    B --> C["Create LowRankLinear"]
    C --> D["Insert Parallel Module"]
    D --> E["Mark as Delta"]
    E --> F["Freeze non-Delta Parameters"]
```

Sources: [opendelta/delta_models/lora.py:68-139](), [opendelta/basemodel.py:188-218]()

### LowRankLinear

The core module that computes the low-rank adaptation:

```mermaid
graph TD
    A["Input x"] --> B["Apply Dropout"]
    B --> C["Multiply by lora_A.T"]
    C --> D["Multiply by lora_B.T"]
    D --> E["Apply Scaling (lora_alpha/r)"]
    E --> F["Final LoRA Output"]
```

Sources: [opendelta/delta_models/lora.py:11-41]()

## Configuration Options

LoRA in OpenDelta can be configured with the following parameters:

| Parameter | Description | Default | Type |
|-----------|-------------|---------|------|
| `lora_r` | Rank of the low-rank matrices | 8 | int |
| `lora_alpha` | Scaling factor for the LoRA output | 16 | int |
| `lora_dropout` | Dropout rate in the LoRA module | 0.0 | float |
| `modified_modules` | Which modules to apply LoRA to | ['attn@.q@', 'attn@.v@'] | List[str] |
| `exclude_modules` | Modules to exclude from modification | ['lm_head'] | List[str] |
| `common_structure` | Whether to use common structure mapping | None | bool |

Sources: [opendelta/delta_models/lora.py:49-66](), [opendelta/delta_models/lora.py:109-133]()

## Implementation Details

### OpenDelta's Approach vs. Original LoRA

In the original LoRA paper, the weight updates are directly integrated into the forward pass of modified linear layers:

```
y = Wx + ABx = (W + AB)x
```

However, OpenDelta implements LoRA slightly differently. Instead of replacing the linear layers, it inserts parallel modules that compute the low-rank update separately:

```
y = Wx + (x·A^T·B^T)·(α/r)
```

This implementation achieves the same mathematical effect while maintaining a cleaner separation between the backbone model and the delta modules.

Sources: [opendelta/delta_models/lora.py:69-77]()

### Module Creation and Insertion

When a module is identified for modification, OpenDelta:

1. Finds the module using the name-based addressing system
2. Creates a new `LowRankLinear` module with the same input and output dimensions
3. Inserts this module in parallel to the original module
4. Marks the parameters of the new module as delta parameters

```python
def update_module(self, module: nn.Module, key: str):
    parent_ref, child_name, child_ref = self.find_module(module, key)
    parallel_module = self.new_module_like(child_module=child_ref)
    self.insert_parallel_module(child_ref, delta_module=parallel_module, delta_name="lora")
```

Sources: [opendelta/delta_models/lora.py:141-144]()

### LowRankLinear Implementation

The `LowRankLinear` module creates two parameter matrices: `lora_A` of shape (r × in_features) and `lora_B` of shape (out_features × r). During the forward pass, it:

1. Applies dropout to the input
2. Multiplies the result by the transpose of `lora_A`
3. Multiplies the result by the transpose of `lora_B`
4. Applies scaling by `lora_alpha/r`

```python
def forward(self, x):
    return (self.lora_dropout(x) @ self.lora_A.T @ self.lora_B.T) * self.scaling
```

The `lora_A` matrix is initialized with Kaiming uniform initialization, while `lora_B` is initialized with zeros, ensuring that the LoRA module has no effect at the beginning of training.

Sources: [opendelta/delta_models/lora.py:40-41](), [opendelta/delta_models/lora.py:37-38]()

## Usage Guide

### Basic Usage

Here's how to apply LoRA to a pre-trained model using OpenDelta:

```python
from transformers import AutoModelForCausalLM
from opendelta import AutoDeltaModel

# Load pre-trained model
backbone_model = AutoModelForCausalLM.from_pretrained("gpt2")

# Apply LoRA with default configuration
delta_model = AutoDeltaModel.from_config(model_type="lora", backbone_model=backbone_model)

# Freeze all parameters except the LoRA parameters
delta_model.freeze_module()

# Train the model...

# Save the delta model
delta_model.save_finetuned("path/to/save")
```

### Advanced Configuration

For more control over the LoRA configuration:

```python
from opendelta import AutoDeltaConfig, AutoDeltaModel

# Create a custom LoRA configuration
config = AutoDeltaConfig.from_dict({
    "delta_type": "lora",
    "lora_r": 16,                               # Higher rank for more expressivity
    "lora_alpha": 32,                           # Higher scaling factor
    "lora_dropout": 0.1,                        # Add dropout for regularization
    "modified_modules": ["attn.q", "attn.k", "attn.v"]  # Apply to query, key, and value matrices
})

# Apply LoRA with custom configuration
delta_model = AutoDeltaModel.from_config(config, backbone_model)
```

## Performance Considerations

When using LoRA, consider the following:

1. **Parameter Efficiency**: LoRA typically adds only 0.1%-1% of the original model's parameters, depending on the rank `r` and which layers are targeted.

2. **Default Targets**: By default, LoRA is applied only to query and value matrices in attention layers, which was found to be effective in the original paper.

3. **Rank Selection**: The rank parameter `r` controls the trade-off between parameter efficiency and model expressivity. A smaller `r` means fewer parameters but potentially less adaptation capability.

4. **Scaling Factor**: The `lora_alpha` parameter controls the scale of the LoRA output. The paper found that using a larger value for `lora_alpha` than for `r` often works better.

5. **Training Stability**: Because the original model weights are frozen and only the LoRA modules are trained, training is typically more stable and less prone to catastrophic forgetting.

Sources: [opendelta/delta_models/lora.py:73-76](), [opendelta/delta_models/lora.py:106-107]()

---

# Page: Prefix Tuning

# Prefix Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendelta/delta_models/adapter.py](opendelta/delta_models/adapter.py)
- [opendelta/delta_models/compacter.py](opendelta/delta_models/compacter.py)
- [opendelta/delta_models/low_rank_adapter.py](opendelta/delta_models/low_rank_adapter.py)
- [opendelta/delta_models/prefix.py](opendelta/delta_models/prefix.py)

</details>



Prefix Tuning is a parameter-efficient fine-tuning method that prepends trainable continuous vectors (prefixes) to the keys and values in self-attention layers. This document covers OpenDelta's implementation of Prefix Tuning, which allows users to efficiently adapt pre-trained models to downstream tasks by only training a small number of parameters while keeping the original model frozen.

For other parameter-efficient fine-tuning methods, see [Adapter Models](#3.2) or [LoRA (Low-Rank Adaptation)](#3.1).

## 1. Overview of Prefix Tuning

Prefix Tuning works by inserting trainable prefix vectors into the attention layers of transformer models. Instead of modifying inputs at the embedding level (like prompt tuning), Prefix Tuning directly injects trainable parameters into the intermediate representations of each attention layer.

```mermaid
flowchart LR
    subgraph "Standard Attention"
        H["Hidden States"] --> Q["Query"]
        H --> K["Key"]
        H --> V["Value"]
        Q & K --> A["Attention Scores"]
        A & V --> O["Output"]
    end

    subgraph "Prefix Tuning"
        H2["Hidden States"] --> Q2["Query"]
        H2 --> K2["Key"]
        H2 --> V2["Value"]
        
        PK["Prefix Key Vectors"] --> CK["Concatenated Keys"]
        K2 --> CK
        
        PV["Prefix Value Vectors"] --> CV["Concatenated Values"]
        V2 --> CV
        
        Q2 & CK --> A2["Attention Scores"]
        A2 & CV --> O2["Output"]
    end
```

The key advantages of Prefix Tuning include:
- Parameter efficiency (only a small number of parameters are trained)
- Competitive performance with full fine-tuning in many tasks
- Ability to adapt a single backbone model for multiple tasks

Sources: [opendelta/delta_models/prefix.py:484-516]()

## 2. Implementation in OpenDelta

OpenDelta implements Prefix Tuning through the `PrefixModel` class, which inherits from `DeltaBase`. The implementation adds prefix layers to the attention modules in a model without modifying the original architecture.

```mermaid
classDiagram
    class DeltaBase {
        +backbone_model
        +modified_modules
        +freeze_module()
        +add_all_delta_to_backbone()
    }
    
    class PrefixModel {
        +prefix_token_num
        +reparameterize
        +embed_dim
        +mid_dim
        +delta_modules
        +add_all_delta_to_backbone()
        +update_module()
        +new_module_like()
    }
    
    class PrefixConfig {
        +prefix_token_num
        +reparameterize
        +embed_dim
        +mid_dim
    }
    
    class BaseDeltaConfig {
        +delta_type
    }
    
    DeltaBase <|-- PrefixModel
    BaseDeltaConfig <|-- PrefixConfig
    PrefixModel ..> PrefixConfig : uses
    
    class PrefixLayerT5 {
        +pre_forward()
        +post_forward()
    }
    
    class PrefixLayerBert {
        +pre_forward()
    }
    
    class PrefixLayerGPT2 {
        +pre_forward()
    }
    
    class ReparameterizeFunction {
        +allocate_parameter()
        +pre_forward()
        +define_reparameterization_network()
    }
    
    PrefixModel ..> PrefixLayerT5 : creates
    PrefixModel ..> PrefixLayerBert : creates
    PrefixModel ..> PrefixLayerGPT2 : creates
    PrefixModel ..> ReparameterizeFunction : optionally uses
```

Since different pre-trained models implement attention mechanisms differently, OpenDelta provides model-specific PrefixLayer implementations for various architectures.

Sources: [opendelta/delta_models/prefix.py:484-617]()

## 3. PrefixModel Class

The `PrefixModel` class is the main component that integrates Prefix Tuning with a backbone model:

```mermaid
flowchart TD
    A["PrefixModel"] --> B["Initialize parameters"]
    B --> C["Identify attention modules"]
    C --> D["Create appropriate prefix layers"]
    D --> E["Add prefix layers to modules"]
    E --> F["Create reparameterization network (optional)"]
```

Key attributes of `PrefixModel`:
- `prefix_token_num`: Number of prefix tokens to add (default: 6)
- `reparameterize`: Whether to use reparameterization (default: True)
- `embed_dim`: Embedding dimension for reparameterization (default: 512)
- `mid_dim`: Middle dimension for the reparameterization MLP (default: 512)
- `default_modified_modules`: By default targets modules matching 'attn@'

The model operates by intercepting the forward pass of attention modules and injecting the prefix vectors before the computation occurs.

Sources: [opendelta/delta_models/prefix.py:484-579]()

## 4. Model-Specific Prefix Layers

Due to differences in attention implementations across transformer architectures, OpenDelta provides specialized prefix layers for each supported model:

| Model Type | Prefix Layer Implementation |
|------------|------------------------------|
| T5         | PrefixLayerT5                |
| BERT       | PrefixLayerBert              |
| RoBERTa    | PrefixLayerRoberta           |
| GPT-2      | PrefixLayerGPT2              |
| BART       | PrefixLayerBart              |
| DistilBERT | PrefixLayerDistilBert        |

Each implementation handles the specific details of:
1. Intercepting the forward pass of attention modules
2. Prepending prefix vectors to keys and values
3. Adjusting attention masks to accommodate the prefix tokens

Sources: [opendelta/delta_models/prefix.py:22-390]()

## 5. Reparameterization Technique

To improve performance, Prefix Tuning typically uses a reparameterization technique instead of directly optimizing the prefix vectors:

```mermaid
flowchart LR
    A["Token Indices"] --> B["Embedding Layer"]
    B --> C["MLP Network"]
    C --> D["Reshaping"]
    D --> E["Prefix Key Vectors"]
    D --> F["Prefix Value Vectors"]
    
    subgraph "ReparameterizeFunction"
        B
        C
        D
    end
```

The `ReparameterizeFunction` class:
- Creates an embedding for each prefix token position
- Transforms these embeddings through an MLP
- Reshapes the output to form the prefix key and value vectors
- Distributes these vectors to all prefix layers during the forward pass

This approach has been shown to improve optimization stability and model performance compared to directly training the raw prefix vectors.

Sources: [opendelta/delta_models/prefix.py:393-462]()

## 6. Usage Example

Here's how to apply Prefix Tuning to a pre-trained model using OpenDelta:

```python
from transformers import AutoModelForSequenceClassification
from opendelta import AutoDeltaModel, AutoDeltaConfig

# Load a pre-trained model
backbone_model = AutoModelForSequenceClassification.from_pretrained("bert-base-uncased")

# Create a Prefix Tuning configuration
config = AutoDeltaConfig.from_dict({
    "delta_type": "prefix",
    "prefix_token_num": 10,  # Number of prefix tokens
    "reparameterize": True,  # Use reparameterization
    "embed_dim": 512,        # Embedding dimension for reparameterization
    "mid_dim": 512           # Hidden dimension of the MLP
})

# Apply Prefix Tuning to the backbone model
delta_model = AutoDeltaModel.from_config(config, backbone_model)

# Now only the prefix parameters are trainable
# Train the model as usual...
```

Alternatively, you can directly create a `PrefixModel` instance:

```python
from opendelta import PrefixModel

delta_model = PrefixModel(
    backbone_model,
    prefix_token_num=10,
    reparameterize=True,
    embed_dim=512,
    mid_dim=512,
    modified_modules=["encoder.layer.*.attention"]  # Custom targeting pattern
)
```

Sources: [opendelta/delta_models/prefix.py:484-546]()

## 7. Integration with Other Delta Methods

Prefix Tuning can be used alongside other parameter-efficient tuning methods in OpenDelta, though this requires careful consideration of which modules each method modifies.

```mermaid
flowchart LR
    subgraph "Combined Parameter-Efficient Tuning"
        A["Pre-trained Model"] --> B["Apply Prefix Tuning\nto Attention Layers"]
        B --> C["Apply Adapters\nto Feed-forward Layers"]
        C --> D["Fine-tuned Model"]
    end
```

When combining methods, ensure that:
1. Different delta methods target different modules
2. The methods are compatible in their modification approaches
3. The learning rates are appropriately set for each method

Sources: [opendelta/delta_models/prefix.py:484-517]()

## 8. Limitations and Considerations

When using Prefix Tuning in OpenDelta, be aware of these considerations:

1. **Model Compatibility**: While OpenDelta provides implementations for common models, some architectures may not be directly supported. You'll receive a `NotImplementedError` if you attempt to use Prefix Tuning with an unsupported model.

2. **Memory Usage**: Although Prefix Tuning uses fewer parameters than full fine-tuning, the computation during the forward pass may still require significant memory, especially with large prefix sizes or models.

3. **Reparameterization Overhead**: When using reparameterization, there's additional computation during the forward pass to generate the prefix vectors.

4. **Optimal Prefix Length**: The optimal number of prefix tokens is task-dependent. For most tasks, values between 5-20 work well, but this may require tuning.

5. **Model-Specific Behavior**: Due to differences in attention implementations, the behavior and performance of Prefix Tuning may vary across different model architectures.

Sources: [opendelta/delta_models/prefix.py:484-617]()

## 9. Comparison with Other Delta Methods

Prefix Tuning is one of several parameter-efficient tuning methods supported by OpenDelta:

| Method         | Modification Approach                     | Typical Parameter Count | Suitable For                           |
|----------------|-------------------------------------------|-------------------------|----------------------------------------|
| Prefix Tuning  | Adds prefix vectors to attention layers   | 0.1-1% of model params  | Generation, classification, NLI        |
| Adapter        | Adds bottleneck layers between modules    | 0.5-3% of model params  | General-purpose, compatible with all models |
| LoRA           | Low-rank decomposition of weight matrices | 0.1-1% of model params  | Efficient for large models             |
| BitFit         | Tunes only bias terms                     | <0.1% of model params   | Simple tasks, extreme parameter efficiency |

Choose Prefix Tuning when:
- You need a method that works well for generative tasks
- You want a good balance between parameter efficiency and performance
- You're using one of the supported model architectures

Sources: [opendelta/delta_models/prefix.py:484-501](), [opendelta/delta_models/adapter.py:180-196](), [opendelta/delta_models/low_rank_adapter.py:119-134]()

---

# Page: Saving, Loading & Sharing Models

# Saving, Loading & Sharing Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/notes/deltacenter.md](docs/source/notes/deltacenter.md)
- [docs/source/notes/update.md](docs/source/notes/update.md)
- [opendelta/delta_configs.py](opendelta/delta_configs.py)
- [opendelta/utils/delta_hub.py](opendelta/utils/delta_hub.py)
- [opendelta/utils/saving_loading_utils.py](opendelta/utils/saving_loading_utils.py)

</details>



This page documents how to save, load, and share delta-tuned models in OpenDelta. Delta tuning allows you to add or modify a small number of parameters to a pre-trained model while keeping most parameters frozen. This page explains how to persist these delta parameters, reload them, and share them with others through the Delta Center.

## Overview of Model Persistence in OpenDelta

OpenDelta provides a mechanism to save only the modified parameters (deltas) rather than the entire backbone model, resulting in significantly smaller files. This is especially beneficial when working with large pre-trained models where delta tuning might modify less than 1% of the parameters.

```mermaid
flowchart TD
    A["Pre-trained Backbone Model\n(e.g., T5-large)"] --> B["Apply Delta Tuning\n(e.g., LoRA, Adapter)"]
    B --> C["Train Only Delta Parameters"]
    C --> D["Save Only Delta Parameters\n(Small File Size)"]
    D --> E1["Local Storage"]
    D --> E2["Delta Center\n(Sharing Platform)"]
    E1 --> F["Load Delta Parameters"]
    E2 --> F
    F --> G["Apply to Fresh Backbone Model"]
```

Sources: [opendelta/utils/saving_loading_utils.py:89-353]()/[README.md:96-106]()

## Saving Delta Models

### Basic Usage

After training a delta model, you can save it using the `save_finetuned` method:

```python
# Save the delta model to a local directory
delta_model.save_finetuned("./path/to/save/directory")
```

This saves only the delta parameters, not the entire backbone model, resulting in a much smaller file size than saving the full model.

### What Gets Saved

When saving a delta model, the following components are stored:

1. **Model State Dict**: Only the parameters of the delta modules (and any other unfrozen parameters)
2. **Configuration**: Delta model configuration (delta type, modified modules, etc.)
3. **Backbone Information**: Reference to the backbone model class and checksum

```mermaid
flowchart LR
    subgraph "Saving Process"
        A["Delta Model"] --> B["Extract Delta\nParameters"]
        A --> C["Create Configuration"]
        B --> D["Save State Dict\n(pytorch_model.bin)"]
        C --> E["Save Configuration\n(config.json)"]
    end
```

Sources: [opendelta/utils/saving_loading_utils.py:99-201]()/[opendelta/delta_configs.py:122-148]()

### Configuration Management

The configuration stored with a delta model includes critical information:

| Configuration Field | Description |
|---------------------|-------------|
| `delta_type` | Type of delta tuning (e.g., lora, adapter) |
| `modified_modules` | Which modules in the backbone were modified |
| `backbone_class` | Class name of the backbone model |
| `backbone_hash` | Hash of the backbone model for compatibility checking |
| `backbone_checkpoint_name` | Identifier of the specific backbone checkpoint |

This configuration is saved as `config.json` in the same directory as the model weights.

Sources: [opendelta/delta_configs.py:20-87]()/[opendelta/utils/saving_loading_utils.py:91-97]()

### Storage Considerations

OpenDelta automatically calculates the size of the saved delta model:

```python
# The output will show the size of the saved delta model
delta_model.save_finetuned("./my_model")
# >>> The state dict size is 1.443 MB
```

This provides a clear indication of the storage efficiency compared to saving the entire model (which might be several gigabytes).

Sources: [opendelta/utils/saving_loading_utils.py:202-211]()/[README.md:95-100]()

## Loading Delta Models

### Basic Usage

To load a previously saved delta model:

```python
from opendelta import AutoDeltaModel
from transformers import AutoModelForSeq2SeqLM

# Load the backbone model first
backbone_model = AutoModelForSeq2SeqLM.from_pretrained("t5-large")

# Load the delta model and apply it to the backbone
delta_model = AutoDeltaModel.from_finetuned("./path/to/saved/delta", backbone_model=backbone_model)

# Optionally freeze all parameters except the delta
delta_model.freeze_module()
```

### Loading Process

```mermaid
flowchart TD
    A["AutoDeltaModel.from_finetuned()"] --> B["Load Configuration"]
    B --> C["Create Delta Model Instance"]
    C --> D["Load State Dict"]
    D --> E["Apply Delta to Backbone"]
    E --> F["Verify Compatibility"]
    F --> G["Return Delta Model"]
```

Sources: [opendelta/utils/saving_loading_utils.py:239-353]()/[README.md:103-108]()

### Compatibility Verification

OpenDelta verifies the compatibility between the saved delta model and the provided backbone model using a hash-based mechanism:

1. When saving, a hash of the backbone model is stored
2. When loading, the hash of the current backbone is compared to the stored hash
3. If they don't match, a warning is issued but loading continues

This helps ensure that delta models are used with compatible backbone models.

Sources: [opendelta/utils/saving_loading_utils.py:333-347]()

## Sharing Models with Delta Center

Delta Center is OpenDelta's platform for sharing and discovering pre-trained delta models.

### Pushing Models to Delta Center

To share your delta model with the community:

```python
# Save and push to Delta Center
delta_model.save_finetuned(
    "./my_model",
    push_to_dc=True,
    center_args={
        "name": "MyModelName",
        "train_tasks": ["text_classification"],
        "test_performance": 0.92,
        "test_metrics": "accuracy"
    }
)
```

You can also save locally first and push later:

```python
# Save locally with delayed push
delta_model.save_finetuned(
    "./my_model",
    push_to_dc=True,
    delay_push=True
)
# Later push using DeltaCenter command line
# python -m DeltaCenter upload /path/to/my_model
```

Sources: [opendelta/utils/saving_loading_utils.py:149-201]()/[README.md:94-108]()

### Metadata Configuration

When sharing models to Delta Center, you can provide metadata to help others discover and use your model:

| Metadata Field | Description |
|----------------|-------------|
| `name` | Name of the delta model checkpoint |
| `backbone_model` | Backbone model identifier |
| `delta_type` | Type of delta tuning used |
| `train_tasks` | Task(s) the delta was trained on |
| `train_datasets` | Dataset(s) used for training |
| `test_performance` | Performance metrics |
| `usage` | Example code for using the model |

Sources: [opendelta/utils/saving_loading_utils.py:24-86]()/[opendelta/utils/saving_loading_utils.py:356-400]()

### Downloading from Delta Center

To use a model from Delta Center:

```python
from opendelta import AutoDeltaModel
from transformers import AutoModelForSeq2SeqLM

backbone_model = AutoModelForSeq2SeqLM.from_pretrained("t5-large")

# Load directly from Delta Center by providing the model identifier
delta_model = AutoDeltaModel.from_finetuned(
    "thunlp/Spelling_Correction_T5_LRAdapter_demo",
    backbone_model=backbone_model
)
```

The model will be automatically downloaded from Delta Center and applied to your backbone model.

```mermaid
flowchart LR
    A["from_finetuned()\nwith Remote ID"] --> B{"Check if\nModel Exists\nLocally"}
    B -->|"Yes"| C["Load from\nLocal Cache"]
    B -->|"No"| D["Download from\nDelta Center"]
    D --> E["Cache Model\nLocally"]
    E --> C
    C --> F["Apply to\nBackbone Model"]
```

Sources: [opendelta/utils/saving_loading_utils.py:279-307]()/[opendelta/delta_configs.py:240-247]()/[docs/source/notes/deltacenter.md:1-33]()

## Advanced Usage

### Detaching Delta Models

You can temporarily remove the effect of a delta model from the backbone:

```python
# Detach the delta model
delta_model.detach()

# The backbone model returns to its original behavior

# Later, you can reattach the delta model
delta_model.attach()
```

This is useful for comparing the performance of the model with and without the delta tuning.

Sources: [README.md:110-113]()

### Custom Save and Load Functions

OpenDelta allows customizing the save and load functions:

```python
# Custom save function
delta_model.save_finetuned(
    "./my_model",
    save_function=custom_save_function
)

# Custom load
delta_model = AutoDeltaModel.from_finetuned(
    "./my_model",
    backbone_model=model,
    state_dict=custom_state_dict
)
```

This flexibility enables integration with custom serialization methods or distributed training frameworks.

Sources: [opendelta/utils/saving_loading_utils.py:99-105]()/[opendelta/utils/saving_loading_utils.py:239-250]()

### Direct Checkpoint Management

For more direct control, OpenDelta provides simplified methods to save and load just the checkpoint:

```python
# Save just the checkpoint
delta_model.save_checkpoint("./checkpoint_path")

# Load just the checkpoint
delta_model.load_checkpoint("./checkpoint_path")
```

These methods are useful for scenarios like saving intermediate checkpoints during training.

Sources: [opendelta/utils/saving_loading_utils.py:226-237]()

## Use Cases and Examples

### Space-Efficient Multitask Serving

Delta tuning allows serving multiple specialized versions of a large model with minimal storage overhead:

1. Store one copy of the large backbone model
2. Store multiple small delta models for different tasks
3. Apply the appropriate delta model based on the requested task

This approach is orders of magnitude more efficient than storing complete copies of the backbone model for each task.

Sources: [README.md:39]()

### Collaborative Model Development

Delta Center facilitates collaborative model development:

1. Team members share a common backbone model
2. Each researcher develops specialized delta modules
3. Delta modules are shared via Delta Center
4. Others can easily apply these modules to their own backbone model

This simplifies collaboration without requiring the transfer of large model files.

Sources: [docs/source/notes/deltacenter.md:1-33]()

---

# Page: Model Persistence

# Model Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opendelta/delta_configs.py](opendelta/delta_configs.py)
- [opendelta/utils/delta_hub.py](opendelta/utils/delta_hub.py)
- [opendelta/utils/saving_loading_utils.py](opendelta/utils/saving_loading_utils.py)

</details>



This page documents the mechanisms for saving and loading delta models in OpenDelta. It covers how to persist trained delta models to disk, load them for inference or further training, and the format and structure of saved delta models. For information about sharing models via DeltaCenter, see [Delta Center Integration](#4.2).

## Overview of Model Persistence in OpenDelta

OpenDelta provides a comprehensive system for persisting delta models, which allows users to save the parameters of delta modules without needing to save the entire pre-trained backbone model. This approach significantly reduces storage requirements and makes it easier to share and distribute fine-tuned models.

```mermaid
flowchart TD
    A["Delta Model + Backbone Model"] --> B["save_finetuned()"]
    B --> C["Local Storage"]
    B --> D["DeltaCenter (Optional)"]
    
    E["Pre-trained Backbone Model"] --> F["from_finetuned()"]
    C --> F
    D --> F
    F --> G["Restored Delta Model"]
    
    subgraph "Saved Files"
        C1["config.json"] 
        C2["pytorch_model.bin"]
        C1 --- C
        C2 --- C
    end
```

Sources: [opendelta/utils/saving_loading_utils.py:90-201]()

## Delta Model Saving Mechanism

The model saving functionality in OpenDelta is implemented through the `save_finetuned` method of the `SaveLoadMixin` class, which is inherited by all delta model classes. This method saves both the model parameters and configuration to disk.

### Basic Usage

To save a delta model, you can call the `save_finetuned` method on your delta model instance:

```mermaid
sequenceDiagram
    participant User
    participant DeltaModel
    participant Storage
    
    User->>DeltaModel: save_finetuned(path)
    DeltaModel->>DeltaModel: add_configs_when_saving()
    DeltaModel->>Storage: Save state_dict (pytorch_model.bin)
    DeltaModel->>Storage: Save config (config.json)
    DeltaModel->>User: Return success
```

Sources: [opendelta/utils/saving_loading_utils.py:99-201]()

### What Gets Saved

When saving a delta model, OpenDelta persists:

1. **Model state dictionary** - Contains the parameters of the delta modules
2. **Configuration file** - Includes metadata about the delta model, such as:
   - Delta type (LoRA, Adapter, etc.)
   - Modified modules
   - Backbone model information
   - Backbone model hash for verification

The configuration contains a hash of the backbone model, which is used during loading to verify compatibility between the delta model and the backbone model.

Sources: [opendelta/utils/saving_loading_utils.py:91-97](), [opendelta/delta_configs.py:20-88]()

### Key Parameters of `save_finetuned`

| Parameter | Type | Description |
|-----------|------|-------------|
| `finetuned_delta_path` | `str` or `os.PathLike` | Directory where the model will be saved |
| `save_config` | `bool` | Whether to save the configuration file |
| `state_dict` | `dict` (optional) | Model state dictionary to save (if not provided, will be extracted from the model) |
| `push_to_dc` | `bool` | Whether to push the model to DeltaCenter |
| `delay_push` | `bool` | If `True`, prepares files for DeltaCenter but doesn't push immediately |

Sources: [opendelta/utils/saving_loading_utils.py:99-113]()

## Delta Model Loading Mechanism

OpenDelta provides the `from_finetuned` class method to load saved delta models. This method instantiates a delta model from a saved checkpoint and attaches it to a provided backbone model.

```mermaid
flowchart TD
    A["from_finetuned(path, backbone_model)"] --> B{"Is path local?"}
    B -->|Yes| C["Load from local path"]
    B -->|No| D["Download from DeltaCenter"]
    
    C --> E["Load config.json"]
    D --> E
    
    E --> F["Load pytorch_model.bin"]
    F --> G["Instantiate delta model"]
    G --> H["Apply delta to backbone model"]
    H --> I["Verify backbone hash (optional)"]
    I --> J["Return delta model"]
```

Sources: [opendelta/utils/saving_loading_utils.py:239-353]()

### Key Parameters of `from_finetuned`

| Parameter | Type | Description |
|-----------|------|-------------|
| `finetuned_delta_path` | `str` or `os.PathLike` | Path to the saved delta model |
| `backbone_model` | `nn.Module` | The backbone model to attach the delta to |
| `delta_config` | `BaseDeltaConfig` (optional) | Configuration for the delta model (if not provided, will be loaded from the saved files) |
| `check_hash` | `bool` | Whether to verify the backbone model hash |
| `local_files_only` | `bool` | If `True`, only look for files locally (don't try to download) |

Sources: [opendelta/utils/saving_loading_utils.py:239-253]()

### Backbone Model Verification

When loading a delta model, OpenDelta can optionally verify that the backbone model is compatible with the delta model by comparing the hash of the backbone model with the hash stored in the configuration file. This helps prevent issues that might arise from trying to apply a delta model to an incompatible backbone model.

```mermaid
flowchart TD
    A["Load delta model"] --> B{"check_hash enabled?"}
    B -->|Yes| C{"Config has backbone_hash?"}
    C -->|Yes| D{"Hashes match?"}
    D -->|Yes| E["Safe to use"]
    D -->|No| F["Warning: Mismatch detected"]
    C -->|No| G["Skip hash check"]
    B -->|No| H["Warning: Hash not checked"]
    
    E --> I["Return delta model"]
    F --> I
    G --> I
    H --> I
```

Sources: [opendelta/utils/saving_loading_utils.py:334-347]()

## Configuration Persistence

Delta model configurations are saved as JSON files alongside the model parameters. The `BaseDeltaConfig` class provides methods for saving and loading these configurations.

### Configuration Contents

The configuration file contains information about:

1. **Delta type** - The type of delta model (e.g., LoRA, Adapter)
2. **Modified modules** - Which modules in the backbone model are modified by the delta
3. **Unfrozen modules** - Which modules are trainable
4. **Backbone information** - Class name, checkpoint name, and hash of the backbone model
5. **Version information** - Versions of OpenDelta and Transformers used

Sources: [opendelta/delta_configs.py:20-88](), [opendelta/delta_configs.py:122-148]()

### Configuration Methods

The configuration system provides:

1. `save_finetuned` - Saves the configuration to a JSON file
2. `from_finetuned` - Loads a configuration from a saved file
3. `from_dict` - Creates a configuration from a dictionary
4. `to_dict`/`to_json_string` - Converts the configuration to a dictionary or JSON string

Sources: [opendelta/delta_configs.py:122-148](), [opendelta/delta_configs.py:89-121](), [opendelta/delta_configs.py:152-188]()

## Simple Checkpoint Operations

For cases where you just need to save or load model parameters without the full persistence mechanism, OpenDelta provides simplified methods:

1. `save_checkpoint` - Saves only the model state dictionary
2. `load_checkpoint` - Loads only the model state dictionary

These methods are useful for quick checkpointing during training or when you don't need the full configuration system.

```mermaid
sequenceDiagram
    participant User
    participant DeltaModel
    participant Storage
    
    note over User, Storage: Simple Save
    User->>DeltaModel: save_checkpoint(path)
    DeltaModel->>Storage: Save state_dict only
    
    note over User, Storage: Simple Load
    User->>DeltaModel: load_checkpoint(path)
    Storage->>DeltaModel: Load state_dict only
    DeltaModel->>User: Return success
```

Sources: [opendelta/utils/saving_loading_utils.py:226-237]()

## Best Practices for Model Persistence

1. **Always save your configurations** - This ensures that you can properly reconstruct your delta model later.
2. **Use hash verification when loading** - This helps detect potential compatibility issues between delta models and backbone models.
3. **Consider using DeltaCenter for sharing models** - This makes it easier for others to discover and use your fine-tuned models.
4. **Save models periodically during training** - This prevents data loss in case of interruptions.

## Persistence File Structure

When you save a delta model, the following file structure is created:

```
/path/to/saved/model/
├── config.json       # Delta model configuration
└── pytorch_model.bin # Delta model parameters
```

If you prepare a model for DeltaCenter, additional files may be created:

```
/path/to/saved/model/model_name/
├── config.json       # Delta model configuration
├── pytorch_model.bin # Delta model parameters
└── config.yml        # DeltaCenter metadata
```

Sources: [opendelta/utils/saving_loading_utils.py:154-175](), [opendelta/utils/saving_loading_utils.py:216-224]()

---

# Page: Integration with Other Frameworks

# Integration with Other Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tutorial/2_with_bmtrain.py](examples/tutorial/2_with_bmtrain.py)
- [opendelta/delta_models/bitfit.py](opendelta/delta_models/bitfit.py)
- [opendelta/delta_models/soft_prompt.py](opendelta/delta_models/soft_prompt.py)

</details>



This page describes how OpenDelta integrates with other machine learning frameworks and libraries. OpenDelta provides flexible interfaces that allow it to work seamlessly with various frameworks beyond just HuggingFace Transformers, enabling parameter-efficient fine-tuning across different training infrastructures.

## Backend Architecture

OpenDelta implements a backend system that allows delta tuning methods to work with different training frameworks. This architecture enables users to apply delta tuning techniques regardless of their preferred training infrastructure.

```mermaid
flowchart TD
    A["OpenDelta DeltaBase"] --> B{"Backend Selection"}
    B -->|"backend='hf'"| C["HuggingFace Backend"]
    B -->|"backend='bmt'"| D["BMTrain Backend"]
    
    C --> E["Standard PyTorch Parameters"]
    D --> F["BMTrainModelWrapper Parameters"]
    
    E --> G["Compatible with Standard\nPyTorch Training"]
    F --> H["Compatible with BMTrain\nDistributed Training"]
    
    subgraph "Delta Models"
        I["LoraModel"]
        J["AdapterModel"]
        K["BitFitModel"]
        L["SoftPromptModel"]
        M["Other Delta Models"]
    end
    
    I & J & K & L & M --> B
```

Sources: [opendelta/delta_models/bitfit.py:116-116](), [opendelta/delta_models/soft_prompt.py:164-164]()

The backend architecture allows OpenDelta to:
1. Support multiple training frameworks with the same delta implementation
2. Wrap delta parameters in framework-specific containers when needed
3. Maintain consistent APIs across different backends

## Supported Backends

OpenDelta currently supports the following backends:

| Backend | Description | Used For |
|---------|-------------|----------|
| `hf` | HuggingFace backend (default) | Standard PyTorch training with HuggingFace models |
| `bmt` | BMTrain backend | Distributed training of large models |

Each delta model implementation in OpenDelta specifies which backends it supports through the `_supported_backends` class attribute.

Sources: [opendelta/delta_models/bitfit.py:116-116](), [opendelta/delta_models/soft_prompt.py:164-164]()

## BMTrain Integration

BMTrain is a toolkit for training large language models efficiently. OpenDelta can integrate with BMTrain to enable parameter-efficient fine-tuning in distributed training environments.

### Setting Up BMTrain with OpenDelta

```mermaid
sequenceDiagram
    participant User
    participant BMTrain as "BMTrain"
    participant Backbone as "Backbone Model"
    participant DeltaModel as "Delta Model"
    
    User->>BMTrain: Initialize BMTrain (bmt.init_distributed)
    User->>Backbone: Load pre-trained model
    User->>DeltaModel: Create delta model with backend='bmt'
    DeltaModel->>DeltaModel: Wrap delta parameters with BMTrainModelWrapper
    DeltaModel->>Backbone: Apply delta modifications
    DeltaModel->>Backbone: Freeze non-delta parameters
    User->>BMTrain: Create BMT optimizer and scheduler
    User->>BMTrain: Train model with distributed dataloader
```

Sources: [examples/tutorial/2_with_bmtrain.py:13-153]()

### Example Code for BMTrain Integration

To use OpenDelta with BMTrain, you need to:

1. Initialize BMTrain
2. Create your delta model with `backend='bmt'`
3. Use BMTrain-specific optimizers and utilities

Here's a simplified example based on the tutorial:

```python
# Initialize BMTrain
import bmtrain as bmt
bmt.init_distributed(seed=args.seed)

# Create model
model = YourBackboneModel()

# Apply delta model with BMTrain backend
delta_model = LoraModel(
    backbone_model=model, 
    modified_modules=['project_q', 'project_k'], 
    backend='bmt'
)

# Freeze non-delta parameters
delta_model.freeze_module(exclude=["deltas"], set_state_dict=True)

# Use BMTrain optimizer
optimizer = bmt.optim.AdamOffloadOptimizer(model.parameters(), weight_decay=args.weight_decay)

# Use BMTrain learning rate scheduler
lr_scheduler = bmt.lr_scheduler.Cosine(optimizer, 
                                    start_lr=args.lr,
                                    warmup_iter=args.warmup_iters, 
                                    end_iter=args.lr_decay_iters)

# Use BMTrain for training
# ...
```

Sources: [examples/tutorial/2_with_bmtrain.py:66-77](), [examples/tutorial/2_with_bmtrain.py:90-92](), [examples/tutorial/2_with_bmtrain.py:94-126]()

### Internal BMTrain Wrapping

When using the BMTrain backend, OpenDelta automatically wraps the delta parameters with `bmt.BMTrainModelWrapper`:

```mermaid
flowchart TD
    A["Delta Parameter Creation"] --> B{"Is backend='bmt'?"}
    B -->|"Yes"| C["Import bmtrain"]
    B -->|"No"| D["Use Standard Parameter"]
    C --> E["Wrap with bmt.BMTrainModelWrapper"]
    E --> F["Return Wrapped Parameter"]
    D --> G["Return Standard Parameter"]
```

Sources: [opendelta/delta_models/bitfit.py:46-48](), [opendelta/delta_models/soft_prompt.py:227-228]()

## OpenPrompt Integration

OpenPrompt is a library for prompt-based learning with pre-trained language models. OpenDelta can be integrated with OpenPrompt to combine parameter-efficient tuning with prompt-based learning.

The integration allows:
1. Using delta tuning methods within prompt-based learning workflows
2. Fine-tuning only a small number of parameters in prompt-based models
3. Applying different delta methods to prompt-tuned models

For specific examples of how to integrate OpenDelta with OpenPrompt, refer to the dedicated documentation section on [OpenPrompt Integration](#5.2).

## Accelerate and Other Integrations

OpenDelta can also work with other frameworks and libraries, including:

1. **Accelerate**: Hugging Face's library for distributed training
2. **DeepSpeed**: Microsoft's deep learning optimization library
3. **Custom training loops**: OpenDelta can be used with custom PyTorch training loops

These integrations generally follow a similar pattern:
1. Initialize the framework
2. Load the backbone model
3. Apply the delta model with the appropriate backend
4. Use the framework-specific training utilities

For more specific information about these integrations, refer to [Accelerate & Other Integrations](#5.3).

## Implementing Custom Backend Support

If you need to support a new backend framework with OpenDelta, you'll need to:

1. Add the new backend name to the `_supported_backends` list in your delta model classes
2. Implement backend-specific parameter handling in your delta model implementation
3. Add conditions to check for the backend type and apply appropriate wrappers

```python
# Example of backend-specific code in a delta model
if self.backend == 'your_backend':
    import your_backend_framework as ybf
    parameter = ybf.wrap_parameter(parameter)
```

This architecture makes OpenDelta extensible to support future training frameworks as they emerge.

Sources: [opendelta/delta_models/bitfit.py:46-48](), [opendelta/delta_models/soft_prompt.py:227-228]()

---

# Page: BMTrain Integration

# BMTrain Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tutorial/2_with_bmtrain.py](examples/tutorial/2_with_bmtrain.py)
- [opendelta/delta_models/bitfit.py](opendelta/delta_models/bitfit.py)
- [opendelta/delta_models/soft_prompt.py](opendelta/delta_models/soft_prompt.py)

</details>



This document describes how to integrate OpenDelta with BMTrain for distributed training of large models. BMTrain is a library developed by OpenBMB for efficient distributed training, particularly optimized for transformer-based models. For information about other framework integrations, see [OpenPrompt Integration](#5.2) and [Accelerate & Other Integrations](#5.3).

## What is BMTrain?

BMTrain (Big Model Training) is a distributed training toolkit that optimizes memory usage and training efficiency for large language models. It provides parallelism strategies and memory optimization techniques to enable training larger models with limited resources.

When integrated with OpenDelta, BMTrain allows parameter-efficient fine-tuning of large models in distributed environments.

Sources: [examples/tutorial/2_with_bmtrain.py:1-14]()

## Integration Architecture

The following diagram illustrates how OpenDelta integrates with BMTrain:

```mermaid
flowchart TD
    subgraph "OpenDelta Framework"
        A["DeltaBase"]
        B["Delta Model Implementations"]
        C["Backend Interface"]
    end
    
    subgraph "BMTrain"
        D["BMTrainModelWrapper"]
        E["bmt.optim"]
        F["bmt.lr_scheduler"]
        G["bmt.loss"]
        H["Distributed Training"]
    end
    
    subgraph "Pre-trained Model"
        I["Backbone Model"]
    end
    
    A --> B
    B --> C
    C -->|"backend='bmt'"| D
    B -->|"Modify"| I
    D --> E
    D --> F
    D --> G
    E --> H
    F --> H
    G --> H
```

Sources: [examples/tutorial/2_with_bmtrain.py:60-88](), [opendelta/delta_models/bitfit.py:46-48](), [opendelta/delta_models/soft_prompt.py:226-228]()

## Setting Up BMTrain with OpenDelta

### Installation

To use BMTrain with OpenDelta, you need to install both libraries:

1. Install OpenDelta (as described in [Installation and Setup](#1.2))
2. Install BMTrain by following these steps:
   ```
   git clone https://github.com/OpenBMB/BMTrain.git
   cd BMTrain
   python setup.py install
   ```

Sources: [examples/tutorial/2_with_bmtrain.py:1-4]()

### Initialization

To initialize the distributed environment for BMTrain:

```mermaid
sequenceDiagram
    participant User
    participant BMTrain
    participant OpenDelta
    participant BackboneModel
    
    User->>BMTrain: bmt.init_distributed(seed=args.seed)
    User->>BackboneModel: Load pre-trained model
    User->>OpenDelta: Create delta model with backend='bmt'
    OpenDelta->>BMTrain: Wrap delta parameters with BMTrainModelWrapper
    OpenDelta->>BackboneModel: Apply delta modifications
    User->>BMTrain: Setup optimizer and lr_scheduler
    User->>BMTrain: Initialize OptimManager
    User->>BMTrain: Train with distributed data loader
```

Sources: [examples/tutorial/2_with_bmtrain.py:149-167](), [examples/tutorial/2_with_bmtrain.py:290-300]()

## Using Delta Models with BMTrain

### Specifying BMTrain as Backend

When creating a delta model in OpenDelta, specify `backend='bmt'` to use BMTrain:

```python
delta_model = LoraModel(
    backbone_model=model, 
    modified_modules=['project_q', 'project_k'], 
    backend='bmt'
)
```

This parameter tells OpenDelta to use BMTrain-specific implementations for the delta modules.

Sources: [examples/tutorial/2_with_bmtrain.py:66-77]()

### Supported Delta Models

The following table shows delta models that support BMTrain integration:

| Delta Model | Support | Implementation Detail |
|-------------|---------|------------------------|
| LoRA | ✓ | Wraps LoRA parameters with BMTrainModelWrapper |
| BitFit | ✓ | Wraps bias parameters with BMTrainModelWrapper |
| Adapter | ✓ | Wraps adapter modules with BMTrainModelWrapper |
| Compacter | ✓ | Wraps compacter modules with BMTrainModelWrapper |
| Low-Rank Adapter | ✓ | Wraps low-rank adapter modules with BMTrainModelWrapper |
| Parallel Adapter | ✓ | Wraps parallel adapter modules with BMTrainModelWrapper |
| Soft Prompt | ✓ | Wraps soft prompt layer with BMTrainModelWrapper |

Sources: [examples/tutorial/2_with_bmtrain.py:66-77](), [opendelta/delta_models/bitfit.py:116-116](), [opendelta/delta_models/soft_prompt.py:164-164]()

## BMTrain Component Integration

```mermaid
classDiagram
    class DeltaBase {
        +backend: str
        +backend_mapping
        +freeze_module()
        +add_all_delta_to_backbone()
    }
    
    class BMTrainSpecificImplementation {
        +wrap_parameters()
        +handle_distributed_modules()
    }
    
    class BiasLayer {
        +bias: Parameter
        +instantiate(hidden_dim)
        +post_forward(output)
    }
    
    class SoftPromptLayer {
        +soft_embeds: Parameter
        +pre_forward()
        +instantiate(hidden_dim)
    }
    
    DeltaBase <|-- BitFitModel
    DeltaBase <|-- SoftPromptModel
    BitFitModel --> BiasLayer
    SoftPromptModel --> SoftPromptLayer
    BiasLayer --> BMTrainSpecificImplementation: if backend == 'bmt'
    SoftPromptLayer --> BMTrainSpecificImplementation: if backend == 'bmt'
```

Sources: [opendelta/delta_models/bitfit.py:31-76](), [opendelta/delta_models/bitfit.py:181-183](), [opendelta/delta_models/soft_prompt.py:32-133](), [opendelta/delta_models/soft_prompt.py:226-228]()

## Training with BMTrain

When using BMTrain with OpenDelta, the training workflow uses BMTrain's distributed optimization utilities:

1. **Optimizer Setup**: Use BMTrain's optimizers (e.g., `bmt.optim.AdamOffloadOptimizer`)
2. **Learning Rate Schedulers**: Use BMTrain's schedulers (e.g., `bmt.lr_scheduler.Noam`)
3. **Loss Functions**: Use BMTrain's loss functions (e.g., `bmt.loss.FusedCrossEntropy`)
4. **Optimization Management**: Use BMTrain's `OptimManager` for efficient gradient management
5. **Distributed Data Loading**: Use BMTrain's distributed data loading mechanism

The advantage of this approach is that only the delta parameters are trained while leveraging BMTrain's distributed training capabilities.

Sources: [examples/tutorial/2_with_bmtrain.py:90-130](), [examples/tutorial/2_with_bmtrain.py:167-176]()

## Implementation Details

### Parameter Wrapping

Delta parameters and modules are wrapped with `bmt.BMTrainModelWrapper` when using the BMTrain backend:

```mermaid
flowchart TD
    A["Delta Parameters/Modules"] -->|"backend=='bmt'"| B["bmt.BMTrainModelWrapper"]
    A -->|"backend=='hf'"| C["Standard PyTorch"]
    
    subgraph "BitFit Example"
        D["BiasLayer"] -->|"self.backend=='bmt'"| E["bmt.BMTrainModelWrapper(self.bias)"]
    end
    
    subgraph "SoftPrompt Example"
        F["SoftPromptLayer"] -->|"self.backend=='bmt'"| G["bmt.BMTrainModelWrapper(soft_prompt_layer)"]
    end
```

Sources: [opendelta/delta_models/bitfit.py:46-48](), [opendelta/delta_models/bitfit.py:181-183](), [opendelta/delta_models/soft_prompt.py:226-228]()

### Backend Checking

Each delta model implementation includes explicit backend support checking:

```python
_supported_backends = ['hf', 'bmt']
```

This ensures that only supported backends can be used with each delta model.

Sources: [opendelta/delta_models/bitfit.py:116-116](), [opendelta/delta_models/soft_prompt.py:164-164]()

## Complete Example Workflow

Here's a complete example of how to use OpenDelta with BMTrain:

1. Initialize BMTrain's distributed environment
2. Load the backbone model
3. Create a delta model with `backend='bmt'`
4. Freeze backbone parameters
5. Set up BMTrain optimizer and learning rate scheduler
6. Train with BMTrain's optimization utilities

The example in `examples/tutorial/2_with_bmtrain.py` demonstrates this workflow for various delta models (LoRA, BitFit, Adapter, etc.) with BERT as the backbone model.

Sources: [examples/tutorial/2_with_bmtrain.py:290-300]()

## Technical Considerations

1. **Memory Efficiency**: BMTrain is designed for memory-efficient training, which pairs well with OpenDelta's parameter-efficient fine-tuning.
2. **Distributed Training**: BMTrain handles the complexities of distributed training, including gradient synchronization.
3. **Model Parallelism**: For extremely large models, BMTrain's model parallelism features can be leveraged along with delta tuning.
4. **Mixed Precision**: BMTrain supports mixed precision training, which can be used in conjunction with OpenDelta.

Sources: [examples/tutorial/2_with_bmtrain.py:176-176]()

## Troubleshooting

- If you encounter "module not found" errors, ensure BMTrain is correctly installed.
- For gradient synchronization issues, check that BMTrain's distributed environment is properly initialized.
- For optimal performance, use BMTrain's optimization utilities (optimizers, lr schedulers) instead of standard PyTorch ones.

---

# Page: OpenPrompt Integration

# OpenPrompt Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/examples_prompt/metrics/metrics.py](examples/examples_prompt/metrics/metrics.py)
- [examples/examples_prompt/src/run.py](examples/examples_prompt/src/run.py)
- [examples/examples_prompt/src/test.py](examples/examples_prompt/src/test.py)
- [examples/examples_prompt/utils/args.py](examples/examples_prompt/utils/args.py)
- [examples/tutorial/0_interactive.py](examples/tutorial/0_interactive.py)
- [opendelta/utils/delta_center.py](opendelta/utils/delta_center.py)
- [opendelta/utils/interactive/web.py](opendelta/utils/interactive/web.py)

</details>



This document explains how to integrate OpenDelta with OpenPrompt for parameter-efficient prompt-based learning. OpenPrompt is a framework for prompt-based learning with pre-trained language models, and combining it with OpenDelta allows you to fine-tune only a small subset of model parameters while retaining prompt-based task formulation.

## Overview of OpenPrompt Integration

OpenPrompt allows users to reformulate NLP tasks as prompted language modeling problems, while OpenDelta enables parameter-efficient fine-tuning. Their integration provides a powerful framework for efficiently adapting large pre-trained models to specific tasks using prompting techniques with minimal parameter updates.

```mermaid
graph TD
    subgraph "Integration Architecture"
        A["OpenPrompt Framework"] --- B["OpenDelta Framework"]
        
        A --> A1["Template"]
        A --> A2["Verbalizer"]
        A --> A3["TokenizerWrapper"]
        
        B --> B1["AutoDeltaModel"]
        B --> B2["AutoDeltaConfig"]
        
        C["BackboneModel"] --- A
        C --- B
        
        B1 --> C
        A1 --> C
    end
```

Sources: [examples/examples_prompt/src/run.py:169-175](), [examples/examples_prompt/src/run.py:210-225]()

## Integration Workflow

The typical workflow for using OpenDelta with OpenPrompt involves:

1. Loading a backbone model (e.g., BERT, T5, RoBERTa)
2. Applying a delta tuning method to the backbone model
3. Creating prompt templates and verbalizers
4. Fine-tuning the delta parameters on a task using prompt-based learning
5. Evaluating the model on test data

```mermaid
sequenceDiagram
    participant User
    participant Model as "BackboneModel"
    participant Delta as "AutoDeltaModel"
    participant Prompt as "OpenPrompt Components"
    participant Trainer as "Trainer"
    
    User->>Model: Load pre-trained model
    Note over Model: get_backbone() function
    
    User->>Delta: Apply delta tuning
    Delta->>Model: Modify and freeze modules
    Note over Delta: delta_model.freeze_module()
    
    User->>Prompt: Create template & verbalizer
    Note over Prompt: get_prompts() function
    
    User->>Prompt: Preprocess data with prompts
    Note over Prompt: preprocess_function()
    
    User->>Trainer: Train with delta parameters
    Trainer->>Model: Update only delta modules
    Note over Trainer: Only delta parameters trainable
    
    User->>Delta: Save fine-tuned delta model
    Note over Delta: save_finetuned()
```

Sources: [examples/examples_prompt/src/run.py:159-175](), [examples/examples_prompt/src/run.py:195-227]()

## Implementation Details

### Key Components

The integration relies on several key components:

1. **Backbone Model Loaders**: Functions that load pre-trained models for different architectures
2. **Delta Configuration**: Configures which delta tuning method to use
3. **Prompt Templates**: Define how inputs are formatted for prompt-based learning
4. **Verbalizers**: Map model outputs to task labels
5. **Trainers**: Handle the training process with delta parameters

```mermaid
classDiagram
    class AutoDeltaModel {
        +from_config(config, backbone_model)
        +freeze_module()
        +log()
        +save_finetuned()
    }
    
    class Trainer {
        +train()
        +evaluate()
        +log_metrics()
    }
    
    class Template {
        +process_example()
    }
    
    class Verbalizer {
        +process_outputs()
    }
    
    Trainer --> AutoDeltaModel : uses
    Trainer --> Template : uses
    Trainer --> Verbalizer : uses
    AutoDeltaModel --> "BackboneModel" : modifies
```

Sources: [examples/examples_prompt/src/run.py:159-175](), [examples/examples_prompt/src/run.py:234-245]()

### Code Structure

The main integration code is located in the `examples/examples_prompt/src/run.py` file. This script handles:

1. Parsing arguments for both delta and prompt configurations
2. Loading the appropriate backbone model
3. Applying delta tuning
4. Setting up prompt templates and verbalizers
5. Training and evaluating the model

The key integration step occurs in these lines:

```python
# Apply delta tuning to the backbone model
if delta_args.delta_type.lower() != "none":
    from opendelta import AutoDeltaConfig, AutoDeltaModel
    from dataclasses import asdict
    delta_config = AutoDeltaConfig.from_dict(asdict(delta_args))
    delta_model = AutoDeltaModel.from_config(delta_config, backbone_model=model)
    delta_model.freeze_module(set_state_dict = True)
    delta_model.log(delta_ratio=True, trainable_ratio=True, visualization=True)
```

Sources: [examples/examples_prompt/src/run.py:169-175]()

## Using Delta Methods with OpenPrompt

### Configuration

When using OpenDelta with OpenPrompt, you need to configure both frameworks. The configuration is handled through a set of argument classes:

| Argument Class | Purpose |
|----------------|---------|
| `ModelArguments` | Configuration for the backbone model |
| `DataTrainingArguments` | Configuration for datasets and processing |
| `TrainingArguments` | Configuration for training process |
| `DeltaArguments` | Configuration for delta tuning method |

Sources: [examples/examples_prompt/utils/args.py:9-89](), [examples/examples_prompt/utils/args.py:226-260]()

### Example of an Integration Workflow

Here's a simplified example of how to use OpenDelta with OpenPrompt:

1. Define the configurations for model, data, training, and delta tuning
2. Load the backbone model
3. Apply the delta tuning method 
4. Create prompt templates and verbalizers
5. Process data with prompts
6. Train and evaluate the model

The full workflow is implemented in the `run.py` script, which can be executed with a JSON configuration file:

```
python examples/examples_prompt/src/run.py config.json
```

Sources: [examples/examples_prompt/src/run.py:67-72](), [examples/examples_prompt/src/run.py:256-286]()

## Visualization and Model Inspection

OpenDelta provides visualization tools that can be used with OpenPrompt-integrated models. This helps understand which parts of the model are being modified and fine-tuned.

```python
# Visualize the model structure
from bigmodelvis import Visualization
Visualization(model).structure_graph()

# Log delta model information
delta_model.log(delta_ratio=True, trainable_ratio=True, visualization=True)
```

The visualization can also be used interactively to select modules for modification:

```python
from opendelta import LoraModel
delta_model = LoraModel(backbone_model=model, interactive_modify=True)
```

This will open a web interface that allows you to visually select which modules to apply delta tuning to.

Sources: [examples/examples_prompt/src/run.py:166-175](), [examples/tutorial/0_interactive.py:12-14](), [opendelta/utils/interactive/web.py:113-127]()

## Supported Backbone Models

The integration supports various backbone models, with each having its own specific processing functions:

| Model Family | Support |
|--------------|---------|
| T5 | ✓ |
| BERT/RoBERTa | ✓ |
| BART | ✓ |
| Blenderbot | ✓ |
| BEIT | ✓ |
| BigBird | ✓ |
| CLIP | ✓ |
| OPT/GPT | ✓ |

The system automatically selects the appropriate processing functions based on the model name.

Sources: [examples/examples_prompt/src/run.py:124-153]()

## Training and Evaluation

The training process only updates the delta parameters, keeping the rest of the backbone model frozen. This is handled by the integrated Trainer class which is aware of the delta model structure.

Evaluation metrics are computed based on the task type, usually including accuracy, F1 score, or other appropriate metrics for the specific task.

Sources: [examples/examples_prompt/src/run.py:234-245](), [examples/examples_prompt/src/run.py:299-307]()

## Saving and Loading Fine-tuned Delta Models

After training, the delta model can be saved:

```python
delta_model.save_finetuned(finetuned_delta_path=delta_args.finetuned_delta_path,
                          push_to_dc=training_args.push_to_dc,
                          center_args={"test_performance": test_metrics},
                          list_tags=['NLI'],
                          dict_tags={'purpose':'for testing'})
```

For inference, you can load a fine-tuned delta model:

```python
delta_config = AdapterConfig.from_finetuned(finetuned_delta_path=delta_args.finetuned_delta_path)
delta_model = AdapterModel.from_finetuned(finetuned_delta_path=delta_args.finetuned_delta_path,
                                         delta_config=delta_config,
                                         backbone_model=model)
```

Sources: [examples/examples_prompt/src/run.py:332-341](), [examples/examples_prompt/src/test.py:155-163]()

## Summary

The integration of OpenDelta with OpenPrompt enables parameter-efficient fine-tuning of pre-trained models for prompt-based learning. This approach combines the benefits of prompting (casting tasks as natural language problems) with the efficiency of delta tuning (updating only a small subset of parameters). The integration is implemented through a unified workflow that handles model loading, delta application, prompt creation, and training/evaluation.

---

# Page: Examples & Tutorials

# Examples & Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/notes/examples.md](docs/source/notes/examples.md)
- [docs/source/notes/installation.md](docs/source/notes/installation.md)
- [docs/source/notes/keyfeature.md](docs/source/notes/keyfeature.md)
- [docs/source/notes/quickstart.md](docs/source/notes/quickstart.md)
- [docs/source/notes/unifyname.md](docs/source/notes/unifyname.md)
- [docs/source/notes/withaccelerate.md](docs/source/notes/withaccelerate.md)
- [docs/source/notes/withbmtrain.md](docs/source/notes/withbmtrain.md)
- [examples/examples_prompt/README.md](examples/examples_prompt/README.md)
- [examples/examples_prompt/configs/gen_albert.py](examples/examples_prompt/configs/gen_albert.py)
- [examples/examples_prompt/configs/gen_gpt.py](examples/examples_prompt/configs/gen_gpt.py)
- [examples/examples_prompt/configs/gen_roberta.py](examples/examples_prompt/configs/gen_roberta.py)
- [examples/tutorial/0_regex.py](examples/tutorial/0_regex.py)
- [examples/tutorial/README.md](examples/tutorial/README.md)
- [opendelta/utils/name_based_addressing.py](opendelta/utils/name_based_addressing.py)

</details>



This page provides practical examples and tutorials for using OpenDelta to efficiently fine-tune pre-trained language models with delta tuning methods. These examples demonstrate how to implement various delta tuning approaches, integrate with other frameworks, and apply OpenDelta to specific NLP tasks. For installation instructions, see [Installation & Setup](#1.2).

## 1. Basic Usage Examples

OpenDelta is designed for easy adoption with minimal changes to existing code. The following examples demonstrate the basic usage patterns for applying delta tuning to pre-trained models.

### 1.1 Minimal Example

Here's a minimal example showing how to add delta tuning to an existing fine-tuning workflow:

```python
from transformers import AutoModelForSequenceClassification
model = AutoModelForSequenceClassification.from_pretrained("bert-large-cased")

# Add OpenDelta
from opendelta import AdapterModel
delta_model = AdapterModel(model)
delta_model.freeze_module(exclude=["deltas", "classifier"])

# Fine-tuning stays the same
training_dataloader = get_dataloader()
optimizer, loss_function = get_optimizer_loss_function()
for batch in training_dataloader:
    optimizer.zero_grad()
    targets = batch.pop('labels')
    outputs = model(**batch).logits
    loss = loss_function(outputs, targets)
    loss.backward()
    optimizer.step()

# Save only the delta parameters
delta_model.save_finetuned("finetuned_bert")
```

Sources: [docs/source/notes/quickstart.md:1-27]()

### 1.2 Using Regular Expressions with Module Addressing

OpenDelta uses name-based addressing to target specific modules within the backbone model. You can use regular expressions to select modules:

```python
from transformers import AutoModelForSequenceClassification
model = AutoModelForSequenceClassification.from_pretrained("roberta-base")

from opendelta import LoraModel
import re
# Using regex to select output dense layers in multiple transformer blocks
delta_model = LoraModel(backbone_model=model, 
                       modified_modules=['[r](\d)+\.output.dense', 'attention.output.dense'])
```

This example demonstrates how to use regex to select output dense layers across multiple transformer blocks.

Sources: [examples/tutorial/0_regex.py:1-15](), [opendelta/utils/name_based_addressing.py:1-46]()

## 2. Interactive Module Selection

OpenDelta provides tools for interactively visualizing and selecting modules to modify. This helps in understanding the model structure and selecting the appropriate modules for delta tuning.

```mermaid
flowchart TD
    A["Pre-trained Model"] --> B["Visualization Tool"]
    B --> C["Interactive Module Selection"]
    C --> D["Delta Model Application"]
    D --> E["Modified Model"]
    
    B -- "display structure" --> F["module hierarchical view"]
    F -- "select modules" --> C
```

To use interactive module selection, run the following in a terminal with port forwarding (VSCode terminal is recommended):

```python
from transformers import AutoModelForSequenceClassification
model = AutoModelForSequenceClassification.from_pretrained("roberta-base")

# Visualize before modification
from bigmodelvis import Visualization
Visualization(model).structure_graph()

# Apply delta tuning with interactive selection
from opendelta import LoraModel
delta_model = LoraModel(backbone_model=model)
```

Sources: [examples/tutorial/README.md:5-7]()

## 3. Integration with Other Frameworks

### 3.1 Integration with OpenPrompt

OpenDelta can be seamlessly integrated with OpenPrompt for prompt-based learning:

```mermaid
sequenceDiagram
    participant User
    participant BackboneModel
    participant DeltaModel
    participant PromptTemplate
    participant PromptModel
    
    User->>BackboneModel: Load pre-trained model
    User->>DeltaModel: Apply delta tuning
    User->>PromptTemplate: Define prompt template
    User->>PromptModel: Combine model + prompt
    PromptModel->>BackboneModel: Forward pass through backbone
    Note over BackboneModel: Only delta parameters updated
```

Prerequisites:
```bash
pip install openprompt
```

Example usage with OpenPrompt:

```python
from transformers import AutoModelForSequenceClassification
from opendelta import AdapterModel
from openprompt import PromptForClassification

# Load backbone model
model = AutoModelForSequenceClassification.from_pretrained("bert-base-cased")

# Apply delta tuning
delta_model = AdapterModel(model)
delta_model.freeze_module(exclude=["deltas"])

# Use with OpenPrompt
prompt_model = PromptForClassification(
    template=template,
    model=model,
    tokenizer=tokenizer
)
```

Sources: [examples/tutorial/README.md:9-16]()

### 3.2 Integration with BMTrain for Distributed Training

For large-scale models, OpenDelta supports integration with BMTrain for efficient distributed training:

```mermaid
flowchart LR
    A["OpenDelta"] --> B["BMTrain Backend"]
    B --> C["Distributed Training"]
    C --> D["Multiple GPUs"]
    A --> E["Delta Methods"]
    E --> F["LoRA/Adapter/etc."]
    F --> B
```

To use OpenDelta with BMTrain, simply specify `backend='bmt'` when initializing the delta model:

```python
from opendelta import LoraModel, AdapterModel
from transformers import AutoModelForSequenceClassification

model = AutoModelForSequenceClassification.from_pretrained("bert-base-cased")
delta_model = AdapterModel(model, backend='bmt')
```

For a complete example of using BMTrain with OpenDelta:

1. Install BMTrain:
```bash
pip install git+https://github.com/OpenBMB/BMTrain.git
```

2. Run with distributed training script:
```bash
bash examples/tutorial/2_with_bmtrain.sh
```

Sources: [examples/tutorial/README.md:18-36](), [docs/source/notes/withbmtrain.md:1-13]()

## 4. Task-Specific Examples

OpenDelta provides various examples for different NLP tasks, particularly focusing on classification tasks from benchmarks like SuperGLUE and GLUE.

### 4.1 Text Classification with Different Delta Methods

The following table summarizes the supported delta tuning methods for different pre-trained models in the examples:

| Model | LoRA | BitFit | Adapter | Low-Rank Adapter | Prefix Tuning | Soft Prompt |
|-------|------|--------|---------|-----------------|---------------|-------------|
| T5    | ✓    | ✓      | ✓       | ✓               | ✓             | ✓           |
| GPT-2 | ✓    | ✓      | ✓       | ✓               | ✓             | -           |
| BERT  | ✓    | ✓      | ✓       | ✓               | ✓             | ✓           |
| RoBERTa | ✓  | ✓      | ✓       | ✓               | ✓             | ✓           |

Sources: [docs/source/notes/examples.md:1-15]()

### 4.2 Configuration Examples for Different Models

The repository includes configuration generators for different models and delta methods. Here's how to use them:

```python
# Generate configurations for RoBERTa with adapter tuning
python configs/gen_roberta.py --job adapter_roberta-base

# Run training with generated config
python src/run.py configs/adapter_roberta-base/superglue-cb.json \
    --model_name_or_path path/to/roberta-base \
    --tokenizer_name path/to/roberta-base \
    --bottleneck_dim 24
```

Example configurations include:
- Learning rates optimized for each delta method
- Task-specific settings for various benchmarks
- Default configurations for model-delta combinations

Sources: [examples/examples_prompt/configs/gen_roberta.py:1-164]()

## 5. Practical Workflows

### 5.1 Training Workflow

```mermaid
flowchart TD
    A["Load Backbone Model"] --> B["Apply Delta Method"]
    B --> C["Freeze Non-Delta Parameters"]
    C --> D["Fine-tune Model"]
    D --> E["Save Delta Parameters"]
    E --> F["Push to Delta Center (Optional)"]
    
    B -- "Choose Method" --> G["LoRA"]
    B -- "Choose Method" --> H["Adapter"]
    B -- "Choose Method" --> I["Prefix"]
    B -- "Choose Method" --> J["BitFit"]
```

### 5.2 Offline Training Example

For users working in environments with limited internet connectivity, OpenDelta supports offline training:

```bash
# Generate configuration
python configs/gen_t5.py --job adapter_t5-base

# Set environment to offline mode
export TRANSFORMERS_OFFLINE=1
export HF_DATASETS_OFFLINE=1

# Run training with local files
python src/run.py configs/adapter_t5-base/superglue-cb.json \
  --model_name_or_path /path/to/t5-base \
  --tokenizer_name /path/to/t5-base \
  --datasets_saved_path /path/to/datasets \
  --finetuned_delta_path /path/to/delta_checkpoints/ \
  --bottleneck_dim 24
```

Sources: [examples/examples_prompt/README.md:15-36]()

### 5.3 Testing Pre-trained Deltas

You can also test pre-trained delta models without retraining:

```bash
export DELTACENTER_OFFLINE=0
python src/test.py configs/adapter_t5-base/superglue-cb.json \
  --model_name_or_path /path/to/t5-base \
  --tokenizer_name /path/to/t5-base \
  --datasets_saved_path /path/to/datasets \
  --finetuned_delta_path thunlp/t5-base_adapter_superglue-cb_XXXX \
  --delta_cache_dir "./delta_checkpoints/"
```

Sources: [examples/examples_prompt/README.md:38-59]()

## 6. Advanced Examples

### 6.1 Using Name-based Module Addressing

OpenDelta uses a sophisticated name-based addressing system to target specific modules within the backbone model. This example demonstrates how to use common structure mapping:

```mermaid
flowchart LR
    A["Original Module Names"] --> B["Common Structure Map"]
    B --> C["Unified Module Names"]
    C --> D["Delta Application"]
    
    subgraph "Example: BERT Structure"
        E["bert.encoder.layer.0.attention.self.query"] --> F["encoder.block.0.attn.q"]
        G["bert.encoder.layer.0.output.dense"] --> H["encoder.block.0.ff.w2"]
    end
```

The common structure mapping provides a consistent way to address modules across different model architectures.

Sources: [docs/source/notes/unifyname.md:1-81]()

### 6.2 Regex-Based Module Selection Examples

For more advanced module selection, you can use regex patterns:

- Select all output dense layers in attention blocks: `'[r](\d)+\.attention\.output\.dense'`
- Select first 5 layers only: `'[r][0-5]\.output\.dense'`
- Select all query and key projection layers: `['attention.self.query', 'attention.self.key']`

Sources: [examples/tutorial/0_regex.py:10-12](), [opendelta/utils/name_based_addressing.py:31-44]()

## 7. Example Repository Structure

The examples in OpenDelta are organized as follows:

```mermaid
flowchart TD
    A["examples/"] --> B["tutorial/"]
    A --> C["examples_prompt/"]
    
    B --> B1["0_basic.py: Basic usage examples"]
    B --> B2["1_interactive/: Interactive module selection"]
    B --> B3["1_with_openprompt.py: OpenPrompt integration"]
    B --> B4["2_with_bmtrain.py: BMTrain integration"]
    
    C --> C1["src/: Core implementation"]
    C --> C2["configs/: Configuration generators"]
    C --> C3["configs/gen_roberta.py: RoBERTa configs"]
    C --> C4["configs/gen_t5.py: T5 configs"]
    C --> C5["configs/gen_gpt.py: GPT configs"]
```

Sources: [examples/tutorial/README.md:1-37](), [examples/examples_prompt/README.md:1-59]()

By following these examples and tutorials, you can effectively implement parameter-efficient fine-tuning for various pre-trained models using OpenDelta. For more advanced features and detailed API documentation, please refer to the core components documentation [Core Components](#2).

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/notes/examples.md](docs/source/notes/examples.md)
- [docs/source/notes/installation.md](docs/source/notes/installation.md)
- [docs/source/notes/keyfeature.md](docs/source/notes/keyfeature.md)
- [docs/source/notes/quickstart.md](docs/source/notes/quickstart.md)
- [docs/source/notes/unifyname.md](docs/source/notes/unifyname.md)
- [docs/source/notes/withaccelerate.md](docs/source/notes/withaccelerate.md)
- [docs/source/notes/withbmtrain.md](docs/source/notes/withbmtrain.md)
- [examples/tutorial/0_regex.py](examples/tutorial/0_regex.py)
- [examples/tutorial/README.md](examples/tutorial/README.md)
- [opendelta/utils/name_based_addressing.py](opendelta/utils/name_based_addressing.py)

</details>



This document provides a step-by-step guide to getting started with OpenDelta for parameter-efficient fine-tuning (delta tuning) of pre-trained models. It covers the core workflow of applying delta tuning methods, configuring them, and working with fine-tuned models. For information about specific delta tuning methods, see [Delta Tuning Methods](#3), and for advanced integration with other frameworks, see [Integration with Other Frameworks](#5).

## Installation

Before getting started with OpenDelta, you need to install the package. There are several ways to install OpenDelta:

```bash
# Install the latest pip version (stable)
pip install opendelta

# Install the latest development version
pip install git+https://github.com/thunlp/OpenDelta.git

# Build from source
git clone git@github.com:thunlp/OpenDelta.git
cd OpenDelta
python setup.py install  # or use 'develop' for development
```

Sources: [docs/source/notes/installation.md:9-31]()

## Basic Workflow

The fundamental workflow of OpenDelta involves applying delta tuning methods to a pre-trained model, training only the delta parameters, and saving the fine-tuned delta model.

### Diagram: OpenDelta Basic Workflow

```mermaid
flowchart TD
    A["Load Pre-trained Model"] --> B["Create Delta Model"]
    B --> C["Freeze Non-Delta Parameters"]
    C --> D["Train Model (only delta parameters update)"]
    D --> E["Save Fine-tuned Delta Model"]
    E --> F["Load Fine-tuned Delta Model (when needed)"]
    F --> G["Use for Inference"]
```

Sources: [docs/source/notes/quickstart.md:1-27]()

### Code Example

Here's a basic example that illustrates converting a full-model fine-tuning script to a delta tuning approach:

```python
# Load pre-trained model
from transformers import AutoModelForSequenceClassification
model = AutoModelForSequenceClassification.from_pretrained("bert-large-cased")

# Create delta model and freeze non-delta parameters
from opendelta import AdapterModel
delta_model = AdapterModel(model)
delta_model.freeze_module(exclude=["deltas", "classifier"])  # Leave delta modules and classification head tunable

# Training (unchanged from full model fine-tuning)
training_dataloader = get_dataloader()
optimizer, loss_function = get_optimizer_loss_function()
for batch in training_dataloader:
    optimizer.zero_grad()
    targets = batch.pop('labels')
    outputs = model(**batch).logits
    loss = loss_function(outputs, targets)
    loss.backward()
    optimizer.step()

# Save the fine-tuned delta model (instead of full model)
delta_model.save_finetuned("finetuned_bert")
```

The most important changes when converting to delta tuning are:
1. Creating a delta model wrapper around the pre-trained model
2. Freezing non-delta parameters
3. Using `save_finetuned()` instead of saving the full model state

Sources: [docs/source/notes/quickstart.md:5-27]()

## Supported Models

OpenDelta supports various pre-trained models in their default configurations:

| Model Family | Support Status |
|--------------|----------------|
| BERT         | ✅             |
| RoBERTa      | ✅             |
| DeBERTa-v2   | ✅             |
| GPT2         | ✅             |
| OPT          | ✅             |
| T5           | ✅             |

For models not listed above, you may need to use the more detailed module addressing features described in [Name-based Module Addressing](#2.3).

Sources: [docs/source/notes/quickstart.md:29-37]()

## Delta Model Types

OpenDelta implements multiple parameter-efficient fine-tuning methods. The following diagram shows the inheritance hierarchy of delta models:

### Diagram: Delta Model Class Hierarchy

```mermaid
classDiagram
    class DeltaBase {
        +backbone_model
        +modified_modules
        +freeze_module()
        +save_finetuned()
    }
    
    DeltaBase <|-- LoraModel
    DeltaBase <|-- AdapterModel
    DeltaBase <|-- PrefixModel
    DeltaBase <|-- BitFitModel
    DeltaBase <|-- SoftPromptModel
    DeltaBase <|-- CompacterModel
    DeltaBase <|-- LowRankAdapterModel
    DeltaBase <|-- ParallelAdapterModel
```

To use a specific delta tuning method, simply import the corresponding model class from `opendelta` and instantiate it with your backbone model:

```python
from opendelta import LoraModel  # Or any other delta model type
delta_model = LoraModel(backbone_model=model)
```

Sources: [docs/source/notes/examples.md:3-14]()

## Name-based Module Addressing

One of the key features of OpenDelta is its ability to target specific modules within the backbone model using name-based addressing. This allows precise control over which parts of the model are modified.

### Diagram: Name-based Module Addressing

```mermaid
graph TD
    A["backbone_model"] --> B["Name-based Module Addressing"]
    B --> C["Target Modules Selection"]
    C --> D1["module1: bert.encoder.layer.0.attention.output.dense"]
    C --> D2["module2: bert.encoder.layer.1.attention.output.dense"]
    C --> D3["module3: bert.encoder.layer.2.attention.output.dense"]
    
    D1 & D2 & D3 --> E["Apply Delta Method"]
    E --> F["Modified Backbone Model"]
```

Sources: [docs/source/notes/keyfeature.md:19-20](), [opendelta/utils/name_based_addressing.py:1-46]()

### Regular Expression Module Selection

For more flexible selection of modules, you can use regular expressions by prefixing the pattern with `[r]`:

```python
from opendelta import LoraModel
delta_model = LoraModel(
    backbone_model=model, 
    modified_modules=['[r](\d)+\.output.dense', 'attention.output.dense']
)
```

This example selects all modules that match the regular expression `(\d)+\.output.dense` as well as any modules with the exact name `attention.output.dense`.

Sources: [examples/tutorial/0_regex.py:9-14](), [opendelta/utils/name_based_addressing.py:31-44]()

## Delta Operations

OpenDelta uses three basic operations to modify the backbone model:

### Diagram: Basic Delta Operations

```mermaid
graph TD
    A["Delta Operations"] --> B1["1. Unfreeze Parameters"]
    A --> B2["2. Replace Module"]
    A --> B3["3. Insert Module"]
    
    B1 --> C1["Used by: BitFit"]
    B2 --> C2["Used by: LoRA"]
    B3 --> C31["Sequential Insertion"]
    B3 --> C32["Parallel Insertion"]
    
    C31 --> D1["Used by: Most Adapter variants"]
    C32 --> D2["Used by: Parallel Adapter"]
```

1. **Unfreeze Parameters**: Some delta models selectively unfreeze specific parameters while keeping others frozen (e.g., BitFit only unfreezes bias terms).

2. **Replace Module**: Some delta models replace a part of the model with a delta module (e.g., LoRA replaces weight matrices with low-rank versions).

3. **Insert Module**: Many delta models insert new layers:
   - Sequential insertion: Add a new layer after/before the original layer (most adapters)
   - Parallel insertion: Add a new layer that operates in parallel to the original layer (parallel adapters)

Sources: [docs/source/notes/keyfeature.md:21-47]()

## Visualizing Model Modifications

You can visualize the structure of the backbone model before and after applying delta modifications:

```python
from bigmodelvis import Visualization
print("before modify")
Visualization(model).structure_graph()

# Create delta model
from opendelta import LoraModel
delta_model = LoraModel(backbone_model=model)

print("after modify")
delta_model.log()  # Visualize the backbone after modification
```

This visualization helps you understand which parts of the model have been modified by the delta tuning method.

Sources: [examples/tutorial/0_regex.py:5-15]()

## Saving and Loading Fine-tuned Models

After fine-tuning, you can save the delta model using the `save_finetuned` method:

```python
delta_model.save_finetuned("finetuned_model_path")
```

To load a previously fine-tuned delta model:

```python
from transformers import AutoModelForSequenceClassification
from opendelta import AutoDeltaModel

# Load the backbone model
model = AutoModelForSequenceClassification.from_pretrained("bert-large-cased")

# Load and apply the delta model
delta_model = AutoDeltaModel.from_finetuned("finetuned_model_path", model)
```

This approach allows you to share and reuse the parameter-efficient delta models rather than full fine-tuned models.

Sources: [docs/source/notes/quickstart.md:25-27]()

## Integration with Other Frameworks

OpenDelta can be integrated with other frameworks for additional functionality:

### BMTrain for Distributed Training

For training large models in a distributed manner, OpenDelta integrates with BMTrain:

```python
# Enable BMTrain backend
from opendelta import AdapterModel
delta_model = AdapterModel(model, backend='bmt')
```

Currently, LoraModel, AdapterModel, CompacterModel, ParallelAdapterModel, and LowRankAdapterModel fully support distributed training with BMTrain.

Sources: [docs/source/notes/withbmtrain.md:1-12]()

### OpenPrompt Integration

For prompt-based learning, OpenDelta can be integrated with OpenPrompt:

```python
# Install OpenPrompt first
# pip install openprompt
```

See [OpenPrompt Integration](#5.2) for more details.

Sources: [examples/tutorial/README.md:9-16]()

## Common Structure Mapping

When working with different pre-trained models that have similar Transformer structures but different naming conventions, OpenDelta provides common structure mapping to harmonize the addressing:

```python
# This is handled automatically for supported models
```

See [CommonStructureMap](#2.4) for more detailed information on this feature.

Sources: [docs/source/notes/unifyname.md:1-18]()

---

# Page: Text Classification Examples

# Text Classification Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/examples_prompt/backbones/bert.py](examples/examples_prompt/backbones/bert.py)
- [examples/examples_prompt/configs/gen.py](examples/examples_prompt/configs/gen.py)
- [examples/examples_prompt/configs/gen_bert.py](examples/examples_prompt/configs/gen_bert.py)

</details>



This document provides detailed guidance on using OpenDelta for text classification tasks. It covers practical examples of parameter-efficient fine-tuning with various delta methods on text classification benchmarks. For information about prompt-based fine-tuning, see [Prompt-based Fine-tuning](#6.4).

## Introduction to Text Classification with OpenDelta

Text classification is a fundamental NLP task involving the categorization of text into predefined classes. OpenDelta enables efficient fine-tuning of pre-trained language models for text classification using parameter-efficient methods.

Key benefits of using OpenDelta for text classification:
- Significantly reduced parameter count compared to full fine-tuning
- Faster training and lower memory requirements
- Comparable performance to full fine-tuning

Sources: [examples/examples_prompt/configs/gen_bert.py:1-126]()

## Supported Text Classification Tasks

OpenDelta examples support a variety of popular text classification benchmarks:

| Task Type | Datasets |
|-----------|----------|
| Sentiment Analysis | SST-2, CoLA |
| Paraphrase Detection | MRPC, QQP |
| Natural Language Inference | MNLI, QNLI, RTE |
| Sentence Similarity | STS-B |
| Question Answering | SuperGLUE-BoolQ |
| Other SuperGLUE Tasks | CB, COPA, WiC, MultiRC, ReCoRD, WSC |

Sources: [examples/examples_prompt/configs/gen_bert.py:13-56]()

## Example Workflow

The following diagram illustrates the general workflow for text classification with OpenDelta:

```mermaid
flowchart TD
    A["Load Pre-trained Model"] --> B["Apply Delta Modification"]
    B --> C["Freeze Backbone Parameters"]
    C --> D["Train on Classification Data"]
    D --> E["Evaluate on Test Set"]
    E --> F["Save Delta Model"]
    
    subgraph "Delta Methods"
        G["Prefix Tuning"]
        H["Soft Prompt"]
        I["LoRA"]
        J["Adapter"]
    end
    
    G & H & I & J --> B
```

Sources: [examples/examples_prompt/configs/gen_bert.py:58-77](), [examples/examples_prompt/backbones/bert.py:75-100]()

## Component Architecture for Text Classification

The following diagram shows the relationship between the main components involved in text classification with OpenDelta:

```mermaid
classDiagram
    class AutoModelForMaskedLM {
        +forward()
        +resize_token_embeddings()
    }
    
    class DeltaModel {
        +backbone_model
        +add_delta_to_backbone()
        +freeze_module()
    }
    
    class CustomTrainer {
        +compute_loss()
        +compute_metrics()
    }
    
    class DataCollator {
        +torch_call()
    }
    
    class Preprocessor {
        +preprocess_function()
    }
    
    class Verbalizer {
        +process_logits()
    }
    
    class Template {
        +wrap_one_example()
    }
    
    AutoModelForMaskedLM <-- DeltaModel : modifies
    DeltaModel --> CustomTrainer : used by
    Preprocessor --> CustomTrainer : feeds data to
    DataCollator --> CustomTrainer : batches data for
    Verbalizer --> CustomTrainer : interprets outputs
    Template --> Preprocessor : formats inputs
```

Sources: [examples/examples_prompt/backbones/bert.py:12-140]()

## Setting Up a Text Classification Example

### 1. Configuration Setup

OpenDelta examples use configuration files that specify the task, model, and delta method. The example below shows how to configure BERT with prefix tuning for classification tasks:

```mermaid
flowchart LR
    A["Base Configuration"] --> B["Task-specific Parameters"]
    B --> C["Delta Method Configuration"]
    C --> D["Final Configuration JSON"]
    
    subgraph "Configuration Components"
        E["Model paths"]
        F["Task names"]
        G["Training hyperparameters"]
        H["Delta type & settings"]
    end
    
    E & F & G --> A
    H --> C
```

Sources: [examples/examples_prompt/configs/gen_bert.py:13-57](), [examples/examples_prompt/configs/gen_bert.py:58-84]()

Example configuration for prefix tuning with BERT:

| Parameter | Value | Description |
|-----------|-------|-------------|
| delta_type | "prefix" | Specifies prefix tuning method |
| learning_rate | 3e-4 | Learning rate for training |
| unfrozen_modules | ["deltas"] | Only delta parameters are trainable |
| output_dir | "outputs/prefix/bert-base-cased/" | Directory for saving outputs |

Sources: [examples/examples_prompt/configs/gen_bert.py:58-67]()

### 2. Model and Tokenizer Initialization

```mermaid
sequenceDiagram
    participant User
    participant AutoConfig
    participant AutoTokenizer
    participant AutoModelForMaskedLM
    participant DeltaModel
    
    User->>AutoConfig: from_pretrained()
    User->>AutoTokenizer: from_pretrained()
    User->>AutoModelForMaskedLM: from_pretrained()
    AutoModelForMaskedLM->>AutoModelForMaskedLM: resize_token_embeddings()
    User->>DeltaModel: from_pretrained(backbone_model)
    DeltaModel->>DeltaModel: add_delta_to_backbone()
    DeltaModel->>DeltaModel: freeze_module()
```

Sources: [examples/examples_prompt/backbones/bert.py:75-100]()

The `get_backbone` function handles the initialization of the model and tokenizer:

```python
# Load configuration, tokenizer, and model
config, tokenizer, model = get_backbone(model_args)
```

Sources: [examples/examples_prompt/backbones/bert.py:75-100]()

### 3. Data Processing and Training

The example code sets up a custom trainer that handles the specialized logit processing needed for text classification with delta tuning:

```mermaid
flowchart TD
    A["Input Example"] --> B["Template Processing"]
    B --> C["Tokenization"]
    C --> D["Forward Pass"]
    D --> E["Logit Processing"]
    E --> F["Loss Computation"]
    
    subgraph "Custom Trainer Components"
        G["compute_loss()"]
        H["compute_metrics()"]
    end
    
    G --> F
    F --> H
```

Sources: [examples/examples_prompt/backbones/bert.py:15-27](), [examples/examples_prompt/backbones/bert.py:102-140]()

## Example Delta Methods for Text Classification

OpenDelta supports various delta tuning methods for text classification. Here are examples included in the codebase:

### Prefix Tuning

Prefix tuning adds trainable vectors to the beginning of the attention layers. Configuration example:

```python
AllConfigs['prefix_bert-base-cased'] = {
    "delta_type": "prefix",
    "learning_rate": 3e-4,
    "unfrozen_modules": ["deltas"],
    "output_dir": "outputs/prefix/bert-base-cased/"
}
```

Sources: [examples/examples_prompt/configs/gen_bert.py:59-67]()

### Soft Prompt Tuning

Soft prompt tuning adds trainable tokens to the input. Configuration example:

```python
AllConfigs['soft_prompt_bert-base-cased'] = {
    "delta_type": "soft_prompt",
    "learning_rate": 3e-4,
    "unfrozen_modules": ["deltas"],
    "output_dir": "outputs/soft_prompt/bert-base-cased/"
}
```

Sources: [examples/examples_prompt/configs/gen_bert.py:69-77]()

## Training and Evaluation Process

```mermaid
flowchart TD
    A["Dataset Loading"] --> B["Data Preprocessing"]
    B --> C["Model Training"]
    C --> D["Evaluation"]
    D --> E["Save Delta Model"]
    
    subgraph "Training Configuration"
        F["Max epochs"]
        G["Batch size"]
        H["Evaluation strategy"]
        I["Learning rate"]
    end
    
    subgraph "Evaluation Metrics"
        J["Task-specific metrics"]
        K["Average metrics"]
    end
    
    F & G & H & I --> C
    J & K --> D
```

Sources: [examples/examples_prompt/backbones/bert.py:29-46](), [examples/examples_prompt/configs/gen_bert.py:13-56]()

The training and evaluation process utilizes a custom `Trainer` class that computes task-specific metrics:

```python
def _compute_metrics(self, eval_preds):
    preds, labels = eval_preds.predictions, eval_preds.label_ids
    preds = np.argmax(preds, axis=-1)
    
    result = {}
    average_metrics = []
    for metric in self.eval_task.metric:
        metric_item = metric(preds, labels)
        result.update(metric_item)
        average_metrics.extend(list(metric_item.values()))
    
    average_metric = sum(average_metrics)/len(average_metrics)
    result.update({"average_metrics": average_metric})
    return result
```

Sources: [examples/examples_prompt/backbones/bert.py:123-140]()

## Running Text Classification Examples

To run a text classification example with OpenDelta:

1. Generate the configuration file:
```bash
python configs/gen_bert.py --job prefix_bert-base-cased
```

2. Run the training script with the generated configuration:
```bash
python run.py --config configs/prefix_bert-base-cased/sst2.json
```

Sources: [examples/examples_prompt/configs/gen_bert.py:86-122](), [examples/examples_prompt/configs/gen.py:8-48]()

## Integration with OpenPrompt

The examples integrate with OpenPrompt for template-based classification:

```mermaid
flowchart LR
    A["InputExample"] --> B["ManualTemplate"]
    B --> C["TokenizerWrapper"]
    C --> D["Model Input"]
    D --> E["Model Output"]
    E --> F["ManualVerbalizer"]
    F --> G["Class Prediction"]
    
    subgraph "OpenPrompt Components"
        B
        C
        F
    end
```

Sources: [examples/examples_prompt/backbones/bert.py:56-64]()

The integration uses the following components:
- `ManualTemplate`: Defines the template for wrapping examples
- `ManualVerbalizer`: Maps model outputs to class labels
- `TokenizerWrapper`: Handles tokenization with templates

Sources: [examples/examples_prompt/backbones/bert.py:56-64]()

## Common Configurations for Benchmarks

The example code includes configurations for common text classification benchmarks:

| Dataset | Epochs | Batch Size | Sequence Length | Learning Rate |
|---------|--------|------------|-----------------|---------------|
| SST-2   | 3      | 32         | 128             | 3e-4          |
| MRPC    | 20     | 32         | 128             | 3e-4          |
| CoLA    | 20     | 32         | 128             | 3e-4          |
| QNLI    | 3      | 32         | 128             | 3e-4          |
| RTE     | 20     | 32         | 128             | 3e-4          |
| MNLI    | 3      | 32         | 128             | 3e-4          |

Sources: [examples/examples_prompt/configs/gen_bert.py:13-57]()

## Conclusion

This documentation has shown how to use OpenDelta for text classification tasks, covering the configuration, training, and evaluation processes. The examples demonstrate how parameter-efficient methods like prefix tuning and soft prompt tuning can be applied to BERT models for various text classification benchmarks.

For more advanced techniques, you may want to explore other delta methods like LoRA, Adapter, and BitFit, which are also supported by OpenDelta. For information about prompt-based fine-tuning specifically, see [Prompt-based Fine-tuning](#6.4).

---

# Page: Prompt-based Fine-tuning

# Prompt-based Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/examples_prompt/metrics/metrics.py](examples/examples_prompt/metrics/metrics.py)
- [examples/examples_prompt/src/run.py](examples/examples_prompt/src/run.py)
- [examples/examples_prompt/src/test.py](examples/examples_prompt/src/test.py)
- [examples/examples_prompt/utils/args.py](examples/examples_prompt/utils/args.py)
- [examples/tutorial/0_interactive.py](examples/tutorial/0_interactive.py)
- [opendelta/utils/delta_center.py](opendelta/utils/delta_center.py)
- [opendelta/utils/interactive/web.py](opendelta/utils/interactive/web.py)

</details>



## Purpose and Scope

This document describes how to use OpenDelta for prompt-based fine-tuning of pre-trained language models. Prompt-based fine-tuning casts downstream tasks like classification into masked token prediction problems using natural language templates, enabling more efficient knowledge transfer from pre-trained models while using parameter-efficient delta tuning methods. 

This page focuses specifically on the integration between OpenDelta's parameter-efficient tuning methods and prompt-based learning approaches. For general information about delta tuning methods, see [Delta Tuning Methods](#3).

Sources: [examples/examples_prompt/src/run.py:15-25]()

## Overview of Prompt-based Fine-tuning in OpenDelta

Prompt-based fine-tuning in OpenDelta combines two powerful approaches:

1. **Parameter-efficient delta tuning**: Only a small subset of model parameters are modified or added during fine-tuning
2. **Prompt-based learning**: Tasks are reformulated as cloze-style completion tasks using natural language templates

This combination allows for efficient adaptation of large pre-trained models to specific tasks while leveraging the knowledge already encoded in these models.

```mermaid
flowchart TD
    A["Pre-trained Model"] --> B["Apply Delta Method"]
    B --> C["Backbone Model with Delta Modules"]
    C --> D["Freeze Backbone Parameters"]
    
    E["Task Dataset"] --> F["Convert to Prompt Format"]
    F --> G["Template & Verbalizer"]
    
    D --> H["Fine-tune"]
    G --> H
    
    H --> I["Fine-tuned Delta Model"]
    I --> J["Save & Share Delta Parameters"]
    
    subgraph "Delta Tuning Methods"
        K["LoRA"] 
        L["Adapter"]
        M["Prefix Tuning"]
        N["BitFit"]
        O["Soft Prompt"]
    end
    
    subgraph "Supported Backbones"
        P["BERT/RoBERTA"]
        Q["T5"]
        R["BART"]
        S["BigBird"]
        T["CLIP"]
        U["OPT/GPT"]
    end
```

Sources: [examples/examples_prompt/src/run.py:124-153](), [examples/examples_prompt/src/run.py:169-176]()

## Workflow Components

### 1. Backbone Model Selection

OpenDelta supports multiple backbone architectures for prompt-based fine-tuning. The workflow automatically detects the backbone model type and imports the appropriate modules.

```mermaid
flowchart LR
    A["Model Name"] --> B{"Backbone Type?"}
    
    B -->|"t5/long-t5"| C["T5 Backbone"]
    B -->|"blenderbot"| D["Blenderbot Backbone"]
    B -->|"bert/roberta/albert/xlm-roberta/deberta"| E["BERT Family Backbone"]
    B -->|"beit"| F["BEiT Backbone"]
    B -->|"bart"| G["BART Backbone"]
    B -->|"bigbird"| H["BigBird Backbone"]
    B -->|"clip"| I["CLIP Backbone"]
    B -->|"opt/gpt"| J["OPT/GPT Backbone"]
    
    C & D & E & F & G & H & I & J --> K["Import appropriate modules:
    - get_backbone
    - preprocess_function
    - mask_token_func
    - get_remove_columns
    - get_prompts
    - Trainer
    - DataCollator"]
```

Sources: [examples/examples_prompt/src/run.py:124-153]()

### 2. Delta Module Application

After loading the backbone model, you apply a delta tuning method to modify only specific parts of the model.

```mermaid
sequenceDiagram
    participant User
    participant Model as BackboneModel
    participant Delta as AutoDeltaModel
    
    User->>Model: Load pre-trained model
    User->>Delta: Apply delta method
    Note over Delta: Create delta_config from delta_args
    Delta->>Model: Modify selected modules
    Delta->>Model: Freeze backbone parameters
    Note over Model: Only delta parameters trainable
    
    User->>Model: Visualize model structure
```

Sources: [examples/examples_prompt/src/run.py:159-176]()

### 3. Prompt-based Task Formatting

The system converts downstream tasks into prompt-based prediction tasks using templates and verbalizers.

| Component | Description |
|-----------|-------------|
| Template | Converts task inputs into natural language prompts with masked tokens |
| Verbalizer | Maps model output vocabulary to task labels |
| Tokenizer Wrapper | Handles special tokenization requirements for prompt-based learning |

Sources: [examples/examples_prompt/src/run.py:210-225]()

### 4. Training and Evaluation

The system trains only the delta parameters while keeping the backbone model frozen.

```mermaid
flowchart TD
    A["Prepare datasets"] --> B["Initialize Trainer with:
    - Model with delta modifications
    - Verbalizer for label mapping
    - Task-specific templates
    - Training arguments"]
    
    B --> C{"Training Phase?"}
    C -->|"do_train=True"| D["Train model"]
    D --> E["Save model and metrics"]
    
    C -->|"do_eval=True"| F["Evaluate on validation set"]
    F --> G["Log and save metrics"]
    
    C -->|"do_test=True"| H["Test on test set"]
    H --> I["Log and save metrics"]
    
    E & G & I --> J["Save results to JSON"]
```

Sources: [examples/examples_prompt/src/run.py:234-347]()

## Delta Methods for Prompt-based Fine-tuning

OpenDelta supports various delta tuning methods that can be used with prompt-based fine-tuning:

| Delta Method | Description | Configuration Class |
|--------------|-------------|---------------------|
| LoRA | Low-rank adaptation of weight matrices | LoRAArguments |
| Adapter | Adds bottleneck adapter modules | AdapterArguments |
| Prefix Tuning | Adds trainable prefix vectors | PrefixArguments |
| BitFit | Only trains bias terms | BitFitArguments |
| Soft Prompt | Adds trainable virtual tokens | SoftPromptArguments |
| Compacter | Parameter-efficient adapter variant | CompacterArguments |
| Low-Rank Adapter | Combination of low-rank adaptation and adapters | LowRankAdapterArguments |

Sources: [examples/examples_prompt/utils/args.py:269-296]()

## Interactive Modification

OpenDelta provides an interactive visualization tool to help select which modules to modify with delta methods.

```mermaid
flowchart TD
    A["Load backbone model"] --> B["Call interactive() function"]
    B --> C["Web interface opens in browser"]
    C --> D["Visualize model structure as tree"]
    D --> E["Select modules to modify"]
    E --> F["Return selected module names"]
    F --> G["Apply delta method to selected modules"]
```

Sources: [opendelta/utils/interactive/web.py:113-127](), [examples/tutorial/0_interactive.py:12-13]()

## Example: Running Prompt-based Fine-tuning

Below is the typical workflow for prompt-based fine-tuning using OpenDelta:

1. **Define arguments**: Create a JSON configuration file or use command-line arguments to specify:
   - Model arguments (backbone model, tokenizer)
   - Data arguments (task name, preprocessing)
   - Training arguments (batch size, learning rate, etc.)
   - Delta arguments (delta type, modified modules)

2. **Run the training script**:
   ```
   python examples/examples_prompt/src/run.py config.json
   ```

3. **Save and share the fine-tuned delta model**:
   - The delta model can be saved locally
   - Optionally pushed to Delta Center for sharing

Sources: [examples/examples_prompt/src/run.py:67-76](), [examples/examples_prompt/src/run.py:332-341]()

## Integration with Delta Center

After fine-tuning, you can save and share your delta model through the Delta Center integration.

```mermaid
flowchart LR
    A["Fine-tuned Delta Model"] --> B["save_finetuned() Method"]
    B --> C["Local Storage (finetuned_delta_path)"]
    B -->|"push_to_dc=True"| D["Delta Center"]
    
    E["Metadata:
    - Test performance
    - Model args
    - Data args
    - Training args
    - Delta args"] --> B
    
    F["Tags"] --> B
    
    G["Test Results"] --> B
```

The saved delta model can later be loaded and applied to the same backbone model architecture for inference or further fine-tuning.

Sources: [examples/examples_prompt/src/run.py:332-341](), [opendelta/utils/delta_center.py:5-9]()

## Testing Fine-tuned Models

To test a previously fine-tuned prompt-based delta model:

1. Load the same backbone model
2. Load the fine-tuned delta model from local storage or Delta Center
3. Apply the delta model to the backbone
4. Run evaluation on a test dataset

Sources: [examples/examples_prompt/src/test.py:154-164](), [examples/examples_prompt/src/test.py:299-307]()

## Metrics for Evaluation

OpenDelta provides various metrics for evaluating prompt-based fine-tuned models:

| Metric | Description |
|--------|-------------|
| Accuracy | Percentage of correct predictions |
| F1 Score | Harmonic mean of precision and recall |
| Perplexity | Measurement of how well a model predicts text |
| Pearson/Spearman | Correlation coefficients for regression tasks |
| Matthews Correlation | Balanced measure for binary classification |

Sources: [examples/examples_prompt/metrics/metrics.py:14-168]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/unittest/must_try.py](examples/unittest/must_try.py)
- [examples/unittest/test_accelerate.py](examples/unittest/test_accelerate.py)
- [examples/unittest/test_half_precision.py](examples/unittest/test_half_precision.py)
- [examples/unittest/test_main.py](examples/unittest/test_main.py)
- [examples/unittest/user_defined.py](examples/unittest/user_defined.py)

</details>



This page covers advanced usage patterns and techniques for the OpenDelta framework. We explore sophisticated use cases that go beyond basic delta tuning, including custom model handling, advanced configurations, and development workflows. For basic usage of OpenDelta, please refer to [Basic Usage](#6.1).

## Working with Custom and Nested Models

OpenDelta supports working with custom model architectures and nested models, which is particularly useful when you have complex model structures or when integrating with existing codebases.

### Custom Model Architectures

When working with custom model architectures that contain pre-trained language models, you can still apply delta tuning methods by properly addressing the modules to be modified.

```mermaid
classDiagram
    class WrappedModel {
        +inner
        +forward()
    }

    class NestedModel {
        +inner
        +forward()
    }

    class BackboneModel {
        +encoder
        +decoder
        +forward()
    }

    WrappedModel --> NestedModel : contains
    NestedModel --> BackboneModel : contains
    
    class AutoDeltaModel {
        +from_config()
        +freeze_module()
        +log()
    }

    AutoDeltaModel --> WrappedModel : modifies
```

**Example**: Creating and using a wrapped model with OpenDelta:

1. Define a custom wrapper around your pre-trained model
2. Apply delta tuning methods to the wrapped model
3. Configure modified modules path to reach through the nested structure

The example below demonstrates a doubly-nested model structure with LoRA applied to it:

```python
class WrappedModel(nn.Module):
  def __init__(self, inner_model):
    super().__init__()
    self.inner = inner_model
  def forward(self, *args, **kwargs):
    return self.inner(*args, **kwargs)

wrapped_model = WrappedModel(WrappedModel(t5))

delta_config = AutoDeltaConfig.from_dict({"delta_type":"lora"})
delta = AutoDeltaModel.from_config(delta_config, backbone_model=wrapped_model)
```

OpenDelta intelligently traverses the model structure to locate and modify the appropriate modules.

Sources: [examples/unittest/must_try.py:44-64]()

### Working with Multiple Models

You can apply delta tuning to architectures that contain multiple pre-trained models. This is useful for ensemble models or models that use multiple encoders/decoders.

```mermaid
flowchart LR
    subgraph "Multiple Model Structure"
        A["MyModel"] --> B["model_a"]
        A --> C["model_b"]
        
        B --> D["encoder_a"]
        B --> E["decoder_a"]
        
        C --> F["encoder_b"]
        C --> G["decoder_b"]
        
        H["AutoDeltaModel"] --> A
    end
```

The test code demonstrates applying delta tuning to a custom model that contains two backbone models:

```python
class Mymodel(nn.Module):
    def __init__(self, a, b):
        super().__init__()
        self.a = a
        self.b = b

model = Mymodel(model1, model2)
delta_config = AutoDeltaConfig.from_dict(delta_config_dict)
delta_model = AutoDeltaModel.from_config(delta_config, backbone_model=model)
```

OpenDelta can properly handle these complex structures for both training and saving/loading operations.

Sources: [examples/unittest/user_defined.py:62-88]()

## Advanced Delta Configuration

OpenDelta provides flexible options for configuring delta models beyond the defaults.

### Targeted Module Modification

You can precisely target specific modules to apply delta tuning, instead of using the default module selection. This is useful for:

1. Fine-grained control over which parts of the model are modified
2. Reducing the number of trainable parameters 
3. Targeting performance bottlenecks

```mermaid
flowchart TD
    A["AutoDeltaConfig"] --> B["'modified_modules' specification"]
    
    B --> C["Regex module selection"]
    B --> D["Layer number targeting"]
    B --> E["Module type targeting"]
    
    C --> F["[r]decoder.*DenseReluDense"]
    D --> G["decoder.*(20|21|22|23)"]
    E --> H["*.attention.*"]
    
    I["Delta Parameters"] --> J["hyperparameters"]
    J --> K["lora_r: rank size"]
    J --> L["bottleneck_dim: adapter size"]
    J --> M["delta_type: method selection"]
```

**Example**: Targeting specific decoder layers with a custom LoRA rank:

```python
delta_config = AutoDeltaConfig.from_dict({
    "delta_type": "lora", 
    "modified_modules": ["[r]decoder.*((20)|(21)|(22)|(23)).*DenseReluDense\\.wi"], 
    "lora_r": 5
})
delta = AutoDeltaModel.from_config(delta_config, backbone_model=model)
```

This configuration applies LoRA only to the feed-forward networks in the last four layers of the decoder, with a rank of 5.

Sources: [examples/unittest/must_try.py:66-71]()

### Method-Specific Configuration Options

Each delta tuning method has specific configuration parameters that can be adjusted:

| Delta Method | Key Parameters | Description |
|--------------|----------------|-------------|
| LoRA | `lora_r`, `lora_alpha` | Rank and scaling factor for low-rank matrices |
| Adapter | `bottleneck_dim`, `adapter_design` | Size of bottleneck and adapter architecture |
| Prefix | `prefix_length`, `prefix_dropout` | Length of prefix and dropout rate |
| BitFit | `modified_modules` | Which bias parameters to train |
| Soft Prompt | `soft_prompt_length` | Number of soft tokens to add |
| Compacter | `low_rank_w`, `low_rank_rank` | Parameters for hypercomplex multiplication |

By adjusting these parameters, you can control the trade-off between model performance and parameter efficiency.

Sources: [examples/unittest/user_defined.py:16-43]()

## Development and Testing Patterns

OpenDelta includes utilities to support development and testing of delta models.

### Unit Testing Framework

The OpenDelta unit testing framework allows you to systematically test delta models with different configurations and model architectures.

```mermaid
flowchart TD
    A["UnitTest Class"] --> B["Test Cases"]
    A --> C["Delta Configurations"]
    
    B --> D["unitTest0: Basic Visualization"]
    B --> E["unitTest1: Save/Load Testing"]
    
    C --> F["lora_config"]
    C --> G["bitfit_config"]
    C --> H["adapter_config"]
    C --> I["Other configs..."]
    
    J["Test Runner"] --> A
    J --> K["Model Initialization"]
    K --> L["AutoModel.from_pretrained()"]
```

The unit testing framework provides:

1. A structured way to test different delta configurations
2. Visualization of model structure before and after delta application
3. Testing of save/load functionality
4. Testing with custom model architectures

You can extend the existing test cases or add new ones to test specific aspects of your delta implementation.

Sources: [examples/unittest/user_defined.py:12-102]()

### Optimizer Inspection

When developing with OpenDelta, it's often crucial to verify that only the delta parameters are being optimized. OpenDelta provides utilities to inspect the optimizer state:

```python
from opendelta.utils.inspect import inspect_optimizer_statistics
optimizer = AdamW(model.parameters(), lr=3e-3)
inspect_optimizer_statistics(optimizer)
```

This function outputs statistics about the optimized parameters, allowing you to verify:
- Total number of parameters being optimized
- Percentage of parameters being optimized relative to the full model
- Distribution of parameters across different modules

Sources: [examples/unittest/must_try.py:74-80]()

## Visualization and Inspection Tools

OpenDelta provides tools for visualizing and inspecting models, which is particularly useful for debugging and understanding model structure.

### Structure Graph Visualization

The `Visualization` class generates graphical representations of model structures before and after applying delta tuning methods.

```mermaid
flowchart TD
    A["Visualization Class"] --> B["structure_graph()"]
    B --> C["Model Structure Visualization"]
    
    D["Before Delta Application"] --> E["Full Model Graph"] 
    F["After Delta Application"] --> G["Model Graph with Delta Modules"]
    
    H["Delta.log()"] --> I["Text-based Module Structure Log"]
```

**Example usage:**
```python
from opendelta import Visualization
# Visualize before modification
Visualization(model).structure_graph()
# Apply delta model
delta_model = AutoDeltaModel.from_config(delta_config, backbone_model=model)
# Visualize after modification
Visualization(model).structure_graph()
# Alternative text-based logging
delta_model.log()
```

This visualization helps you understand:
1. How the model structure changes after applying delta tuning
2. Where the delta modules are inserted in the model
3. The hierarchical structure of complex models

Sources: [examples/unittest/user_defined.py:49-61](), [examples/unittest/must_try.py:18](), [examples/unittest/must_try.py:69-71]()

## Performance Optimization

While applying delta tuning methods already improves efficiency by reducing the number of trainable parameters, OpenDelta supports additional performance optimization techniques.

### Accelerator Integration

OpenDelta can be integrated with acceleration frameworks like Accelerate for distributed training and HuggingFace's TrainingArguments for optimized training loops.

Typical integration points include:
- Initializing accelerator before creating delta models
- Using accelerator's device placement
- Properly preparing models for various distributed training setups

Sources: [examples/unittest/test_accelerate.py]()

### Half-Precision Training

Delta tuning can be combined with half-precision training (FP16/BF16) to further reduce memory usage and improve training speed.

Key considerations for half-precision training with delta models:
- Converting delta models to half-precision
- Handling precision-sensitive operations
- Balancing performance and numerical stability

Sources: [examples/unittest/test_half_precision.py]()

## Conclusion

Advanced usage of OpenDelta enables sophisticated model adaptation scenarios beyond basic delta tuning. By combining custom model architectures, targeted module modification, and performance optimization techniques, you can develop highly efficient solutions for specific use cases.

For more detailed information on visualization and inspection capabilities, refer to [Visualization & Inspection](#7.1). For more in-depth information about development practices and testing, see [Unit Testing & Development](#7.2).

---

# Page: Unit Testing & Development

# Unit Testing & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/unittest/must_try.py](examples/unittest/must_try.py)
- [examples/unittest/test_accelerate.py](examples/unittest/test_accelerate.py)
- [examples/unittest/test_half_precision.py](examples/unittest/test_half_precision.py)
- [examples/unittest/test_main.py](examples/unittest/test_main.py)
- [examples/unittest/user_defined.py](examples/unittest/user_defined.py)

</details>



This document provides guidelines and resources for unit testing and development within the OpenDelta framework. It covers the unit testing framework, how to create and run tests, and best practices for development.

For information about visualizing models, see [Visualization & Inspection](#7.1).

## 1. Unit Testing Framework

OpenDelta provides a structured unit testing framework to ensure the reliability and correctness of delta tuning methods. The framework allows testing different delta models with various configurations and scenarios.

### 1.1 Unit Test Structure

OpenDelta's unit testing is built around the `UnitTest` class, which provides:
- Pre-defined configurations for different delta methods
- Test methods for various validation scenarios
- Helper functions for test setup and execution

```mermaid
classDiagram
    class UnitTest {
        +models: List[Model]
        +Configs: Dict[int, Dict]
        +get_delta_config(config_id): Dict
        +unitTest0(delta_config_dict): void
        +unitTest1(delta_config_dict): void
        +unit_test(test_id, config_id): void
    }
    
    class UnitTestArguments {
        +config_id: int
        +test_id: int
        +model_name_or_path: str
    }
    
    UnitTest ..> UnitTestArguments: "uses for test execution"
```

Sources: [examples/unittest/user_defined.py:12-103]()

### 1.2 Available Delta Configurations

The unit testing framework includes pre-defined configurations for testing all supported delta methods:

| Config ID | Delta Type | Description |
|-----------|------------|-------------|
| 0 | LoRA | Low-Rank Adaptation |
| 1 | BitFit | Bias-term Fine Tuning |
| 2 | Adapter | Adapter Layers |
| 3 | Compacter | Parameter-Efficient Transformers |
| 4 | Prefix | Prefix Tuning |
| 5 | Soft Prompt | Soft Prompt Tuning |
| 6 | Low Rank Adapter | Low-Rank Adapter Layers |

Sources: [examples/unittest/user_defined.py:16-43]()

## 2. Running Unit Tests

Running unit tests in OpenDelta follows a structured workflow that ensures comprehensive validation of different delta tuning methods.

### 2.1 Unit Test Workflow

```mermaid
flowchart TD
    A["1. Create Backbone Models"] --> B["2. Initialize UnitTest with Models"]
    B --> C["3. Select Configuration (LoRA, BitFit, etc.)"]
    C --> D["4. Run Specific Test Case"]
    D --> E1["unitTest0: Visualization and\nDelta Model Creation"]
    D --> E2["unitTest1: Wrapped Models,\nSave/Load, Module Freezing"]
    E1 & E2 --> F["5. Validate Results"]
```

Sources: [examples/unittest/user_defined.py:168-172]()

### 2.2 Available Test Cases

The unit testing framework includes the following test cases:

| Test ID | Function | Description |
|---------|----------|-------------|
| 0 | unitTest0 | Tests basic visualization and delta model creation |
| 1 | unitTest1 | Tests nested models, saving/loading, and module freezing |

Sources: [examples/unittest/user_defined.py:49-101]()

### 2.3 Running Tests via Command Line

Tests can be executed via command line using the provided argument parser:

```bash
python user_defined.py --config_id=0 --test_id=0 --model_name_or_path="bert-base-cased"
```

The arguments include:
- `config_id`: The delta configuration to test (0-6)
- `test_id`: The test case to run (0-1)
- `model_name_or_path`: The pre-trained model to use as the backbone

Sources: [examples/unittest/user_defined.py:106-120](), [examples/unittest/user_defined.py:125-133]()

## 3. Development Best Practices

When developing extensions or modifications to OpenDelta, it's important to follow these best practices for testing and validation.

### 3.1 Testing Different Delta Methods

Each delta method should be tested thoroughly to ensure it works as expected:

1. Test basic instantiation and application
2. Test with different configurations and parameters
3. Verify that the delta model properly modifies the backbone model
4. Confirm that only delta parameters are trainable when frozen

Sources: [examples/unittest/user_defined.py:49-60]()

### 3.2 Testing with Wrapped Models

Many real-world applications use wrapped models where pre-trained models are encapsulated in custom modules:

```python
class WrappedModel(nn.Module):
  def __init__(self, inner_model):
    super().__init__()
    self.inner = inner_model
  def forward(self, *args, **kwargs):
    return self.inner(*args, **kwargs)
```

When testing with wrapped models:
1. Verify that delta models can correctly identify and modify nested modules
2. Test saving and loading functionality with nested structures
3. Ensure freezing works correctly at all levels of the model hierarchy

Sources: [examples/unittest/user_defined.py:62-89](), [examples/unittest/must_try.py:45-52]()

### 3.3 Testing Model Persistence

Delta models need to be tested for proper saving and loading functionality:

1. Save the delta model to a temporary location
2. Load the delta model into a fresh backbone
3. Verify that the modified behavior matches the original

Testing should cover both local storage and Delta Center integration.

Sources: [examples/unittest/user_defined.py:80-88](), [examples/unittest/must_try.py:26-36]()

## 4. Advanced Testing Scenarios

### 4.1 Testing Custom Configurations

For more advanced use cases, test with custom delta configurations:

```python
delta_config = AutoDeltaConfig.from_dict({
    "delta_type": "lora", 
    "modified_modules": ["[r]decoder.*((20)|(21)|(22)|(23)).*DenseReluDense\.wi"], 
    "lora_r": 5
})
```

This tests targeting specific modules using regex patterns and custom parameter settings.

Sources: [examples/unittest/must_try.py:67-71]()

### 4.2 Testing Optimizer Integration

Test that delta models work correctly with optimizers:

1. Apply a delta model to a backbone
2. Freeze the appropriate modules
3. Initialize an optimizer with the model parameters
4. Verify that only delta parameters are being updated

The `inspect_optimizer_statistics` utility can help validate that only the intended parameters are trainable.

Sources: [examples/unittest/must_try.py:75-80]()

### 4.3 Testing with Other Libraries

To ensure compatibility with other libraries, create integration tests for:

- Accelerate for distributed training
- Half-precision inference and training
- BMTrain integration
- Other framework integrations

While the current test files for these are placeholders, they represent important areas for development testing.

Sources: [examples/unittest/test_accelerate.py:1](), [examples/unittest/test_half_precision.py:1]()

## 5. Contributing New Tests

When contributing to OpenDelta, follow these guidelines for adding new tests:

1. Add new test cases to the `UnitTest` class, following the pattern of existing tests
2. Create new configurations as needed in the `Configs` dictionary
3. Ensure tests validate both success cases and failure cases
4. Document any new test cases or configurations in comments

For extensive changes, create standalone test files following the pattern in `examples/unittest/`.

## 6. Debugging Tips

When debugging issues in delta models during development:

1. Use the visualization tools to inspect model structure before and after applying delta models
2. Add explicit logging to verify which modules are being modified
3. Compare trainable parameter counts before and after freezing
4. Test with simple backbone models first before moving to complex scenarios

The `delta.log()` method is particularly useful for visualizing which modules have been modified.

Sources: [examples/unittest/must_try.py:18](), [examples/unittest/must_try.py:58-64]()

By following these guidelines and leveraging the provided testing framework, developers can ensure robust and reliable extensions to the OpenDelta library.

---

# Page: Troubleshooting & FAQ

# Troubleshooting & FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/notes/faq.md](docs/source/notes/faq.md)
- [opendelta/delta_models/parallel_adapter.py](opendelta/delta_models/parallel_adapter.py)
- [opendelta/utils/data_parallel.py](opendelta/utils/data_parallel.py)

</details>



This page provides solutions to common issues encountered when using OpenDelta and answers frequently asked questions. For specific guidance on installation, see [Installation and Setup](#1.2), and for details on integration with other frameworks, see [Integration with Other Frameworks](#5).

## Common Error Messages and Solutions

This section outlines common error messages users may encounter when working with OpenDelta, along with their solutions.

### NotImplementedError in Prefix Tuning

```
NotImplementedError: Prefix tuning for this model is not implemented
```

**Solution**: This error occurs because Prefix Tuning requires specific implementations for different attention mechanisms in various model architectures. 

1. Check if your model is in the supported list for Prefix Tuning
2. If not, you can implement the `PrefixLayerYOURMODEL` class for your specific model
3. Alternatively, consider using a different delta tuning method like LoRA or Adapter

Sources: [docs/source/notes/faq.md:3-5]()

### Missing Model Structure Mapping

```
Available Models with default configurations are ..., Please manually add the delta models by specifying 'modified_modules' based on the visualization of your model structure
```

**Solution**: This error indicates that OpenDelta's CommonStructureMap doesn't have a mapping for your specific model architecture.

1. Use OpenDelta's visualization tools to inspect your model structure
2. Manually specify the modules to modify using name-based addressing
3. Pass the identified modules through the `modified_modules` parameter when initializing your delta model

Sources: [docs/source/notes/faq.md:7-9]()

### Missing Dummy Inputs

```
Requires a dummy_inputs to be passed through the model to understand the dimensionality of each tensor in the computation graph. The {module.__class__.__name__} Class has no dummy_inputs, and automatically created dummy_inputs failed.
```

**Solution**: Some delta methods need to understand the tensor dimensions in your model's computation graph.

1. Create dummy inputs that will work with your model's forward pass
2. Set the dummy inputs using: `setattr(backbone_model, 'dummy_inputs', your_dummy_inputs)`
3. Initialize your delta model after setting the dummy inputs

Sources: [docs/source/notes/faq.md:12-14]()

## Troubleshooting Process

Below is a flowchart showing the recommended troubleshooting process for common OpenDelta issues:

```mermaid
flowchart TD
    A["Error in OpenDelta"] --> B{"Error Type?"}
    
    B -->|"NotImplementedError"| C["Check if model\nsupports delta method"]
    B -->|"Missing Structure Mapping"| D["Visualize model\nstructure"]
    B -->|"Missing dummy_inputs"| E["Create & set\ndummy_inputs"]
    B -->|"Other errors"| F["Check integration\nissues"]
    
    C -->|"Not supported"| C1["Switch to different\ndelta method"]
    C -->|"Should be supported"| C2["Check version\ncompatibility"]
    
    D --> D1["Manually specify\nmodified_modules"]
    
    E --> E1["Set dummy_inputs\nbefore initialization"]
    
    F --> F1["Check framework\ncompatibility"]
    F --> F2["Verify CUDA version\n& GPU memory"]
    
    C1 --> G["Solution implemented"]
    C2 --> G
    D1 --> G
    E1 --> G
    F1 --> G
    F2 --> G
```

Sources: [docs/source/notes/faq.md:1-14]()

## Delta Method Selection Issues

Users may encounter challenges selecting the appropriate delta tuning method for their task or model architecture. The following diagram illustrates the decision process for selecting a delta method:

```mermaid
flowchart TD
    A["Need to select\nDelta method"] --> B{"Model architecture?"}
    
    B -->|"BERT/RoBERTa"| C["All methods\ncompatible"]
    B -->|"GPT-2/GPT-J"| D["LoRA, Adapter,\nBitFit compatible"]
    B -->|"T5/BART"| E["Most methods\ncompatible except\nSoft Prompt"]
    B -->|"Other/Custom"| F["Check with\nvisualization\ntools"]
    
    C --> G{"Memory constraints?"}
    D --> G
    E --> G
    F --> G
    
    G -->|"Severe"| H["BitFit, LoRA"]
    G -->|"Moderate"| I["Adapter, Prefix,\nParallel Adapter"]
    G -->|"None"| J["Any method\naccording to\ntask needs"]
    
    H --> K{"Forward/Backward\nSpeed important?"}
    I --> K
    J --> K
    
    K -->|"Yes"| L["LoRA, BitFit"]
    K -->|"No"| M["Any method based\non accuracy needs"]
```

Sources: [opendelta/delta_models/parallel_adapter.py:127-156]()

## Common Integration Issues

### Data Parallel Training Issues

When using PyTorch's DataParallel with OpenDelta, you may encounter issues with module replication and delta module forwarding. OpenDelta provides utilities to handle these cases.

```mermaid
sequenceDiagram
    participant User
    participant DataParallel
    participant BackboneModel
    participant DeltaModule
    
    User->>BackboneModel: Apply delta model
    User->>DataParallel: Wrap model in DataParallel
    DataParallel->>DataParallel: Replicate model
    Note over DataParallel: Standard replication fails with delta models
    DataParallel->>BackboneModel: Use new_replicate_for_data_parallel
    BackboneModel->>DeltaModule: Replicate with delta info
    Note over BackboneModel, DeltaModule: Special handling for delta methods
    DeltaModule->>BackboneModel: Apply appropriate caller based on method
```

OpenDelta provides specialized caller functions for different integration methods:

| Caller Type | Description | Use Case |
|-------------|-------------|----------|
| sequential_caller | Calls pre_forward, original function, then post_forward | For sequential modifications |
| before_caller | Only calls pre_forward before original function | For preprocessing modifications |
| after_caller | Only calls post_forward after original function | For postprocessing modifications |
| parallel_caller | Calls original and delta functions separately, then combines | For parallel modifications |

Sources: [opendelta/utils/data_parallel.py:1-74]()

## Performance Troubleshooting

### Memory Usage Issues

If you're experiencing memory issues:

1. Consider using delta methods with smaller parameter counts (BitFit or LoRA)
2. Reduce batch size
3. Use gradient accumulation
4. For large models, consider using BMTrain integration for distributed training

### Slow Training Speed

If training is unexpectedly slow:

1. Check if all non-delta parameters are properly frozen
2. Verify that only delta parameters are being updated during optimization
3. Consider using LoRA or BitFit which typically have faster forward/backward passes
4. Check if your hardware acceleration (GPU/TPU) is being utilized properly

## Compatibility Issues

### Framework Version Compatibility

OpenDelta's compatibility with different versions of transformers library and other frameworks:

| Framework | Compatible Versions | Known Issues |
|-----------|---------------------|--------------|
| Transformers | ≥ 4.10.0 | May experience issues with very old or very new versions |
| PyTorch | ≥ 1.8.0 | Earlier versions may have issues with some delta methods |
| BMTrain | Latest | Check documentation for specific version requirements |
| OpenPrompt | Latest | Check documentation for specific version requirements |

### Delta Method Compatibility

Not all delta methods work with all model architectures:

| Delta Method | Compatible Model Types | Incompatible Model Types |
|--------------|------------------------|--------------------------|
| LoRA | Most transformer models | Models without linear layers |
| Adapter | Most transformer models | Models without residual connections |
| Prefix Tuning | Models with specific attention implementations | Models with custom attention mechanisms |
| BitFit | Most transformer models | - |
| Soft Prompt | Encoder-only or decoder-only models | Encoder-decoder models may require special handling |

## Frequently Asked Questions

### General Questions

1. **Which delta method should I choose for my task?**
   - For maximum parameter efficiency: BitFit or LoRA
   - For best performance balance: Adapters or Parallel Adapters
   - For NLG tasks: Prefix Tuning often works well
   - For best accuracy: Task-dependent, experiment with different methods

2. **How do I visualize which modules are being modified?**
   - Use OpenDelta's visualization tools (see [Visualization & Inspection](#7.1))

3. **Can I combine multiple delta methods?**
   - Yes, but this requires custom implementation and careful consideration of interaction effects

4. **How much memory reduction can I expect with OpenDelta?**
   - Depends on the delta method and model size, but typically 90-99% reduction in trainable parameters

5. **Can I use OpenDelta with custom model architectures?**
   - Yes, but you'll need to manually specify the modules to modify using name-based addressing

Sources: [docs/source/notes/faq.md:1-14](), [opendelta/delta_models/parallel_adapter.py:127-156]()