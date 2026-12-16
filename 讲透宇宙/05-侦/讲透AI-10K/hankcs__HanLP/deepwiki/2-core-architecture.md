<!-- source: DeepWiki mcp.deepwiki.com · repo hankcs/HanLP · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hanlp/common/component.py](hanlp/common/component.py)
- [hanlp/common/torch_component.py](hanlp/common/torch_component.py)
- [hanlp/common/transform.py](hanlp/common/transform.py)
- [hanlp/components/classifiers/transformer_classifier.py](hanlp/components/classifiers/transformer_classifier.py)
- [hanlp/components/ner/transformer_ner.py](hanlp/components/ner/transformer_ner.py)
- [hanlp/metrics/parsing/labeled_f1.py](hanlp/metrics/parsing/labeled_f1.py)
- [hanlp/utils/torch_util.py](hanlp/utils/torch_util.py)
- [plugins/hanlp_demo/hanlp_demo/zh/demo_ner_dict.py](plugins/hanlp_demo/hanlp_demo/zh/demo_ner_dict.py)
- [plugins/hanlp_demo/hanlp_demo/zh/train/finetune_ner.py](plugins/hanlp_demo/hanlp_demo/zh/train/finetune_ner.py)

</details>



This document explains the fundamental design and architecture of HanLP. It covers the core abstractions, component system, and design patterns that enable HanLP's modular and extensible approach to natural language processing tasks.

For detailed information about specific components like Multi-Task Learning, see [Multi-Task Learning](#3), and for information about resource management, see [Resource Management](#2.3).

## Component System Overview

HanLP is built around a component-based architecture that provides a consistent interface for NLP operations. At its foundation is the `Component` abstract base class, which defines the minimal contract for all components. These components are specialized for different NLP tasks, with PyTorch-based implementations being the most common through the `TorchComponent` class.

```mermaid
classDiagram
    class Component {
        <<abstract>>
        +predict(*args, **kwargs)
        +__call__(*args, **kwargs)
    }
    
    class TorchComponent {
        +model: nn.Module
        +config: SerializableDict
        +vocabs: VocabDict
        +fit()
        +evaluate()
        +predict()
        +save()
        +load()
        +build_model()
        +build_dataloader()
        +build_criterion()
        +build_optimizer()
        +build_metric()
    }
    
    class TransformerComponent {
        +transformer_tokenizer
        +build_transformer()
        +build_optimizer()
    }
    
    class TransformerClassifier {
        +fit()
        +build_model()
        +feed_batch()
        +compute_loss()
        +update_metric()
    }
    
    class TransformerNamedEntityRecognizer {
        +dict_whitelist
        +dict_blacklist
        +tag_to_span()
        +decorate_spans()
    }
    
    Component <|-- TorchComponent
    TorchComponent <|-- TransformerComponent
    TransformerComponent <|-- TransformerClassifier
    TransformerComponent <|-- TransformerTagger
    TransformerTagger <|-- TransformerNamedEntityRecognizer
```

Sources: [hanlp/common/component.py:11-36](), [hanlp/common/torch_component.py:29-642](), [hanlp/components/classifiers/transformer_classifier.py:52-126](), [hanlp/components/ner/transformer_ner.py:18-240]()

The component hierarchy starts with the abstract `Component` class which defines the core contract of all NLP components. `TorchComponent` extends this with PyTorch-specific functionality including model training, evaluation, and lifecycle management. Further specializations include transformer-based components for various NLP tasks like classification and named entity recognition.

## Component Lifecycle

Components in HanLP follow a consistent lifecycle that encompasses training, evaluation, and inference phases.

```mermaid
flowchart TD
    subgraph "Component Creation"
        A["Initialize Component"] --> B["Configure Parameters"]
    end
    
    subgraph "Training Phase"
        C["Build Vocabulary"] --> D["Build Dataset"]
        D --> E["Build DataLoader"]
        E --> F["Build Model"]
        F --> G["Build Criterion/Optimizer"]
        G --> H["Execute Training Loop"]
        H --> I["Save Component"]
    end
    
    subgraph "Inference Phase"
        J["Load Component"] --> K["Process Input"]
        K --> L["Predict Output"]
    end
    
    B -->|fit()| C
    I -->|save()| J
    B -->|load()| J
```

Sources: [hanlp/common/torch_component.py:152-201](), [hanlp/common/torch_component.py:444-503](), [hanlp/common/torch_component.py:617-642]()

Each component implements standardized methods for training (`fit`), evaluation (`evaluate`), and inference (`predict`/`__call__`). During training, components build vocabularies, datasets, and models before executing the training loop. During inference, components simply process input data through their models to generate predictions.

## Data Representation

HanLP uses a standardized representation for linguistic data through its transform system, which provides a consistent way to convert between different data formats.

```mermaid
classDiagram
    class VocabDict {
        +Dict~string, Vocab~
        +save_vocabs()
        +load_vocabs()
        +lock()
        +unlock()
        +__call__(sample: dict)
    }
    
    class Vocab {
        +token_to_idx: Dict
        +idx_to_token: List
        +mutable: bool
        +get_idx()
        +get_token()
    }
    
    class FieldToIndex {
        +src: string
        +dst: string
        +vocab: Vocab
        +__call__(sample: dict)
    }
    
    class TransformList {
        +List~Transform~
        +__call__(sample: dict)
    }
    
    class ToIndex {
        <<abstract>>
        +vocab: Vocab
        +__call__(sample: dict)
        +save_vocab()
        +load_vocab()
    }
    
    VocabDict o-- Vocab
    ToIndex <|-- FieldToIndex
    TransformList o-- ToIndex
```

Sources: [hanlp/common/transform.py:19-65](), [hanlp/common/transform.py:67-97](), [hanlp/common/transform.py:99-228](), [hanlp/common/transform.py:306-334]()

The transform system handles the conversion of text and other forms of linguistic data to and from numerical indices used by neural networks. The `VocabDict` class manages mappings between tokens and their numerical representations, while transforms like `FieldToIndex` apply these mappings to input data.

## Model Integration

HanLP integrates with PyTorch for model definition, training, and inference. The `TorchComponent` class provides the infrastructure for this integration.

```mermaid
flowchart TD
    subgraph "PyTorch Integration"
        A["TorchComponent"] --> B["build_model()"]
        A --> C["build_criterion()"]
        A --> D["build_optimizer()"]
        A --> E["fit_dataloader()"]
        A --> F["evaluate_dataloader()"]
    end
    
    subgraph "Device Management"
        G["to()"] --> H["CUDA Device Selection"]
        H --> I["Model Parallelization"]
    end
    
    subgraph "Model I/O"
        J["save_weights()"] --> K["Store PyTorch State Dict"]
        L["load_weights()"] --> M["Load PyTorch State Dict"]
    end
    
    A --> G
    A --> J
    A --> L
```

Sources: [hanlp/common/torch_component.py:72-103](), [hanlp/common/torch_component.py:512-592](), [hanlp/utils/torch_util.py:21-104]()

The PyTorch integration in HanLP allows for seamless model creation, training on GPU, and inference. The `to()` method handles device placement, while `save_weights()` and `load_weights()` manage model persistence.

## Configuration System

HanLP components use a structured configuration system to manage their parameters and ensure reproducibility.

```mermaid
classDiagram
    class SerializableDict {
        +update()
        +save_json()
        +load_json()
    }
    
    class Configurable {
        +from_config()
    }
    
    class Component {
        <<abstract>>
    }
    
    class TorchComponent {
        +config: SerializableDict
        +_savable_config
        +save_config()
        +load_config()
        +on_config_ready()
    }
    
    Configurable <|-- Component
    Component <|-- TorchComponent
    TorchComponent o-- SerializableDict
```

Sources: [hanlp/common/torch_component.py:43-70](), [hanlp/common/torch_component.py:106-129](), [hanlp/common/torch_component.py:340-357]()

The configuration system allows components to save and load their parameters, ensuring that trained models can be correctly reconstructed. The `_savable_config` property creates a serializable representation of the component's configuration, which includes class path information to enable correct instantiation.

## Device Management

HanLP provides utilities for GPU management, enabling efficient utilization of computational resources.

```mermaid
flowchart TD
    subgraph "CUDA Device Selection"
        A["cuda_devices()"] --> B["gpus_available()"]
        B --> C["Memory Query"]
        C --> D["Select Best Device"]
    end
    
    subgraph "Model Placement"
        E["TorchComponent.to()"] --> F["Place on CPU/GPU"]
        F --> G["DataParallel for Multi-GPU"]
    end
    
    A --> E
```

Sources: [hanlp/utils/torch_util.py:21-50](), [hanlp/utils/torch_util.py:53-82](), [hanlp/common/torch_component.py:512-592]()

The device management system automatically detects available GPUs, selects the most suitable ones based on memory availability, and places models on these devices. For multi-GPU setups, it can parallelize models using PyTorch's `DataParallel`.

## Prediction and Inference

HanLP components provide a standardized interface for making predictions on new data.

```mermaid
flowchart LR
    subgraph "Component API"
        A["__call__(*args, **kwargs)"] --> B["predict(*args, **kwargs)"]
    end
    
    subgraph "TransformerClassifier Example"
        C["predict(data)"] --> D["build_dataloader(data)"]
        D --> E["feed_batch(batch)"]
        E --> F["Return Predictions"]
    end
    
    B --> C
```

Sources: [hanlp/common/component.py:25-36](), [hanlp/common/torch_component.py:617-642](), [hanlp/components/classifiers/transformer_classifier.py:321-354]()

The prediction API is standardized across all components through the `__call__` and `predict` methods. The `__call__` method wraps `predict` with `torch.no_grad()` to ensure efficient inference without gradient computation. Each component implements its own `predict` method to handle task-specific prediction logic.

## Integration with External Resources

HanLP can utilize external resources like dictionaries to enhance model predictions, demonstrated by the named entity recognition component.

```mermaid
flowchart TD
    subgraph "NER with Dictionary Integration"
        A["TransformerNamedEntityRecognizer"] --> B["Statistical NER Model"]
        A --> C["Dictionary Whitelist"]
        A --> D["Dictionary Blacklist"]
        
        B --> E["Initial Predictions"]
        E --> F["Apply Whitelist"]
        F --> G["Apply Blacklist"]
        G --> H["Final Entity Spans"]
    end
```

Sources: [hanlp/components/ner/transformer_ner.py:51-102](), [hanlp/components/ner/transformer_ner.py:222-240](), [plugins/hanlp_demo/hanlp_demo/zh/demo_ner_dict.py:9-16]()

The named entity recognition component can combine statistical models with dictionary-based approaches through whitelist and blacklist dictionaries. The whitelist overrides model predictions to capture entities in the dictionary, while the blacklist filters out false positives.

## Summary

HanLP's core architecture provides a flexible and extensible framework for NLP tasks through its component-based design. The integration with PyTorch enables efficient model training and inference, while the configuration and serialization systems ensure reproducibility and ease of use.

Sources: [hanlp/common/component.py:11-36](), [hanlp/common/torch_component.py:29-642]()

---

