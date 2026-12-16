<!-- source: DeepWiki mcp.deepwiki.com · repo OpenNMT/CTranslate2 · page 3 Model Architecture · fetched 2026-11-17 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ctranslate2/logging.h](include/ctranslate2/logging.h)
- [include/ctranslate2/models/model.h](include/ctranslate2/models/model.h)
- [include/ctranslate2/models/model_factory.h](include/ctranslate2/models/model_factory.h)
- [include/ctranslate2/models/transformer.h](include/ctranslate2/models/transformer.h)
- [src/logging.cc](src/logging.cc)
- [src/models/model.cc](src/models/model.cc)
- [src/models/model_factory.cc](src/models/model_factory.cc)
- [src/models/transformer.cc](src/models/transformer.cc)

</details>



This page documents the model architecture in CTranslate2, explaining how models are represented, loaded, and executed within the framework. The architecture forms the core foundation of CTranslate2, providing a structure for representing and manipulating Transformer-based models efficiently.

For information about model loading processes, binary versions, and compute type resolution, see [Model Loading and Initialization](#3.1). For details on the class hierarchy and the replica pattern, see [Model Types and Replicas](#3.2). For implementation details of the neural network components, see [Transformer Layers and Attention](#3.3).

## Overview

The model architecture in CTranslate2 follows a well-structured hierarchy that enables efficient inference across different model types while sharing common infrastructure. All models derive from a base `Model` class that provides functionality for loading weights, managing variables, and handling device placement.

### Model Hierarchy and Replica Association

The following diagram bridges the high-level model definitions to their corresponding runtime replicas used by the inference engines.

```mermaid
classDiagram
    class Model {
        <<Abstract>>
        +config: json
        +set_device(Device, index)
        +get_variable(name): StorageView
        +set_compute_type(ComputeType)
        +as_sequence_to_sequence()*
        +as_sequence_generator()*
        +as_sequence_encoder()*
    }
    
    class TransformerModel {
        +as_sequence_to_sequence() SequenceToSequenceReplica
    }
    
    class TransformerDecoderModel {
        +as_sequence_generator() SequenceGeneratorReplica
    }
    
    class TransformerEncoderModel {
        +as_sequence_encoder() SequenceEncoderReplica
    }

    class WhisperModel {
        +as_sequence_generator() SequenceGeneratorReplica
    }
    
    Model <|-- TransformerModel
    Model <|-- TransformerDecoderModel
    Model <|-- TransformerEncoderModel
    Model <|-- LanguageModel
    LanguageModel <|-- TransformerDecoderModel
    LanguageModel <|-- WhisperModel

    class SequenceToSequenceReplica {
        +forward()
    }
    
    class SequenceGeneratorReplica {
        +forward()
    }
    
    class SequenceEncoderReplica {
        +forward()
    }
    
    TransformerModel ..> SequenceToSequenceReplica : creates
    TransformerDecoderModel ..> SequenceGeneratorReplica : creates
    WhisperModel ..> SequenceGeneratorReplica : creates
    TransformerEncoderModel ..> SequenceEncoderReplica : creates
```

Sources: 
- [include/ctranslate2/models/model.h:30-49]()
- [include/ctranslate2/models/transformer.h:11-49]()
- [src/models/transformer.cc:82-90]()
- [src/models/transformer.cc:111-119]()
- [src/models/transformer.cc:134-142]()

## Base Model

The `Model` class [include/ctranslate2/models/model.h:30-30]() serves as the base for all model types. It manages model variables (weights and parameters), handles device placement, and provides a common interface for model-specific transformations.

### Model Variables and Storage

Model variables are stored as `StorageView` objects in an internal map `_variable_index` [include/ctranslate2/models/model.h:193-193](). These variables encompass weights, biases, and quantization scales. The `Model` class provides methods like `get_variable` [include/ctranslate2/models/model.h:122-122]() and `register_variable` [include/ctranslate2/models/model.h:166-166]() to manage this lifecycle.

```mermaid
classDiagram
    class Model {
        -unordered_map~string_shared_ptr_StorageView~ _variable_index
        -Device _device
        -ComputeType _effective_compute_type
        +register_variable(string name, StorageView variable)
        +get_variable(string name) StorageView
    }
    
    class StorageView {
        +device() Device
        +dtype() DataType
        +to(Device) StorageView
    }
    
    Model "1" o-- "*" StorageView : indexes
```

Sources:
- [include/ctranslate2/models/model.h:121-145]()
- [include/ctranslate2/models/model.h:193-193]()
- [src/models/model.cc:92-99]()

## Model Loading and Initialization

Models are instantiated through a `ModelFactory` [include/ctranslate2/models/model_factory.h:8-8]() and loaded via the static `Model::load` method [include/ctranslate2/models/model.h:32-37](). This process involves:

1.  **Serialization**: Reading the binary `model.bin` file using a `ModelReader` [src/models/model.cc:19-19]().
2.  **Versioning**: Validating the `binary_version` [include/ctranslate2/models/model.h:20-20]() and `spec_revision` [include/ctranslate2/models/model.h:57-59]().
3.  **Compute Resolution**: Resolving the effective `ComputeType` (e.g., INT8, FLOAT16) based on hardware support and user request [src/models/model.cc:184-187]().
4.  **Device Placement**: Moving variables to the target `Device` (CPU or CUDA) [src/models/model.cc:172-176]().

For a deep dive into the loading logic, see [Model Loading and Initialization](#3.1).

Sources:
- [src/models/model.cc:178-191]()
- [src/models/model_factory.cc:13-29]()

## Model Types and Replicas

CTranslate2 uses a **Replica pattern** to facilitate concurrent inference. While the `Model` object holds the heavy weights in memory, multiple `ModelReplica` instances (like `EncoderDecoderReplica` or `DecoderReplica`) are created to perform actual computation.

*   **SequenceToSequenceModel**: For translation tasks, implemented by `TransformerModel` [include/ctranslate2/models/transformer.h:11-11]().
*   **LanguageModel**: For text generation, implemented by `TransformerDecoderModel` [include/ctranslate2/models/transformer.h:29-29]() and `WhisperModel`.
*   **Encoder-only**: For feature extraction, implemented by `TransformerEncoderModel` [include/ctranslate2/models/transformer.h:41-41]().

For more information on the class hierarchy and threading model, see [Model Types and Replicas](#3.2).

Sources:
- [src/models/transformer.cc:82-90]()
- [src/models/transformer.cc:111-119]()

## Transformer Layers and Attention

The internal logic of the models is composed of high-level layers defined in the `ctranslate2::layers` namespace.

*   **Encoder/Decoder**: `TransformerEncoder` and `TransformerDecoder` [src/models/transformer.cc:85-86]() encapsulate the stack of transformer blocks.
*   **Attention Mechanisms**: Support for Multi-Head Attention (MHA), Multi-Query Attention (MQA), and Grouped-Query Attention (GQA).
*   **Positional Encodings**: Implementation of Sinusoidal, Rotary (RoPE), and ALiBi encodings.

For implementation details of these layers, see [Transformer Layers and Attention](#3.3).

Sources:
- [src/models/transformer.cc:3-3]()
- [src/models/transformer.cc:85-86]()

## Weight Quantization and Optimization

The architecture is designed to support various quantization schemes to optimize inference speed and memory footprint.

| Type | Description | File Reference |
| :--- | :--- | :--- |
| **INT8 / INT16** | Integer quantization with scaling factors. | [src/models/model.cc:21-41]() |
| **AWQ** | Activation-aware Weight Quantization (4-bit). | [include/ctranslate2/models/model.h:14-18]() |
| **Flash Attention** | Optimized attention kernels for GPU. | [include/ctranslate2/models/model.h:95-97]() |

Quantization is applied during `set_compute_type` [src/models/model.cc:178-178](), where weights are converted and, if necessary, linear weights are processed for optimization [src/models/model.cc:192-200]().

Sources:
- [src/models/model.cc:178-200]()
- [include/ctranslate2/models/model.h:14-18]()

## Summary

The CTranslate2 Model Architecture provides a robust foundation for high-performance Transformer inference. By separating weight management (`Model`) from execution logic (`Replica`) and providing a flexible layer abstraction, it supports a wide variety of modern architectures (Transformer, Whisper, Wav2Vec2) across multiple hardware backends.

---

