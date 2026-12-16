<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/huggingface_hub · page 5 ML Framework Integration · fetched 2026-11-22 -->

# ML Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/de/guides/integrations.md](docs/source/de/guides/integrations.md)
- [docs/source/en/guides/integrations.md](docs/source/en/guides/integrations.md)
- [docs/source/en/guides/overview.md](docs/source/en/guides/overview.md)
- [docs/source/en/index.md](docs/source/en/index.md)

</details>



This page provides an overview of how Machine Learning (ML) frameworks integrate with the Hugging Face Hub using the `huggingface_hub` library. It covers the design patterns employed, such as helper functions and mixins, and the underlying philosophy guiding these integrations.

The `huggingface_hub` library plays a key role in enabling any Python script to easily push and load files to and from the Hub [docs/source/en/guides/integrations.md:9-10](). This integration primarily focuses on two main aspects:
1.  **Push to Hub**: Implementing methods to upload model weights, configurations, model cards, and other relevant data to the Hub. This is often exposed as a `push_to_hub()` method [docs/source/en/guides/integrations.md:11-15]().
2.  **Download from Hub**: Implementing methods to download model configurations and weights from the Hub to load a model. This is typically exposed as `from_pretrained()` or `load_from_hub()` [docs/source/en/guides/integrations.md:16-17]().

For details on how to integrate a library, see the guide [docs/source/en/guides/integrations.md:113-114]().

## Overview

The ML framework integration system provides a standardized way for different ML frameworks to interact with the Hugging Face Hub. It supports PyTorch, TensorFlow/Keras, and FastAI, with extensible patterns for additional frameworks.

```mermaid
graph TB
    subgraph "User Models"
        PyTorchModel["PyTorch Model Class"]
        KerasModel["Keras Model Class"] 
        FastAIModel["FastAI Learner"]
    end
    
    subgraph "Hub Mixins"
        ModelHubMixin["ModelHubMixin<br/>(Base Class)"]
        PyTorchModelHubMixin["PyTorchModelHubMixin"]
        KerasModelHubMixin["KerasModelHubMixin"]
    end
    
    subgraph "Framework Utils"
        FastAIUtils["fastai_utils<br/>push_to_hub_fastai<br/>from_pretrained_fastai"]
    end
    
    subgraph "Core Hub API"
        HfApi["HfApi"]
        FileDownload["hf_hub_download"]
        SnapshotDownload["snapshot_download"]
    end
    
    PyTorchModel --> PyTorchModelHubMixin
    KerasModel --> KerasModelHubMixin
    FastAIModel --> FastAIUtils
    
    PyTorchModelHubMixin --> ModelHubMixin
    KerasModelHubMixin --> ModelHubMixin
    
    ModelHubMixin --> HfApi
    ModelHubMixin --> FileDownload
    KerasModelHubMixin --> SnapshotDownload
    FastAIUtils --> HfApi
    FastAIUtils --> SnapshotDownload
```

Sources: [docs/source/en/guides/integrations.md:34-35](), [docs/source/en/guides/integrations.md:63-64]()

## Design Patterns for Integration

There are two primary approaches to integrating an ML library with the Hub:

### 1. Flexible Approach: Helper Functions

This approach involves implementing `push_to_hub` and `from_pretrained` methods directly as standalone helper functions. This offers full flexibility in handling file uploads/downloads and framework-specific inputs [docs/source/en/guides/integrations.md:30-32](). An example of this is the FastAI integration [docs/source/en/guides/integrations.md:34-35]().

While flexible, this method can lead to maintenance challenges, as developers need to manually implement and update support for various parameters (e.g., `token`, `revision`, `cache_dir` for downloads; `commit_message`, `private`, `create_pr` for uploads) [docs/source/en/guides/integrations.md:93-114]().

```mermaid
graph TD
    A[ML Framework Library] --> B{Helper Functions}
    B --> C[push_to_hub_framework()]
    B --> D[from_pretrained_framework()]
    C --> E[HfApi.create_repo()]
    C --> F[HfApi.upload_folder()]
    D --> G[hf_hub_download()]
    E & F & G --> H[Hugging Face Hub]

    subgraph "Helper Function Workflow"
        C -- "Saves to temp dir" --> I[Temporary Directory]
        I -- "Uploads files" --> F
        D -- "Downloads files" --> J[Local Cache]
        J -- "Loads model" --> A
    end
```
Sources: [docs/source/en/guides/integrations.md:30-32](), [docs/source/en/guides/integrations.md:63-64](), [docs/source/en/guides/integrations.md:46-54]()

### 2. Class Inheritance: Mixins

This approach leverages Python's class inheritance by extending an existing model class with a `Mixin`. The `huggingface_hub` library provides `ModelHubMixin` for this purpose [docs/source/en/guides/integrations.md:123-127](). This pattern centralizes common Hub functionalities, reducing boilerplate and improving maintainability.

The `ModelHubMixin` defines public methods like `push_to_hub`, `save_pretrained`, and `from_pretrained`, and requires the user to implement private methods such as `_save_pretrained` and `_from_pretrained` for framework-specific logic [docs/source/en/guides/integrations.md:129-135]().

For a detailed exploration of this pattern, see [ModelHubMixin Pattern](#5.1).

```mermaid
classDiagram
    class MyModelClass {
        +model_specific_methods()
    }
    class ModelHubMixin {
        +push_to_hub()
        +save_pretrained()
        +from_pretrained()
        #_save_pretrained()*
        #_from_pretrained()*
    }
    class MyIntegratedModel {
        +model_specific_methods()
        +push_to_hub()
        +save_pretrained()
        +from_pretrained()
        #_save_pretrained()
        #_from_pretrained()
    }

    MyModelClass <|-- MyIntegratedModel
    ModelHubMixin <|-- MyIntegratedModel
```
Sources: [docs/source/en/guides/integrations.md:123-127](), [docs/source/en/guides/integrations.md:129-135]()

## Integration Philosophy

The `huggingface_hub` library aims to provide a robust and flexible integration layer for ML frameworks. The core philosophy revolves around:
*   **Consistency**: Offering a unified API (`push_to_hub`, `from_pretrained`) across different frameworks where possible.
*   **Flexibility**: Allowing framework developers to choose between helper functions for maximum control or mixins for streamlined integration.
*   **Maintainability**: Centralizing common Hub-related logic within `huggingface_hub` to reduce the burden on individual framework integrations.
*   **Extensibility**: Providing clear patterns for adding support for new ML frameworks.

## Child Pages

This page provides a high-level overview. For more in-depth information on specific aspects of ML framework integration, refer to the following child pages:

*   [ModelHubMixin Pattern](#5.1) — Deep dive into `ModelHubMixin`: inheritance, `_save_pretrained`/`_from_pretrained`, config handling, coders, and model card generation.
*   [Framework-Specific Implementations](#5.2) — `PyTorchModelHubMixin`, fastai utilities, Keras, kernels support, and guidance for building custom integrations.
*   [Tensor Serialization](#5.3) — `serialization/` module: `split_state_dict_into_shards`, torch helpers, safetensors metadata handling and shard naming conventions.

---

