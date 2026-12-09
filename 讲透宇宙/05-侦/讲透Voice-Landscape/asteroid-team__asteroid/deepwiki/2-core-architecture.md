<!-- source: DeepWiki mcp.deepwiki.com · repo asteroid-team/asteroid · page 2 Core Architecture · fetched 2026-12-09 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [asteroid/__init__.py](asteroid/__init__.py)
- [asteroid/dsp/overlap_add.py](asteroid/dsp/overlap_add.py)
- [asteroid/models/__init__.py](asteroid/models/__init__.py)
- [asteroid/models/base_models.py](asteroid/models/base_models.py)
- [asteroid/separate.py](asteroid/separate.py)
- [asteroid/utils/deprecation_utils.py](asteroid/utils/deprecation_utils.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/models/models_test.py](tests/models/models_test.py)
- [tests/utils/deprecation_utils_test.py](tests/utils/deprecation_utils_test.py)

</details>



This document details the foundational architecture of Asteroid, explaining how key components fit together to support audio source separation. It focuses on the base model classes, core architectural patterns, and the mechanisms for model creation, serialization, and separation. For information on specific model implementations, see [Model Implementations](#2.2), and for neural network components, see [Neural Network Components](#3).

## Overview of Asteroid's Architecture

Asteroid is a PyTorch-based audio source separation toolkit that follows a modular design pattern. Its core architecture is built around extensible base classes that standardize model interfaces while allowing flexible implementations of various separation algorithms.

```mermaid
graph TD
    A["Audio Input"] --> B["BaseModel"]
    B --> C["BaseEncoderMaskerDecoder"]
    C --> D["Specific Model Implementations"]
    D --> D1["ConvTasNet"]
    D --> D2["DPRNNTasNet"]
    D --> D3["DPTNet"]
    D --> D4["Other Models"]
    
    B --> E["Model Registry"]
    E -- "register_model()" --> F["Custom Models"]
    E -- "get()" --> G["Model Retrieval"]
    
    B --> H["separate()"]
    H --> I["torch_separate()"]
    H --> J["numpy_separate()"]
    H --> K["file_separate()"]
    
    L["LambdaOverlapAdd"] --> H
    M["DualPathProcessing"] --> D2
    M --> D3
```

Sources: [asteroid/models/base_models.py:23-181](), [asteroid/models/__init__.py:1-64](), [asteroid/separate.py:20-219]()

## Base Model Classes

The foundation of Asteroid's architecture is built on two key base classes:

### BaseModel

`BaseModel` is the abstract base class for all source separation models in Asteroid. It defines the essential interface and functionality that all models must implement.

```mermaid
classDiagram
    class BaseModel {
        +sample_rate: float
        +in_channels: int
        +forward(*args, **kwargs)
        +forward_wav(wav, *args, **kwargs)
        +separate(*args, **kwargs)
        +torch_separate(*args, **kwargs)
        +numpy_separate(*args, **kwargs)
        +file_separate(*args, **kwargs)
        +from_pretrained(pretrained_model_conf_or_path)
        +serialize()
        +get_state_dict()
        +get_model_args()
    }
    
    BaseModel <|-- BaseEncoderMaskerDecoder
    BaseEncoderMaskerDecoder <|-- ConvTasNet
    BaseEncoderMaskerDecoder <|-- DPRNNTasNet
    BaseEncoderMaskerDecoder <|-- DPTNet
    BaseModel <|-- DeMask
    BaseModel <|-- DCUNet
    BaseModel <|-- DCCRNet
```

Key features of `BaseModel`:

1. **Separation Interface**: Provides a unified interface through the `separate` method family
2. **Model Serialization**: Handles model serialization and deserialization via `serialize` and `from_pretrained`
3. **Sample Rate Handling**: Tracks the operating sample rate for correct audio processing 

Sources: [asteroid/models/base_models.py:23-181](), [asteroid/__init__.py:3-31]()

### BaseEncoderMaskerDecoder

`BaseEncoderMaskerDecoder` extends `BaseModel` and implements the encoder-masker-decoder pattern common to many source separation models.

```mermaid
classDiagram
    class BaseEncoderMaskerDecoder {
        +encoder: Encoder
        +masker: nn.Module
        +decoder: Decoder
        +encoder_activation: str
        +forward(wav)
        +forward_encoder(wav)
        +forward_masker(tf_rep)
        +apply_masks(tf_rep, est_masks)
        +forward_decoder(masked_tf_rep)
    }
    
    BaseEncoderMaskerDecoder --> Encoder: uses
    BaseEncoderMaskerDecoder --> Masker: uses
    BaseEncoderMaskerDecoder --> Decoder: uses
```

Key features of `BaseEncoderMaskerDecoder`:

1. **Modular Components**: Separates functionality into encoder, masker, and decoder components
2. **Forward Pipeline**: Implements a standard forward path that processes audio through these components
3. **Flexible Subclassing**: Allows model-specific implementations while maintaining a consistent interface

Sources: [asteroid/models/base_models.py:184-290]()

## The Encoder-Masker-Decoder Pattern

Most Asteroid models follow the encoder-masker-decoder pattern, which is a common architecture for audio source separation:

```mermaid
flowchart LR
    A["Input Audio\nwav"] --> B["Encoder\n(forward_encoder)"]
    B --> C["Time-Frequency\nRepresentation\ntf_rep"]
    C --> D["Masker Network\n(forward_masker)"]
    D --> E["Estimated Masks\nest_masks"]
    C --> F["Apply Masks\n(apply_masks)"]
    E --> F
    F --> G["Masked Representation\nmasked_tf_rep"]
    G --> H["Decoder\n(forward_decoder)"]
    H --> I["Separated Audio\ndecoded"]
```

The data flow through this pattern is:

1. **Encoding**: The encoder transforms the waveform into a latent representation (typically a time-frequency representation)
2. **Masking**: The masker network estimates separation masks
3. **Mask Application**: The masks are applied to the original representation
4. **Decoding**: The decoder transforms the masked representations back into separated waveforms

This pattern is implemented in the `forward` method of `BaseEncoderMaskerDecoder`, which orchestrates the entire separation process.

Sources: [asteroid/models/base_models.py:203-224]()

## Model Registry and Component Access

Asteroid implements a registry system for models and components, allowing them to be easily retrieved by name:

```mermaid
graph TD
    A["Models Registry"] --> B["register_model()"]
    A --> C["get()"]
    
    C --> D["ConvTasNet"]
    C --> E["DPRNNTasNet"] 
    C --> F["DPTNet"]
    C --> G["Other Models"]
    
    B --> H["Custom Models"]
```

The registry system enables:

1. **Dynamic Model Access**: Models can be retrieved by string identifiers, facilitating configuration-driven architecture
2. **Custom Model Registration**: User-defined models can be registered and accessed through the same interface
3. **Serialization Support**: Registered models can be correctly deserialized when loading pretrained models

Sources: [asteroid/models/__init__.py:34-64]()

## Model Serialization and Loading

Asteroid provides a robust system for saving and loading trained models:

```mermaid
flowchart TD
    A["Trained Model"] --> B["model.serialize()"]
    B --> C["Save Model Config\n- model_name\n- state_dict\n- model_args\n- infos"]
    
    D["Model Config"] --> E["BaseModel.from_pretrained()"]
    E --> F["Instantiate Model Class"]
    F --> G["Load State Dict"]
    G --> H["Restored Model"]
```

Key features:

1. **Standardized Serialization**: The `serialize` method creates a dictionary with all information needed to recreate the model
2. **Class Method Loading**: The `from_pretrained` class method can instantiate models from config dictionaries or paths
3. **Versioning Information**: Model metadata includes the versions of software used for training

Sources: [asteroid/models/base_models.py:92-181]()

## Separation Interfaces

Asteroid provides a flexible interface for separating audio sources through the `separate` function:

```mermaid
flowchart TD
    A["separate()"] --> B{"Input Type?"}
    B -- "torch.Tensor" --> C["torch_separate()"]
    B -- "numpy.ndarray" --> D["numpy_separate()"]
    B -- "filename (str)" --> E["file_separate()"]
    
    C --> F["model.forward_wav()"]
    D --> G["Convert to Tensor"] --> C
    E --> H["Load Audio File"] --> G
    
    F --> I["Separated Sources"]
    I --> J["Return as Tensor/Array\nor Save as Files"]
```

The separation interface supports:

1. **Multiple Input Types**: Handles PyTorch tensors, NumPy arrays, and filenames
2. **Automatic Resampling**: Can resample inputs if their sample rate doesn't match the model's
3. **File Saving**: Automatically saves separated sources when processing from files

Sources: [asteroid/separate.py:45-218]()

## Continuous Audio Processing

For processing long audio files that don't fit in memory, Asteroid provides specialized components:

### LambdaOverlapAdd

```mermaid
flowchart TD
    A["Long Audio Input"] --> B["Segment Audio\n(window_size, hop_size)"]
    B --> C["Process Each Segment\nwith model"]
    C --> D["Optional: Reorder Sources\nbetween segments"]
    D --> E["Apply Window Function"]
    E --> F["Overlap-Add Segments"]
    F --> G["Reconstructed Full Audio"]
```

`LambdaOverlapAdd` processes long audio files by:

1. Segmenting the input audio into overlapping chunks
2. Applying the separation model to each chunk
3. Optionally reordering sources between consecutive chunks for consistency
4. Combining the processed chunks using overlap-add technique

Sources: [asteroid/dsp/overlap_add.py:6-157]()

### DualPathProcessing

```mermaid
flowchart TD
    A["Input Features"] --> B["unfold()\nChunk into Segments"]
    B --> C["intra_process()\nProcess Within Chunks"]
    C --> D["inter_process()\nProcess Between Chunks"]
    D --> E["fold()\nRecombine Chunks"]
    E --> F["Output Features"]
```

`DualPathProcessing` is used by models like `DPRNNTasNet` and `DPTNet` to process feature representations in dual paths:

1. **Intra-Chunk Processing**: Processing within each chunk
2. **Inter-Chunk Processing**: Processing the relationships between chunks

This approach allows for efficient modeling of both local and global dependencies in the audio.

Sources: [asteroid/dsp/overlap_add.py:205-338]()

## Model Loading and Hub Integration

Asteroid integrates with external repositories for model sharing:

```mermaid
flowchart TD
    A["Model Hub"] --> B["BaseModel.from_pretrained()"]
    B --> C["Download Model\nif URL or ID"]
    C --> D["Load Model Config"]
    D --> E["Instantiate Model"]
    E --> F["Load State Dict"]
    F --> G["Ready-to-use Model"]
```

Key features:

1. **Hub Integration**: Models can be loaded from Hugging Face Hub or other repositories
2. **Configuration Handling**: Automatically processes model configurations to instantiate the correct architecture
3. **Versioning Support**: Records software versions for reproducibility

Sources: [asteroid/models/base_models.py:92-148]()

## System Architecture Integration

To illustrate how these core components fit together within the larger Asteroid ecosystem:

```mermaid
graph TD
    A["Audio Input"] --> B["BaseModel"]
    B --> C["Separation"]
    C --> D["Separated Audio"]
    
    B --> E["Training\n(PyTorch Lightning)"]
    E --> F["Trained Model"]
    F --> G["Model Serialization"]
    G --> H["Model Sharing"]
    
    I["Pretrained Models"] --> J["from_pretrained()"]
    J --> B
    
    K["Data / Datasets"] --> E
    L["Losses / Metrics"] --> E
```

This illustrates how the core architecture components (models, separation, serialization) interface with the broader aspects of the framework like training, data handling, and evaluation.

Sources: [asteroid/models/base_models.py:23-181](), [asteroid/separate.py:20-219]()

---

