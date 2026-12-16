<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenDelta · page 1 Introduction to OpenDelta · fetched 2026-11-19 -->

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

